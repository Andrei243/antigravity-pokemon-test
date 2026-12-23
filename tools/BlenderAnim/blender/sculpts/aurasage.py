# Aurasage (No. 2448 of our own, grown from Lucario) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aurasage.py -- <the export's Aurasage.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2448-Aurasage.jpg) and its three views: Lucario grown into a master.
# The new thing is a mantle of black fur, broad over the shoulders, falling to a point before the waist and to the hams
# behind. Lucario's cuffs and shorts are gone: a lean blue jackal with a grey jaw and throat and pale blue eyes; the four
# sensors have become long cords that stream back from the skull to its +X side, each ending in a drop of blue light;
# plates of steel on forearms and shins, a great crescent blade standing out of each forearm, a spike as long as its head
# out of its breast; a heavy fox's tail with a black streak, carried back and up on the same side.
# Joints: body (0, 0, 0.648), tail (0, 0.115, 0.475), arm (0.144, 0, 0.842), head (0, 0, 0.907), ear (0.077, 0, 1.166),
# leg (0.096, 0, 0.497).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, polygon, srgb, inside, unit, tri, on_ell, spline, axes, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
r_ = sibling("riolu")
put, ball, foot = r_.put, r_.ball, r_.foot
kir = sibling("kirinine")
lick, surface_of, inlay = kir.lick, kir.surface_of, kir.inlay
cutout = sibling("totemsight").cutout
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
om = sibling("omenblade")
tress, scythe = om.tress, om.scythe
tone = sibling("guillotyne").tone

BLUE, BLUE2, BLUE3, GREY, GREY2, DARK = "#245D8A", "#1A4668", "#3476A6", "#6F8BA0", "#4E6477", "#20262C"
FUR, FUR2, FUR3 = "#1B1D21", "#282B30", "#3D4147"
STEEL = ("#7C8D99", "#B4C3CD", "#4E5D68")
STRAP, CLAW, LIGHT, LIGHT2, INK, IRIS = "#4B5862", "#C3CED5", "#58E8FF", "#2E8FD0", "#0D1218", "#5FB4DC"
VOXEL, SMOOTH = 0.0083, 4
HG, HB = 1.13, np.array([0, 0.03, 1.29])                                                 # the head is drawn a little larger than written, about HB

H, HR = np.array([0, -0.012, 1.168]), np.array([0.094, 0.108, 0.09])
JOINTS = {1: dict(S=(0.145, 0.006, 0.862), E=(0.225, 0.042, 0.69), W=(0.25, -0.036, 0.57), C=(0.254, -0.064, 0.52), hip=(0.088, 0.004, 0.53), knee=(0.142, -0.066, 0.4), ankle=(0.186, 0.05, 0.13), yaw=24),
          -1: dict(S=(0.145, 0.004, 0.862), E=(0.225, 0.03, 0.69), W=(0.246, -0.06, 0.575), C=(0.25, -0.092, 0.527), hip=(0.088, 0.0, 0.53), knee=(0.14, -0.09, 0.4), ankle=(0.182, 0.012, 0.13), yaw=20)}


def g(p):
    return HB + (np.asarray(p, float) - HB) * HG


def stroke(pts, widths, side=1):
    """A mark: everything within a width of a line drawn on the coat."""
    L = spline(np.array(pts, float) * (side, 1, 1), n=60); w = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(widths)), widths)
    return lambda P: inside(np.min(np.linalg.norm(P[:, None] - L[None], axis=2) - w[None], axis=1), 0.004)


def add_body(k):
    k.add("chest", ell((0, 0.004, 0.86), (0.142, 0.1, 0.12)), BLUE, "body")
    k.add("waist", tube([(0, 0.0, 0.83), (0, -0.002, 0.73), (0, 0.004, 0.62)], [0.112, 0.088, 0.1], seg=24), BLUE, "body")
    k.add("hips", ell((0, 0.01, 0.57), (0.128, 0.098, 0.076)), BLUE, "body")
    k.add("neck", tube([(0, 0.012, 0.96), (0, 0.01, 1.05), (0, 0.004, 1.13)], [0.092, 0.076, 0.074], seg=20), BLUE, "head")
    k.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.545, 0.57, 0.65, 0.75], [0.0, 0.014, 0.036, 0.055]), 0.004) * inside(0.545 - P[:, 2], 0.004) * (P[:, 1] < 0) * (P[:, 2] < 0.95), GREY, on=["waist", "hips", "chest"])
    k.paint(lambda P: inside(np.abs(np.arctan2(P[:, 0], -(P[:, 1] - 0.01))) - 0.95 - 0.1 * tri(P[:, 2] * 24), 0.05) * (P[:, 2] > 0.94) * (P[:, 2] < 1.14), GREY2, on=["neck", "head"])


# ---- steel ----------------------------------------------------------------------------------------------------------------
def sleeve(b, s, name, bone, A, B, out, rows, lift=0.011, wide=88, straps=()):
    """Plates of steel laid down a limb from A to B, on the side out looks to: rows of (from, to, radius at each end)."""
    A, B = np.array(A, float), np.array(B, float); d = unit(*(B - A)); L = np.linalg.norm(B - A); o = np.array(out, float); o = unit(*(o - d * (o @ d))); x = np.cross(d, o)
    m = np.array([s, 1, 1.0]); bone = bone.format(s="R" if s > 0 else "L")
    def lay(nm, shape, metal, **kw):
        V, F = shape; V, F = outward((V * m, F))
        b.add(nm + ("R" if s > 0 else "L"), (V, F), None, bone, tint=tone(V, F, metal), fuse=False, surface="metal")
    for i, (t0, t1, r0, r1, w) in enumerate(rows):
        def at(u, v, l):
            a = np.radians(np.asarray(u, float)); v = np.asarray(v, float); r = r0 + (r1 - r0) * (v - t0) / (t1 - t0) + np.asarray(l)
            return A + d * (v * L)[:, None] + (o * np.cos(a)[:, None] + x * np.sin(a)[:, None]) * r[:, None]
        lay(f"{name}{i}", cutout(lambda u, v, l, at=at: at(np.asarray(u) * wide, v, l), [(-w, t0), (0, t0 - 0.05), (w, t0), (w * 0.94, t1 - 0.02), (0, t1 + 0.05), (-w * 0.94, t1 - 0.02)], lift + 0.003 * (i % 2), 0.016, 0.22), STEEL if i % 2 == 0 else ("#697985", "#A3B2BD", "#46545F"))
    for i, (t, r) in enumerate(straps):
        q = np.linspace(0, 2 * math.pi, 20, endpoint=False)
        c = A + d * L * t; V = [c + (o * math.cos(a) + x * math.sin(a)) * (r + e) + d * h for a in q for e, h in ((-0.012, -0.0135), (0.007, -0.0135), (0.007, 0.0135), (-0.012, 0.0135))]
        F = [[j * 4 + e, j * 4 + (e + 1) % 4, ((j + 1) % 20) * 4 + (e + 1) % 4, ((j + 1) % 20) * 4 + e] for j in range(20) for e in range(4)]
        lay(f"{name}strap{i}", (np.array(V), F), (STRAP, "#74838E", "#343E46"))
    return d, o, x


def add_legs(b):
    k = b.k
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle")); ax = unit(*(kn - hip))
        put(k, s, "root", ball(hip + (0.0, 0.006, 0.012), (0.082, 0.09, 0.088), (1, 0, 0), ax), BLUE, "leg{s}")
        put(k, s, "thigh", tube([hip, hip * 0.5 + kn * 0.5 + (0.004, -0.004, 0.004), kn + (0, 0.006, 0.012)], [0.084, 0.08, 0.057], seg=20), BLUE, "leg{s}")
        mid = kn * 0.5 + an * 0.5 + (0, 0.018, 0.0)
        put(k, s, "shin", tube([kn, mid, an, an - (0, 0.006, 0.06)], [0.055, 0.05, 0.041, 0.044], seg=18), DARK, "leg{s}")
        foot(k, s, "foot", an[0], an[1] + 0.012, J["yaw"], 0.074, BLUE, "leg{s}", high=0.66)
        d = unit(*(kn - hip)); m = np.array([s, 1, 1.0])
        # the thigh's blue ends in points on the black of the shin
        def edge(P, c=(kn - (0, -0.004, 0.012)) * m, d=unit(*(np.array([0.25, -0.1, -1.0]) * m)), s=s):
            q = P - c; a = np.arctan2(q[:, 0], q[:, 1])
            return inside(q @ d - 0.012 * tri(a * 6 / (2 * math.pi)), 0.004) * (P[:, 0] * s > 0) * (P[:, 2] < 0.6)
        k.paint(edge, BLUE, on=["shin", "thigh", "root"])
        k.paint(lambda P, e=edge, s=s: (1 - e(P)) * (P[:, 0] * s > 0) * inside(0.17 - P[:, 2], 0.004) * (P[:, 2] < 0.45), DARK, on=["shin" + ("R" if s > 0 else "L"), "thigh" + ("R" if s > 0 else "L")])
        A, B = mid * 0.72 + kn * 0.28, an - (0, 0.0, 0.032)
        sleeve(b, s, "greave", "leg{s}", A, B, (0.35, -1, 0.1), [(0.0, 0.32, 0.056, 0.053, 0.92), (0.29, 0.56, 0.053, 0.05, 0.95), (0.53, 0.78, 0.05, 0.049, 0.98), (0.75, 1.0, 0.049, 0.053, 1.0)], wide=92, straps=((0.1, 0.05), (0.9, 0.046)))
        q = math.radians(J["yaw"]); f = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); c = np.array([an[0], an[1] + 0.012, 0])
        for i, t in enumerate((-0.6, 0.0, 0.6)):
            p = c + e * t * 0.074 + f * 0.074 * (1.82 - 0.22 * abs(t)) + (0, 0, 0.044)
            put(k, s, f"claw{i}", lick([p - f * 0.012, p + f * 0.022 + (0, 0, 0.0), p + f * 0.047 - (0, 0, 0.016), p + f * 0.06 - (0, 0, 0.04)], [0.0165, 0.0175, 0.012, 0.0015], e, 0.85), CLAW, "leg{s}", fuse=False, surface="metal")


def add_arms(b):
    k = b.k
    for s, J in JOINTS.items():
        S, E, W, C = (np.array(J[n]) for n in "SEWC")
        put(k, s, "upper", tube([S - (0.01, 0, -0.01), S * 0.55 + E * 0.45 + (0.006, 0, 0), E], [0.062, 0.056, 0.045], seg=18), BLUE, "arm{s}")
        put(k, s, "fore", tube([E, E * 0.6 + W * 0.4 + (0.003, 0.004, 0), W, W * 0.4 + C * 0.6], [0.046, 0.05, 0.039, 0.036], seg=18), BLUE, "arm{s}")
        d = unit(*(C - W)); o = unit(1, -0.1, 0.1); x = unit(*np.cross(d, o)); z = np.cross(x, d)
        put(k, s, "fist", ball(C, (0.047, 0.047, 0.04), x, z), BLUE, "arm{s}")
        for i, t in enumerate((-0.75, -0.25, 0.25, 0.75)):                       # four fingers rolled in
            put(k, s, f"knuckle{i}", ball(C + x * t * 0.045 + d * 0.036 - z * 0.004, (0.0135, 0.021, 0.035), x, z, sub=3), BLUE, "arm{s}")
        put(k, s, "thumb", outward(tube([C - x * 0.045 * np.sign(x[1]) * 1.0 - z * 0.008, C - x * 0.05 * np.sign(x[1]) + d * 0.03 - z * 0.012, C - x * 0.026 * np.sign(x[1]) + d * 0.05 - z * 0.03], [0.018, 0.0175, 0.0155], seg=10, per=4)), BLUE, "arm{s}", fuse=False)
        A = E * 0.95 + W * 0.05
        f, o, x = sleeve(b, s, "brace", "arm{s}", A, W, (1, -0.35, 0.1), [(-0.12, 0.3, 0.058, 0.05, 0.95), (0.26, 0.64, 0.052, 0.044, 0.95), (0.6, 1.0, 0.047, 0.05, 1.0)], wide=88, straps=((0.08, 0.048), (0.9, 0.04)))
        # the blade: a crescent from the wrist out past the elbow, its hollow side to the arm, its broad side to the front
        side = "R" if s > 0 else "L"; m = np.array([s, 1, 1.0]); y = unit(1, 0.12, 0.0); up = np.array([0, 0, 1.0])
        P = [W + o * 0.045 - f * 0.0, W + y * 0.088 + up * 0.075, W + y * 0.128 + up * 0.17, W + y * 0.146 + up * 0.265, W + y * 0.148 + up * 0.33]
        scythe(b, "blade" + side, [p * m for p in P], [0.012, 0.04, 0.041, 0.024, 0.0012], "arm" + side, face=(0.12 * s, -1, 0.05), thick=0.026, tones=("#7E8F9B", "#A9BAC5", "#DCE6EC"), outer=1 if s > 0 else -1)
        put(k, s, "heel", hull([W + o * 0.03 - f * 0.02 + q for q in (x * 0.02, -x * 0.02, o * 0.05 - f * 0.09 + x * 0.008, o * 0.05 - f * 0.09 - x * 0.008, f * 0.045 + x * 0.018, f * 0.045 - x * 0.018, o * 0.035 - f * 0.01)]), STEEL[0], "arm{s}", fuse=False, surface="metal")


def add_spike(k):
    p, d = np.array([0.0, -0.13, 0.892]), unit(-0.2, -0.86, 0.4); L = 0.285
    x = unit(*np.cross(d, (0, 0, 1))); z = np.cross(x, d)
    k.add("spike", hull([p - d * 0.03 + q for q in (x * 0.036, -x * 0.036, z * 0.052, -z * 0.044)] + [p + d * 0.02 + q for q in (x * 0.038, -x * 0.038, z * 0.056, -z * 0.047)] + [p + d * L]), "#A4B3BD", "body", fuse=False, surface="metal")


# ---- the mantle -------------------------------------------------------------------------------------------------------------
Z_ = np.array([0.44, 0.6, 0.72, 0.84, 0.91, 0.975, 1.02, 1.055, 1.085])
RX = np.array([0.17, 0.2, 0.232, 0.25, 0.246, 0.212, 0.158, 0.112, 0.09])
RF = np.array([0.1, 0.105, 0.124, 0.146, 0.15, 0.138, 0.112, 0.092, 0.08])
RB = np.array([0.15, 0.16, 0.17, 0.172, 0.168, 0.152, 0.125, 0.1, 0.084])


def hem(a):
    return np.interp(np.abs(a), [0, 10, 26, 48, 75, 100, 125, 150, 180], [0.655, 0.675, 0.765, 0.822, 0.808, 0.77, 0.67, 0.56, 0.49])


def drape(a, z, lift=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.radians(a)
    rx, ry = np.interp(z, Z_, RX), np.where(np.cos(q) > 0, np.interp(z, Z_, RF), np.interp(z, Z_, RB))
    r = ((np.abs(np.sin(q)) / rx) ** 2.3 + (np.abs(np.cos(q)) / ry) ** 2.3) ** (-1 / 2.3) + lift
    return np.stack([r * np.sin(q), 0.006 - r * np.cos(q), z], -1)


def add_mantle(b):
    top = lambda a: 1.052 + 0.034 * (1 - np.cos(np.radians(a))) / 2
    A = np.linspace(-180, 180, 60, endpoint=False); rows = [(v, 0.0) for v in np.linspace(0, 1, 12)] + [(v, -0.03) for v in np.linspace(1, 0, 6)]; m = len(rows)
    V = np.array([drape(a, top(a) + (hem(a) - top(a)) * v, l) for a in A for v, l in rows])
    F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % 60) * m + (j + 1) % m, ((i + 1) % 60) * m + j] for i in range(60) for j in range(m)]
    b.add("mantle", outward((V, F)), FUR2, "body", fuse=False, surface="fur")
    rs = np.random.RandomState(7); n = 0
    for r, (v, count, L0, w, flick) in enumerate(((1.0, 30, 0.135, 0.052, 0.03), (0.85, 28, 0.14, 0.05, 0.08), (0.69, 28, 0.14, 0.05, 0.1), (0.53, 27, 0.14, 0.05, 0.1), (0.37, 25, 0.13, 0.048, 0.12), (0.23, 21, 0.115, 0.046, 0.14), (0.09, 16, 0.09, 0.042, 0.14))):
        for i in range(count):
            a = -180 + 360 * (i + 0.5 * (r % 2) + rs.uniform(-0.16, 0.16)) / count; vv = np.clip(v + rs.uniform(-0.05, 0.05), 0, 1) - (0.06 if r == 0 else 0)
            z = top(a) + (hem(a) - top(a)) * vv; p = drape(a, z)
            t = drape(a, z - 0.03) - p; side = drape(a + 3, z) - p; nrm = unit(*np.cross(t, side)); nrm = nrm if nrm @ np.array([p[0], p[1], 0.05]) > 0 else -nrm
            L = L0 * rs.uniform(0.8, 1.25) * (1.0 + 0.25 * (abs(a) > 140) * (r < 2))
            d = unit(*t) + unit(*side) * rs.uniform(-0.42, 0.42)
            tones = ((FUR, FUR2, FUR3), (FUR, FUR, FUR2), (FUR, FUR2, "#33373C"))[rs.randint(3)]
            tress(b, f"fur{n}", p + nrm * 0.004, d, L, w * rs.uniform(0.85, 1.15), nrm, "body", tones=tones, bend=0.7, flick=flick, thick=0.42, side=rs.uniform(-0.05, 0.05)); n += 1
    for i, (x, L) in enumerate(((0.0, 0.11), (0.03, 0.085), (-0.03, 0.085))):       # the point before the waist
        tress(b, f"point{i}", (x, -0.112, 0.7), (x * -1.5, 0.12, -1), L, 0.055, (0, -1, 0.1), "body", tones=(FUR, FUR2, FUR3), flick=0.0)


# ---- the tail ---------------------------------------------------------------------------------------------------------------
TAIL = [(0.0, 0.07, 0.54), (0.05, 0.17, 0.45), (0.145, 0.27, 0.4), (0.25, 0.335, 0.445), (0.318, 0.36, 0.55), (0.33, 0.362, 0.665), (0.29, 0.34, 0.755), (0.225, 0.3, 0.79)]
TAILR = [0.036, 0.058, 0.08, 0.09, 0.086, 0.066, 0.036, 0.006]


def add_tail(b):
    k = b.k
    k.add("tail", tube(TAIL, TAILR, seg=22), BLUE, "tail")
    L = spline(TAIL, n=61); R = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 8), TAILR); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    cam = unit(0.52, -0.85, 0.1); inner = np.array([np.cross(np.cross(t, unit(-0.6, 0.2, 1.0)), t) for t in T]); inner /= np.linalg.norm(inner, axis=1, keepdims=True)
    for f in (cam, -cam):
        F = np.array([f - t * (f @ t) for t in T]); F /= np.linalg.norm(F, axis=1, keepdims=True)
        pts = [L[i] + F[i] * R[i] * 0.97 for i in (10, 20, 30, 40, 48)]
        k.paint(stroke(pts, (0.016, 0.03, 0.037, 0.03, 0.006)), DARK, on=["tail"])
    rs = np.random.RandomState(3); n = 0
    for r, i in enumerate(range(9, 56, 5)):
        for a in (180, 150, 210, 25, -25, 90, -90):
            if (a in (90, -90) and r % 2 == 0) or (abs(a) < 30 and r % 2):
                continue
            q = math.radians(a + rs.uniform(-8, 8)); w = np.cross(T[i], inner[i]); o = inner[i] * math.cos(q) + w * math.sin(q)
            black = a in (90, -90)
            if black and not 15 < i < 44:
                continue
            long = (0.16 if abs(a) > 100 else 0.12) * rs.uniform(0.85, 1.2); j = min(i + int(long / 0.0145), 60)      # its point lies just off the tail its own length on
            w2 = np.cross(T[j], inner[j]); p = L[i] + o * R[i] * 0.84; e = L[j] + (inner[j] * math.cos(q) + w2 * math.sin(q)) * (R[j] + 0.016)
            tress(b, f"brush{n}", p, e - p, long, 0.06, o, "tail", tones=(DARK, DARK, "#2C343B") if black else (BLUE2, BLUE, BLUE3), flick=0.03, bend=1.6, thick=0.5); n += 1


# ---- the head ---------------------------------------------------------------------------------------------------------------
def add_head(b):
    k = b.k; first = len(k.parts)
    k.add("head", ell(H, HR), BLUE, "head")
    k.add("cheek", ell(H + (0.046, -0.012, -0.034), (0.049, 0.07, 0.046)), BLUE, "head", mirror=True)
    k.add("muzzle", tube([H + (0, -0.075, -0.012), H + (0, -0.135, -0.03), H + (0, -0.2, -0.046), H + (0, -0.222, -0.05)], [0.058, 0.044, 0.031, 0.026], seg=18), BLUE, "head")
    k.add("jaw", tube([H + (0, -0.04, -0.066), H + (0, -0.12, -0.072), H + (0, -0.196, -0.075)], [0.047, 0.034, 0.021], seg=16), GREY, "head")
    k.add("brow", tube([H + (0.018, -0.108, 0.022), H + (0.048, -0.09, 0.038), H + (0.08, -0.05, 0.05)], [0.016, 0.019, 0.013], seg=12), BLUE, "head", mirror=True)
    k.add("ear", blade([(0.05, 0.012, 1.215), (0.062, 0.012, 1.262), (0.072, 0.016, 1.31), (0.078, 0.02, 1.348), (0.08, 0.022, 1.366)], [0.046, 0.049, 0.036, 0.015, 0.003], (0.25, 1, 0), 0.55), BLUE, "ear{s}", mirror=True)
    for s in (1, -1):
        n = unit(0.22 * s, -1, 0.0)
        k.decal(g((0.0675 * s, -0.012, 1.284)), n, (0.028, 0.065), "#53697A", up=(0.18 * s, 0, 1), eps=0.0035, rings=10, segs=60, outline=polygon([(0.12 * s, 1.0), (0.85, -0.25), (0.8, -0.85), (0.0, -0.95), (-0.8, -0.85), (-0.85, -0.25)]))
        k.decal(g((0.0645 * s, -0.012, 1.262)), n, (0.018, 0.038), "#2B3238", up=(0.18 * s, 0, 1), eps=0.006, rings=8, segs=60, outline=polygon([(0.0, 1.0), (0.8, -0.2), (0.9, -0.9), (0.0, -0.6), (-0.9, -0.9), (-0.8, -0.2)]))
    # the grey of the jaw, its upper edge from the nose under the eye to torn points on the cheek
    def mask(P):
        P = HB + (P - HB) / HG
        y, z = P[:, 1] - H[1], P[:, 2] - H[2]
        top = np.interp(y, [-0.23, -0.16, -0.1, -0.05, 0.0, 0.03, 0.06], [-0.038, -0.028, -0.028, -0.02, 0.0, 0.004, 0.002])
        back = 0.036 + 0.024 * tri(z * 26 + 0.1)
        return inside(z - top, 0.0035) * inside(y - back, 0.0035) * (z > -0.12)
    k.paint(mask, GREY, on=["head", "cheek", "muzzle", "jaw", "neck"])
    k.add("nose", ell(H + (0, -0.236, -0.034), (0.0225, 0.0175, 0.016), sub=3), DARK, "head", fuse=False, surface="shell")
    # the pale mark over the inner end of each eye
    for s in (1, -1):
        p, n = on_ell(H, HR, (0.36 * s, -0.82, 0.6))
        k.decal(g(p), unit(0.35 * s, -0.8, 0.5), (0.013, 0.024), GREY, up=(-0.55 * s, -0.2, 1), eps=0.0045, rings=8, segs=40)


    for p in k.parts[first:]:
        p["V"] = g(p["V"])


def add_mouth(k, tree):
    y, z = H[1], H[2]
    L = spline([(y - 0.225, z - 0.068, 0), (y - 0.18, z - 0.063, 0), (y - 0.13, z - 0.056, 0), (y - 0.085, z - 0.048, 0), (y - 0.066, z - 0.056, 0)], n=17)[:, :2]
    L = HB[1:] + (L - HB[1:]) * HG
    inlay(k, tree, "lip", L, np.interp(np.linspace(0, 1, 17), [0, 0.8, 1], [0.0034, 0.0038, 0.0015]), INK, "head", thick=0.005)


def add_sensors(b):
    """Four cords from the back of the skull, streaming to the +X side, a drop of light at the end of each."""
    for i, P in enumerate(([(0.05, 0.06, 1.215), (0.12, 0.15, 1.275), (0.225, 0.25, 1.27), (0.33, 0.32, 1.185), (0.385, 0.35, 1.075)],
                           [(0.015, 0.082, 1.21), (0.07, 0.21, 1.245), (0.165, 0.33, 1.205), (0.245, 0.4, 1.09), (0.275, 0.42, 0.96)],
                           [(0.065, 0.05, 1.18), (0.13, 0.12, 1.195), (0.215, 0.19, 1.14), (0.29, 0.235, 1.02), (0.315, 0.25, 0.9)],
                           [(-0.03, 0.082, 1.205), (-0.01, 0.2, 1.225), (0.05, 0.31, 1.15), (0.1, 0.375, 1.0), (0.115, 0.39, 0.86)])):
        L = spline(P, n=33); t = np.linspace(0, 1, 33)
        V, F = tube(L[:27], np.interp(t[:27], [0, 0.3, 0.8], [0.017, 0.0155, 0.018]), seg=10, per=1); near = np.array([((L - v) ** 2).sum(1).argmin() / 32 for v in V])
        b.add(f"cord{i}", outward((V, F)), None, "head", tint=ramp(near, [(0, BLUE), (0.42, BLUE3), (0.66, LIGHT2), (0.76, LIGHT)]), fuse=False)
        b.add(f"drop{i}", outward(tube(L[24:], np.interp(np.linspace(0, 1, 9), [0, 0.35, 0.75, 1], [0.0175, 0.026, 0.0375, 0.033]), seg=14, per=2)), LIGHT, "head", fuse=False, glow=LIGHT)


EYE = [(-1.0, -0.72), (-0.45, -0.08), (0.1, 0.38), (0.6, 0.76), (1.0, 0.98), (0.93, 0.3), (0.66, -0.34), (0.2, -0.78), (-0.4, -0.94)]


def look(u, v):
    c = np.tile(srgb("#EEF4F7"), (len(u), 1)); r = np.hypot((u + 0.06) / 0.44, (v + 0.1) / 0.72)
    c[r < 1] = srgb("#2C6E9C"); c[r < 0.78] = srgb(IRIS)
    c[np.hypot((u + 0.06) / 0.16, (v + 0.1) / 0.36) < 1] = srgb(INK)
    return c


def aurasage(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k)
    add_head(b)
    add_mouth(k, surface_of(k, VOXEL, SMOOTH))
    add_legs(b)
    add_arms(b)
    add_tail(b)
    add_spike(k)
    add_mantle(b)
    add_sensors(b)
    b.build(voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.028)
    E = []
    for s in (1, -1):
        p, n = on_ell(H, HR, (0.6 * s, -0.8, 0.02)); n = unit(0.56 * s, -0.83, 0.05)
        E.append((steady(k, g(p), n, reach=0.0024), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.046, 0.031), EYE, look, BLUE, INK, rimwide=1.24, shut=1.0, line=0.2, rings=34, segs=96))
    k.export(out)


if __name__ == "__main__":
    aurasage(*args())
