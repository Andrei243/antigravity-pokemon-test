# Drudrakon (No. 2621 of our own, grown from Druddigon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/drudrakon.py -- <the export's Drudrakon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2621-Drudrakon.jpg) and its three-view sheet: Druddigon come out of its
# cave: a hunched blue brute whose red head is one plated mask of rock carried low before its breast, mauve horns swept back
# off it; a ridge of dark crags, red at their feet, from its nape to its tail, whose end is a club of grey stone; and the
# new thing, great wings thrown up behind it on bony spars, their brown skin torn along its hem.
# The arms are a mesh of their own. The frame is Druddigon's grown by 1.15.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, boxy, outward, sibling, args

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
fl = sibling("fangliscor"); membrane, fang = fl.membrane, fl.fang
Rocks = sibling("cranialith").Rocks
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
ease = sibling("aurelias").ease
build_worn = sibling("scimitail").build_worn

BLUE, BLUE2, BLUEDK = "#395C78", "#4C758F", "#233C54"
SCALE = ("#44697F", "#5C859C", "#2F4F68")
RED = ("#822C3E", "#A24053", "#521A2A")
MASK, MASKDK = "#7E2A3C", "#481624"
CRAG, REDROCK = ("#4E4545", "#6E625D", "#30292C"), ("#743238", "#93484A", "#47202A")
HORN = ("#80605F", "#A07E78", "#543E42")
STONE = ("#7C7567", "#9C9584", "#524D44")
CLAW, SKIN, SKINDK, INK = "#A29A88", "#75645F", "#54464A", "#170C16"

FW, UP = unit(0, -0.95, -0.3), unit(0, -0.3, 0.95)
HC = np.array([0, -0.235, 0.6])


def h(x, f, u):
    """A place on the head: aside, along its muzzle, up from it."""
    return HC + np.array([x, 0, 0]) + FW * f + UP * u


# ==== the body =============================================================================================================
TAIL = [(0, 0.07, 0.3), (0.01, 0.19, 0.225), (0.055, 0.305, 0.145), (0.135, 0.38, 0.105), (0.225, 0.39, 0.115), (0.295, 0.35, 0.17), (0.325, 0.315, 0.225)]
TR = [0.115, 0.1, 0.083, 0.068, 0.056, 0.047, 0.043]


def add_body(b):
    b.add("hips", ell((0, 0.045, 0.3), (0.128, 0.12, 0.105)), BLUE, "body")
    b.add("belly", ell((0, -0.005, 0.375), (0.12, 0.112, 0.11), rot=(12, 0, 0)), BLUE, "body")
    b.add("chest", ell((0, -0.065, 0.475), (0.15, 0.115, 0.105), rot=(22, 0, 0)), BLUE, "body")
    b.add("pec", ell((0.062, -0.13, 0.468), (0.075, 0.05, 0.06), rot=(15, 0, -12)), BLUE, "body", mirror=True)
    b.add("hump", ell((0, 0.01, 0.515), (0.13, 0.115, 0.095)), BLUE, "body")
    b.add("neck", tube([(0, -0.03, 0.53), (0, -0.12, 0.575), (0, -0.2, 0.595)], [0.105, 0.09, 0.074]), BLUE, "head")
    b.add("tail", tube(TAIL, TR, seg=20), BLUE, "tail")
    b.add("thigh", ell((0.122, -0.01, 0.255), (0.087, 0.112, 0.118), rot=(-14, 0, 0)), BLUE, "leg{s}", mirror=True)
    b.add("knee", ell((0.148, -0.072, 0.198), (0.062, 0.062, 0.066)), BLUE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.15, -0.055, 0.18), (0.157, -0.01, 0.12), (0.16, 0.004, 0.07)], [0.063, 0.053, 0.05]), BLUE, "leg{s}", mirror=True)
    b.add("foot", ell((0.163, -0.04, 0.036), (0.06, 0.075, 0.036)), BLUE, "leg{s}", mirror=True)
    for i, (dx, dy) in enumerate(((-0.044, 0.008), (-0.014, -0.012), (0.018, -0.01), (0.047, 0.012))):
        p = np.array([0.163 + dx, -0.09 + dy, 0.03]); d = unit(dx * 5, -1, -0.12)
        b.add(f"toe{i}", tube([p, p + d * 0.036], [0.022, 0.019]), BLUE, "leg{s}", mirror=True)
        fang(b, f"toeclaw{i}", p + d * 0.047 + (0, 0, 0.004), d + np.array([0, 0, -0.12]), 0.045, 0.0165, CLAW, "leg{s}", side=(0, 0, -1), hook=0.22, mirror=True)
    # the wings' roots, a slope of muscle up off the back
    b.add("wingroot", tube([(0.06, 0.045, 0.49), (0.125, 0.085, 0.545), (0.195, 0.105, 0.592)], [0.062, 0.052, 0.036]), BLUE, "wing{s}", mirror=True)
    # light on what looks up, shade under; the folds of the breast and belly
    b.paint(lambda P: 0.6 * smoothstep(0.32, 0.12, P[:, 2]) , BLUEDK, on=["shin", "foot", "toe", "tail"])
    b.paint(lambda P: 0.65 * inside(np.abs(P[:, 0]) - 0.1, 0.03) * inside(P[:, 1] + 0.02, 0.03) * smoothstep(0.42, 0.3, P[:, 2]), BLUEDK, on=["belly", "hips", "thigh"])
    b.paint(lambda P: 0.8 * np.exp(-(P[:, 0] / 0.007) ** 2) * inside(P[:, 1] + 0.07, 0.01) * (P[:, 2] > 0.33) * (P[:, 2] < 0.52), BLUEDK, on=["pec", "chest", "belly"])
    b.paint(lambda P: 0.8 * np.exp(-((P[:, 2] - 0.415 - 1.8 * (np.abs(P[:, 0]) - 0.055) ** 2) / 0.0075) ** 2) * inside(P[:, 1] + 0.06, 0.01) * (np.abs(P[:, 0]) < 0.125), BLUEDK, on=["pec", "chest", "belly"])
    for z in (0.372, 0.335):
        b.paint(lambda P, z=z: 0.7 * np.exp(-((P[:, 2] - z - 1.2 * P[:, 0] ** 2) / 0.006) ** 2) * inside(P[:, 1] + 0.05, 0.01) * (np.abs(P[:, 0]) < 0.08), BLUEDK, on=["belly", "chest"])
    b.paint(lambda P: 0.45 * smoothstep(0.5, 0.56, P[:, 2]), BLUE2, on=["hump", "chest", "wingroot", "neck"])


def add_head(b):
    b.add("skull", ell(h(0, 0, 0.004), (0.08, 0.086, 0.066), rot=(-17, 0, 0), deform=boxy(2.4)), MASK, "head", surface="shell")
    b.add("cheek", ell(h(0.05, 0.03, -0.03), (0.036, 0.066, 0.042), rot=(-17, 0, 0)), MASK, "head", mirror=True, surface="shell")
    b.add("muzzle", ell(h(0, 0.105, -0.018), (0.054, 0.066, 0.038), rot=(-17, 0, 0), deform=boxy(2.8)), MASK, "head", surface="shell")
    b.add("bridge", tube([h(0, 0.05, 0.042), h(0, 0.11, 0.022), h(0, 0.155, 0.006)], [0.034, 0.027, 0.021]), MASK, "head", surface="shell")
    b.add("jaw", ell(h(0, 0.075, -0.067), (0.053, 0.082, 0.026), rot=(-14, 0, 0), deform=boxy(2.8)), MASK, "head", surface="shell")
    b.add("brow", tube([h(0.078, 0.02, 0.036), h(0.056, 0.066, 0.035), h(0.026, 0.09, 0.02)], [0.016, 0.0185, 0.015]), MASK, "head", mirror=True, surface="shell")
    # the closed jaws' line
    def line(P):
        q = P - HC; f, u = q @ FW, q @ UP
        return inside(np.abs(u + 0.049 + 0.006 * np.sin(f * 90)) - 0.0055, 0.0022) * (f > 0.03) * (P[:, 1] < -0.2)
    b.paint(line, INK, on=["muzzle", "jaw", "cheek"])


def add_mask(b, tree):
    """The plates of its face, laid over one another toward the nape, its horns and its teeth."""
    r = Rocks(b, tree, 5); hd = "head"
    # down the middle: from the nose to the crown, each over the next
    for f, u, a, c in ((0.15, 0.03, 0.021, 0.02), (0.118, 0.045, 0.024, 0.023), (0.08, 0.06, 0.027, 0.025), (0.04, 0.08, 0.03, 0.027), (0.0, 0.085, 0.031, 0.028)):
        r.slab(h(0, f, u), -FW, a, c, 0.011, RED, hd, sides=6, tip=0.45, tilt=0.18)
    for f, x, u, a, c in ((0.128, 0.034, 0.014, 0.017, 0.022), (0.045, 0.05, 0.075, 0.02, 0.024), (0.005, 0.058, 0.07, 0.022, 0.026), (-0.03, 0.03, 0.09, 0.024, 0.026), (0.02, 0.09, 0.02, 0.021, 0.026), (-0.012, 0.09, -0.015, 0.021, 0.026), (0.025, 0.09, -0.035, 0.017, 0.021), (0.075, 0.06, -0.075, 0.017, 0.022), (0.035, 0.065, -0.08, 0.018, 0.022), (0.118, 0.045, -0.075, 0.015, 0.019)):
        for s in (1, -1):
            r.slab(h(x * s, f, u), -FW + np.array([0.25 * s, 0, 0]), a, c, 0.0095, RED, hd, sides=6, tip=0.4, tilt=0.2)
    for s in (1, -1):
        # the brow's own thick plates, over the eye
        for f, x, u, a, c in ((0.082, 0.04, 0.05, 0.016, 0.022), (0.047, 0.065, 0.055, 0.017, 0.023)):
            r.slab(h(x * s, f, u), -FW + np.array([0.7 * s, 0, 0]), a, c, 0.012, RED, hd, sides=6, tip=0.3)
        for (x, f, u), d, L, rad, m in (((0.05, -0.02, 0.05), (0.32, 0.62, 0.95), 0.135, 0.027, HORN), ((0.07, -0.045, 0.012), (0.62, 1.0, 0.42), 0.115, 0.024, HORN), ((0.02, 0.01, 0.06), (0.12, 0.5, 1.0), 0.085, 0.022, RED),
                                          ((0.075, -0.02, -0.028), (0.85, 0.85, 0.0), 0.075, 0.019, HORN), ((0.062, 0.01, -0.062), (0.8, 0.5, -0.35), 0.06, 0.0165, HORN), ((0.044, 0.06, -0.08), (0.35, 0.05, -1), 0.05, 0.014, HORN), ((0.022, 0.13, -0.08), (0.15, -0.25, -1), 0.045, 0.0125, HORN)):
            r.spike(h(x * s, f, u), (d[0] * s, d[1], d[2]), L, rad, m, hd, sides=6, flat=0.8, across=(1, 0, 0))
        for i, (x, f, u, L, up) in enumerate(((0.024, 0.163, -0.043, 0.026, -1), (0.047, 0.125, -0.041, 0.036, -1), (0.056, 0.083, -0.043, 0.026, -1), (0.036, 0.145, -0.058, 0.026, 1), (0.053, 0.103, -0.057, 0.028, 1))):
            fang(b, f"tooth{i}{s}", h(x * s, f, u), UP * up + np.array([0.12 * s, 0, 0]), L, 0.0085, "#C9B8A0", hd, side=(0, 1, 0), hook=0.12)
        q = h(0.026 * s, 0.17, -0.004); b.add(f"nostril{s}", outward(ell(q, (0.0065, 0.006, 0.011), rot=(-20, 28 * s, 0), sub=2)), INK, hd, fuse=False)


# ==== the crags ============================================================================================================
SPINE = [(-0.165, 0.585, 0.1, 0.075), (-0.105, 0.565, 0.3, 0.11), (-0.045, 0.53, 0.45, 0.15), (0.01, 0.49, 0.65, 0.165), (0.03, 0.44, 0.95, 0.145), (0.04, 0.38, 1.5, 0.12), (0.045, 0.32, 2.2, 0.1)]


def add_ridge(b, tree):
    r = Rocks(b, tree, 11)
    def root(c, d):
        d = unit(*d); q = tree.ray_cast(Vector(np.array(c) + d * 0.4), Vector(-d)); return np.array(q[0]) if q[0] is not None else np.array(c)
    for i, (y, z, e, L) in enumerate(SPINE):
        d = unit(0, e, 1); wide = 1 if i < 2 or i > 4 else 0.62; w = d + np.array([0, 0.35, 0.12])
        r.spike(root((0.012 * (-1) ** i, y, z), d), w + np.array([0.1 * (-1) ** i, 0, 0]), L, 0.043 + 0.05 * L, CRAG, "body" if i > 1 else "head", sides=6, flat=0.85, across=(1, 0, 0), blunt=0.16)
        for s in (1, -1):
            o = unit(0.75 * s, e, 1); m = "body" if i > 1 else "head"
            r.spike(root((0.02 * s, y + 0.022, z), o), o + np.array([0, 0.45, 0.25]), L * (0.66 if (i + s) % 2 else 0.8), 0.036 + 0.03 * L, CRAG, m, sides=5, flat=0.85, across=(1, 0, 0), blunt=0.14)
            o = unit(1.75 * s * wide, e, 0.9); r.spike(root((0.02 * s, y + 0.005, z), o), o + np.array([0, 0.5, 0.25]), L * 0.42 + 0.012, 0.031, REDROCK, m, sides=5, flat=0.8, across=(1, 0, 0), blunt=0.2)
    T = spline(TAIL, n=61); R = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 7), TR); D = np.gradient(T, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True)
    for i, j in enumerate((7, 12, 17, 22, 27, 32, 37, 42, 47)):
        n = unit(*(np.array([0, 0, 1.0]) - D[j] * D[j][2])); x = np.cross(D[j], n); L = np.interp(j, [7, 47], [0.105, 0.045])
        r.spike(T[j] + n * R[j] * 0.92, n + D[j] * 0.65, L, 0.022 + 0.18 * L, CRAG if i % 3 else REDROCK, "tail", sides=5, flat=0.8, across=x, blunt=0.15)
        for s in (1, -1):
            o = unit(*(n + x * 0.85 * s)); r.spike(T[j + 2] + o * R[j + 2] * 0.92, o + D[j] * 0.6, L * 0.62, 0.019 + 0.12 * L, REDROCK, "tail", sides=5, flat=0.8, across=D[j], blunt=0.2)
    # the club
    e = T[-1]; d = unit(*(D[-1] + np.array([0.1, 0.0, 0.65])))
    for i, (o, w, L, rad) in enumerate(((( 0, 0, 0.0), (0, 0, 0), 0.155, 0.05), ((0.028, -0.012, 0.0), (0.55, -0.25, 0), 0.115, 0.038), ((-0.028, 0.006, 0.0), (-0.55, 0.1, 0), 0.12, 0.038), ((0.0, 0.028, 0), (0.05, 0.6, 0), 0.1, 0.036), ((0.006, -0.03, 0), (0.1, -0.65, 0), 0.095, 0.035), ((0.038, 0.018, -0.02), (1.1, 0.4, 0), 0.075, 0.03), ((-0.036, -0.02, -0.02), (-1.1, -0.4, 0), 0.075, 0.03))):
        r.spike(e + np.array(o), d + np.array(w), L, rad, STONE, "tail", sides=6, flat=0.9, blunt=0.13)
    # cobbles of hide on the hips and thighs
    for s in (1, -1):
        for i, (y, z, a) in enumerate(((-0.035, 0.31, 0.024), (0.015, 0.325, 0.022), (-0.075, 0.275, 0.022), (-0.02, 0.265, 0.026), (0.035, 0.28, 0.023), (-0.06, 0.225, 0.021), (0.005, 0.22, 0.022), (0.05, 0.235, 0.019))):
            r.slab((0.25 * s, y - 0.02, z), (0, 0.2, 1), a, a * 1.1, 0.0075, SCALE, "legR" if s > 0 else "legL", sides=6, jag=0.1)
        for i, (x, y, z, a) in enumerate(((0.3, -0.12, 0.35, 0.02), (0.3, -0.06, 0.39, 0.02), (0.3, 0.0, 0.42, 0.018), (0.3, -0.08, 0.32, 0.017))):
            r.slab((x * s * 0.6, y, z), (0, 0.2, 1), a, a, 0.006, SCALE, "body", sides=6, jag=0.1)


# ==== the wings ============================================================================================================
EL, WR = np.array([0.225, 0.108, 0.605]), np.array([0.19, 0.075, 0.885])
RAYS = [[WR, (0.3, 0.1, 0.885), (0.422, 0.125, 0.8), (0.495, 0.14, 0.655), (0.512, 0.145, 0.52)],
        [WR, (0.283, 0.11, 0.85), (0.38, 0.145, 0.715), (0.432, 0.16, 0.54), (0.436, 0.165, 0.39)],
        [WR, (0.26, 0.12, 0.815), (0.326, 0.15, 0.7), (0.358, 0.162, 0.58), (0.357, 0.166, 0.468)],
        [WR, (0.235, 0.118, 0.78), (0.266, 0.14, 0.69), (0.274, 0.148, 0.59), (0.266, 0.15, 0.5)],
        [WR, EL + (0.012, 0.01, 0.03), (0.205, 0.125, 0.575), (0.155, 0.12, 0.515), (0.115, 0.11, 0.455)]]


def add_wings(b):
    w = "wing{s}"; s1, s2 = srgb(SKIN), srgb(SKINDK)
    fold = lambda x: (0.5 - 0.5 * np.cos(2 * np.pi * x))[:, None]
    front = lambda u, x: (s2 * (1 - fold(x)) + s1 * fold(x)) * (0.8 + 0.35 * u)[:, None]
    R = membrane(b, "vane", w, RAYS, front, front, cut=0.13, seed=4, thick=0.01)
    for i, r in enumerate(R[:4]):
        g = (0.0165, 0.016, 0.0125, 0.0115)[i]; L = r[::2]; n = len(L); V, F = tube(L, g * np.interp(np.linspace(0, 1, n), [0, 0.3, 0.5, 0.62, 0.8, 1], [1.2, 0.9, 0.85, 1.15, 0.8, 0.6]), seg=9, per=2)
        b.add(f"finger{i}", outward((V, F)), None, w, tint=ramp((V[:, 1] - V[:, 1].min()) / np.ptp(V[:, 1]), [(0, BLUE2), (0.5, BLUE), (1, BLUEDK)]), fuse=False, mirror=True)
        d = unit(*(r[-1] - r[-3])); fang(b, f"tip{i}", r[-1] - d * 0.006, d, 0.075 if i < 2 else 0.055, g * 0.72, CLAW, w, side=(-1, 0, 0), hook=0.16, mirror=True)
    for i, (j, t, o, L) in enumerate(((0, 14, (0.8, -0.5, 0.45), 0.055), (1, 19, (0.4, -1, 0.35), 0.05), (1, 12, (0.4, -1, 0.5), 0.05), (0, 21, (1, -0.4, 0.2), 0.04))):
        p = R[j][t]; fang(b, f"knob{i}", p + unit(*o) * 0.006, o, L, 0.0165, CLAW, w, side=(0, 0, -1), hook=0.3, mirror=True)
    P = [(0.12, 0.082, 0.54), (0.19, 0.106, 0.585), EL]
    b.add("spar", outward(tube(P, [0.05, 0.043, 0.036], seg=14, per=5)), BLUE, w, fuse=False, mirror=True)
    b.add("spar2", outward(tube([EL, (EL + WR) / 2 + (0.012, 0.004, 0), WR], [0.038, 0.031, 0.037], seg=14, per=6)), BLUE, w, fuse=False, mirror=True)
    b.add("elbow", outward(ell(EL, (0.041, 0.039, 0.044), sub=3)), BLUE, w, fuse=False, mirror=True)
    b.add("wrist", outward(ell(WR, (0.047, 0.041, 0.042), sub=3)), BLUE2, w, fuse=False, mirror=True)
    # the great hooks at the wrist
    fang(b, "hook", WR + (-0.016, -0.02, 0.022), (-0.75, -0.75, 0.42), 0.15, 0.034, CLAW, w, side=(0, -0.2, -1), hook=0.24, mirror=True, n=7)
    fang(b, "hook2", WR + (0.014, 0.012, 0.028), (-0.1, 0.1, 1), 0.07, 0.021, CLAW, w, side=(-1, 0, 0), hook=0.3, mirror=True)
    fang(b, "hook3", EL + (0.02, -0.03, 0.09), (0.35, -1, 0.35), 0.06, 0.018, CLAW, w, side=(0, 0, 1), hook=0.3, mirror=True)


# ==== the arms, a mesh of their own ========================================================================================
SH, EB, WT = np.array([0.168, -0.055, 0.488]), np.array([0.236, -0.035, 0.365]), np.array([0.228, -0.15, 0.27])


def add_arms(b):
    a = "arm{s}"
    b.add("delt", ell(SH, (0.075, 0.078, 0.08)), BLUE, a, mirror=True)
    b.add("upper", tube([SH, (SH + EB) / 2 + (0.008, 0, 0), EB], [0.066, 0.063, 0.052]), BLUE, a, mirror=True)
    b.add("fore", tube([EB, EB * 0.55 + WT * 0.45 + (0.006, 0, 0), WT], [0.053, 0.059, 0.043]), BLUE, a, mirror=True)
    b.add("palm", ell(WT + (-0.002, -0.034, -0.03), (0.047, 0.042, 0.04), rot=(-35, 0, 0)), BLUE, a, mirror=True)
    b.paint(lambda P: 0.55 * smoothstep(0.4, 0.22, P[:, 2]), BLUEDK); b.paint(lambda P: 0.5 * smoothstep(0.5, 0.57, P[:, 2]), BLUE2)
    C = WT + (-0.002, -0.034, -0.03)
    for i, (x, y, dx, L) in enumerate(((-0.034, -0.026, -0.16, 0.052), (-0.009, -0.038, -0.03, 0.058), (0.018, -0.034, 0.1, 0.056), (0.04, -0.012, 0.26, 0.048), (-0.044, 0.014, -0.6, 0.04))):
        p = C + (x, y, -0.012); d = unit(dx, -0.55, -0.85); q = p + d * L * 0.55; d2 = unit(dx, -0.1, -1); e = q + d2 * L * 0.5
        b.add(f"finger{i}", tube([p, q, e], [0.0205, 0.019, 0.0165]), BLUE, a, mirror=True)
        fang(b, f"claw{i}", e + d2 * 0.006, d2 + np.array([0, 0.1, 0]), 0.055, 0.0155, CLAW, a, side=(0, 1, 0), hook=0.25, mirror=True)
    al = b.k.parts[:]; b.k.parts = [p for p in al if p["fuse"]]; tree = b.skin(0.0088); b.k.parts = al
    r = Rocks(b, tree, 21); ax = unit(*(EB - WT))
    for s, bone in ((1, "armR"), (-1, "armL")):
        m = np.array([s, 1, 1.0])
        for i, (y, z, g) in enumerate(((-0.09, 0.5, 0.024), (-0.045, 0.525, 0.025), (0.0, 0.5, 0.023), (-0.105, 0.455, 0.021), (-0.06, 0.475, 0.026), (-0.015, 0.45, 0.023), (-0.08, 0.425, 0.021), (-0.035, 0.415, 0.021))):
            r.slab((0.32 * s, y, z), (0, 0.2, 1), g, g * 1.05, 0.0085, SCALE, bone, sides=6, jag=0.1)
        for i, (t, u, L) in enumerate(((0.22, 0.2, 0.085), (0.42, -0.25, 0.09), (0.44, 0.55, 0.075), (0.62, 0.1, 0.075), (0.74, -0.35, 0.055), (0.1, -0.35, 0.07))):
            o = unit(1, 0.25 + u, 0.35); c = EB + (WT - EB) * t; q = tree.ray_cast(Vector((c + o * 0.2) * m), Vector(-o * m)); p = np.array(q[0]) if q[0] is not None else (c + o * 0.05) * m
            r.spike(p, (o * 0.62 + ax * 0.85) * m, L, 0.021 + 0.06 * L, HORN if i % 2 else CRAG, bone, sides=5, flat=0.8, blunt=0.14)
        for i, (x, y, z, d, L) in enumerate(((0.12, -0.05, 0.56, (0.1, 0.25, 1), 0.085), (0.15, -0.02, 0.555, (0.4, 0.5, 1), 0.065), (0.135, -0.09, 0.545, (0.25, -0.15, 1), 0.055))):
            r.spike(np.array([x, y, z - 0.012]) * m, np.array(d) * m, L, 0.024, CRAG, bone, sides=5, flat=0.8, blunt=0.14)


SCOWL = [(-1.02, -0.5), (-0.3, -0.08), (0.45, 0.36), (1.0, 0.62), (1.02, 0.1), (0.62, -0.5), (0.0, -0.82), (-0.62, -0.86)]


def look(u, v):
    C = np.tile(srgb("#3E8FBE"), (len(u), 1)); C[np.hypot((u - 0.0) / 0.34, (v + 0.24) / 0.5) < 1] = srgb("#F4EFE2"); C[np.hypot((u - 0.0) / 0.13, (v + 0.24) / 0.3) < 1] = srgb(INK)
    return C


def drudrakon(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b); tree = b.skin(0.0088)
    add_mask(b, tree); al = k.parts[:]; k.parts = [p for p in al if p["fuse"] and not p["name"].startswith("wingroot")]; trunk = b.skin(0.0088); k.parts = al; add_ridge(b, trunk); add_wings(b)
    # the raised wings follow their bones by less than half, or they cross over its head as it cheers
    ob = build_worn(b, ("spike", "slab"), stiff=("spike", "slab"), voxel=0.0092, smooth=4, band=0.006, wband=0.05); ease(ob, {"wing": 0.42})
    n = unit(0.66, -0.72, 0.2); p = h(0.066, 0.05, 0.003)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.003), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.031, 0.0225), SCOWL, look, MASK, INK, rimwide=1.3, shut=1.0, line=0.26, rings=20, segs=72))
    add_arms(b); b.build(voxel=0.0092, smooth=4, band=0.006, wband=0.05, name="arms")
    k.export(out)


if __name__ == "__main__":
    drudrakon(*args())
