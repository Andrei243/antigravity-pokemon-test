# Flytrapex (No. 2455 of our own, grown from Carnivine) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/flytrapex.py -- <the export's Flytrapex.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2455-Flytrapex.jpg) and its three views: Carnivine that has taken root.
# The new thing is the second jaw: two great traps, wide open, on two thick necks that part from one gnarled bole and look
# each to its own side, green without and wine red within, fanged all round, a collar of leaves behind each and a drop of
# lit nectar at the lip. The bole is purple wood with green cords twisted up it, a crown of leaves at its back; its arms
# are bundles of leafy vines; it stands on four knuckled roots. It has no eyes: the five states are bark.
# Joints: body (0, 0, 0.584), arm (0.042, 0, 0.416), vines (0, 0, 0.405). The roots and the bole's foot are the root's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, loop, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp, vane = g_.Bird, g_.ramp, g_.vane
steady = sibling("tripluma").steady
normals = sibling("atlascross").normals

JAW, JAW2, JAW3, RIM = "#47823A", "#6FAA50", "#2D5C2A", "#87AC5E"
NECK, CORD, BOLE, BOLE2 = "#3F6532", "#486636", "#463B44", "#332A34"
MEAT, MEAT2, DEEP, TONGUE, TONGUE2 = "#8A3A67", "#A9527F", "#3F1733", "#BE5C8C", "#8E3B66"
TOOTH, TOOTH2, THORN, THORN2 = "#DCD3AC", "#9E9068", "#8E6A6A", "#5F4653"
LEAF, LEAF2, LEAF3, VINE, VINE2, KNOB = "#296126", "#3C7E30", "#62A042", "#425E30", "#5B4A46", "#7C5A66"
NECTAR = "#FFC02E"
VOXEL, SMOOTH = 0.0082, 3


def leaf(b, name, p, d, n, L, w, bone, tones=(LEAF, LEAF2, LEAF3), curl=-0.12, teeth=4, thick=0.0085, mirror=False):
    """A saw-edged leaf from p along d, its face toward n, one half in shade, its tip falling by curl of its length."""
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d)))
    t = np.array([0.0, 0.07] + [x for i in range(teeth) for x in (0.16 + 0.74 * i / teeth + 0.1, 0.16 + 0.74 * i / teeth + 0.125)] + [0.93, 1.0])
    env = np.interp(t, [0, 0.07, 0.24, 0.45, 0.7, 0.9, 1], [0.08, 0.22, 0.86, 1.0, 0.72, 0.34, 0.02]); saw = np.ones(len(t)); saw[3:-2:2] = 0.68
    P = p + d * (t * L)[:, None] + n * (L * (0.1 * np.sin(np.pi * t) + curl * t ** 2))[:, None]
    (V, F), s, u, f = vane(P, env * saw * w / 2, env * saw * w / 2, n, thick)
    C = ramp(s, [(0, tones[0]), (0.45, tones[1]), (1, tones[2])]) * np.where(u < -0.5, 0.72, 1.0)[:, None]; C[np.abs(u) < 0.2] *= 1.12
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, surface="leaf")


def thorn(b, name, p, d, L, r, bone, hook=(0, 0, 0), tones=(THORN2, THORN), n=5, mirror=False):
    p, d = np.array(p, float), unit(*d); x = unit(*np.cross(d, (0.11, 0.27, 0.95))); z = np.cross(x, d); q = np.linspace(0, 2 * math.pi, n, endpoint=False); V = []
    for t, g in ((-0.12, 1.0), (0.5, 0.64)):
        V += [p + d * L * t + np.array(hook) * t * t + (x * math.cos(a) + z * math.sin(a)) * r * g for a in q]
    V.append(p + d * L + np.array(hook)); F = [[j, (j + 1) % n, n + (j + 1) % n, n + j] for j in range(n)] + [[n + j, n + (j + 1) % n, 2 * n] for j in range(n)] + [list(range(n))[::-1]]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.array([srgb(tones[0])] * n + [srgb(tones[1])] * (n + 1)), fuse=False, mirror=mirror, surface="shell")


# ---- the bole and the roots ---------------------------------------------------------------------------------------------------
def bole(a, z, lift=0.0):
    """The skin of the trunk, a radians round from the front toward +X, at a height."""
    r = np.interp(z, [0.2, 0.235, 0.29, 0.36, 0.43, 0.49, 0.545, 0.6], [0.075, 0.118, 0.148, 0.158, 0.142, 0.116, 0.1, 0.09]) + lift
    return np.stack([np.sin(a) * r * 1.04, 0.012 - np.cos(a) * r * 0.94, z], -1)


# foot: which way each root goes (degrees round from the front toward +X), how far its knee and its foot stand, its knee's height
ROOTS = [(38, 0.232, 0.296, 0.285), (-52, 0.236, 0.31, 0.29), (118, 0.23, 0.3, 0.275), (-132, 0.225, 0.292, 0.27)]


def add_bole(b):
    k = b.k
    k.add("bole", ell((0, 0.012, 0.35), (0.156, 0.142, 0.14)), BOLE, "root")
    k.add("shaft", tube([(0, 0.012, 0.42), (0, 0.012, 0.475), (0, 0.016, 0.505)], [0.125, 0.108, 0.09], seg=22), BOLE, "body")
    k.add("tap", ell((0, 0.012, 0.225), (0.095, 0.088, 0.07)), BOLE, "root")
    # cords of green wood twisted up it into the necks
    for i, (a0, a1, r) in enumerate(((-2.85, -2.2, 0.018), (-2.4, -1.9, 0.0155), (-2.0, -1.3, 0.019), (-1.55, -1.05, 0.0145), (-1.25, -0.55, 0.02), (-0.85, -0.62, 0.0145), (-0.5, 0.42, 0.0195), (-0.12, -0.36, 0.0155), (0.3, 0.62, 0.021), (0.62, 1.0, 0.0145), (0.95, 0.8, 0.019), (1.4, 1.42, 0.0185), (1.75, 1.3, 0.0145), (2.1, 1.9, 0.0185), (2.45, 2.75, 0.0145), (2.85, 2.5, 0.0185))):
        z = np.linspace(0.225 + 0.02 * (i % 3), 0.55 - 0.045 * (i % 2) - 0.02 * math.cos(a1) ** 2, 9); a = a0 + (a1 - a0) * np.linspace(0, 1, 9) + 0.16 * np.sin(np.linspace(0, 7, 9) + i * 1.9)
        k.add(f"cord{i}", tube(bole(a, z, -0.003), np.interp(np.linspace(0, 1, 9), [0, 0.3, 0.7, 1], [0.012, r, r * 0.85, r * 0.8]), seg=10, per=4), CORD, "root" if i % 2 else "body")
    k.paint(lambda P: 0.75 * (1 - smoothstep(0.2, 0.3, P[:, 2])), BOLE2, on=["bole", "tap", "cord"])
    for i, (a, kr, fr, kz) in enumerate(ROOTS):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([-d[1], d[0], 0]); o = np.array([0, 0.012, 0])
        kn = o + d * kr + (0, 0, kz); an = o + d * (fr - 0.012) + (0, 0, 0.09)
        k.add(f"root{i}", tube([o + d * 0.09 + (0, 0, 0.225), o + d * 0.165 + (0, 0, 0.262), kn, o + d * (kr + 0.052) + (0, 0, kz * 0.62), an], [0.058, 0.052, 0.052, 0.044, 0.036], seg=16), BOLE, "root")
        for j, (u, h) in enumerate(((0.75, 0.0), (-0.65, 0.3), (0.05, 1.0))):                       # green cords down it
            r = 0.045
            w = lambda c, g: c + e * u * r * g + (d * 0.4 + (0, 0, 0.75)) * r * g * (0.6 + 0.4 * h)
            k.add(f"rcord{i}{j}", tube([w(o + d * 0.14 + (0, 0, 0.255), 1.0), w(kn, 1.0), o + d * (kr + 0.062) + e * u * 0.036 + d * 0.03 + (0, 0, kz * 0.62), an + e * u * 0.024 + d * 0.022], [0.0125, 0.0165, 0.0165, 0.013], seg=9, per=5), CORD, "root")
        # toes: four rootlets that spread over the ground
        for j, (t, L, r) in enumerate(((-52, 0.1, 0.021), (-14, 0.125, 0.0225), (24, 0.115, 0.022), (150, 0.075, 0.018))):
            g = math.radians(t); f = d * math.cos(g) + e * math.sin(g); s = f * 0.0 + e * 0.018 * math.sin(j * 2.1 + i)
            k.add(f"toe{i}{j}", tube([an - (0, 0, 0.004), an + f * L * 0.32 - (0, 0, 0.042), an * (1, 1, 0) + f * L * 0.72 + s + (0, 0, 0.0235), an * (1, 1, 0) + f * L * 1.1 + (0, 0, 0.0115)], [0.032, r * 1.15, r * 0.92, 0.0095], seg=12, per=5), BOLE if j in (0, 3) else CORD, "root")
        b.add(f"knuckle{i}", outward(ell(kn + d * 0.02 + (0, 0, 0.032), (0.031, 0.031, 0.024), sub=3)), KNOB, "root", fuse=False, surface="shell")
        b.add(f"wart{i}", outward(ell(kn + d * 0.05 + e * 0.022 - (0, 0, 0.03), (0.014, 0.014, 0.014), sub=2)), "#8A7A5C", "root", fuse=False, surface="shell")
        leaf(b, f"rootleaf{i}", kn + e * 0.036 + d * 0.012 - (0, 0, 0.02), e * 0.7 + d * 0.5 + np.array([0, 0, -0.5]), d + e * 0.6 + np.array([0, 0, 0.4]), 0.07, 0.036, "root", teeth=2)


# ---- the necks and the jaws -----------------------------------------------------------------------------------------------------
NECKS = {1: [(0.028, 0.004, 0.5), (0.105, -0.008, 0.575), (0.17, -0.004, 0.655), (0.128, 0.028, 0.745), (0.085, 0.034, 0.815), (0.122, -0.012, 0.862)],
         -1: [(-0.028, 0.004, 0.5), (-0.095, -0.004, 0.56), (-0.132, 0.0, 0.64), (-0.076, 0.03, 0.715), (-0.046, 0.028, 0.785), (-0.09, -0.016, 0.812)]}
NECKR = [0.074, 0.067, 0.058, 0.051, 0.049, 0.047]
# each trap: its hinge, the way it looks (degrees round from the front toward its own side), its pitch, its size
TRAPS = {1: ((0.142, -0.035, 0.842), 50, 6, 1.0), -1: ((-0.108, -0.04, 0.794), 58, 2, 1.0)}


class Trap:
    """One jaw, laid out looking along x with y to its left and z up, about its hinge."""

    def __init__(self, b, s):
        self.b, self.s = b, s; h, yaw, pitch, self.R = TRAPS[s]; self.h = np.array(h)
        a, p = math.radians(yaw) * s, math.radians(pitch); f = np.array([math.sin(a), -math.cos(a), 0]); y = np.array([-f[1], f[0], 0]); z = np.array([0, 0, 1.0])
        self.M = np.stack([f * math.cos(p) + z * math.sin(p), y, z * math.cos(p) - f * math.sin(p)])
        self.tag = "R" if s > 0 else "L"

    def put(self, V):
        return self.h + np.asarray(V, float) * self.R @ self.M

    def add(self, name, shape, tint, surface="leaf", **kw):
        V, F = shape; V, F = outward((self.put(V), F))
        kw.setdefault("fuse", False); t = tint if isinstance(tint, np.ndarray) else None
        self.b.add(name + self.tag, (V, F), None if t is not None else tint, "body", tint=t, surface=surface, **kw)

    def lid(self, name, L, W, H, lift, up, teeth, long):
        """Half of the trap: a bowl hinged at its back and turned lift degrees up, its hollow the other way from up."""
        q = math.radians(lift); ax, nz = np.array([math.cos(q), 0, math.sin(q)]), np.array([-math.sin(q), 0, math.cos(q)]) * up
        n, m = 40, 8; th = np.linspace(0, 2 * math.pi, n, endpoint=False)                       # 0 the tip, pi the hinge
        def rim(t, g=1.0):
            x = L * (0.5 + 0.5 * g * np.cos(t)); y = W / 2 * g * np.sin(t) * (1 + 0.12 * np.cos(t)); wave = 0.022 * L * np.cos(2 * t) * g ** 2
            return x, y, wave
        def at(t, g, h):
            x, y, w = rim(t, g); return ax * x + np.array([0, 1.0, 0]) * y + nz * (h * math.sqrt(max(1 - g * g, 0)) ** 0.85 - abs(w))
        G = np.sin(np.linspace(math.pi / 2, 0.0, m)); V, C = [], []
        for side, h in ((0, H), (1, H * 0.78)):
            for i, g in enumerate(G):
                for t in th:
                    V.append(at(t, g if side == 0 else g * 0.94, h - 0.008 * side)); x = (1 - g * math.cos(t)) / 2                       # x: 0 at the tip, 1 at the hinge
                    if side == 0:
                        C.append(ramp([g], [(0, JAW2), (0.45, JAW), (0.92, JAW3)])[0] * (1.0 if up > 0 else 0.86))
                    else:
                        rib = 1 + 0.13 * math.cos(11 * t) * g; C.append(ramp([x], [(0, MEAT2), (0.4, MEAT), (0.95, DEEP)])[0] * rib)
        N = n * m; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]
        F = F + [[N + x for x in f[::-1]] for f in F] + [[(j + 1) % n, j, N + j, N + (j + 1) % n] for j in range(n)]
        self.add(name, (np.array(V), F), np.clip(np.array(C), 0, 1))
        self.add(name + "rim", loop([at(t, 0.985, 0.0) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 0.0098, seg=8, per=2), RIM)
        for i in range(teeth):
            t = math.radians(-138 + 276 * i / (teeth - 1)); p = at(t, 0.94, 0.0); o = np.array([0, math.sin(t), 0]) + ax * math.cos(t)
            Ln = long * (0.62 + 0.38 * math.cos(t / 1.6)) * (1.12 if i % 2 else 0.86); r = 0.0125 * (0.8 + 0.3 * math.cos(t / 1.6))
            d = unit(*(-nz + o * 0.2)); x = unit(*np.cross(d, o)); z = np.cross(x, d); V = []
            for g, c in ((-0.1, 1.0), (0.45, 0.72)):
                V += [p + d * Ln * g + (x * math.cos(a) + z * math.sin(a)) * r * c for a in np.linspace(0, 2 * math.pi, 5, endpoint=False)]
            V.append(p + d * Ln - o * Ln * 0.22); K = [[j, (j + 1) % 5, 5 + (j + 1) % 5, 5 + j] for j in range(5)] + [[5 + j, 5 + (j + 1) % 5, 10] for j in range(5)] + [[4, 3, 2, 1, 0]]
            self.add(f"{name}tooth{i}", (np.array(V), K), np.array([srgb(TOOTH2)] * 5 + [srgb(TOOTH)] * 6), surface="shell")
        return at

    def drop(self, name, p, L, r):
        """A drop of nectar hanging from p."""
        q = np.array([[0, 0.0], [0.13, 0.03], [0.2, 0.25], [0.42, 0.5], [0.92, 0.72], [1.0, 0.86], [0.72, 1.0], [0, 1.06]])
        c = self.put(p); a = np.linspace(0, 2 * math.pi, 14, endpoint=False); V = [c]; F = []
        for x, z in q[1:-1]:
            V += [c + np.array([math.cos(t) * x * r, math.sin(t) * x * r, -z * L]) for t in a]
        V.append(c - (0, 0, L * 1.06)); m = len(q) - 2; e = len(V) - 1
        F += [[0, 1 + (j + 1) % 14, 1 + j] for j in range(14)] + [[1 + i * 14 + j, 1 + i * 14 + (j + 1) % 14, 15 + i * 14 + (j + 1) % 14, 15 + i * 14 + j] for i in range(m - 1) for j in range(14)] + [[1 + (m - 1) * 14 + j, 1 + (m - 1) * 14 + (j + 1) % 14, e] for j in range(14)]
        V = np.array(V); C = ramp((c[2] - V[:, 2]) / L, [(0, "#FFF0A8"), (0.5, "#FFD24A"), (1, "#FBAA20")])
        self.b.add(name + self.tag, outward((V, F)), None, "body", tint=C, fuse=False, glow=NECTAR)


def add_heads(b):
    k = b.k
    for s in (1, -1):
        tag = "R" if s > 0 else "L"
        k.add("neck" + tag, tube(NECKS[s], NECKR, seg=20), NECK, "body")
        t = Trap(b, s)
        up = t.lid("upper", 0.292, 0.232, 0.088, 21, 1, 15, 0.058)
        low = t.lid("lower", 0.255, 0.212, 0.08, -43, -1, 13, 0.052)
        # the gullet, and the tongue lying in the lower jaw
        t.add("gullet", ell((0.03, 0, -0.008), (0.036, 0.074, 0.045), sub=3), DEEP, surface="skin")
        q = math.radians(-43); ax, nz = np.array([math.cos(q), 0, math.sin(q)]), np.array([-math.sin(q), 0, math.cos(q)])
        V, F = tube([ax * 0.03 - nz * 0.012, ax * 0.095 - nz * 0.03, ax * 0.155 - nz * 0.026, ax * 0.198 - nz * 0.004], [0.042, 0.052, 0.043, 0.02], seg=14, per=4)
        h = V @ nz; line = np.interp(V @ ax, [0.0, 0.03, 0.095, 0.155, 0.198, 0.23], [-0.012, -0.012, -0.03, -0.026, -0.004, 0.0]); V = V - np.outer((h - line) * 0.55, nz)
        t.add("tongue", (V, F), srgb(TONGUE) * (1 - np.clip(1 - np.abs(V[:, 1]) / 0.009, 0, 1)[:, None] * 0.45) + srgb(TONGUE2) * np.clip(1 - np.abs(V[:, 1]) / 0.009, 0, 1)[:, None] * 0.45, surface="skin")
        t.drop("drop", up(0.0, 0.99, 0.0) + (0.004, 0.0, 0.004), 0.092, 0.0255)
        t.drop("bead", up(2.45 if s < 0 else -2.45, 1.02, 0.0) + (0, 0, -0.006), 0.052, 0.0185)
        # the leaves behind it, like a collar
        for i, a in enumerate(np.radians((0, 47, 95, 140, 180, 222, 268, 315))):
            o = np.array([0, math.sin(a), math.cos(a)]); d = np.array([-0.55 + 0.1 * math.sin(i * 2.3), 0, 0]) + o; p = np.array([-0.002, 0, 0]) + o * 0.036
            L = 0.105 + 0.022 * math.sin(i * 1.7 + s)
            leaf(b, f"collar{i}{tag}", t.put(p), d @ t.M, (np.array([-1.0, 0, 0]) - o * 0.35) @ t.M * -1, L, 0.058, "body", tones=(LEAF, LEAF2, LEAF3) if i % 2 else (LEAF, "#3A7E32", LEAF2), curl=0.1)
        # thorns down the back of the neck, warts on its flank
        L = spline(NECKS[s], n=61); R = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 6), NECKR); T, A, B = frames(L)
        rs = np.random.RandomState(3 + s)
        for i, j in enumerate(range(12, 56, 5)):
            c = L[max(j - 9, 0)] + L[min(j + 9, 60)] - 2 * L[j]; o = unit(*(-c + np.array([0, 0.02, 0]))) if i % 2 == 0 else unit(*(A[j] * math.cos(i * 2.2) + B[j] * math.sin(i * 2.2)))
            thorn(b, f"thorn{i}{tag}", L[j] + o * R[j] * 0.93, o + T[j] * 0.25, 0.034, 0.0125, "body")
        for i, j in enumerate((16, 24, 33, 41, 50)):
            o = unit(*(np.array([0.45 * s * (1 if i % 2 else -0.6), -1, 0.1]) - T[j] * (np.array([0.45 * s * (1 if i % 2 else -0.6), -1, 0.1]) @ T[j])))
            r = 0.013 + 0.004 * (i % 3); k.add(f"wart{i}{tag}", outward(ell(L[j] + o * R[j] * 0.95, (r, r, r), sub=2)), "#6E5F58" if i % 2 else "#7D7B52", "body", fuse=False, surface="shell")
    # the green runs down out of the necks into the purple of the bole
    k.paint(lambda P: 0.9 * (1 - smoothstep(0.52, 0.66, P[:, 2])), BOLE, on=["neck"])
    k.paint(lambda P: 0.55 * smoothstep(0.6, 0.78, P[:, 2]), "#50883E", on=["neck"])


# ---- the vines and the leaves ----------------------------------------------------------------------------------------------------
VINES = [([(0.075, 0.05, 0.5), (0.17, 0.03, 0.522), (0.27, -0.005, 0.485), (0.34, -0.035, 0.41), (0.4, -0.05, 0.345), (0.44, -0.055, 0.285)], 0.0175, ((0.3, 1, 0.08), (0.45, -1, 0.092), (0.6, 1, 0.1), (0.74, -1, 0.095), (0.86, 1, 0.09), (0.99, 0, 0.09))),
         ([(0.075, 0.05, 0.475), (0.17, 0.045, 0.425), (0.275, 0.025, 0.405), (0.365, 0.005, 0.445), (0.402, -0.005, 0.53), (0.415, -0.01, 0.605), (0.452, -0.018, 0.63), (0.474, -0.022, 0.592), (0.455, -0.02, 0.568)], 0.016, ((0.24, -1, 0.09), (0.38, -1, 0.1), (0.5, 1, 0.09), (0.6, 1, 0.1), (0.7, -1, 0.092))),
         ([(0.08, 0.04, 0.485), (0.155, 0.0, 0.47), (0.225, -0.05, 0.42), (0.262, -0.085, 0.345), (0.244, -0.1, 0.295), (0.215, -0.094, 0.312), (0.224, -0.09, 0.335)], 0.0145, ((0.34, 1, 0.075), (0.55, -1, 0.08)))]


def add_vines(b):
    for i, (P, r, leaves) in enumerate(VINES):
        L = spline(P, n=61); s = np.linspace(0, 1, 61); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        V, F = tube(L[::2], np.interp(s[::2], [0, 0.3, 0.85, 1], [r, r * 0.86, r * 0.52, 0.0045]), seg=9, per=1)
        near = np.array([((L - v) ** 2).sum(1).argmin() / 60 for v in V]); b.add(f"vine{i}", outward((V, F)), None, "arm{s}", tint=ramp(near, [(0, VINE2), (0.3, VINE), (1, LEAF2)]), fuse=False, mirror=True, surface="leaf")
        for j, (t, side, ln) in enumerate(leaves):
            q = int(t * 60); f = unit(0.35, -1, 0.35); w = unit(*np.cross(f, T[q])) * (side or 0.15); w = w if side else w * 0.2
            leaf(b, f"vineleaf{i}{j}", L[q], T[q] * 0.75 + w, f + 0.25 * w, ln, ln * 0.52, "arm{s}", mirror=True, tones=(LEAF, LEAF2, LEAF3) if (i + j) % 2 else (LEAF, "#3B8333", "#5DA041"), curl=-0.16)
        for j, t in enumerate((0.2, 0.42, 0.56, 0.7, 0.82)):
            q = int(t * 60); o = unit(*np.cross(T[q], (0.4 * (-1) ** j, 1, 0.3 * (-1) ** (j // 2)))) * (-1) ** j; thorn(b, f"vthorn{i}{j}", L[q] + o * r * 0.55, o + T[q] * 0.4, 0.021, 0.0075, "arm{s}", n=4, mirror=True)
    # the crown at the back of the bole, two rows of broad leaves, and a few that sprout through its bark
    n = 0
    for z, tilt, m, L, w in ((0.485, 0.1, 9, 0.17, 0.09), (0.505, 0.6, 9, 0.18, 0.09), (0.52, 1.3, 8, 0.175, 0.085), (0.53, 3.2, 5, 0.14, 0.075)):
        for j in range(m):
            a = math.radians(np.interp(j, [0, m - 1], [82, 278]) + 7 * math.sin(3 * j)); o = np.array([math.sin(a), -math.cos(a), 0]); p = bole(a, z, -0.02)
            leaf(b, f"crown{n}", p, o + np.array([0, 0, tilt]), np.array([0, 0, 1.0]) - o * 0.3 * tilt + np.array([0.25 * math.sin(1.7 * n), 0, 0]), L * (1 + 0.14 * math.sin(2.1 * n)), w, "body", tones=(LEAF, LEAF2, LEAF3) if n % 2 else (LEAF, "#367A2E", "#549A3E"), curl=-0.2); n += 1
    for i, (a, z, d, L) in enumerate(((-0.75, 0.46, (-0.3, -0.5, 1), 0.075), (0.32, 0.5, (0.35, -0.5, 1), 0.08), (0.85, 0.4, (0.55, -0.4, 0.9), 0.088), (-0.3, 0.415, (0.35, -0.6, -0.7), 0.06), (-1.2, 0.41, (-0.8, -0.2, 0.7), 0.08), (1.35, 0.33, (0.8, -0.3, 0.6), 0.066))):
        leaf(b, f"sprout{i}", bole(a, z, 0.004), d, (math.sin(a) * 0.8, -math.cos(a), 0.2), L, L * 0.48, "root" if z < 0.42 else "body", tones=(LEAF2, LEAF3, "#8CC45C"), teeth=2, curl=0.05)
    for i, (a, z) in enumerate(((-1.5, 0.4), (-1.75, 0.33), (-1.35, 0.28), (1.6, 0.42), (1.75, 0.36), (1.45, 0.285), (2.4, 0.38), (-2.5, 0.36), (2.9, 0.31))):
        p = bole(a, z); o = unit(math.sin(a), -math.cos(a), 0.35); thorn(b, f"bthorn{i}", p, o, 0.044, 0.0165, "root")


def flytrapex(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k)
    add_bole(b)
    add_heads(b)
    add_vines(b)
    b.build(voxel=VOXEL, smooth=SMOOTH, band=0.008, wband=0.07)
    # no eyes in the design: two patches of its own bark under the bole, the same whatever the state
    E = []
    for s in (1, -1):
        p, n = np.array([0.02 * s, 0.012, 0.157]), np.array([0, 0, -1.0]); E.append((steady(k, p, n, (0, 1, 0), reach=0.0015), n))
    def lay(state):
        for p, n in E:
            k.decal(p, n, (0.006, 0.006), BOLE2, up=(0, 1, 0), eps=0.0015, rings=4, segs=16)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    flytrapex(*args())
