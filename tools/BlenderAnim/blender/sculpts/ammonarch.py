# Ammonarch (No. 2139 of our own, grown from Omastar) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ammonarch.py -- <the export's Ammonarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2139-Ammonarch.jpg): Omastar grown back into the sea's old lord: its
# shell a great ridged ammonite, four times its head, rib upon rib in umber, sand and the blue-grey of deep water, two
# rows of broken stone spikes round its outer whorl; its cream beak become a visor of split rock; its pale blue skin sunk
# to slate, with a heavy-lidded old eye on each side; and its four arms become sixteen, teal and navy, set with suckers.
# The spiral is Omanyte's (omanyte.py's whorl_at). It hangs in the water as its export does, turned a little so that its
# coil shows; what sets it down is the tips of its arms.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, hull, torus, srgb, inside, smoothstep, unit, spline, outward, sibling, args

whorl_at = sibling("omanyte").whorl_at
rock = sibling("pincerex").spike
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
iris = sibling("naiadeon").iris

UMBER, BROWN, SAND, PALE, BLUE, BLUE2 = "#7D7262", "#958870", "#AA9E84", "#BDB399", "#587689", "#456074"
STONE, STONE2, DARK, CREASE = "#837E72", "#6E6A61", "#2B2F36", "#453F38"
SKIN, SKIN2, FOLD = "#3E6472", "#2E4C5C", "#6B9AA0"
TEAL, TEAL2, NAVY, NAVY2, SUCKER, INK = "#3F9088", "#357A7C", "#2F5878", "#284863", "#94B3AE", "#10181E"

YAW = math.radians(17)                                                                  # its face toward -X, its coil toward the front camera
RM = np.array([[math.cos(YAW), math.sin(YAW), 0], [-math.sin(YAW), math.cos(YAW), 0], [0, 0, 1.0]])
CC = np.array([0, 0.075, 0.565])
SH = dict(r_end=0.265, th_end=115.0, grow=2.12, hc=0.43, wx=(0.066, 0.4), sq=2.15)


def turn(p):
    return np.asarray(p, float) @ RM.T


def put(shape):
    return turn(shape[0]), shape[1]


def on_shell(th, phi, off=0.0, scale=1.0):
    return turn(whorl_at(CC, np.asarray(th, float), np.asarray(phi, float), off=off, scale=scale, **SH))


# ---- the shell --------------------------------------------------------------------------------------------------------------
def add_shell(k):
    """The coil: rib upon rib, each a roll standing off the wall, in bands of the sea's colours and the shore's."""
    end = SH["th_end"]
    first = end - 1130.0
    k.add("wall", outward(sheet(lambda u, v: on_shell(first + u * (end - 3 - first), math.pi + 2 * math.pi * v, scale=0.93), 150, 21, 0.008)), CREASE, "body", fuse=False, surface="shell")
    k.add("lining", outward(sheet(lambda u, v: on_shell(end - 75 + u * 74, math.pi + 2 * math.pi * v, scale=0.86), 10, 33, 0.008)), DARK, "body", fuse=False, surface="shell")
    band = (SAND, BROWN, UMBER, PALE, BROWN, BLUE, BROWN, SAND, UMBER, SAND, BROWN, BLUE2, BLUE, SAND, BROWN, UMBER, PALE, BROWN, BLUE, BLUE2, BLUE, BROWN, SAND, UMBER, SAND, BLUE, BROWN, PALE, UMBER)
    rs = np.random.RandomState(2139)
    th, i = end, 0
    while th > end - 1105:
        turns = (end - th) / 360
        wide = (6.1 if turns < 1.02 else 10.5 if turns < 2 else 21.0) * rs.uniform(0.75, 1.3)
        lift = max(0.013 * 2.12 ** (-turns), 0.0035) * rs.uniform(0.8, 1.2) * (1.5 if i == 0 else 1.0)
        a0, a1, wob, ph = th - wide * 1.12, th, rs.uniform(0.6, 1.6), rs.uniform(0, 6)
        nv = 23 if turns < 1.02 else 15 if turns < 2 else 11
        def at(u, v):
            phi = (v - 0.5) * math.radians(296)
            t = a0 + (a1 - a0) * u + (wob * np.sin(3 * phi + ph) + 2.4 * np.cos(phi)) * (1 if i else 0.5)
            return on_shell(t, phi, off=lift * np.sin(np.pi * (0.06 + 0.88 * u)) ** 0.7)
        k.add(f"rib{i}", outward(sheet(at, 4, nv, 0.005)), band[i % len(band)] if i else SAND, "body", fuse=False, surface="shell")
        th -= wide; i += 1
    for s in (1, -1):                                                                       # the coil's eye
        k.add(f"eye{s}", put(ell(CC + (s * 0.05, 0, 0), (0.0285, 0.021, 0.021), sub=3)), SAND, "body", fuse=False, surface="shell")
    # the spikes: broken stone, two rows round the outer whorl and small ones on the keel between
    n = 0
    for j, th in enumerate(np.linspace(80, -128, 11)):
        for s in (1, -1):
            t = th + 7 * s
            size = (0.62, 0.85, 0.72, 1.15, 0.9, 1.25, 1.05, 1.2, 0.85, 0.95, 0.65)[j] * (1.0 if s > 0 else 0.92)
            p, q = on_shell(t, 0.62 * s), on_shell(t, 0.5 * s, scale=0.4)
            d = unit(*(unit(*(p - q)) + 0.16 * unit(*(on_shell(t - 8, 0.6 * s) - on_shell(t, 0.6 * s)))))
            k.add(f"spike{n}", rock(p, d, 0.102 * size, 0.037 * size, 300 + n), (STONE, STONE2)[n % 2], "body", fuse=False, surface="shell"); n += 1
    for j, th in enumerate(np.linspace(88, -118, 9)):
        p, q = on_shell(th, 0.0), on_shell(th, 0.0, scale=0.4)
        k.add(f"keel{j}", rock(p, unit(*(p - q)), 0.05 + 0.014 * (j % 3), 0.024, 500 + j), STONE2 if j % 2 else STONE, "body", fuse=False, surface="shell")


# ---- the beast in it ----------------------------------------------------------------------------------------------------------
HC, HR = np.array([0, -0.205, 0.4]), np.array([0.15, 0.135, 0.125])


def add_head(k):
    k.add("head", put(ell(HC, HR)), SKIN, "head")
    k.add("throat", put(ell((0, -0.1, 0.405), (0.125, 0.15, 0.085))), SKIN2, "head")
    k.add("chin", put(ell((0, -0.23, 0.31), (0.12, 0.105, 0.09))), SKIN, "head")
    # the lids: heavy folds round each eye, and a bag under it
    for s in (1, -1):
        e = HC + np.array([0.112 * s, -0.095, 0.022]); n = unit(0.78 * s, -0.62, 0.08)
        k.add(f"orbit{s}", put(ell(e - n * 0.022, (0.055, 0.05, 0.052))), SKIN, "head")
        up = np.array([0, 0, 1.0]); a = np.cross(up, n)
        for i, (r, w, q0, q1) in enumerate(((0.058, 0.0135, -20, 200), (0.061, 0.0105, 195, 345))):
            Q = [e + (a * math.cos(math.radians(q)) * r * 1.08 + up * math.sin(math.radians(q)) * r * 0.86) - n * (0.012 + 0.006 * (i == 1)) for q in np.linspace(q0, q1, 8)]
            k.add(f"fold{i}{s}", put(tube(Q, [w * 0.4, w * 0.9, w, w, w, w, w * 0.9, w * 0.4], seg=12, per=4)), FOLD, "head")
    # the visor: plates of split rock hung from the brow over where its mouth is
    for i, (x, z, d, L, w, c) in enumerate(((0.0, 0.448, (0.0, -0.55, -1), 0.17, 0.05, STONE), (0.052, 0.44, (0.1, -0.5, -1), 0.145, 0.042, STONE2), (-0.052, 0.44, (-0.1, -0.5, -1), 0.145, 0.042, STONE2), (0.088, 0.425, (0.22, -0.3, -1), 0.095, 0.032, STONE), (-0.088, 0.425, (-0.22, -0.3, -1), 0.095, 0.032, STONE))):
        p = np.array([x, -0.318 + 3.2 * x * x, z]); d = unit(*d); n = unit(x * 4, -1, 0.55); n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
        rs = np.random.RandomState(40 + i)
        P = [p + s * a * w + d * b * L + n * c_ for a, b, c_ in ((-0.8, -0.12, -0.03), (0.8, -0.12, -0.03), (-0.9, 0.0, 0.012), (0.9, 0.03, 0.01), (0.1, -0.05, 0.026), (-1.0, 0.42, 0.006), (0.95, 0.5, 0.004), (0.05 + rs.uniform(-0.2, 0.2), 0.38, 0.034), (0.1 * (1 if x >= 0 else -1), 1.0, -0.004), (-0.6, 0.45, -0.03), (0.6, 0.45, -0.03))]
        k.add(f"visor{i}", hull(turn(P), merge=4), c, "head", fuse=False, surface="shell")


# the arms: (degrees round from the front toward +X, where it starts, its line in reach and height, the bend sideways, thickness, colour)
ARMS = [(-8, [(0.05, 0.3), (0.12, 0.24), (0.15, 0.17), (0.2, 0.125), (0.255, 0.14), (0.27, 0.175)], 0.05, 0.034, TEAL),
        (22, [(0.05, 0.31), (0.1, 0.25), (0.105, 0.18), (0.15, 0.12), (0.215, 0.115), (0.25, 0.14)], 0.045, 0.036, TEAL),
        (-34, [(0.05, 0.31), (0.13, 0.27), (0.185, 0.21), (0.235, 0.175), (0.29, 0.19), (0.3, 0.23)], -0.05, 0.034, NAVY),
        (48, [(0.06, 0.31), (0.12, 0.24), (0.14, 0.17), (0.195, 0.13), (0.26, 0.15), (0.265, 0.2)], 0.05, 0.034, NAVY),
        (-60, [(0.06, 0.32), (0.14, 0.31), (0.2, 0.27), (0.235, 0.29), (0.235, 0.35), (0.2, 0.385), (0.175, 0.36)], -0.03, 0.032, NAVY),
        (76, [(0.06, 0.31), (0.13, 0.25), (0.19, 0.205), (0.25, 0.215), (0.285, 0.26), (0.265, 0.3), (0.235, 0.285)], 0.03, 0.033, TEAL2),
        (-84, [(0.06, 0.31), (0.13, 0.25), (0.17, 0.18), (0.225, 0.155), (0.27, 0.185)], 0.04, 0.031, TEAL),
        (104, [(0.05, 0.3), (0.11, 0.23), (0.14, 0.165), (0.195, 0.135), (0.24, 0.16)], -0.04, 0.03, NAVY),
        (-112, [(0.05, 0.3), (0.1, 0.23), (0.13, 0.16), (0.18, 0.13), (0.22, 0.15)], 0.04, 0.029, NAVY),
        (135, [(0.04, 0.3), (0.08, 0.22), (0.1, 0.15), (0.15, 0.115), (0.19, 0.13)], 0.04, 0.028, TEAL2),
        (-142, [(0.04, 0.3), (0.08, 0.22), (0.1, 0.15), (0.145, 0.12), (0.18, 0.14)], -0.04, 0.028, TEAL),
        (5, [(0.02, 0.29), (0.05, 0.22), (0.055, 0.16), (0.09, 0.115), (0.135, 0.113)], -0.04, 0.028, NAVY2),
        (-48, [(0.03, 0.29), (0.07, 0.21), (0.1, 0.15), (0.155, 0.118), (0.205, 0.125)], 0.05, 0.029, NAVY2),
        (62, [(0.03, 0.29), (0.07, 0.2), (0.09, 0.14), (0.14, 0.112), (0.19, 0.118)], -0.05, 0.028, TEAL),
        (175, [(0.02, 0.29), (0.05, 0.21), (0.05, 0.15), (0.09, 0.12), (0.13, 0.13)], 0.03, 0.026, NAVY2),
        (-15, [(0.07, 0.33), (0.125, 0.3), (0.165, 0.245), (0.225, 0.235), (0.27, 0.265)], 0.055, 0.03, TEAL2)]


def add_arms(k):
    o = np.array([0, -0.2, 0])
    for i, (a, L, bend, r, c) in enumerate(ARMS):
        q = math.radians(a); d, s = np.array([math.sin(q), -math.cos(q), 0]), np.array([math.cos(q), math.sin(q), 0])
        m = len(L) - 1
        L = [(R * (1 + 0.24 * (j / m)), z) for j, (R, z) in enumerate(L)]
        P = [o + d * R + s * bend * 1.25 * math.sin(2.6 * j / m * math.pi / 1.6) * (j / m) ** 0.6 + np.array([0, 0, z]) for j, (R, z) in enumerate(L)]
        W = [r * 0.86 * (1.15 - 0.42 * j / m) * (1 if j < m - 1 else 0.8 if j == m - 1 else 0.3) for j in range(m + 1)]
        k.add(f"arm{i}", outward(put(tube(P, W, seg=12, per=6))), c, "head", fuse=False, surface="skin")
        if i in (0, 1, 2, 3, 4, 5, 6, 15):                                                  # suckers, on those the cameras see
            Q = spline(P, n=61); T = np.gradient(Q, axis=0); Wd = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, m + 1), W)
            for h, j in enumerate((20, 27, 34, 41, 47)):
                t = unit(*T[j]); side = unit(*np.cross(t, (0, 0, 1.0))); up = np.cross(side, t)
                n = unit(*(up * 0.75 + d * 0.7 + side * (0.6 if h % 2 else -0.6))); n = unit(*(n - t * (n @ t)))
                w = Wd[j]
                k.add(f"sucker{i}_{h}", put(ell(Q[j] + n * w * 0.93, (w * 0.33, w * 0.33, w * 0.33), sub=2)), SUCKER, "head", fuse=False, surface="skin")


OLD = [(-1.0, -0.3), (-0.55, 0.38), (0.0, 0.62), (0.55, 0.6), (1.0, 0.2), (0.8, -0.4), (0.35, -0.78), (-0.2, -0.82), (-0.7, -0.62)]


def ammonarch(src, out):
    k = Kit(src, coat="scales")
    add_shell(k)
    add_head(k)
    add_arms(k)
    k.build(voxel=0.0078, smooth=4, band=0.009, wband=0.04)
    E = []
    for s in (1, -1):
        n = turn(unit(0.78 * s, -0.62, 0.08)); p = turn(HC + np.array([0.122 * s, -0.104, 0.022]))
        E.append((steady(k, p, n, reach=0.0025), n))
    look = iris("#D8CB9A", "#8C8468", INK, "#EADFB6", slit=0.52)
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.044, 0.036), OLD, look, SKIN, INK, rimwide=1.16, shut=1.06, line=0.17, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    ammonarch(*args())
