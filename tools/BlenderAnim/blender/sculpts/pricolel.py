# Pricolel (Carpathia No. 10234) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/pricolel.py -- <the export's Pricolel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10234-Pricolel.jpg) and its brief (CP-dex-4b-towns-more.md, 234):
# a scruffy black pup in mid stride, its big head carried forward and low; matted fur in ragged falls over the neck, the
# back and the haunches; a square grey muzzle with a beard, bushy grey brows knit over eyes that glow a plain yellow; a
# torn ear that stands and one that has flopped over its broken end, mauve within; a grey breast; black legs that run
# into grey stockings along a jagged line, on paws two sizes too big with pale claws; a thin low tail. The mist at its
# feet is a drawn effect and is left out.
#
# Its tones are three, set further apart than the picture's so that they part at the game's size. Made on the four
# wolves' frame (lupling.py); pricolici.py takes the colours, the ears and the stockings from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, sibling, args

lu = sibling("lupling")
loft, mix, limb, foot, spike, lick, lock, Fur = lu.loft, lu.mix, lu.limb, lu.foot, lu.spike, lu.lick, lu.lock, lu.Fur

COAT, SHADE, SHEEN = "#39383E", "#2B2A30", "#505056"
SOCK, FACE, BROW, STREAK = "#706F74", "#6B6A6F", "#828186", "#5C5B61"
BELLY, LINING, NOSE, CLAW, INK = "#4A444C", "#705A60", "#17161A", "#BDB4A4", "#131216"
YELLOW, GLINT, EYELINE = "#FFE93A", "#FFFAC0", "#A3A2A8"

# Skeleton: body (0, 0, 0.3), head (0, -0.15, 0.38), ears (+-0.05, -0.19, 0.49), forelegs (+-0.075, -0.13, 0.27),
# hind legs (+-0.075, 0.15, 0.27), tail (0, 0.19, 0.33).
VOXEL, SMOOTH = 0.006, 3
TAIL = [(0, 0.17, 0.322), (0.022, 0.228, 0.29), (0.058, 0.28, 0.25), (0.102, 0.318, 0.23), (0.148, 0.338, 0.246)]
TAILR = [0.026, 0.024, 0.023, 0.017, 0.006]


# ---- shared with Pricolici -------------------------------------------------------------------------------------------------
def notch(at, wide, deep, side):
    """How much a bite at t = at takes out of an ear's edge on one side (1 the outer, -1 the inner)."""
    return lambda t, x: 1 - deep * np.clip(1 - np.abs(t - at) / wide, 0, 1) * (x * side > 0)


def torn(*bites):
    return lambda t, x: np.prod([b(t, x) for b in bites], axis=0)


def stocking(P, x0, y0, z0, amp, n=7, turn=0.0):
    """1 below a jagged line at z0 round a limb whose middle is at x0 (on either side), y0."""
    a = np.arctan2(P[:, 1] - y0, np.abs(P[:, 0]) - x0) / (2 * math.pi)
    return inside(P[:, 2] - z0 - amp * tri(a * n + turn), 0.004)


def add_body(k):
    k.add("trunk", loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in (
        (-0.165, 0.302, 0.044, 0.05, 0.05), (-0.135, 0.294, 0.069, 0.086, 0.078), (-0.08, 0.286, 0.077, 0.094, 0.084), (-0.01, 0.286, 0.068, 0.078, 0.077),
        (0.06, 0.291, 0.064, 0.07, 0.073), (0.12, 0.294, 0.069, 0.074, 0.074), (0.17, 0.299, 0.051, 0.055, 0.052))], (0, 0, 1), sq=2.1, seg=28), COAT, "body")
    k.add("neck", loft([((0, -0.09, 0.335), 0.066, 0.066, 0.062), ((-0.002, -0.145, 0.37), 0.064, 0.062, 0.06), ((-0.006, -0.185, 0.398), 0.064, 0.06, 0.06)], (0, 1, 0)), COAT, "head")
    for s, side, dy in ((1, "R", 0.018), (-1, "L", -0.058)):
        limb(k, f"fore{side}", s, [((0.044, -0.112, 0.31), 0.04, 0.058, 0.062), ((0.064, -0.114, 0.245), 0.044, 0.05, 0.053), ((0.074, -0.094 + dy * 0.35, 0.182), 0.037, 0.039, 0.042),
                                   ((0.076, -0.108 + dy * 0.8, 0.122), 0.032, 0.033, 0.033), ((0.077, -0.122 + dy, 0.072), 0.035, 0.035, 0.033), ((0.077, -0.128 + dy, 0.035), 0.037, 0.034, 0.033)], COAT, f"leg{side}")
        foot(k, f"f{side}", (0.078 * s, -0.146 + dy, 0), 0.118, 0.136, 0.06, SOCK, INK, f"leg{side}", yaw=6 * s, claws=CLAW)
    for s, side, dy in ((1, "R", 0.04), (-1, "L", -0.034)):
        limb(k, f"hind{side}", s, [((0.041, 0.124, 0.308), 0.042, 0.065, 0.055), ((0.059, 0.118 + dy * 0.2, 0.242), 0.048, 0.067, 0.059), ((0.072, 0.1 + dy * 0.5, 0.182), 0.039, 0.046, 0.048),
                                   ((0.075, 0.134 + dy * 0.85, 0.13), 0.029, 0.03, 0.034), ((0.076, 0.161 + dy, 0.093), 0.0285, 0.029, 0.033), ((0.076, 0.15 + dy, 0.044), 0.033, 0.031, 0.031)], COAT, f"hind{side}")
        foot(k, f"h{side}", (0.077 * s, 0.13 + dy, 0), 0.112, 0.128, 0.056, SOCK, INK, f"hind{side}", yaw=4 * s, claws=CLAW)
    k.add("flank", ell((0.046, 0.044, 0.243), (0.018, 0.024, 0.02)), COAT, "body", mirror=True)     # no pocket left where the thigh meets the belly
    lu.brush(k, "tail", TAIL, TAILR, COAT)


def head_frame(k):
    return lu.Frame(k, (-0.012, -0.222, 0.424), 0.107, yaw=-23, pitch=-7, roll=-2)


def add_head(k, F):
    F.add("skull", ell((0, 0, 0), (1.0, 0.98, 0.94)), COAT)
    F.add("cheek", ell((0.5, -0.26, -0.34), (0.5, 0.58, 0.5)), COAT, both=True)
    F.add("brow", ell((0.38, -0.78, 0.36), (0.36, 0.2, 0.14), rot=(0, -20, 14)), COAT, both=True)
    F.add("muzzle", loft([((0, -0.4, -0.08), 0.62, 0.42, 0.36), ((0, -0.8, -0.18), 0.48, 0.32, 0.29), ((0, -1.06, -0.23), 0.42, 0.26, 0.24), ((0, -1.22, -0.24), 0.36, 0.21, 0.2)], (0, 0, 1), sq=2.4), FACE)
    F.add("chin", ell((0, -0.84, -0.52), (0.36, 0.36, 0.17)), FACE)
    F.add("nose", outward(ell((0, -1.36, -0.1), (0.25, 0.15, 0.18), sub=3, deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    # a mouth turned down at its corners
    F.add("lipline", outward(tube([(0, -1.4, -0.27), (0, -1.4, -0.39)], [0.022, 0.025], seg=6, per=3)), INK, fuse=False)
    F.add("mouth", outward(tube([(0.0, -1.39, -0.41), (0.18, -1.35, -0.4), (0.36, -1.15, -0.45), (0.46, -0.92, -0.57)], [0.028, 0.03, 0.028, 0.01], seg=6, per=5)), INK, both=True, fuse=False)
    tones = (COAT, SHADE, LINING, None)
    lu.ear(k, F, "earL", "earL", -1, (0.58, 0.12, 0.58), (0.42, 0.18, 1), 1.2, 0.54, tones, tip=0.76, cup=0.36, face=(-0.4, -1, 0), bite=torn(notch(0.42, 0.13, 0.5, 1), notch(0.7, 0.1, 0.45, 1), notch(0.6, 0.08, 0.3, -1)))
    lu.ear(k, F, "earR", "earR", 1, (0.52, 0.08, 0.64), (0.5, 0.06, 1), 1.5, 0.52, tones, tip=0.74, cup=0.36, face=(0.35, -1, 0), bend=(0.24, 0.2, -0.78), crook=0.5, bite=torn(notch(0.5, 0.12, 0.45, 1), notch(0.84, 0.08, 0.6, -1)))


def coat_tone(C, z, lo, hi):
    """The coat a little lighter where the light falls on it, darker beneath."""
    dark = np.abs(C - srgb(COAT)).max(1) < 0.004
    return mix(mix(C, SHEEN, dark * 0.45 * smoothstep(lo + 0.6 * (hi - lo), hi, z)), SHADE, dark * 0.7 * smoothstep(lo + 0.35 * (hi - lo), lo, z))


def skin(F):
    def colour(P, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; q = F.back(P); a = np.abs(q[:, 0])
        hd = inside(np.linalg.norm(q * (1, 0.62, 0.85), axis=1) - 1.3, 0.05) * (q[:, 1] < 0.6)
        C = mix(C, BELLY, smoothstep(0.235, 0.205, z) * (z > 0.17) * (y > -0.12) * (y < 0.13) * smoothstep(0.066, 0.04, x) * (1 - hd))
        # stockings
        legs = (x > 0.034) * (1 - hd)
        C = mix(C, SOCK, legs * (P[:, 1] < 0.0) * stocking(P, 0.077, np.where(P[:, 0] > 0, -0.095, -0.155), 0.122, 0.02))
        C = mix(C, SOCK, legs * (P[:, 1] > 0.0) * stocking(P, 0.076, np.where(P[:, 0] > 0, 0.185, 0.115), 0.112, 0.019, turn=0.3))
        # the face: grey muzzle and jowls, dark round the eyes
        top = np.interp(-q[:, 1], [0.0, 0.4, 0.8, 0.95, 1.15], [-0.2, -0.14, -0.04, 0.1, 0.6])
        low = smoothstep(0.03, -0.03, q[:, 2] - top) * smoothstep(0.08, -0.02, q[:, 1] + 0.1 - 0.12 * tri(q[:, 2] * 2.0))
        C = mix(C, COAT, (1 - low) * hd)
        C = mix(C, FACE, low * hd)
        ring = np.hypot((a - 0.46) / 0.42, (q[:, 2] - 0.1) / 0.27)
        C = coat_tone(C, z, 0.12, np.where(hd > 0.5, 0.52, 0.38))
        return mix(C, SHADE, smoothstep(1.15, 0.85, ring) * (q[:, 1] < -0.4) * (q[:, 2] > -0.06) * hd)
    return colour


def add_fur(k, F):
    fur = Fur(k, VOXEL, SMOOTH, 21); g = F.g
    at = lambda L, m=(1, 1, 1): [F.at(np.array(p) * m) for p in L]
    rag = dict(flick=0.26, wild=0.42, sway=0.28, ridge=0.32, sharp=1.1)
    # matted falls from the rump forward over the back to the neck, each over the one behind it
    for j, (y, z, sp, n, L, c) in enumerate(((0.13, 0.36, 0.062, 8, 0.055, SHADE), (0.085, 0.36, 0.066, 9, 0.055, COAT), (0.04, 0.358, 0.068, 10, 0.055, SHADE), (-0.005, 0.36, 0.072, 10, 0.058, COAT), (-0.045, 0.37, 0.08, 11, 0.06, SHADE), (-0.082, 0.388, 0.086, 11, 0.062, COAT), (-0.116, 0.414, 0.09, 11, 0.06, SHADE))):
        line = [(sp * math.sin(b), y - 0.02 * math.sin(b) ** 2 * (j > 3), z - sp * 1.25 * (1 - math.cos(b))) for b in np.radians(np.linspace(-101, 101, 13))]
        fur.tier(f"mat{j}", line, [(-0.15, 1, -0.75), (0, 1, -0.05), (0.15, 1, -0.75)], n, L, 0.012, c, "body" if j < 6 else "head", **rag)
    fur.row("lift", [(0, -0.11, 0.42), (0, -0.05, 0.375), (0, 0.03, 0.362), (0, 0.12, 0.362)], 7, (0, 1, 0.15), 0.058, 0.0125, (STREAK, COAT, SHADE), "body", flick=0.3, wild=0.28)
    # the back of the head: falls from behind the ears down over the nape
    for j, (y, up, span, n, L, c) in enumerate(((0.62, -0.1, 120, 9, 0.055, SHADE), (0.36, 0.1, 118, 9, 0.058, COAT), (0.06, 0.2, 105, 9, 0.058, SHADE))):
        line, ways = [], []
        for q in np.radians(np.linspace(-span, span, 23)):
            d = F.way((math.sin(q), 0, math.cos(q))); c0 = F.at((0, y, up - 0.2)); h = fur.tree.ray_cast(lu.Vector(c0 + d * 0.3), lu.Vector(-d))[0]
            line.append(np.array(h) if h is not None and np.linalg.norm(np.array(h) - c0) < 0.16 else c0 + d * 0.09); ways.append(unit(*(F.way((0, 1, -0.45)) + np.array([0, 0, -1.0]) * (1 - math.cos(q)) * 0.4)))
        fur.tier(f"nape{j}", line, ways, n, L, 0.012, c, "head", **rag)
    # the breast, grey, and the shoulders' edge before it
    front = lambda z, w: [fur.tree.ray_cast(lu.Vector((x, -0.5, z + 1.5 * x * x)), lu.Vector((0, 1, 0)))[0] for x in np.linspace(-w, w, 9)]
    fan = [(-0.3, 0.1, -1), (0, 0, -1), (0.3, 0.1, -1)]
    for j, (z, w, n, L, c) in enumerate(((0.25, 0.045, 5, 0.05, BELLY), (0.285, 0.056, 6, 0.056, SOCK), (0.318, 0.056, 6, 0.056, FACE))):
        fur.tier(f"breast{j}", front(z, w), fan, n, L, 0.016, c, "body", **dict(rag, flick=0.18))
    # elbows, haunches, hocks, belly
    for s, side, dy, hy in ((1, "R", 0.006, 0.01), (-1, "L", -0.02, -0.008)):
        fur.tier(f"elbow{side}", [(0.042 * s, -0.05 + dy, 0.21), (0.074 * s, -0.04 + dy, 0.216), (0.104 * s, -0.068 + dy, 0.21)], (0.0, 0.35, -1), 4, 0.028, 0.012, SHADE, f"leg{side}", **rag)
        fur.tier(f"shoulder{side}", [(0.1 * s, -0.15 + dy * 0.2, 0.275), (0.112 * s, -0.11 + dy * 0.2, 0.28), (0.1 * s, -0.065 + dy * 0.2, 0.275)], (0.05 * s, 0.35, -1), 4, 0.05, 0.016, COAT, f"leg{side}", **rag)
        fur.tier(f"haunch{side}", [(0.098 * s, 0.075 + hy, 0.275), (0.11 * s, 0.115 + hy, 0.282), (0.095 * s, 0.155 + hy, 0.275)], (0.05 * s, 0.5, -1), 4, 0.05, 0.016, COAT, f"hind{side}", **rag)
        for j, (x, yy, z, c) in enumerate(((0.066, 0.172, 0.235, COAT), (0.078, 0.158, 0.205, SHADE), (0.056, 0.16, 0.2, COAT))):
            fur.lay(f"breech{side}{j}", (x * s, yy + hy * 1.6, z), (0.0, 0.6, -1), 0.052, 0.013, c, f"hind{side}", flick=0.28, free=0.5, sink=0.8, lift=0.0)
    fur.tiers("belly", [(0.05, -0.04, 0.225), (0.05, 0.02, 0.228), (0.044, 0.075, 0.236)], (0, 0.7, -1), 5, 0.036, 0.016, BELLY, "body", **dict(rag, flick=0.08, wild=0.25, sway=0.12))
    # the head: jowls and beard, bushy brows, a tangle on the crown, the ears' roots
    for s, side in ((1, "R"), (-1, "L")):
        m = (s, 1, 1)
        fur.tier(f"ruff{side}", at([(0.9, 0.0, 0.3), (1.0, 0.04, -0.08), (0.96, 0.0, -0.46), (0.64, -0.02, -0.82), (0.2, -0.1, -0.92)], m), F.way(np.array((0.4, 1, -0.55)) * m), 7, 0.5 * g, 0.14 * g, COAT, "head", **rag)
        fur.tier(f"jowl{side}", at([(0.84, -0.48, -0.1), (0.95, -0.36, -0.36), (0.8, -0.36, -0.7), (0.4, -0.5, -0.84)], m), F.way(np.array((0.4, 1, -0.7)) * m), 6, 0.44 * g, 0.12 * g, FACE, "head", **rag)
        fur.tier(f"lip{side}", at([(0.5, -0.8, -0.34), (0.44, -1.08, -0.4), (0.3, -1.34, -0.44)], m), F.way(np.array((0.35, 0.35, -1)) * m), 4, 0.24 * g, 0.05 * g, FACE, "head", **rag)
        for i, ((x, y, z), P, w) in enumerate((((0.16, -0.92, 0.26), ((0.28, -0.97, 0.34), (0.45, -0.92, 0.41), (0.64, -0.8, 0.45)), 0.085), ((0.28, -0.88, 0.36), ((0.42, -0.92, 0.43), (0.61, -0.82, 0.48), (0.82, -0.65, 0.48)), 0.085), ((0.46, -0.82, 0.36), ((0.6, -0.82, 0.42), (0.78, -0.7, 0.45), (0.98, -0.5, 0.44)), 0.075))):
            F.add(f"browfur{side}{i}", lick([np.array(p) * m for p in ((x, y, z), *P)], [w * 0.8, w, w * 0.72, 0.008], (0.2 * s, -0.8, 0.5), 0.5), BROW, fuse=False)
    for i, (x, y, dx, L) in enumerate(((0.0, -1.06, 0.0, 0.42), (0.17, -0.98, 0.1, 0.4), (-0.17, -0.98, -0.1, 0.4), (0.3, -0.8, 0.2, 0.36), (-0.3, -0.8, -0.2, 0.36), (0.09, -0.84, 0.04, 0.44), (-0.09, -0.84, -0.04, 0.44))):
        F.add(f"beard{i}", lick([(x, y, -0.52), (x + dx * 0.3, y - 0.03, -0.66), (x + dx * 0.7, y + 0.0, -0.66 - L * 0.4), (x + dx, y + 0.08, -0.62 - L * 0.8)], [0.12, 0.125, 0.085, 0.006], (0.3 * np.sign(x), -1, 0), 0.6), FACE, fuse=False)
    for i, ((x, y, z), P, w, c) in enumerate((((0.05, -0.5, 0.74), ((0.08, -0.36, 1.0), (0.14, -0.1, 1.16), (0.24, 0.2, 1.2)), 0.17, SHEEN), ((-0.24, -0.4, 0.76), ((-0.28, -0.26, 1.0), (-0.34, 0.0, 1.14), (-0.46, 0.26, 1.16)), 0.17, COAT), ((0.3, -0.3, 0.78), ((0.32, -0.12, 0.98), (0.32, 0.16, 1.1), (0.28, 0.46, 1.1)), 0.18, COAT),
                                              ((0.0, 0.0, 0.88), ((0.0, 0.24, 1.06), (-0.06, 0.56, 1.1), (-0.16, 0.9, 1.0)), 0.2, SHADE), ((-0.1, -0.62, 0.7), ((-0.12, -0.66, 0.92), (-0.16, -0.64, 1.1), (-0.24, -0.52, 1.24)), 0.12, STREAK))):
        F.add(f"tangle{i}", lick([(x, y, z), *P], [w * 0.7, w, w * 0.72, 0.01], (0, -0.35, 0.94), 0.42), c, fuse=False)
    lu.brush_fur(fur, "tuft", TAIL, TAILR, ((0.08, -170, 170, 7, 0.046, COAT), (0.26, 0, 360, 7, 0.048, SHADE), (0.44, 0, 360, 7, 0.05, COAT), (0.62, 0, 360, 6, 0.048, SHADE), (0.78, 0, 360, 5, 0.044, COAT)), end=(6, 0.06, 0.01, (SHADE, COAT)), spread=0.24, flick=0.24)
    return fur


EYE = lu.f_.smooth([(-1.08, -0.66), (-0.6, -0.06), (0.0, 0.3), (0.55, 0.52), (1.06, 0.5, 1), (0.98, -0.06), (0.58, -0.58), (0.0, -0.84), (-0.6, -0.92)])


def glowing(colour, core):
    """An eye that is all light: its colour, paler toward the middle."""
    A, B = srgb(colour), srgb(core)
    def look(u, v):
        return mix(np.tile(A, (len(u), 1)), B, smoothstep(0.6, 0.1, np.hypot(u, v + 0.15)))
    return look


def pricolel(src, out_path):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    add_head(k, F)
    add_fur(k, F)
    lu.build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.004, wband=0.035)
    lu.eyes(k, F, (0.47, -0.88, 0.08), (0.6, -0.8, 0.1), (0.24, 0.19), EYE, glowing(YELLOW, GLINT), COAT, EYELINE, rim=INK, line=0.17, rimwide=1.26, glow=((0.94, YELLOW),))
    k.export(out_path)


if __name__ == "__main__":
    pricolel(*args())
