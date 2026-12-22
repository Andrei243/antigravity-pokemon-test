# Iepuroi, the boxing hare (Carpathia No. 10038), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/iepuroi.py -- <the export's Iepuroi.glb> <out.glb>
#
# Iepurel grown (iepurel.py, whose frame and tones it keeps). From its picture (docs/art/reference/gemini/carpathia/
# 10038-Iepuroi.jpg) and its brief (CP-dex-1b-plateau-more.md, 38): a big field hare up on its hind legs in a boxer's
# stance: great shoulders and a deep breast over a narrow waist, thick forearms fringed with fur and furry fists, the one
# before its breast, the other held out at the height of its chin; thighs like drums, one foot planted, the other leading
# with its heel off the ground; a head turned a little over its guard, sandy brows drawn down over hard eyes, a wide grin
# of teeth; the black-tipped ears flung up in a V; a sandy breast that hangs in points over a sandy belly.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, smoothstep, tri, unit, sibling, args

ie = sibling("iepurel")
lu, mix, loft, lick, foot, leg = ie.lu, ie.mix, ie.loft, ie.lick, ie.foot, ie.leg
COAT, SHADE, SAND, SAND2 = "#BD8854", "#94663E", "#E9CFA2", "#F0DAB2"
LINING, LININGD, TIP, NOSE, INK, LINE = ie.LINING, ie.LININGD, "#2A2520", "#7A5038", "#241811", "#6A4630"

# Skeleton: body (0, 0, 0.55), arms (+-0.15, -0.02, 0.73), head (0, -0.03, 0.78), ears (+-0.04, -0.03, 0.95),
# legs (+-0.09, 0, 0.44), tail (0, 0.1, 0.46).
VOXEL, SMOOTH = 0.0096, 4
FISTS = {"R": (0.158, -0.222, 0.672), "L": (-0.275, -0.165, 0.735)}
TAIL = [(0.0, 0.1, 0.44), (0.0, 0.18, 0.428), (0.004, 0.258, 0.466), (0.034, 0.288, 0.56), (0.108, 0.285, 0.672)]
TAILR = [0.05, 0.078, 0.094, 0.084, 0.022]
COAT2 = "#AF7B4A"                                                                      # the coat's second tone, for every other fall down the back


def add_body(k):
    k.add("trunk", loft([((x, y, z), w, a, b) for x, y, z, w, a, b in (
        (0.0, 0.03, 0.325, 0.09, 0.07, 0.08), (0.0, 0.028, 0.385, 0.142, 0.1, 0.116), (0.0, 0.02, 0.455, 0.142, 0.104, 0.12), (0.0, 0.006, 0.525, 0.13, 0.1, 0.116),
        (0.0, -0.012, 0.6, 0.138, 0.112, 0.118), (0.0, -0.03, 0.68, 0.156, 0.122, 0.122), (0.0, -0.038, 0.75, 0.14, 0.108, 0.112), (0.0, -0.045, 0.8, 0.09, 0.08, 0.085))], (0, 1, 0), sq=2.15, seg=30), COAT, "body")
    k.add("neck", loft([((0, -0.045, 0.78), 0.085, 0.085, 0.085), ((-0.004, -0.07, 0.83), 0.08, 0.08, 0.08), ((-0.008, -0.085, 0.87), 0.078, 0.076, 0.078)], (0, 1, 0)), COAT, "head")
    # arms: a round shoulder, the upper arm down to a sharp elbow, a forearm as thick as the thigh of a lesser hare
    k.add("shoulderR", ell((0.175, -0.022, 0.735), (0.078, 0.08, 0.082)), COAT, "armR")
    k.add("shoulderL", ell((-0.175, -0.03, 0.735), (0.078, 0.08, 0.082)), COAT, "armL")
    leg(k, "upperR", [((0.185, -0.015, 0.73), 0.066, 0.072, 0.07), ((0.222, -0.002, 0.65), 0.06, 0.068, 0.062), ((0.24, -0.016, 0.575), 0.052, 0.056, 0.05), ((0.244, -0.034, 0.545), 0.046, 0.048, 0.046)], COAT, "armR")
    leg(k, "upperL", [((-0.185, -0.025, 0.73), 0.066, 0.072, 0.07), ((-0.226, -0.03, 0.65), 0.058, 0.066, 0.06), ((-0.246, -0.062, 0.575), 0.05, 0.054, 0.05), ((-0.252, -0.082, 0.548), 0.046, 0.048, 0.046)], COAT, "armL")
    lo = lambda P: loft([(p, r, r, r) for p, r in P], (0, 0.3, 1))
    k.add("forearmR", lo([((0.246, -0.03, 0.552), 0.05), ((0.234, -0.085, 0.578), 0.063), ((0.21, -0.14, 0.614), 0.061), ((0.18, -0.19, 0.65), 0.05)]), COAT, "armR")
    k.add("forearmL", loft([((-0.253, -0.078, 0.556), 0.05, 0.05, 0.05), ((-0.262, -0.108, 0.6), 0.063, 0.063, 0.06), ((-0.27, -0.14, 0.655), 0.06, 0.058, 0.058), ((-0.274, -0.158, 0.7), 0.05, 0.05, 0.05)], (0, 1, 0)), COAT, "armL")
    ie.fist(k, "R", FISTS["R"], (-0.42, -0.72, 0.5), (-0.75, 0.2, -0.3), 0.071, COAT, LINE, "armR", thumb=-1)
    ie.fist(k, "L", FISTS["L"], (-0.1, -0.2, 1), (0.42, -0.9, -0.05), 0.075, COAT, LINE, "armL", thumb=1)
    # legs: thighs like drums; the near foot planted and turned out, the far one leading, its heel off the ground
    leg(k, "legR", [((0.092, 0.024, 0.462), 0.092, 0.1, 0.114), ((0.142, 0.02, 0.372), 0.114, 0.118, 0.13), ((0.182, 0.004, 0.28), 0.084, 0.09, 0.1), ((0.2, 0.022, 0.205), 0.05, 0.054, 0.06), ((0.204, 0.07, 0.135), 0.043, 0.044, 0.05), ((0.208, 0.07, 0.07), 0.045, 0.048, 0.044)], COAT, "legR")
    foot(k, "R", (0.19, 0.112), (0.262, -0.14), 0.15, 0.092, COAT, LINE, "legR", toes=3)
    leg(k, "legL", [((-0.092, 0.008, 0.462), 0.092, 0.1, 0.114), ((-0.13, -0.03, 0.372), 0.112, 0.114, 0.13), ((-0.146, -0.07, 0.29), 0.082, 0.08, 0.1), ((-0.14, -0.022, 0.222), 0.05, 0.05, 0.062), ((-0.128, 0.036, 0.165), 0.041, 0.042, 0.048), ((-0.136, 0.022, 0.12), 0.043, 0.046, 0.044)], COAT, "legL")
    foot(k, "L", (-0.118, 0.062), (-0.206, -0.215), 0.142, 0.08, COAT, LINE, "legL", toes=3, lift=0.075)


def head_frame(k):
    return ie.Frame(k, (-0.012, -0.108, 0.908), 0.13, yaw=-3, pitch=-3, roll=2)


def add_ears(k, F):
    tones = (COAT, LINING, LININGD, TIP)
    for s, side in ((1, "R"), (-1, "L")):
        r = F.at((0.42 * s, 0.12, 0.6))
        ear = [r, r + (0.018 * s, 0.006, 0.08), r + (0.058 * s, 0.016, 0.185), r + (0.112 * s, 0.03, 0.31)]
        ie.ear(k, f"ear{side}", ear, 0.136, (0.3, -1, 0.05), f"ear{side}", tones, tip=0.8, down=0.1, lined=(0.08, 0.86), line=0.64)


def grin(u, v):
    """Teeth clenched in a wide grin, u across and v up: dark about them, a line between the rows, a few between the teeth."""
    c = np.tile(srgb("#F7F3E8"), (len(u), 1)); e = 1 - np.abs(u) ** 3
    c[np.abs(v + 0.1) < 0.09] = srgb("#A08E7C")
    c[(np.abs(v) > 0.78) | (np.abs(u) > 0.95)] = srgb("#3E211A")
    return c


def skin(F):
    def colour(P, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; q = F.back(P)
        hd = smoothstep(1.34, 1.24, np.linalg.norm(q * (1, 0.72, 0.9), axis=1)) * (z > 0.78)
        w = np.interp(z, [0.335, 0.43, 0.5, 0.56, 0.62, 0.7, 0.8], [0.082, 0.086, 0.086, 0.08, 0.09, 0.1, 0.085]); soft = np.interp(z, [0.4, 0.52], [0.036, 0.008])
        front = smoothstep(0.0, -0.02, y - np.interp(z, [0.33, 0.5, 0.7, 0.8], [0.0, -0.03, -0.06, -0.07])) * smoothstep(0.365, 0.5, z) * (1 - hd)
        C = mix(C, SAND, smoothstep(1, -1, (x - w) / soft) * front)
        C = mix(C, SHADE, smoothstep(0.4, 0.2, z) * 0.18 * (x > 0.05))
        # the jaw sandy from the lips back under the eye
        a = np.abs(q[:, 0]); jaw = smoothstep(0.05, -0.05, q[:, 2] - np.interp(a, [0, 0.3, 0.55, 0.8], [-0.4, -0.36, -0.42, -0.62])) * smoothstep(-0.42, -0.5, q[:, 1]) * (q[:, 2] > -1.1)
        C = mix(C, SAND, jaw * hd)
        return mix(C, SAND, smoothstep(0.2, 0.215, y) * (z > 0.36))
    return colour


def add_fur(k, F):
    fur = ie.Fur(k, VOXEL, SMOOTH, 11); g = F.g
    rag = dict(flick=0.2, wild=0.3, sway=0.18, ridge=0.28, thick=0.006, lift=0.008)
    at = lambda L, s=1: [F.at(np.array(p) * (s, 1, 1)) for p in L]
    B = lambda L, s=1: [np.array(p) * (s, 1, 1) for p in L]
    # the breast in falls, the last hanging free over the belly in points
    fan = [(-0.4, 0.2, -1), (0, 0.1, -1), (0.4, 0.2, -1)]
    for j, (z, y, w, n, L) in enumerate(((0.63, -0.125, 0.07, 6, 0.1), (0.69, -0.15, 0.104, 7, 0.09), (0.745, -0.148, 0.1, 7, 0.084), (0.79, -0.13, 0.084, 6, 0.075))):
        fur.tier(f"breast{j}", [(-w, y + 0.05, z + 0.012), (-w * 0.6, y + 0.014, z - 0.004 * (j == 0)), (0, y, z - 0.018 * (j == 0)), (w * 0.6, y + 0.014, z - 0.004 * (j == 0)), (w, y + 0.05, z + 0.012)], fan, n, [L * 0.4, L * 0.9, L, L * 0.9, L * 0.4], 0.03, SAND2 if j % 2 else SAND, "body", **dict(rag, flick=0.1 if j else 0.0))
    for s, side in ((1, "R"), (-1, "L")):
        # shoulders: two falls over the round of each, and the mantle between them
        fur.tier(f"cap{side}", B([(0.135, -0.1, 0.795), (0.17, -0.088, 0.81), (0.205, -0.045, 0.81), (0.195, 0.0, 0.81), (0.14, 0.04, 0.81)], s), [(0.25 * s, -0.25, -1), (0.6 * s, -0.1, -0.8), (0.7 * s, 0.2, -0.8), (0.3 * s, 0.4, -1)], 7, [0.015, 0.055, 0.07, 0.07, 0.07], 0.024, COAT, f"arm{side}", **rag)
        fur.tier(f"capb{side}", B([(0.17, -0.11, 0.735), (0.235, -0.085, 0.73), (0.258, -0.02, 0.73), (0.225, 0.045, 0.73)], s), [(0.2 * s, -0.2, -1), (0.4 * s, 0, -1), (0.3 * s, 0.4, -1)], 6, 0.065, 0.022, COAT, f"arm{side}", **rag)
        # the head: two falls of whisker from ear to jaw
        fur.tier(f"cheek{side}", at([(0.76, -0.24, 0.1), (0.88, -0.16, -0.22), (0.78, -0.2, -0.58), (0.44, -0.28, -0.82)], s), F.way((0.62 * s, 1, -0.5)), 5, 0.52 * g, 0.14 * g, COAT, "head", **dict(rag, flick=0.26))
        fur.tier(f"ruff{side}", at([(0.7, 0.16, 0.4), (0.84, 0.2, 0.0), (0.76, 0.18, -0.5), (0.4, 0.05, -0.84)], s), F.way((0.6 * s, 1, -0.5)), 6, 0.52 * g, 0.14 * g, COAT, "head", **dict(rag, flick=0.26))
        # the thigh's lower edge, before and behind
        lx, ly = (0.186, 0.0) if s > 0 else (0.146, -0.07)
        # the haunch: three falls from the cleft behind, round the side and nearly to the front, each lower at the side
        for j, (z, L) in enumerate(((0.315, 0.08), (0.38, 0.095), (0.45, 0.1))):
            cx, cy = np.interp(z, [0.28, 0.372, 0.462], [[0.182, 0.142, 0.092], [0.146, 0.13, 0.092]][s < 0]), np.interp(z, [0.28, 0.372, 0.462], [[0.004, 0.02, 0.024], [-0.07, -0.03, 0.008]][s < 0]); r = np.interp(z, [0.28, 0.372, 0.462], [0.09, 0.122, 0.106])
            line = [((cx + math.sin(a) * r) * s, cy + math.cos(a) * r * 1.08, z - 0.022 * math.sin(max(a, 0)) + 0.012 * (i % 2)) for i, a in enumerate(np.radians(((14, 30, 46, 64, 82, 98), (-4, 18, 40, 60, 80, 98), (-14, 12, 36, 58, 80, 100))[j]))]
            fur.tier(f"haunch{side}{j}", line, [(-0.1 * s, 0.25, -1), (0.0, 0.25, -1), (0.12 * s, 0.15, -1), (0.05 * s, -0.1, -1)], 8 - (j == 0), [L * 0.3, L, L * 0.85, L * 1.0, L * 0.12], 0.03, (COAT2, COAT, COAT2)[j], f"leg{side}", per=4, m=6, **dict(rag, flick=0.05, wild=0.42))
    # forearms: a fringe along the underside from the elbow to the wrist
    for side, E, W, d in (("R", (0.262, 0.012, 0.54), (0.2, -0.175, 0.596), (0.25, 0.15, -1)), ("L", (-0.262, -0.03, 0.55), (-0.3, -0.115, 0.7), (-0.7, 0.75, -0.5))):
        E, W, d = np.array(E), np.array(W), unit(*d)
        for i, t in enumerate(np.linspace(0, 0.96, 7)):
            fur.lay(f"fringe{side}{i}", E + (W - E) * t, d + unit(*(E - W)) * 0.35, 0.075 - 0.02 * t, 0.021, COAT, f"arm{side}", flick=0.15, free=0.6, sink=0.8, lift=0.0)
    # the back in overlapping falls, from the loins up to the nape so that each lies over the one below: longest down the spine
    for j, (z, w, b, y, A, n) in enumerate(((0.465, 0.142, 0.12, 0.018, 98, 9), (0.53, 0.13, 0.116, 0.005, 98, 9), (0.59, 0.136, 0.118, -0.01, 92, 9), (0.65, 0.15, 0.121, -0.024, 62, 7), (0.71, 0.15, 0.118, -0.034, 56, 7), (0.765, 0.134, 0.108, -0.04, 56, 7))):
        a = np.radians(np.linspace(-A, A, 9)); L = (0.125, 0.105, 0.1, 0.1, 0.1, 0.088)[j]
        fur.tier(f"back{j}", [(math.sin(q) * w, y + math.cos(q) * b, z + 0.012 - 0.055 * max(0.0, math.cos(q)) ** 3 + 0.01 * (-1) ** i) for i, q in enumerate(a)], [(-0.3, 0.1, -1), (0.0, 0.25, -1), (0.3, 0.1, -1)], n, [L * 0.75, L * 0.9, L * 1.2, L * 0.9, L * 0.75], 0.03, COAT2 if j % 2 == 0 else COAT, "body", per=4, m=6, **dict(rag, flick=0.09, wild=0.42, lean=0.06 * (-1) ** j))
    fur.tier("mane", [(-0.11, 0.03, 0.8), (-0.05, 0.05, 0.82), (0, 0.055, 0.826), (0.05, 0.05, 0.82), (0.11, 0.03, 0.8)], (0, 0.5, -1), 7, 0.1, 0.03, COAT, "body", **rag)
    fur.tier("nape", at([(-0.62, 0.6, 0.1), (-0.3, 0.84, 0.0), (0, 0.92, -0.04), (0.3, 0.84, 0.0), (0.62, 0.6, 0.1)]), (0, 0.6, -1), 6, 0.075, 0.024, COAT, "head", **rag)
    for i, ((x, y, z), P, w) in enumerate((((0.02, -0.42, 0.78), ((0.05, -0.16, 1.08), (0.12, 0.2, 1.3)), 0.14), ((-0.2, -0.26, 0.82), ((-0.24, 0.0, 1.06), (-0.26, 0.36, 1.18)), 0.14), ((0.22, -0.22, 0.84), ((0.24, 0.06, 1.04), (0.34, 0.42, 1.12)), 0.14))):
        F.add(f"tuft{i}", lick([(x, y, z), *P], [w * 0.8, w * 0.85, 0.01], (0.3, -0.7, 0.6), 0.5), COAT, fuse=False)
    lu.brush(k, "tail", TAIL, TAILR, COAT)                                             # added only now, so that no fall down the back climbs onto it
    fur = ie.Fur(k, VOXEL, SMOOTH, 12)
    lu.brush_fur(fur, "brush", TAIL, TAILR, ((0.14, 90, 270, 5, 0.085, SAND), (0.14, -90, 90, 4, 0.08, COAT), (0.34, 62, 298, 7, 0.095, SAND2), (0.34, -56, 56, 3, 0.085, COAT), (0.56, 56, 304, 7, 0.095, SAND), (0.56, -50, 50, 3, 0.085, COAT)), end=(7, 0.115, 0.027, (SAND2, COAT)), flick=0.18)
    return fur


def hard_eye():
    """A pale eye with a small dark iris, looking out from under a brow (the patch's own outline is the brow's cut)."""
    W, I, D = srgb("#F6F1E6"), srgb("#4B4F52"), srgb("#101012")
    def look(u, v):
        c = np.tile(W, (len(u), 1)); e = np.hypot((u + 0.1) / 0.46, (v + 0.02) / 0.62)
        c[e < 1] = D; c[(e < 0.72) & (v < 0.0)] = I; c[e < 0.42] = D
        c[np.hypot((u + 0.24) / 0.15, (v - 0.14) / 0.18) < 1] = (0.97, 0.97, 0.97)
        return c
    return look


EYE = [(-1.0, -0.42), (-0.5, 0.02), (0.05, 0.42), (0.6, 0.78), (0.98, 0.72), (1.05, 0.2), (0.8, -0.4), (0.3, -0.78), (-0.3, -0.84), (-0.75, -0.7)]


def iepuroi(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    ie.head(F, COAT, SAND, NOSE, long=1.12, jowl=1.05, chin=1.35)
    for s in (1, -1):
        F.add(f"browridge{s}", ell((0.36 * s, -0.56, 0.47), (0.38, 0.2, 0.16), rot=(0, 24 * -s, 30 * s)), COAT)
    fur = add_fur(k, F)
    ie.toelines(k, fur.tree)
    V, C = ie.strip(fur.tree, F, [(-0.6, -0.28), (-0.36, -0.46), (0, -0.54), (0.36, -0.46), (0.6, -0.28)], [(-0.62, -0.34), (-0.4, -0.72), (0, -0.84), (0.4, -0.72), (0.62, -0.34)], grin, n=61, m=21, lift=0.05)
    ie.tint(k, "grin", V, C, "head", surface="skin")
    F.patch((0.53, -0.7, 0.1), (0.66, -0.75, 0.05), (0.4, 0.38), SAND, both=True, outline=ie.ALMOND, eps=0.003, rings=9, segs=64)
    for s in (1, -1):
        for i, (P, w) in enumerate((([(0.16, -0.95, 0.17), (0.3, -0.95, 0.28), (0.46, -0.86, 0.39), (0.62, -0.6, 0.46)], 0.11), ([(0.26, -0.9, 0.34), (0.42, -0.74, 0.47), (0.56, -0.52, 0.54), (0.62, -0.28, 0.54)], 0.08))):
            F.add(f"brow{s}{i}", lick([np.array(p) * (s, 1, 1) for p in P], [w * 0.7, w, w * 0.85, 0.01], (0.25 * s, -0.85, 0.45), 0.5), COAT, fuse=False)
    add_ears(k, F)
    ie.build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.008, wband=0.026)
    lu.eyes(k, F, (0.54, -0.7, 0.1), (0.66, -0.75, 0.05), (0.33, 0.27), EYE, hard_eye(), SAND, INK, rim=INK, rimwide=1.2, line=0.17, lift=0.006)
    k.export(out)


if __name__ == "__main__":
    iepuroi(*args())
