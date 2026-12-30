"""Resumable Cycles sequence and 10-bit HEVC export, run by the two Finder launchers."""
from pathlib import Path
import json,shutil,struct,subprocess,sys,datetime
HERE=Path(__file__).resolve().parent
FPS=48
COUNT=48*FPS
WIDTH,HEIGHT=3840,2160
BLENDER='/Applications/Blender.app/Contents/MacOS/Blender'

def check_png(p):
    with p.open('rb') as f:
        header=f.read(26)
        if len(header)<26 or header[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',header[16:24])!=(WIDTH,HEIGHT):
            return False
        f.seek(-12,2)
        return f.read()==b'\0\0\0\0IEND\xaeB`\x82'

def inspect(folder,repair=False):
    missing=[]
    for i in range(1,COUNT+1):
        p=folder/f'Wiescheid-{i:04d}.png'
        if not p.exists():
            missing.append(i)
        elif not check_png(p):
            if repair and p.stat().st_size==0:
                backup=p.with_suffix('.empty-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
                p.rename(backup)
                missing.append(i)
            else:
                raise SystemExit(f'Incomplete or wrong size: {p}. Move that frame aside and resume with Render-4K.command.')
    return missing

def encode(folder,movie):
    tmp=movie.with_suffix('.partial.mp4')
    subprocess.run(['ffmpeg','-hide_banner','-v','warning','-stats','-xerror','-n',
        '-framerate',str(FPS),'-start_number','1','-i',str(folder/'Wiescheid-%04d.png'),
        '-frames:v',str(COUNT),'-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p10le',
        '-c:v','libx265','-preset','fast','-crf','16','-tag:v','hvc1','-pix_fmt','yuv420p10le',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-metadata','title=Wiescheid • Panoramaflug','-movflags','+faststart',str(tmp)],check=True)
    spec=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=nb_frames,width,height,r_frame_rate,pix_fmt','-of','json',str(tmp)]))['streams'][0]
    if (spec['width'],spec['height'],spec['r_frame_rate'],int(spec['nb_frames']),spec['pix_fmt'])!=(WIDTH,HEIGHT,f'{FPS}/1',COUNT,'yuv420p10le'):
        raise SystemExit(f'Unexpected movie properties. Check {tmp}: {spec}')
    tmp.rename(movie)
    print('Saved',movie,flush=True)

def main():
    folder=HERE/'frames'
    folder.mkdir(exist_ok=True)
    author=HERE.parent/'Wiescheid-Panoramaflug.blend'
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        raise SystemExit('Install FFmpeg before starting this command.')
    render=sys.argv[1:]==['render']
    missing=inspect(folder,render)
    if render and missing:
        print(f'{len(missing)} of {COUNT} frames left. Keep this window open. Ctrl-C stops the render.',flush=True)
        subprocess.run([BLENDER,'-b','--disable-autoexec',str(author),'-o',str(folder/'Wiescheid-####'),
                        '-s','1','-e',str(COUNT),'-j','1','-a'],check=True)
        missing=inspect(folder)
    if missing:
        raise SystemExit(f'{len(missing)} frames missing, starting at {missing[0]}. Run Render-4K.command first.')
    movie=HERE/'Wiescheid-Panoramaflug-4K.mp4'
    if movie.exists() or movie.with_suffix('.partial.mp4').exists():
        movie=HERE/('Wiescheid-Panoramaflug-4K-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.mp4')
    encode(folder,movie)

if __name__=='__main__':
    main()
