# Spine-AI

Real-time posture monitor. Uses your webcam and [MediaPipe Pose](https://developers.google.com/mediapipe)
to measure the angle between your ear and shoulder, and beeps when you've
been slouching past a configurable threshold.

## Why pose landmarks instead of face detection

Early prototypes of this used a Haar cascade face detector and inferred bad
posture from how far the face's on-screen position drifted from wherever it
happened to start. That drifts with how close you sit, camera angle, and
requires manually "resetting" a baseline. MediaPipe Pose instead gives real
ear/shoulder coordinates, so we compute an actual neck inclination angle —
more accurate, and no manual calibration step needed.

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

Optional flags:

```bash
python main.py --camera 1 --threshold 25
```

- `--camera` — webcam index (default `0`)
- `--threshold` — neck inclination in degrees that counts as bad posture (default `30`)

Press `q` to quit.

## Project structure

```
spine-ai/
├── main.py              # entry point: CLI args + video loop
├── posture_detector.py  # MediaPipe Pose wrapper + angle math
├── alert.py             # cross-platform, non-blocking beep
├── config.py             # thresholds, colors, camera settings
└── requirements.txt
```

## Notes

- The audio alert uses `winsound` on Windows and falls back to a terminal
  bell on macOS/Linux, so it won't crash when deployed on non-Windows
  machines or CI.
- Alerts are throttled (default: once every 2s) instead of firing every
  frame, and run on a background thread so they don't stall the video loop.