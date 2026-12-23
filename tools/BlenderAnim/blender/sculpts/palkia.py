# Palkia sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/palkia.py -- <the export's Palkia.glb> <out.glb>
#
# From the 3D picture: a pale dragon crouched to spring. Its long neck reaches forward, not up, and carries a small flat
# head low before the shoulders, a white blade of a crest standing over brow and nape; the shoulders are two great white
# globes, a pearl of light set in the side of each in a grey ring, broad ribs of rose spreading from it; grey waist and
# grey arms, bent, five white claws a hand, a rose cuff and a ribbed fan streaming back from each wrist; haunches held
# level and wide, feet like boots with two great white claws and a rose heel; a thick tail that curls up behind; and two
# wings of three broad panes swept back from the shoulders. Rose lines: a pointed loop down each side of the neck to the
# breast, three down the belly, the middle one on under the tail.
#
# strip, follow, blade3 and Place are dialga.py's. The export's joints: body (0, 0, 0.5), head (0, -0.11, 0.84) at the
# neck's root, arms (+-0.15, -0.06, 0.6), wings (+-0.12, 0.06, 0.66), tail (0, 0.11, 0.38), legs (+-0.12, 0, 0.3).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, hull, slab, ring_band, torus, srgb, inside, unit, boxy, spline, eye_look, outward, sibling, args

_d = sibling("dialga")
strip, follow, blade3, Place, skin_of = _d.strip, _d.follow, _d.blade3, _d.Place, _d.skin_of
put, ball = sibling("riolu").put, sibling("riolu").ball

WHITE, PANE, PANE2, PANE3 = "#E0D9E7", "#E6E0EC", "#D6CEE0", "#C5BCD2"
ROSE, ROSE2, GREY, GREY2 = "#B5648F", "#944E76", "#8B8D92", "#74767B"
BONE, BONE2, PEARL, PEARL2 = "#DFE8F4", "#C9D4E4", "#FFC4B0", "#FFEDE2"
RED, INK, MOUTH = "#F03A2A", "#100E12", "#CC5E5C"

# each side's joints, written on +X; the left foot stands before the right
JOINTS = {1: dict(S=(0.2, -0.085, 0.615), E=(0.292, -0.075, 0.49), W=(0.29, -0.205, 0.475), hip=(0.1, 0.035, 0.375), knee=(0.232, -0.095, 0.315), ankle=(0.222, 0.005, 0.16), yaw=34),
          -1: dict(S=(0.2, -0.09, 0.615), E=(0.292, -0.098, 0.51), W=(0.272, -0.24, 0.535), hip=(0.1, 0.02, 0.375), knee=(0.215, -0.155, 0.33), ankle=(0.21, -0.075, 0.16), yaw=16)}
BALL, BR = np.array([0.232, -0.055, 0.7]), 0.122
AXIS = unit(1, -0.5, 0.12)
NECK = [(0, -0.09, 0.705), (-0.012, -0.185, 0.782), (-0.055, -0.28, 0.83), (-0.112, -0.365, 0.853)]
NECK_R = [0.115, 0.088, 0.066, 0.054]
TAIL = [(0.0, 0.09, 0.365), (0.02, 0.235, 0.27), (0.08, 0.375, 0.215), (0.175, 0.49, 0.235), (0.25, 0.555, 0.33), (0.275, 0.565, 0.46)]
TAIL_R = [0.13, 0.108, 0.082, 0.06, 0.038, 0.004]


def add_body(k):
    k.add("chest", ell((0, -0.085, 0.672), (0.125, 0.115, 0.12), rot=(34, 0, 0)), WHITE, "body")
    k.add("ribs", ell((0, -0.082, 0.612), (0.115, 0.1, 0.075), rot=(24, 0, 0)), WHITE, "body")
    k.add("waist", tube([(0, -0.072, 0.6), (0, -0.04, 0.52), (0, 0.0, 0.44)], [0.088, 0.086, 0.1]), GREY, "body")
    k.add("belly", ell((0, 0.0, 0.395), (0.118, 0.12, 0.11)), WHITE, "body")
    k.add("hips", ell((0, 0.05, 0.375), (0.14, 0.13, 0.115)), WHITE, "body")
    k.add("neck", tube(NECK[:2], NECK_R[:2], seg=22), WHITE, "body")
    k.add("throat", tube(NECK[1:], NECK_R[1:], seg=22), WHITE, "head")
    k.add("tail", tube(TAIL, TAIL_R, seg=20), WHITE, "tail")
    # the grey ends on clean lines under the breast and over the hips
    edge = lambda P: np.minimum(P[:, 2] - (0.455 - 0.022 * np.cos(np.arctan2(P[:, 0], -P[:, 1]) * 1.0)), (0.592 - 0.02 * np.cos(2 * np.arctan2(P[:, 0], -P[:, 1]))) - P[:, 2])
    k.paint(lambda P: inside(-edge(P), 0.003) * (np.abs(P[:, 0]) < 0.15), GREY, on=["waist", "belly", "ribs", "hips"])
    k.paint(lambda P: inside(edge(P), 0.003), WHITE, on=["waist", "belly", "ribs", "hips"])


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle"))
        put(k, s, "thigh", ball((hip * 0.42 + kn * 0.58), (0.112, 0.106, 0.14), (0.3, 0, 1), kn - hip), WHITE, "leg{s}")
        V, F = tube([kn + (0, 0.02, 0.0), kn * 0.45 + an * 0.55 + (0, 0.018, 0), an, an + (0.0, -0.012, -0.05), an + (0.0, -0.025, -0.095)], [0.08, 0.056, 0.058, 0.075, 0.088])
        put(k, s, "shin", (np.stack([V[:, 0], V[:, 1], np.maximum(V[:, 2], 0.004)], 1), F), WHITE, "leg{s}")
        q = math.radians(J["yaw"]); d = np.array([math.sin(q), -math.cos(q), 0]); r = np.array([math.cos(q), math.sin(q), 0]); c = an * (1, 1, 0)
        at = lambda a, b, z: c + r * a * 1.1 + d * b * 1.1 + (0, 0, z * 1.1)
        V, F = ball(at(0, 0.04, 0.045), (0.086, 0.13, 0.062), r, (0, 0, 1), deform=boxy(2.5))
        put(k, s, "foot", (np.stack([V[:, 0], V[:, 1], np.maximum(V[:, 2], 0.004)], 1), F), WHITE, "leg{s}")
        # two great claws side by side, and the rose heel
        sh = dict(fuse=False, surface="shell")
        for g in (1, -1):
            put(k, s, f"claw{g}", hull([at(g * a, b, z) for a, b, z in ((0.003, 0.09, 0.0), (0.083, 0.07, 0.0), (0.04, 0.215, 0.0), (0.003, 0.17, 0.012), (0.002, 0.08, 0.085), (0.05, 0.075, 0.086), (0.084, 0.07, 0.05), (0.07, 0.155, 0.0), (0.034, 0.175, 0.042))], merge=3), BONE, "leg{s}", **sh)
        put(k, s, "heel", hull([at(g * a, b, z) for g in (1, -1) for a, b, z in ((0.07, -0.035, 0.0), (0.05, -0.118, 0.0), (0.03, -0.118, 0.075), (0.02, -0.095, 0.115), (0.055, -0.07, 0.085), (0.075, -0.045, 0.035))], merge=3), ROSE, "leg{s}", **sh)


def add_arms(k):
    sh = dict(fuse=False, surface="shell")
    for s, J in JOINTS.items():
        S, E, W = (np.array(J[n]) for n in "SEW")
        put(k, s, "arm", tube([S, (S + E) / 2, E, (E + W) / 2, W], [0.05, 0.05, 0.046, 0.043, 0.036]), GREY, "arm{s}")
        d = unit(*(W - E)); up = unit(*np.cross(np.cross(d, (0.25, 0, 1.0)), d)); r = np.cross(d, up)
        H = W + d * 0.03
        put(k, s, "hand", ball(H, (0.044, 0.044, 0.036), r, up), GREY, "arm{s}")
        # five claws standing out round the palm
        for i, (a, b, L) in enumerate(((-62, 0.55, 0.075), (-24, 0.8, 0.088), (12, 0.85, 0.092), (48, 0.7, 0.085), (128, 0.35, 0.07))):
            q = math.radians(a); o = r * math.sin(q) + up * math.cos(q); e = unit(*(d * b + o * 0.75))
            put(k, s, f"nail{i}", blade3(H + e * 0.024, e, np.cross(e, o), L, 0.032, 0.032, wide=0.15, root=0.9), BONE, "arm{s}", **sh)
        put(k, s, "cuff", ring_band(W - d * 0.022, d, 0.049, 0.062, thick=0.013, nu=41), ROSE, "arm{s}", **sh)
        # the fan from the cuff's back: three ribs and the webs between them
        b = unit(0.5, 0.86, 0.1); u = np.array([0.0, 0, 1.0]); u = unit(*(u - b * (u @ b))); n = np.cross(b, u); o = W - d * 0.03 + np.array([0.035, 0.0, 0])
        way = lambda a: b * math.cos(math.radians(a)) + u * math.sin(math.radians(a))
        for i, (a, L) in enumerate(((27, 0.23), (0, 0.255), (-27, 0.23))):
            q = way(a); w = np.cross(n, q)
            put(k, s, f"rib{i}", hull([o + q * t * L + w * g * h + n * f * e for t, h, e in ((0.0, 0.01, 0.011), (1.0, 0.023, 0.012)) for g in (1, -1) for f in (1, -1)]), "#F7F4FA", "arm{s}", **sh)
        for i, (a0, a1) in enumerate(((27, 0), (0, -27))):
            for j in (0, 1):
                p, q = (way(a0), way((a0 + a1) / 2)) if j == 0 else (way((a0 + a1) / 2), way(a1))
                e = 1 if j == 0 else -1                                              # pleated
                P = [(0, 0), (0.22, 0) if j == 0 else (0.185, 0), (0.185, 1) if j == 0 else (0.22, 1)]
                put(k, s, f"web{i}{j}", hull([o + (p if g == 0 else q) * L + n * f * 0.004 + n * (0.009 if (g == 1) == (j == 0) and L else 0) for L, g in P for f in (1, -1)]), PANE2 if j else PANE, "arm{s}", **sh)


def add_globes(k):
    """The shoulders: each a globe with a pearl of light in its side and broad ribs of rose spreading from it."""
    k.add("globe", ell(BALL, (BR, BR, BR), sub=5), WHITE, "body", mirror=True)
    k.add("socket", torus(BALL + AXIS * BR * 0.93, AXIS, 0.053, 0.0125, seg=36, rseg=10), GREY, "body", fuse=False, mirror=True, surface="shell")
    k.add("pearl", ell(BALL + AXIS * (BR - 0.02), (0.05, 0.05, 0.05), sub=3), PEARL, "body", fuse=False, mirror=True, surface="glow")
    g = unit(*(AXIS + np.array([0.0, -0.3, 0.55])))
    k.add("shine", ell(BALL + AXIS * (BR - 0.02) + g * 0.034, (0.021, 0.021, 0.021), sub=2), PEARL2, "body", fuse=False, mirror=True, surface="glow")


def add_wings(k):
    """Three broad panes a side, each behind and under the one before, swept back out of the shoulders."""
    o = np.array([0.105, 0.0, 0.785]); b = unit(0.4, 0.9, 0.06); e = np.array([0.55, 0.0, -0.84]); e = unit(*(e - b * (e @ b))); n = np.cross(b, e)
    sh = dict(fuse=False, mirror=True, surface="shell")
    for i, (P, c) in enumerate(((((0.0, -0.045), (0.24, -0.035), (0.585, 0.0), (0.518, 0.11), (0.3, 0.07), (0.0, 0.05)), PANE),
                                (((0.0, 0.0), (0.3, 0.05), (0.525, 0.095), (0.445, 0.182), (0.25, 0.125), (0.0, 0.08)), PANE2),
                                (((0.0, 0.03), (0.25, 0.1), (0.445, 0.165), (0.36, 0.232), (0.18, 0.165), (0.0, 0.11)), PANE3))):
        k.add(f"pane{i}", slab(P, o - n * 0.012 * i, b, e, 0.02), c, "wing{s}", **sh)
    # the white blade along the root of the first, carrying on the crest's line
    k.add("spar", hull([o + b * x + e * y + n * z for x, y, z in ((-0.06, -0.085, 0.0), (-0.055, -0.03, 0.016), (-0.055, -0.03, -0.016), (0.1, -0.062, 0.018), (0.1, -0.062, -0.018), (0.26, -0.045, 0.012), (0.26, -0.045, -0.012), (0.1, -0.015, 0.016), (0.1, -0.015, -0.016), (0.36, -0.03, 0.0))], merge=2), BONE, "wing{s}", **sh)


# ---- the head -------------------------------------------------------------------------------------------------------------
HEAD = dict(c=(-0.132, -0.392, 0.862), g=1.36, yaw=-34.0, pitch=-6.0)
SKULL = (np.array([0, -0.01, 0.006]), np.array([0.05, 0.075, 0.04]))


def add_head(k):
    h = Place(k, **HEAD); sh = dict(fuse=False, surface="shell")
    h.add("skull", ell(*SKULL), BONE)
    h.add("nape", ell((0, 0.05, -0.002), (0.045, 0.05, 0.042)), WHITE)
    h.add("snout", ell((0, -0.066, -0.008), (0.036, 0.05, 0.028), deform=boxy(3)), ROSE)
    h.add("gullet", ell((0, -0.05, -0.05), (0.03, 0.05, 0.026)), MOUTH, fuse=False, surface="skin")
    h.add("jaw", ell((0, -0.03, -0.075), (0.037, 0.058, 0.024), rot=(16, 0, 0)), BONE)
    # the brow: a flat cap that overhangs the eyes and runs to a point over the lip
    h.add("cap", hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((0.0, -0.13, 0.006), (0.03, -0.095, 0.016), (0.06, -0.04, 0.02), (0.064, 0.012, 0.03), (0.05, 0.055, 0.02), (0.044, -0.03, 0.043), (0.034, 0.035, 0.05), (0.018, -0.075, 0.034), (0.0, 0.075, 0.03), (0.022, -0.1, 0.004))], merge=2), BONE, **sh)
    # the cheek: a white plate under the eye drawn back to a point; the lip's prow and its whisker
    h.add("cheek", hull([(0.046, -0.05, -0.026), (0.052, -0.04, -0.012), (0.058, -0.005, -0.03), (0.05, 0.0, -0.058), (0.036, -0.03, -0.056), (0.064, 0.02, -0.022), (0.075, 0.1, -0.016), (0.046, 0.02, -0.05), (0.03, 0.0, -0.03)], merge=1), BONE, both=True, **sh)
    h.add("prow", hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((0.0, -0.132, 0.002), (0.0, -0.13, -0.034), (0.022, -0.118, -0.004), (0.026, -0.112, -0.036), (0.02, -0.1, -0.01), (0.02, -0.1, -0.034))], merge=1), BONE, **sh)
    h.add("whisker", blade3((0.018, -0.102, -0.045), (0.3, -0.8, 0.62), (0, 0.6, 1), 0.052, 0.026, 0.018, wide=0.25, root=0.9), BONE, both=True, **sh)
    h.add("fang", hull([(0.016, -0.108, -0.034), (0.03, -0.1, -0.034), (0.018, -0.094, -0.034), (0.022, -0.104, -0.06)]), "#FFFFFF", both=True, **sh)
    for i in (0, 1):                                                                       # the two dark lines before each eye
        h.add(f"scar{i}", hull([(0.0352 + a, y, z - 0.013 * i) for y, z in ((-0.103, -0.009), (-0.103, -0.0135), (-0.05, 0.001), (-0.05, -0.0035)) for a in (-0.004, 0.0035)]), INK, both=True, **sh)
    # the crest: a tall thin blade from over the brow back along the nape to the shoulders
    N = spline(NECK, n=13)[::-1]; R = np.interp(np.linspace(1, 0, 13), np.linspace(0, 1, 4), NECK_R)
    top = [h.at((0, -0.115, 0.108)), h.at((0, -0.03, 0.098)), h.at((0, 0.05, 0.086))] + [N[j] + (0, 0, R[j] + 0.052) for j in (4, 7, 10)] + [N[12] + (0, 0.02, R[12] + 0.05)]
    low = [h.at((0, -0.088, 0.03)), h.at((0, -0.03, 0.035)), h.at((0, 0.05, 0.03))] + [N[j] + (0, 0, R[j] * 0.8) for j in (4, 7, 10)] + [N[12] + (0, 0.02, R[12] * 0.7)]
    A, B = spline(top, n=25), spline(low, n=25)
    k.add("crest", outward(sheet(lambda u, v: A[(u * 24).round().astype(int)] * (1 - v)[..., None] + B[(u * 24).round().astype(int)] * v[..., None], 25, 4, 0.024)), BONE, "head", **sh)
    return h


def add_lines(k, tree, core, h):
    g = dict(fuse=False, surface="scales"); t = dict(thick=0.009, lift=0.002)
    # the globes' ribs: eight round the pearl, broader as they go, over on to the back
    a = unit(*np.cross((0, 0, 1.0), AXIS)); b = np.cross(AXIS, a)
    for i in range(8):
        q = math.radians(22.5 + 45 * i); o = a * math.cos(q) + b * math.sin(q)
        D = [AXIS * math.cos(math.radians(x)) + o * math.sin(math.radians(x)) for x in (39, 55, 72, 92)]
        S = strip(tree, [BALL] * 4, D, (0.015, 0.021, 0.026, 0.027), per=3, across=4, far=0.15, **t)
        k.add(f"globe{i}", S, ROSE, "body", mirror=True, **g)
    # the neck's pointed loop, down each side to the breast
    N = spline(NECK, n=31)
    for s in (1, -1):
        low = [(N[24], (s, 0, -0.05)), (N[17], (s, 0, -0.25)), (N[9], (s, -0.2, -0.35)), ((0, -0.08, 0.72), (0.9 * s, -1, 0)), ((0, -0.08, 0.675), (0.66 * s, -1, 0)), ((0, -0.08, 0.635), (0.5 * s, -1, 0))]
        k.add(f"lineneck{s}", strip(tree, [p[0] for p in low], [p[1] for p in low], (0.002, 0.014, 0.016, 0.016, 0.016, 0.012), **t), ROSE, "body", **g)
        high = [(N[24], (s, 0, -0.03)), (N[17], (s, 0.1, 0.3)), (N[10], (s, 0.25, 0.75)), (N[3], (s, 0.4, 1.0))]
        k.add(f"lineback{s}", strip(tree, [p[0] for p in high], [p[1] for p in high], (0.002, 0.013, 0.014, 0.012), **t), ROSE, "body", **g)
        k.add(f"linebreast{s}", strip(tree, [(0, -0.08, 0.633), (0, -0.08, 0.655), (0, -0.08, 0.682)], [(0.47 * s, -1, 0), (0.85 * s, -1, 0), (1.45 * s, -1, 0)], (0.012, 0.015, 0.015), **t), ROSE, "body", **g)
        # the belly's outer two
        c = [(0.0, 0.0, z) for z in (0.45, 0.4, 0.35, 0.31, 0.285)]
        k.add(f"linebelly{s}", strip(core, c, [(0.62 * s, -1, 0), (0.7 * s, -1, 0), (0.62 * s, -1, -0.1), (0.4 * s, -1, -0.4), (0.25 * s, -1, -0.9)], (0.013, 0.016, 0.016, 0.013, 0.003), **t), ROSE, "body", **g)
        # the tail's: one on each side, rising to the point
        L = spline(TAIL, n=41); pick = (17, 23, 29, 35, 39)
        k.add(f"linetail{s}", strip(tree, [L[j] for j in pick], [np.array([0.9, -0.42, 0.0]) * s] * 5, (0.002, 0.013, 0.017, 0.013, 0.003), **t), ROSE, "tail", **g)
    k.add("linemid", strip(core, [(0, 0, 0.445), (0, 0, 0.4), (0, 0.0, 0.35), (0, 0.02, 0.33), (0, 0.07, 0.34)], [(0, -1, 0), (0, -1, 0), (0, -1, -0.25), (0, -0.6, -1), (0, -0.1, -1)], (0.015, 0.018, 0.018, 0.018, 0.018), **t), ROSE, "body", **g)
    L = spline(TAIL, n=41); T = np.gradient(L, axis=0); pick = (3, 9, 16, 22, 28, 34, 39)
    under = [np.cross(T[j], (0.9, -0.42, 0)) for j in pick]
    k.add("lineunder", strip(tree, [L[j] for j in pick], [unit(*d) for d in under], (0.02, 0.03, 0.034, 0.032, 0.026, 0.017, 0.003), across=9, **t), ROSE, "tail", **g)


ALMOND = [(-1.0, -0.2), (-0.4, 0.2), (0.3, 0.55), (0.95, 0.88), (1.0, 0.55), (0.75, -0.15), (0.35, -0.75), (-0.1, -0.95), (-0.55, -0.8)]


def eye(u, v):
    c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u + 0.12) / 0.4, (v - 0.0) / 0.62)
    c[q < 1] = srgb(RED); c[q < 0.36] = srgb(INK)
    c[np.hypot((u - 0.02) / 0.11, (v - 0.12) / 0.15) < 1] = (1, 1, 1)
    return c


def palkia(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    add_legs(k)
    add_arms(k)
    k.parts, arms = [p for p in k.parts if not p["name"].startswith(("arm", "hand"))], [p for p in k.parts if p["name"].startswith(("arm", "hand"))]
    add_globes(k)
    h = add_head(k)
    vs = dict(voxel=0.008, smooth=4)
    whole = k.parts; k.parts = [p for p in whole if p["name"] in ("ribs", "waist", "belly", "hips", "tail")]
    core = skin_of(k, **vs); k.parts = whole                                                # the belly without the thighs before it
    add_lines(k, skin_of(k, **vs), core, h)
    k.parts += arms
    add_wings(k)
    follow(k, lambda: k.build(band=0.005, wband=0.03, **vs), ("line",))
    steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
    E = []
    for s in (1, -1):
        n = h.way((0.9 * s, -0.42, 0.0)); p = h.at((0.046 * s, -0.038, 0.004))
        E.append((steady(k, p, n, reach=0.0024), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.04, 0.028), ALMOND, eye, BONE, INK, rimwide=1.12, shut=1.0, line=0.17, rings=26, segs=80))
    k.export(out)


if __name__ == "__main__":
    palkia(*args())
