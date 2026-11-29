# Pikachu-Gmax sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pikachugmax.py -- <the export's Pikachu-Gmax.glb> <out.glb>
#
# The design, from the two pictures: Pikachu grown round and heavy. Largest first: a great lightning bolt of a tail,
# glowing pale yellow, rising from the back to well over the head, its last zag the widest; a body that is one fat
# round ball, widest low, the head sunk into its top front with no neck; a jagged crest of lightning crackling down the
# back on the +X side; the head with Pikachu's face (black eyes with a white glint, round red cheeks, a dot of a nose,
# a small closed w of a smile); short ears pointing up and back, black over their last third; tiny arms tucked on the
# belly, small feet under it; two brown stripes across the back. The red clouds wind about the bolt over the head.
# pikachu.py builds as it is read, so its face is copied here (its colours, its eye) and grown with the head.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, slab, srgb, inside, unit, eye_look, polygon, args, on_ell, max_clouds,
                       MAX_RED)

YELLOW, INK, RED, BROWN = "#F8D23A", "#1E1E26", "#E2392E", "#8A5428"
NOSE, MOUTH = "#2A2026", "#5A2228"
BOLT, BOLT_GLOW = "#FFEC5A", "#FFE23A"

B, BR = np.array([0.0, 0.02, 0.295]), np.array([0.3, 0.28, 0.29])       # the body's ball
H, HR = np.array([0.0, -0.09, 0.55]), np.array([0.183, 0.157, 0.145])   # the head, sunk into its top front
G = HR[0] / 0.142                                                         # against Pikachu's own head


def pear(V):
    V = V.copy(); s = 1 - 0.1 * V[:, 2]
    V[:, 0] *= s; V[:, 1] *= s
    return V


def bolt_frame():
    ex = unit(0.85, 0.52, 0.0)               # across: square to the front camera's line, so both boards see its face
    return ex, np.array([0, 0, 1.0])


def pikachu_gmax(src, out):
    k = Kit(src, coat="fur")

    k.add("body", ell(B, BR, deform=pear), YELLOW, "body")
    k.add("head", ell(H, HR), YELLOW, "head")
    k.add("jowl", ell(H + np.array([0, 0.03, -0.06]), (0.15, 0.12, 0.09)), YELLOW, "head")
    k.add("nape", ell((0, -0.02, 0.5), (0.2, 0.17, 0.1)), YELLOW, "body")

    # Small feet under the front of the ball, tiny arms tucked on the belly
    k.add("foot", ell((0.13, -0.17, 0.04), (0.075, 0.095, 0.045)), YELLOW, "leg{s}", mirror=True)
    k.add("arm", tube([(0.2, -0.17, 0.38), (0.17, -0.25, 0.34), (0.11, -0.29, 0.31)], [0.045, 0.04, 0.036]),
          YELLOW, "arm{s}", mirror=True)
    k.add("paw", ell((0.095, -0.3, 0.305), (0.038, 0.034, 0.034)), YELLOW, "arm{s}", mirror=True)

    # Short pointed ears up and back, flat front to back, black over their last third (a loose tip a little fuller)
    EA = unit(0.42, 0.42, 0.8)
    EO = np.array([0.075, -0.04, 0.62])
    EL = 0.21
    TS = np.round(np.arange(-0.1, 1.0001, 0.1), 3)
    def ear_r(t):
        if t <= 0.4:
            return 0.036 + 0.016 * min(max(t, 0) / 0.4, 1)
        return 0.052 * (1 - ((t - 0.4) / 0.63) ** 1.6)
    RS = [max(ear_r(t), 0.005) for t in TS]
    PTS = [EO + EA * EL * t for t in TS]
    flat = unit(0, 1, -0.4)
    k.add("ear", blade(PTS, RS, flat, 0.5), YELLOW, "ear{s}", mirror=True)
    TIP = TS >= 0.65
    k.add("eartip", blade([p for p, w in zip(PTS, TIP) if w], [r + 0.003 for r, w in zip(RS, TIP) if w], flat, 0.52),
          INK, "ear{s}", fuse=False, mirror=True)

    # Two brown stripes across the back (lens patches cast from behind)
    LENS = polygon([(-1, 0), (-0.8, 0.45), (-0.4, 0.82), (0, 1), (0.4, 0.82), (0.8, 0.45), (1, 0),
                    (0.8, -0.45), (0.4, -0.82), (0, -1), (-0.4, -0.82), (-0.8, -0.45)])
    for zc, hw in ((0.47, 0.13), (0.38, 0.16)):
        p, n = on_ell(B, BR, (0, 1, (zc - B[2]) / 0.25))
        k.decal(p, n, (hw, 0.026), BROWN, eps=0.003, outline=LENS, rings=10, segs=64)

    # The tail: a great flat bolt rising from the back to over the head, glowing, its last zag the widest
    ex, ez = bolt_frame()
    root = np.array([0.03, 0.27, 0.43])
    S = 0.82
    BOLT_LINE = [(-0.035, 0.0), (0.05, 0.27), (-0.045, 0.31), (0.06, 0.58), (-0.05, 0.63), (0.05, 0.94),
                 (0.25, 0.94), (0.17, 0.61), (0.26, 0.56), (0.14, 0.3), (0.21, 0.26), (0.035, 0.0)]
    k.add("tailbolt", slab([(a * S * 1.25, b * S) for a, b in BOLT_LINE], root, ex, ez, 0.03), BOLT, "tail", fuse=False,
          glow=BOLT_GLOW)
    k.add("tailroot", ell(root + np.array([0.0, -0.02, 0.0]), (0.04, 0.035, 0.04)), YELLOW, "tail")

    # A jagged crest of lightning crackling down the back on the +X side, in a plane both boards see
    h = unit(0.62, 0.78, 0.0)
    outline = []
    angs = np.linspace(math.radians(-55), math.radians(70), 15)
    for i, a in enumerate(angs):
        r = 0.355 if i % 2 == 0 else 0.305
        outline.append((r * math.cos(a), r * math.sin(a)))
    for a in angs[::-1]:
        outline.append((0.25 * math.cos(a), 0.25 * math.sin(a)))
    k.add("crest", slab(outline, B + np.array([0, 0, 0.02]), h, (0, 0, 1.0), 0.024), BOLT, "body", fuse=False,
          glow=BOLT_GLOW)

    # The face: round red cheeks, a dot of a nose, a small closed w of a smile
    def on_head(d, lift=0.0):
        return on_ell(H, HR, d, lift)[0]
    dc = unit(0.8, -0.55, -0.08)
    k.decal(on_head(dc), dc, (0.041 * G, 0.039 * G), RED, eps=0.003, rings=10, segs=40, mirror=True)
    k.add("nose", ell(on_head((0, -1, 0.0), -0.002), (0.009, 0.006, 0.006)), NOSE, "head", fuse=False, surface="skin")
    CY, CM = srgb(YELLOW), srgb(MOUTH)
    def smile(u, v):
        c = np.tile(CY, (len(u), 1))
        c[(np.abs(v - 0.3 * np.cos(2 * math.pi * u)) < 0.3) & (np.abs(u) < 0.88)] = CM
        return c
    dm = unit(0, -1, -0.3)
    k.decal(on_head(dm), dm, (0.042, 0.028), smile, eps=0.003, rings=12, segs=48)

    # Black eyes with a white glint, Pikachu's own grown with the head
    CI = srgb(INK)
    def eye(u, v):
        c = np.tile(CI, (len(u), 1))
        c[((u - 0.12) / 0.36) ** 2 + ((v - 0.36) / 0.32) ** 2 < 1] = (1, 1, 1)
        return c
    de = unit(0.46, -0.87, 0.18)
    E = on_head(de)
    def eyes(state):
        k.decal(E, de, (0.024 * G, 0.027 * G), eye_look(state, eye, CY, CI), eps=0.004, rings=20, segs=56, mirror=True)

    # The red clouds winding about the bolt, over the head and under the bolt's top
    c = root + ex * 0.08 + ez * 0.5
    for i, w in enumerate(max_clouds(c, 0.2, 0.055, n=2, arc=360, turn=150, sweep=90, rise=0.35)):
        k.add(f"cloud{i}", w, MAX_RED, "tail", fuse=False, glow=MAX_RED)

    k.build(voxel=0.007)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    pikachu_gmax(*args())
