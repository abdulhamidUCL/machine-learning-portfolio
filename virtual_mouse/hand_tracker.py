from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python import vision

from config import MAX_HANDS

MODEL_PATH = Path(__file__).parent / "models" / "hand_landmarker.task"
HAND_CONNECTIONS = [(c.start, c.end) for c in vision.HandLandmarksConnections.HAND_CONNECTIONS]

# MediaPipe labels the subject's hands correctly on an unmirrored image.
# A mirrored image makes a left hand look like a right hand, so the label flips.
MODEL_EXPECTS_MIRRORED = False
SWAP_LABEL = {"Left": "Right", "Right": "Left"}


def create_detector():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    options = vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=MAX_HANDS,
        min_hand_detection_confidence=0.7,
        min_hand_presence_confidence=0.6,
        min_tracking_confidence=0.6,
    )
    return vision.HandLandmarker.create_from_options(options)


def correct_label(label, frame_is_mirrored):
    if frame_is_mirrored != MODEL_EXPECTS_MIRRORED:
        return SWAP_LABEL.get(label, label)
    return label


def detect_hands(detector, frame_bgr, timestamp_ms, frame_is_mirrored):
    """Return a list of hands: {"label", "score", "landmarks"} with the label as the person's real hand."""
    rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = detector.detect_for_video(image, timestamp_ms)

    hands = []
    for landmarks, handedness in zip(result.hand_landmarks, result.handedness):
        best = handedness[0]
        hands.append({
            "label": correct_label(best.category_name, frame_is_mirrored),
            "score": best.score,
            "landmarks": landmarks,
        })
    return hands


def to_pixels(landmarks, frame_width, frame_height):
    return [(int(lm.x * frame_width), int(lm.y * frame_height)) for lm in landmarks]


def to_points_3d(landmarks, frame_width, frame_height):
    """Pixel-scaled 3D points. MediaPipe's z uses roughly the same scale as x."""
    return [(lm.x * frame_width, lm.y * frame_height, lm.z * frame_width) for lm in landmarks]


def select_control_hand(hands, label):
    """The most confident hand with the given label, or None."""
    matching = [hand for hand in hands if hand["label"] == label]
    return max(matching, key=lambda hand: hand["score"], default=None)
