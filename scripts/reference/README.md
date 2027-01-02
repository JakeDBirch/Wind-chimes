# The metal voice and what it was fitted to

The app's metal chime is a modal synth: every strike is a damped sine per bending mode of
the tube (and per polarisation), plus a few milliseconds of noise for the contact. Its
laws were fitted to 113 recorded strikes of five real chime sets. The recordings are not
in the repository; the scripts that measured them and the model they led to are.

| File | What it is |
| --- | --- |
| `chime_measure.py` | Measures a recorded strike: each mode's frequency, level at the strike and T60 |
| `chime_voice.py` | The app's metal voice in Python, the same arithmetic as `ChimeVoices.swift`, for rendering offline |
| `chime_model.py`, `chime_passage.py` | The earlier physical model of a tube (finite-element beam, Hertz contact). The measurements below replaced its numbers; it is kept for what-if questions the recordings can't answer |

## What the recordings show

Five sets: a tuned five-tube set at ten dynamics a tube (G6 to F7, 1.5 to 2.8 kHz), a
second tuned set at the same pitches (four takes a tube), a small thin set (2 to 5 kHz),
one silver chime (1.3 kHz) and a set of larger tubes (0.75 to 1.3 kHz).

**A chime is a fundamental and a ting.** The first bending mode is a near-pure sine that
rings for seconds. The modes above it are as loud or louder at the strike (on a hard
strike of the G6 tube the second mode starts 9 dB above the fundamental) and are gone in
a fraction of a second.

| Tuned tube | Mode 1 | Mode 2 | Mode 3 | Mode 4 |
| --- | --- | --- | --- | --- |
| G6, 1565 Hz | T60 6.1 s | ×2.61, 0.39 s | ×4.90, 0.17 s | ×7.51, 0.16 s |
| A♯6, 1869 Hz | 5.4 s | ×2.58, 0.34 s | ×4.73, 0.14 s | ×7.31, 0.14 s |
| C7, 2097 Hz | 5.9 s | ×2.55, 0.32 s | ×4.76, 0.15 s | ×7.42, 0.10 s |
| D7, 2386 Hz | 3.2 s | ×2.57, 0.24 s | ×4.60, 0.12 s | ×6.62, 0.09 s |
| F7, 2812 Hz | 2.4 s | ×2.52, 0.19 s | ×4.51, 0.11 s | |

- **Ratios.** A thin beam's modes sit at 1 : 2.76 : 5.40 : 8.93 : 13.3. Real tubes fall
  flat of that, more for higher modes and for shorter, thicker tubes: across all five
  sets mode n sits at its beam ratio ÷ (1 + kₙ × pitch), k = 3.3e-5, 7.0e-5, 1.35e-4,
  2.2e-4, 3.2e-4 per Hz for modes 2 to 6.
- **Ring.** The fundamental's T60 does not change with how hard the tube is struck (G6:
  5.9 to 6.2 s from ppp to fffff). It falls with pitch roughly as pitch^-1.3. The upper
  modes have a near-constant frequency × T60 of 1500 to 2000 on the tuned sets (a Q of
  about 800 against the fundamental's 4000: the tube hangs from the fundamental's node,
  and every other mode moves the cord), and 2000 to 3000 on the others.
- **Velocity.** A harder strike is brighter: the upper modes gain about half a dB on the
  fundamental for every dB the fundamental gains. The contact lasts longer when soft, and
  a mode faster than the contact is struck weaker.
- **Strike to strike.** The upper modes' levels scatter by ±10 dB between strikes of one
  tube at one dynamic. Each mode's shape has its own value where the clapper lands, and
  a strike near a mode's node all but misses it.
- **Pairs.** A tube is never quite round, so each mode is two, one for each way it can
  bend: 0.3 to 0.6 % apart on the fundamental, 1.5 to 2.1 % on the upper modes. Which a
  strike wakes depends on the side it comes from; together they beat (5 to 10 Hz on the
  fundamental, a dB or two deep).
- **Contact.** The tuned sets have a click a few milliseconds long, some 14 dB under the
  fundamental; the small thin set has 20 ms of rattle as loud as the fundamental.

## The model

For a strike of velocity v (0 to 1) on a tube of pitch f₁, with a material's constants:

- Fundamental level: the app's loudness curve, `(0.05 + 0.95 v^2.2) v^0.6`.
- Mode n: frequency `f₁ × ratioₙ ÷ (1 + kₙ f₁)`; level re the fundamental
  `|φₙ(ξ)| / |φ₁(ξ)| × (fₙ/f₁)^tilt × H(fₙ)/H(f₁)`, where φ is the free-free beam's mode
  shape at the strike point ξ (fixed per tube, jittered per strike) and
  `H(f) = 1 / (1 + (f/fc)²)` with the contact's corner `fc = contact × level^0.6`.
- T60: the fundamental's from `ring × (1565/f₁)^slope` under a cap; an upper mode's from a
  constant frequency × T60.
- Each mode again a little sharp and quieter: the second polarisation.
- A burst of highpassed noise under a fast decay: the contact.

That is at most twelve damped sines a strike, each a complex rotation (four multiplies
and two adds a sample, no filter, no envelope), of which all but the fundamental's pair
are gone within a second or two. The voice it replaced was eight oscillators each through a swept biquad, plus up
to thirty-four modal voices for the ting.

| Material | Fitted to | Character |
| --- | --- | --- |
| Pure | The two tuned sets | A clean note that rings for seconds under a short bright ting |
| Silver | The single silver chime | Its polarisations sit a sixth apart, so every overtone is a pair, ringing most of a second |
| Bright | The larger "bassy" tubes | Struck near the fundamental's node: the second and third modes carry the strike |
| Tinkle | The small thin set | Over in a second, with a rattle at the strike |

Held against the tuned set (median over its strikes, level re the strike's peak):

| | 0.1 s | 0.3 s | 1 s | 3 s | Centroid ÷ pitch at 0.1 s |
| --- | --- | --- | --- | --- | --- |
| Recordings, hard strikes | -4 dB | -6 | -21 | -44 | 1.00 |
| This model | -2 | -6 | -15 | -43 | 1.00 |
| The voice it replaced | -3 | -9 | -10 | -32 | 1.32 |

Mode levels at a full strike, re the fundamental (median; recordings ± their scatter):

| | Mode 2 | Mode 3 | Mode 4 | Mode 5 |
| --- | --- | --- | --- | --- |
| Tuned sets | -14 ± 13 dB | -17 ± 12 | -35 ± 18 | -37 ± 22 |
| Pure | -14 | -19 | -29 | -35 |

## Limits

- The recordings cover 0.75 to 5 kHz. Below that (the app's lowest octaves) the laws are
  extrapolated; the ring time is capped for that reason.
- The short files (the silver, bassy and small sets are 0.6 to 2 s long, some faded)
  bound how long a ring could be measured; those materials' ring times are estimates.
- The bassy set's fundamental is 15 to 30 dB under its second mode at the strike. Bright
  keeps it at -16 dB so the tube still sounds at the pitch the scale asks for.
- Fitted by measurement, not yet by ear.
