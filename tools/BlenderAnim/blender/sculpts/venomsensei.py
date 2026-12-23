# Venomsensei (No. 2454 of our own, grown from Toxicroak) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/venomsensei.py -- <the export's Venomsensei.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2454-Venomsensei.jpg) and its three views: Toxicroak grown old and tall.
# Its horn is gone, and the dark lines of its body have spread into black blotches on a deep blue hide. A broad flat head
# hangs forward from a hunched back, its eyes half shut in two domes under heavy brows; under the red lip a sac wider than
# its waist, and red from there to the groin. Round the waist the new thing, a black sash, wound three times, knotted on
# its +X hip, both torn ends hanging. Long arms hang out to the knees with three steel claws out of the back of each hand;
# it stands on bent frog's legs, the heels high, three long toes with round ends.
# Joints: body (0, 0, 0.572), arm (0.12, 0, 0.715), head (0, -0.018, 0.792), leg (0.074, 0.018, 0.462).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
r_ = sibling("riolu")
put, ball = r_.put, r_.ball
kir = sibling("kirinine")
lick, surface_of = kir.lick, kir.surface_of
cutout = sibling("totemsight").cutout
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

BLUE, BLACK, RED, LIP = "#265D86", "#202A32", "#D0343E", "#DC3A44"
SASH, SASH2, SASH3 = "#2B2B29", "#191A19", "#42423D"
STEEL, STEEL2, STEEL3 = "#AEB3B8", "#777D85", "#DDE1E4"
WHITE, INK = "#E9E7DA", "#0C1116"
VOXEL, SMOOTH, WAIST = 0.0066, 4, 0.602
UP = np.array([0, 0, 0.03])                                                            # the head's places below are written this much too low

JOINTS = {1: dict(S=(0.118, 0.012, 0.775), E=(0.236, 0.036, 0.632), W=(0.296, -0.034, 0.49), C=(0.312, -0.06, 0.436), hip=(0.078, 0.014, 0.474), knee=(0.178, -0.078, 0.335), heel=(0.18, 0.078, 0.15), toe=(0.214, -0.1), yaw=20),
          -1: dict(S=(0.118, 0.008, 0.775), E=(0.236, 0.022, 0.632), W=(0.29, -0.06, 0.494), C=(0.304, -0.09, 0.442), hip=(0.078, 0.01, 0.474), knee=(0.186, -0.1, 0.33), heel=(0.186, 0.05, 0.15), toe=(0.226, -0.126), yaw=26)}


def stroke(pts, widths, side=1):
    """A blotch: everything within a width of a line drawn on the hide."""
    L = spline(np.array(pts, float) * (side, 1, 1), n=60); w = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(widths)), widths)
    return lambda P: inside(np.min(np.linalg.norm(P[:, None] - L[None], axis=2) - w[None], axis=1), 0.0035)


def add_body(k):
    k.add("hump", ell((0, 0.022, 0.79), (0.142, 0.106, 0.115), rot=(24, 0, 0)), BLUE, "body")
    k.add("chest", ell((0, 0.002, 0.72), (0.122, 0.096, 0.11)), BLUE, "body")
    k.add("belly", tube([(0, -0.004, 0.72), (0, 0.004, 0.64), (0, 0.008, 0.57)], [0.098, 0.091, 0.097], seg=24), BLUE, "body")
    k.add("pelvis", ell((0, 0.012, 0.52), (0.112, 0.092, 0.075)), BLUE, "body")
    k.add("nape", ell((0, -0.05, 0.905), (0.13, 0.13, 0.085), rot=(26, 0, 0)), BLUE, "head")
    k.add("back", tube([(0, -0.06, 0.93), (0, 0.0, 0.905), (0, 0.045, 0.845), (0, 0.055, 0.77)], [0.09, 0.093, 0.09, 0.08], seg=22), BLUE, "body")


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, he = (np.array(J[n]) for n in ("hip", "knee", "heel")); ax = unit(*(kn - hip))
        put(k, s, "root", ball(hip + ax * 0.03, (0.079, 0.081, 0.083), (0, 1, 0), ax), BLUE, "leg{s}")
        put(k, s, "thigh", tube([hip + ax * 0.02, hip * 0.45 + kn * 0.55 + (0, 0.004, 0.004), kn], [0.076, 0.07, 0.051], seg=20), BLUE, "leg{s}")
        put(k, s, "shin", tube([kn, (kn * 0.6 + he * 0.4) + (0, 0.012, 0.004), he * 0.8 + kn * 0.2, he], [0.05, 0.052, 0.036, 0.0335], seg=18), BLUE, "leg{s}")
        # the long frog's foot, from the high heel down to three toes with round ends
        q = math.radians(J["yaw"]); f = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); t = np.array([*J["toe"], 0.0])
        mid = t - f * 0.055 + (0, 0, 0.04)
        put(k, s, "sole", tube([he, he * 0.5 + mid * 0.5 + (0, 0, 0.004), mid], [0.034, 0.033, 0.034], seg=16), BLUE, "leg{s}")
        for i, (a, L) in enumerate(((-0.8, 0.09), (0.0, 0.105), (0.8, 0.09))):
            d = unit(*(f + e * a * 0.62)); b = mid + e * a * 0.02; p = b + d * L; p[2] = 0.025
            put(k, s, f"toe{i}", tube([b, b * 0.5 + p * 0.5 + (0, 0, -0.002), p], [0.03, 0.0215, 0.0205], seg=14), BLUE, "leg{s}")
            put(k, s, f"pad{i}", ball(p, (0.031, 0.034, 0.0245), e, (0, 0, 1), sub=3), BLUE, "leg{s}")


def add_arms(b):
    k = b.k
    for s, J in JOINTS.items():
        S, E, W, C = (np.array(J[n]) for n in "SEWC")
        put(k, s, "upper", tube([S - (0.03, 0, -0.004), S + (E - S) * 0.35, S + (E - S) * 0.75, E], [0.066, 0.055, 0.042, 0.04]), BLUE, "arm{s}")
        put(k, s, "fore", tube([E, E * 0.62 + W * 0.38 + (0.006, 0.004, 0), W * 0.8 + E * 0.2, W, C], [0.04, 0.048, 0.037, 0.034, 0.036]), BLUE, "arm{s}")
        d = unit(*(C - W + (0, 0, -0.02))); o = unit(1, 0.05, 0.12); x = unit(*np.cross(d, o)); z = np.cross(x, d)           # x across the knuckles, z out of the back of the hand
        put(k, s, "palm", ball(C, (0.043, 0.045, 0.031), x, z), BLUE, "arm{s}")
        for i, (t, L) in enumerate(((-1.0, 0.085), (0.0, 0.1), (1.0, 0.09))):
            p = C + x * t * 0.029 + d * 0.022; g = unit(*(d + x * t * 0.3 - z * 0.1))
            put(k, s, f"finger{i}", outward(tube([p, p + g * L * 0.5, p + unit(*(g - z * 0.4)) * L], [0.0205, 0.0175, 0.0215], seg=12, per=4)), BLUE, "arm{s}", fuse=False)
        p = C - z * 0.012 + x * (-1 if x[1] > 0 else 1) * 0.032 - d * 0.012
        put(k, s, "thumb", outward(tube([p, p + d * 0.03 - z * 0.028, p + d * 0.068 - z * 0.034], [0.02, 0.0175, 0.021], seg=12, per=4)), BLUE, "arm{s}", fuse=False)
        # three claws of steel out of the back of the hand, long and bowed outward
        for i, (t, L) in enumerate(((-1.0, 0.19), (0.0, 0.24), (1.0, 0.2))):
            p = C + z * 0.02 + x * t * 0.03 - d * 0.03; g = unit(*(d + z * 0.62 + x * t * 0.18))
            P = [p, p + g * L * 0.28, p + g * L * 0.56 - z * L * 0.05, p + g * L * 0.8 - z * L * 0.18, p + g * L - z * L * 0.36]
            V, F = lick(P, [0.0165, 0.0185, 0.0155, 0.0095, 0.0015], x, 0.75)
            u = np.clip((V - p) @ x / 0.016, -1, 1)
            V, F = (V, F) if s > 0 else (V * (-1, 1, 1), [f[::-1] for f in F])
            b.add(f"claw{i}{'R' if s > 0 else 'L'}", (V, F), None, "arm" + ("R" if s > 0 else "L"), tint=np.where((u > 0.3)[:, None], srgb(STEEL3), np.where((u < -0.4)[:, None], srgb(STEEL2), srgb(STEEL))), fuse=False, surface="metal")


def add_head(k):
    n = len(k.parts)
    k.add("head", ell((0, -0.135, 0.912), (0.137, 0.15, 0.066), rot=(4, 0, 0)), BLUE, "head")
    k.add("snout", ell((0, -0.205, 0.897), (0.108, 0.09, 0.048)), BLUE, "head")
    k.add("jaw", ell((0, -0.13, 0.853), (0.123, 0.126, 0.045)), RED, "head")
    # the domes of the eyes, and the brows that come down over them to the nose
    k.add("dome", ell((0.088, -0.185, 0.966), (0.052, 0.058, 0.05)), BLUE, "head", mirror=True)
    k.add("brow", tube([(0.024, -0.262, 0.948), (0.052, -0.25, 0.982), (0.095, -0.214, 1.016), (0.128, -0.165, 1.028), (0.122, -0.1, 0.99)], [0.013, 0.0185, 0.021, 0.019, 0.02], seg=14), BLUE, "head", mirror=True)
    k.add("ridge", tube([(0.03, -0.15, 0.965), (0.09, -0.13, 1.0), (0.11, -0.07, 0.965)], [0.03, 0.042, 0.04], seg=14), BLUE, "head", mirror=True)
    k.add("drum", ell((0.133, -0.055, 0.915), (0.012, 0.026, 0.028)), BLUE, "head", mirror=True)
    for p in k.parts[n:]:
        p["V"] = p["V"] + UP
    k.add("sac", outward(ell((0, -0.18, 0.786), (0.136, 0.108, 0.111))), RED, "head", fuse=False, surface="shell")


def blotch(k):
    """The red of the front, and the black that has spread over the hide."""
    half = lambda z: np.interp(z, [0.462, 0.48, 0.51, 0.58, 0.66, 0.74, 0.8, 0.86], [0.0, 0.034, 0.049, 0.058, 0.068, 0.082, 0.096, 0.112])
    on = ["hump", "chest", "belly", "pelvis", "nape", "back", "head", "jaw", "root"]
    k.paint(lambda P: inside(np.abs(P[:, 0]) - half(P[:, 2]), 0.0035) * inside(0.464 - P[:, 2], 0.0035) * (P[:, 1] < 0.0) * inside(P[:, 2] - 0.89, 0.004), RED, on=on)
    skin = on + ["snout", "dome", "ridge"]
    # over the crown, a little to one side, and down the nape in two horns
    k.paint(stroke([(0.004, -0.215, 0.98), (0.012, -0.15, 1.0), (-0.012, -0.08, 1.015), (0.004, -0.01, 0.995)], [0.014, 0.036, 0.044, 0.034]), BLACK, on=skin)
    for s, J in JOINTS.items():
        part = "R" if s > 0 else "L"
        for pts, w in ((((0.028, -0.262, 0.965), (0.07, -0.245, 0.963), (0.12, -0.17, 0.972), (0.13, -0.1, 0.975)), (0.003, 0.012, 0.02, 0.036)),       # from the nose under the eye to the temple
                       (((0.12, -0.09, 1.0), (0.125, -0.01, 0.955), (0.135, 0.045, 0.88), (0.135, 0.075, 0.8)), (0.035, 0.04, 0.048, 0.04)),                 # down the neck to the shoulder
                       (((0.04, 0.075, 0.935), (0.07, 0.125, 0.85), (0.05, 0.135, 0.765), (0.062, 0.12, 0.71)), (0.012, 0.034, 0.03, 0.012)),                                        # beside the spine
                       (((0.125, 0.03, 0.71), (0.11, 0.035, 0.65), (0.105, 0.03, 0.56), (0.12, 0.03, 0.5)), (0.045, 0.055, 0.056, 0.055))):                 # the flank
            k.paint(stroke(pts, w, s), BLACK, on=skin)
        S, E, W, C, hip, kn, he = (np.array(J[n]) for n in ("S", "E", "W", "C", "hip", "knee", "heel")); arm = ["upper" + part, "fore" + part, "palm" + part, "hump", "chest"]
        o = np.array([0.034, 0.026, 0.024])
        k.paint(stroke([S + o * 1.3, S * 0.6 + E * 0.4 + o * 1.35, S * 0.25 + E * 0.75 + o], (0.05, 0.046, 0.014), s), BLACK, on=arm)
        k.paint(stroke([E + (0.03, 0.006, -0.01), E * 0.6 + W * 0.4 + (0.034, -0.008, 0), W + (0.026, 0.008, 0.01), C + (0.03, 0.0, 0.01)], (0.02, 0.05, 0.044, 0.03), s), BLACK, on=arm)
        leg = ["root" + part, "thigh" + part, "shin" + part, "pelvis"]
        k.paint(stroke([hip + (0.06, 0.03, 0.05), hip * 0.5 + kn * 0.5 + (0.048, 0.002, 0.042), kn + (0.03, -0.01, 0.03)], (0.068, 0.066, 0.04), s), BLACK, on=leg)
        k.paint(stroke([kn + (0.035, -0.005, 0.005), kn * 0.55 + he * 0.45 + (0.036, -0.012, 0.0), he * 0.85 + kn * 0.15 + (0.024, -0.012, 0)], (0.036, 0.046, 0.02), s), BLACK, on=leg)


def add_mouth(b, tree):
    # the lip: a red roll round the wide mouth, dipping at the nose, its corners curled up
    k = b.k; P = []
    for a, z in spline([(-1.42, 0.898, 0), (-1.3, 0.874, 0), (-0.8, 0.866, 0), (-0.32, 0.872, 0), (0, 0.866, 0), (0.32, 0.872, 0), (0.8, 0.866, 0), (1.3, 0.874, 0), (1.42, 0.898, 0)], n=49)[:, :2]:
        c = np.array([0, -0.12, z]) + UP; d = np.array([math.sin(a), -math.cos(a), 0]); q = tree.ray_cast(Vector(c + d * 0.5), Vector(-d))
        P.append(np.array(q[0]) + d * 0.002)
    k.add("lip", outward(tube(P, np.interp(np.linspace(0, 1, 49), [0, 0.06, 0.2, 0.5, 0.8, 0.94, 1], [0.006, 0.0125, 0.0155, 0.0165, 0.0155, 0.0125, 0.006]), seg=10, per=1)), LIP, "head", fuse=False)
    for s in (1, -1):
        k.decal((0.022 * s, -0.288, 0.947), unit(0.24 * s, -1, 0.42), (0.0085, 0.0045), INK, up=(-0.5 * s, 0, 1), eps=0.003, rings=5, segs=24)


def add_sash(b, tree):
    """Three turns of black cloth round the waist, a knot on the +X hip, two torn ends."""
    prof = [(-0.047, -0.008), (-0.045, 0.004), (-0.036, 0.0145), (-0.02, 0.0125), (-0.0145, 0.0065), (-0.008, 0.0145), (0.008, 0.016), (0.0135, 0.008), (0.02, 0.014), (0.036, 0.0135), (0.045, 0.004), (0.047, -0.008)]
    n, m, V, C = 72, len(prof), [], []; at_ = {}
    for i in range(n):
        a = 2 * math.pi * i / n; d = np.array([math.sin(a), -math.cos(a), 0]); z0 = WAIST - 0.006 * math.cos(a)
        rr = []
        for dz, _ in prof:
            o = np.array([0, 0, z0 + dz]); q = tree.ray_cast(Vector(o + d * 0.4), Vector(-d)); rr.append((np.array(q[0]) - o) @ d)
        R = max(rr); at_[i] = d * R + (0, 0, z0)
        for j, (dz, o) in enumerate(prof):
            V.append(d * (R * 0.7 + rr[j] * 0.3 + o + 0.0015 * math.sin(3 * a + j)) + (0, 0, z0 + dz + 0.004 * math.sin(2 * a + j * 0.8) * (0 < j < m - 1))); C.append(srgb(SASH2 if j in (0, 1, 4, 7, 11) else (SASH3 if j in (2, 6, 9) else SASH)))
    F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]
    b.add("sash", outward((np.array(V), F)), None, "body", tint=np.array(C), fuse=False, surface="cloth")
    c = at_[9] + unit(0.7, -0.7, 0) * 0.02
    f = unit(0.62, -0.78, 0); x = np.array([-f[1], f[0], 0])                                 # f out of the hip, x across it toward the back
    b.add("knot", outward(ball(c, (0.034, 0.024, 0.032), x, (0, 0, 1), sub=3)), SASH, "body", fuse=False, surface="cloth")
    b.add("knotband", lick([c - x * 0.028 + (0, 0, 0.026), c - x * 0.008 + f * 0.021 + (0, 0, 0.012), c + x * 0.01 + f * 0.021 - (0, 0, 0.012), c + x * 0.026 - (0, 0, 0.03)], [0.01, 0.017, 0.017, 0.011], f, 0.6), SASH3, "body", fuse=False, surface="cloth")
    ends = (([c + f * 0.004, c + f * 0.016 - x * 0.006 - (0, 0, 0.08), c + f * 0.05 - x * 0.012 - (0, 0, 0.17), c + f * 0.045 - x * 0.002 - (0, 0, 0.29)], (0.034, 0.048, 0.058, 0.066), f, ((0.0, 0.9), (0.2, 1.0), (0.38, 0.8), (0.6, 1.0), (0.78, 0.84), (1.0, 0.97)), SASH),
            ([c + x * 0.012, c + x * 0.05 + f * 0.034 - (0, 0, 0.045), c + x * 0.105 + f * 0.05 - (0, 0, 0.1), c + x * 0.125 + f * 0.05 - (0, 0, 0.2)], (0.028, 0.04, 0.047, 0.052), unit(*(f + x * 0.9 + (0, 0, 0.25))), ((0.0, 0.88), (0.25, 1.0), (0.45, 0.82), (0.7, 0.98), (1.0, 0.86)), SASH3))
    for i, (P, W, face, rag, colour) in enumerate(ends):
        L = spline(P, n=40); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(np.tile(face, (40, 1)), T); A /= np.linalg.norm(A, axis=1, keepdims=True); N = np.cross(T, A)
        N *= np.sign(N @ face)[:, None]
        def at(u, v, l, L=L, A=A, N=N, W=W):
            q = np.clip(np.asarray(v, float), 0, 1) * 39; g = lambda X: np.stack([np.interp(q, np.arange(40), X[:, c]) for c in range(3)], -1)
            w = np.interp(q / 39, np.linspace(0, 1, 4), W); u = np.asarray(u, float)
            return g(L) + g(A) * (u * w / 2)[:, None] + g(N) * (np.asarray(l) + 0.007 * np.cos(u * 4.2 + 0.6) * np.minimum(q / 10, 1))[:, None]
        O = [(-1, 0), (1, 0), (1, 0.35), (1, 0.65)] + [(1 - 2 * p, q) for p, q in rag] + [(-1, 0.65), (-1, 0.35)]
        b.add(f"end{i}", cutout(at, O, 0.006, 0.012, 0.16), colour, "body", fuse=False, surface="cloth")
        b.add(f"fold{i}", cutout(at, [(-0.28, 0.03), (0.02, 0.03), (0.2, 0.72), (-0.12, 0.78)], 0.0085, 0.006, 0.16), SASH2 if i == 0 else SASH, "body", fuse=False, surface="cloth")


# half shut: a heavy lid from the nose up to the outer corner, a slack curve below
EYE = [(-1.0, -0.62), (-0.35, -0.02), (0.3, 0.42), (0.9, 0.78), (1.0, 0.45), (0.8, -0.2), (0.4, -0.66), (-0.1, -0.9), (-0.6, -0.88)]


def look(u, v):
    c = np.tile(srgb(WHITE), (len(u), 1))
    c[np.hypot((u - 0.06) / 0.36, (v + 0.02) / 0.8) < 1] = srgb(INK)
    c[np.hypot((u + 0.1) / 0.1, (v - 0.02) / 0.16) < 1] = srgb(WHITE)
    return c


def venomsensei(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k)
    trunk = surface_of(k, VOXEL, SMOOTH)
    add_head(k)
    head = surface_of(k, VOXEL, SMOOTH)
    add_mouth(b, head)
    add_legs(k)
    add_sash(b, trunk)
    add_arms(b)
    blotch(k)
    b.build(voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.024)
    E = []
    for s in (1, -1):
        p, n = np.array([0.094 * s, -0.238, 0.99]), unit(0.5 * s, -0.86, 0.06)
        E.append((steady(k, p, n, reach=0.0024), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0405, 0.0305), EYE, look, BLUE, INK, up=(0, 0, 1.0), rimwide=1.2, shut=1.0, line=0.2, rings=30, segs=96))
    k.export(out)


if __name__ == "__main__":
    venomsensei(*args())
