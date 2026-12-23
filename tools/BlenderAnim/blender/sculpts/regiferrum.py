# Regiferrum (No. 2379 of our own, grown from Registeel) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regiferrum.py -- <the export's Regiferrum.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2379-Regiferrum.jpg): Registeel gone from a pale ball to a walking
# strongroom of dark iron: a barrel of riveted plates with a vault's round door on its chest (a rim of bolts, a wheel of
# three spokes, a heavy hinge on two pins), a low dome of a head with a round plate where Registeel's red dots have become a
# ring of eight lit bolts, great layered shoulders behind upright collars, forearms like boilers with a flange at either
# end, fists with a slab over the back of the hand, a six-sided plate at each knee and boots with treads.
# Every plate is a loose smooth or bevelled piece in three tones of iron over a dark fused frame; the lit bolts are
# regimonolith.py's lamps (through sibling).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, loop, torus, outward, srgb, smoothstep, unit, axes, spline, sibling, args

m = sibling("regimonolith")
normals = sibling("atlascross").normals
block = m.block

IRON = ("#363D45", "#6A757F", "#1C2025")               # main, the light on it, its shade
PLATE = ("#434B54", "#7E8A94", "#24292E")
BLACK = ("#282D33", "#4C555D", "#15181B")
CORE, SEAM, BOLT = "#17191D", "#101215", "#75818B"
RED, HEART, DIM, HOT = "#FF4A44", "#FFC9BE", "#4E2226", "#FF2418"
FACE_C, FACE_N = np.array([0, -0.119, 0.659]), unit(0, -0.97, 0.24)
FACE_R, RING_R, DOT = 0.069, 0.0475, 0.0132
DOOR, DOOR_N = np.array([0.012, -0.146, 0.452]), unit(0.04, -1, 0.0)


class Vault(m.Golem):
    def iron(self, name, shape, tones, bone, mirror=False, surface="metal"):
        """A plate of iron, the sky's light running over what looks up and forward and the shade under it."""
        V, F = outward(shape); n = normals(V, F)
        l = n @ unit(0.2, -0.5, 0.84); a = smoothstep(0.5, 0.92, l)[:, None]; d = (1 - smoothstep(-0.75, 0.0, l))[:, None]
        streak = (np.exp(-((n @ unit(0.55, -0.8, 0.1) - 0.97) / 0.02) ** 2) * 0.35)[:, None]          # one upright glint
        c = srgb(tones[0]) * (1 - a) + srgb(tones[1]) * a; c = c * (1 - streak) + srgb(tones[1]) * streak
        self.add(name, (V, F), None, bone, tint=c * (1 - d) + srgb(tones[2]) * d, fuse=False, mirror=mirror, surface=surface)

    def rivets(self, name, places, bone, r=0.0062, mirror=False):
        """Round heads at places [(point, outward)...], one piece."""
        V, F = [], []
        for p, n in places:
            v, f = lathe(p, n, [(0, -0.003), (r, -0.003), (r * 0.9, r * 0.35), (r * 0.5, r * 0.7), (0, r * 0.78)], seg=8)
            F += [[i + len(V) for i in q] for q in f]; V += v.tolist()
        self.add(name, (np.array(V), F), BOLT, bone, fuse=False, mirror=mirror, surface="metal")


def around(tree, a, z, y0=0.0):
    """The barrel's side a degrees round from the front toward +X at a height: the place and its outward normal."""
    d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); o = np.array([0, y0, z])
    h = tree.ray_cast(Vector(o + d * 0.6), Vector(-d))
    return np.array(h[0]), np.array(h[1])


def seam(b, tree, name, A, bone="body", rivets=0, gap=0.013):
    """A joint between two plates: a dark line through places (degrees, height), a row of rivets on either side of it."""
    P = spline([(a, z * 400, 0) for a, z in A], n=max(int(len(A) * 6), 10)); L = [around(tree, a, z / 400) for a, z, _ in P]
    b.add(name, outward(tube([p + n * 0.0002 for p, n in L], 0.0028 * np.ones(len(L)), seg=6, per=1)), SEAM, bone, fuse=False)
    if rivets:
        R = []
        for i in np.linspace(0.06, 0.94, rivets):
            j = int(i * (len(L) - 1)); p, n = L[j]; t = L[min(j + 1, len(L) - 1)][0] - L[max(j - 1, 0)][0]; s = unit(*np.cross(n, t))
            for sg in (1, -1):
                h = tree.ray_cast(Vector(p + s * gap * sg + n * 0.1), Vector(-n))
                if h[0] is not None:
                    R.append((np.array(h[0]), np.array(h[1])))
        b.rivets(name + "r", R, bone, r=0.0052)


def squashed(shape, c, f):
    V, F = shape
    return (np.asarray(V) - c) * f + c, F


def add_core(b):
    b.add("trunk", ell((0, 0, 0.47), (0.13, 0.11, 0.14)), CORE, "body")
    b.add("waist", ell((0, 0, 0.3), (0.1, 0.075, 0.06)), CORE, "body")
    for s, q in ((1, "R"), (-1, "L")):
        b.add(f"arm{q}", tube([(0.17 * s, 0, 0.57), (0.246 * s, 0, 0.53), (0.275 * s, 0.0, 0.44), (0.3 * s, -0.02, 0.33), (0.315 * s, -0.04, 0.2)], [0.045, 0.04, 0.034, 0.04, 0.044]), CORE, f"arm{q}")
        b.add(f"leg{q}", tube([(0.088 * s, 0, 0.26), (0.115 * s, -0.006, 0.175), (0.125 * s, 0.0, 0.05)], [0.046, 0.034, 0.036]), CORE, f"leg{q}")


def add_barrel(b):
    P = [(0, 0.318), (0.138, 0.318), (0.146, 0.33), (0.168, 0.385), (0.181, 0.45), (0.184, 0.51), (0.174, 0.565), (0.15, 0.605), (0.115, 0.632), (0, 0.642)]
    P = [P[0]] + [tuple(q[:2]) for q in spline([(r, z, 0) for r, z in P[1:-1]], per=3)] + [P[-1]]
    V, F = squashed(lathe((0, 0, 0), (0, 0, 1), P, seg=56), np.zeros(3), (1, 0.8, 1))
    b.iron("barrel", (V, F), IRON, "body"); tree = BVHTree.FromPolygons(V.tolist(), F)
    b.iron("belt", squashed(lathe((0, 0, 0), (0, 0, 1), [(0, 0.302), (0.142, 0.302), (0.15, 0.308), (0.15, 0.332), (0.142, 0.338), (0, 0.338)], seg=56), np.zeros(3), (1, 0.8, 1)), PLATE, "body")
    b.rivets("beltr", [(np.array([0.149 * math.sin(a), -0.149 * 0.8 * math.cos(a), 0.32]), unit(math.sin(a) * 0.8, -math.cos(a), 0)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], "body")
    for s, q in ((1, "R"), (-1, "L")):
        seam(b, tree, f"brow{q}", [(30 * s, 0.61), (44 * s, 0.57), (52 * s, 0.53)], rivets=3)
        seam(b, tree, f"flank{q}", [(52 * s, 0.53), (62 * s, 0.45), (58 * s, 0.35)], rivets=4)
        seam(b, tree, f"hem{q}", [(20 * s, 0.362), (13 * s, 0.342)])
    seam(b, tree, "throat", [(0, 0.605), (0.01, 0.575)])
    seam(b, tree, "spine", [(180, 0.62), (181, 0.55), (180, 0.47)], rivets=5)
    seam(b, tree, "loin", [(122, 0.47), (180, 0.47), (238, 0.47)], rivets=7)
    seam(b, tree, "tail", [(198, 0.47), (197, 0.4), (196, 0.345)], rivets=3)
    return tree


def add_head(b):
    # a low dome on a riveted collar, a plate let into its front
    b.iron("collar", squashed(lathe((0, 0, 0), (0, 0, 1), [(0, 0.598), (0.142, 0.598), (0.15, 0.606), (0.145, 0.622), (0.118, 0.634), (0, 0.634)], seg=48), np.array([0, -0.012, 0]), (1, 0.86, 1)), PLATE, "body")
    b.rivets("collarr", [(np.array([0.139 * math.sin(a), -0.0017 - 0.139 * 0.86 * math.cos(a), 0.623]), unit(math.sin(a) * 0.4, -math.cos(a) * 0.4, 1)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], "body")
    b.iron("dome", ell((0, -0.008, 0.633), (0.118, 0.107, 0.102)), IRON, "body")
    b.iron("cheek", torus(FACE_C + FACE_N * -0.004, FACE_N, FACE_R + 0.004, 0.0105, seg=40, rseg=10), PLATE, "body")
    b.iron("face", lathe(FACE_C, FACE_N, [(0, -0.06), (FACE_R, -0.06), (FACE_R, -0.001), (0, -0.0005)], seg=36), BLACK, "body")
    V, F = ell((0, -0.008, 0.633), (0.118, 0.107, 0.102)); tree = BVHTree.FromPolygons(V.tolist(), F)
    for s, q in ((1, "R"), (-1, "L")):
        P = [np.array(tree.ray_cast(Vector((x * s, y, 1.0)), Vector((0, 0, -1)))[0]) for x, y in ((0.03, -0.045), (0.05, 0.0), (0.046, 0.05), (0.03, 0.08))]
        b.add(f"part{q}", outward(tube(P, [0.0028] * 4, seg=6, per=4)), SEAM, "body", fuse=False)


def add_door(b):
    c, n = DOOR, DOOR_N; e, up = -axes(n)[0], np.array([0, 0, 1.0])
    e = unit(*np.cross(up, n)); at = lambda x, z, o: c + e * x + up * z + n * o
    if e[0] < 0:
        e = -e
    b.iron("jamb", lathe(c, n, [(0, -0.05), (0.127, -0.05), (0.127, 0.008), (0.12, 0.016), (0.1, 0.016), (0.1, 0.008), (0, 0.008)], seg=48), IRON, "body")
    b.add("gap", torus(at(0, 0, 0.0165), n, 0.1005, 0.0032, seg=44, rseg=6), SEAM, "body", fuse=False)
    b.iron("door", lathe(c, n, [(0, 0), (0.097, 0), (0.097, 0.024), (0.09, 0.031), (0.064, 0.032), (0.06, 0.027), (0, 0.027)], seg=48), PLATE, "body")
    b.rivets("jambr", [(at(0.111 * math.cos(a), 0.111 * math.sin(a), 0.016), n) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False) + 0.2], "body", r=0.0066)
    b.rivets("doorr", [(at(0.079 * math.cos(a), 0.079 * math.sin(a), 0.031), n) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False) + 0.39], "body", r=0.0066)
    # the wheel: a rim on three spokes about a hub, standing off a dark well
    b.add("well", lathe(at(0, 0, 0), n, [(0, 0.02), (0.052, 0.02), (0.052, 0.0285), (0, 0.0285)], seg=32), "#1C2025", "body", fuse=False, surface="metal")
    b.iron("wheel", torus(at(0, 0, 0.052), n, 0.043, 0.0088, seg=36, rseg=10), ("#5A656F", "#A3B0B9", "#2C3238"), "body")
    for i, a in enumerate((90, 210, 330)):
        a = math.radians(a)
        b.iron(f"spoke{i}", tube([at(0, 0, 0.05), at(0.042 * math.cos(a), 0.042 * math.sin(a), 0.052)], [0.008, 0.007], seg=8, per=2), ("#5A656F", "#A3B0B9", "#2C3238"), "body")
    b.iron("hub", lathe(at(0, 0, 0), n, [(0, 0.02), (0.0165, 0.02), (0.0165, 0.057), (0.011, 0.064), (0, 0.066)], seg=18), ("#5A656F", "#A3B0B9", "#2C3238"), "body")
    # the hinge on the +X side: a strap with two arms, each to a pin of its own
    def bar(name, x0, x1, z0, z1, o0, o1, tones=PLATE):
        P = [at(x, z, o) for x in (x0, x1) for z in (z0, z1) for o in (o0,)] + [at(x + (0.004 if x == x0 else -0.004), z + (0.004 if z == z0 else -0.004), o1) for x in (x0, x1) for z in (z0, z1)]
        V, F = hull(P); b.stone(name, (V, F), (tones[1], tones[0], tones[2]), "body", 3, wild=0, at=(0.6, -0.3), surface="metal")
    bar("strap", 0.07, 0.094, -0.066, 0.066, 0.02, 0.043)
    for i, s in enumerate((1, -1)):
        bar(f"arm_{i}", 0.056, 0.142, 0.047 * s - 0.0125, 0.047 * s + 0.0125, 0.012, 0.047)
        b.iron(f"pin{i}", lathe(at(0.142, 0.047 * s - 0.03, 0.021), up, [(0, 0), (0.0125, 0), (0.015, 0.004), (0.015, 0.056), (0.0125, 0.06), (0, 0.06)], seg=14), IRON, "body")
        b.add(f"pinline{i}", torus(at(0.142, 0.047 * s, 0.021), up, 0.0148, 0.002, seg=14, rseg=6), SEAM, "body", fuse=False)


def cap(V, floor):
    """The unit ball with everything under a level drawn up on to it: a dome with a flat foot."""
    V = V.copy(); V[:, 2] = np.maximum(V[:, 2], floor)
    return V


def add_arms(b):
    for s, q in ((1, "R"), (-1, "L")):
        arm, X = f"arm{q}", np.array([s, 1, 1.0]); at = lambda x, y, z: np.array([x * s, y, z])
        # an upright collar, then the shoulder's two plates, the lower under the upper
        b.iron(f"ruff{q}", squashed(lathe(at(0.178, 0.0, 0.585), (s, 0, 0.12), [(0, -0.018), (0.092, -0.018), (0.105, -0.008), (0.105, 0.008), (0.094, 0.018), (0, 0.018)], seg=40), at(0.178, 0, 0.585), (1, 0.97, 1.1)), PLATE, "body")
        b.iron(f"pauldron{q}", ell(at(0.224, 0, 0.587), (0.083, 0.098, 0.092), rot=(0, 14 * s, 0), deform=lambda V: cap(V, -0.22)), IRON, "body")
        rim = [at(0.224, 0, 0.587) + m.turned([[0.0845 * math.cos(a), 0.0995 * math.sin(a), -0.02]], (0, 14 * s, 0))[0] for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
        b.iron(f"hem{q}", loop(rim, 0.008, seg=8, per=2), PLATE, "body")
        b.rivets(f"hemr{q}", [(at(0.224, 0, 0.587) + m.turned([[s * 0.083 * math.cos(a), 0.0975 * math.sin(a), 0.006]], (0, 14 * s, 0))[0], unit(s * math.cos(a), math.sin(a), 0.1)) for a in np.linspace(-1.45, 1.25, 7)], "body")
        b.iron(f"lame{q}", ell(at(0.242, 0, 0.548), (0.063, 0.078, 0.066), rot=(0, 14 * s, 0), deform=lambda V: cap(V, -0.45)), BLACK, arm)
        b.iron(f"upper{q}", lathe(at(0.246, 0, 0.55), at(0.274, -0.002, 0.44) - at(0.246, 0, 0.55), [(0, 0), (0.05, 0), (0.049, 0.075), (0.042, 0.088), (0, 0.088)], seg=26), IRON, arm)
        # the elbow: a drum across it and a guard standing up behind
        b.iron(f"drum{q}", lathe(at(0.278, -0.052, 0.445), (0, 1, 0), [(0, 0), (0.02, 0), (0.025, 0.006), (0.025, 0.094), (0.02, 0.1), (0, 0.1)], seg=20), PLATE, arm)
        b.stone(f"guard{q}", block(at(0.336, 0.022, 0.452), (0.021, 0.038, 0.047), rot=(0, 8 * s, 0), seed=7, jit=0.0, cham=0.3, taper=(-0.4, -0.25)), (IRON[1], IRON[0], IRON[2]), arm, 7, wild=0, surface="metal")
        # the forearm: a boiler with a flange at either end
        c, w = at(0.292, -0.004, 0.436), at(0.328, -0.05, 0.236); d = w - c; L = float(np.linalg.norm(d)); d = d / L
        b.iron(f"boiler{q}", lathe(c, d, [(0, 0), (0.0585, 0.004), (0.0585, L - 0.004), (0, L)], seg=36), IRON, arm)
        for i, t in enumerate((0.014, L - 0.022)):
            b.iron(f"flange{i}{q}", lathe(c + d * t, d, [(0, -0.017), (0.064, -0.017), (0.0705, -0.011), (0.0705, 0.011), (0.064, 0.017), (0, 0.017)], seg=36), PLATE, arm)
        e1 = unit(*np.cross(d, (0, -1, 0.2))); e2 = np.cross(e1, d); e2 = e2 if e2[1] < 0 else -e2; e1 = e1 if e1[0] * s > 0 else -e1
        for j, g in enumerate((0.12, 0.62)):
            o = e2 * math.cos(g) + e1 * math.sin(g) * (1 if s > 0 else -1) * s
            if j == 0:
                b.add(f"weld{q}", outward(tube([c + d * 0.034 + o * 0.0586, c + d * (L - 0.042) + o * 0.0586], [0.0028] * 2, seg=6, per=2)), SEAM, arm, fuse=False)
        b.rivets(f"weldr{q}", [(c + d * t + (e2 * math.cos(g) + e1 * math.sin(g)) * 0.0585, e2 * math.cos(g) + e1 * math.sin(g)) for t in np.linspace(0.05, L - 0.06, 4) for g in (0.12 - 0.27, 0.12 + 0.27)], arm)
        # the fist: a slab over the back of the hand, four fingers rolled in under it, the thumb before them
        b.stone(f"slab{q}", block(at(0.352, -0.072, 0.158), (0.03, 0.067, 0.064), rot=(6, -6 * s, 0), seed=3, jit=0.0, cham=0.17), (PLATE[1], IRON[0], IRON[2]), arm, 3, wild=0, at=(0.6, -0.3), surface="metal")
        b.iron(f"palm{q}", ell(at(0.312, -0.066, 0.17), (0.05, 0.066, 0.058), deform=m.boxy(3)), BLACK, arm)
        for i in range(4):
            y = -0.118 + 0.0315 * i
            P = [at(0.343, y, 0.118), at(0.33, y - 0.002, 0.092), at(0.3, y - 0.002, 0.088), at(0.281, y, 0.108), at(0.288, y, 0.132)]
            b.iron(f"finger{i}{q}", tube(P, [0.018, 0.019, 0.0185, 0.018, 0.016], seg=10, per=3), IRON if i % 2 else PLATE, arm)
        b.iron(f"thumb{q}", tube([at(0.318, -0.106, 0.196), at(0.289, -0.126, 0.182), at(0.281, -0.137, 0.153), at(0.291, -0.138, 0.128)], [0.022, 0.0235, 0.021, 0.018], seg=10, per=3), PLATE, arm)


def add_legs(b):
    V, F = ell((0, -0.004, 0.292), (0.1, 0.085, 0.078), deform=lambda V: V * np.stack([1 - 0.3 * np.clip(-V[:, 2], 0, 1), np.ones(len(V)), np.ones(len(V))], 1))
    b.iron("pelvis", (V, F), BLACK, "body"); tree = BVHTree.FromPolygons(np.asarray(V).tolist(), F)
    b.rivets("pelvisr", [around(tree, a, z) for a in (-22, 22) for z in (0.275, 0.25)], "body")
    for s, q in ((1, "R"), (-1, "L")):
        leg = f"leg{q}"; at = lambda x, y, z: np.array([x * s, y, z])
        b.iron(f"thigh{q}", tube([at(0.096, -0.004, 0.272), at(0.114, -0.012, 0.215), at(0.122, -0.012, 0.185)], [0.062, 0.058, 0.046], seg=22, per=4), IRON, leg)
        b.rivets(f"thighr{q}", [(at(0.122 + 0.02 * i, -0.066 + 0.004 * i, 0.262 - 0.008 * i), unit(0.3 * s, -1, 0.1)) for i in (0, 1)], leg)
        b.iron(f"joint{q}", lathe(at(0.07, 0.004, 0.166), (s, 0, 0), [(0, 0), (0.02, 0), (0.024, 0.006), (0.024, 0.1), (0.02, 0.106), (0, 0.106)], seg=18), PLATE, leg)
        # the knee's six-sided plate
        H = [(0.036 * math.cos(a), 0.041 * math.sin(a)) for a in np.radians(np.arange(6) * 60 + 0)]
        n = unit(0.12 * s, -1, 0.14); e = unit(*np.cross((0, 0, 1.0), n)); u = np.cross(n, e); c = at(0.128, -0.075, 0.171)
        b.stone(f"knee{q}", hull([c + e * x + u * z - n * 0.012 for x, z in H] + [c + e * x + u * z + n * 0.002 for x, z in H] + [c + e * x * 0.78 + u * z * 0.78 + n * 0.012 for x, z in H]), (PLATE[1], PLATE[0], PLATE[2]), leg, 5, wild=0, at=(0.55, -0.2), surface="metal")
        b.rivets(f"kneer{q}", [(c + e * x * 0.62 + u * z * 0.62 + n * 0.0115, n) for x, z in H[1::3] + H[2::3]], leg, r=0.0055)
        # the greave, flaring to the ankle, with a hem
        b.iron(f"greave{q}", squashed(lathe(at(0.127, 0.0, 0), (0, 0, 1), [(0, 0.06), (0.061, 0.06), (0.063, 0.068), (0.058, 0.082), (0.056, 0.14), (0.061, 0.147), (0.061, 0.156), (0.05, 0.16), (0, 0.16)], seg=32), at(0.127, 0, 0), (1, 1.02, 1)), IRON, leg)
        b.rivets(f"greaver{q}", [(at(0.127, 0, 0.098) + np.array([0.0565 * math.sin(a), -0.0575 * math.cos(a), 0]), unit(math.sin(a), -math.cos(a), 0)) for a in (-0.75, -0.25, 0.25, 0.75)], leg)
        # the boot: a domed toe on a sole with treads
        b.iron(f"toe{q}", ell(at(0.13, -0.045, 0.034), (0.064, 0.066, 0.05), deform=lambda V: cap(V, -0.3)), PLATE, leg)
        b.iron(f"sole{q}", squashed(lathe(at(0.13, -0.042, 0), (0, 0, 1), [(0, 0.0), (0.066, 0.0), (0.07, 0.005), (0.07, 0.029), (0.066, 0.034), (0, 0.034)], seg=36), at(0.13, -0.042, 0), (1, 1.05, 1)), BLACK, leg)
        for i, a in enumerate(np.linspace(-1.75, 1.75, 8)):
            o = np.array([math.sin(a), -1.05 * math.cos(a), 0]); t = unit(math.cos(a), math.sin(a), 0); p = at(0.13, -0.042, 0.0125) + o * 0.067
            b.stone(f"tread{i}{q}", hull([p + t * w * 0.0135 + o * g + np.array([0, 0, z]) for w in (1, -1) for g in (-0.01, 0.0085) for z in (-0.0125, 0.01)]), (PLATE[1], IRON[0], IRON[2]), leg, 9, wild=0, surface="metal")
        b.stone(f"heel{q}", block(at(0.128, 0.05, 0.026), (0.052, 0.034, 0.026), seed=4, jit=0, cham=0.16), (IRON[1], IRON[0], IRON[2]), leg, 4, wild=0, surface="metal")


def regiferrum(src, out):
    k = Kit(src, coat="metal"); b = Vault(k)
    add_core(b)
    add_barrel(b); add_head(b); add_door(b); add_arms(b); add_legs(b)
    e = unit(*np.cross((0, 0, 1.0), FACE_N)); u = np.cross(FACE_N, e)
    spots = [(FACE_C + (e * math.cos(a) + u * math.sin(a)) * RING_R, FACE_N, 1.0) for a in np.radians(np.arange(8) * 45 + 90)]
    for i, (p, n, q) in enumerate(spots):
        b.add(f"socket{i}", lathe(p, n, [(0, -0.004), (DOT * 1.3, -0.004), (DOT * 1.24, 0.003), (0, 0.003)], seg=16), "#2A1416", "body", fuse=False)
    b.build(voxel=0.0085, band=0.004, wband=0.025)
    spots = [(p + n * 0.003, n, q) for p, n, q in spots]
    k.eye_states(lambda state: m.lamps(k, state, spots, DOT, RED, HEART, DIM, HOT, "body", FACE_C[2] + 0.01))
    k.export(out)


if __name__ == "__main__":
    regiferrum(*args())
