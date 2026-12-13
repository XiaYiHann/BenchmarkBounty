"""A deterministic score of dry bass drum, muted wood and brushed ticks."""
from pathlib import Path
import shutil
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RATE, FPS, FRAMES = 48000, 30, 1800
rng = np.random.default_rng(64)
audio = np.zeros((FRAMES * RATE // FPS, 2))


def hit(frame, gain, voice, pan=0.0):
    start = int(round(frame * RATE / FPS))
    length = {"drum": .75, "rim": .18, "brush": .14}[voice]
    t = np.arange(min(len(audio) - start, int(length * RATE))) / RATE
    if voice == "drum":
        phase = 2*np.pi*(60*t + .72*(1-np.exp(-t*43)))
        # The second partial keeps the beat audible on laptop speakers.
        signal = (np.sin(phase) + .40*np.sin(phase*1.94) + .14*np.sin(phase*3.16)) * np.exp(-8.7*t)
        signal *= 1-np.exp(-t*720)
    else:
        noise = np.convolve(rng.normal(size=len(t)), np.hanning(24)/5, mode="same")
        if voice == "brush":
            signal = noise * np.sin(np.linspace(0,np.pi,len(t)))**2
        else:
            signal = noise*np.exp(-145*t)
            for hz, amp in [(362,.62),(783,.30),(1574,.10)]:
                signal += amp*np.sin(2*np.pi*hz*rng.uniform(.97,1.03)*t)*np.exp(-59*t)
            signal *= 1-np.exp(-t*4900)
    audio[start:start+len(t)] += gain*signal[:,None]*np.array([1-pan,1+pan])


# Leave space around the question, then follow the beats of the demo.
for start, stop, level in [(0,270,.24),(270,600,.34),(600,960,.27),
                            (960,1320,.30),(1320,1590,.36),(1590,1800,.24)]:
    for i, frame in enumerate(range(start,stop,30)):
        if frame >= 1590:
            continue
        if i%4 != 3:
            hit(frame, level*(1.2 if i%4==0 else .83), "drum")
        if frame > 150 and i%4 != 2:
            hit(frame+15, .085, "rim", (-1)**i*.20)
        if i%4 == 3:
            hit(frame+7.5, .115, "rim", -.20)
            hit(frame+22.5, .07, "rim", .20)
    if start > 0:
        hit(start-4, .043, "brush", -.18)
    hit(start, .24, "rim")

# Match token ticks, rule switch, each audit step and the incentive split.
for f in (58,77,130,140,171,371,478,626,700,795,878,966,975,984,1098,1372,1436,1450,1610,1633):
    hit(f, .19, "rim")
for f in (371,700,878,1098,1590):
    hit(f, .39, "drum")
for f, gain in [(1635,.26),(1680,.18),(1725,.13),(1770,.07)]:
    hit(f, gain, "drum")

master = ROOT / "public/soundtrack.wav"
with wave.open(str(master), "wb") as wav:
    wav.setparams((2,2,RATE,0,"NONE","NONE"))
    wav.writeframes((audio * (23500 / np.max(np.abs(audio)))).astype("<i2").tobytes())
shutil.copyfile(master, ROOT / "render-work/public/soundtrack.wav")
