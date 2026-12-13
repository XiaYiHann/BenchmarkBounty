"""Original dry percussion score, 1800 frames at 30 fps. Requires NumPy."""
import wave
from pathlib import Path
import shutil
import numpy as np

root = Path(__file__).resolve().parents[1]
rate = 48000
rng = np.random.default_rng(64)
mix = np.zeros((60*rate, 2))

def strike(at, level, low=False, pan=0.0):
    start = round(at*rate)
    t = np.arange(min(len(mix)-start, int(rate*(.65 if low else .095))))/rate
    if low:
        phase = 2*np.pi*(61*t + .68*(1-np.exp(-t*45)))
        sound = (np.sin(phase)+.27*np.sin(phase*1.96))*np.exp(-10*t)
    else:
        # Filtered bristle attack with short, inharmonic wooden resonances.
        noise = np.convolve(rng.normal(size=len(t)), np.hanning(22)/5, mode="same")
        sound = noise*np.exp(-135*t)
        for hz, amp in [(459,.48),(813,.24),(1487,.13)]:
            sound += amp*np.sin(2*np.pi*hz*rng.uniform(.96,1.04)*t)*np.exp(-85*t)
    sound *= level*(1-np.exp(-t*(580 if low else 5200)))
    mix[start:start+len(t)] += sound[:,None]*np.array([1-pan,1+pan])

for i in range(54):
    strike(i, .42 if i%4==0 else .28, True)
    if i%4!=3:
        strike(i+.5, .13, pan=.24*(-1)**i)
    if i%4==2:
        strike(i+.75,.064,pan=-.27)
for at in [0, .53, 1.07, 2.2, 4.5, 9, 12.75, 17, 22, 26, 29.5, 34, 38.75, 40.8, 42.7, 46, 48.8, 54, 55.4]:
    strike(at,.27)
    strike(at+.065,.09,pan=.22)
for at in [54,55.5,57,58.5]:
    strike(at,(60-at)*.071,True)
path = root/"public/soundtrack.wav"
with wave.open(str(path),"wb") as wav:
    wav.setparams((2,2,rate,0,"NONE","NONE"))
    wav.writeframes((mix*(24500/np.max(np.abs(mix)))).astype("<i2").tobytes())
shutil.copyfile(path,root/"render-work/public/soundtrack.wav")
