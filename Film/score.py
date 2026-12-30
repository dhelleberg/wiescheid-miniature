"""Original 48-second miniature for felt keys, strings and clockwork chimes."""
import numpy as np,wave
from pathlib import Path
from scipy.signal import fftconvolve, butter,sosfilt
sr=48000
rng=np.random.default_rng(8149)
track=np.zeros((sr*48,2))
def note(time,pitch,amp,duration=2.3,kind='felt',pan=0):
    start=round(time*sr)
    t=np.arange(min(round(sr*duration),len(track)-start))/sr
    f=440*2**((pitch-69)/12)
    ph=t*f*np.pi*2
    fade=np.clip((duration-t)/.16,0,1)
    if kind=='strings':
        y=(np.sin(ph*1.0018+.2)+np.sin(ph*.9986)+.38*np.sin(ph*2.002)+.16*np.sin(3*ph))*.46
        y*=np.sin(np.pi*t/duration)**1.35
    else:
        bell=kind=='bell'
        partials=[(1,1),(2.01,.26),(2.76,.12),(4.07,.095),(5.4,.035)] if bell else [(1,1),(2.001,.40),(3.004,.17),(4.011,.092),(5.017,.043)]
        y=sum(np.sin(a*ph)*k*np.exp(-t*(.86 if bell else 1.65)*a**.8) for a,k in partials)
        y*=(1-np.exp(-t*(340 if bell else 95)))
    track[start:start+len(t)]+=np.outer(y*amp*fade,np.sqrt([.5-.46*pan,.5+.46*pan]))
chords=[(38,57,62,66),(33,57,61,64),(35,54,59,62),(31,55,59,62),
 (40,55,59,66),(33,57,61,64),(38,54,57,62),(35,54,59,62),
 (31,55,59,62),(38,54,57,62),(40,55,59,64),(33,52,57,61),
 (35,54,59,62),(31,55,59,62),(33,57,61,64),(38,54,57,62)]
motif=[[69,74,76,78],[76,73,69],[71,74,78],[79,78,74,71],
 [76,79,83,81],[76,73,69],[74,78,81,78],[76,74,71],
 [71,74,78],[76,74,69],[67,71,76,78],[73,69,None],
 [74,78,81,83],[81,79,78,74],[76,73,69,76],[74]]
for i,((bass,a,b,c),tune) in enumerate(zip(chords,motif)):
    t=i*3+.07
    note(t,bass,.68,3.8,pan=-.12)
    for k,j in enumerate([a,b,c]):
        note(t+.035*k,j,.20,4.35,'strings',[-.7,.3,.74][k])
    if i<15:
        for j,key in enumerate([a,b,c,b,a,c,b]):
            note(t+(j+1)*.375+rng.uniform(-.015,.015),key,.13+.07*(j%2),1.85,pan=.48-.18*(j%3))
    for j,key in enumerate(tune):
        if not key: continue
        off=[.15,1.12,1.52,2.24][j] if len(tune)>3 else [.02,1.12,1.87][j]
        note(t+off,key,.58,3.45,pan=-.22)
        if i in (3,4,5,6,7,9,13,15) and j in (0,2):note(t+off+.018,key+12,.12,3.7,'bell',.56)
dry=track.copy()
for i in range(2):
    t=np.arange(3*sr)/sr
    impulse=sosfilt(butter(2,4200,fs=sr,output='sos'),rng.normal(size=len(t)))*np.exp(-2.6*t)*(t>.035)
    impulse/=np.linalg.norm(impulse)
    track[:,i]+=.24*fftconvolve(dry.mean(1),impulse)[:len(track)]
track[-sr*2:]*=np.linspace(1,0,sr*2)[:,None]**2
with wave.open(str(Path(__file__).parent/'Media/Abendrunde.wav'),'wb') as out:
    out.setparams((2,2,sr,0,'NONE','NONE'))
    out.writeframes((track*24500/np.max(np.abs(track))).astype('<i2').tobytes())
