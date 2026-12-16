# RasoiSense

Your kitchen's third umpire. RasoiSense listens to the kitchen on the phone itself and helps while you cook:

- **Listens:** counts pressure cooker whistles, and notices a boil-over or a gas hiss.
- **Watches:** remembers what went into the pot (salt, haldi, chilli), so "Did I add salt?" gets a real answer.
- **Thinks on the phone:** detection runs on the device and works with no internet.
- **Acts:** tells you when to switch off the stove, and alerts family if a flame is left on with nobody around.
- **Online extra:** with internet, Fireworks AI answers any cooking question in Hindi or English.

Built for the iQOO Builders Cup (Smart Living) and the Fireworks Ultra-fast Buildathon.

## Install the Android app

Every push to `main` builds the app on GitHub Actions and publishes `RasoiSense.apk` on the [latest release](../../releases/tag/latest). Install it on an Android 8+ phone, open it, tap **Start listening** and allow the microphone. Set the target whistle count; the phone speaks each whistle and tells you when to turn the stove off. **Try a sample kitchen** plays a recorded kitchen through the same detector if you have no cooker nearby.

The app is a small native wrapper (`android/`) around `web/app.html`, which adds Indian English voice alerts, vibration and keep-screen-awake. Build the page with `sh web/build_app.sh`.

## Pitch deck

`docs/RasoiSense_pitch.pdf` (also `.pptx`).

## What's here

| Folder | What it is |
| --- | --- |
| `web/` | Working on-device demo page. Play a sample kitchen or drop in your own recording; it counts whistles and flags gas hiss in the browser, with nothing sent anywhere. `detect.js` is the detector, `test.js` runs it on a WAV file with Node. |
| `video/` | Source of the 2D animated story video (Skia, 1920x1080, 30 fps), with the voice lines and sound effects. |

## Run the detector on a recording

```sh
node web/test.js kitchen.wav   # 16-bit 48 kHz mono WAV
```

## How the detector works

Short-time Fourier transform (2048-sample frames, 1024 hop). A frame counts as whistle when most of its energy sits in 1.5 to 6 kHz, the band is strongly tonal (peak at least 10x the band mean) and it is well above the room's noise floor; at least 0.45 s of such frames make one whistle. A gas hiss is at least 3 s of flat, noise-like sound above the floor.

## Render the video

```sh
cd video
python anim2.py mix                 # writes mix.wav
python anim2.py vchunk out.mp4 0 152
```
Needs `skia-python`, `numpy`, `soundfile` and `ffmpeg`.
