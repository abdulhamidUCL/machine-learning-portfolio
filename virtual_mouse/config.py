CONTROL_HAND = "Right"   # "Right" or "Left": the only hand that moves the cursor
MAX_HANDS = 2            # hands MediaPipe looks for; more hands = more work per frame

FRAME_MARGIN = 100       # pixels of the camera frame ignored on each side, so screen edges are reachable
SMOOTHING = 5            # higher = smoother but slower cursor (1 = no smoothing)
DEAD_ZONE = 2            # screen pixels; smaller movements are ignored to stop jitter

PINCH_START_RATIO = 0.25 # thumb-index distance / palm width below which a pinch starts (click)
PINCH_END_RATIO = 0.40   # the pinch only ends above this, so one pinch can't click twice
PINCH_NEAR_RATIO = 0.50  # the cursor freezes below this so it doesn't drift while you pinch
CLICK_COOLDOWN = 0.3     # seconds; minimum time between two clicks

GESTURE_FRAMES = 3       # a new gesture must be seen this many frames in a row before it counts
PAUSE_FRAMES = 8         # a fist must be held this many frames (~0.3 s) to pause
SCROLL_SPEED = 20        # scroll lines per palm-width of vertical hand movement
SCROLL_DEAD_ZONE = 0.01  # per-frame movement (in palm widths) ignored as jitter
SCROLL_INVERT = False    # True flips the scroll direction
MAX_SCROLL_LINES = 6     # per frame; stops a tracking glitch from causing a big jump

SWIPE_DISTANCE = 1.2     # palm widths the hand must move sideways to count as a swipe
SWIPE_WINDOW = 0.5       # seconds; the movement must happen within this time (slow drift is ignored)
SWIPE_COOLDOWN = 1.0     # seconds between two Space switches
