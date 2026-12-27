# Phalanxion (No. 2870 of our own, grown from Falinks) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/phalanxion.py -- <the export's Phalanxion.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2870-Phalanxion.jpg): Falinks' file closed up into a phalanx: a
# leader half as tall again as the rest in a brass helmet with a tall red crest, scowling white eyes in its dark opening,
# four shields about it; one trooper at its right hand, three in a slanting rank at its left and three more in a rank
# behind, on longer greaves, so that their caps are seen over the front rank's; each on its own ground, a yellow egg under a
# brass cap with a ridge, a riveted brass shield on the arms, a brass plate on its back and steel-banded boots. The troopers
# have no faces: their caps come down over them.
# Skeleton: body (the leader), trooper1..6; the last of the rear rank goes with the last of the front one (trooper5).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, srgb, inside, smoothstep, unit, spline, polygon, eye_look, outward, loop, sibling, args

g = sibling("glacirune"); Bird, steady = g.Bird, g.steady
cutout = sibling("totemsight").cutout

YELLOW, YELLOW_DK, TOE = "#EFC934", "#C99A2B", "#F6DC6A"                     # the toes stay yellow on the shiny one, whose eggs are brown
BRASS, BRASS_DK, BRASS_LT = "#A28138", "#71571F", "#D0B264"
STEEL, STEEL_DK, CUFF = "#B4B6BA", "#77787C", "#7A5B2B"
RED, RED2, RED_DK = "#C03A34", "#A62D2B", "#7E1F22"
INK, WHITE, IRIS, SOCKET = "#1D1712", "#F4F2EE", "#6E6A66", "#6A4722"
LIGHT = unit(0.35, -0.6, 0.72)
RIGHT, AWAY = np.array([math.cos(0.55), math.sin(0.55), 0]), np.array([-math.sin(0.55), math.cos(0.55), 0])      # as the game's front camera sees the ground


def turn(c, d, rows, seg=26, up=None):
    """A solid of turning with hard edges: rows is [(radius, along, radius, along, colour)...], each a ring of its own.
    Gives the shape and its points' colours, brass catching the light in two wedges."""
    d = unit(*d); a = np.cross((0, 0, 1.0) if abs(d[2]) < 0.95 else (0, 1.0, 0), d); a /= np.linalg.norm(a); b = np.cross(d, a); c = np.array(c, float)
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False); V, F, C = [], [], []
    for r0, s0, r1, s1, col in rows:
        n0 = np.array([s1 - s0, r0 - r1]); n0 = n0 / max(np.linalg.norm(n0), 1e-9); o = len(V); rings = []
        for r, s in ((r0, s0), (r1, s1)):
            if r < 1e-6:
                rings.append([len(V)]); V.append(c + d * s); C.append(srgb(col) * 1.0)
            else:
                rings.append(list(range(len(V), len(V) + seg)))
                for t in ang:
                    e = math.cos(t) * a + math.sin(t) * b; n = e * n0[0] + d * n0[1]
                    k = 0.86 + 0.3 * max(n @ LIGHT, 0) + (0.2 * max(math.cos(2 * (t - 0.9)), 0) ** 3 if col in (BRASS, BRASS_LT) else 0)
                    V.append(c + d * s + e * r); C.append(np.clip(srgb(col) * k, 0, 1))
        p, q = rings
        for j in range(seg):
            i = (j + 1) % seg
            if len(p) == 1 and len(q) > 1: F.append([p[0], q[i], q[j]])
            elif len(q) == 1 and len(p) > 1: F.append([p[j], p[i], q[0]])
            elif len(p) > 1: F.append([p[j], p[i], q[i], q[j]])
    V, F = np.array(V), F
    return outward((V, F)), np.array(C)


def lit(V, F, col, dark=0.78, hi=0.34):
    """A shade a face for a flat-faced piece of metal."""
    C = np.zeros((len(V), 3))
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n = n / max(np.linalg.norm(n), 1e-12); C[f] = np.clip(srgb(col) * (dark + hi * max(n @ LIGHT, 0)), 0, 1)
    return C


class Man:
    """One of the squad: his own axes (x to +X, y ahead, z up), his size and his bone."""

    def __init__(self, b, tag, bone, at, z, size=1.0, yaw=0.0):
        self.b, self.t, self.bone, self.k = b, tag, bone, size; a = math.radians(yaw); self.n = 0
        self.f, self.s, self.o = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0]), np.array([at[0], at[1], z])

    def at(self, x, y, z):
        return self.o + self.s * x + self.f * y + np.array([0, 0, z])

    def way(self, x, y, z):
        return unit(*(self.s * x + self.f * y + np.array([0, 0, z])))

    def add(self, name, shape, colour, tint=None, **kw):
        V, F = shape; shape = (self.o + (np.asarray(V, float) - self.o) * self.k, F) if self.k != 1 else shape
        self.n += 1; self.b.add(f"{self.t}{name}{self.n}", shape, colour, self.bone, tint=tint, fuse=False, **{"surface": "metal", **kw})

    def shield(self, s, x, y, z, R, ahead=0.34, plain=False, up=0.05):
        """A round shield on the arm of the side s: a rim, a coned face, a boss and its rivets; a fist on its grip behind."""
        d, c = self.way(s, ahead, up), self.at(s * x, y, z); q = R / 0.036; e = 0.006 * q
        shp, C = turn(c, d, [(0, -e * 0.5, R * 0.97, -e * 0.5, BRASS_DK), (R * 0.97, -e * 0.5, R, 0, BRASS_DK), (R, 0, R * 0.98, e * 0.7, BRASS), (R * 0.98, e * 0.7, R * 0.87, e * 0.7, BRASS_LT), (R * 0.87, e * 0.7, R * 0.85, e * 0.3, BRASS_DK),
                             (R * 0.85, e * 0.3, R * 0.33, e * 1.3, BRASS), (R * 0.33, e * 1.3, R * 0.31, e * 1.9, BRASS_DK), (R * 0.31, e * 1.9, R * 0.2, e * 2.8, BRASS_LT), (R * 0.2, e * 2.8, 0, e * 3.2, BRASS_LT)])
        self.add("shield", shp, None, C)
        a = np.cross((0, 0, 1.0), d); a /= np.linalg.norm(a); h = np.cross(d, a)
        if not plain:
            for i in range(8):
                t = 2 * math.pi * (i + 0.5) / 8; self.add("rivet", ell(c + (a * math.cos(t) + h * math.sin(t)) * R * 0.71 + d * e * 0.75, (0.0032 * q,) * 3, sub=1), STEEL)
        g_ = c - d * e * 1.6
        self.add("grip", outward(tube([g_ - h * R * 0.42, g_ + h * R * 0.42], [0.0034, 0.0034], seg=7, per=1)), BRASS_DK)
        self.add("arm", outward(tube([self.at(s * x * 0.55, y * 0.4, z + 0.006), g_ - d * 0.004], [0.0105, 0.0095], seg=9, per=2)), YELLOW, surface="shell")
        for i in (-1, 0, 1):
            self.add("finger", ell(g_ - d * 0.002 + h * 0.0072 * i, (0.0082, 0.0082, 0.0052), sub=2), YELLOW, surface="shell")

    def dome(self, c, r, sub):
        """A smooth half ball of brass with a glint on its shoulder."""
        V, F = ell(c, r, deform=lambda V: V * np.stack([np.ones(len(V)), np.ones(len(V)), np.where(V[:, 2] < 0, 0.02, 1.0)], 1), sub=sub); n = (V - c) / r ** 2; n /= np.linalg.norm(n, axis=1, keepdims=True)
        self.add("dome", outward((V, F)), None, np.clip(srgb(BRASS)[None] * (0.8 + 0.34 * np.clip(n @ LIGHT, 0, 1) + 0.45 * smoothstep(0.93, 0.985, n @ unit(0.75, -0.42, 0.6)))[:, None], 0, 1))

    def boot(self, x, y, k=1.0, out_=0.0, down=0.0):
        """A boot: a brown heel and cuff, two bands of steel, the yellow toe; down: how far under him it stands, on a greave."""
        w = math.radians(out_); f, s = self.f * math.cos(w) + self.s * math.sin(w), self.s * math.cos(w) - self.f * math.sin(w); o = self.at(x, y, -down)
        S = [(-0.02, 0.005, 0.01, CUFF), (-0.015, 0.0125, 0.021, CUFF), (0.0, 0.0155, 0.024, CUFF), (0.007, 0.016, 0.0225, CUFF), (0.007, 0.0168, 0.0235, STEEL), (0.013, 0.0166, 0.022, STEEL), (0.013, 0.0166, 0.022, STEEL_DK), (0.0148, 0.0164, 0.0215, STEEL_DK), (0.0148, 0.0164, 0.0215, STEEL), (0.021, 0.0155, 0.0195, STEEL), (0.021, 0.0145, 0.0185, TOE), (0.029, 0.0128, 0.0162, TOE), (0.034, 0.0092, 0.0125, TOE), (0.0368, 0.005, 0.0082, TOE), (0.0375, 0.0008, 0.004, TOE)]
        V, C, m = [], [], 14
        for t, wd, h, col in S:
            for a in np.linspace(0, 2 * math.pi, m, endpoint=False):
                V.append(o + (f * t + s * wd * math.cos(a)) * k + np.array([0, 0, h * k * (0.5 + 0.5 * math.sin(a))])); C.append(np.clip(srgb(col) * (0.8 + 0.3 * max(math.sin(a), 0)), 0, 1))
        F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(len(S) - 1) for j in range(m)] + [list(range(m))[::-1], list(range(len(V) - m, len(V)))]
        self.add("boot", outward((np.array(V), F)), None, np.array(C))
        self.add("cuff", *(lambda q: (q[0], None, q[1]))(turn(o - f * 0.005 * k, (0, 0, 1), [(0, 0.012 * k, 0.0125 * k, 0.012 * k, CUFF), (0.0125 * k, 0.012 * k, 0.0115 * k, 0.034 * k + down, CUFF), (0.0115 * k, 0.034 * k + down, 0, 0.034 * k + down, CUFF)], seg=14)))


def egg(c, r):
    """A trooper's body, darker beneath."""
    V, F = ell(c, r, sub=3); z = (V[:, 2] - c[2]) / r[2]
    q = smoothstep(0.1, -0.85, z)[:, None]; return (V, F), srgb(YELLOW) * (1 - q) + srgb(YELLOW_DK) * q


SMALL = 0.9                                                                   # a trooper against the leader


def trooper(b, i, bone, at, z=0.0, yaw=0.0, shields=(1, -1)):
    m = Man(b, f"t{i}", bone, at, z, SMALL, yaw)
    s, C = egg(m.at(0, 0, 0.073), (0.0505, 0.05, 0.052)); m.add("egg", s, None, C, surface="shell")
    # the cap: a band, a dome over it, a ridge from brow to nape
    R = 0.0475
    s, C = turn(m.at(0, 0, 0), (0, 0, 1), [(0, 0.103, R, 0.103, BRASS_DK), (R, 0.103, R * 1.05, 0.107, BRASS), (R * 1.05, 0.107, R * 1.03, 0.1215, BRASS), (R * 1.03, 0.1215, R * 0.95, 0.125, BRASS_LT), (R * 0.95, 0.125, R * 0.9, 0.1245, BRASS_DK),
                                           (R * 0.9, 0.1245, 0, 0.1245, BRASS_DK)], seg=30)
    m.add("band", s, None, C); m.dome(m.at(0, 0, 0.124), np.array([R * 0.91, R * 0.91, 0.032]), 3)
    O = [(0.036, 0.133), (0.035, 0.1455), (0.024, 0.1585), (0.008, 0.1645), (-0.012, 0.163), (-0.03, 0.153), (-0.041, 0.137), (-0.03, 0.13), (0, 0.14)]
    V, F = slab(O, m.at(0, 0, 0), m.f, (0, 0, 1), 0.0175); m.add("ridge", (V, F), None, lit(V, F, BRASS_LT, 0.66, 0.42))
    for x in (1, -1):
        m.boot(0.024 * x, 0.012, 1.0, 9 * x, z / SMALL)
    # the plate on his back, a ridge down it and a strap from it round to his arms
    def back(a, z, l):
        a, z, l = np.radians(np.asarray(a, float) * 1000), np.asarray(z, float), np.asarray(l, float); q = np.sqrt(np.clip(1 - ((z - 0.073) / 0.052) ** 2, 0, 1)); return m.o + m.s * ((0.0505 * q + l) * np.sin(a))[..., None] - m.f * ((0.05 * q + l) * np.cos(a))[..., None] + np.array([0, 0, 1.0]) * z[..., None]
    H = [(0, 0.1), (20, 0.1), (42, 0.097), (50, 0.088), (47, 0.07), (36, 0.054), (18, 0.044), (0, 0.041)]; O = [(a / 1000, z_) for a, z_ in H] + [(-a / 1000, z_) for a, z_ in H[1:-1][::-1]]
    V, F = cutout(back, O, 0.004, 0.0065, 0.012); n = V - m.at(0, 0, 0.073); n /= np.linalg.norm(n, axis=1, keepdims=True); m.add("plate", (V, F), None, np.clip(srgb(BRASS)[None] * (0.84 + 0.3 * np.clip(n @ unit(0.3, 0.75, 0.6), 0, 1))[:, None], 0, 1))
    P = [back([a / 1000], [z_], 0.0042)[0] for a, z_ in H + [(-a, z_) for a, z_ in H[1:-1][::-1]]]; m.add("plateedge", loop(P, 0.0026, seg=6, per=3), BRASS_LT)
    m.add("spine", outward(tube([back([0], [z_], 0.004)[0] for z_ in np.linspace(0.094, 0.047, 6)], [0.0026, 0.0036, 0.0036, 0.0034, 0.003, 0.0022], seg=7, per=2)), BRASS_LT)
    for x in shields:
        m.shield(x, 0.0575, 0.028 if x > 0 else 0.018, 0.064, 0.0375)


# ---- the leader ----------------------------------------------------------------------------------------------------------
HR = (0.0625, 0.0615)                                                          # the helmet's half width and depth


def leader(b, at):
    m = Man(b, "lead", "body", at, 0.0); k = b.k
    k.add("leadbody", ell(m.at(0, 0, 0.104), (0.0615, 0.06, 0.083)), YELLOW, "body", surface="shell")
    k.add("leadhead", ell(m.at(0, 0, 0.142), (0.0575, 0.0565, 0.056)), YELLOW, "body", surface="shell")
    k.paint(lambda P: 0.9 * smoothstep(0.07, 0.028, P[:, 2]), YELLOW_DK)
    for x in (1, -1):
        m.boot(0.029 * x, 0.014, 1.14, 9 * x)
    def ring(a, z, l):
        """The helmet's wall: a degrees round from the front toward +X, a height, a lift."""
        a = np.radians(np.asarray(a, float)); z = np.asarray(z, float); l = np.asarray(l, float) + np.interp(z, [0.09, 0.13, 0.18], [0.0025, 0.0, -0.001])
        return np.stack([m.o[0] + (HR[0] + l) * np.sin(a), m.o[1] - (HR[1] + l) * np.cos(a), z], -1)
    # the socket's dark behind the eyes, then the wall of the helmet with its slanting brows, its nose guard and cheeks
    wall = lambda a, z, l: ring(np.asarray(a) * 1000, z, l)                       # degrees brought near metres for the cut
    half = [(0, 0.186), (60, 0.186), (120, 0.186), (180, 0.186), (180, 0.114), (140, 0.112), (105, 0.107), (78, 0.1), (60, 0.0985), (51, 0.103), (55, 0.12), (52, 0.142), (47, 0.158), (34, 0.156), (20, 0.149), (9.5, 0.142), (8.5, 0.127), (5.0, 0.114), (0, 0.109)]
    O = [(a / 1000, z) for a, z in half] + [(-a / 1000, z) for a, z in half[1:-1][::-1]]
    V, F = cutout(wall, O, 0.0035, 0.0075, 0.013)
    n = V - m.o; n[:, 2] = 0; n /= np.linalg.norm(n, axis=1, keepdims=True); a = np.degrees(np.arctan2(n[:, 0], -n[:, 1]))
    C = np.clip(srgb(BRASS)[None] * (0.8 + 0.34 * np.clip(n @ unit(0.45, -0.85, 0), 0, 1) + 0.24 * np.exp(-((a + 24) / 9) ** 2) + 0.2 * np.exp(-((a - 74) / 8) ** 2))[:, None], 0, 1); m.add("wall", (V, F), None, C)
    edge = half[4:]; L = [(a, z) for a, z in edge]
    for s in (1, -1):
        P = [ring([s * a], [z], 0.0042)[0] for a, z in L]; Q = np.vstack([np.linspace(p, q, 5)[:-1] for p, q in zip(P, P[1:])] + [P[-1:]])
        m.add("edge", outward(tube(Q, np.full(len(Q), 0.0027), seg=6, per=1)), BRASS_LT)
    # the band and the dome
    R = 0.0655
    s, C = turn(m.at(0, 0, 0), (0, 0, 1), [(0, 0.182, R, 0.182, BRASS_DK), (R, 0.182, R * 1.06, 0.1855, BRASS), (R * 1.06, 0.1855, R * 1.05, 0.191, BRASS_LT), (R * 1.05, 0.191, R * 0.98, 0.194, BRASS_LT), (R * 0.98, 0.194, R * 0.96, 0.1935, BRASS_DK), (R * 0.96, 0.1935, 0, 0.1935, BRASS_DK)], seg=44)
    m.add("band", s, None, C)
    DC, DR = m.at(0, -0.002, 0.193), np.array([0.0615, 0.0615, 0.05]); m.dome(DC, DR, 4)
    # the brow plate that stands off it and peaks before the crest
    def brow(a, t, l):
        a, t = np.radians(np.asarray(a, float) * 1000), np.asarray(t, float); r = np.sqrt(np.clip(1 - t * t, 0, 1)); l = np.asarray(l, float)
        return np.stack([DC[0] + (DR[0] * r + l * r) * np.sin(a), DC[1] - (DR[1] * r + l * r) * np.cos(a), DC[2] + (DR[2] + l) * t], -1)
    B = [(0, 0.80), (12, 0.78), (24, 0.68), (38, 0.47), (54, 0.27), (72, 0.17), (88, 0.12), (92, 0.02)]
    O = [(a / 1000, t) for a, t in B] + [(-a / 1000, t) for a, t in B[1:][::-1]]
    V, F = cutout(brow, O, 0.0072, 0.009, 0.02); n = (V - DC) / DR ** 2; n /= np.linalg.norm(n, axis=1, keepdims=True); a = np.degrees(np.arctan2(n[:, 0], -n[:, 1]))
    m.add("brow", (V, F), None, np.clip(srgb(BRASS)[None] * (0.86 + 0.34 * np.clip(n @ LIGHT, 0, 1) + 0.3 * np.exp(-((a + 22) / 8) ** 2))[:, None], 0, 1))
    P = [brow([x * a / 1000], [t], 0.0078)[0] for x, L in ((-1, B[:0:-1]), (1, B)) for a, t in L if t > 0.05]
    m.add("browedge", outward(tube(P, np.full(len(P), 0.0024), seg=6, per=3)), BRASS_LT)
    for x in (1, -1):
        d = m.way(x, 0.12, 0.25); s, C = turn(m.at(x * 0.061, 0.004, 0.208), d, [(0, -0.004, 0.0105, -0.004, BRASS_DK), (0.0105, -0.004, 0.0105, 0.003, BRASS), (0.0105, 0.003, 0.0065, 0.003, BRASS_LT), (0.0065, 0.003, 0.0055, 0.0065, BRASS_DK), (0.0055, 0.0065, 0, 0.008, BRASS_LT)], seg=16); m.add("pivot", s, None, C)
    # the crest and the brass arch that holds it, swung a little so that its side is seen; places from the sheet's side view
    w = math.radians(17); ex = np.array([math.sin(w), math.cos(w), 0]); side = np.cross(ex, (0, 0, 1.0)); u = 0.000755; o = m.at(0, 0, 0)
    pt = lambda x, y, e=0.0: o + ex * (x - 640) * u + np.array([0, 0, (610 - y) * u]) + side * e
    inner = spline([(596, 252, 0), (640, 243, 0), (680, 262, 0), (704, 300, 0), (716, 336, 0), (738, 372, 0)], n=41)[:, :2]; outer = spline([(556, 190, 0), (622, 166, 0), (690, 184, 0), (732, 236, 0), (752, 300, 0), (758, 378, 0)], n=41)[:, :2]
    cuts = [0, 6, 11, 15, 20, 24, 29, 33, 37, 40]; short = [0.0, 0.05, 0.0, 0.07, 0.02, 0.09, 0.0, 0.06, 0.0]
    for i, (p, q) in enumerate(zip(cuts, cuts[1:])):
        mid = (p + q) // 2; h = 0.0185 - 0.0006 * (i % 3) - 0.0008 * i; top = lambda j, e: outer[j] + (inner[j] - outer[j]) * (short[i] + e)
        P = [pt(*(inner[j] + (inner[j] - outer[j]) * 0.05), e) for j in (p, mid, q) for e in (h * 0.86, -h * 0.86)] + [pt(*top(j, 0.07 if j == q else 0.0), e) for j in (p, mid, q) for e in (h, -h)]
        V, F = hull(P, merge=4.0); m.add("crest", (V, F), None, lit(V, F, (RED, RED2)[i % 2], 0.8, 0.42), surface="fur")
    hold = [tuple(p) for p in inner[::4]] + [(728, 380), (704, 345), (690, 308), (668, 282), (640, 272), (640, 300), (612, 300), (612, 274), (590, 268)]
    V, F = slab([((x - 640) * u, (610 - y) * u) for x, y in hold], o, ex, (0, 0, 1), 0.026); m.add("arch", (V, F), None, lit(V, F, BRASS, 0.74, 0.5))
    for x in (1, -1):
        m.shield(x, 0.078, -0.006, 0.146, 0.034, ahead=0.2, plain=True, up=0.12)
        m.shield(x, 0.071, 0.03, 0.066, 0.038)
    return m


EYE = [(-1, -0.42), (-0.82, 0.05), (-0.1, 0.5), (0.85, 1.0), (1.0, 0.4), (0.8, -0.35), (0.25, -0.8), (-0.5, -0.85)]


def phalanxion(src, dest):
    k = Kit(src, coat="metal"); b = Bird(k); O = np.array([-0.052, -0.158, 0])
    m = leader(b, O)
    place = lambda sx, d: (O + RIGHT * sx + AWAY * d)[:2]
    trooper(b, 1, "trooper1", place(-0.074, 0.072))
    trooper(b, 2, "trooper2", place(0.085, -0.045))
    trooper(b, 3, "trooper4", place(0.125, 0.038), shields=(1,))
    trooper(b, 4, "trooper5", place(0.165, 0.115), shields=(1,))
    trooper(b, 5, "trooper6", place(-0.05, 0.155), 0.022, shields=(-1,))
    trooper(b, 6, "trooper3", place(0.062, 0.152), 0.03, shields=())
    trooper(b, 7, "trooper5", place(0.152, 0.2), 0.024, shields=(1,))
    def socket(s):                                                           # the dark of the helmet about an open eye
        n = unit(0.42 * s, -0.9, 0.02); p = m.at(0.026 * s, 0.05, 0.1385)
        k.decal(p, n, (0.0265, 0.0205), SOCKET, eps=0.0016, outline=polygon([(s * u, v) for u, v in [(-1, -0.6), (-0.9, 0.5), (0, 1), (1.1, 1), (1, 0.1), (0.8, -0.55), (0.2, -0.9), (-0.5, -0.95)]][::s]), rings=8, segs=64)
    b.build(voxel=0.004, smooth=4, band=0.006)
    E = [(steady(k, m.at(0.0268 * s, 0.05, 0.1385), unit(0.42 * s, -0.9, 0.02), reach=0.0016), unit(0.42 * s, -0.9, 0.02)) for s in (1, -1)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); r = np.hypot((u + 0.28) / 0.34, (v - 0.02) / 0.62)
        c[r < 1] = srgb(INK); c[(np.hypot((u + 0.28) / 0.2, (v + 0.22) / 0.3) < 1)] = srgb(IRIS); return c
    def lay(state):
        f = eye_look(state, look, srgb(YELLOW), srgb(INK), line=0.17)
        for s, (p, n) in zip((1, -1), E):
            q = EYE if state != "Fierce" else [(u, min(v, 0.05 + 0.55 * u)) for u, v in EYE]
            shut = state not in ("Open", "Fierce")
            if not shut:
                socket(s)
            h = (0.0215, 0.0165) if not shut else (0.0235, 0.0185)
            k.decal(p, n, h, (f if not state == "Fierce" else look) if s > 0 else (lambda u, v, f=(look if state == "Fierce" else f): f(-u, v)), eps=0.0032, rings=24, segs=72, outline=None if shut else polygon([(s * u, v) for u, v in q][::s]))
    k.eye_states(lay)
    k.export(dest)


if __name__ == "__main__":
    phalanxion(*args())
