#!/usr/bin/env python3
"""
Original local soundtrack & UI foley synthesizer for Benchmark Bounty promo.
120 BPM · 48.0 seconds (24 bars, 1440 frames @ 30fps) · 48 kHz Stereo 16-bit WAV.
Zero external audio assets — 100% deterministic DSP synthesis.
"""
import math
import os
import struct
import wave

try:
    import numpy as np
except ImportError:
    raise SystemExit("NumPy is required to synthesize audio quickly.")

SR = 48000
DURATION = 48.0
N_SAMPLES = int(SR * DURATION)
BPM = 120.0
BEAT_SEC = 60.0 / BPM  # 0.5s = 15 frames
BAR_SEC = BEAT_SEC * 4  # 2.0s = 60 frames
FPS = 30.0


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def add_stereo(buf_l, buf_r, start_sec, sig_l, sig_r=None, gain=1.0):
    if sig_r is None:
        sig_r = sig_l
    i0 = int(round(start_sec * SR))
    if i0 >= N_SAMPLES:
        return
    n = len(sig_l)
    if i0 < 0:
        sig_l = sig_l[-i0:]
        sig_r = sig_r[-i0:]
        n = len(sig_l)
        i0 = 0
    i1 = min(N_SAMPLES, i0 + n)
    length = i1 - i0
    if length <= 0:
        return
    buf_l[i0:i1] += sig_l[:length] * gain
    buf_r[i0:i1] += sig_r[:length] * gain


def synth_pad_chord(midis, dur_sec, attack=0.35, release=0.85, brightness=0.45):
    n = int(dur_sec * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.ones(n, dtype=np.float64)
    a_n = max(1, int(attack * SR))
    r_n = max(1, int(release * SR))
    if a_n < n:
        env[:a_n] = np.sin(np.linspace(0, math.pi / 2, a_n)) ** 1.4
    if r_n < n:
        env[-r_n:] *= np.cos(np.linspace(0, math.pi / 2, r_n)) ** 1.6

    l = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)
    for idx, m in enumerate(midis):
        f = midi_to_hz(m)
        detune = 1.0018 if idx % 2 == 0 else 0.9983
        ph_l = 2.0 * math.pi * f * t
        ph_r = 2.0 * math.pi * (f * detune) * t
        # Warm electric piano / felt harmonic profile
        w_l = (
            1.0 * np.sin(ph_l)
            + 0.28 * brightness * np.sin(2.0 * ph_l + 0.3)
            + 0.09 * brightness * np.sin(3.0 * ph_l + 0.8)
        )
        w_r = (
            1.0 * np.sin(ph_r)
            + 0.28 * brightness * np.sin(2.0 * ph_r + 0.5)
            + 0.09 * brightness * np.sin(3.0 * ph_r + 1.1)
        )
        pan = 0.38 + 0.24 * (idx / max(1, len(midis) - 1))
        l += w_l * (1.0 - pan * 0.4)
        r += w_r * (0.6 + pan * 0.4)
    scale = 1.0 / max(1.0, len(midis) * 0.72)
    return l * env * scale, r * env * scale


def synth_sub_bass(midi, dur_sec):
    n = int(dur_sec * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    env = np.minimum(1.0, t / 0.025) * np.exp(-t * 1.15)
    # Soft fade out tail
    tail = min(n, int(0.06 * SR))
    if tail > 0:
        env[-tail:] *= np.linspace(1.0, 0.0, tail)
    sig = np.sin(2.0 * math.pi * f * t) + 0.16 * np.sin(4.0 * math.pi * f * t)
    sig = np.tanh(sig * 1.15) * env
    return sig, sig


def synth_pluck(midi, dur_sec=0.42, pan=0.5, bright=1.0):
    n = int(dur_sec * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    # Glass marimba / crisp FM pluck
    mod_env = np.exp(-t * 24.0) * 1.15 * bright
    mod = mod_env * np.sin(2.0 * math.pi * (f * 2.0) * t)
    carrier = np.sin(2.0 * math.pi * f * t + mod) + 0.22 * np.sin(
        2.0 * math.pi * (f * 3.0) * t
    ) * np.exp(-t * 18.0)
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * 8.5)
    sig = carrier * env
    l_gain = math.cos(pan * math.pi / 2.0)
    r_gain = math.sin(pan * math.pi / 2.0)
    return sig * l_gain, sig * r_gain


def synth_kick(soft=False):
    dur = 0.24
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f0 = 96.0 if soft else 118.0
    f1 = 44.0
    freq = f1 + (f0 - f1) * np.exp(-t * 36.0)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    env = np.minimum(1.0, t / 0.003) * np.exp(-t * (14.0 if soft else 11.5))
    click = np.exp(-t * 240.0) * (0.08 if soft else 0.18) * np.sin(2 * math.pi * 1600 * t)
    sig = np.tanh((np.sin(phase) + click) * 1.25) * env
    return sig, sig


def synth_hat(rng, accent=False):
    dur = 0.055 if accent else 0.032
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.standard_normal(n)
    # 2nd-order difference high-pass for silky crisp air
    hp = np.diff(noise, n=2, prepend=[0.0, 0.0])
    env = np.minimum(1.0, t / 0.0015) * np.exp(-t * (55.0 if accent else 95.0))
    sig = hp * env * 0.28
    return sig * 0.9, sig * 1.1


def synth_rim():
    dur = 0.06
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = (
        np.sin(2.0 * math.pi * 920.0 * t) * 0.65
        + np.sin(2.0 * math.pi * 1680.0 * t) * 0.35
    ) * np.exp(-t * 90.0)
    return sig * 1.05, sig * 0.85


def synth_whoosh(rng, dur_sec=0.45, up=True):
    n = int(dur_sec * SR)
    t = np.arange(n, dtype=np.float64) / SR
    x = t / dur_sec
    noise = rng.standard_normal(n)
    # Smooth moving average low-pass + gentle resonant tone
    kernel = np.ones(18) / 18.0
    smooth = np.convolve(noise, kernel, mode="same")
    env = np.sin(math.pi * x) ** 1.8
    f = (220.0 + 420.0 * x) if up else (540.0 - 340.0 * x)
    phase = 2.0 * math.pi * np.cumsum(f) / SR
    tone = np.sin(phase) * 0.14
    sig = (smooth * 0.55 + tone) * env
    pan_l = np.cos(x * math.pi / 2.0) * 0.65 + 0.35
    pan_r = np.sin(x * math.pi / 2.0) * 0.65 + 0.35
    return sig * pan_l, sig * pan_r


def synth_ui_tick(freq=1320.0):
    dur = 0.038
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = (
        np.sin(2.0 * math.pi * freq * t)
        + 0.3 * np.sin(2.0 * math.pi * freq * 1.5 * t)
    ) * np.minimum(1.0, t / 0.001) * np.exp(-t * 110.0)
    return sig, sig


def synth_stamp():
    dur = 0.28
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    body = np.sin(2.0 * math.pi * (82.0 * np.exp(-t * 10.0) + 48.0) * t) * np.exp(-t * 16.0)
    chime = (
        np.sin(2.0 * math.pi * midi_to_hz(74) * t) * 0.35
        + np.sin(2.0 * math.pi * midi_to_hz(81) * t) * 0.28
    ) * np.exp(-t * 10.5)
    sig = body * 0.85 + chime * 0.45
    return sig, sig


def add_simple_reverb(buf_l, buf_r, wet=0.22):
    out_l = buf_l.copy()
    out_r = buf_r.copy()
    taps = [
        (int(0.037 * SR), 0.36, True),
        (int(0.071 * SR), 0.27, False),
        (int(0.113 * SR), 0.20, True),
        (int(0.173 * SR), 0.14, False),
        (int(0.241 * SR), 0.09, True),
    ]
    rev_l = np.zeros_like(buf_l)
    rev_r = np.zeros_like(buf_r)
    for d, g, cross in taps:
        if cross:
            rev_l[d:] += buf_r[:-d] * g
            rev_r[d:] += buf_l[:-d] * g
        else:
            rev_l[d:] += buf_l[:-d] * g
            rev_r[d:] += buf_r[:-d] * g
    # Soften reverb highs
    rev_l[1:] = 0.65 * rev_l[1:] + 0.35 * rev_l[:-1]
    rev_r[1:] = 0.65 * rev_r[1:] + 0.35 * rev_r[:-1]
    return out_l + rev_l * wet, out_r + rev_r * wet


def main():
    rng = np.random.default_rng(20261213)
    buf_l = np.zeros(N_SAMPLES, dtype=np.float64)
    buf_r = np.zeros(N_SAMPLES, dtype=np.float64)

    # 24 bars @ 120 BPM (2.0s per bar = 48.0s total)
    # Chord progression in D minor / F major (mature, architectural, resolving to warm Dmaj9 at finale)
    chords = [
        # Bars 0-3 (Act 1: The Paradox, 0-8s) - tense minimalist Dm9 -> Csus2 -> BbMaj7 -> A7sus4
        (0, [50, 57, 60, 64, 69], 38, 0.38),
        (2, [46, 53, 57, 60, 65], 34, 0.42),
        # Bars 4-6 (Act 2: Brand Question, 8-13s) - spacious Fmaj7 -> Cadd9
        (4, [48, 53, 57, 60, 64], 41, 0.48),
        (6, [48, 55, 60, 62, 67], 36, 0.50),
        # Bars 7-10 (Act 3: Real Archive Funnel, 13-21s) - analytical pulse Dm9 -> BbMaj7 -> Fmaj7 -> C
        (7, [50, 57, 60, 64, 69], 38, 0.52),
        (9, [46, 53, 57, 62, 65], 34, 0.55),
        # Bars 11-13 (Act 4: Local Score Shift, 21-27s) - uplifting Gm9 -> Fmaj9 -> C6
        (11, [43, 50, 55, 58, 62], 43, 0.58),
        (12.5, [48, 53, 57, 60, 67], 41, 0.62),
        # Bars 14-17 (Act 5: Anti-Spam Bounty, 27-35s) - crisp kinetic Dm9 -> BbMaj7 -> C9 -> Dm9
        (14, [50, 57, 60, 64, 69], 38, 0.55),
        (16, [46, 53, 57, 62, 67], 34, 0.58),
        # Bars 18-20 (Act 6: Cryptographic Proof, 35-42s) - authoritative Fmaj7 -> Csus4 -> BbMaj7
        (18, [48, 53, 57, 60, 64], 41, 0.50),
        (19.5, [46, 53, 57, 60, 67], 34, 0.48),
        # Bars 21-24 (Act 7: Grand Finale, 42-48s) - luminous open Dadd9/A resolution
        (21, [50, 57, 62, 66, 69, 74], 38, 0.56),
    ]

    for i, (bar_start, notes, bass_midi, bright) in enumerate(chords):
        next_bar = chords[i + 1][0] if i + 1 < len(chords) else 24.0
        dur = (next_bar - bar_start) * BAR_SEC + 0.35
        start_s = bar_start * BAR_SEC
        pl, pr = synth_pad_chord(
            notes,
            dur,
            attack=0.28 if bar_start > 0 else 0.12,
            release=1.2 if i == len(chords) - 1 else 0.65,
            brightness=bright,
        )
        add_stereo(buf_l, buf_r, start_s, pl, pr, gain=0.22)

        # Warm sub bass pulse on bar downbeat (and mid-bar when active)
        if bar_start < 21:
            bl, br = synth_sub_bass(bass_midi, min(1.85, (next_bar - bar_start) * BAR_SEC))
            add_stereo(buf_l, buf_r, start_s, bl, br, gain=0.26)
            if (next_bar - bar_start) >= 1.9 and bar_start >= 6:
                bl2, br2 = synth_sub_bass(bass_midi, 0.95)
                add_stereo(buf_l, buf_r, start_s + 2.0 * BEAT_SEC, bl2, br2, gain=0.18)
        else:
            bl, br = synth_sub_bass(bass_midi, 4.5)
            add_stereo(buf_l, buf_r, start_s, bl, br, gain=0.22)

    # Rhythm & percussive momentum (96 beats total)
    for beat in range(96):
        t_s = beat * BEAT_SEC
        bar = beat // 4
        b_in_bar = beat % 4

        # Kick: subtle in Act 1 (bars 2-3), pause in Act 2 first half, driving clean 4/4 in Acts 3-6, open in Act 7
        if (2 <= bar < 4 and b_in_bar in (0, 2)) or (
            7 <= bar < 21 and b_in_bar in (0, 2)
        ):
            kl, kr = synth_kick(soft=(bar < 7 or bar >= 18))
            add_stereo(buf_l, buf_r, t_s, kl, kr, gain=0.30 if bar >= 7 else 0.22)

        # Minimal woody rim click on 2 & 4 in Acts 3-5
        if 7 <= bar < 18 and b_in_bar in (1, 3):
            rl, rr = synth_rim()
            add_stereo(buf_l, buf_r, t_s, rl, rr, gain=0.13)

        # Crisp micro-hats on off-beat 8ths during energetic sections
        if (2 <= bar < 4) or (7 <= bar < 20):
            hl, hr = synth_hat(rng, accent=(b_in_bar % 2 == 1))
            add_stereo(buf_l, buf_r, t_s + BEAT_SEC * 0.5, hl, hr, gain=0.11)
            if 7 <= bar < 18:
                hl2, hr2 = synth_hat(rng, accent=False)
                add_stereo(buf_l, buf_r, t_s + BEAT_SEC * 0.25, hl2, hr2, gain=0.05)

    # Analytical glass-marimba arpeggio motif (subtle, melodic, zero clutter)
    arp_motif = [69, 72, 74, 76, 74, 72, 69, 67]  # A4 C5 D5 E5 D5 C5 A4 G4
    for step in range(int(42.0 / (BEAT_SEC * 0.5))):
        t_s = step * (BEAT_SEC * 0.5)
        bar = t_s / BAR_SEC
        # Active in Act 1 second half, Act 3, Act 4, Act 5, gentle in Act 6
        if (2.25 <= bar < 4.0) or (6.5 <= bar < 20.5):
            if step % 2 == 0 or (7.0 <= bar < 17.5 and step % 4 == 3):
                note = arp_motif[step % len(arp_motif)]
                if 11.0 <= bar < 14.0:
                    note += 2  # lift for score shift
                pan = 0.28 + 0.44 * ((step % 4) / 3.0)
                pl, pr = synth_pluck(note, dur_sec=0.38, pan=pan, bright=0.85)
                gain = 0.095 if bar < 18 else 0.065
                add_stereo(buf_l, buf_r, t_s, pl, pr, gain=gain)

    # Frame-exact UI Foley & Story Accents (100% synced to Remotion frames!)
    def frame_s(f: int) -> float:
        return f / FPS

    # f=45: letter 'd' highlight ping
    p1, p2 = synth_pluck(81, dur_sec=0.55, pan=0.55, bright=1.3)
    add_stereo(buf_l, buf_r, frame_s(45), p1, p2, gain=0.22)

    # f=90: 0/16 red stamp thud
    k1, k2 = synth_kick(soft=False)
    add_stereo(buf_l, buf_r, frame_s(90), k1, k2, gain=0.42)

    # f=135: 0/16 -> 16/16 electric lime wave sweep + uplifting chord
    w1, w2 = synth_whoosh(rng, dur_sec=0.45, up=True)
    add_stereo(buf_l, buf_r, frame_s(130), w1, w2, gain=0.22)
    for k, m in enumerate([69, 74, 76, 81]):
        pl, pr = synth_pluck(m, dur_sec=0.65, pan=0.25 + k * 0.17, bright=1.1)
        add_stereo(buf_l, buf_r, frame_s(135 + k * 4), pl, pr, gain=0.18)

    # Scene transition soft whooshes
    for f_tr in [234, 384, 624, 804, 1044, 1254]:
        wl, wr = synth_whoosh(rng, dur_sec=0.38, up=(f_tr != 234))
        add_stereo(buf_l, buf_r, frame_s(f_tr), wl, wr, gain=0.16)

    # f=300: Benchmark Bounty lockup chime
    for k, m in enumerate([74, 81]):
        pl, pr = synth_pluck(m, dur_sec=0.85, pan=0.4 + k * 0.2, bright=1.0)
        add_stereo(buf_l, buf_r, frame_s(300 + k * 3), pl, pr, gain=0.20)

    # Act 3 funnel ticks: 8,000 -> 5,709 -> 84
    for idx, f_hit in enumerate([408, 432, 456, 510]):
        tl, tr = synth_ui_tick(980.0 + idx * 180.0)
        add_stereo(buf_l, buf_r, frame_s(f_hit), tl, tr, gain=0.17)

    # Act 4 score lock-in chime (78.75%)
    for k, m in enumerate([74, 78, 81]):
        pl, pr = synth_pluck(m, dur_sec=0.7, pan=0.35 + k * 0.15, bright=1.15)
        add_stereo(buf_l, buf_r, frame_s(705 + k * 4), pl, pr, gain=0.17)

    # Act 5 ledger 5-row ticks (Nova +70, Atlas 0, Atlas 0, Iris +15, Orion +15)
    ledger_hits = [(840, 1320.0), (885, 880.0), (925, 660.0), (965, 1180.0), (995, 1480.0)]
    for f_hit, freq in ledger_hits:
        tl, tr = synth_ui_tick(freq)
        add_stereo(buf_l, buf_r, frame_s(f_hit), tl, tr, gain=0.19)

    # Act 6 cryptographic certificate verification stamp (f=1095)
    sl, sr = synth_stamp()
    add_stereo(buf_l, buf_r, frame_s(1095), sl, sr, gain=0.35)

    # Act 7 finale crystalline bloom (f=1266)
    for k, m in enumerate([62, 69, 74, 78, 86]):
        pl, pr = synth_pluck(m, dur_sec=1.35, pan=0.2 + k * 0.15, bright=0.9)
        add_stereo(buf_l, buf_r, frame_s(1266 + k * 4), pl, pr, gain=0.14)

    # Add cohesive studio reverb
    buf_l, buf_r = add_simple_reverb(buf_l, buf_r, wet=0.22)

    # Smooth intro fade-in (0.15s) and finale fade-out (2.0s)
    fi = int(0.15 * SR)
    fo = int(2.2 * SR)
    buf_l[:fi] *= np.linspace(0.0, 1.0, fi)
    buf_r[:fi] *= np.linspace(0.0, 1.0, fi)
    buf_l[-fo:] *= np.cos(np.linspace(0.0, math.pi / 2.0, fo)) ** 1.5
    buf_r[-fo:] *= np.cos(np.linspace(0.0, math.pi / 2.0, fo)) ** 1.5

    # Soft mastering limiter & normalize to -1.5 dBFS
    buf_l = np.tanh(buf_l * 1.15)
    buf_r = np.tanh(buf_r * 1.15)
    peak = max(float(np.max(np.abs(buf_l))), float(np.max(np.abs(buf_r))), 1e-6)
    target = 0.84
    buf_l = buf_l * (target / peak)
    buf_r = buf_r * (target / peak)

    interleaved = np.empty(N_SAMPLES * 2, dtype=np.int16)
    interleaved[0::2] = np.clip(buf_l * 32767.0, -32768, 32767).astype(np.int16)
    interleaved[1::2] = np.clip(buf_r * 32767.0, -32768, 32767).astype(np.int16)

    out_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "public",
        "soundtrack.wav",
    )
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())

    rms = math.sqrt(float(np.mean(0.5 * (buf_l**2 + buf_r**2))))
    print(f"Generated {out_path} ({DURATION:.1f}s, {SR}Hz stereo, peak={target:.2f}, rms={rms:.3f})")


if __name__ == "__main__":
    main()
