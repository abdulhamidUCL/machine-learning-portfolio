import tkinter as tk
from tkinter import messagebox, ttk

import cv2

GREEN = "#1a9e3a"
RED = "#c62828"
ORANGE = "#e07b00"
GREY = "#666666"

SHORTCUTS = (
    "Control + Option   emergency stop (any app)\n"
    "Space   stop mouse control\n"
    "m   mirror preview on/off\n"
    "q / Esc   quit"
)


def add_row(panel, row, name, value_font):
    ttk.Label(panel, text=name, foreground=GREY).grid(row=row, column=0, sticky="w", pady=4)
    value = ttk.Label(panel, text="-", font=value_font)
    value.grid(row=row, column=1, sticky="w", padx=(12, 0), pady=4)
    return value


def build_window(title):
    """Create the window and return (root, widgets)."""
    root = tk.Tk()
    root.title(title)
    root.resizable(False, False)

    video = ttk.Label(root)
    video.grid(row=0, column=0, padx=12, pady=12)

    panel = ttk.Frame(root, padding=(0, 12, 16, 12))
    panel.grid(row=0, column=1, sticky="n")

    big = ("Helvetica", 18, "bold")
    normal = ("Helvetica", 14)
    widgets = {"root": root, "video": video, "photo": None}
    widgets["control"] = add_row(panel, 0, "Mouse control", big)
    widgets["gesture"] = add_row(panel, 1, "Gesture", normal)
    widgets["status"] = add_row(panel, 2, "Status", normal)
    widgets["hands"] = add_row(panel, 3, "Hands", normal)
    widgets["fps"] = add_row(panel, 4, "FPS", normal)
    widgets["status"].configure(width=26)

    buttons = ttk.Frame(panel)
    buttons.grid(row=5, column=0, columnspan=2, sticky="w", pady=(16, 16))
    widgets["start"] = ttk.Button(buttons, text="Start", takefocus=False)
    widgets["start"].pack(side="left")
    widgets["stop"] = ttk.Button(buttons, text="Stop", takefocus=False)
    widgets["stop"].pack(side="left", padx=(8, 0))

    ttk.Label(panel, text="Shortcuts", foreground=GREY).grid(row=6, column=0, columnspan=2, sticky="w")
    ttk.Label(panel, text=SHORTCUTS, justify="left").grid(row=7, column=0, columnspan=2, sticky="w", pady=(4, 0))
    return root, widgets


def show_frame(widgets, frame_bgr):
    """Display an OpenCV frame using Tk's built-in PPM support (no Pillow needed)."""
    rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    h, w = rgb.shape[:2]
    photo = tk.PhotoImage(data=f"P6 {w} {h} 255 ".encode() + rgb.tobytes())
    widgets["video"].configure(image=photo)
    widgets["photo"] = photo


def status_color(status):
    if status.startswith("PAUSED"):
        return ORANGE
    if status == "CLICK" or status.startswith(("Scrolling", "Swiped")):
        return GREEN
    if status.startswith(("No ", "Webcam")):
        return RED
    return ""


def update_panel(widgets, control_on, gesture, status, hand_count, fps):
    widgets["control"].configure(text="ON" if control_on else "OFF", foreground=GREEN if control_on else RED)
    widgets["gesture"].configure(text=gesture or "-")
    widgets["status"].configure(text=status, foreground=status_color(status))
    widgets["hands"].configure(text=str(hand_count))
    widgets["fps"].configure(text=f"{fps:.0f}")
    widgets["start"].state(["disabled"] if control_on else ["!disabled"])
    widgets["stop"].state(["!disabled"] if control_on else ["disabled"])


def show_error(title, message):
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror(title, message)
    root.destroy()
