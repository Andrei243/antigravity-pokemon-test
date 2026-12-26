# The eyes of both kits' people (style guide, "Characters from files"): one way of painting an eye, its shape the
# kit's own. A patch's colour function and its outline, a side at a time, so the light is on the same side in both.
import numpy as np
from sculptkit import polygon, smoothstep
from peoplekit import P, A, W, K, THIRD


def lids(x, up=0.60, low=0.76, lift=0.13, square=2.6):
    """The eye's upper and lower edges at a place across it (x outward from the nose, -1 to 1): fuller over the pupil, lifted toward the outer corner."""
    q = np.clip(np.abs(x), 0, 1)
    top = up * (1 - q ** square) ** 0.5 + lift * x
    bottom = -low * (1 - np.clip(np.abs(x + 0.02), 0, 1) ** 2.5) ** 0.6 + lift * 0.55 * x
    return top, bottom


def eye(side, shape, iris=(0.60, 0.78), at=(-0.03, 0.06), lash=(0.115, 0.13), wing=(1.14, 0.40), light=((-0.2, 0.27, 0.155, 0.165), (0.21, -0.30, 0.075, 0.08))):
    """
    A lid line that is heavy over the pupil and runs out to a point at the outer corner, a thin one under it; the
    white in the lid's own shade above; an iris with a dark rim, darker under the lid, bright and fibred at its foot,
    the pupil deep in it; a large light up to the viewer's left, a small one down to the right and a glow along the foot.
    """
    xs = np.linspace(-0.93, 0.93, 25)
    edge = lambda x: lash[0] + lash[1] * np.clip((x + 1) / 2, 0, 1) ** 1.5
    up = [(x * side, lids(x / 0.95, **shape)[0] + edge(x)) for x in xs]
    dn = [(x * side, lids(x / 0.95, **shape)[1] - 0.03) for x in xs[::-1]]
    ring = up + ([(wing[0] * side, wing[1]), (0.99 * side, 0.06)] if wing else []) + dn + [(-0.99 * side, -0.16)]

    def colour(u, v):
        x = u * side
        top, low = lids(x / 0.95, **shape)
        soft = 0.035
        c = np.tile(K, (len(u), 1)).astype(float)
        def lay(mask, zone):
            nonlocal c
            m = np.clip(mask, 0, 1)[:, None]
            c = c * (1 - m) + np.asarray(zone) * m
        hole = smoothstep(0, soft, top - v) * smoothstep(0, soft, v - low) * smoothstep(0, soft, 0.94 - np.abs(x))
        under = 1 - smoothstep(0.0, 0.42, top - v)                                    # the lid's shade on the eye
        lay(hole, W * 0.93)
        c = c * (1 - (hole * under * 0.42))[:, None]
        px, py = (x - at[0]) / iris[0], (v - at[1]) / iris[1]
        rr = np.hypot(px, py); th = np.arctan2(py, px)
        inn = hole * (1 - smoothstep(0.95, 1.02, rr))
        fibre = 0.5 + 0.28 * np.sin(th * 23 + 3 * np.sin(th * 5)) + 0.22 * np.sin(th * 41 + 1.7)
        lay(inn, P)
        lay(inn * smoothstep(0.35, -0.75, py) * (0.55 + 0.45 * fibre) * smoothstep(0.3, 0.6, rr), A)     # brighter toward the foot
        lay(inn * smoothstep(0.1, 0.85, py) * 0.62, THIRD)
        lay(inn * smoothstep(0.80, 0.97, rr) * 0.8, K)
        lay(inn * (1 - smoothstep(0.36, 0.43, rr)), K)
        lay(inn * np.exp(-((rr - 0.72) / 0.12) ** 2) * smoothstep(-0.35, -0.8, py) * 0.5, W)             # the glow at its foot
        c = c * (1 - inn * under * 0.35)[:, None]
        for i, (lx, ly, rx, ry) in enumerate(light):
            lay(hole * (1 - smoothstep(0.85, 1.05 + 0.05 * i, np.hypot((u - lx) / rx, (v - ly) / ry))), W * (1.0 - 0.05 * i))
        return c
    return colour, polygon(ring)
