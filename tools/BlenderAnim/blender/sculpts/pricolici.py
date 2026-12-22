# Pricolici (Carpathia No. 10235) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/pricolici.py -- <the export's Pricolici.glb> <out.glb>
# Pricolel grown (pricolel.py, whose tones, torn ears, stockings and glowing eyes it keeps), on the four wolves' frame
# (lupling.py). From its picture (docs/art/reference/gemini/carpathia/10235-Pricolici.jpg) and its brief
# (CP-dex-4b-towns-more.md, 235): the werewolf-dog of the tales, up on its hind legs and stooping: its back a hump of
# matted mane as high as its head, the trunk leaning far forward over a narrow waist; a long wolf's snout carried low and
# turned aside, a fang over the lip, eyes like coals under grey brows; one ear torn, the other broken over; long arms that
# hang before it to grey hands with hooked claws; a grey breast; a dog's hind legs, great thighs, hocks and clawed paws,
# one a stride ahead; a heavy brush that hangs behind. The grey mist in the picture is a drawn effect and is left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, inside, smoothstep, tri, unit, spline, outward, sibling, args

lu, pr = sibling("lupling"), sibling("pricolel")
loft, mix, limb, foot, spike, lick, Fur = lu.loft, lu.mix, lu.limb, lu.foot, lu.spike, lu.lick, lu.Fur
COAT, SHADE, SHEEN, SOCK, FACE, BROW, STREAK, LINING, NOSE, INK = pr.COAT, pr.SHADE, pr.SHEEN, pr.SOCK, pr.FACE, pr.BROW, pr.STREAK, pr.LINING, pr.NOSE, pr.INK
CLAW, GUM, TOOTH, EMBER, CORE = "#37322F", "#4A2028", "#EFEBDF", "#FF8A1C", "#FFE26A"

# Skeleton: body (0, 0, 0.78), arms (+-0.18, -0.1, 0.96), head (0, -0.17, 1.08), ears (+-0.06, -0.21, 1.21),
# tail (0, 0.17, 0.66), legs (+-0.12, 0.05, 0.62).
VOXEL, SMOOTH = 0.0128, 3
SPINE = [(0, 0.1, 0.62), (0, 0.045, 0.755), (0, -0.045, 0.9), (0, -0.14, 1.01), (0, -0.26, 1.05)]            # hips, waist, ribs, shoulders, neck
TAIL = [(0, 0.16, 0.66), (0.03, 0.25, 0.625), (0.1, 0.345, 0.54), (0.165, 0.4, 0.42), (0.19, 0.42, 0.3), (0.175, 0.415, 0.19)]
TAILR = [0.055, 0.078, 0.095, 0.092, 0.066, 0.02]
STEP = {"R": 0.07, "L": -0.085}                                   # how far each foot is set from under the hip
REACH = {"R": 0.0, "L": -0.045}


def add_body(k):
    k.add("trunk", loft([(p, w, lo, hi) for p, w, lo, hi in zip(SPINE, (0.122, 0.105, 0.162, 0.176, 0.118), (0.1, 0.088, 0.13, 0.13, 0.105), (0.095, 0.085, 0.13, 0.15, 0.1))], (0, 0.75, 0.66), sq=2.1, seg=30), COAT, "body")
    k.add("hump", ell((0, -0.075, 1.045), (0.165, 0.155, 0.115), rot=(18, 0, 0)), COAT, "body")
    k.add("neck", loft([((0, -0.2, 1.03), 0.115, 0.115, 0.115), ((-0.006, -0.29, 1.045), 0.108, 0.108, 0.108), ((-0.014, -0.35, 1.045), 0.1, 0.105, 0.1)], (0, 0.1, 1)), COAT, "head")
    for s, side in ((1, "R"), (-1, "L")):
        dy = STEP[side]
        limb(k, f"leg{side}", s, [((0.082, 0.07, 0.665), 0.074, 0.1, 0.085), ((0.12, 0.035 + dy * 0.1, 0.56), 0.098, 0.122, 0.105), ((0.145, -0.02 + dy * 0.25, 0.46), 0.084, 0.094, 0.09), ((0.154, -0.045 + dy * 0.45, 0.385), 0.064, 0.066, 0.072),
                                  ((0.158, 0.03 + dy * 0.75, 0.29), 0.049, 0.05, 0.057), ((0.16, 0.092 + dy, 0.2), 0.044, 0.045, 0.054), ((0.161, 0.068 + dy, 0.115), 0.046, 0.045, 0.046), ((0.161, 0.045 + dy, 0.055), 0.053, 0.05, 0.046)], COAT, f"leg{side}")
        foot(k, side, (0.163 * s, 0.0 + dy, 0), 0.175, 0.205, 0.085, SOCK, INK, f"leg{side}", yaw=7 * s, claws=CLAW)
        r = REACH[side]
        limb(k, f"arm{side}", s, [((0.135, -0.125, 1.005), 0.085, 0.095, 0.095), ((0.198, -0.115, 0.915), 0.078, 0.084, 0.082), ((0.232, -0.09, 0.815), 0.06, 0.064, 0.066), ((0.248, -0.08 + r * 0.2, 0.735), 0.05, 0.05, 0.056),
                                  ((0.256, -0.13 + r * 0.6, 0.65), 0.054, 0.053, 0.053), ((0.252, -0.19 + r * 0.85, 0.57), 0.043, 0.042, 0.042), ((0.246, -0.225 + r, 0.505), 0.042, 0.036, 0.038)], COAT, f"arm{side}")
        hand(k, side, s, np.array([0.246 * s, -0.24 + r, 0.455]))
    lu.brush(k, "tail", TAIL, TAILR, COAT)


def hand(k, side, s, c):
    """A long hand hanging from the wrist: the palm, four fingers and a thumb that curl, each with a hooked claw."""
    b = f"arm{side}"
    k.add(f"palm{side}", ell(c, (0.05, 0.036, 0.062), rot=(8, 0, 0)), SOCK, b)
    for i, (x, y, dx, L) in enumerate(((-0.036, -0.014, -0.16, 0.88), (-0.012, -0.022, -0.04, 1.0), (0.014, -0.02, 0.08, 1.0), (0.037, -0.006, 0.24, 0.9), (-0.046, 0.0, -0.75, 0.72))):
        p = c + np.array([x * s, y, -0.034 if i < 4 else 0.004]); d = lambda *v: np.array([v[0] * s, v[1], v[2]])
        q = [p, p + d(dx * 0.045, -0.03, -0.04) * L, p + d(dx * 0.08, -0.042, -0.085) * L, p + d(dx * 0.09, -0.03, -0.122) * L]
        k.add(f"finger{side}{i}", lick(q, [0.019, 0.0185, 0.017, 0.0145], (1, 0, 0), 0.95), SOCK, b, fuse=False)
        k.add(f"nail{side}{i}", lu.claw(q[-1] + (0, 0, 0.004), q[-1] - q[-2] + d(0, 0.0, 0), (0, 1, -0.1), 0.088 * L, 0.0145), CLAW, b, fuse=False, surface="shell")


def head_frame(k):
    return lu.Frame(k, (-0.03, -0.395, 1.055), 0.136, yaw=-30, pitch=-13, roll=-4)


LIP = [(0.46, -0.72, -0.42), (0.42, -1.02, -0.38), (0.34, -1.38, -0.4), (0.2, -1.66, -0.42)]


def add_head(k, F):
    F.add("skull", ell((0, 0, 0), (1.0, 0.98, 0.9)), COAT)
    F.add("cheek", ell((0.5, -0.24, -0.34), (0.48, 0.6, 0.48)), COAT, both=True)
    F.add("brow", ell((0.38, -0.76, 0.34), (0.36, 0.22, 0.15), rot=(0, -24, 14)), COAT, both=True)
    F.add("muzzle", loft([((0, -0.35, 0.03), 0.64, 0.44, 0.45), ((0, -0.85, -0.07), 0.47, 0.32, 0.33), ((0, -1.32, -0.17), 0.37, 0.23, 0.25), ((0, -1.7, -0.22), 0.3, 0.18, 0.19)], (0, 0, 1), sq=2.3), FACE)
    F.add("lip", ell((0.16, -1.6, -0.28), (0.19, 0.26, 0.14)), FACE, both=True)
    F.add("jaw", loft([((0, -0.4, -0.6), 0.46, 0.24, 0.24), ((0, -0.92, -0.68), 0.37, 0.17, 0.15), ((0, -1.36, -0.7), 0.3, 0.14, 0.12), ((0, -1.6, -0.68), 0.23, 0.11, 0.1)], (0, 0, 1)), FACE)
    F.add("gum", loft([((0, -0.62, -0.5), 0.36, 0.13, 0.13), ((0, -1.1, -0.5), 0.31, 0.13, 0.13), ((0, -1.52, -0.51), 0.19, 0.12, 0.12)], (0, 0, 1)), GUM)
    F.add("nose", outward(ell((0, -1.87, -0.07), (0.24, 0.15, 0.17), sub=3, deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    U = spline(LIP, n=41)
    for i, (t, L) in enumerate(((0.16, 0.15), (0.34, 0.17), (0.54, 0.16))):
        F.add(f"tooth{i}", spike(U[int(t * 40)] + (-0.04, 0, 0.05), (0.02, 0, -1), L + 0.05, 0.075, 0.05, side=(0, 1, 0)), TOOTH, both=True, fuse=False, surface="shell")
    F.add("fang", spike(U[33] + (-0.01, 0, 0.05), (0.04, -0.03, -1), 0.36, 0.085, 0.07, side=(0, 1, 0)), TOOTH, both=True, fuse=False, surface="shell")
    F.add("fanglow", spike((0.26, -1.18, -0.68), (0.06, 0, 1), 0.24, 0.07, 0.055, side=(0, 1, 0)), TOOTH, both=True, fuse=False, surface="shell")
    tones = (COAT, SHADE, LINING, None)
    lu.ear(k, F, "earL", "earL", -1, (0.54, 0.16, 0.58), (0.3, 0.26, 1), 1.4, 0.5, tones, tip=0.76, cup=0.36, face=(-0.85, -1, 0), bite=pr.torn(pr.notch(0.4, 0.11, 0.5, 1), pr.notch(0.68, 0.09, 0.45, 1), pr.notch(0.55, 0.08, 0.35, -1)))
    lu.ear(k, F, "earR", "earR", 1, (0.5, 0.1, 0.62), (0.42, 0.12, 1), 1.55, 0.48, tones, tip=0.74, cup=0.36, face=(0.5, -1, 0), bend=(0.36, -0.12, -0.74), crook=0.5, bite=pr.torn(pr.notch(0.5, 0.11, 0.45, 1), pr.notch(0.84, 0.08, 0.6, -1)))


def skin(F):
    def colour(P, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; q = F.back(P); a = np.abs(q[:, 0]); R = P[:, 0] > 0
        hd = inside(np.linalg.norm(q * (1, 0.6, 0.85), axis=1) - 1.35, 0.05) * (q[:, 1] < 0.6)
        C = pr.coat_tone(C, z, 0.35, 1.1)
        step, reach = np.where(R, STEP["R"], STEP["L"]), np.where(R, REACH["R"], REACH["L"])
        # stockings and sleeves
        C = mix(C, SOCK, (x > 0.08) * (z < 0.3) * pr.stocking(P, 0.16, 0.08 + step, 0.19, 0.035))
        t = np.clip((0.735 - z) / 0.23, 0, 1); arm = np.hypot(x - 0.25, y - np.interp(z, (0.505, 0.57, 0.65, 0.735), (-0.225, -0.19, -0.13, -0.08)) - reach * t) < 0.08
        C = mix(C, SOCK, arm * (z > 0.36) * pr.stocking(P, 0.252, -0.17 + reach * 0.8, 0.615, 0.04, n=5, turn=0.2) * (1 - hd))
        # the face: grey snout and jowls, a dark bridge of the brow, shade about the eyes
        top = np.interp(-q[:, 1], [0.0, 0.5, 0.85, 1.0, 1.2], [-0.2, -0.12, 0.0, 0.14, 0.6])
        low = smoothstep(0.03, -0.03, q[:, 2] - top) * smoothstep(0.08, -0.02, q[:, 1] + 0.14 - 0.14 * tri(q[:, 2] * 2.0))
        g = np.linalg.norm((q - (0, -1.1, -0.51)) / (0.33, 0.62, 0.105), axis=1) - 1
        C = mix(mix(C, COAT, (1 - low) * hd), FACE, low * hd * smoothstep(0.0, 0.05, g))
        ring = np.hypot((a - 0.46) / 0.42, (q[:, 2] - 0.12) / 0.26)
        C = mix(C, SHADE, smoothstep(1.15, 0.85, ring) * (q[:, 1] < -0.4) * (q[:, 2] > -0.05) * hd)
        return mix(C, GUM, smoothstep(0.05, -0.02, g) * hd)
    return colour


def add_fur(k, F):
    fur = Fur(k, VOXEL, SMOOTH, 31); g = F.g
    at = lambda L, m=(1, 1, 1): [F.at(np.array(p) * m) for p in L]
    rag = dict(flick=0.3, wild=0.36, sway=0.24, ridge=0.36, sharp=1.12, thick=0.009, lift=0.012)
    # the mane: falls hung round the spine from the loins up to the nape, longest over the shoulders, each over the last
    A = spline(SPINE, n=61); T = np.gradient(A, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for j, (t, span, n, L, c) in enumerate(((0.2, 80, 6, 0.12, SHADE), (0.32, 92, 7, 0.14, COAT), (0.43, 96, 9, 0.165, SHADE), (0.53, 98, 10, 0.18, COAT), (0.62, 100, 11, 0.19, SHADE), (0.71, 104, 11, 0.19, COAT), (0.8, 112, 11, 0.18, SHADE), (0.89, 124, 10, 0.165, COAT), (0.97, 122, 9, 0.15, SHADE))):
        i = int(t * 60); up = unit(*np.cross(T[i], (1.0, 0, 0))); up = up if up[2] > 0 else -up; line, ways = [], []
        for q in np.radians(np.linspace(-span, span, 25)):
            d = math.sin(q) * np.array([1.0, 0, 0]) + math.cos(q) * up; h = fur.tree.ray_cast(Vector(A[i] + d * 0.4), Vector(-d))[0]
            h = np.array(h) if h is not None else A[i] + d * 0.15
            line.append(h if np.linalg.norm(h - A[i]) < 0.21 else A[i] + d * 0.19); ways.append(unit(*(-T[i] * (0.75 + 0.25 * math.cos(q)) + np.array([0, 0, -1.0]) * (1 - math.cos(q)) * 0.4 + np.array([0, 0.25, 0]) + d * 0.05)))
        fur.tier(f"mane{j}", line, ways, n, [L * 0.25, L * 0.8, L, L, L, L, L, L * 0.8, L * 0.25], L * 0.22, c, "body" if j < 8 else "head", **rag)
    for s, side in ((1, "R"), (-1, "L")):                                             # streaks of grey on the shoulders and the hump
        for i, (p, d, L) in enumerate((((0.13, -0.09, 1.17), (0.25, 1, -0.4), 0.17), ((0.06, -0.16, 1.2), (0.1, 1, -0.05), 0.17), ((0.2, -0.08, 1.06), (0.3, 0.9, -0.9), 0.17), ((0.23, -0.16, 0.98), (0.15, 0.6, -1), 0.15), ((0.1, 0.0, 1.13), (0.2, 1, -0.7), 0.16), ((0.17, 0.0, 1.0), (0.2, 0.8, -1), 0.15))):
            fur.lay(f"streak{side}{i}", np.array(p) * (s, 1, 1), np.array(d) * (s, 1, 1), L, 0.031, "#74737A", "body", flick=0.24, lift=1.4, sink=-0.4, free=0.45, shape=(0.2, 0.7, 1.0, 0.6))
    # the neck, round to the head: two falls that lie back from behind the ears over the mane
    for j, (o, n, L, c) in enumerate((((0.05, 0.62), 9, 0.15, COAT), ((0.02, 0.2), 9, 0.14, SHADE))):
        line, ways = [], []
        for q in np.radians(np.linspace(-125, 125, 23)):
            d = F.way((math.sin(q), 0, math.cos(q))); c0 = F.at((0, o[1], -0.05)); h = fur.tree.ray_cast(Vector(c0 + d * 0.35), Vector(-d))[0]
            line.append(np.array(h) if h is not None and np.linalg.norm(np.array(h) - c0) < 0.2 else c0 + d * 0.14); ways.append(unit(*(np.array([0, 1.0, -0.1]) + np.array([0, 0, -1.0]) * (1 - math.cos(q)) * 0.4)))
        fur.tier(f"nape{j}", line, ways, n, L, 0.03, c, "head", **dict(rag, flick=0.24))
    # the loins and the belly's fringe, over the tops of the thighs
    fur.tier("belly", [(-0.1, -0.02, 0.72), (-0.05, -0.045, 0.715), (0, -0.05, 0.71), (0.05, -0.045, 0.715), (0.1, -0.02, 0.72)], (0, -0.1, -1), 6, 0.12, 0.03, SHADE, "body", **dict(rag, flick=0.14))
    # the breast, grey, in points, and the coat's edge down either side of it
    front = lambda z, w: [fur.tree.ray_cast(Vector((x, -0.8, z + 1.0 * x * x)), Vector((0, 1, 0)))[0] for x in np.linspace(-w, w, 9)]
    fan = [(-0.35, 0.3, -1), (0, 0.3, -1), (0.35, 0.3, -1)]
    for j, (z, w, n, L, c) in enumerate(((0.79, 0.07, 5, 0.1, SHADE), (0.84, 0.09, 6, 0.12, STREAK), (0.885, 0.1, 7, 0.13, SOCK), (0.93, 0.1, 6, 0.13, FACE))):
        fur.tier(f"breast{j}", front(z, w), fan, n, L, 0.03, c, "body", **dict(rag, flick=0.16))
    for s, side in ((1, "R"), (-1, "L")):
        dy, r = STEP[side], REACH[side]; m = np.array([s, 1, 1.0])
        # arms: the shoulder's cap, shag down the back of the upper arm and off the elbow
        fur.tier(f"cap{side}", np.array([(0.2, -0.205, 0.97), (0.262, -0.15, 0.965), (0.27, -0.09, 0.96), (0.225, -0.03, 0.96)]) * m, np.array([0.12, 0.25, -1]) * m, 5, 0.13, 0.035, COAT, f"arm{side}", **dict(rag, flick=0.2))
        for j, (px, yy, z, c) in enumerate(((0.225, -0.035, 0.8, SHADE), (0.255, -0.025, 0.775, COAT), (0.24, -0.03, 0.74, SHADE))):
            fur.lay(f"elbow{side}{j}", np.array([px, yy, z]) * m, (0.0, 0.7, -1), 0.09, 0.024, c, f"arm{side}", flick=0.24, free=0.4, sink=0.8, lift=0.0)
        fur.tier(f"sleeve{side}", np.array([(0.215, -0.17 + r * 0.7, 0.675), (0.252, -0.195 + r * 0.7, 0.672), (0.3, -0.16 + r * 0.6, 0.675), (0.3, -0.11 + r * 0.6, 0.68), (0.25, -0.075 + r * 0.6, 0.685)]) * m, (0, -0.35, -1), 5, 0.065, 0.022, COAT, f"arm{side}", **dict(rag, flick=0.06, lift=0.006))
        # legs: two shaggy falls over the thigh, points behind the knee and the hock
        fur.tier(f"haunch{side}", np.array([(0.06, -0.075 + dy * 0.1, 0.585), (0.13, -0.095 + dy * 0.1, 0.575), (0.212, -0.02 + dy * 0.1, 0.59), (0.214, 0.07 + dy * 0.1, 0.59), (0.14, 0.145 + dy * 0.1, 0.57)]) * m, np.array([0.05, 0.15, -1]) * m, 7, 0.12, 0.03, COAT, f"leg{side}", **dict(rag, flick=0.16))
        fur.tier(f"haunchb{side}", np.array([(0.085, -0.1 + dy * 0.25, 0.48), (0.15, -0.13 + dy * 0.25, 0.47), (0.222, -0.06 + dy * 0.25, 0.485), (0.224, 0.02 + dy * 0.25, 0.485), (0.15, 0.085 + dy * 0.25, 0.47)]) * m, np.array([0.03, 0.3, -1]) * m, 7, 0.1, 0.026, SHADE, f"leg{side}", **dict(rag, flick=0.16))
        for j, (px, yy, z, c) in enumerate(((0.15, 0.155 + dy * 0.1, 0.55, COAT), (0.17, 0.135 + dy * 0.15, 0.5, SHADE), (0.13, 0.125 + dy * 0.2, 0.47, COAT), (0.155, 0.14 + dy, 0.24, COAT), (0.17, 0.135 + dy, 0.225, SHADE))):
            fur.lay(f"breech{side}{j}", np.array([px, yy, z]) * m, (0.0, 0.6 if j < 3 else 0.25, -1), 0.11 if j < 3 else 0.07, 0.027 if j < 3 else 0.02, c, f"leg{side}", flick=0.28, free=0.5, sink=0.8, lift=0.0)
        # the head: ruff, jowls, brows
        fur.tier(f"ruff{side}", at([(0.86, 0.1, 0.34), (0.99, 0.12, -0.08), (0.95, 0.08, -0.48), (0.64, 0.0, -0.8), (0.2, -0.1, -0.9)], m), F.way(np.array((0.4, 1, -0.55)) * m), 7, 0.6 * g, 0.18 * g, COAT, "head", **dict(rag, flick=0.24))
        fur.tier(f"jowl{side}", at([(0.82, -0.46, -0.1), (0.95, -0.34, -0.36), (0.8, -0.32, -0.68), (0.36, -0.42, -0.84)], m), F.way(np.array((0.35, 1, -0.6)) * m), 6, 0.5 * g, 0.14 * g, FACE, "head", **dict(rag, flick=0.24))
        for i, (P, w) in enumerate((([(0.15, -0.9, 0.29), (0.28, -0.96, 0.37), (0.46, -0.9, 0.43), (0.66, -0.76, 0.46)], 0.09), ([(0.28, -0.87, 0.38), (0.44, -0.9, 0.45), (0.64, -0.78, 0.49), (0.86, -0.58, 0.48)], 0.09))):
            F.add(f"browfur{side}{i}", lick([np.array(p) * m for p in P], [w * 0.8, w, w * 0.72, 0.008], (0.2 * s, -0.8, 0.5), 0.5), BROW, fuse=False)
    fur.tier("beard", at([(-0.26, -1.0, -0.8), (-0.16, -1.36, -0.8), (0, -1.5, -0.78), (0.16, -1.36, -0.8), (0.26, -1.0, -0.8)]), [tuple(F.way(d)) for d in ((-0.2, 0.3, -1), (0, 0.2, -1), (0.2, 0.3, -1))], 5, 0.3 * g, 0.07 * g, FACE, "head", **dict(rag, flick=0.1))
    for i, ((x, y, z), P, w, c) in enumerate((((0.0, -0.56, 0.68), ((0.0, -0.3, 0.98), (0.02, 0.1, 1.14), (0.0, 0.62, 1.16)), 0.2, COAT), ((0.28, -0.36, 0.74), ((0.3, -0.06, 0.98), (0.32, 0.34, 1.08), (0.34, 0.84, 1.02)), 0.2, SHADE), ((-0.28, -0.36, 0.74), ((-0.3, -0.06, 0.98), (-0.32, 0.34, 1.08), (-0.34, 0.84, 1.02)), 0.2, SHADE), ((0.06, 0.1, 0.84), ((0.08, 0.5, 1.02), (0.1, 0.95, 0.98), (0.1, 1.45, 0.8)), 0.24, COAT))):
        F.add(f"tangle{i}", lick([(x, y, z), *P], [w * 0.7, w, w * 0.72, 0.01], (0, -0.35, 0.94), 0.42), c, fuse=False)
    lu.brush_fur(fur, "tuft", TAIL, TAILR, ((0.05, 0, 360, 8, 0.13, COAT), (0.17, 0, 360, 9, 0.15, SHADE), (0.3, 0, 360, 9, 0.155, COAT), (0.43, 0, 360, 9, 0.16, SHADE), (0.56, 0, 360, 9, 0.15, COAT), (0.69, 0, 360, 8, 0.14, SHADE), (0.81, 0, 360, 7, 0.13, COAT)), end=(8, 0.17, 0.034, (SHADE, COAT)), spread=0.24, flick=0.24)
    return fur


def pricolici(src, out_path):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    add_head(k, F)
    add_fur(k, F)
    lu.build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.008, wband=0.028)
    lu.eyes(k, F, (0.48, -0.87, 0.12), (0.62, -0.78, 0.1), (0.26, 0.2), pr.EYE, pr.glowing(EMBER, CORE), COAT, pr.EYELINE, rim=INK, line=0.17, rimwide=1.24, lift=0.0065, glow=((0.94, EMBER), (0.5, CORE)))
    k.export(out_path)


if __name__ == "__main__":
    pricolici(*args())
