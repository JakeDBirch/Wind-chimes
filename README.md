# Tassels

A wind chime simulator. It plays the sound of wind chimes, and if you hang your phone up outside, it becomes a real wind chime that moves with the wind. Under the hood it's a top-down 2D pendulum simulation driven by wind, sound and the phone's motion sensors.

Tassels (formerly Pocket Chimes, then Tassels) is an iOS app built with [Capacitor](https://capacitorjs.com). The chime itself (physics, motion input and sound) runs natively in Swift so it keeps playing in the background and with the screen locked. The sound is stereo: each chime is heard from where it hangs on the ring, left to right as you see it on screen, and the wind moves across the field. The controls and the top-down view are a web page (`index.html`) shown inside the app. It no longer runs in a desktop or mobile browser.

## Controls (gesture branch)

Nothing on screen but the chimes, with a scatter of dust that drifts with the wind so you can see it blow. The chimes start in still air; the Wind switch in the wind drawer turns the wind on and off. Off, the wind stops but the world goes on: the chimes swing down and settle, a gust still pushes, and the sleep timer behind its own icon turns the wind off after 15 to 90 minutes. Everything else is a gesture. Light mode (a tinted cream) is the default, dark mode the option; both take the current scale's color and fall away into shade at the edges.

| Gesture | What it does |
| --- | --- |
| **Swipe in from the left or right edge** | Next or previous scale (a straight horizontal stroke anywhere works too): Pentatonic, 7th (a major seventh chord stacked in thirds up to the thirteenth, one note a tube), Whole Tone, Hirajoshi (Japan), Gamelan (Javanese pelog, uneven steps), Balafon (West Africa, seven near-equal steps), Octatonic (Rimsky-Korsakov's alternating whole and half steps), Chord Seq, and your own notes. Each has its own color, so the screen takes on the scale's mood. Chord Seq brings up thirteen pads along the top to pick the progression, each a named work's harmony reduced to its chords, with a **Changes** slider under them (slow to fast: how quickly the harmony moves) and a **Shuffle** button; the last one brings up a piano octave there to pick the notes. Both tuck away after a few seconds left alone or at a touch elsewhere, leaving a small downward caret at the top edge: drag it down to pull them out again, and drag it back up (it rides their lower edge) to put them away |
| **Circle a finger around the outside** | Pitch, one octave per turn, clockwise up, ±2 octaves |
| **Circle a finger over the chimes** | Add a chime per sixth of a turn clockwise, remove one counterclockwise, 3–12 |
| **Press and hold** | A gust for as long as the finger is down, wind on or off, starting at half strength; slide up while holding toward full, down toward a breath. Its strength is its own, not the wind slider's |
| **Pinch** | Spacing: spread two fingers to move the striker and tubes apart, pinch to bring them together. It moves both by the same factor |
| **Drag up or down from the striker** | Swing: up for freer, down for more rigid. The striker and the tubes loosen or stiffen together |
| **Double-tap the striker** | Opens the sound sheet: Metal or Recorded, the recorder (standby, trigger, arm, stop, 10 s cap) and the sample bank |
| **? icon** (bottom left) | A guide to these gestures. The icon row along the bottom dims a few seconds after the last touch, and the system status bar hides with it; any touch brings both back |
| **Sleep icon** (bottom left) | A timer that turns the wind off after 15, 30, 60 or 90 minutes; the time left counts down beside it as minutes and seconds |
| **Chimes icon** (bottom right) | The chime sound panel, below |
| **Sun / moon icon** (bottom right) | Light mode (the default) or dark mode |
| **Wind icon** (bottom right) | Tap to turn the wind on or off (off at launch; off, the chimes settle and the engine rests). Press and hold to open the wind drawer: **Loudness** (0 is silent), **Strength** and **Constancy** sliders |
| **Chime sound** (the chimes icon) | How the chimes sound. First what they are made of, four synths each fitted to recordings of a real set: **Pure** (a tuned aluminium tube, a clean note that rings for seconds), **Silver** (overtones in pairs), **Bright** (a larger tube struck high, mostly overtone) and **Tinkle** (a small thin set, over in a second). Then sliders, each between two plain words with the shipped setting in the middle: **Brightness** (the ting at the strike against the note under it), **Loudness**, **Ring**, **Acoustics** (dry to open: the ground bounce, a wall or two and a short tail around the chimes) and **Motion** (still to lively: what you hear of the chimes moving as they ring, the slight Doppler of a tube swinging toward you, the set twisting on its cord and turning each tube's sound past you, the reflections sliding) |

Tassels takes the audio for itself: it pauses whatever else was playing, and another app starting playback (or a call) stops the chimes. After a call they come back on their own; after music, tap the screen.

The first time the app opens it walks through the gestures one at a time, each step waiting until the gesture has been made: tap the wind, hold for a gust and slide for its strength, swipe for a scale, circle for pitch, circle to add a chime, pinch, drag from the striker. It can be skipped, and **Walk me through it** at the foot of How to play runs it again.

Every setting is saved as it changes and restored the next time the app opens.

## The harness hunt

`hunt.json` at the repository root is served by GitHub Pages at `https://jakedbirch.github.io/Wind-chimes/hunt.json`, and the app reads it whenever the hidden-mode card is shown. To close the hunt after the tenth claim: set `"open": false` in `hunt.json` and push to `main` (Pages redeploys in a minute or two), and set the Google Form to no longer accept responses. The card then says the harnesses are gone and hides the claim button; phones that are offline keep the last answer they saw.

## Project layout

| Path | What it is |
| --- | --- |
| `index.html` | Controls and visualization. Sends settings to the native engine and draws its state. |
| `ios/App/App/ChimePhysics.swift` | Pendulum physics, wind model, gusts, scales and phone-motion input |
| `ios/App/App/ChimeVoices.swift` | Turns each strike into synth voices: the modes of a metal tube, by laws fitted to recordings of real chimes, or the recorded sample at the tube's pitch |
| `ios/App/App/UserSample.swift` | Prepares a mic recording for playback (trim, normalize, seamless loop, pitch estimate) and the on-disk sample bank |
| `ios/App/App/ChimeSynth.swift` | Real-time synthesizer: envelopes, filters and mixing on the audio thread |
| `ios/App/App/ChimeEngine.swift` | Runs it all: physics clock, CoreMotion, audio session and AVAudioEngine, interruption recovery |
| `ios/App/App/ChimeEnginePlugin.swift` | Capacitor plugin the page calls (`setParams`, `setPhysics`, `setSound`, `startStandby`, `setTriggerLevel`, `arm`, `disarm`, `stopRecording`, `cancelRecording`, `listSamples`, `saveSample`, `selectSample`, `deleteSample`, `gust`, `getState`) |
| `ios/App/App/MainViewController.swift` | Registers the plugin with Capacitor |
| `ios/App/App/Info.plist` | Background audio mode, microphone and motion usage strings, portrait-only on iPhone, light status bar, no-encryption declaration |
| `ios/App/App/Assets.xcassets` | App icon (1024×1024, rendered from `scripts/app-icon.html`: the chimes in the light palette with one struck tube lit gold) and launch screen |
| `scripts/reference/` | How the metal voice was fitted: the script that measures recorded strikes, the voice in Python, and what the recordings showed |
| `capacitor.config.json` | App name, bundle ID (`com.jakedbirch.windchimes`) and web directory |
| `.github/workflows/ios-build.yml` | Compiles the app on every push, so build errors show up early |
| `.github/workflows/testflight.yml` | Builds, signs and uploads a build to TestFlight |

`www/` is a build output (a copy of `index.html`) and is not committed.

## Shipping a TestFlight build

### One-time setup

1. **Join the Apple Developer Program** ($99/year) at <https://developer.apple.com/programs/>.
2. **Register the bundle ID.** In Certificates, Identifiers & Profiles → Identifiers, add an App ID with the bundle ID `com.jakedbirch.windchimes`. To use a different one, change `appId` in `capacitor.config.json` and `PRODUCT_BUNDLE_IDENTIFIER` in `ios/App/App.xcodeproj/project.pbxproj`.
3. **Create the app in App Store Connect.** My Apps → + → New App, pick that bundle ID. The name has to be unique on the App Store.
4. **Create an API key.** App Store Connect → Users and Access → Integrations → App Store Connect API → Team Keys → +. Give it the **Admin** role, which lets the workflow create signing certificates and profiles for you. Download the `.p8` file; Apple only lets you download it once.
5. **Add four repository secrets** (GitHub → Settings → Secrets and variables → Actions):

   | Secret | Value |
   | --- | --- |
   | `APP_STORE_CONNECT_API_KEY_ID` | The key's ID, e.g. `ABC123DEFG` |
   | `APP_STORE_CONNECT_ISSUER_ID` | The Issuer ID shown above the keys list |
   | `APP_STORE_CONNECT_API_KEY` | The full text of the `.p8` file, including the `BEGIN`/`END` lines |
   | `APPLE_TEAM_ID` | Your 10-character Team ID from <https://developer.apple.com/account> → Membership details |

Each run makes Xcode create an Apple Development certificate for its CI machine, and the workflow deletes it again afterwards (`scripts/asc-certs.mjs`). If a run still fails with **"Your account has reached the maximum number of certificates"**, older runs left some behind: in Certificates, Identifiers & Profiles → Certificates, revoke the Development ones you don't use.

### Each build

1. GitHub → Actions → **TestFlight** → **Run workflow**.
2. The build number is the workflow run number, so every run uploads a new build. Bump `MARKETING_VERSION` in `project.pbxproj` for a new version (1.0 → 1.1).
3. After Apple finishes processing (usually 5–30 minutes), the build appears under the app's TestFlight tab.
4. **Internal testers** (up to 100 App Store Connect users): add them to an internal group and they get the build right away.
   **External testers** (anyone with an email or public link): the first build of each version goes through Beta App Review, usually within a day.

## Local development

```sh
npm install
npm run sync      # copy index.html into the iOS project
npm run open:ios  # open in Xcode (macOS only), then Run on a simulator or device
```

Run `npm run sync` after every change to `index.html` before building in Xcode.
