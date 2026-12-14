import cv2


class CameraError(Exception):
    pass


def open_camera(index=0, width=640, height=480):
    cap = cv2.VideoCapture(index, cv2.CAP_AVFOUNDATION)
    if not cap.isOpened():
        raise CameraError(
            "Could not open the webcam. Check that no other app is using it and that "
            "your terminal/IDE has Camera access in System Settings > Privacy & Security > Camera."
        )
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    return cap


def read_frame(cap, mirror=True):
    """Return a frame (mirrored like a selfie view if mirror=True), or None if the read failed."""
    ok, frame = cap.read()
    if not ok or frame is None:
        return None
    return cv2.flip(frame, 1) if mirror else frame
