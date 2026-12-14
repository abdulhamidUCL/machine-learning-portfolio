import signal
import sys
import time

import pyautogui

from camera import CameraError, open_camera, read_frame
from config import CONTROL_HAND
from controller import new_mouse_state, update_mouse
from drawing import draw_active_region, draw_fingertips, draw_hand, draw_pinch_line, hand_title
from fingers import fingers_up
from gestures import classify_gesture
from hand_tracker import create_detector, detect_hands, select_control_hand, to_pixels, to_points_3d
from hotkey import emergency_keys_held
from ui import build_window, show_error, show_frame, update_panel

TITLE = "Virtual Mouse"
MAX_FAILED_READS = 30
FPS_SMOOTHING = 0.9


def update_fps(fps, prev_time, now):
    instant = 1 / max(now - prev_time, 1e-6)
    return instant if fps == 0 else FPS_SMOOTHING * fps + (1 - FPS_SMOOTHING) * instant


def set_control(app, on):
    app["control_on"] = on
    app["mouse"] = new_mouse_state()


def toggle_mirror(app):
    app["mirrored"] = not app["mirrored"]


def shutdown(app):
    """Stop mouse control first, then release the camera and close the window. Safe to call twice."""
    if not app["running"]:
        return
    app["running"] = False
    app["control_on"] = False
    if app["after_id"]:
        app["widgets"]["root"].after_cancel(app["after_id"])
    app["cap"].release()
    app["detector"].close()
    app["widgets"]["root"].destroy()


def process_hands(frame, hands):
    """Draw every hand and return (points, states, pixels) of the control hand, or Nones."""
    h, w = frame.shape[:2]
    control_hand = select_control_hand(hands, CONTROL_HAND)
    control = (None, None, None)
    for number, hand in enumerate(hands, start=1):
        is_control = hand is control_hand
        pixels = to_pixels(hand["landmarks"], w, h)
        points = to_points_3d(hand["landmarks"], w, h)
        states = fingers_up(points)
        if is_control:
            control = (points, states, pixels)
        draw_hand(frame, pixels, hand_title(number, hand, is_control), hand["label"], is_control)
        draw_fingertips(frame, pixels, states, is_control)
    return control


def control_mouse(app, points, states, frame):
    """Run the gesture logic if control is on. Returns (status, gesture) for the panel."""
    if app["control_on"] and emergency_keys_held():
        set_control(app, False)
        print("Emergency shortcut: mouse control disabled.")

    if not app["control_on"]:
        return "Press Start to control the mouse", classify_gesture(states) if states else None

    h, w = frame.shape[:2]
    try:
        status = update_mouse(app["mouse"], points, states, w, h, app["mirrored"])
    except pyautogui.FailSafeException:
        set_control(app, False)
        print("Fail-safe: mouse reached a screen corner. Mouse control disabled.")
        return "Fail-safe triggered - stopped", None
    return status, app["mouse"]["gesture"]["confirmed"]


def camera_failed(app):
    set_control(app, False)
    update_panel(app["widgets"], False, None, "Webcam stopped sending frames", 0, 0)
    print("Webcam stopped sending frames.")


def tick(app):
    """Process one camera frame, then schedule the next one."""
    if not app["running"]:
        return

    frame = read_frame(app["cap"], mirror=app["mirrored"])
    if frame is None:
        app["failed_reads"] += 1
        if app["failed_reads"] >= MAX_FAILED_READS:
            camera_failed(app)
            return
        app["after_id"] = app["widgets"]["root"].after(10, tick, app)
        return
    app["failed_reads"] = 0

    now = time.monotonic()
    app["fps"] = update_fps(app["fps"], app["prev_time"], now)
    app["prev_time"] = now

    timestamp_ms = int((now - app["start"]) * 1000)
    hands = detect_hands(app["detector"], frame, timestamp_ms, app["mirrored"])
    points, states, pixels = process_hands(frame, hands)
    status, gesture = control_mouse(app, points, states, frame)

    if pixels is not None and app["control_on"]:
        draw_pinch_line(frame, pixels, app["mouse"]["pinch"])
    draw_active_region(frame)
    show_frame(app["widgets"], frame)
    update_panel(app["widgets"], app["control_on"], gesture, status, len(hands), app["fps"])

    app["after_id"] = app["widgets"]["root"].after(1, tick, app)


def bind_controls(app):
    widgets = app["widgets"]
    root = widgets["root"]
    widgets["start"].configure(command=lambda: set_control(app, True))
    widgets["stop"].configure(command=lambda: set_control(app, False))
    root.bind("<space>", lambda event: set_control(app, False))
    root.bind("m", lambda event: toggle_mirror(app))
    root.bind("q", lambda event: shutdown(app))
    root.bind("<Escape>", lambda event: shutdown(app))
    root.protocol("WM_DELETE_WINDOW", lambda: shutdown(app))
    signal.signal(signal.SIGINT, lambda signum, frame: root.after(0, shutdown, app))


def run():
    try:
        cap = open_camera()
    except CameraError as error:
        print(error)
        show_error(TITLE, str(error))
        return 1

    try:
        detector = create_detector()
    except FileNotFoundError as error:
        cap.release()
        print(error)
        show_error(TITLE, str(error))
        return 1

    root, widgets = build_window(TITLE)
    now = time.monotonic()
    app = {
        "cap": cap,
        "detector": detector,
        "widgets": widgets,
        "running": True,
        "control_on": False,
        "mirrored": True,
        "mouse": new_mouse_state(),
        "fps": 0.0,
        "start": now,
        "prev_time": now,
        "failed_reads": 0,
        "after_id": None,
    }
    bind_controls(app)
    app["after_id"] = root.after(0, tick, app)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(run())
