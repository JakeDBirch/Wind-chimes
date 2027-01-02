import Foundation

/// Everything about how a recorded sample responds to a strike. The defaults were found
/// by ear with the live sliders on the sample-tuning branch.
struct SampleVoiceParams {
    var level = 0.81            // overall gain
    var hitCurve = 1.9          // hit = velocity^hitCurve drives most of the velocity response
    // VCA
    var attackSoftMs = 14.0
    var attackHardMs = 2.0
    var decayMin = 3.0         // seconds at zero velocity
    var decayMax = 12.2          // seconds added at full velocity
    var decayCurve = 0.75        // velocity^decayCurve shapes how fast decay grows
    var decayVariation = 0.15   // ± random per hit
    var kneeTime = 0.12         // fraction of the decay at which the fast drop ends
    var kneeLevelSoft = 0.18    // level (× peak) at the knee for soft hits
    var kneeLevelHard = 0.35    // ... for hard hits
    // VCF
    var cutoffSoft = 0.5        // start cutoff × fundamental, soft hit
    var cutoffHard = 12.0       // ... hard hit
    var cutoffEndSoft = 0.3     // end cutoff × fundamental, soft hit
    var cutoffEndHard = 1.2
    var filterDecaySoft = 1.1  // filter close time as a fraction of the decay
    var filterDecayHard = 1.05
    var resonanceSoft = 0.0     // lowpass Q in dB
    var resonanceHard = 0.0
    // Pitch
    var bendCents = 12.0        // how sharp a full-velocity hit starts
    var bendTimeSoftMs = 60.0   // how long the bend takes to settle
    var bendTimeHardMs = 100.0
    var detuneCents = 0.0       // random spread per hit; 0, or repeated strikes of one tube beat
    // Octave layer
    var octaveThreshold = 0.49  // velocity above which the octave layer appears
    var octaveGain = 0.18
    var octaveDecay = 0.45      // × the main decay
    var octaveCutoff = 0.8      // × the main cutoff
    // Metal voice
    var sustain = 1.0           // × the ring time of every voice, metal and recorded (the page's Ring)
    var brightness = 1.0        // the page's Brightness: the level of the upper modes and the contact noise, 1 as fitted to the recordings
    var material = 0.0          // which of ChimeMaterial.all the tubes are made of

    /// Apply any matching numeric keys from the page.
    mutating func apply(_ values: [String: Double]) {
        for (key, value) in values {
            switch key {
            case "level": level = value
            case "hitCurve": hitCurve = value
            case "attackSoftMs": attackSoftMs = value
            case "attackHardMs": attackHardMs = value
            case "decayMin": decayMin = value
            case "decayMax": decayMax = value
            case "decayCurve": decayCurve = value
            case "decayVariation": decayVariation = value
            case "kneeTime": kneeTime = value
            case "kneeLevelSoft": kneeLevelSoft = value
            case "kneeLevelHard": kneeLevelHard = value
            case "cutoffSoft": cutoffSoft = value
            case "cutoffHard": cutoffHard = value
            case "cutoffEndSoft": cutoffEndSoft = value
            case "cutoffEndHard": cutoffEndHard = value
            case "filterDecaySoft": filterDecaySoft = value
            case "filterDecayHard": filterDecayHard = value
            case "resonanceSoft": resonanceSoft = value
            case "resonanceHard": resonanceHard = value
            case "bendCents": bendCents = value
            case "bendTimeSoftMs": bendTimeSoftMs = value
            case "bendTimeHardMs": bendTimeHardMs = value
            case "detuneCents": detuneCents = value
            case "octaveThreshold": octaveThreshold = value
            case "octaveGain": octaveGain = value
            case "octaveDecay": octaveDecay = value
            case "octaveCutoff": octaveCutoff = value
            case "sustain": sustain = max(0.1, value)
            case "brightness": brightness = max(0, value)
            case "material": material = value
            default: break
            }
        }
    }
}

/// What a set of chimes is made of: the laws that turn a tube's pitch and a strike's
/// strength into its modes. Each is fitted to recordings of a real set (113 strikes of
/// five sets; the method and the numbers are in scripts/reference/README.md), and
/// scripts/reference/chime_voice.py is the same arithmetic in Python.
struct ChimeMaterial {
    var name: String
    var ring = 8.5                  // the fundamental's T60 at 1565 Hz, seconds
    var ringSlope = 1.3             // T60 ∝ pitch^-slope
    var ringCap = 22.0              // and never longer than this
    var upperFT = [2000.0, 1500.0, 1700.0]   // modes 2, 3 and the rest: frequency × T60
    var tilt = -0.55                // the upper modes' level ∝ (f / pitch)^tilt
    var upperDb = 2.0               // and this many dB on top
    var contact = 7000.0            // the contact's corner at a full strike, Hz: above it a mode is struck 12 dB an octave weaker
    var contactVel = 0.6            // how far the corner falls with the strike's level
    var strike = (0.40, 0.58)       // where along the tube the clapper lands: each tube has its own place in this span
    var strikeJitter = 0.015        // and each strike lands this far either side of it
    var fundFloor = 0.35            // the fundamental's mode shape never counts as less than this
    var split = (0.003, 0.006)      // the fundamental's two polarisations, as a fraction of its frequency
    var upperSplit = (0.015, 0.021) // the upper modes'
    var twinDb = (-28.0, -16.0)     // the second polarisation's level against the first
    var clickDb = -14.0             // the contact noise against the fundamental at a full strike
    var clickMs = 35.0              // its time to -60 dB
    var clickStep = 1.0             // its playback rate: above 1 brighter
    var level = 1.0

    static let all: [ChimeMaterial] = [
        // The tuned aluminium sets: a near-pure fundamental that rings for seconds, under
        // upper modes that are loud for a tenth of a second
        ChimeMaterial(name: "Pure"),
        // The single silver chime: its two polarisations sit a sixth apart, so every upper
        // mode is a pair, and the pairs ring on for most of a second
        ChimeMaterial(name: "Silver", ring: 4.0, ringSlope: 1.2, ringCap: 14.0, upperFT: [2800, 2200, 2600], tilt: -0.5, upperDb: -6,
                      contact: 10000, strike: (0.18, 0.30), split: (0.002, 0.004), upperSplit: (0.14, 0.17), twinDb: (-8, -1),
                      clickDb: -10, clickMs: 45, clickStep: 1.3, level: 0.8),
        // The large tubes struck near the fundamental's node: the second and third modes
        // carry the strike and the fundamental is the quiet hum under them
        ChimeMaterial(name: "Bright", ring: 3.6, ringSlope: 1.0, ringCap: 12.0, upperFT: [3000, 2300, 1500], tilt: 0.4, upperDb: 0,
                      contact: 7500, contactVel: 0.3, strike: (0.19, 0.25), strikeJitter: 0.02, fundFloor: 0.22,
                      upperSplit: (0.004, 0.012), twinDb: (-14, -4), clickDb: -12, clickMs: 30, level: 0.55),
        // The small thin set: tubes that are over in a second, with a rattle at the strike
        ChimeMaterial(name: "Tinkle", ring: 2.2, ringSlope: 1.0, ringCap: 5.0, upperFT: [3000, 2000, 2200], tilt: -0.8, upperDb: 3,
                      contact: 14000, strike: (0.22, 0.34), upperSplit: (0.004, 0.009), twinDb: (-14, -4),
                      clickDb: 0, clickMs: 60, clickStep: 1.4, level: 0.7),
    ]
}

/// Turns one strike into synth voices. The metal voice is modal: a real tube's sound is
/// its bending modes, each a sine that starts at the strike and dies away at its own
/// rate, so that is what is played, a damped sine per mode and per polarisation (a dozen
/// at most, each four multiplies a sample), with a few milliseconds of noise for the
/// contact itself. The fundamental rings for seconds; the modes above it are as loud or
/// louder at the strike and gone in a fraction of a second, which is the ting.
enum ChimeVoices {
    // A free-free beam: each mode's frequency over the first's, and its wavenumber × length
    static let modeRatios = [1.0, 2.7565, 5.4039, 8.9330, 13.3443, 18.6379]
    static let modeBetas = [4.7300, 7.8532, 10.9956, 14.1372, 17.2788, 20.4204]
    // A short, thick tube's upper modes fall flat of those ratios (shear and rotary
    // inertia), the more the higher the mode: per Hz of pitch, as the recorded sets do
    static let modeFlatten = [0.0, 3.3e-5, 7.0e-5, 1.35e-4, 2.2e-4, 3.2e-4]

    /// Mode n (from 0) of a free-free beam at fraction `xi` of its length: rms 1 along
    /// the tube, 2 at the ends. How hard a strike there drives the mode.
    static func modeShape(_ n: Int, at xi: Double) -> Double {
        let b = modeBetas[n]
        let end = n % 2 == 0 ? 1.0 : -1.0
        return cos(b * xi) - sin(b * xi) + exp(-b * xi) + end * exp(-b * (1 - xi))
    }

    /// A fixed number in 0..<1 for a tube's pitch, so a tube is the same tube every strike
    static func tubeHash(_ freq: Double, _ salt: Double) -> Double {
        let x = sin(freq * 12.9898 + salt * 78.233) * 43758.5453
        return x - floor(x)
    }

    /// The contact noise: white noise through a 2.5 kHz highpass, unit rms, at 48 kHz. A
    /// strike plays a short stretch of it under a fast decay.
    static let clickNoise: [Float] = {
        var state: UInt32 = 0x9E37_79B9
        var lp = 0.0, sum = 0.0
        let a = exp(-2 * Double.pi * 2500 / 48000)
        var out = [Double](repeating: 0, count: 8192)
        for i in 0..<out.count {
            state ^= state << 13; state ^= state >> 17; state ^= state << 5
            let x = Double(state) / Double(UInt32.max) * 2 - 1
            lp = lp * a + x * (1 - a)
            out[i] = x - lp
            sum += out[i] * out[i]
        }
        let norm = 1 / (sum / Double(out.count)).squareRoot()
        return out.map { Float($0 * norm) }
    }()

    static func make(for strike: ChimeStrike, sample: UserSample?, tuning t: SampleVoiceParams = SampleVoiceParams(),
                     sampleRate sr: Double) -> [SynthVoice] {
        func rand() -> Double { Double.random(in: 0..<1) }

        var voices: [SynthVoice] = []
        let freq = strike.frequency
        let velNorm = min(1.0, strike.velocity)
        // Every contact sounds as tube on tube (Oct 28): a clapper strike and a clash of
        // neighbours differ only in speed. The lights still tell them apart.
        let bright = 0.30
        let gainScale = 0.75
        let attackMult = 2.2
        let decayMult = 0.75
        let vel = gainScale * (0.05 + pow(velNorm, 2.2) * 0.95)
        let now = 0.006

        // ── Recorded sound: the user's sample looped at the tube's pitch. A sample has a
        // fixed spectrum, so the hit's character comes from the filter and amplifier:
        // soft hits are short, dark taps; hard hits open the filter, bend sharp for a
        // moment, bring in an octave layer and ring on with a long tail.
        if let sample {
            func mix(_ soft: Double, _ hard: Double, _ x: Double) -> Double { soft + (hard - soft) * x }
            let ratio = sample.pitch > 0 ? freq / sample.pitch : freq / 440
            let hit = pow(velNorm, t.hitCurve)
            let decay = decayMult * (t.decayMin + pow(velNorm, t.decayCurve) * t.decayMax) * t.sustain
                * (1 - t.decayVariation + rand() * 2 * t.decayVariation) * max(0.3, min(2.0, 0.9 * pow(440 / freq, 0.45)))
            let attack = attackMult * mix(t.attackSoftMs, t.attackHardMs, velNorm) / 1000
            let level = vel * t.level * sample.loudness // evens out dense vs breathy material

            func layer(octave: Double, gainScale: Double, decayScale: Double, cutoffScale: Double) -> SynthVoice {
                let v = SynthVoice()
                v.startTime = now
                v.sample = sample.samples
                v.loopStart = sample.loopStart
                let detuneCents = (rand() - 0.5) * t.detuneCents
                v.sampleStep = ratio * octave * pow(2, detuneCents / 1200) * sample.sampleRate / sr
                // Hard hits start a little sharp and settle, as a struck object does
                v.pitchBend.setValue(pow(2, hit * t.bendCents / 1200), at: now)
                v.pitchBend.exponentialRamp(to: 1, at: now + mix(t.bendTimeSoftMs, t.bendTimeHardMs, hit) / 1000)

                // VCF: dark when soft, wide open when hard; closes faster than the amplitude
                let startMult = mix(t.cutoffSoft, t.cutoffHard, hit) * bright / 0.55 * cutoffScale
                let endMult = mix(t.cutoffEndSoft, t.cutoffEndHard, hit)
                let filterDecay = decay * decayScale * mix(t.filterDecaySoft, t.filterDecayHard, hit)
                var cutoff = Automation(freq * startMult) // open from the first sample, no step at the attack's end
                cutoff.exponentialRamp(to: freq * endMult, at: now + attack + filterDecay)
                v.filterFrequency = cutoff
                v.filter = Biquad(.lowpass, q: mix(t.resonanceSoft, t.resonanceHard, hit))

                // Makeup for a filter that starts below the fundamental, so a dark soft hit
                // holds its own against a bright one (2-pole lowpass response at f0). Full
                // makeup pushed the quiet notes past the metal, so three quarters of it is
                // applied; hard hits open the filter and get no makeup either way.
                let fullMakeup = min(4.0, (1 + pow(1 / max(0.05, startMult), 4)).squareRoot())
                let makeup = 1 + (fullMakeup - 1) * 0.75

                // VCA: fast drop into a quieter tail that rings for the rest of the decay
                let peak = level * gainScale * makeup
                let d = decay * decayScale
                v.gain.setValue(0, at: now)
                v.gain.linearRamp(to: peak, at: now + attack)
                v.gain.exponentialRamp(to: max(0.0001, peak * mix(t.kneeLevelSoft, t.kneeLevelHard, hit)), at: now + attack + d * t.kneeTime)
                v.gain.exponentialRamp(to: 0.0001, at: now + attack + d)
                v.stopTime = now + attack + d + 0.1
                return v
            }

            voices.append(layer(octave: 1, gainScale: 1, decayScale: 1, cutoffScale: 1))
            // Octave layer only on firmer hits, like the upper partials of a tube
            if velNorm > t.octaveThreshold && t.octaveGain > 0 {
                let presence = (velNorm - t.octaveThreshold) / max(0.01, 1 - t.octaveThreshold)
                voices.append(layer(octave: 2, gainScale: t.octaveGain * pow(presence, 0.7), decayScale: t.octaveDecay, cutoffScale: t.octaveCutoff))
            }
            return panned(voices, strike)
        }

        // ── Metal
        if velNorm <= 0 { return [] }
        let m = ChimeMaterial.all[max(0, min(ChimeMaterial.all.count - 1, Int(t.material.rounded())))]
        // The fundamental's level follows the strike on the curve the chimes were
        // balanced with; everything else is relative to it
        let lev = (0.05 + 0.95 * pow(velNorm, 2.2)) * pow(velNorm, 0.6)
        let a1 = gainScale * 0.65 * lev * m.level
        let brightness = t.brightness
        // Where the clapper lands: a tube's own place along its length, and a little either
        // side of it each strike. Each mode's shape has its own value there, so this is
        // what makes no two tubes and no two strikes alike, and never moves the pitch.
        let xi = m.strike.0 + (m.strike.1 - m.strike.0) * tubeHash(freq, 1) + (rand() * 2 - 1) * m.strikeJitter
        // A tube is never quite round, so each mode is two, one for each way it can bend,
        // a little apart in pitch; how much of the second a strike wakes depends on the
        // side it comes from. Together they shimmer.
        let twinDb = m.twinDb.0 + (m.twinDb.1 - m.twinDb.0) * tubeHash(freq, 2) + (rand() * 2 - 1) * 3
        let twin = pow(10, twinDb / 20)
        // The contact lasts longer the softer the strike, and a mode faster than the
        // contact is struck weaker: 12 dB an octave above this corner
        let fc = max(0.5 * freq, m.contact * pow(lev, m.contactVel))
        func struck(_ f: Double) -> Double { 1 / (1 + (f / fc) * (f / fc)) }
        let rise = max(0.0002, min(0.002, 0.6 / fc))
        // Ring time does not depend on the strike: a soft one is only quieter
        let t1 = t.sustain / (1 / m.ringCap + 1 / (m.ring * pow(1565 / freq, m.ringSlope)))
        let shape1 = max(m.fundFloor, abs(modeShape(0, at: xi)))
        let top = min(18000, 0.45 * sr)
        let quiet = 2e-5

        func mode(_ f: Double, _ amp: Double, _ t60: Double) {
            let v = SynthVoice()
            v.modal = true
            v.startTime = now
            v.modalFreq = f
            v.modalAmp = amp
            v.modalDecay = 6.908 / t60
            v.modalRise = rise
            v.stopTime = now + log(amp / quiet) / v.modalDecay + 0.01
            voices.append(v)
        }
        for n in 0..<modeRatios.count {
            let f = freq * modeRatios[n] / (1 + modeFlatten[n] * freq)
            if f > top { break }
            let amp: Double, t60: Double, split: Double
            if n == 0 {
                amp = a1
                t60 = t1
                split = m.split.0 + (m.split.1 - m.split.0) * tubeHash(freq, 3)
            } else {
                let shape = min(2.0, max(0.08, abs(modeShape(n, at: xi)))) / shape1
                amp = a1 * shape * pow(f / freq, m.tilt) * pow(10, m.upperDb / 20) * struck(f) / struck(freq) * brightness
                t60 = min(t1, t.sustain * m.upperFT[min(n, 3) - 1] / f)
                split = m.upperSplit.0 + (m.upperSplit.1 - m.upperSplit.0) * tubeHash(freq, Double(3 + n))
            }
            if amp < quiet { continue }
            // The first polarisation sits exactly on the pitch, strike after strike, so a
            // tube struck again while it rings never beats against itself
            mode(f, amp, t60)
            let f2 = f * (1 + split)
            if amp * twin >= quiet && f2 < top { mode(f2, amp * twin, t60 * 0.9) }
        }

        // The contact itself: a few milliseconds of noise, duller and much quieter for a
        // soft strike
        let click = a1 * pow(10, m.clickDb / 20) * pow(lev, 0.7) * brightness
        if click >= quiet {
            let v = SynthVoice()
            let d = m.clickMs / 1000
            v.startTime = now
            v.sample = clickNoise
            v.samplePos = Double(Int.random(in: 0..<2048))
            v.sampleStep = m.clickStep * (0.7 + 0.3 * pow(lev, 0.3)) * 48000 / sr
            v.gain.setValue(click, at: now)
            v.gain.exponentialRamp(to: click * 0.001, at: now + d)
            v.stopTime = now + d
            voices.append(v)
        }

        return panned(voices, strike)
    }

    /// Places a strike's voices in the stereo field and ties them to their tube, so they
    /// follow its motion as they ring. The width is set in the synth.
    private static func panned(_ voices: [SynthVoice], _ strike: ChimeStrike) -> [SynthVoice] {
        for v in voices { v.pan = strike.pan; v.tube = strike.tube }
        return voices
    }
}
