"""Original upbeat electronic montage cue and ten-second H.264/AAC film."""
import math, wave, subprocess, sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];RATE=44100;DURATION=10;N=RATE*DURATION
rng=np.random.default_rng(672)
music=np.zeros((N,2),dtype=np.float64);drums=np.zeros_like(music)
def add(target,signal,start,gain=1,pan=0):
    a=round(start*RATE)
    if a>=N:return
    signal=signal[:N-a]*gain
    target[a:a+len(signal),0]+=signal*math.sqrt((1-pan)/2)
    target[a:a+len(signal),1]+=signal*math.sqrt((1+pan)/2)
def timeline(duration):return np.arange(round(duration*RATE))/RATE
def freq(midi):return 440*2**((midi-69)/12)
def bright(midi,duration,kind='pluck'):
    t=timeline(duration);f=freq(midi)
    if kind=='bass':
        signal=np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)+.09*np.sin(6*np.pi*f*t)
        env=(1-np.exp(-t*300))*np.exp(-t*4)*np.clip((duration-t)/.07,0,1)
    else:
        signal=sum(np.sin(2*np.pi*f*k*t+.08*k)/k**1.6 for k in range(1,7))
        signal+=.2*np.sin(2*np.pi*f*1.004*t)
        env=(1-np.exp(-t*170))*np.exp(-t*(5 if kind=='pluck' else 2.5))*np.clip((duration-t)/.1,0,1)
    return signal*env
beat=.5
# Four-bar pop progression followed by a two-second resolution.
chords=[([60,64,67,71],36),([59,62,67,69],31),([57,60,64,67],33),([57,60,65,69],29),([60,64,67,72],36)]
for bar,(chord,bass) in enumerate(chords):
    start=bar*2
    for step in [0,.75,1.5,2.5,3.25]:
        for index,pitch in enumerate(chord):add(music,bright(pitch,1,'chord'),start+step*beat,.08,(-.55,.55,-.25,.25)[index])
    for step in [0,1,1.75,2.5,3]:add(music,bright(bass,.4,'bass'),start+step*beat,.36)
melodies=[[76,79,83,79,76,74,72,74],[74,79,81,79,74,71,74,79],[76,79,81,84,81,79,76,72],[77,81,84,81,79,77,76,74],[76,79,84,79]]
for bar,notes in enumerate(melodies):
    for i,pitch in enumerate(notes):add(music,bright(pitch,.7),bar*2+i*.25,.085 if i%2 else .12,(-.18 if i%2 else .18))
# Gentle stereo delays on the melodic bus, before the kick-driven ducking.
original=music.copy()
for seconds,gain in [(.375,.19),(.75,.075)]:
    n=round(seconds*RATE);music[n:]+=original[:-n,::-1]*gain
phase=(np.arange(N)/RATE)%beat
music*= (1-.57*np.exp(-phase*15))[:,None]
for b in range(19):
    t=timeline(.36);f=48+110*np.exp(-t*45);angle=2*np.pi*np.cumsum(f)/RATE
    kick=np.sin(angle)*np.exp(-t*12)+rng.normal(0,1,len(t))*np.exp(-t*650)*.16
    add(drums,kick,b*beat,.85)
    if b%2:
        t=timeline(.25);noise=rng.normal(0,1,len(t));noise-=np.convolve(noise,np.ones(23)/23,'same')
        env=sum(np.where(t>=delay,np.exp(-np.maximum(0,t-delay)*rate),0) for delay,rate in [(0,110),(.012,110),(.025,23)])
        clap=noise*env*.19+np.sin(2*np.pi*185*t)*np.exp(-t*28)*.13
        add(drums,clap,b*beat,.56)
for h in range(38):
    t=timeline(.095 if h%2 else .055);noise=rng.normal(0,1,len(t));noise-=np.convolve(noise,np.ones(9)/9,'same')
    hat=noise*np.exp(-t*(38 if h%2 else 65))
    add(drums,hat,h*.25,.055 if h%2 else .045,.3 if h%2 else -.3)
# Short rising texture into the second phrase, and a clean ending chord.
t=timeline(.45);noise=rng.normal(0,1,len(t));noise-=np.convolve(noise,np.ones(27)/27,'same')
add(drums,noise*(t/.45)**2,3.55,.04,-.2)
for pitch in [60,64,67,72,84]:add(music,bright(pitch,1.0,'chord'),9,.09)
mix=music+drums
mix=np.tanh(mix*1.3)
envelope=np.minimum(np.arange(N)/(RATE*.025),1)*np.minimum((N-np.arange(N))/(RATE*.4),1)
mix*=envelope[:,None];mix*=.88/max(.001,np.max(np.abs(mix)))
audio=ROOT/'output/web-tour-music.wav'
with wave.open(str(audio),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE);w.writeframes((mix*32767).astype('<i2').tobytes())
if '--audio-only' in sys.argv:sys.exit(0)
folder=ROOT/'output/web-tour-frames-rectangular'
files=list(folder.glob('*.png'))
if len(files)!=240:raise SystemExit(f'Need all 240 rendered frames, found {len(files)}.')
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','warning','-framerate','24','-i',str(folder/'%04d.png'),'-i',str(audio),'-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-af','loudnorm=I=-16:TP=-1.5:LRA=8','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t','10',str(ROOT/'website/public/media/tour.mp4')],check=True)
print('Finished ten-second tour with original upbeat electronic montage soundtrack.')
