"""Core posture-detection logic built on MediaPipe Pose.

Why MediaPipe pose instead of the face-cascade approaches in the earlier
prototypes: a Haar cascade only gives you the face bounding box, so
"posture" has to be guessed from how far the face's y (or x) position
drifts from wherever it happened to start. That's sensitive to how close
you sit, camera angle, and where you happened to be looking when you
pressed reset. Pose landmarks give an actual ear and shoulder position, so
we can measure the neck's inclination angle directly -- a much more
stable and meaningful signal, and it doesn't need a manual "reset
baseline" step at all.
"""
import math
import time
from dataclasses import dataclass
from typing import List, Optional, Tuple

import cv2
import mediapipe as mp

import config
from alert import beep

Point = List[float]


@dataclass
class PostureResult:
    status: str
    color: Tuple[int, int, int]
    neck_inclination: Optional[float]
    landmarks_found: bool


def calculate_angle(a: Point, b: Point) -> float:
    """Angle (degrees, 0-360) of the line from a to b relative to horizontal."""
    radians = math.atan2(b[1] - a[1], b[0] - a[0])
    angle = math.degrees(radians)
    if angle < 0:
        angle += 360
    return angle


class PostureDetector:
    """Wraps MediaPipe Pose and turns landmarks into a posture verdict."""

    def __init__(self, threshold: float = config.NECK_INCLINATION_THRESHOLD):
        self.threshold = threshold
        self._mp_pose = mp.solutions.pose
        self._mp_drawing = mp.solutions.drawing_utils
        self.pose = self._mp_pose.Pose(
            min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE,
        )
        self._last_alert_time = 0.0

    def process(self, frame):
        """Run detection on a single BGR frame.

        Returns (PostureResult, annotated_bgr_image).
        """
        h, w = frame.shape[:2]
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = self.pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        if not results.pose_landmarks:
            return PostureResult("No person detected", config.COLOR_BAD, None, False), image

        landmarks = results.pose_landmarks.landmark
        ear = self._point(landmarks, self._mp_pose.PoseLandmark.LEFT_EAR, w, h)
        shoulder = self._point(landmarks, self._mp_pose.PoseLandmark.LEFT_SHOULDER, w, h)

        offset_angle = calculate_angle(ear, shoulder)
        neck_inclination = abs(90 - abs(offset_angle))

        if neck_inclination < self.threshold:
            result = PostureResult("Good posture :)", config.COLOR_GOOD, neck_inclination, True)
        else:
            result = PostureResult("Sit straight!", config.COLOR_BAD, neck_inclination, True)
            self._maybe_alert()

        self._draw(image, results, ear, shoulder)
        return result, image

    def _maybe_alert(self) -> None:
        now = time.time()
        if now - self._last_alert_time >= config.ALERT_COOLDOWN_SECONDS:
            beep(config.ALERT_FREQUENCY_HZ, config.ALERT_DURATION_MS)
            self._last_alert_time = now

    @staticmethod
    def _point(landmarks, landmark_id, w: int, h: int) -> Point:
        lm = landmarks[landmark_id.value]
        return [lm.x * w, lm.y * h]

    def _draw(self, image, results, ear: Point, shoulder: Point) -> None:
        self._mp_drawing.draw_landmarks(
            image, results.pose_landmarks, self._mp_pose.POSE_CONNECTIONS
        )
        cv2.line(
            image,
            (int(ear[0]), int(ear[1])),
            (int(shoulder[0]), int(shoulder[1])),
            config.COLOR_ACCENT,
            4,
        )

    def close(self) -> None:
        self.pose.close()