import time

from config import (
    CLICK_COOLDOWN,
    MAX_SCROLL_LINES,
    GESTURE_FRAMES,
    PAUSE_FRAMES,
    PINCH_END_RATIO,
    PINCH_NEAR_RATIO,
    PINCH_START_RATIO,
    SCROLL_DEAD_ZONE,
    SCROLL_INVERT,
    SCROLL_SPEED,
    SWIPE_COOLDOWN,
    SWIPE_DISTANCE,
    SWIPE_WINDOW,
)
from fingers import INDEX_MCP, INDEX_TIP, THUMB_TIP, WRIST, distance, palm_width


def pinch_ratio(points):
    """Thumb-to-index distance divided by palm width, so it doesn't depend on hand size or distance."""
    return distance(points[THUMB_TIP], points[INDEX_TIP]) / max(palm_width(points), 1e-6)


def index_reaches_out(points):
    """In a pinch the index tip is beyond its knuckle; in a fist it curls back towards the wrist."""
    return distance(points[INDEX_TIP], points[WRIST]) > distance(points[INDEX_MCP], points[WRIST])


def new_pinch_state():
    return {"pinched": False, "last_click": float("-inf")}


def update_pinch(state, ratio, now=None):
    """Update the pinch state. Returns True only on the frame where a click should happen."""
    now = time.monotonic() if now is None else now

    if state["pinched"]:
        if ratio > PINCH_END_RATIO:
            state["pinched"] = False
        return False

    if ratio < PINCH_START_RATIO:
        state["pinched"] = True
        if now - state["last_click"] >= CLICK_COOLDOWN:
            state["last_click"] = now
            return True
    return False


def is_pinch_near(state, ratio):
    """True while pinched or while the fingers are closing in, so the cursor can hold still."""
    return state["pinched"] or ratio < PINCH_NEAR_RATIO


def classify_gesture(states):
    """Name the hand pose from the five finger states."""
    thumb, index, middle, ring, pinky = states
    if not any(states):
        return "fist"
    if all(states):
        return "open"
    if index and middle and not ring and not pinky:
        return "scroll"
    if index and not middle and not ring and not pinky:
        return "point"
    if index and middle and ring and not thumb and not pinky:
        return "swipe"
    return "other"


def new_gesture_state():
    return {"raw": None, "frames": 0, "confirmed": None}


def stabilize_gesture(state, raw):
    """Return the last gesture that was seen GESTURE_FRAMES frames in a row."""
    if raw == state["raw"]:
        state["frames"] += 1
    else:
        state["raw"], state["frames"] = raw, 1
    if state["frames"] >= GESTURE_FRAMES:
        state["confirmed"] = raw
    return state["confirmed"]


def update_pause(paused, gesture_state):
    """A held fist pauses; only a fully open hand resumes."""
    if gesture_state["confirmed"] == "fist" and gesture_state["frames"] >= PAUSE_FRAMES:
        return True
    if gesture_state["confirmed"] == "open":
        return False
    return paused


def new_scroll_state():
    return {"last_y": None, "carry": 0.0}


def update_scroll(state, hand_y, palm):
    """Turn vertical hand movement into whole scroll lines (positive = up)."""
    if state["last_y"] is None:
        state["last_y"] = hand_y
        return 0

    moved = (state["last_y"] - hand_y) / max(palm, 1e-6)
    state["last_y"] = hand_y
    if abs(moved) < SCROLL_DEAD_ZONE:
        return 0

    state["carry"] += moved * SCROLL_SPEED * (-1 if SCROLL_INVERT else 1)
    lines = int(state["carry"])
    state["carry"] -= lines
    return max(-MAX_SCROLL_LINES, min(MAX_SCROLL_LINES, lines))


def new_swipe_state():
    return {"history": [], "armed": True, "last_switch": float("-inf"), "last_direction": None}


def reset_swipe_motion(state):
    """Forget the movement and re-arm. Called when the hand leaves the swipe pose."""
    state["history"] = []
    state["armed"] = True


def update_swipe(state, hand_x, palm, now=None):
    """Return "left" or "right" on the frame a swipe is recognised, else None."""
    now = time.monotonic() if now is None else now
    history = state["history"]
    history.append((now, hand_x))
    while now - history[0][0] > SWIPE_WINDOW:
        history.pop(0)

    if not state["armed"] or now - state["last_switch"] < SWIPE_COOLDOWN:
        return None

    moved = (hand_x - history[0][1]) / max(palm, 1e-6)
    if abs(moved) < SWIPE_DISTANCE:
        return None

    direction = "left" if moved < 0 else "right"
    state["armed"] = False
    state["last_switch"] = now
    state["last_direction"] = direction
    state["history"] = []
    return direction
