# Henjourner (No. 2874 of our own, grown from Stonjourner) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/henjourner.py -- <the export's Henjourner.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2874-Henjourner.jpg): Stonjourner grown from a pair of stones to a
# henge: three tall standing stones in a ring, splayed at the foot and blotched with olive lichen, one great lintel over
# them with a face cut into its front (slant lit eyes under long lids, a cut nose, lit strokes on brow and cheeks), and in
# the gap between the stones a disc of pale gold that shines, carved with a fret and eight points of a sun.
# Skeleton: body (0, 0, 0.693): the lintel, the third stone and the disc; leg{s} (+-0.143, 0, 0.577): the two before.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, hull, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g = sibling("glacirune"); Bird = g.Bird
cutout = sibling("totemsight").cutout
cast_on = sibling("pharaurum").cast_on

STONE, STONE_LT, STONE_DK, CRACK, CUT = "#8F9089", "#A6A7A0", "#696A64", "#4A4B46", "#565750"
LICHEN, LICHEN_DK = "#8F8B4A", "#6C6936"
LIT, LIT_DK = "#FFF3B0", "#F3DC86"
GOLD, GOLD_LT, GOLD_DK, GROOVE = "#EBD08A", "#F8E8B4", "#D8B567", "#AD8743"
UP = np.array([0, 0, 1.0])


def slope(o, ex, ez, tri, seed=0):
    """A rough stone's hull: rings of corners (height, half width, half depth, shift across, shift in depth), each corner moved a little."""
    rs = np.random.RandomState(seed); P = []
    for z, w, d, sx, sy in tri:
        for x, y in ((-1, -0.72), (-0.72, -1), (0.72, -1), (1, -0.72), (1, 0.72), (0.72, 1), (-0.72, 1), (-1, 0.72)):
            j = 1 + 0.055 * rs.randn(2); P.append(np.array(o) + np.array([sx + x * w * j[0], sy + y * d * j[1], max(z + 0.012 * rs.randn(), 0.0) if z else 0.0]))
    return hull(P, merge=5.0)


# the stones: (name, bone, foot, rings from the ground up)
STONES = [("left", "legL", (-0.283, -0.035, 0), [(0.0, 0.094, 0.098, -0.028, 0), (0.05, 0.1, 0.104, -0.027, 0), (0.22, 0.09, 0.094, -0.012, 0.0), (0.44, 0.073, 0.081, 0.008, 0), (0.6, 0.064, 0.074, 0.016, 0)], 3),
          ("right", "legR", (0.283, -0.035, 0), [(0.0, 0.1, 0.112, 0.024, 0), (0.05, 0.106, 0.118, 0.024, 0), (0.2, 0.099, 0.108, 0.012, 0), (0.42, 0.082, 0.092, -0.006, 0), (0.6, 0.072, 0.084, -0.014, 0)], 8),
          ("rear", "body", (0.022, 0.128, 0), [(0.0, 0.092, 0.07, 0, 0.018), (0.045, 0.097, 0.075, 0, 0.018), (0.25, 0.085, 0.07, 0, 0.01), (0.44, 0.074, 0.062, 0, 0), (0.6, 0.068, 0.056, 0, -0.012)], 14)]
FACE = -0.158                                                                         # how far forward the lintel's front stands


def lintel():
    P = []
    for x, y0, y1, z0, z1 in ((-0.374, -0.07, 0.1, 0.624, 0.7), (-0.33, -0.132, 0.155, 0.596, 0.742), (-0.215, FACE, 0.168, 0.582, 0.783), (0.0, FACE, 0.172, 0.579, 0.798), (0.212, FACE, 0.17, 0.582, 0.794), (0.318, -0.112, 0.16, 0.588, 0.768), (0.376, -0.058, 0.1, 0.618, 0.722)):
        c = 0.02
        P += [(x, y0, z0 + c), (x, y0, z1 - c), (x, y1, z1 - c * 1.3), (x, y1, z0 + c), (x, y0 + c * 1.2, z0), (x, y1 - c, z0), (x, y0 + c * 1.6, z1), (x, y1 - c * 1.8, z1)]
    return hull(P, merge=3.0)


def blotch(rs, r, tall=1.0, n=30):
    """A patch of lichen's ragged outline."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); q = 1 + 0.2 * np.sin(2 * t + rs.uniform(0, 6)) + 0.17 * np.sin(3 * t + rs.uniform(0, 6)) + 0.15 * np.sin(5 * t + rs.uniform(0, 6)) + 0.13 * np.sin(8 * t + rs.uniform(0, 6)) + 0.07 * np.sin(13 * t + rs.uniform(0, 6))
    return [(r * a * math.cos(b), r * a * tall * math.sin(b)) for a, b in zip(q, t)]


class On:
    """What is laid on one stone alone, seen from a given side: its own skin, so nothing lands on a neighbour."""

    def __init__(self, b, name, shape, bone):
        k = b.k; kept, k.parts = k.parts, []; k.add(name, shape, STONE, bone); self.tree = b.skin(0.0088, 3); k.parts = kept; self.b, self.t, self.bone, self.n = b, name, bone, 0
        k.add(name, shape, STONE, bone)

    def near(self, o, n):
        """Places wrapped on the stone about o: a mark too wide for its side bends round the corner."""
        n = unit(*n); x = unit(*np.cross(UP if abs(n[2]) < 0.9 else (0, 1.0, 0), n)); y = np.cross(n, x); h = self.tree.ray_cast(Vector(np.array(o) + n * 0.3), Vector(-n)); o = np.array(h[0]) if h[0] is not None else np.array(o, float)
        def at(u, v, l):
            P = []
            for a, c, q in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                r = math.hypot(a, c); w = x * a + y * c; w = w / max(r, 1e-9); p = o.copy(); m = n; k = max(int(r / 0.012), 1)
                for _ in range(k):                                                 # walked over the skin a step at a time
                    w = w - m * (w @ m); w /= max(np.linalg.norm(w), 1e-9); f = self.tree.find_nearest(Vector(p + w * r / k)); p, m = np.array(f[0]), unit(*(np.array(f[1]) * 0.6 + m * 0.4))
                P.append(p + np.array(self.tree.find_nearest(Vector(p))[1]) * q)
            return np.array(P)
        return at

    def lay(self, o, n, outline, colour, lift=0.0035, sunk=0.007, fine=0.025, glow=None, tag="mark"):
        at = self.near(o, n) if tag in ("moss", "crack") else cast_on(self.tree, n, o=o, far=0.45); self.n += 1
        self.b.k.add(f"{self.t}{tag}{self.n}", outward(cutout(at, outline, lift, sunk, fine)), colour, self.bone, fuse=False, glow=glow, surface="shell")

    def lichen(self, rs, o, n, r, tall=1.0):
        O = blotch(rs, r, tall); self.lay(o, n, [(u * 1.0 + 0.002 * np.sign(u), v + 0.002 * np.sign(v) - 0.0025) for u, v in O], LICHEN_DK, 0.0022, tag="moss"); self.lay(o, n, [(u * 0.93, v * 0.93) for u, v in O], LICHEN, 0.0042, tag="moss")

    def crack(self, o, n, L, w):
        """A crack: places across and up from o, drawn out thin at both ends."""
        P = np.array(L, float); P = np.vstack([np.linspace(p, q, 3)[:-1] for p, q in zip(P, P[1:])] + [P[-1:]]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
        h = w * np.interp(np.linspace(0, 1, len(P)), [0, 0.25, 0.7, 1], [0.9, 1, 0.7, 0.1])[:, None] / 2
        self.lay(o, n, [tuple(q) for q in np.vstack([P + N * h, (P - N * h)[::-1]])], CRACK, 0.0026, 0.006, 0.03, tag="crack")


def add_stones(b):
    rs = np.random.RandomState(2874); S = {}
    for name, bone, o, tri, seed in STONES:
        S[name] = On(b, name, slope(o, None, None, tri, seed), bone)
    S["lintel"] = On(b, "lintel", lintel(), "body")
    F, B, L_, R_ = (0, -1, 0.06), (0, 1, 0.06), (-1, 0, 0.08), (1, 0, 0.08)
    s = S["left"]
    for o, n, r, tall in (((-0.345, -0.13, 0.075), F, 0.044, 1.2), ((-0.318, -0.12, 0.235), F, 0.022, 1.7), ((-0.29, -0.11, 0.345), F, 0.017, 1.5), ((-0.335, -0.11, 0.42), F, 0.011, 1.3), ((-0.39, -0.02, 0.09), L_, 0.05, 1.1), ((-0.37, 0.0, 0.27), L_, 0.034, 1.6), ((-0.33, -0.02, 0.47), L_, 0.03, 1.5), ((-0.31, 0.06, 0.1), B, 0.045, 1.3), ((-0.27, 0.06, 0.32), B, 0.03, 1.7), ((-0.3, 0.05, 0.5), B, 0.032, 1.2), ((-0.19, 0.0, 0.08), R_, 0.034, 1.0)):
        s.lichen(rs, o, n, r, tall)
    s.crack((-0.26, -0.13, 0.4), F, [(0.0, 0.1), (0.006, 0.03), (-0.008, -0.03), (0.01, -0.11), (0.003, -0.17)], 0.0085); s.crack((-0.19, -0.02, 0.4), R_, [(-0.03, 0.12), (0.0, 0.06), (0.008, 0.0), (0.034, -0.05)], 0.008); s.crack((-0.19, 0.0, 0.17), R_, [(-0.05, 0.07), (-0.02, 0.01), (0.03, -0.05), (0.034, -0.1)], 0.0085)
    s = S["right"]
    for o, n, r, tall in (((0.24, -0.14, 0.17), F, 0.022, 1.2), ((0.3, -0.15, 0.05), F, 0.034, 0.75), ((0.385, -0.1, 0.1), (0.9, -0.44, 0.08), 0.03, 1.2), ((0.41, -0.02, 0.07), R_, 0.052, 0.9), ((0.4, 0.035, 0.22), R_, 0.042, 1.5), ((0.37, -0.06, 0.36), R_, 0.022, 1.7), ((0.36, 0.02, 0.46), R_, 0.038, 1.4), ((0.34, -0.045, 0.53), R_, 0.018, 1.2), ((0.335, 0.05, 0.55), R_, 0.022, 0.9),
                          ((0.3, 0.09, 0.09), B, 0.05, 1.2), ((0.27, 0.08, 0.3), B, 0.028, 1.7), ((0.32, 0.07, 0.48), B, 0.034, 1.3), ((0.19, -0.02, 0.1), L_, 0.032, 1.3)):
        s.lichen(rs, o, n, r, tall)
    s.crack((0.27, -0.14, 0.33), F, [(-0.05, 0.09), (-0.02, 0.05), (-0.012, -0.01), (0.022, -0.05), (0.03, -0.12)], 0.0085); s.crack((0.4, -0.02, 0.3), R_, [(-0.05, 0.02), (-0.025, -0.03), (-0.02, -0.09), (0.01, -0.12)], 0.008); s.crack((0.38, 0.0, 0.33), R_, [(0.075, 0.03), (0.03, -0.03), (0.012, -0.1)], 0.0075)
    s = S["rear"]
    for o, n, r, tall in (((0.09, 0.06, 0.12), (0.7, -0.7, 0), 0.03, 1.6), ((0.08, 0.05, 0.45), (0.7, -0.7, 0), 0.022, 1.5), ((0.0, 0.2, 0.09), B, 0.056, 1.0), ((0.055, 0.2, 0.2), B, 0.026, 1.5), ((-0.02, 0.19, 0.34), B, 0.034, 1.7), ((0.045, 0.18, 0.45), B, 0.026, 1.2), ((-0.035, 0.17, 0.53), B, 0.022, 1.2), ((0.11, 0.13, 0.07), R_, 0.036, 1.1), ((-0.07, 0.13, 0.24), L_, 0.026, 1.5)):
        s.lichen(rs, o, n, r, tall)
    s.crack((0.0, 0.06, 0.2), F, [(-0.07, 0.06), (-0.02, 0.02), (0.0, -0.05), (0.03, -0.1)], 0.0085); s.crack((0.03, 0.2, 0.3), B, [(-0.04, 0.12), (-0.02, 0.05), (-0.04, 0.0), (-0.02, -0.07)], 0.0085)
    s = S["lintel"]
    for o, n, r, tall in (((-0.315, -0.15, 0.728), (-0.25, -0.95, 0.2), 0.034, 0.62), ((0.17, -0.15, 0.775), (0, -0.85, 0.5), 0.03, 0.7), ((0.37, -0.02, 0.69), R_, 0.044, 0.8), ((0.37, 0.07, 0.66), R_, 0.018, 1.0), ((-0.37, 0.02, 0.67), L_, 0.04, 0.9), ((-0.12, 0.17, 0.74), B, 0.05, 0.7), ((0.17, 0.17, 0.67), B, 0.056, 0.7), ((-0.29, 0.16, 0.66), B, 0.036, 1.0), ((0.27, 0.17, 0.74), B, 0.026, 0.8), ((-0.1, 0.03, 0.79), UP + (0, 0.01, 0), 0.06, 0.7), ((0.18, 0.05, 0.79), UP + (0, 0.01, 0), 0.05, 0.9)):
        s.lichen(rs, o, n, r, tall)
    s.crack((-0.245, -0.16, 0.69), F, [(0.012, 0.085), (-0.004, 0.045), (0.004, 0.01), (-0.018, -0.03)], 0.0095); s.crack((-0.19, -0.16, 0.6), F, [(-0.012, -0.012), (0.004, 0.02), (0.0, 0.05)], 0.0085); s.crack((0.245, -0.16, 0.69), F, [(0.02, 0.1), (0.004, 0.05), (-0.016, 0.015), (-0.012, -0.03)], 0.0095); s.crack((0.31, -0.1, 0.66), (0.75, -0.66, 0), [(-0.02, 0.07), (0.004, 0.03), (0.0, -0.02), (0.03, -0.05)], 0.0085)
    s.crack((-0.03, 0.17, 0.7), B, [(-0.05, 0.08), (0.0, 0.03), (-0.01, -0.02), (0.05, -0.05)], 0.0095)
    return S


# ---- the face, in the drawing's own pixels about its middle -----------------------------------------------------------------
M, FZ, SC = (467, 218), 0.689, 0.00127


def px(L, s=1):
    return [(s * (x - M[0]) * SC, (M[1] - y) * SC) for x, y in L]


# the drawing's face leans with the stone: its right half, taken level, serves both
EYE = [(505, 224), (520, 203), (543, 190), (572, 184), (582, 190), (571, 207), (548, 220), (522, 228)]
SOCKET_ = [(476, 254), (482, 226), (496, 204), (518, 188), (548, 177), (585, 172), (618, 171), (620, 181), (592, 188), (580, 206), (556, 224), (528, 233), (503, 232), (494, 246), (489, 262)]
NOSE = [(442, 266), (447, 279), (487, 279), (492, 266), (484, 262), (481, 270), (453, 270), (450, 262)]
CHEEK = [(512, 246), (536, 254), (560, 250), (582, 236), (594, 218), (588, 242), (568, 260), (542, 266), (524, 262), (526, 276), (531, 287), (520, 280), (512, 264)]
BROW1 = [(476, 204), (486, 190), (502, 180), (514, 163), (519, 146), (511, 146), (504, 160), (494, 171), (479, 180), (474, 192)]
BROW2 = [(467, 194), (478, 180), (478, 166), (484, 150), (475, 148), (468, 163), (466, 176), (460, 163), (453, 150), (445, 153), (454, 170), (456, 180)]


def grown(O, d):
    """An outline pushed out all round by d: the cut in the stone a lit stroke lies in."""
    P = np.array(O, float); A, B_ = np.roll(P, 1, axis=0), np.roll(P, -1, axis=0); area = (P[:, 0] * B_[:, 1] - B_[:, 0] * P[:, 1]).sum()
    e = lambda q: np.stack([q[:, 1], -q[:, 0]], 1) / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9) * np.sign(area)
    n = e(P - A) + e(B_ - P); n /= np.maximum((n * n).sum(1, keepdims=True) / 2, 0.8); return [tuple(p) for p in P + n * d]


def add_face(s):
    o, n = (0.0, FACE, FZ), (0, -1, 0)
    s.lay(o, n, px(NOSE), CUT, 0.003, fine=0.03, tag="nose")
    for x in (1, -1):
        s.lay(o, n, px(SOCKET_, x), CUT, 0.0026, fine=0.03, tag="lid")
        for q in (CHEEK, BROW1):
            O = [(u + x * (0.01 if q is BROW1 else 0), v) for u, v in px(q, x)]; s.lay(o, n, grown(O, 0.0045), CUT, 0.0026, fine=0.03, tag="cut"); s.lay(o, n, O, LIT_DK, 0.0044, fine=0.03, glow=LIT_DK, tag="lit")
    O = [(u * 0.86, v) for u, v in px(BROW2)]; s.lay(o, n, grown(O, 0.0046), CUT, 0.003, fine=0.03, tag="cut"); s.lay(o, n, O, LIT_DK, 0.0048, fine=0.03, glow=LIT_DK, tag="lit")


def eyes(k, s, state):
    o, n = (0.0, FACE, FZ), (0, -1, 0); b = s.b
    for x in (1, -1):
        O = px(EYE, x)
        if state == "Open":
            s.lay(o, n, O, LIT, 0.0052, 0.004, 0.02, glow=LIT, tag="eye")
        elif state == "Fierce":
            C = px([(505, 224), (523, 214), (548, 204), (575, 196), (571, 207), (548, 220), (522, 228)], x); s.lay(o, n, C, LIT, 0.0052, 0.004, 0.02, glow=LIT, tag="eye")
        else:
            L = {"Shut": [[(504, 214), (522, 224), (546, 220), (576, 196)]], "Smile": [[(506, 226), (524, 202), (550, 192), (580, 198)]], "Squeeze": [[(508, 214), (540, 203), (578, 184)], [(508, 214), (540, 214), (574, 210)]]}[state]
            s.lay(o, n, grown(O, 0.003), STONE_DK, 0.004, 0.004, 0.02, tag="lid")
            for q in L:
                P = np.array(px(q, x)); P = spline([(*p, 0) for p in P], n=12)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * (0.0052 * np.interp(np.linspace(0, 1, 12), [0, 0.2, 0.8, 1], [0.45, 1, 1, 0.3]))[:, None]
                s.lay(o, n, [tuple(p) for p in np.vstack([P + N, (P - N)[::-1]])], LIT, 0.0058, 0.004, 0.02, glow=LIT, tag="line")


# ---- the disc --------------------------------------------------------------------------------------------------------------
def add_disc(b):
    k = b.k; R = 0.122; n = unit(0.3, -0.95, 0.02); c = np.array([-0.036, -0.03, 0.368]); x = unit(*np.cross(UP, n)); y = np.cross(n, x)
    def flat(face):
        def at(u, v, l):
            u, v = np.asarray(u, float), np.asarray(v, float); return c + np.outer(u, x) * face + np.outer(v, y) + np.outer((0.011 + np.asarray(l, float)) * face, n)
        return at
    circle = lambda r, m=44: [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    def put(name, face, O, col, lift, sunk=0.006):
        k.add(f"disc{name}{face}", outward(cutout(flat(face), O, lift, sunk, 0.09)), col, "body", fuse=False, glow=col)
    ring = np.linspace(0, 2 * math.pi, 48, endpoint=False); V, F, S = [], [], [(0.0, -0.011), (R * 0.965, -0.011), (R, -0.007), (R, 0.007), (R * 0.965, 0.011), (0.0, 0.011)]
    for r, h in S[1:-1]:
        V += [c + (x * math.cos(t) + y * math.sin(t)) * r + n * h for t in ring]
    m = 48; F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(3) for j in range(m)] + [list(range(m))[::-1], list(range(3 * m, 4 * m))]
    k.add("disc", outward((np.array(V), F)), GOLD_DK, "body", fuse=False, glow=GOLD_DK)
    for f in (1, -1):
        put("rim", f, circle(R * 0.93), GOLD_LT, 0.0012); put("fret", f, circle(R * 0.885), GOLD, 0.0024); put("line", f, circle(R * 0.665), GROOVE, 0.0034); put("field", f, circle(R * 0.635), GOLD_LT, 0.0046); put("line2", f, circle(R * 0.44, 32), GROOVE, 0.0056); put("heart", f, circle(R * 0.405, 32), GOLD_DK, 0.0068)
        for i in range(8):
            a = math.pi / 4 * i + math.pi / 2; e, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            put(f"ray{i}", f, [tuple(e * R * 0.6), tuple(e * R * 0.475 + t * R * 0.068), tuple(e * R * 0.475 - t * R * 0.068)], GROOVE, 0.0062)
            q = a + math.pi / 8; at = lambda r, d: (R * r * math.cos(q + d), R * r * math.sin(q + d)); w = 0.052                    # a key of the fret
            for j, s in enumerate((1, -1)):
                L = [at(0.83, 0.33 * s), at(0.83, 0.08 * s), at(0.72, 0.08 * s), at(0.72, 0.2 * s)]; P = np.array(L); N = []
                T = [P[1] - P[0], P[2] - P[0], P[3] - P[1], P[3] - P[2]]; h = R * 0.021
                Q = []
                for p, d in zip(P, (P[1] - P[0], P[2] - P[1], P[3] - P[2])):
                    pass
                for z, (p, r) in enumerate(((P[0], P[1]), (P[1], P[2]), (P[2], P[3]))):
                    d = (r - p) / np.linalg.norm(r - p); t2 = np.array([-d[1], d[0]]) * h; p, r = p - d * h, r + d * h
                    put(f"key{i}{j}{z}", f, [tuple(p + t2), tuple(r + t2), tuple(r - t2), tuple(p - t2)], GROOVE, 0.0036 + 0.0002 * z)


def henjourner(src, dest):
    k = Kit(src, coat="shell"); b = Bird(k)
    S = add_stones(b); add_face(S["lintel"]); add_disc(b)
    k.paint(lambda P: 0.55 * smoothstep(0.72, 0.8, P[:, 2]), STONE_LT, on=["lintel"])
    k.paint(lambda P: 0.75 * smoothstep(0.606, 0.588, P[:, 2]), STONE_DK, on=["lintel"])
    k.paint(lambda P: 0.55 * smoothstep(0.5, 0.6, P[:, 2]), STONE_DK, on=["left", "right", "rear"])
    k.paint(lambda P: 0.4 * smoothstep(0.1, 0.0, P[:, 2]), STONE_DK, on=["left", "right", "rear"])
    b.build(voxel=0.0088, smooth=3, band=0.006, wband=0.012)
    k.eye_states(lambda state: eyes(k, S["lintel"], state))
    k.export(dest)


if __name__ == "__main__":
    henjourner(*args())
