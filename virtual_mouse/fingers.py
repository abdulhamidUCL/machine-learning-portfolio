import numpy as np

WRIST = 0
THUMB_TIP = 4
INDEX_MCP, INDEX_TIP = 5, 8
MIDDLE_MCP = 9
PINKY_MCP = 17

FINGER_NAMES = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_PIPS = [None, 6, 10, 14, 18]

EXTENDED_RATIO = 1.1
THUMB_OUT_RATIO = 0.6


def distance(a, b):
    return float(np.linalg.norm(np.subtract(a, b)))


def palm_width(points):
    return distance(points[INDEX_MCP], points[PINKY_MCP])


def is_thumb_up(points):
    return distance(points[THUMB_TIP], points[INDEX_MCP]) > palm_width(points) * THUMB_OUT_RATIO


def is_finger_up(points, tip, pip):
    return distance(points[tip], points[WRIST]) > distance(points[pip], points[WRIST]) * EXTENDED_RATIO


def fingers_up(points):
    """Return 5 booleans (thumb, index, middle, ring, pinky). Points can be 2D or 3D."""
    states = [is_thumb_up(points)]
    for tip, pip in zip(FINGER_TIPS[1:], FINGER_PIPS[1:]):
        states.append(is_finger_up(points, tip, pip))
    return states
