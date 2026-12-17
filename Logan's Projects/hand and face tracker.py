"""
Head & Hand Tracker
-------------------
Uses your webcam + MediaPipe to track:
  * Head  - face mesh, head rotation (yaw / pitch / roll) and which way you're looking
  * Hands - up to 2 hands, 21 landmarks each, left/right label, and raised-finger count

Controls:
  q / Esc  - quit
  m        - toggle full face mesh
  t        - toggle motion trails
  c        - calibrate head "center" to your current head position

Requires: pip install opencv-python mediapipe
Model files live in the ./models folder next to this script.
"""

import math
import time
from collections import deque
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python import vision

MODEL_DIR = Path(__file__).parent / "models"
HAND_MODEL = MODEL_DIR / "hand_landmarker.task"
FACE_MODEL = MODEL_DIR / "face_landmarker.task"

HAND_CONNECTIONS = vision.HandLandmarksConnections.HAND_CONNECTIONS
FACE_OVAL = vision.FaceLandmarksConnections.FACE_LANDMARKS_FACE_OVAL
FACE_TESSELATION = vision.FaceLandmarksConnections.FACE_LANDMARKS_TESSELATION
FACE_FEATURES = (
    vision.FaceLandmarksConnections.FACE_LANDMARKS_LEFT_EYE
    + vision.FaceLandmarksConnections.FACE_LANDMARKS_RIGHT_EYE
    + vision.FaceLandmarksConnections.FACE_LANDMARKS_LEFT_EYEBROW
    + vision.FaceLandmarksConnections.FACE_LANDMARKS_RIGHT_EYEBROW
    + vision.FaceLandmarksConnections.FACE_LANDMARKS_LIPS
)

NOSE_TIP = 1
FINGER_TIPS = [8, 12, 16, 20]   # index, middle, ring, pinky
FINGER_PIPS = [6, 10, 14, 18]

HAND_COLORS = {"Left": (255, 140, 0), "Right": (0, 200, 255)}  # BGR
HEAD_COLOR = (0, 255, 120)
TRAIL_LEN = 40


# ---------------------------------------------------------------- helpers
def to_px(lm, w, h):
    return int(lm.x * w), int(lm.y * h)


def dist(a, b):
    return math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))


def count_fingers(lms):
    """Count raised fingers. Works at any hand rotation by comparing
    distances from the wrist instead of raw up/down positions."""
    wrist = lms[0]
    count = 0
    for tip, pip in zip(FINGER_TIPS, FINGER_PIPS):
        if dist(lms[tip], wrist) > dist(lms[pip], wrist) * 1.1:
            count += 1
    # Thumb: extended if its tip is farther from the pinky base than its IP joint
    if dist(lms[4], lms[17]) > dist(lms[3], lms[17]) * 1.1:
        count += 1
    return count


def gesture_name(lms, fingers):
    if dist(lms[4], lms[8]) < dist(lms[5], lms[0]) * 0.25:
        return "Pinch / OK"
    return {0: "Fist", 1: "One", 2: "Peace", 3: "Three", 4: "Four", 5: "Open hand"}[fingers]


def head_angles(matrix):
    """Yaw, pitch, roll in degrees from MediaPipe's 4x4 facial transformation matrix."""
    r = np.array(matrix)[:3, :3]
    pitch = math.degrees(math.atan2(r[2, 1], r[2, 2]))
    yaw = math.degrees(math.asin(max(-1.0, min(1.0, -r[2, 0]))))
    roll = math.degrees(math.atan2(r[1, 0], r[0, 0]))
    return yaw, pitch, roll


def head_direction(yaw, pitch, thresh=12):
    horiz = "Right" if yaw > thresh else "Left" if yaw < -thresh else ""
    vert = "Up" if pitch > thresh else "Down" if pitch < -thresh else ""
    return " ".join(filter(None, [vert, horiz])) or "Forward"


def draw_connections(img, lms, connections, color, w, h, thickness=1):
    for c in connections:
        cv2.line(img, to_px(lms[c.start], w, h), to_px(lms[c.end], w, h), color, thickness, cv2.LINE_AA)


def draw_trail(img, trail, color):
    pts = list(trail)
    for i in range(1, len(pts)):
        thickness = max(1, int(6 * i / len(pts)))
        cv2.line(img, pts[i - 1], pts[i], color, thickness, cv2.LINE_AA)


def label(img, text, org, color=(255, 255, 255), scale=0.6):
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv2.LINE_AA)


# ---------------------------------------------------------------- main
def main():
    for p in (HAND_MODEL, FACE_MODEL):
        if not p.exists():
            raise SystemExit(f"Missing model file: {p}")

    hand_tracker = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(HAND_MODEL)),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=2,
        min_hand_detection_confidence=0.6,
        min_tracking_confidence=0.5,
    ))
    face_tracker = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(FACE_MODEL)),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
        output_facial_transformation_matrixes=True,
    ))

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise SystemExit("Could not open the camera.")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    show_mesh, show_trails = False, True
    head_trail = deque(maxlen=TRAIL_LEN)
    hand_trails = {"Left": deque(maxlen=TRAIL_LEN), "Right": deque(maxlen=TRAIL_LEN)}
    center_offset = (0.0, 0.0)  # yaw/pitch calibration
    start = time.monotonic()
    last_ts, prev_t, fps = -1, time.monotonic(), 0.0

    print("Tracking started. Press 'q' in the video window to quit.")
    while True:
        ok, frame = cap.read()
        if not ok:
            print("Camera frame not received; stopping.")
            break

        frame = cv2.flip(frame, 1)  # mirror view (selfie mode)
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        ts = int((time.monotonic() - start) * 1000)
        ts = max(ts, last_ts + 1)  # timestamps must strictly increase
        last_ts = ts

        face_res = face_tracker.detect_for_video(mp_image, ts)
        hand_res = hand_tracker.detect_for_video(mp_image, ts)

        # ---------------- head
        head_info = "Head: not detected"
        yaw = pitch = None
        if face_res.face_landmarks:
            lms = face_res.face_landmarks[0]
            if show_mesh:
                draw_connections(frame, lms, FACE_TESSELATION, (90, 90, 90), w, h)
            draw_connections(frame, lms, FACE_OVAL, HEAD_COLOR, w, h, 2)
            draw_connections(frame, lms, FACE_FEATURES, HEAD_COLOR, w, h, 1)

            nose = to_px(lms[NOSE_TIP], w, h)
            head_trail.append(nose)
            cv2.circle(frame, nose, 5, (0, 0, 255), -1)

            if face_res.facial_transformation_matrixes:
                yaw, pitch, roll = head_angles(face_res.facial_transformation_matrixes[0])
                yaw -= center_offset[0]
                pitch -= center_offset[1]
                direction = head_direction(yaw, pitch)
                head_info = f"Head: {direction}  yaw {yaw:+.0f}  pitch {pitch:+.0f}  roll {roll:+.0f}"
                # arrow from nose showing where the head points
                tip = (int(nose[0] + yaw * 3), int(nose[1] - pitch * 3))
                cv2.arrowedLine(frame, nose, tip, (0, 0, 255), 3, cv2.LINE_AA, tipLength=0.3)
                xs = [p.x for p in lms]
                ys = [p.y for p in lms]
                label(frame, direction, (int(min(xs) * w), int(min(ys) * h) - 10), HEAD_COLOR, 0.8)
        else:
            head_trail.clear()

        # ---------------- hands
        hand_lines = []
        seen = set()
        for lms, handed in zip(hand_res.hand_landmarks, hand_res.handedness):
            side = handed[0].category_name  # "Left" / "Right"
            color = HAND_COLORS.get(side, (255, 255, 255))
            seen.add(side)

            draw_connections(frame, lms, HAND_CONNECTIONS, color, w, h, 2)
            for lm in lms:
                cv2.circle(frame, to_px(lm, w, h), 4, (255, 255, 255), -1)

            fingers = count_fingers(lms)
            gesture = gesture_name(lms, fingers)
            palm = to_px(lms[9], w, h)
            hand_trails.setdefault(side, deque(maxlen=TRAIL_LEN)).append(to_px(lms[8], w, h))

            wrist = to_px(lms[0], w, h)
            label(frame, f"{side}: {gesture} ({fingers})", (wrist[0] - 60, wrist[1] + 30), color)
            hand_lines.append((f"{side} hand: {fingers} fingers, {gesture}, pos ({palm[0]}, {palm[1]})", color))

        for side, trail in hand_trails.items():
            if side not in seen:
                trail.clear()

        if show_trails:
            draw_trail(frame, head_trail, (0, 0, 255))
            for side, trail in hand_trails.items():
                draw_trail(frame, trail, HAND_COLORS.get(side, (255, 255, 255)))

        # ---------------- HUD
        now = time.monotonic()
        fps = 0.9 * fps + 0.1 * (1.0 / max(now - prev_t, 1e-6))
        prev_t = now

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 40 + 28 * (len(hand_lines) + 1)), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.45, frame, 0.55, 0)
        label(frame, f"FPS {fps:.0f}", (w - 110, 28), (200, 200, 200))
        label(frame, head_info, (12, 28), HEAD_COLOR)
        y = 56
        if not hand_lines:
            label(frame, "Hands: none detected", (12, y), (200, 200, 200))
        for text, color in hand_lines:
            label(frame, text, (12, y), color)
            y += 28
        label(frame, "q: quit   m: mesh   t: trails   c: center head", (12, h - 15), (220, 220, 220), 0.5)

        cv2.imshow("Head & Hand Tracker", frame)
        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), 27):
            break
        if key == ord("m"):
            show_mesh = not show_mesh
        elif key == ord("t"):
            show_trails = not show_trails
        elif key == ord("c") and yaw is not None:
            center_offset = (center_offset[0] + yaw, center_offset[1] + pitch)
        if cv2.getWindowProperty("Head & Hand Tracker", cv2.WND_PROP_VISIBLE) < 1:
            break

    cap.release()
    cv2.destroyAllWindows()
    hand_tracker.close()
    face_tracker.close()


if __name__ == "__main__":
    main()
