"""Wiescheid Cinema. Run the saved compositor graph, then stabilize its 16-bit plates."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import traceback

import cv2 as cv
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent / 'runtime'))
import OpenEXR as ex

cv.setNumThreads(5)


def read_motion(path, size):
    f = ex.File(str(path))
    channels = {k: ch.pixels for part in f.parts for k, ch in part.channels.items()
                if k.startswith(('Village.Vector.', 'Village.Depth.'))}
    vectors = np.stack([channels['Village.Vector.' + k] for k in 'XYZW'], axis=-1).astype('f')
    vectors[:, :, 1:3] *= -1  # EXR Y and the direction of the forward pair.
    depth = channels['Village.Depth.Z'].astype('f')
    if depth.shape != size or vectors.shape != (*size, 4) or not np.isfinite(vectors).all():
        raise ValueError(f'Invalid motion data in {path.name}')
    return vectors, depth


def correct(index, frames, xy, radius, strength, protect):
    rgb, mv, z = frames[index]
    now = rgb.astype('f') * (1 / 257)
    accum = now.copy()
    total = np.ones_like(z)
    for sign in (-1, 1):
        xy2 = xy
        k = 0 if sign == -1 else 2
        step = mv[:, :, k:k+2].copy()
        weight = np.ones_like(z)
        depth = z
        for delta in range(1, radius+1):
            t = index + sign*delta
            if t not in frames:
                break
            other, flow, otherz = frames[t]
            xy2 = xy2 + step
            projected = cv.remap(flow, xy2, None, cv.INTER_LINEAR)
            back = projected[:, :, 2-k:4-k]
            err = cv.add(*cv.split(cv.pow(step+back, 2)))
            nextdepth = cv.remap(otherz, xy2, None, cv.INTER_NEAREST)
            accept = (abs(nextdepth-depth) < (.05*depth+.08)) & (err < 1.6)
            weight *= np.maximum(0, 1-err*.55) * accept
            depth = nextdepth
            step = projected[:, :, k:k+2]
            projected_rgb = cv.remap(other, xy2, None, cv.INTER_CUBIC).astype('f')*(1/257)
            coeff = weight * np.exp(-.5*(delta/4.2)**2)
            if protect:
                # Reject unmatched colours at moving boundaries, lights and reflections.
                b, g, r = cv.split(cv.absdiff(now, projected_rgb))
                diff = cv.max(cv.max(b, g), r)
                coeff = coeff / (1 + (diff/22.)**4)
            accum += cv.multiply(projected_rgb, cv.merge([coeff]*3))
            total += coeff
    out = accum / total[:, :, None]
    if strength < 1:
        out = now + strength*(out-now)
    return (np.clip(out*257+.5, 0, 65535)).astype('uint16')


def render(job):
    config = json.loads((job/'job.json').read_text())
    folder = job.parent.parent
    start, end = config['start'], config['end']
    indices = range(start,end+1)
    radius = config['radius']
    strength = config['strength']/100 if config['enabled'] else 0
    size = config['height'], config['width']
    if not (1 <= radius <= 12 and 0 <= strength <= 1 and 1 <= start <= end):
        raise ValueError('Invalid range or filter settings')
    base = job/'base'
    final = job/'ready'
    base.mkdir()
    final.mkdir()
    def report(msg):
        (job/'progress.tmp').write_text(msg)
        (job/'progress.tmp').replace(job/'progress')
        print(msg, flush=True)
    def plate(i):
        return folder/'EXR-motion'/f'Plate-{i:04d}.exr'
    def shot(i):
        return f'Shot-{i:04d}.png'
    required = {'Village.Combined.R','Village.Mist.Z','Village.Emission.R','Village.CryptoObject00.r'}
    if strength:
        required.update('Village.Vector.' + k for k in 'XYZW')
        required.add('Village.Depth.Z')
    for i in indices:
        if i==start or i%50==0:
            report(f'Checking EXR {i} / {end}')
        path = plate(i)
        f = ex.File(str(path), header_only=True)
        channels = {c.name for p in f.parts for c in p.header['channels']}
        missing = required - channels
        if missing:
            raise ValueError(f'{path.name} missing {sorted(missing)[0]}')
        a,b = f.parts[0].header['dataWindow']
        if tuple((b-a+1)[::-1]) != size or int(f.parts[0].header.get('Frame',i)) != i:
            raise ValueError(f'Wrong resolution or frame number in {path.name}')
    if strength and len(indices)>1:
        mid=(start+end)//2
        if not np.any(read_motion(plate(mid),size)[0]):
            raise ValueError('Zero vectors. Disable Cycles Motion Blur and rerender.')
    if shutil.disk_usage(folder).free < (12 if strength else 6)*size[0]*size[1]*len(indices)+512*1024**2:
        raise RuntimeError('Insufficient disk space for the grade')
    report('Starting Blender compositor')
    command = [config['blender'],'-b','--factory-startup','--disable-autoexec','-t','7',
               str(job/'graph.blend'),'-S',config['scene'],'-o',str(base/'Shot-####'),
               '-s',str(start),'-e',str(end),'-j','1','-a']
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as blender:
        for line in blender.stdout:
            print(line.rstrip(), flush=True)
            if 'Saved:' in line and 'Shot-' in line:
                report('Grading '+line.split('Shot-')[-1].split('.')[0]+f' / {end}')
        if blender.wait():
            raise RuntimeError('Blender grade failed. See job.log')
    for i in indices:
        if not (base/shot(i)).is_file():
            raise RuntimeError('Missing compositor output '+shot(i))
    if strength:
        xy = np.stack(np.meshgrid(np.arange(size[1],dtype='f'),np.arange(size[0],dtype='f')),axis=2)
        frames = {}
        for i in indices:
            report(f'Stabilizing {i} / {end}')
            # Slide by one frame, avoiding repeated EXR decodes and unbounded memory.
            frames.pop(i-radius-1,None)
            for k in range(max(start,i-radius),min(end,i+radius)+1):
                if k in frames:
                    continue
                rgb = cv.imread(str(base/shot(k)), cv.IMREAD_UNCHANGED)
                if rgb is None or rgb.shape!=(*size,3) or rgb.dtype!=np.uint16:
                    raise RuntimeError('Expected 16-bit RGB PNG for '+shot(k))
                frames[k] = (rgb,*read_motion(plate(k),size))
            result = correct(i,frames,xy,radius,strength,config['protect'])
            if not cv.imwrite(str(final/shot(i)),result,[cv.IMWRITE_PNG_COMPRESSION,1]):
                raise IOError(shot(i))
    else:
        final = base
    report('Publishing')
    dest = folder/'Grade-stable'
    dest.mkdir(exist_ok=True)
    for i in indices:
        (final/shot(i)).replace(dest/shot(i))
    if strength:
        # Only the disposable unfiltered output of this job.
        for i in indices:
            (base/shot(i)).unlink()
    report(f'Ready for Edit • {start}–{end}')
    (job/'done').touch()


if __name__ == '__main__':
    path = Path(sys.argv[1]).resolve()
    try:
        render(path)
    except Exception as exc:
        traceback.print_exc()
        (path/'progress').write_text(str(exc))
        sys.exit(1)
