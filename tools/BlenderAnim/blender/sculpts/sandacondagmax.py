# Sandaconda's Gigantamax form sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sandacondagmax.py -- <Sandaconda-Gmax.glb> <out.glb>
# Grown from sandaconda.py and silicobra.py (sibling): the line's pale skull of a face with its two great nostrils,
# its brown cap, its fangs and its eye ringed red under a heavy lid.
#
# The design, from the two pictures (they overrule the game's older sculpt, a twister of brown tube): a whirlwind
# made of the snake itself. Largest mass first: a broad cushion of sand, wider than the model is tall, mottled brown
# and tan, two streamers of sand flung from its edges, one rising at the left and one drooping at the right; under it
# the snake's body wound in a cone of tight coils narrowing to its tail at the bottom point, cream, the outer face of
# every coil a band of tan diamonds in a net of black; the tail's tip hooked at the point. Out of the cushion's top
# the head, small: a pale skull with the two round dark nostrils, a short horn on its crown. Crimson clouds beside
# the head. The skeleton is root and body (0, 0, 0.4) alone: everything is on the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, hull, srgb, inside, unit, args, sibling, lumpy, spline, max_clouds, MAX_RED)

sa = sibling("sandaconda")
si = sa.si

CREAM, NET, DIAMOND = "#ECE6D6", "#1E1C1A", "#D6CAB2"
SAND, SAND_LT, SAND_DK, SAND_UNDER = "#8C766A", "#A8907E", "#6C5A50", "#5E524C"
FACE, CAP = sa.FACE, sa.CAP
NOSTRIL, NOSTRIL_RING = sa.NOSTRIL, sa.NOSTRIL_RING

TURNS = 4.5
SAND_C, SAND_R = np.array([0.0, 0.02, 0.64]), np.array([0.44, 0.4, 0.12])

FACE_F = si.Face(skull=(0.03, 0.0, 0.86), skull_r=(0.102, 0.108, 0.086),
                 snout=(0.03, -0.096, 0.842), snout_r=(0.077, 0.096, 0.062), size=0.096)
EYEDIR = unit(0.74, -0.42, 0.34)


def coil_line(n=400):
    t = np.linspace(0, 1, n)
    a = 2 * math.pi * TURNS * t + 0.6
    rr = 0.035 + 0.215 * t ** 1.1
    P = np.stack([rr * np.cos(a), rr * np.sin(a), 0.075 + 0.5 * t], axis=1)
    R = 0.032 + 0.05 * t
    return t, a, P, R


def coils(k):
    t, a, P, R = coil_line()
    k.add("coil", tube(P[::8].tolist() + [P[-1].tolist()], list(R[::8]) + [R[-1]], seg=20, per=6), CREAM, "body",
          surface="scales")
    # the tail's tip hooked out at the cone's point
    p0 = P[0]
    k.add("tailtip", tube([p0, p0 + (0.03, -0.03, -0.03), p0 + (0.075, -0.05, -0.04), p0 + (0.1, -0.06, -0.01)],
                          [0.032, 0.028, 0.022, 0.017]), CREAM, "body", surface="scales")
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])

    def place(Q):
        idx = np.empty(len(Q), int)
        for i in range(0, len(Q), 4000):
            d = ((Q[i:i + 4000, None, :] - P[None]) ** 2).sum(2)
            idx[i:i + 4000] = d.argmin(1)
        q = Q - P[idx]
        out = np.stack([np.cos(a[idx]), np.sin(a[idx]), np.zeros(len(Q))], axis=1)
        ph = np.arctan2(q[:, 2], (q * out).sum(1))
        dist = np.linalg.norm(q, axis=1)
        return idx, ph, dist

    def band(Q):
        idx, ph, dist = place(Q)
        near = (dist < R[idx] + 0.03) & (Q[:, 2] < 0.57)
        return idx, ph, near * inside(-0.15 - ph, 0.03) * inside(ph - 0.95, 0.03)

    def lines(Q, idx, ph):
        u = cum[idx] / 0.1
        v = (ph - 0.4) / 1.1
        fa, fb = (u + v) % 1.0, (u - v) % 1.0
        g = np.minimum(np.minimum(fa, 1 - fa), np.minimum(fb, 1 - fb))
        return inside(g - 0.1, 0.015)

    def net(Q):
        idx, ph, b = band(Q)
        edge = 1 - inside(np.abs(ph - 0.4) - 0.47, 0.03)           # the band's two black borders
        return b * np.maximum(lines(Q, idx, ph), edge)

    def fill(Q):
        idx, ph, b = band(Q)
        return b
    k.paint(fill, DIAMOND, on=["coil"])
    k.paint(net, NET, on=["coil"])


def sand(k):
    k.add("sand", ell(SAND_C, SAND_R, deform=lumpy(6, 3, 0.1)), SAND, "body", surface="fur")
    rs = np.random.RandomState(3)
    for i in range(9):
        th = 2 * math.pi * (i + 0.4 * rs.rand()) / 9
        r = 0.34 + 0.04 * rs.rand()
        c = SAND_C + np.array([math.cos(th) * r, math.sin(th) * r * 0.9, -0.01 + 0.04 * rs.rand()])
        s = 0.09 + 0.03 * rs.rand()
        k.add(f"lump{i}", ell(c, (s * 1.3, s * 1.1, s * 0.85)), SAND, "body", surface="fur")
    # the two streamers: long flattened tongues of sand leaving the whirl nearly level and tapering to points, one
    # lifting gently at the left, one trailing low at the right (wider than thick: squashed upright)
    k.add("streamL", blade([(-0.3, 0.06, 0.65), (-0.44, 0.1, 0.67), (-0.54, 0.15, 0.71), (-0.61, 0.2, 0.77)],
                           [0.1, 0.085, 0.06, 0.026], (0, 0, 1), 0.36), SAND, "body", surface="fur")
    k.add("streamR", blade([(0.3, -0.03, 0.62), (0.44, -0.07, 0.6), (0.54, -0.1, 0.56), (0.61, -0.12, 0.52)],
                           [0.1, 0.085, 0.06, 0.026], (0, 0, 1), 0.36), SAND, "body", surface="fur")
    # mottling, and the darker underside round the coils
    for j, (c, r, col) in enumerate((((-0.2, -0.22, 0.7), (0.12, 0.08, 0.06), SAND_LT),
                                     ((0.18, -0.25, 0.66), (0.1, 0.07, 0.06), SAND_DK),
                                     ((0.3, 0.15, 0.72), (0.12, 0.09, 0.06), SAND_LT),
                                     ((-0.28, 0.2, 0.7), (0.1, 0.08, 0.06), SAND_DK),
                                     ((0.0, -0.33, 0.6), (0.09, 0.06, 0.06), SAND_LT),
                                     ((-0.55, 0.13, 0.7), (0.08, 0.06, 0.06), SAND_LT),
                                     ((0.55, -0.09, 0.57), (0.08, 0.06, 0.06), SAND_DK))):
        k.paint(lambda P, c=np.array(c), r=np.array(r): inside(np.linalg.norm((P - c) / r, axis=1) - 1, 0.2), col,
                on=["sand", "lump", "stream"])
    k.paint(lambda P: inside(P[:, 2] - 0.545, 0.012) * inside(np.hypot(P[:, 0], P[:, 1]) - 0.36, 0.02), SAND_UNDER,
            on=["sand", "lump"])


def head(k):
    f = FACE_F
    si.face(k, f, FACE, bone="body")
    sa.cap(k, f)
    k.add("neck", ell((0.03, 0.03, 0.77), (0.095, 0.095, 0.08)), FACE, "body")
    # a short horn on the crown, leaning back
    b = f.skull + np.array([0.0, 0.02, 0.06])
    k.add("horn", hull([b + (-0.022, -0.02, 0), b + (0.022, -0.02, 0), b + (-0.022, 0.025, 0), b + (0.022, 0.025, 0),
                        b + (0.0, 0.07, 0.085)]), "#C8C2B6", "body", fuse=False, surface="shell")
    sa.fangs(k, f)
    si.nostrils(k, f, NOSTRIL, ring=NOSTRIL_RING, x=0.5, z=0.25, half=(0.3, 0.3), eps=0.003)


def clouds(k):
    for i, sh in enumerate(max_clouds(FACE_F.skull + (0.0, 0.03, 0.01), 0.25, 0.045, n=2, arc=180, turn=90,
                                      sweep=70, rise=0.2)):
        k.add(f"maxcloud{i}", sh, MAX_RED, "body", fuse=False, glow=MAX_RED)


def fixbones(k):
    """sandaconda.py's fangs go on the head bone; this skeleton has the body alone."""
    for p in k.parts:
        if p["bone"] not in k.bones:
            p["bone"] = "body"


def sandacondagmax(src, out_path):
    k = Kit(src, coat="scales")
    coils(k)
    sand(k)
    head(k)
    clouds(k)
    fixbones(k)
    k.build(voxel=0.0075, smooth=4, band=0.006, wband=0.05)
    k.eye_states(si.lay_eyes(k, FACE_F, EYEDIR, (0.041, 0.041), CAP, sa.eye_open(), eps=0.003))
    k.export(out_path)


if __name__ == "__main__":
    sandacondagmax(*args())
