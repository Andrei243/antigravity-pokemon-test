# Tornadus in its Therian Forme, sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tornadustherian.py -- <Tornadus-Therian.glb> <out.glb>
#
# Another body than the Incarnate genie (tornadus.py is the example for its palette, its solid points and its fierce
# yellow eyes under a scowling brow). From the references: a great green bird standing upright on short thick legs, its
# body a pear, broad and low; two great wings raised in a V, each a fan of thick feathers tipped purple, a purple knob at
# the bend; a purple bow of a mark across the chest, a small red diamond on the belly, purple patches on the hips; a
# green hawk's head on a short thick neck, a white star over each cheek under a yellow eye, white curls of hair behind
# it with two curled white horns, a thin purple feeler swept back from the brow; the tail a thick purple stem rising out
# of a white cloud behind the hips, up behind the +X wing to a great spiral, two yellow knobs on it; purple talons.
# The joints: body (0, 0, 0.366), wings (+-0.07, 0, 0.446), tail (0, 0.03, 0.246), head (0, -0.02, 0.496),
# legs (+-0.05, -0.02, 0.266).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, slab, srgb, inside, smoothstep, unit, eye_look, polygon, on_ell, args,
                       sibling)

T = sibling("tornadus")

GREEN, DARKGREEN, PURPLE, LIGHTPURPLE = "#5C9A3A", "#3E7028", "#8E62B4", "#A27CC6"
WHITE, CLOUD_SHADE, RED, YELLOW = "#F4F4F6", "#C4C8D2", "#E2341E", "#F4C232"
EYEYEL, INK, PUPIL = "#F4D23A", "#1E1418", "#141012"

H = np.array([0.0, -0.095, 0.645])            # the head's middle
HR = np.array([0.076, 0.092, 0.078])
EYE_DIR = unit(0.6, -0.72, 0.24)
SH = np.array([0.125, 0.005, 0.5])           # where the right wing leaves the shoulder
WX = unit(0.93, 0.3, 0.0)                    # the wing's plane: out and swept a little back ...
WZ = unit(0.0, 0.22, 1.0)                    # ... and up, leaning back
WN = np.cross(WX, WZ); WN /= np.linalg.norm(WN)


def wing_point(u, v, off=0.0):
    return SH + u * WX + v * WZ + off * WN


def body(k):
    k.add("belly", ell((0, 0.0, 0.33), (0.135, 0.115, 0.13)), GREEN, "body")
    k.add("chest", ell((0, -0.01, 0.45), (0.12, 0.1, 0.1)), GREEN, "body")
    k.add("shoulder", ell((0.1, 0.0, 0.49), (0.055, 0.06, 0.055)), GREEN, "wing{s}", mirror=True)
    k.add("neck", tube([(0, -0.01, 0.5), (0, -0.045, 0.58), (0, -0.06, 0.62)], [0.07, 0.058, 0.05]), GREEN, "head")
    # the purple bow across the chest: its top dipping to a notch at the middle, its lower edge to a point
    def bow(P):
        ax = np.abs(P[:, 0]) / 0.125
        top = 0.495 - 0.045 * (1 - ax)
        bot = 0.375 + 0.07 * ax
        return inside(ax - 1, 0.03) * inside(P[:, 2] - top, 0.003) * inside(bot - P[:, 2], 0.003) * (P[:, 1] < -0.03)
    k.paint(bow, PURPLE, on=["chest", "belly"])
    # purple patches on the hips and the back
    k.paint(T.blob_mask([((0.13, 0.03, 0.27), 0.032), ((-0.13, 0.03, 0.27), 0.03), ((0.12, 0.07, 0.36), 0.022),
                         ((-0.11, 0.08, 0.36), 0.022), ((0.05, 0.11, 0.42), 0.026)]), PURPLE, on=["belly", "thigh"])
    # the small red diamond low on the belly
    k.decal((0.012, -0.112, 0.3), unit(0.05, -1, 0.1), (0.016, 0.022), srgb(RED), eps=0.003,
            outline=polygon([(0, 1), (1, 0), (0, -1), (-1, 0)]), rings=10, segs=48)


def legs(k):
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"thigh{sd}", ell(np.array((0.092, -0.025, 0.2)) * m, (0.085, 0.085, 0.1)), GREEN, f"leg{sd}")
        k.add(f"shin{sd}", tube([np.array((0.105, -0.035, 0.15)) * m, np.array((0.11, -0.05, 0.06)) * m],
                                [0.052, 0.044]), GREEN, f"leg{sd}")
        foot = np.array((0.112, -0.07, 0.035)) * m
        k.add(f"foot{sd}", ell(foot, (0.042, 0.055, 0.026)), GREEN, f"leg{sd}")
        for j, a in enumerate((-28, 0, 28)):
            d = np.array((math.sin(math.radians(a)) * s, -math.cos(math.radians(a)), -0.25))
            b = foot + d * np.array((0.03, 0.045, 0.0)) + (0, 0, -0.004)
            k.add(f"talon{sd}{j}", T.spike(b, b + unit(*d) * 0.055, 0.015, n=6, flat=0.8), PURPLE, f"leg{sd}",
                  fuse=False, surface="shell")
        b = foot + (0.0, 0.035, 0.0)
        k.add(f"talon{sd}3", T.spike(b, b + unit(0, 1, -0.4) * 0.04, 0.014, n=6, flat=0.8), PURPLE, f"leg{sd}",
              fuse=False, surface="shell")


# --- the wings: a fan of thick feathers on a broad membrane, raised in a V ------------------------------------------
FEATHERS = [  # root (u, v), angle from +u (degrees), length, purple share at the tip
    ((0.12, 0.155), 78, 0.165, 0.4), ((0.13, 0.145), 60, 0.185, 0.38), ((0.135, 0.125), 42, 0.19, 0.36),
    ((0.13, 0.1), 24, 0.18, 0.34), ((0.12, 0.072), 7, 0.16, 0.32), ((0.1, 0.042), -12, 0.14, 0.3),
    ((0.075, 0.012), -32, 0.115, 0.28), ((0.045, -0.02), -52, 0.095, 0.26)]


def feather_outline(root, ang, L, w, t0=0.0):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    full = [(0.0, 0.36), (0.35, 0.5), (0.72, 0.42), (0.92, 0.2), (1.0, 0.0)]
    if t0 > 0:
        h0 = float(np.interp(t0, [p[0] for p in full], [p[1] for p in full]))
        prof = [(t0, h0)] + [p for p in full if p[0] > t0]
    else:
        prof = full
    pts = [(t * L, -h * w) for t, h in prof] + [(t * L, h * w) for t, h in reversed(prof[:-1])]
    return [(root[0] + a * c - b * s_, root[1] + a * s_ + b * c) for a, b in pts]


def wings(k):
    for i, (root, ang, L, tip) in enumerate(FEATHERS):
        L = L * 1.18
        off = 0.004 * (1 if i % 2 else -1)
        w = 0.056 if i < 6 else 0.05
        k.add(f"feather{i}", slab(feather_outline(root, ang, L, w), wing_point(0, 0, off), WX, WZ, 0.02), GREEN,
              "wing{s}", fuse=False, mirror=True, surface="fur")
        k.add(f"feathertip{i}", slab(feather_outline(root, ang, L * 1.02, w * 1.06, t0=1 - tip),
                                     wing_point(0, 0, off), WX, WZ, 0.028), PURPLE, "wing{s}", fuse=False,
              mirror=True, surface="fur")
    k.add("membrane", slab([(-0.01, -0.035), (-0.01, 0.04), (0.09, 0.17), (0.14, 0.17), (0.155, 0.1), (0.125, 0.03),
                            (0.07, -0.035), (0.03, -0.065)], wing_point(0, 0), WX, WZ, 0.024), GREEN, "wing{s}",
          fuse=False, mirror=True, surface="fur")
    # the arm along the wing's leading edge, fused into the shoulder, and the purple knob at its bend
    k.add("arm", tube([SH + (-0.02, 0, -0.01), wing_point(0.07, 0.08), wing_point(0.125, 0.15)], [0.04, 0.032, 0.026]),
          GREEN, "wing{s}", mirror=True)
    kb = wing_point(0.125, 0.155, -0.01)
    k.add("knob", hull([kb + d * r for d, r in ((WX, 0.026), (-WX, 0.026), (WN, 0.024), (-WN, 0.024),
                                                (-WZ, 0.022))] + [kb + WZ * 0.045 - WX * 0.03]),
          PURPLE, "wing{s}", fuse=False, mirror=True, surface="shell")


# --- the head ---------------------------------------------------------------------------------------------------------
def head(k):
    k.add("head", ell(H, HR), GREEN, "head")
    k.add("snout", ell(H + (0, -0.07, -0.02), (0.04, 0.05, 0.036)), GREEN, "head")
    k.add("brow", tube([H + (0.012, -0.075, 0.036), H + (0.04, -0.062, 0.05), H + (0.062, -0.035, 0.05)],
                       [0.012, 0.014, 0.012]), GREEN, "head", mirror=True)
    # the white curls behind the head
    for i, (x, y, z, r) in enumerate([(0.0, 0.03, 0.05, 0.05), (0.055, 0.025, 0.02, 0.046), (-0.055, 0.025, 0.02, 0.046),
                                      (0.06, 0.035, -0.04, 0.042), (-0.06, 0.035, -0.04, 0.042), (0.0, 0.06, -0.01, 0.05),
                                      (0.035, 0.045, 0.07, 0.036), (-0.035, 0.045, 0.07, 0.036)]):
        k.add(f"hair{i}_", ell(H + (x, y, z), (r, r * 0.9, r)), WHITE, "head")
    # two curled white horns over the crown, out and back
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        P = [H + np.array(p) * m for p in ((0.03, -0.01, 0.06), (0.07, -0.02, 0.09), (0.1, 0.0, 0.085),
                                            (0.1, 0.025, 0.06), (0.08, 0.02, 0.045))]
        k.add(f"horn{sd}", tube(P, [0.02, 0.019, 0.017, 0.015, 0.013]), WHITE, "head", fuse=False, surface="fur")
    # two thin purple feelers from the brow: a long one swept up, back and out over the +X side, a short one to -X
    k.add("feelerR", tube([H + (0.01, -0.07, 0.05), H + (0.03, -0.05, 0.11), H + (0.07, 0.0, 0.16),
                           H + (0.13, 0.06, 0.18)], [0.014, 0.013, 0.013, 0.012]), PURPLE, "head", fuse=False,
          surface="shell")
    k.add("feelerL", tube([H + (-0.01, -0.07, 0.05), H + (-0.03, -0.05, 0.1), H + (-0.065, -0.02, 0.13)],
                          [0.014, 0.013, 0.012]), PURPLE, "head", fuse=False, surface="shell")
    # the white star over each cheek, under and behind the eye
    def star(n=5, inner=0.45):
        pts = []
        for i in range(2 * n):
            a = math.pi / 2 + i * math.pi / n + 0.3
            r = 1.0 if i % 2 == 0 else inner
            pts.append((r * math.cos(a), r * math.sin(a)))
        return polygon(pts)
    p, nrm = on_ell(H + (0, -0.02, 0), HR, unit(0.72, -0.55, -0.38))
    k.decal(p, nrm, (0.052, 0.052), srgb(WHITE), eps=0.003, outline=star(), rings=14, segs=80, mirror=True)


def eyes(k):
    LID, BROW = srgb(GREEN), srgb(DARKGREEN)
    IR, CK, CP = srgb(EYEYEL), srgb(INK), srgb(PUPIL)
    def top(u):
        return 0.15 + 0.5 * u                        # low at the nose, high at the temple: a scowl
    def open_eye(u, v):
        r = (u / 0.98) ** 2 + (v / 0.9) ** 2
        c = np.tile(LID, (len(u), 1))
        c[r < 1] = CK
        c[r < 0.64] = IR
        c[((u + 0.08) / 0.24) ** 2 + ((v + 0.05) / 0.5) ** 2 < 1] = CP
        c[((u + 0.3) / 0.12) ** 2 + ((v - 0.15) / 0.12) ** 2 < 1] = (1, 1, 1)
        return c
    p, nrm = on_ell(H, HR, EYE_DIR)
    def lay(state):
        base = eye_look(state, open_eye, LID, CK, line=0.16)
        def look(u, v):
            c = base(u, v)
            if state in ("Open", "Fierce"):
                t = top(u)
                c[v > t] = BROW
                c[np.abs(v - t) < 0.11] = CK
            return c
        k.decal(p, nrm, (0.03, 0.023), look, eps=0.005, rings=20, segs=56, mirror=True)
    return lay


# --- the tail: a thick purple stem out of a cloud behind the hips, rising to a great spiral ----------------------------
SPIRAL_C = np.array([0.19, 0.18, 0.74])
SPIRAL_A = unit(0.85, 0.52, 0.0)             # its plane faces the front camera
SPIRAL_B = np.array([0.0, 0.0, 1.0])
SPIRAL_R = (0.095, 0.02)
TURNS = 1.3


def tail(k):
    stem = [(0.0, 0.08, 0.3), (0.06, 0.16, 0.34), (0.15, 0.21, 0.45), (0.19, 0.2, 0.56)]
    curl = []
    for t in np.linspace(0, 1, 18):
        a = -math.pi / 2 + 2 * math.pi * TURNS * t
        r = SPIRAL_R[0] * (1 - t) + SPIRAL_R[1] * t
        curl.append(SPIRAL_C + r * (math.cos(a) * SPIRAL_A + math.sin(a) * SPIRAL_B))
    P = [np.array(p) for p in stem] + curl[1:]
    rad = [0.036, 0.04, 0.042, 0.042] + list(np.linspace(0.042, 0.016, len(curl) - 1))
    k.add("tail", tube(P, rad, per=6), PURPLE, "tail")
    for i, c in enumerate(((0.075, 0.16, 0.37), (0.17, 0.2, 0.48))):
        k.add(f"tailknob{i}", ell(np.array(c) + (0.03, -0.02, 0.0), (0.026, 0.026, 0.03)), YELLOW, "tail")
    # the cloud the stem rises from, low behind the hips
    for i, (c, r) in enumerate((((0.02, 0.13, 0.24), 0.06), ((0.1, 0.17, 0.2), 0.055), ((-0.06, 0.13, 0.2), 0.05),
                                ((0.14, 0.2, 0.28), 0.045), ((0.04, 0.19, 0.17), 0.05), ((0.17, 0.23, 0.2), 0.04))):
        k.add(f"cloud{i}_", ell(c, (r * 1.35, r * 1.2, r)), WHITE, "tail")
    k.paint(lambda X: smoothstep(0.22, 0.14, X[:, 2]) * 0.8, CLOUD_SHADE, on=["cloud"])


if __name__ == "__main__":
    src, out = args()
    k = Kit(src, coat="fur")
    body(k)
    legs(k)
    wings(k)
    head(k)
    tail(k)
    k.build(voxel=0.0065, band=0.005)
    k.eye_states(eyes(k))
    k.export(out)
