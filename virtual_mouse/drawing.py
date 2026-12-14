import cv2

from fingers import FINGER_TIPS, INDEX_TIP, THUMB_TIP
from hand_tracker import HAND_CONNECTIONS
from mouse_control import active_region

HAND_COLORS = {"Left": (255, 128, 0), "Right": (0, 200, 255)}
UP_COLOR = (0, 255, 0)
DOWN_COLOR = (0, 0, 255)
CONTROL_COLOR = (255, 0, 255)
FONT = cv2.FONT_HERSHEY_SIMPLEX


def draw_hand(frame, points, title, label, is_control):
    color = HAND_COLORS.get(label, (0, 255, 0))

    for start, end in HAND_CONNECTIONS:
        cv2.line(frame, points[start], points[end], color, 2)
    for point in points:
        cv2.circle(frame, point, 4, (255, 255, 255), -1)

    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    top_left = (min(xs) - 15, min(ys) - 15)
    box_color = CONTROL_COLOR if is_control else color
    cv2.rectangle(frame, top_left, (max(xs) + 15, max(ys) + 15), box_color, 4 if is_control else 2)
    cv2.putText(frame, title, (top_left[0], max(top_left[1] - 8, 15)), FONT, 0.6, box_color, 2)


def draw_fingertips(frame, points, states, is_control):
    for tip, is_up in zip(FINGER_TIPS, states):
        cv2.circle(frame, points[tip], 8, UP_COLOR if is_up else DOWN_COLOR, -1)
    if is_control:
        cv2.circle(frame, points[INDEX_TIP], 14, CONTROL_COLOR, 2)


def hand_title(number, hand, is_control):
    tag = " [CONTROL]" if is_control else ""
    return f"#{number} {hand['label']} Hand {hand['score']:.2f}{tag}"


def draw_active_region(frame):
    h, w = frame.shape[:2]
    left, top, right, bottom = active_region(w, h)
    cv2.rectangle(frame, (left, top), (right, bottom), CONTROL_COLOR, 1)


def draw_pinch_line(frame, pixels, pinch):
    color = (0, 255, 0) if pinch["pinched"] else (200, 200, 200)
    cv2.line(frame, pixels[THUMB_TIP], pixels[INDEX_TIP], color, 3 if pinch["pinched"] else 1)
