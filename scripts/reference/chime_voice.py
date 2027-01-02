#!/usr/bin/env python3
"""The app's metal voice, in Python: the same arithmetic as ChimeVoices.swift, so the
synth can be rendered offline and held against recordings of real chimes.

A strike is a handful of damped sines, one per bending mode of the tube and per
polarisation, and a few milliseconds of shaped noise for the contact itself. What each
mode's frequency, level and ring time are comes from laws fitted to 113 recorded strikes
of five real chime sets (see README.md here); `MATERIALS` holds one fit per kind of set.

    python3 chime_voice.py --out renders/ --pitch 1565 --velocity 0.3 0.6 1 --material 0
"""
import argparse
import math
import os
import wave

import numpy as np

EULER = [1.0, 2.7565, 5.4039, 8.9330, 13.3443, 18.6379]        # free-free beam, mode n over mode 1
BETA = [4.7300, 7.8532, 10.9956, 14.1372, 17.2788, 20.4204]    # its wavenumbers × length
FLATTEN = [0.0, 3.3e-5, 7.0e-5, 1.35e-4, 2.2e-4, 3.2e-4]       # per Hz of pitch: a short, thick tube's upper modes fall flat


class Material:
    def __init__(self, name, **kw):
        self.name = name
        self.ring = 8.5           # the fundamental's T60 at 1565 Hz, seconds
        self.ring_slope = 1.3     # T60 ∝ pitch^-slope
        self.ring_cap = 22.0      # and never longer than this
        self.upper_ft = [2000.0, 1500.0, 1700.0]   # modes 2, 3 and the rest: frequency × T60
        self.tilt = -0.55         # upper modes' level ∝ (f / pitch)^tilt
        self.upper_db = 2.0       # and this many dB on top
        self.contact = 7000.0     # the contact's corner at a full strike, Hz: above it a mode is struck 12 dB/octave weaker
        self.contact_vel = 0.6    # how far the corner falls with the strike's level
        self.strike = (0.40, 0.58)  # where along the tube the clapper lands: each tube has its own place in this span
        self.strike_jitter = 0.015
        self.fund_floor = 0.35    # the fundamental's mode shape never counts as less than this
        self.split = (0.003, 0.006)       # the fundamental's two polarisations, as a fraction of its frequency
        self.upper_split = (0.015, 0.021)  # the upper modes'
        self.twin_db = (-28.0, -16.0)     # the second polarisation's level against the first
        self.click_db = -14.0     # the contact noise against the fundamental at a full strike
        self.click_ms = 35.0      # its time to -60 dB
        self.click_step = 1.0     # its playback rate: above 1 brighter
        self.level = 1.0
        for k, v in kw.items():
            if not hasattr(self, k):
                raise KeyError(k)
            setattr(self, k, v)


MATERIALS = [
    # The tuned aluminium sets (G6 to F7 and the green chime): a near-pure fundamental that
    # rings for seconds, under upper modes that are loud for a tenth of a second
    Material('Pure'),
    # The single silver chime: its two polarisations sit a sixth apart, so every upper mode
    # is a pair, and the pairs ring on for most of a second
    Material('Silver', ring=4.0, ring_slope=1.2, ring_cap=14.0, upper_ft=[2800.0, 2200.0, 2600.0], tilt=-0.5, upper_db=-6.0,
             contact=10000.0, strike=(0.18, 0.30), split=(0.002, 0.004), upper_split=(0.14, 0.17), twin_db=(-8.0, -1.0),
             click_db=-10.0, click_ms=45.0, click_step=1.3, level=0.8),
    # The large "bassy" tubes: struck near the fundamental's node, so the second and third
    # modes carry the strike and the fundamental is the quiet hum under them
    Material('Bright', ring=3.6, ring_slope=1.0, ring_cap=12.0, upper_ft=[3000.0, 2300.0, 1500.0], tilt=0.4, upper_db=0.0,
             contact=7500.0, contact_vel=0.3, strike=(0.19, 0.25), strike_jitter=0.02, fund_floor=0.22,
             upper_split=(0.004, 0.012), twin_db=(-14.0, -4.0), click_db=-12.0, click_ms=30.0, level=0.55),
    # The small pink set: thin tubes that are over in a second, with a rattle at the strike
    Material('Tinkle', ring=2.2, ring_slope=1.0, ring_cap=5.0, upper_ft=[3000.0, 2000.0, 2200.0], tilt=-0.8, upper_db=3.0,
             contact=14000.0, strike=(0.22, 0.34), upper_split=(0.004, 0.009), twin_db=(-14.0, -4.0),
             click_db=0.0, click_ms=60.0, click_step=1.4, level=0.7),
]


def frac_hash(x, salt):
    """A fixed number in 0..1 for a tube's pitch: the same tube is the same tube every strike."""
    v = math.sin(x * 12.9898 + salt * 78.233) * 43758.5453
    return v - math.floor(v)


def mode_shape(n, xi):
    """Free-free beam mode n (0-based) at fraction xi of the length; rms 1 along the tube, 2 at the ends."""
    b = BETA[n]
    end = 1.0 if n % 2 == 0 else -1.0
    return math.cos(b * xi) - math.sin(b * xi) + math.exp(-b * xi) + end * math.exp(-b * (1 - xi))


def ratio(n, pitch):
    return EULER[n] / (1 + FLATTEN[n] * pitch)


def strike_level(velocity):
    """The app's loudness curve: strike velocity 0..1 to the fundamental's level, 0..1."""
    v = min(1.0, max(0.0, velocity))
    return (0.05 + 0.95 * v ** 2.2) * v ** 0.6


def strike_modes(pitch, velocity, mat, sr=48000.0, brightness=1.0, sustain=1.0, rand=np.random.random):
    """One strike as (frequency, amplitude, decay per second) rows, the click's (amplitude, decay, step)
    and the modes' rise time."""
    lev = strike_level(velocity)
    a1 = 0.4875 * lev * mat.level
    xi = mat.strike[0] + (mat.strike[1] - mat.strike[0]) * frac_hash(pitch, 1) + (rand() * 2 - 1) * mat.strike_jitter
    twin_db = mat.twin_db[0] + (mat.twin_db[1] - mat.twin_db[0]) * frac_hash(pitch, 2) + (rand() * 2 - 1) * 3
    twin = 10 ** (twin_db / 20)
    fc = max(0.5 * pitch, mat.contact * lev ** mat.contact_vel)
    rise = max(0.0002, min(0.002, 0.6 / fc))   # the contact's own length: a soft strike's modes come up slower

    def struck(f):
        return 1 / (1 + (f / fc) ** 2)

    t1 = sustain / (1 / mat.ring_cap + 1 / (mat.ring * (1565.0 / pitch) ** mat.ring_slope))
    shape1 = max(mat.fund_floor, abs(mode_shape(0, xi)))
    top = min(18000.0, 0.45 * sr)
    out = []
    for n in range(6):
        f = pitch * ratio(n, pitch)
        if f > top:
            break
        if n == 0:
            amp, t60 = a1, t1
            split = mat.split[0] + (mat.split[1] - mat.split[0]) * frac_hash(pitch, 3)
        else:
            shape = min(2.0, max(0.08, abs(mode_shape(n, xi)))) / shape1
            amp = a1 * shape * (f / pitch) ** mat.tilt * 10 ** (mat.upper_db / 20) * struck(f) / struck(pitch) * brightness
            t60 = min(t1, sustain * mat.upper_ft[min(n, 3) - 1] / f)
            split = mat.upper_split[0] + (mat.upper_split[1] - mat.upper_split[0]) * frac_hash(pitch, 3 + n)
        if amp < 2e-5:
            continue
        out.append((f, amp, 6.908 / t60))
        f2 = f * (1 + split)
        if amp * twin >= 2e-5 and f2 < top:
            out.append((f2, amp * twin, 6.908 / (t60 * 0.9)))
    click = None
    if mat.click_db > -60 and brightness > 0:
        c = a1 * 10 ** (mat.click_db / 20) * lev ** 0.7 * brightness
        if c >= 2e-5:
            click = (c, 6.908 / (mat.click_ms / 1000), mat.click_step * (0.7 + 0.3 * lev ** 0.3))
    return out, click, rise


_noise = None


def click_table(sr=48000.0, n=8192):
    """The contact noise the synth plays a stretch of: white noise through a 2.5 kHz highpass."""
    global _noise
    if _noise is None:
        rng = np.random.default_rng(7)
        x = rng.uniform(-1, 1, n)
        y = np.zeros(n)
        a = math.exp(-2 * math.pi * 2500.0 / 48000.0)
        lp = 0.0
        for i in range(n):
            lp = lp * a + x[i] * (1 - a)
            y[i] = x[i] - lp
        _noise = y / np.sqrt((y ** 2).mean())
    return _noise


def render(pitch, velocity, mat, seconds=4.0, sr=48000, **kw):
    modes, click, rise = strike_modes(pitch, velocity, mat, sr, **kw)
    t = np.arange(int(seconds * sr)) / sr
    out = np.zeros(len(t))
    nr = max(1, int(rise * sr))
    ramp = np.ones(len(t))
    ramp[:nr] = 0.5 * (1 - np.cos(np.pi * (np.arange(nr) + 1) / nr))
    for f, a, d in modes:
        out += a * np.exp(-d * t) * np.sin(2 * np.pi * f * t) * ramp
    if click:
        c, d, step = click
        tab = click_table(sr)
        pos = (np.arange(len(t)) * step * 48000.0 / sr)
        keep = pos < len(tab) - 1
        i0 = pos[keep].astype(int)
        fr = pos[keep] - i0
        out[:keep.sum()] += c * np.exp(-d * t[keep]) * (tab[i0] * (1 - fr) + tab[i0 + 1] * fr)
    return out


def write_wav(path, x, sr):
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default='renders')
    ap.add_argument('--pitch', type=float, nargs='+', default=[1565.0])
    ap.add_argument('--velocity', type=float, nargs='+', default=[0.3, 0.6, 1.0])
    ap.add_argument('--material', type=int, default=0, help='0 Pure, 1 Silver, 2 Bright, 3 Tinkle')
    ap.add_argument('--seconds', type=float, default=5.0)
    ap.add_argument('--sr', type=int, default=48000)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    mat = MATERIALS[args.material]
    for p in args.pitch:
        for v in args.velocity:
            modes, click, _ = strike_modes(p, v, mat, args.sr)
            x = render(p, v, mat, args.seconds, args.sr)
            name = f'{mat.name.lower()}_{p:.0f}Hz_v{v:.2f}.wav'
            write_wav(os.path.join(args.out, name), x * 2.0, args.sr)
            print(name, ' '.join(f'{f:.0f}Hz {20 * math.log10(a):.0f}dB {6.908 / d:.2f}s' for f, a, d in modes))


if __name__ == '__main__':
    main()
