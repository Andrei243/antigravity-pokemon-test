# Regiglacier (No. 2378 of our own, grown from Regice) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regiglacier.py -- <the export's Regiglacier.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2378-Regiglacier.jpg): Regice's prism become a giant: its body is a
# great ball of ice cut in many flat faces, with Regice's yellow dots grown to a ring with one more out at each side; a
# heavy shoulder of ice on either hand from which spires stand, one as tall as the whole figure, one behind it, one out to
# the side; forearms that are bundles of long crystals ending in points above the elbow, hands of cut blocks with their
# fingers let down; faceted legs, a crystal at each knee, and a hem of icicles under the ball behind.
# The stones, their tones and the lit dots are regimonolith.py's Golem (through sibling).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, unit, spread, sibling, args

m = sibling("regimonolith")
crystal = sibling("regice_first").crystal
block, boulder = m.block, m.boulder

ICE = ("#A6E2EC", "#69B8D4", "#3882B0")
CLEAR = ("#C6EEF4", "#7CC8DD", "#4590BB")
TEAL = ("#98DFDC", "#5CBCC6", "#3488A8")
DEEP = ("#7FC6DC", "#4C94BF", "#2B6B9D")
CORE = "#2C6C9E"
YELLOW, HEART, DIM, HOT, RIM = "#FFE24A", "#FFFBD2", "#3A7C9C", "#FFC21E", "#4A93B8"
BALL, BALL_R = np.array([0, -0.008, 0.652]), np.array([0.206, 0.182, 0.2])
RING_C, RING_R, DOT = (0.0, 0.672), 0.08, 0.0185


def add_core(b):
    b.add("trunk", ell((0, 0.0, 0.6), (0.13, 0.11, 0.15)), CORE, "body")
    b.add("waist", ell((0, 0.0, 0.42), (0.11, 0.08, 0.1)), CORE, "body")
    for s, q in ((1, "R"), (-1, "L")):
        b.add(f"arm{q}", tube([(0.2 * s, 0, 0.62), (0.255 * s, 0.0, 0.52), (0.305 * s, -0.025, 0.41), (0.33 * s, -0.05, 0.27)], [0.05, 0.046, 0.05, 0.045]), CORE, f"arm{q}")
        b.add(f"leg{q}", tube([(0.085 * s, 0, 0.33), (0.13 * s, -0.012, 0.21), (0.145 * s, 0.005, 0.07)], [0.055, 0.05, 0.05]), CORE, f"leg{q}")


def spire(b, name, root, tip, r, tones, bone, seed, n=6, waist=0.32, flat=1.0, turn=0.0):
    """A tall crystal: swelling a little above its root, then drawn to one point a hair off its middle."""
    root, tip = np.array(root, float), np.array(tip, float); rs = np.random.RandomState(seed)
    d = tip - root; from_ = m.unit(*d); e1 = unit(*np.cross(from_, (0.25, -0.9, 0.2))); e2 = np.cross(from_, e1); P = [tip]
    for t, w in ((0, 0.84), (waist, 1.0), (0.68, 0.62)):
        for j in range(n):
            a = 2 * math.pi * (j + 0.5 * (t == waist) * 0.4) / n + math.radians(turn)
            P.append(root + d * (t + 0.05 * rs.randn() * (t > 0)) + r * w * (1 + 0.07 * rs.randn()) * (math.cos(a) * e1 + math.sin(a) * e2 * flat))
    b.stone(name, hull(np.array(P), merge=6), tones, bone, seed, at=(0.42, -0.1))


def add_ball(b):
    # the ball: a broad flat front for the ring, big faces round it
    rs = np.random.RandomState(8)
    D = np.array([d for d in spread(46, 0.6) if not (d[1] < -0.72)]); D = D * (1 + 0.035 * rs.randn(len(D), 1))
    P = [BALL + d * BALL_R for d in D]
    for x, z in ((-0.148, 0.655), (-0.128, 0.73), (-0.06, 0.79), (0.035, 0.798), (0.115, 0.752), (0.15, 0.685), (0.118, 0.6), (0.03, 0.55), (-0.075, 0.562)):
        P.append(np.array([x, -0.182 + 0.03 * abs(x), z]))
    V, F = hull(np.array(P), merge=5)
    b.stone("ball", (V, F), ICE, "body", 5, wild=0.07, at=(0.45, -0.3))
    return BVHTree.FromPolygons(V.tolist(), F)


def add_trunk(b):
    b.stone("belly", boulder((0.0, -0.05, 0.458), (0.12, 0.09, 0.078), seed=13, n=18), TEAL, "body", 12)
    b.pair("rib", lambda s, q: block((0.118 * s, -0.012, 0.475), (0.066, 0.09, 0.062), rot=(0, 18 * s, 10 * s), seed=q, taper=(0.2, 0)), DEEP, "body", 14)
    b.pair("hip", lambda s, q: block((0.078 * s, -0.035, 0.376), (0.082, 0.08, 0.034), rot=(0, -18 * s, 8 * s), seed=q), ICE, "body", 16)
    b.stone("pelvis", block((0.0, -0.05, 0.325), (0.062, 0.06, 0.058), seed=18, taper=(0.38, 0.2)), CLEAR, "body", 18)
    b.stone("back", boulder((0.0, 0.055, 0.475), (0.15, 0.085, 0.085), seed=20), DEEP, "body", 20)
    b.stone("sacrum", block((0, 0.045, 0.358), (0.13, 0.072, 0.062), seed=22, taper=(0.24, 0)), ICE, "body", 22)
    # a hem of icicles under the ball behind, and two under each shoulder
    for i, (x, L) in enumerate(((-0.13, 0.11), (-0.085, 0.085), (-0.04, 0.14), (0.01, 0.09), (0.055, 0.135), (0.1, 0.085), (0.14, 0.115))):
        y = 0.115 * math.sqrt(1 - (x / 0.19) ** 2) + 0.02
        b.stone(f"icicle{i}", crystal((x, y - 0.012, 0.6), (x, y + 0.008, 0.545 - L), [(0, 0.02), (0.3, 0.0165), (1, 0)], n=5), CLEAR if i % 2 else ICE, "body", 30 + i)
    # small crystals on the crown, toward the back
    for i, (x, y, z, L, r) in enumerate(((0.085, 0.05, 0.8, 0.075, 0.019), (0.125, 0.02, 0.775, 0.05, 0.015), (-0.09, 0.05, 0.8, 0.055, 0.016), (0.03, 0.09, 0.8, 0.05, 0.015))):
        d = unit(x * 3, y * 2.2, 1); spire(b, f"crown{i}", np.array([x, y, z]) - d * 0.02, np.array([x, y, z]) + d * L, r, CLEAR, "body", 40 + i, n=5)


def add_shoulders(b):
    for s, q in ((1, "R"), (-1, "L")):
        o = 0 if s > 0 else 50
        b.stone(f"shoulder{q}", boulder((0.256 * s, -0.005, 0.652), (0.102, 0.112, 0.098), rot=(0, 10 * s, 14 * s), seed=51 + o, n=22, square=2.5, merge=11), TEAL, "body", 51 + o)
        at = lambda x, y, z: np.array([x * s, y, z])
        spire(b, f"tall{q}", at(0.262, 0.005, 0.69), at(0.388, 0.022, 0.952), 0.066, ICE, "body", 53 + o, flat=0.8)
        spire(b, f"second{q}", at(0.225, 0.045, 0.69), at(0.278, 0.075, 0.885), 0.043, DEEP, "body", 54 + o)
        spire(b, f"side{q}", at(0.315, -0.012, 0.67), at(0.452, -0.03, 0.775), 0.041, CLEAR, "body", 55 + o)
        spire(b, f"front{q}", at(0.268, -0.075, 0.69), at(0.292, -0.118, 0.805), 0.03, CLEAR, "body", 56 + o)
        spire(b, f"rear{q}", at(0.31, 0.055, 0.675), at(0.4, 0.11, 0.80), 0.034, ICE, "body", 57 + o)
        for i, (x, y, L) in enumerate(((0.335, -0.03, 0.075), (0.318, 0.04, 0.06))):
            b.stone(f"drip{i}{q}", crystal(at(x, y, 0.605), at(x + 0.002, y, 0.592 - L), [(0, 0.017), (0.3, 0.013), (1, 0)], n=5), CLEAR, "body", 58 + i + o)


def add_arms(b):
    for s, q in ((1, "R"), (-1, "L")):
        arm = f"arm{q}"; o = 0 if s > 0 else 50
        at = lambda x, y, z: np.array([x * s, y, z])
        def put(name, c, half, rot, tones, seed, **kw):
            b.stone(name + q, block((c[0] * s, c[1], c[2]), half, rot=(rot[0], rot[1] * s, rot[2] * s), seed=seed + o, **kw), tones, arm, seed + o)
        put("upper", (0.258, -0.008, 0.535), (0.062, 0.07, 0.074), (0, -16, 10), ICE, 61, cham=0.34)
        put("elbow", (0.292, 0.0, 0.468), (0.05, 0.062, 0.035), (0, -14, 0), DEEP, 62)
        # the forearm: long crystals side by side, their points above the elbow
        for i, (x, y, top, bot, r, tn) in enumerate(((0.29, -0.075, 0.445, 0.275, 0.037, ICE), (0.345, -0.095, 0.485, 0.275, 0.041, CLEAR), (0.395, -0.05, 0.525, 0.27, 0.042, TEAL), (0.4, 0.015, 0.485, 0.275, 0.038, ICE), (0.345, 0.035, 0.46, 0.27, 0.042, DEEP), (0.285, 0.0, 0.44, 0.275, 0.04, DEEP))):
            a, z = at(x + 0.014, y - 0.012, bot), at(x - 0.018, y + 0.012, top)
            b.stone(f"bundle{i}{q}", crystal(a, z, [(0, r * 0.82), (0.12, r), (0.72, r * 0.97), (1, 0)], n=6, turn=17 * i), tn, arm, 63 + i + o, at=(0.35, -0.2))
        # the hand and its fingers, each of two blocks, let down and a little curled
        put("hand", (0.352, -0.045, 0.232), (0.073, 0.066, 0.05), (4, -4, 4), ICE, 72)
        for i in range(4):
            x = 0.404 - 0.036 * i; y = -0.078 - 0.006 * (i in (1, 2))
            put(f"knuckle{i}", (x, y, 0.182), (0.019, 0.026, 0.031), (6, 0, 0), CLEAR if i % 2 else ICE, 73 + i, cham=0.3)
            put(f"tip{i}", (x - 0.003, y + 0.017, 0.133), (0.0165, 0.0215, 0.028), (-24, 0, 0), DEEP if i % 2 else ICE, 78 + i, cham=0.3)
        put("thumb", (0.278, -0.082, 0.215), (0.023, 0.026, 0.036), (6, 18, 0), CLEAR, 83)
        put("thumbtip", (0.27, -0.092, 0.156), (0.019, 0.021, 0.031), (-6, -10, 0), ICE, 84)


def add_legs(b):
    for s, q in ((1, "R"), (-1, "L")):
        leg = f"leg{q}"; o = 0 if s > 0 else 50
        at = lambda x, y, z: np.array([x * s, y, z])
        def put(name, c, half, rot, tones, seed, **kw):
            b.stone(name + q, block((c[0] * s, c[1], c[2]), half, rot=(rot[0], rot[1] * s, rot[2] * s), seed=seed + o, **kw), tones, leg, seed + o)
        put("thigh", (0.122, -0.022, 0.275), (0.079, 0.09, 0.092), (-8, -16, 10), ICE, 85, taper=(0.12, 0.1))
        put("ham", (0.138, 0.042, 0.26), (0.06, 0.054, 0.074), (6, -12, 0), DEEP, 86)
        spire(b, f"thorn{q}", at(0.182, -0.03, 0.3), at(0.226, -0.055, 0.385), 0.022, CLEAR, leg, 87 + o, n=5)
        b.stone(f"knee{q}", crystal(at(0.146, -0.095, 0.142), at(0.146, -0.092, 0.24), [(0, 0.024), (0.3, 0.046), (0.7, 0.046), (1, 0.022)], n=6, turn=0), CLEAR, leg, 88 + o)
        put("shin", (0.15, -0.01, 0.125), (0.077, 0.082, 0.07), (0, 0, 8), TEAL, 89, taper=(-0.06, -0.06))
        put("heel", (0.154, 0.045, 0.037), (0.065, 0.055, 0.037), (0, 0, 0), DEEP, 90)
        for i, x in enumerate((0.205, 0.154, 0.103)):
            put(f"toe{i}", (x, -0.075 - 0.012 * (i == 1), 0.033), (0.0255, 0.062, 0.033), (0, 0, 7 - 7 * i), (ICE, CLEAR, ICE)[i], 91 + i, cham=0.24, taper=(-0.15, -0.22), jit=0.03)


def regiglacier(src, out):
    k = Kit(src, coat="shell"); b = m.Golem(k)
    add_core(b)
    ball = add_ball(b)
    add_trunk(b); add_shoulders(b); add_arms(b); add_legs(b)
    spots = m.ring_on(ball, RING_C, RING_R, 8, extra=((-0.121, 0, 0.7), (0.121, 0, 0.7)))
    for i, (p, n, q) in enumerate(spots):
        b.add(f"rim{i}", lathe(p, n, [(0, -0.008), (DOT * q * 1.25, -0.008), (DOT * q * 1.2, 0.004), (0, 0.004)], seg=18), RIM, "body", fuse=False)
    b.build(voxel=0.011, band=0.004, wband=0.03)
    spots = [(p + n * 0.004, n, q) for p, n, q in spots]
    k.eye_states(lambda state: m.lamps(k, state, spots, DOT, YELLOW, HEART, DIM, HOT, "body", RING_C[1] + 0.012))
    k.export(out)


if __name__ == "__main__":
    regiglacier(*args())
