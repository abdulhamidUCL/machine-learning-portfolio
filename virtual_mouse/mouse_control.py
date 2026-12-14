import numpy as np
import pyautogui

from config import DEAD_ZONE, FRAME_MARGIN, SMOOTHING

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True
SCREEN_W, SCREEN_H = pyautogui.size()


def active_region(frame_w, frame_h):
    return FRAME_MARGIN, FRAME_MARGIN, frame_w - FRAME_MARGIN, frame_h - FRAME_MARGIN


def frame_to_screen(x, y, frame_w, frame_h):
    """Map a point inside the active region of the camera frame to screen coordinates."""
    left, top, right, bottom = active_region(frame_w, frame_h)
    screen_x = np.interp(x, (left, right), (1, SCREEN_W - 2))
    screen_y = np.interp(y, (top, bottom), (1, SCREEN_H - 2))
    return float(screen_x), float(screen_y)


def smooth(previous, target):
    """Move a fraction of the way from the previous position towards the target."""
    if previous is None:
        return target
    px, py = previous
    tx, ty = target
    return px + (tx - px) / SMOOTHING, py + (ty - py) / SMOOTHING


def move_cursor(position, last_sent):
    """Move the real cursor unless the change is inside the dead zone. Returns the position sent."""
    if last_sent is not None:
        if abs(position[0] - last_sent[0]) < DEAD_ZONE and abs(position[1] - last_sent[1]) < DEAD_ZONE:
            return last_sent
    pyautogui.moveTo(int(position[0]), int(position[1]))
    return position


def click():
    pyautogui.click()


def scroll(lines):
    pyautogui.scroll(lines)


def switch_space(direction):
    """Swipe left shows the next Space (Ctrl+Right), swipe right the previous one (Ctrl+Left)."""
    pyautogui.hotkey("ctrl", "right" if direction == "left" else "left")
