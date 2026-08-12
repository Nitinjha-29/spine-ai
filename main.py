"""Spine-AI: real-time posture monitor.

Watches your neck angle via webcam using MediaPipe Pose and beeps when
you've been slouching for too long.

Usage:
    python main.py
    python main.py --camera 1 --threshold 25
"""
import argparse
import sys

import cv2

import config
from posture_detector import PostureDetector


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Spine-AI posture monitor")
    parser.add_argument(
        "--camera", type=int, default=config.CAMERA_INDEX,
        help="Webcam index (default: %(default)s)",
    )
    parser.add_argument(
        "--threshold", type=float, default=config.NECK_INCLINATION_THRESHOLD,
        help="Neck inclination angle in degrees that counts as bad posture "
             "(default: %(default)s)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print(f"Error: could not open camera index {args.camera}", file=sys.stderr)
        sys.exit(1)

    detector = PostureDetector(threshold=args.threshold)
    print("Spine-AI running. Press 'q' to quit.")

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("Warning: failed to read frame from camera, stopping.", file=sys.stderr)
                break

            result, image = detector.process(frame)

            cv2.putText(
                image, result.status, (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, result.color, 3, cv2.LINE_AA,
            )
            if result.neck_inclination is not None:
                cv2.putText(
                    image,
                    f"Angle: {int(result.neck_inclination)} (limit: {int(args.threshold)})",
                    (30, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    config.COLOR_ACCENT, 2, cv2.LINE_AA,
                )

            cv2.imshow(config.WINDOW_NAME, image)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break
    finally:
        detector.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()