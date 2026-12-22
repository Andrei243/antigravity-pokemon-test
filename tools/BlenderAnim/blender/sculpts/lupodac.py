# Lupodac (Carpathia No. 10056) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/lupodac.py -- <the export's Lupodac.glb> <out.glb>
# Lupling grown (lupling.py, whose limbs, paws, ears, eyes and falls of fur it is made of). From its picture
# (docs/art/reference/gemini/carpathia/10056-Lupodac.jpg) and its brief (CP-dex-2-mountains.md, 56): the Dacians' wolf,
# braced, its head low and turned under a great dark mane that is its largest mass, falling in thick points from the
# crown over the neck, the shoulders and the breast; lips drawn back from its teeth; pale brows knit over burning amber
# eyes; a white bib under the chin; bands of bronze fur about its forelegs like a warrior's bracers; bent hind legs,
# great clawed paws, and a brush that sweeps down and up again, dark within, barred pale, violet grey without.
#
# lupodactale.py lays a standard on it: the mane's pieces are named mane..., ruffle... and withers... for that.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, inside, smoothstep, tri, unit, spline, outward, sibling, args

lu = sibling("lupling")
loft, mix, limb, foot, spike, lick, lock, Fur = lu.loft, lu.mix, lu.limb, lu.foot, lu.spike, lu.lick, lu.lock, lu.Fur

GREY, GREY2, PALE, PALE2, INK = "#8E8B88", "#7B787B", lu.PALE, lu.PALE2, lu.INK
MANE, MANE2, DARK = "#3D3C42", "#2B2A32", "#3F3F42"
VIOLET, BAR, NOSE, GUM, TOOTH, CLAW = "#8D8590", "#CFCAC3", lu.NOSE, "#3A1A20", "#F4F1E8", "#3E3936"
BRONZE, BRONZE2, BRONZE3 = "#B0703C", "#744A2C", "#C78A50"
AMBER, AMBER2 = "#F08A22", "#A84A10"

# Skeleton: body (0, 0, 0.42), head (0, -0.25, 0.6), ears (+-0.045, -0.28, 0.69), forelegs (+-0.075, -0.15, 0.38),
# hind legs (+-0.075, 0.17, 0.38), tail (0, 0.24, 0.5).
VOXEL, SMOOTH = 0.0104, 3
TAIL = [(0, 0.22, 0.455), (0.03, 0.29, 0.41), (0.08, 0.35, 0.37), (0.14, 0.385, 0.385), (0.175, 0.385, 0.46), (0.17, 0.355, 0.55), (0.14, 0.325, 0.62)]
TAILR = [0.036, 0.046, 0.056, 0.06, 0.053, 0.036, 0.012]
AXIS = [(0, 0.05, 0.4), (0, -0.08, 0.435), (0, -0.19, 0.5), (0, -0.285, 0.585)]             # the line the mane is hung round


def add_body(k):
    k.add("trunk", loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in (
        (-0.225, 0.39, 0.05, 0.07, 0.07), (-0.185, 0.378, 0.09, 0.118, 0.1), (-0.115, 0.366, 0.104, 0.132, 0.106), (-0.02, 0.36, 0.09, 0.108, 0.098),
        (0.08, 0.368, 0.082, 0.092, 0.09), (0.155, 0.375, 0.088, 0.094, 0.09), (0.222, 0.384, 0.066, 0.072, 0.066))], (0, 0, 1), sq=2.15, seg=30), GREY, "body")
    k.add("neck", loft([((0, -0.14, 0.46), 0.095, 0.095, 0.09), ((0, -0.22, 0.53), 0.09, 0.085, 0.085), ((-0.004, -0.29, 0.59), 0.085, 0.08, 0.08)], (0, 1, 0)), GREY, "head")
    for s, side, dy in ((1, "R", 0.012), (-1, "L", -0.055)):
        limb(k, f"fore{side}", s, [((0.06, -0.135, 0.405), 0.05, 0.075, 0.08), ((0.083, -0.137, 0.325), 0.056, 0.066, 0.068), ((0.093, -0.115 + dy * 0.4, 0.245), 0.047, 0.05, 0.054),
                                   ((0.096, -0.13 + dy * 0.8, 0.165), 0.041, 0.042, 0.042), ((0.097, -0.147 + dy, 0.092), 0.042, 0.042, 0.041), ((0.097, -0.152 + dy, 0.045), 0.044, 0.042, 0.041)], GREY, f"leg{side}")
        foot(k, f"f{side}", (0.099 * s, -0.175 + dy, 0), 0.13, 0.15, 0.066, GREY, INK, f"leg{side}", yaw=6 * s, claws=CLAW)
    for s, side, dy in ((1, "R", 0.04), (-1, "L", -0.03)):
        limb(k, f"hind{side}", s, [((0.054, 0.16, 0.4), 0.054, 0.085, 0.072), ((0.078, 0.152 + dy * 0.2, 0.315), 0.062, 0.088, 0.076), ((0.092, 0.13 + dy * 0.5, 0.236), 0.05, 0.058, 0.062),
                                   ((0.095, 0.175 + dy * 0.85, 0.168), 0.036, 0.036, 0.042), ((0.095, 0.21 + dy, 0.12), 0.0345, 0.035, 0.041), ((0.095, 0.196 + dy, 0.055), 0.039, 0.037, 0.037)], GREY, f"hind{side}")
        foot(k, f"h{side}", (0.097 * s, 0.17 + dy, 0), 0.122, 0.14, 0.062, GREY, INK, f"hind{side}", yaw=5 * s, claws=CLAW)
    # the mass under the mane
    k.add("mane", ell((0, -0.2, 0.545), (0.13, 0.13, 0.135), rot=(-25, 0, 0)), MANE, "body")
    k.add("manesh", ell((0.07, -0.13, 0.455), (0.078, 0.115, 0.115)), MANE, "body", mirror=True)
    k.add("ruffle", ell((0, -0.225, 0.43), (0.1, 0.08, 0.13)), MANE, "body")
    k.add("withers", ell((0, -0.04, 0.47), (0.095, 0.13, 0.06), rot=(-12, 0, 0)), MANE, "body")
    lu.brush(k, "tail", TAIL, TAILR, VIOLET)


def head_frame(k):
    return lu.Frame(k, (-0.014, -0.34, 0.618), 0.111, yaw=-22, pitch=-8, roll=-3)


# the lips' edge, from the corner of the mouth to the front, and the teeth along it
LIP = [(0.47, -0.66, -0.44), (0.45, -0.95, -0.37), (0.36, -1.28, -0.37), (0.2, -1.52, -0.4)]


def add_head(k, F):
    F.add("skull", ell((0, 0, 0), (1.0, 0.98, 0.9)), GREY)
    F.add("cheek", ell((0.54, -0.2, -0.36), (0.5, 0.62, 0.52)), GREY, both=True)
    F.add("brow", ell((0.4, -0.74, 0.36), (0.36, 0.2, 0.13), rot=(0, -24, 14)), GREY, both=True)
    F.add("muzzle", loft([((0, -0.35, 0.06), 0.66, 0.42, 0.48), ((0, -0.8, -0.02), 0.5, 0.32, 0.36), ((0, -1.2, -0.12), 0.4, 0.24, 0.27), ((0, -1.52, -0.17), 0.32, 0.19, 0.2)], (0, 0, 1), sq=2.3), PALE)
    F.add("lip", ell((0.17, -1.42, -0.24), (0.2, 0.26, 0.15)), PALE, both=True)
    F.add("jaw", loft([((0, -0.4, -0.66), 0.5, 0.26, 0.24), ((0, -0.85, -0.78), 0.4, 0.19, 0.17), ((0, -1.2, -0.8), 0.33, 0.15, 0.13), ((0, -1.42, -0.78), 0.26, 0.12, 0.1)], (0, 0, 1)), PALE)
    F.add("gum", loft([((0, -0.55, -0.52), 0.4, 0.16, 0.16), ((0, -1.0, -0.54), 0.34, 0.16, 0.16), ((0, -1.4, -0.54), 0.22, 0.14, 0.14)], (0, 0, 1)), GUM)
    F.add("nose", outward(ell((0, -1.68, 0.0), (0.25, 0.15, 0.17), sub=3, deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    # teeth: a row above and one below that shut into it, a fang at each side of the front
    U = spline(LIP, n=41)
    for i, (t, L) in enumerate(((0.12, 0.13), (0.3, 0.16), (0.48, 0.17), (0.66, 0.17))):
        p = U[int(t * 40)]; F.add(f"tooth{i}", spike(p + (-0.04, 0, 0.05), (0.02, 0, -1), L + 0.06, 0.075, 0.05, side=(0, 1, 0)), TOOTH, both=True, fuse=False, surface="shell")
    F.add("fang", spike(U[33] + (-0.03, 0, 0.06), (0.03, -0.05, -1), 0.34, 0.085, 0.07, side=(0, 1, 0)), TOOTH, both=True, fuse=False, surface="shell")
    F.add("toothf", spike((0.08, -1.6, -0.34), (0, -0.05, -1), 0.17, 0.06, 0.05), TOOTH, both=True, fuse=False, surface="shell")
    for i, (t, L) in enumerate(((0.22, 0.12), (0.4, 0.14), (0.57, 0.14), (0.72, 0.18), (0.9, 0.13))):
        p = U[int(t * 40)]; F.add(f"toothlow{i}", spike((p[0] * 0.86, p[1] + 0.04, -0.68), (0.03, 0, 1), L + 0.04, 0.07, 0.05, side=(0, 1, 0)), TOOTH, both=True, fuse=False, surface="shell")
    # tall ears, a little back
    for s, side in ((1, "R"), (-1, "L")):
        lu.ear(k, F, f"ear{side}", f"ear{side}", s, (0.52, 0.2, 0.6), (0.34, 0.22, 1), 1.55, 0.44, (GREY, DARK, GREY2, (PALE, PALE2)), tip=0.7, cup=0.36, face=(0.55 if s > 0 else -0.2, -1.0, 0.0))


def skin(F):
    def colour(P, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; q = F.back(P); a = np.abs(q[:, 0])
        hd = inside(np.linalg.norm(q * (1, 0.62, 0.85), axis=1) - 1.3, 0.05) * (q[:, 1] < 0.55)
        # the back dark from the mane to the tail, the belly in shade
        line = np.interp(y, [-0.05, 0.05, 0.14, 0.22, 0.26], [0.4, 0.42, 0.43, 0.425, 0.4])
        C = mix(C, DARK, smoothstep(0.012, 0.02, z - line) * (y > -0.05) * (y < 0.27))
        C = mix(C, GREY2, smoothstep(0.31, 0.26, z) * (z > 0.225) * (y > -0.2) * (y < 0.22) * smoothstep(0.09, 0.05, x))
        # the face: pale lips and cheeks under a grey bridge, short pale brows, the crown's dark coming to a point between them
        top = np.interp(-q[:, 1], [0.0, 0.5, 0.9, 1.3, 1.7], [-0.25, -0.12, -0.06, -0.06, 0.02])
        low = smoothstep(0.03, -0.03, q[:, 2] - top - 0.05 * tri(q[:, 1] * 2.4) * (q[:, 1] > -0.7))
        C = mix(C, GREY, (1 - low) * hd * (q[:, 1] < 0.4))
        C = mix(C, PALE, low * hd * smoothstep(0.1, 0.0, q[:, 1] + 0.12 - 0.12 * tri(q[:, 2] * 1.9)) * (q[:, 2] > -1.3) * smoothstep(0.0, 0.05, np.linalg.norm((q - (0, -1.0, -0.54)) / (0.37, 0.62, 0.15), axis=1) - 1))
        u = (a - 0.44) * 0.94 + (q[:, 2] - 0.42) * 0.34; v = -(a - 0.44) * 0.34 + (q[:, 2] - 0.42) * 0.94
        C = mix(C, PALE, smoothstep(1.12, 0.9, np.hypot(u / 0.25, v / 0.075)) * (q[:, 1] < -0.4) * hd)
        C = mix(C, MANE, smoothstep(0.25, 0.32, q[:, 1]) * hd)
        C = mix(C, BRONZE2, (z > 0.105) * (z < 0.232) * (y < -0.03) * (x > 0.04) * (1 - hd))
        C = mix(C, MANE, smoothstep(0.03, -0.03, a - np.interp(q[:, 2], [0.42, 0.7, 0.95], [0.0, 0.2, 0.42])) * (q[:, 2] > 0.4) * (q[:, 1] < 0.6) * hd)
        # the dark inside of the lips
        g = np.linalg.norm((q - (0, -1.0, -0.54)) / (0.36, 0.6, 0.13), axis=1) - 1
        return mix(C, GUM, smoothstep(0.05, -0.02, g) * hd)
    return colour


def add_fur(k, F):
    fur = Fur(k, VOXEL, SMOOTH, 11); g = F.g
    # over the loins, behind the thighs, the elbows and the hocks, along the belly
    fur.tiers("cape", [(0.06, -0.02, 0.44), (0.065, 0.08, 0.446), (0.066, 0.15, 0.45), (0.05, 0.215, 0.44)], [(0.1, 1, -0.7), (0.1, 1, -0.6), (0, 1, -0.6)], 6, [0.07, 0.062, 0.06], 0.026, DARK, "body", flick=0.1)
    fur.row("ridge", [(0, 0.04, 0.462), (0, 0.12, 0.462), (0, 0.2, 0.45)], 4, (0, 1, 0.0), 0.085, 0.02, (DARK, MANE2), "body", flick=0.07, wild=0.08)
    for s, side, dy, hy in ((1, "R", 0.005, 0.02), (-1, "L", -0.02, -0.012)):
        fur.tier(f"elbow{side}", [(0.056 * s, -0.065 + dy, 0.275), (0.092 * s, -0.05 + dy, 0.285), (0.128 * s, -0.085 + dy, 0.275)], (0.0, 0.35, -1), 4, 0.055, 0.02, GREY, f"leg{side}", flick=0.25)
        for j, (x, yy, z) in enumerate(((0.086, 0.225, 0.31), (0.104, 0.205, 0.275), (0.07, 0.21, 0.265))):
            fur.lay(f"breech{side}{j}", (x * s, yy + hy * 0.5, z), (0.0, 0.55, -1), 0.07, 0.018, GREY, f"hind{side}", flick=0.24, free=0.5, sink=0.8, lift=0.0)
    fur.tiers("belly", [(0.066, -0.04, 0.268), (0.062, 0.04, 0.282), (0.056, 0.1, 0.292)], (0, 0.7, -1), 5, 0.04, 0.016, GREY2, "body", flick=0.06)
    # the bracers: three wraps of bronze fur, each ragged at its lower edge, streaked lighter
    for s, side, dy in ((1, "R", 0.012), (-1, "L", -0.055)):
        for j, (z, r, c, n) in enumerate(((0.13, 0.046, BRONZE2, 8), (0.152, 0.0465, BRONZE, 8), (0.172, 0.0465, BRONZE3, 8), (0.192, 0.048, BRONZE, 9), (0.212, 0.049, BRONZE3, 9), (0.232, 0.05, BRONZE, 9))):
            m = np.array([0.0965 * s, -0.138 + dy * (0.92 if z < 0.15 else 0.8 if z < 0.18 else 0.6) + 0.1 * max(0.0, z - 0.16), z]); th = np.linspace(0.5, 0.5 + 2 * math.pi, 17) * s
            line = [m + np.array([math.sin(t) * r, math.cos(t) * r, 0.016 * math.sin(t + j * 1.3)]) for t in th]
            fur.tier(f"cuff{side}{j}", line, (0, 0, -1), n, 0.026, 0.036, c, f"leg{side}", lift=0.007 + 0.0012 * j, flick=0.16, ridge=0.16, thick=0.006, lean=0.18)

    # the mane: falls of thick points hung round the neck's line, from the withers forward, each over the one behind it
    A = spline(AXIS, n=41); T = np.gradient(A, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for j, (t, span, n, L, c, bone) in enumerate(((0.1, 92, 8, 0.12, MANE2, "body"), (0.22, 112, 10, 0.13, MANE, "body"), (0.34, 126, 11, 0.135, MANE2, "body"), (0.46, 138, 12, 0.135, MANE, "body"), (0.58, 146, 12, 0.13, MANE2, "body"),
                                                  (0.7, 150, 12, 0.13, MANE, "body"), (0.82, 150, 12, 0.125, MANE2, "body"), (0.94, 144, 11, 0.12, MANE, "head"))):
        i = int(t * 40); up = np.cross(T[i], (1.0, 0, 0)); line, ways = [], []
        for q in np.radians(np.linspace(-span, span, 25)):
            d = math.sin(q) * np.array([1.0, 0, 0]) + math.cos(q) * up; h = fur.tree.ray_cast(Vector(A[i] + d * 0.3), Vector(-d))[0]
            line.append(np.array(h) if h is not None and np.linalg.norm(np.array(h) - A[i]) < 0.24 else A[i] + d * 0.14)
            ways.append(unit(*(-T[i] * (0.6 + 0.4 * math.cos(q)) + np.array([0, 0, -1.0]) * (1 - math.cos(q)) * 0.62 + d * 0.06)))
        fur.tier(f"mane{j}", line, ways, n, L, L * 0.2, c, bone, lift=0.01, ridge=0.42, flick=0.34, wild=0.3, thick=0.007, m=7, sharp=1.15, sway=0.2)
    # and down the breast between them
    front = lambda z, w: [fur.tree.ray_cast(Vector((x, -0.6, z + 1.5 * x * x)), Vector((0, 1, 0)))[0] for x in np.linspace(-w, w, 9)]
    fan = [(-0.3, 0.05, -1), (0, 0, -1), (0.3, 0.05, -1)]
    for j, (z, w, n, L, c) in enumerate(((0.36, 0.075, 6, 0.09, MANE2), (0.41, 0.09, 7, 0.1, MANE), (0.46, 0.085, 6, 0.1, MANE2))):
        fur.tier(f"maneb{j}", front(z, w), fan, n, L, 0.022, c, "body", lift=0.01, ridge=0.42, flick=0.24, wild=0.3, thick=0.007, sharp=1.15)
    # the neck's crest, whose points stand clear of the outline
    fur.row("manetop", [A[38] + (0, 0.03, 0.12), A[30] + (0, 0.05, 0.13), A[20] + (0, 0.05, 0.12), A[8] + (0, 0, 0.09)], 10, (0, 1, 0.0), [0.14, 0.16, 0.15, 0.12], 0.03, (MANE, MANE2), "body", flick=0.24, wild=0.18, free=0.42)
    # the crown, and the locks that lift off the nape
    for i, ((x, y, z), P, w, c) in enumerate((((0, -0.62, 0.68), ((0.0, -0.3, 0.98), (0.02, 0.1, 1.2), (0.0, 0.62, 1.3)), 0.2, MANE), ((0.26, -0.4, 0.74), ((0.28, -0.1, 1.0), (0.32, 0.3, 1.14), (0.36, 0.8, 1.14)), 0.2, MANE2), ((-0.26, -0.4, 0.74), ((-0.28, -0.1, 1.0), (-0.32, 0.3, 1.14), (-0.36, 0.8, 1.14)), 0.2, MANE2),
                                              ((0.08, -0.1, 0.84), ((0.1, 0.3, 1.08), (0.14, 0.75, 1.12), (0.16, 1.3, 1.0)), 0.24, MANE), ((-0.12, 0.05, 0.82), ((-0.14, 0.45, 1.0), (-0.16, 0.9, 0.98), (-0.2, 1.42, 0.78)), 0.24, MANE))):
        F.add(f"manecrown{i}", lick([(x, y, z), *P], [w * 0.7, w, w * 0.72, 0.01], (0, -0.35, 0.94), 0.42), c, fuse=False)
    # cheeks, pale over grey, and the bib under the chin
    at = lambda L, m: [F.at(np.array(p) * m) for p in L]
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        fur.tier(f"ruff{side}", at([(0.86, 0.1, 0.3), (1.0, 0.12, -0.1), (0.98, 0.08, -0.5), (0.68, 0.0, -0.86), (0.3, -0.1, -0.98)], m), F.way(np.array((0.35, 1, -0.6)) * m), 6, 0.5 * g, 0.18 * g, GREY, "head", flick=0.22, thick=0.006)
        fur.tier(f"cheekfur{side}", at([(0.86, -0.42, -0.12), (0.99, -0.32, -0.38), (0.86, -0.3, -0.72), (0.5, -0.36, -0.94), (0.1, -0.45, -0.96)], m), F.way(np.array((0.3, 1, -0.5)) * m), 6, 0.46 * g, 0.16 * g, PALE, "head", flick=0.2, thick=0.006)
    for j, (z, w, n, L) in enumerate(((0.45, 0.044, 3, 0.085), (0.48, 0.058, 4, 0.08))):
        fur.tier(f"bib{j}", [np.array(p) - (0.008, 0.014, 0) for p in front(z, w)], [(-0.15, -0.05, -1), (0, -0.05, -1), (0.15, -0.05, -1)], n, L, 0.03, PALE if j else PALE2, "body", lift=0.03, flick=0.12, thick=0.007, sharp=0.85, ridge=0.16)
    for i, (x, dx) in enumerate(((0.0, 0.0), (0.42, 0.25), (-0.42, -0.25))):                                                    # the crown runs back into the mane
        F.add(f"manecrownb{i}", lick([(x, 0.2, 0.78 - abs(x) * 0.3), (x + dx * 0.4, 0.62, 0.84 - abs(x) * 0.4), (x + dx, 1.05, 0.7 - abs(x) * 0.5), (x + dx * 1.4, 1.5, 0.35 - abs(x) * 0.5)], [0.2, 0.3, 0.22, 0.01], (0, 0.3, 0.95), 0.42), MANE2 if i else MANE, fuse=False)
    lu.brush_fur(fur, "tuft", TAIL, TAILR, ((0.06, -140, 140, 6, 0.08, DARK), (0.2, 100, 260, 5, 0.085, VIOLET), (0.2, -110, 110, 6, 0.09, DARK), (0.34, 70, 290, 7, 0.09, VIOLET), (0.34, -80, 80, 5, 0.09, DARK),
                                           (0.45, -78, 78, 5, 0.085, BAR), (0.48, 70, 290, 7, 0.09, VIOLET), (0.55, -84, 84, 5, 0.09, DARK), (0.62, 75, 285, 7, 0.088, VIOLET), (0.67, -82, 82, 5, 0.08, BAR), (0.76, 0, 360, 8, 0.085, DARK)),
                 end=(7, 0.1, 0.02, (DARK, MANE2)), spread=0.2, flick=0.16)
    return fur


EYE = lu.f_.smooth([(-1.12, -0.74), (-0.6, -0.12), (0.0, 0.26), (0.55, 0.52), (1.1, 0.62, 1), (0.98, 0.06), (0.58, -0.46), (0.0, -0.76), (-0.6, -0.9)])


def lupodac(src, out_path):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    add_head(k, F)
    add_fur(k, F)
    lu.build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.045)
    lu.eyes(k, F, (0.5, -0.88, 0.15), (0.62, -0.78, 0.12), (0.27, 0.2), EYE, lu.iris(AMBER2, AMBER, lu.PUPIL, at=(-0.08, -0.18), size=(0.27, 0.42), glint=(-0.26, 0.02, 0.13)), GREY, INK, rim=INK, up=(0, 0, 1), line=0.15, rimwide=1.24)
    k.export(out_path)


if __name__ == "__main__":
    lupodac(*args())
