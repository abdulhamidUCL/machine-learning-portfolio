import numpy as np

THUMBS = {
    "extended": [(225, 320), (200, 295)],
    "tucked_across_palm": [(275, 330), (320, 330)],
    "over_fist": [(270, 320), (310, 295)],
    "alongside_index": [(258, 318), (268, 290)],
}


def make_hand(thumb="extended", fingers=(1, 1, 1, 1), angle=0, scale=1.0, mirror=False):
    p = [None] * 21
    p[0] = (320, 400)
    p[1], p[2] = (285, 380), (255, 350)
    p[3], p[4] = THUMBS[thumb]
    xs = [290, 320, 350, 380]
    for f, up in enumerate(fingers):
        base = 5 + 4 * f
        x = xs[f]
        p[base], p[base + 1] = (x, 300), (x, 250)
        p[base + 2], p[base + 3] = ((x, 220), (x, 190)) if up else ((x, 285), (x, 310))
    pts = np.array(p, float) - p[0]
    if mirror:
        pts[:, 0] *= -1
    a = np.radians(angle)
    rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    pts = pts @ rot.T * scale + (320, 300)
    return [tuple(int(v) for v in q) for q in pts]
