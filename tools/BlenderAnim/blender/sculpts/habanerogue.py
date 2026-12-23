# Habanerogue (No. 2952 of our own, grown from Scovillain) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/habanerogue.py -- <the export's Habanerogue.glb> <out.glb>
#
# From its drawing: Scovillain's two peppers grown fat and wild. Its largest mass is now the body, a great orange pepper ribbed like
# one's skin, under a ruff of saw-edged leaves; on it sit the red head, a carved lantern's grin and lit eyes under a jester's cap of
# leaves with a chili at each point, the green one, its eyes screwed shut and its teeth bared under a shock of leaves, and between and
# before them the new feature, a third small head, still green, with a sly smile. Arms of living root with claws (one before the
# belly, two on the red head's side), mossy legs that end in roots, and thorny vines behind with a flame for a bud.
# Faces are written in the drawing's own pixels and wrapped round their heads; the red looks ahead, the green to the camera's side.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, unit, smoothstep, spline, outward, sibling, args
_gl = sibling("glacirune")
Bird, ramp, vane = _gl.Bird, _gl.ramp, _gl.vane
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick

bough = sibling("simisylvan").bough
so = sibling("somnarna")
states = sibling("raitenko").states
eased = sibling("mephitarch").eased

RED, REDDK, REDLT, MOUTH = "#D23A24", "#8E241A", "#EC6838", "#43120F"
GREEN, GREENDK, GREENLT, SMALL, SMALLDK = "#4C9040", "#33682E", "#7CB862", "#66A44C", "#46803A"
LEAF, LEAF2, LEAF3, DEEP, DEEP2 = "#34602F", "#477A39", "#5F934A", "#234A30", "#2F5C39"
ROOT, ROOTDK, ROOTLT, MOSS, MOSSDK = "#566B33", "#36461F", "#7A8B48", "#4A7434", "#34552A"
TOOTH, THROAT, INK = "#DDD3A4", "#1F2C16", "#18220F"
K, G = 0.00103, 1.07                                                               # a pixel of the drawing; the heads a little larger than drawn
VOXEL = 0.0083
Z = lambda y: (950 - y) * K


class Head:
    """A head as a pillar of rounds about its own upright axis, looking yaw degrees round from the front toward +X: places on it
    are pixels round it from the middle of its face, and up from its middle."""

    def __init__(self, tag, bone, at, mid, yaw, r, g=G):
        self.tag, self.bone, self.o, self.yaw, self.r, self.g = tag, bone, np.array([*at, Z(mid)]), yaw, r * K * g, K * g

    def way(self, deg):
        a = math.radians(self.yaw + deg); return np.array([math.sin(a), -math.cos(a), 0.0])

    def p(self, deg, v, out=1.0):
        return self.o + self.way(deg) * self.r * out + np.array([0, 0, v * self.g])

    def cast(self, tree, deg, v, l):
        w = self.way(deg); q = self.o + np.array([0, 0, v * self.g]); h = tree.ray_cast(tuple(q + w * self.r * 1.28), tuple(-w), self.r)
        return (np.array(h[0]) if h[0] is not None else q + w * self.r) + w * l

    def at(self, tree, deg0=0.0, v0=0.0, s=1, unit_=None):
        """at(u, v, lift) for cutout, u pixels outward (or metres with unit_ 1) from deg0, v up from v0."""
        k = 1.0 if unit_ is None else 1 / self.g
        return lambda u, v, l: np.array([self.cast(tree, s * deg0 + s * math.degrees(a * k * self.g / self.r), v0 + c * k, h) for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))])


class Spot:
    """An eye's place on such a head, as somnarna's eye wants it: u outward, v up, in metres."""

    def __init__(self, head, tree, deg, v, s):
        self.p = head.cast(tree, s * deg, v, 0.0); self.x = np.cross((0, 0, 1.0), head.way(s * deg)) * s; self.y = np.array([0, 0, 1.0])
        self.x = self.x if self.x @ (head.way(s * (deg + 5)) - head.way(s * deg)) > 0 else -self.x; self.at = head.at(tree, deg, v, s, 1)


HR = Head("red", "headL", (-0.182, -0.008), 344, 5, 100, g=1.15)
HG = Head("green", "headR", (0.196, 0.035), 346, 47, 95, g=1.1)
HS = Head("small", "head3", (0.074, -0.132), 424, 14, 60, g=1.24)


def leaf(b, name, p, d, n, L, w, bone, tones, curl=-0.12, teeth=4, thick=0.0085):
    """A saw-edged leaf from p along d, its face toward n: a rib, teeth that point to its tip, one half in the shade; its end falls by
    curl of its length and its edges hang a little."""
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d); m = teeth + 2
    line = lambda t: p + d * t * L + n * L * (0.1 * math.sin(math.pi * min(t, 1.0)) + curl * t * t)
    env = lambda t: float(np.interp(t, [0, 0.1, 0.3, 0.5, 0.75, 1.0], [0.2, 0.7, 1.0, 0.92, 0.55, 0.0])) * w / 2
    T = np.linspace(0, 1, m + 1); rib = [line(t) for t in T]; V, C, F = [], [], []
    def put(q, c):
        V.append(q); C.append(c); return len(V) - 1
    dk, md, lt = (srgb(c) for c in tones); mix = lambda t: md * (1 - t) + lt * t if t > 0.3 else dk * (1 - t / 0.3) + md * t / 0.3
    R = [put(q, mix(t) * 1.2) for q, t in zip(rib, T)]
    for sd in (1, -1):
        g = 1.0 if sd > 0 else 0.76; low = 0.16; E = []
        for i in range(m):
            t0, t1 = T[i], min(T[i + 1] + 0.055, 1.0) if i < m - 1 else 1.0; a = env(t0) * (0.7 if i else 1.0); c = max(env(T[i] + 0.55 / m), env(T[i + 1])) if i < m - 1 else 0.0
            E.append(put(line(t0) + s * sd * a - n * a * low, mix(t0) * g * 0.86)); E.append(put(line(t1) + s * sd * c - n * c * low, mix(t1) * g * 0.95))
        for i in range(m):
            q = [[R[i], E[2 * i], E[2 * i + 1]], [R[i], E[2 * i + 1], E[2 * i + 2]], [R[i], E[2 * i + 2], R[i + 1]]] if i < m - 1 else [[R[i], E[2 * i], E[2 * i + 1]], [R[i], E[2 * i + 1], R[i + 1]]]
            F += [f if sd < 0 else f[::-1] for f in q]
    N = len(V); V = np.array(V); C = np.array(C); up, lo = V + n * thick * 0.5, V - n * thick * 0.5; edges = {}
    for f in F:
        for a, c in zip(f, f[1:] + f[:1]):
            edges[(a, c)] = edges.get((a, c), 0) + 1
    rim = [(a, c) for a, c in edges if (c, a) not in edges and np.linalg.norm(V[a] - V[c]) > 1e-9]
    G = F + [[N + i for i in f[::-1]] for f in F] + [[c, a, N + a, N + c] for a, c in rim]
    b.add(name, outward((np.vstack([up, lo]), G)), None, bone, tint=np.clip(np.vstack([C, C * 0.86]), 0, 1), fuse=False, surface="leaf")


def add_heads(b):
    h = HR; k = h.g; T = lambda P: [h.o + np.array([0, 0, v * k]) for v in P]
    b.add("redhead", tube(T([-140, -100, -60, -20, 18]), np.array([52, 66, 88, 97, 99]) * k, seg=28), RED, h.bone)
    for i, (d, v, r) in enumerate(((52, 80, (56, 52, 32)), (-52, 76, (50, 50, 32)), (180, 74, (60, 50, 34)))):                       # its shoulders, a cleft between
        b.add(f"redlobe{i}", ell(h.p(d, v, 0.42), np.array(r) * k), RED, h.bone)
    for s in (1, -1):
        b.add(f"redbrow{s}", tube([h.p(7 * s, 26, 0.93), h.p(20 * s, 46, 0.97), h.p(40 * s, 70, 0.93), h.p(56 * s, 76, 0.84)], np.array([11, 15, 15, 9]) * k, seg=14), RED, h.bone)
        b.add(f"redcheek{s}", ell(h.p(62 * s, 34, 0.86), np.array([18, 18, 24]) * k), RED, h.bone)
    b.add("rednose", ell(h.p(0, 10, 0.92), np.array([18, 14, 16]) * k), RED, h.bone)
    h = HG; k = h.g; T = lambda P: [h.o + np.array([0, 0, v * k]) for v in P]
    b.add("greenhead", tube(T([-150, -110, -60, -20, 16]), np.array([72, 82, 92, 95, 96]) * k, seg=28), GREEN, h.bone)
    for s in (1, -1):
        b.add(f"greenbrow{s}", tube([h.p(9 * s, 16, 1.0), h.p(20 * s, 36, 1.04), h.p(38 * s, 62, 0.98), h.p(56 * s, 72, 0.86)], np.array([15, 20, 19, 11]) * k, seg=14), GREEN, h.bone)
        b.add(f"greencheek{s}", tube([h.p(18 * s, 8, 0.97), h.p(38 * s, 16, 0.96), h.p(62 * s, 10, 0.9)], np.array([10, 13, 10]) * k, seg=14), GREEN, h.bone)
        b.add(f"greenlobe{s}", ell(h.p(62 * s, 84, 0.42), np.array([52, 50, 30]) * k), GREEN, h.bone)
    b.add("greennose", ell(h.p(0, 0, 1.0), np.array([24, 20, 15]) * k), GREEN, h.bone); b.add("greenjaw", ell(h.p(0, -72, 0.72), np.array([58, 58, 24]) * k), GREEN, h.bone)
    h = HS; k = h.g; b.add("smallhead", ell(h.o, np.array([61, 58, 62]) * k), SMALL, h.bone); b.add("smallneck", ell(h.o - (0, -0.02, 0.055), np.array([44, 44, 50]) * k), SMALL, h.bone)
    for s in (1, -1):
        b.add(f"smallbrow{s}", tube([h.p(8 * s, 4, 0.98), h.p(26 * s, 17, 0.98), h.p(44 * s, 26, 0.88)], np.array([6, 8, 5]) * k, seg=12), SMALL, h.bone); b.add(f"smallcheek{s}", ell(h.p(40 * s, -20, 0.86), np.array([14, 14, 11]) * k), SMALL, h.bone)


def add_legs(b):
    for s in (1, -1):
        B = "leg{s}".format(s="R" if s > 0 else "L"); q = lambda x, y, z: (x * s, y, z)
        b.add(f"thigh{s}", tube([q(0.125, 0.005, 0.2), q(0.156, -0.01, 0.165), q(0.167, -0.02, 0.12)], [0.078, 0.076, 0.06], seg=22), MOSS, B)
        b.add(f"shin{s}", tube([q(0.165, -0.022, 0.125), q(0.165, -0.004, 0.075), q(0.168, -0.004, 0.049)], [0.057, 0.045, 0.047], seg=22), ROOT, B)
        for i, (a, L, r) in enumerate(((-34, 0.105, 0.0245), (4, 0.125, 0.027), (44, 0.11, 0.0245), (165, 0.062, 0.022))):
            w = math.radians(a + 12); d = np.array([math.sin(w) * s, -math.cos(w), 0]); o = np.array(q(0.168, -0.012, 0.043))
            b.add(f"toe{i}{s}", tube([o, o + d * L * 0.45 - (0, 0, 0.008), o + d * L * 0.8 - (0, 0, 0.018), o + d * L - (0, 0, 0.028)], [r * 1.4, r * 1.05, r * 0.62, 0.0055], seg=14), ROOT, B)
    def grain(P):
        a = np.arctan2(P[:, 1] + 0.01, np.abs(P[:, 0]) - 0.16); return smoothstep(0.55, 0.95, np.sin(9 * a + 22 * P[:, 2] + 2.2 * np.sin(31 * P[:, 2] + 2 * np.sign(P[:, 0]))))
    low = lambda P: (P[:, 2] < 0.31)
    b.paint(lambda P: 0.75 * grain(P) * low(P), ROOTDK, on=["thigh", "shin", "toe"]); b.paint(lambda P: 0.45 * grain(P * (1, 1, 1) + (0, 0, 0.05)) * low(P), "#6C9A48", on=["thigh"])
    b.paint(lambda P: 0.5 * smoothstep(0.03, 0.006, P[:, 2]), ROOTDK, on=["toe", "shin"])


def add_paints(b):
    up = lambda P: P[:, 2] > 0.36
    h = HR; b.paint(lambda P: 0.75 * smoothstep(0.5, 0.95, (P - h.o)[:, :2] @ h.way(125)[:2] / h.r) * up(P), REDDK, on=["red"]); b.paint(lambda P: 0.6 * smoothstep(-70, -115, (P[:, 2] - h.o[2]) / h.g) * up(P), REDDK, on=["red"])
    g = HG; b.paint(lambda P: 0.7 * smoothstep(0.5, 0.95, (P - g.o)[:, :2] @ g.way(130)[:2] / g.r) * up(P), GREENDK, on=["green"]); b.paint(lambda P: 0.5 * smoothstep(-80, -125, (P[:, 2] - g.o[2]) / g.g) * up(P), GREENDK, on=["green"])
    for hd, col, L in ((h, REDLT, ((20, 58, 7, 13, 0.5), (-22, 56, 6, 11, 0.5), (0, 78, 12, 7, 0.0), (66, 60, 9, 16, 0.2))), (g, GREENLT, ((26, 62, 9, 17, 0.6), (-26, 60, 8, 15, 0.6), (-60, 88, 14, 13, 0.0), (8, 100, 16, 9, 0.0)))):      # wet lights on its bumps
        for d, v, a, c, t in L:
            p = hd.p(d, v); w = hd.way(d); x = np.cross((0, 0, 1.0), w)
            def spot(P, p=p, w=w, x=x, a=a, c=c, t=t * (1 if d > 0 else -1), k=hd.g):
                q = P - p; u, v_ = q @ x, q[:, 2]; u = u - t * v_; return 0.85 * inside(np.hypot(u / (a * k), v_ / (c * k)) - 1, 0.2) * (np.abs(q @ w) < 0.05)
            b.paint(spot, col, on=[hd.tag])
    s = HS; b.paint(lambda P: 0.6 * smoothstep(-10, -58, (P[:, 2] - s.o[2]) / s.g) * up(P), SMALLDK, on=["small"]); b.paint(lambda P: 0.8 * inside(np.hypot(((P - s.p(-28, 34)) @ np.cross((0, 0, 1.0), s.way(-28))) / 0.012, (P[:, 2] - s.p(0, 34)[2]) / 0.015) - 1, 0.3) * (P[:, 1] < s.o[1]), "#93C878", on=["small"])


def add_mouths(b, tree):
    """The lantern's jagged grin, the snarl with its teeth, the sly smile."""
    sym = lambda U, D: [(u, v) for u, v in U] + [(u, v) for u, v in D] + [(-u, v) for u, v in D[::-1] if u] + [(-u, v) for u, v in U[::-1] if u]
    deg = lambda h, P, mid: [(math.radians(u) * h.r / h.g, mid - y) for u, y in P]
    A = HR.at(tree); U = [(0, 371), (9, 391), (14.5, 366), (25, 387), (32, 354), (43, 366), (50, 333), (54, 310), (58, 304)]; D = [(61, 308), (61, 344), (54, 365), (47, 396), (37, 379), (33, 414), (17, 399), (15, 423), (3, 403), (0, 412)]
    b.add("grinrim", cutout(A, deg(HR, [(u, y + (-3.5 if i < 9 else 4)) for i, (u, y) in enumerate(sym(U, D))], 350), 0.0032, 0.007, 14), "#F07A3C", HR.bone, fuse=False, surface="skin")
    b.add("grin", cutout(A, deg(HR, sym(U, D), 350), 0.0052, 0.007, 14), MOUTH, HR.bone, fuse=False, surface="skin")
    A = HG.at(tree); U = [(0, 371), (6, 369), (16, 352), (28, 345), (42, 350), (57, 367), (65, 386)]; D = [(63, 402), (41, 403), (30, 400), (21, 402), (12, 408), (0, 415)]
    b.add("snarl", cutout(A, deg(HG, sym(U, D), 350), 0.004, 0.007, 14), THROAT, HG.bone, fuse=False, surface="skin")
    for s in (1, -1):
        for i, (u, w, y0, y1) in enumerate(((46, 11.5, 352, 374), (32, 12.5, 345, 376), (17.5, 12.5, 349, 382), (4.5, 8.5, 368, 388))):
            b.add(f"fang{i}{s}", cutout(A, deg(HG, [(s * (u - w / 2), y0 + 1), (s * (u + w / 2), y0 + 1), (s * (u + w * 0.12), y1), (s * (u - w * 0.12), y1)], 350), 0.008, 0.007, 14), TOOTH, HG.bone, fuse=False, surface="shell")
        for i, (u, w, y0, y1) in enumerate(((53, 9.5, 402, 382), (39, 10.5, 403, 380), (25, 10.5, 401, 380), (10, 10.5, 409, 389))):
            b.add(f"tusk{i}{s}", cutout(A, deg(HG, [(s * (u - w / 2), y0), (s * (u + w / 2), y0), (s * (u + w * 0.1), y1), (s * (u - w * 0.1), y1)], 350), 0.0066, 0.007, 14), "#CFC593", HG.bone, fuse=False, surface="shell")
    A = HS.at(tree); b.add("smile", cutout(A, so.stroke([(-34, -16), (-20, -27), (0, -32), (22, -27), (37, -12)], 6.5), 0.003, 0.006, 10), "#20391B", HS.bone, fuse=False, surface="skin")
    b.add("dimple", cutout(A, so.stroke([(33, -8), (39, -12), (42, -18)], 4.0), 0.003, 0.006, 10), "#20391B", HS.bone, fuse=False, surface="skin")


def add_body(b):
    """The ribbed pepper: fifteen ribs that wander as they fall, dark in their furrows, orange on their backs."""
    nz, na = 38, 180; y = np.interp(np.linspace(0, 1, nz), [0, 0.1, 0.8, 1], [470, 500, 780, 826]); a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    R = np.interp(y, [470, 500, 540, 580, 640, 700, 750, 790, 815, 826], [128, 158, 184, 193, 190, 173, 143, 100, 56, 14]) * K * 1.1; V, H = [], []
    for i in range(nz):
        q = a + 0.1 * math.sin(y[i] * 0.021) + 0.05 * np.sin(3 * a + y[i] * 0.03) + 0.022 * np.sin(5 * a + y[i] * 0.11); f = np.abs(np.sin(7.5 * q)); fine = 0.5 + 0.5 * np.sin(38 * q + 2 * np.sin(y[i] * 0.05 + 2 * a))
        g = np.clip(f / 0.42, 0, 1) ** 0.6; r = R[i] * (0.9 + 0.105 * g); V.append(np.stack([r * np.sin(a), -r * np.cos(a) * 0.92 + 0.012, np.full(na, Z(y[i])) - 0.012 * (1 - g) * (y[i] > 780)], 1)); H.append(np.clip(f * 0.86 + 0.16 * fine * (f > 0.5), 0, 1.1))
    V = np.vstack(V + [[[0, 0.012, Z(470)]], [[0, 0.012, Z(826) - 0.004]]]); H = np.concatenate(H + [[0.5, 0.2]]); m = nz * na
    F = [[i * na + j, i * na + (j + 1) % na, i * na + na + (j + 1) % na, i * na + na + j] for i in range(nz - 1) for j in range(na)] + [[m, (j + 1) % na, j] for j in range(na)] + [[m + 1, m - na + j, m - na + (j + 1) % na] for j in range(na)]
    C = ramp(H, [(0.0, "#5E1A12"), (0.17, "#8C2A1A"), (0.34, "#C04A20"), (0.72, "#D9632A"), (0.93, "#EC8A3A"), (1.05, "#F2A24A")])
    edge = np.clip(np.abs(np.arctan2(V[:, 0], -V[:, 1])) / 1.5, 0, 1) ** 1.6; dim = np.clip((0.2 - V[:, 2]) / 0.09, 0, 1); q = np.clip(0.62 * edge + 0.4 * dim, 0, 0.8)[:, None]; C = C * (1 - q) + C * np.array([0.72, 0.36, 0.5]) * q
    b.add("pepper", outward((V, F)), None, "body", tint=C, fuse=False, surface="skin")


def add_leaves(b):
    rs = np.random.RandomState(8); T1, T2, T3 = (LEAF, LEAF2, LEAF3), (LEAF, "#416F35", "#548944"), (DEEP, DEEP2, "#3B6C42")
    way = lambda a, z: np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), z])
    def ring(tag, A, r0, z0, dip, L, w, tones, curl, y0=0.0):
        for i, a in enumerate(A):
            a = a + rs.uniform(-4, 4); d = way(a, -dip); p = way(a, 0) * r0 * (1, 0.92, 1) + (0, y0, z0 + 0.004 * (i % 2)); l = L * rs.uniform(0.9, 1.1)
            leaf(b, f"{tag}{i}", p, d, np.cross(np.cross(d, (0, 0, 1.0)), d) + way(a, 0) * 0.4, l, w * rs.uniform(0.94, 1.08), "body", tones, curl=curl, teeth=3, thick=0.0115)
    ring("under", np.arange(22, 382, 36), 0.125, 0.472, 0.42, 0.15, 0.13, T3, -0.3); ring("ruff", np.arange(0, 360, 36), 0.105, 0.494, 0.26, 0.165, 0.15, T1, -0.34); ring("top", np.arange(20, 380, 40), 0.055, 0.514, 0.18, 0.16, 0.135, T2, -0.28)
    ring("cape", (100, 126, 153, 180, 207, 234, 260), 0.14, 0.44, 1.35, 0.3, 0.17, T3, -0.12, 0.012); ring("cape2", (112, 140, 168, 196, 224, 250), 0.13, 0.47, 1.0, 0.215, 0.17, T1, -0.2, 0.012)
    for i, (x, y, dx, L, w) in enumerate(((0.05, 0.1, 0.05, 0.25, 0.13), (-0.02, 0.105, -0.35, 0.23, 0.12), (0.1, 0.105, 0.5, 0.2, 0.11))):            # those that stand up behind the small head
        leaf(b, f"stand{i}", (x, y, 0.47), (dx, -0.06, 1), (0.35, -1, 0.1), L, w, "body", T3, curl=0.05, teeth=5, thick=0.0115)
    for s, B in ((1, "legR"), (-1, "legL")):                                          # the torn green where the thigh meets the pepper
        for i, a in enumerate((-52, -14, 24, 62)):
            w = math.radians(a); d = np.array([math.sin(w) * 0.5 * s, -math.cos(w) * 0.5, 0.0]); p = np.array([0.14 * s, 0, 0.19]) + d * 0.15
            b.add(f"tuft{i}{s}", lick([p - (0, 0, 0.02), p + d * 0.02 + (0, 0, 0.022), p + d * 0.0 + (0.004 * s, 0, 0.062)], [0.02, 0.0185, 0.001], d, 0.5), MOSS, B, fuse=False, surface="leaf")


def flop(b, name, bone, L, W, face, tones, thick=0.013, tilt=0.0):
    """A long broad leaf that arches over and falls: a rib, one half in the shade."""
    P = spline(L, n=26); t = np.linspace(0, 1, 26); w = np.interp(t, np.linspace(0, 1, len(W)), W) / 2; (V, F), a, u, f = vane(P, w, w, face, thick, tilt)
    C = ramp(a, [(0, tones[0]), (0.35, tones[1]), (1, tones[2])]) * np.where(u < -0.5, 0.74, 1.0)[:, None] * np.where(f < 0, 0.9, 1.0)[:, None]; C[np.abs(u) < 0.2] *= 1.18
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="leaf")


def add_cap(b):
    """The jester's cap: four leaves that rise from the red head and fall, a chili at each point."""
    o = HR.o; X, Y = np.array([0.853, 0.522, 0]), np.array([0, 0, 1.0]); N = np.array([0.522, -0.853, 0]); q = lambda x, y, n=0.0: o + X * (x - 385) * K * G + Y * (350 - y) * K * G + N * n
    L = [([q(368, 250), q(352, 170), q(312, 100), q(258, 88, 0.01), q(222, 118, 0.02), q(207, 158, 0.025)], [0.06, 0.13, 0.125, 0.085, 0.05, 0.02]), ([q(400, 250), q(425, 185), q(470, 138), q(508, 138, 0.01), q(532, 172, 0.02), q(540, 214, 0.02)], [0.05, 0.1, 0.1, 0.078, 0.045, 0.018]),
         ([q(350, 250, 0.03), q(300, 205, 0.05), q(248, 190, 0.06), q(208, 220, 0.065), q(192, 262, 0.07), q(188, 300, 0.07)], [0.05, 0.085, 0.085, 0.06, 0.036, 0.016]), ([q(400, 250, -0.05), q(430, 195, -0.1), q(440, 170, -0.15), q(440, 195, -0.195), q(438, 245, -0.21)], [0.05, 0.1, 0.09, 0.055, 0.018])]
    for i, (P, W) in enumerate(L):
        flop(b, f"cap{i}", HR.bone, P, W, N + (0, 0, 0.35) if i < 3 else (0.85, 0.5, 0.35), (LEAF, "#47733A", "#6C9A4C"), 0.014, tilt=(8, -8, 12, 0)[i])
        e = np.array(P[-1]); d = unit(*(np.array(P[-1]) - np.array(P[-2]))); d = unit(*(d + (0, 0, -0.8)))
        V, F = tube([e + d * 0.003, e + d * 0.016, e + d * 0.032, e + d * 0.05, e + d * 0.06], [0.012, 0.0215, 0.0205, 0.0105, 0.002], seg=12, per=3); t = (V - e) @ d / 0.06
        b.add(f"chili{i}", outward((V, F)), None, HR.bone, tint=ramp(t, [(0, "#E0502E"), (0.5, "#CF3322"), (1, "#8E1E18")]), fuse=False, surface="skin")
        for j in range(4):
            a = 2 * math.pi * j / 4 + 0.4; c, s = _gl.axes(d) if hasattr(_gl, "axes") else (np.array([1.0, 0, 0]), np.array([0, 1.0, 0])); w = c * math.cos(a) + s * math.sin(a); b.add(f"cup{i}{j}", lick([e - d * 0.004, e + w * 0.017 + d * 0.004, e + w * 0.024 + d * 0.02], [0.007, 0.0085, 0.001], w, 0.5), "#4C7A38", HR.bone, fuse=False, surface="leaf")
    b.add("capbase", outward(ell(HR.p(0, 94, 0.0), np.array([84, 82, 36]) * HR.g, sub=3)), LEAF2, HR.bone, fuse=False, surface="leaf")
    for i in range(15):                                                              # the torn green edge it sits by
        a = i * 24 + 7; r = 0.88 + 0.04 * (i % 2); p = HR.p(a, 94, 0.55); w = HR.way(a); l = 1.0 + 0.25 * (i % 3); flop(b, f"edge{i}", HR.bone, [p, p + w * 0.034 * r + (0, 0, 0.008), p + w * 0.062 * l + (0, 0, -0.006), p + w * 0.083 * l + (0, 0, -0.026 + 0.03 * (i % 2))], [0.042, 0.052, 0.036, 0.002], w * 0.55 + (0, 0, 1.0), ("#3C6832", "#527F3C", "#6C9A4C"), 0.0115)
    for i in range(6):
        a = i * 60 + 12; p = HR.p(a, 98, 0.3); w = HR.way(a); flop(b, f"cresting{i}", HR.bone, [p, p + w * 0.016 + (0, 0, 0.03), p + w * 0.034 + (0, 0, 0.062)], [0.04, 0.04, 0.002], w + (0, 0, 0.3), ("#3C6832", "#527F3C", "#6C9A4C"), 0.0115)


def add_hair(b):
    """The green head's shock of ragged leaves and the stub of its stalk; the small one's stalk and collar."""
    rs = np.random.RandomState(3); h = HG; k = h.g
    for i in range(33):
        ring_ = i % 3; a = i * 137.5 + 20; v = (60, 84, 98)[ring_]; f = (0.86, 0.66, 0.34)[ring_]; w = h.way(a); near = math.cos(math.radians(a)); L = (0.135, 0.15, 0.125)[ring_] * rs.uniform(0.85, 1.2)
        if ring_ == 0 and near > 0.45:
            continue                                                                    # none over the face
        d = unit(*(w * (1.0, 0.85, 0.5)[ring_] + (0, 0, (0.3, 0.75, 1.3)[ring_]))); s = np.cross((0, 0, 1.0), w) * rs.choice([-1, 1]); p = h.p(a, v, f)
        P = [p - d * 0.012, p + d * L * 0.36 - (0, 0, 0.004), p + d * L * 0.72 + s * 0.012 - (0, 0, 0.008), p + d * L * 0.96 + s * 0.034 + (0, 0, 0.016)]
        flop(b, f"hair{i}", h.bone, P, [0.04, 0.05, 0.034, 0.0015], w * (0.5, 0.8, 1.2)[ring_] + (0, 0, 0.8), ("#336B2F", "#458A3B", "#66A850"), 0.0125)
    o = h.o + (0, 0, 98 * k); bough(b, "stalk", [o, o + (0.012, 0.0, 0.05), o + (0.006, -0.004, 0.09), o + (-0.02, -0.01, 0.122)], [0.03, 0.021, 0.0165, 0.0185], h.bone, ribs=5, n=16, seg=12, tones=("#2F6A2E", "#4A8E3E", "#74AE58"))
    h = HS; o = h.o + (0, 0, 57 * h.g); bough(b, "stem", [o, o + (0.004, 0.0, 0.026), o + (-0.004, -0.004, 0.047), o + (-0.022, -0.01, 0.058)], [0.017, 0.0095, 0.0085, 0.0095], h.bone, ribs=4, n=12, seg=10, tones=("#3C7432", "#528C40", "#74AA54"))
    for i in range(7):
        a = i * 360 / 7 + 10; w = h.way(a); p = o + w * 0.008; flop(b, f"calyx{i}", h.bone, [p + (0, 0, 0.004), p + w * 0.024 + (0, 0, 0.0025), p + w * 0.046 - (0, 0, 0.015)], [0.022, 0.026, 0.0015], w * 0.4 + (0, 0, 1.0), ("#3C7432", "#4C883C", "#5E9A48"), 0.009)


def hand(b, tag, bone, w, fwd, up, size=1.0, spread=(-0.9, -0.32, 0.25, 0.8), curl=0.5):
    """A claw of four long root fingers and a thumb from the wrist w: fwd the way they reach, up the back of the hand."""
    w, f = np.array(w, float), unit(*fwd); u = np.array(up, float); u = unit(*(u - f * (u @ f))); s = np.cross(f, u); tones = (ROOTDK, ROOT, "#6E8440")
    b.add(tag + "palm", outward(ell(w + f * 0.012 * size, np.array([0.027, 0.027, 0.024]) * size, sub=3)), ROOT, bone, fuse=False)
    for i, q in enumerate(spread):
        d = unit(*(f + s * q)); L = (0.088, 0.1, 0.098, 0.08)[i] * size; p = w + s * q * 0.02 * size + f * 0.012 * size
        P = [p, p + d * L * 0.42 + u * 0.012 * size, p + d * L * 0.78 - u * L * 0.12 * curl, p + d * L * 0.98 - u * L * 0.62 * curl]
        bough(b, f"{tag}finger{i}", P, [0.0165 * size, 0.0135 * size, 0.0115 * size, 0.0022], bone, ribs=3, n=13, seg=9, deep=0.07, tones=tones)


def add_arms(b):
    t = (ROOTDK, ROOT, ROOTLT); kw = dict(ribs=5, n=30, seg=16, deep=0.12, tones=t)
    bough(b, "armfront", [(0.165, 0.0, 0.405), (0.224, -0.02, 0.36), (0.243, -0.085, 0.305), (0.195, -0.17, 0.29), (0.128, -0.222, 0.302)], [0.034, 0.036, 0.034, 0.027, 0.021], "armR", **kw); hand(b, "front", "armR", (0.122, -0.228, 0.303), (-1, -0.32, -0.12), (0.1, -0.35, 1), 1.12, curl=0.8)
    bough(b, "armhigh", [(-0.165, -0.01, 0.41), (-0.225, -0.03, 0.345), (-0.275, -0.06, 0.325), (-0.315, -0.085, 0.37), (-0.325, -0.1, 0.43)], [0.034, 0.034, 0.03, 0.026, 0.021], "armL", **kw); hand(b, "high", "armL", (-0.326, -0.102, 0.436), (-0.25, -0.5, 1), (-0.35, 0.8, 0.5), 1.05, curl=0.75)
    bough(b, "armlow", [(-0.17, -0.005, 0.36), (-0.225, -0.012, 0.31), (-0.262, -0.03, 0.255), (-0.275, -0.05, 0.215)], [0.03, 0.03, 0.026, 0.021], "armL", **kw); hand(b, "low", "armL", (-0.277, -0.053, 0.208), (-0.12, -0.32, -1), (-0.7, -0.75, 0.1), 1.05, curl=0.45)
    for i, (p, d, B) in enumerate((((-0.3, -0.07, 0.36), (-0.35, -0.3, 0.7), "armL"), ((-0.33, -0.09, 0.42), (0.6, -0.1, 0.75), "armL"), ((-0.265, -0.04, 0.24), (0.8, -0.5, 0.15), "armL"), ((-0.27, -0.03, 0.24), (-0.9, -0.2, 0.05), "armL"), ((0.16, -0.205, 0.335), (-0.35, -0.2, 0.7), "armR"), ((0.15, -0.21, 0.32), (0.1, -0.6, -0.75), "armR"))):
        leaf(b, f"sprig{i}", p, d, (0.45, -0.85, 0.2), 0.062, 0.034, B, (LEAF2, LEAF3, "#79A857"), curl=-0.1, teeth=2, thick=0.009)


def add_vines(b):
    """Thorny runners from behind the ruff, each with a small flame for a bud."""
    V = [([(0.1, 0.09, 0.45), (0.2, 0.11, 0.495), (0.285, 0.09, 0.47), (0.335, 0.07, 0.47), (0.35, 0.06, 0.51)], (0.05, 0, 1)), ([(0.22, 0.1, 0.49), (0.27, 0.075, 0.455), (0.3, 0.05, 0.42), (0.34, 0.035, 0.425)], (0.75, -0.2, 0.7)), ([(0.12, 0.1, 0.42), (0.21, 0.12, 0.41), (0.275, 0.1, 0.37), (0.315, 0.08, 0.32)], (0.8, -0.1, -0.35)),
         ([(-0.1, 0.09, 0.45), (-0.19, 0.09, 0.485), (-0.27, 0.06, 0.48), (-0.325, 0.03, 0.5)], (-0.8, -0.2, 0.55)), ([(-0.16, 0.09, 0.47), (-0.215, 0.075, 0.51), (-0.245, 0.06, 0.55)], (-0.25, 0, 1)), ([(-0.1, 0.12, 0.42), (-0.18, 0.15, 0.4), (-0.24, 0.15, 0.36)], (-0.75, 0.1, -0.4)), ([(0.02, 0.13, 0.45), (0.05, 0.2, 0.44), (0.09, 0.225, 0.39)], (0.4, 0.3, 0.9)), ([(-0.03, 0.13, 0.45), (-0.08, 0.2, 0.46), (-0.11, 0.21, 0.51)], (-0.2, 0.1, 1))]
    for i, (P, d) in enumerate(V):
        b.add(f"vine{i}", outward(tube(P, np.linspace(0.0105, 0.0075, len(P)), seg=8, per=5)), "#5B6E34", "body", fuse=False); L = spline(P, per=8); e = np.array(P[-1]); d = unit(*d)
        for j, f in enumerate((0.35, 0.52, 0.68, 0.84)):
            q = L[int(f * (len(L) - 1))]; w = np.array([0.35 * (-1) ** j, -0.2, (-1) ** j]); b.add(f"thorn{i}{j}", lick([q, q + w * 0.011, q + w * 0.023], [0.0068, 0.0052, 0.0006], (1, 0, 0), 0.9), "#D9532C", "body", fuse=False)
        n = np.array([0.5, -0.85, 0.1]) if e[1] < 0.18 else np.array([-0.4, 0.9, 0.1]); s = np.cross(n, d); Q = [e, e + d * 0.018, e + d * 0.042 + s * 0.005, e + d * 0.072 - s * 0.006]; W, F = lick(Q, [0.0095, 0.0195, 0.0145, 0.001], n, 0.8); t = np.clip((W - e) @ d / 0.072, 0, 1)
        b.add(f"bud{i}", (W, F), None, "body", tint=ramp(t, [(0, "#C93A20"), (0.3, "#EE6A24"), (0.6, "#F79A38"), (1, "#E8502A")]), fuse=False, glow=(0.9, 0.3, 0.08))


def habanerogue(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k); add_heads(b); tree = b.skin(VOXEL); add_mouths(b, tree); add_legs(b); add_paints(b)
    add_body(b); add_leaves(b); add_cap(b); add_hair(b); add_vines(b); b.build(voxel=VOXEL, smooth=4, band=0.008, wband=0.04)
    P, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(P.tolist(), F); q = HR.g
    red = [Spot(HR, T, 33, 36, s) for s in (1, -1)]; green = [Spot(HG, T, 28, 34, s) for s in (1, -1)]; small = [Spot(HS, T, 25, 0, s) for s in (1, -1)]
    SOCK = [(10, 31), (22, 18), (26, -1), (17, -19), (0, -26), (-17, -25), (-31, -17), (-20, -8), (-11, 12), (-2, 24)]; m = lambda O, g=1.0: [(u * g * q, v * g * q) for u, v in O]; glow = lambda u, v: ramp(np.hypot(u + 2 * q, v + 2 * q) / (18 * q), [(0, "#FFE08A"), (0.4, "#FFC85A"), (0.62, "#FF9A2E"), (1.0, "#E2601C")])
    def lay(state):
        for i, f in enumerate(red):
            so.eye(b, f, f"red{i}", state, [(m(SOCK, 1.13), "#2B0D08", None, 0.0036), (m(SOCK), "#6E2410", None, 0.005), (so.oval(18.5 * q, 18.5 * q, (-2 * q, -3 * q), n=22), glow, (0.95, 0.5, 0.1), 0.0066)], (28 * q, 25 * q), "#2B0D08", brow=(0.1, 0.62), bone=HR.bone, line=0.36, fine=0.012, width=1.0)
        for i, f in enumerate(green):                                              # screwed shut: a line that falls to the nose; only fury opens it
            line = lambda n, P, w, l=0.0036: b.add(f"green{n}{i}", cutout(f.at, so.stroke([(u * HG.g, v * HG.g) for u, v in P], w * HG.g), l, 0.006, 0.012), INK, HG.bone, fuse=False, surface="skin")
            if state in ("Open", "Shut"):
                line("a", [(-20, -22), (-8, -11), (8, -3), (27, 5)], 8.5); line("b", [(4, -13), (15, -11), (26, -9)], 5)
            elif state == "Fierce":
                A = [(u * HG.g, v * HG.g) for u, v in ((-21, -20), (-8, -3), (10, 9), (28, 12), (24, -4), (8, -14), (-8, -19))]; b.add(f"greenw{i}", cutout(f.at, [(u * 1.0, v) for u, v in so.oval(26 * HG.g, 9 * HG.g, (3 * HG.g, -6 * HG.g), n=20)], 0.003, 0.006, 0.012), INK, HG.bone, fuse=False, surface="skin"); b.add(f"greeni{i}", cutout(f.at, A[:4] + A[4:], 0.0046, 0.006, 0.012), "#E9DB6E", HG.bone, fuse=False, surface="skin"); b.add(f"greenp{i}", cutout(f.at, so.oval(4.5 * HG.g, 8 * HG.g, (2 * HG.g, -4 * HG.g), n=14), 0.0062, 0.006, 0.012), INK, HG.bone, fuse=False, surface="skin")
            else:
                so.eye(b, f, f"green{i}", state, [], (24 * HG.g, 20 * HG.g), INK, bone=HG.bone, line=0.36, fine=0.012, width=1.0)
        for i, f in enumerate(small):
            p = HS.g; A = [(u * p, v * p) for u, v in ((-15, -6), (-4, 0), (8, 7), (17, 12), (16, 2), (8, -6), (-4, -9))]
            so.eye(b, f, f"small{i}", state, [([(u * 1.2, v * 1.38) for u, v in A], "#20391B", None, 0.003), (A, "#F4C67E", None, 0.0046), (so.oval(4.2 * p, 5.2 * p, (2.5 * p, -0.5 * p), n=14), "#B2481E", None, 0.006)], (15 * p, 12 * p), "#20391B", brow=(0.0, 0.42), bone=HS.bone, line=0.4, fine=0.01, width=1.0)
    states(b, lay); add_arms(b); ob = b.build(name="arms"); eased(ob, "armR", "body", 0.45); eased(ob, "armL", "body", 0.7); k.export(out)


if __name__ == "__main__":
    habanerogue(*args())
