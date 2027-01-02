#!/usr/bin/env python3
"""Measures the modes of recorded chime strikes, one strike a file: what the laws in
chime_voice.py and ChimeVoices.swift were fitted to.

For each recording it finds the strike, picks the spectral peaks over four windows (25 ms
to the whole file, so that modes gone in a tenth of a second are found as well as the
one that rings), and for each peak heterodynes the signal down, follows the envelope and
fits a straight line to its decay in dB. A mode is its frequency, its level at the
strike (the line carried back to the onset, dB re full scale) and its T60, with the
early and late slopes and any beating of the envelope alongside.

    python3 chime_measure.py modes.json recordings/*.wav

Needs numpy, scipy and soundfile. With fewer than ten files it prints each one's modes.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import median_filter
from scipy.signal import fftconvolve, find_peaks

FLOOR_DB = -120

def load(path):
    x, sr = sf.read(path, always_2d=True)
    return x.mean(1), sr

def onset_index(m, sr):
    w = int(0.0005*sr)
    env = np.convolve(np.abs(m), np.ones(w)/w, 'same')
    pk = env.max()
    i = int(np.argmax(env > pk*0.1))
    # walk back to where it leaves the floor
    floor = np.median(env[:max(8, i//2)]) if i > 16 else 0
    while i > 0 and env[i] > max(pk*0.01, floor*3): i -= 1
    return i

def spectrum(seg, sr, pad=8):
    n = 1 << int(np.ceil(np.log2(len(seg)*pad)))
    S = 20*np.log10(np.abs(np.fft.rfft(seg*np.hanning(len(seg)), n))/ (len(seg)/4) + 1e-14)
    return np.fft.rfftfreq(n, 1/sr), S

def candidates(m, sr, on):
    found = []
    for start, dur, prom in ((0.003, 0.025, 8), (0.005, 0.1, 10), (0.01, 0.5, 12), (0.02, 8.0, 14)):
        a = on + int(start*sr); b = min(len(m), a + int(dur*sr))
        if b - a < 512: continue
        fr, S = spectrum(m[a:b], sr)
        df = fr[1]
        floor = median_filter(S, size=int(800/df) | 1, mode='nearest')
        res = 2.0/((b-a)/sr)
        p, _ = find_peaks(S, prominence=prom, distance=max(1, int(res/df)))
        for i in p:
            if 150 < fr[i] < 21500 and S[i] - floor[i] > prom:
                found.append((fr[i], res))
    # prefer the longest window's frequency; merge near-duplicates
    found.sort(key=lambda fr: fr[1])           # finest resolution first
    out = []
    for f, res in found:
        if all(abs(f - g) > max(res, 6) for g in out): out.append(f)
    return sorted(out)

def envelope(m, sr, on, fc, bw):
    n = np.arange(len(m))
    x = m * np.exp(-2j*np.pi*fc*(n-on)/sr)
    taps = int(sr/bw*1.2) | 1
    h = np.hanning(taps); h /= h.sum()
    dec = max(1, taps//16)
    y = fftconvolve(x, h, 'same')[on % dec::dec] * 2
    t = (np.arange(len(y))*dec + on % dec - on)/sr
    return t, y, taps/sr

def fit_mode(m, sr, on, fc, bw, t_end=1e9):
    t, y, tw = envelope(m, sr, on, fc, bw)
    e = 20*np.log10(np.abs(y) + 1e-14)
    pre = e[t < -tw*0.6]
    tail = e[int(len(e)*0.9):]
    floor = min(np.median(tail), np.median(pre) if len(pre) > 4 else 1e9)
    floor = max(floor, FLOOR_DB)                 # faded or gated files end in digital silence
    i0 = np.searchsorted(t, tw*0.55)           # past the filter's own rise
    if i0 >= len(e) - 4: return None
    pk = e[i0:i0 + max(2, int(0.03/(t[1]-t[0])))].max()
    if pk - floor < 15: return None
    below = np.where(e[i0:] < max(floor + 8, pk - 45))[0]
    i1 = i0 + (below[0] if len(below) else len(e) - i0)
    i1 = min(i1, np.searchsorted(t, t_end))      # keep clear of an editor's fade-out
    if i1 - i0 < 5: return None
    tt, ee = t[i0:i1], e[i0:i1]
    slope, icpt = np.polyfit(tt, ee, 1)
    if slope >= -0.5: return None
    r = dict(f=float(fc), a_db=float(icpt), t60=float(-60/slope), seen=float(tt[-1]-tt[0]), snr=float(pk-floor))
    # two-stage: early third vs the rest
    if i1 - i0 >= 24:
        k = (i1 - i0)//3
        s1, c1 = np.polyfit(tt[:k], ee[:k], 1); s2, c2 = np.polyfit(tt[k:], ee[k:], 1)
        r.update(t60_early=float(-60/min(s1, -0.1)), t60_late=float(-60/min(s2, -0.1)), a_early=float(c1), a_late=float(c2))
        # beating: strongest periodicity of the detrended envelope
        d = ee - (slope*tt + icpt)
        r['rough'] = float(d.std())
        if len(d) > 32 and d.std() > 0.7:
            D = np.abs(np.fft.rfft(d*np.hanning(len(d)), 8*len(d)))
            fq = np.fft.rfftfreq(8*len(d), tt[1]-tt[0])
            D[fq < 1.5/(tt[-1]-tt[0])] = 0
            r['beat'] = float(fq[D.argmax()])
    # refine frequency from phase slope
    ph = np.unwrap(np.angle(y[i0:i1]))
    r['f'] = float(fc + np.polyfit(tt, ph, 1)[0]/(2*np.pi))
    return r

def analyse(path):
    m, sr = load(path)
    on = onset_index(m, sr)
    cands = candidates(m, sr, on)
    global FLOOR_DB
    # broadband floor: quietest 50 ms of the file that is not digital silence, per ~50 Hz band
    w = int(0.05*sr); rms = np.array([np.sqrt((m[i:i+w]**2).mean()) for i in range(0, len(m)-w, w)])
    nz = rms[rms > 1e-7]
    FLOOR_DB = 20*np.log10(nz.min()) - 20 if len(nz) else -120
    dur = len(m)/sr - on/sr
    t_end = dur*0.7 if dur < 4.2 else dur - 0.5
    modes = []
    for fc in cands:
        nb = min([abs(fc - g) for g in cands if g != fc] + [1e9])
        bw = float(np.clip(nb*0.5, 25, 120))
        r = fit_mode(m, sr, on, fc, bw, t_end)
        if r: r['bw'] = bw; modes.append(r)
    modes.sort(key=lambda r: r['f'])
    ded = []
    for r in modes:
        if ded and abs(r['f'] - ded[-1]['f']) < 3:
            if r['a_db'] > ded[-1]['a_db']: ded[-1] = r
            continue
        ded.append(r)
    return dict(file=os.path.basename(path), sr=sr, onset=on/sr, dur=len(m)/sr, peak_db=float(20*np.log10(np.abs(m).max())), modes=ded)

if __name__ == '__main__':
    out = sys.argv[1]; allr = []
    for f in sys.argv[2:]:
        r = analyse(f); allr.append(r)
        if len(sys.argv) < 12:
            print(f"{r['file']}  onset {r['onset']*1000:.1f} ms  peak {r['peak_db']:.1f} dBFS")
            top = max(mm['a_db'] for mm in r['modes'])
            for mm in r['modes']:
                if mm['a_db'] < top - 50 or mm['seen'] < 0.012: continue
                print(f"    {mm['f']:9.1f} Hz {mm['a_db']:6.1f} dB  T60 {mm['t60']:6.3f}s  early {mm.get('t60_early',0):6.3f} late {mm.get('t60_late',0):6.3f} beat {mm.get('beat',0):5.1f} rough {mm.get('rough',0):4.1f} snr {mm['snr']:.0f} seen {mm['seen']:.2f}")
    json.dump(allr, open(out, 'w'), indent=1)
