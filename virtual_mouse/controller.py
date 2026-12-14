from config import CONTROL_HAND
from fingers import INDEX_MCP, INDEX_TIP, MIDDLE_MCP, palm_width
from gestures import (
    classify_gesture,
    index_reaches_out,
    is_pinch_near,
    new_gesture_state,
    new_pinch_state,
    new_scroll_state,
    new_swipe_state,
    pinch_ratio,
    reset_swipe_motion,
    stabilize_gesture,
    update_pause,
    update_pinch,
    update_scroll,
    update_swipe,
)
from mouse_control import click, frame_to_screen, move_cursor, scroll, smooth, switch_space


def new_cursor_state():
    return {"smoothed": None, "last_sent": None}


def new_mouse_state():
    return {
        "cursor": new_cursor_state(),
        "pinch": new_pinch_state(),
        "scroll": new_scroll_state(),
        "swipe": new_swipe_state(),
        "gesture": new_gesture_state(),
        "paused": False,
    }


def stop_motion(mouse):
    mouse["cursor"] = new_cursor_state()
    mouse["scroll"] = new_scroll_state()
    mouse["pinch"]["pinched"] = False
    mouse["swipe"]["history"] = []


def handle_swipe(mouse, points, frame_w, mirrored):
    mouse["cursor"] = new_cursor_state()
    mouse["pinch"]["pinched"] = False
    swipe = mouse["swipe"]
    if not swipe["armed"]:
        target = "next" if swipe["last_direction"] == "left" else "previous"
        return f"Swiped {swipe['last_direction']} -> {target} Space (relax hand to swipe again)"

    knuckles_x = (points[INDEX_MCP][0] + points[MIDDLE_MCP][0]) / 2
    if not mirrored:
        knuckles_x = frame_w - knuckles_x
    direction = update_swipe(swipe, knuckles_x, palm_width(points))
    if direction:
        switch_space(direction)
        target = "next" if direction == "left" else "previous"
        return f"Swiped {direction} -> {target} Space"
    return "Swipe mode - move hand left/right"


def handle_scroll(mouse, points):
    mouse["cursor"] = new_cursor_state()
    mouse["pinch"]["pinched"] = False
    knuckles_y = (points[INDEX_MCP][1] + points[MIDDLE_MCP][1]) / 2
    lines = update_scroll(mouse["scroll"], knuckles_y, palm_width(points))
    if lines:
        scroll(lines)
    return f"Scrolling {lines:+d}" if lines else "Scroll mode - move hand up/down"


def handle_pinch(mouse, points):
    """Click on a pinch. Returns a status text if the pinch is in charge this frame, else None."""
    pinch = mouse["pinch"]
    if not index_reaches_out(points):
        pinch["pinched"] = False
        return None
    ratio = pinch_ratio(points)
    if update_pinch(pinch, ratio):
        click()
        return "CLICK"
    if is_pinch_near(pinch, ratio):
        return f"Pinch {ratio:.2f} - cursor held"
    return None


def handle_move(mouse, points, states, frame_w, frame_h, mirrored):
    cursor = mouse["cursor"]
    if not states[1]:
        mouse["cursor"] = new_cursor_state()
        return "Index finger down - stopped"

    x, y = points[INDEX_TIP][:2]
    if not mirrored:
        x = frame_w - x

    target = frame_to_screen(x, y, frame_w, frame_h)
    cursor["smoothed"] = smooth(cursor["smoothed"], target)
    cursor["last_sent"] = move_cursor(cursor["smoothed"], cursor["last_sent"])
    sx, sy = cursor["last_sent"]
    return f"Cursor: {int(sx)}, {int(sy)}"


def update_mouse(mouse, points, states, frame_w, frame_h, mirrored):
    """Decide what the control hand does this frame: pause, scroll, swipe, click or move. Returns a status text."""
    if points is None:
        stop_motion(mouse)
        mouse["gesture"] = new_gesture_state()
        return f"No {CONTROL_HAND} hand - stopped"

    gesture = stabilize_gesture(mouse["gesture"], classify_gesture(states))
    mouse["paused"] = update_pause(mouse["paused"], mouse["gesture"])
    if mouse["paused"]:
        stop_motion(mouse)
        return "PAUSED - open hand to resume"

    if gesture == "scroll":
        if mouse["gesture"]["raw"] == "scroll":
            return handle_scroll(mouse, points)
        stop_motion(mouse)
        return "Leaving scroll mode..."
    mouse["scroll"] = new_scroll_state()

    if gesture == "swipe":
        if mouse["gesture"]["raw"] == "swipe":
            return handle_swipe(mouse, points, frame_w, mirrored)
        stop_motion(mouse)
        return "Leaving swipe mode..."
    reset_swipe_motion(mouse["swipe"])

    pinch_status = handle_pinch(mouse, points)
    if pinch_status:
        return pinch_status
    return handle_move(mouse, points, states, frame_w, frame_h, mirrored)
