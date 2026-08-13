"""Configuration for Spine-AI posture detector.

Keeping tunables in one place makes the app easy to adjust without
touching detection logic, and easy to override from the CLI in main.py.
"""

NECK_INCLINATION_THRESHOLD = 30  # degrees; posture flagged "bad" above this
CAMERA_INDEX = 0
MIN_DETECTION_CONFIDENCE = 0.5
MIN_TRACKING_CONFIDENCE = 0.5

ALERT_FREQUENCY_HZ = 2000
ALERT_DURATION_MS = 100
ALERT_COOLDOWN_SECONDS = 2.0  # don't beep on every single frame

# BGR tuples (OpenCV convention)
COLOR_GOOD = (127, 255, 0)
COLOR_BAD = (50, 50, 255)
COLOR_ACCENT = (255, 127, 0)

WINDOW_NAME = "Spine-AI"
