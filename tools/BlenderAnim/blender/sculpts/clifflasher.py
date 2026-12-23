# Clifflasher (No. 2903 of our own, grown from Sneasler) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/clifflasher.py -- <the export's Clifflasher.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2903-Clifflasher.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Sneasler grown out of the cat into a lean wolfish climber. A hunched grey beast
# with a charcoal saddle, sleeves, haunches and mask; long arms ending in four great violet claws and a thumb's; its crest
# grown into a cream mane that sweeps from the brow over the head and down to the hips, violet at the points of its quills;
# and its new feature, climbing claws on its feet: three hooked ones on the toes and a fourth, the largest, at each heel.
# For others: Sweep (a mane as a lofted body with places round and along it, for locks that lie on it).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

cb = sibling("cobaltarch")
Bird, ramp, cutout, caster, lick, so, Fur, Sheet, Limb = cb.Bird, cb.ramp, cb.cutout, cb.caster, cb.lick, cb.so, cb.Fur, cb.Sheet, cb.Limb
ex = sibling("excavabbit"); eyes_of, lit = ex.eyes_of, ex.lit
tress = sibling("majesthound").tress
poly = sibling("voltcourser").poly
tips = sibling("remedino").tips

FUR, FURL, DARK, DARKL = "#918C89", "#A39E9A", "#3E4047", "#4C4E56"
CREAM = [(0, "#C9BFA6"), (0.25, "#DDD5C2"), (0.8, "#E2DBCD"), (1, "#DED6CC")]
QUILL = [(0, "#D2C9B4"), (0.42, "#E3DCCC"), (0.62, "#B7A9BF"), (0.82, "#7D6C9C"), (1, "#54457A")]
CLAW = [(0, "#2A2434"), (0.16, "#3A3148"), (0.42, "#6C5C90"), (0.8, "#8776AE"), (1, "#5A4A80")]
INK = "#17151C"
Q = 0.00158
S = Sheet(702, 727, Q, -1)
HC, BIG = np.array([640.0, 215.0]), 1.24
hd = lambda X, Y, x=0.0: S(HC[0] - 9 + (X - HC[0]) * BIG, HC[1] - 9 + (Y - HC[1]) * BIG, x * BIG)
yz = lambda X, Y: S(X, Y)[1:]
hyz = lambda X, Y: hd(X, Y)[1:]

TORSO = Limb(S, [(740, 466, 26, 0, 42), (738, 444, 40, 0, 50), (734, 405, 43, 0, 55), (726, 362, 43, 0, 55), (714, 322, 54, 0, 74), (704, 282, 64, 0, 92), (690, 244, 60, 0, 92), (662, 214, 46, 0, 54), (632, 208, 42, 0, 44), (606, 206, 34, 0, 34)])
ARM = Limb(S, [(706, 250, 32, 84, 28), (708, 284, 33, 98, 30), (712, 325, 27, 113, 26), (712, 356, 25, 127, 24), (694, 396, 29, 143, 27), (670, 440, 22, 156, 20), (654, 476, 17, 163, 16)])
LEG = Limb(S, [(738, 432, 42, 32, 34), (720, 470, 40, 52, 38), (694, 512, 31, 78, 33), (702, 547, 29, 90, 29), (732, 584, 27, 95, 25), (744, 620, 20, 95, 20), (732, 655, 18, 97, 20), (716, 688, 22, 100, 24)])


class Sweep:
    """A mane as a lofted body in the sheet's plane: rows (X, Y, half depth, half width); at(a, t, out) a place round it
    (a in degrees, 0 its outer side, 90 its +X flank) and along it (t 0 to 1), out in half depths."""

    def __init__(self, rows):
        R = np.array(rows, float); self.C = np.array([S(X, Y) for X, Y, _, _ in R]); self.h, self.w = R[:, 2] * Q, R[:, 3] * Q
        L = spline(self.C, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); self.L, self.T = L, T
        self.D = np.stack([T[:, 0] * 0, -T[:, 2], T[:, 1]], 1); self.g = np.linspace(0, 1, 80)
        k = np.array([((L - c) ** 2).sum(1).argmin() for c in self.C]) / 79.0; self.H, self.W = np.interp(self.g, k, self.h), np.interp(self.g, k, self.w)

    def at(self, a, t, out=1.0):
        f = lambda M: np.array([np.interp(t, self.g, M[:, i]) for i in range(3)]); a = math.radians(a)
        return f(self.L) + (np.array([1.0, 0, 0]) * math.sin(a) * np.interp(t, self.g, self.W) + unit(*f(self.D)) * math.cos(a) * np.interp(t, self.g, self.H)) * out

    def shape(self, n=26, m=20):
        A = np.linspace(0, 360, m, endpoint=False); return ex.solid(np.array([[self.at(a, t) for a in A] for t in np.linspace(0, 1, n)]))


MANE = Sweep([(570, 176, 7, 9), (588, 136, 25, 23), (628, 110, 36, 35), (682, 106, 42, 48), (735, 138, 45, 60), (771, 194, 40, 65), (791, 252, 36, 62), (799, 310, 26, 49), (802, 360, 14, 28), (804, 392, 3, 6)])


# --- the beast ---------------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("torso", TORSO.shape(30), FUR, "body"); b.add("arm", ARM.shape(24), FUR, "arm{s}", mirror=True); b.add("leg", LEG.shape(24), FUR, "leg{s}", mirror=True)
    E = lambda n, X, Y, x, r, bone="body", rot=(0, 0, 0), m=True, c=FUR: b.add(n, ell(S(X, Y, x), np.array(r) * Q, rot=rot), c, bone, mirror=m)
    E("pec", 664, 292, 36, (42, 24, 30), rot=(-22, 0, -14)); E("delt", 704, 256, 92, (33, 40, 36), "arm{s}"); E("lat", 736, 300, 58, (28, 34, 46)); E("trap", 700, 218, 34, (46, 40, 24))
    E("rump", 756, 440, 26, (28, 30, 34)); E("thigh", 720, 466, 58, (34, 44, 48), "leg{s}", rot=(-34, 0, 0)); E("calf", 742, 580, 95, (22, 23, 30), "leg{s}", rot=(-30, 0, 0))
    E("foot", 694, 706, 102, (31, 40, 17), "leg{s}"); E("palm", 646, 496, 165, (14, 27, 24), "arm{s}", rot=(-12, 0, 0))
    for i, (dx, X) in enumerate(((-21, 664), (2, 655), (25, 664))):
        E(f"toe{i}", X, 711, 103 + dx, (12.5, 21, 13), "leg{s}")
    b.add("heel", tube([S(738, 662, 97), S(754, 668, 97)], np.array([15, 11]) * Q), FUR, "leg{s}", mirror=True)
    for i, (X, e) in enumerate(FINGERS):                                             # four fingers side by side, front to back
        b.add(f"finger{i}", tube([S(646 + (X - 646) * 0.55, 502, 166), S(X, 526, 168 + e)], np.array([10.5, 9.0]) * Q, seg=12), FUR, "arm{s}", mirror=True)
    b.add("thumb", tube([S(632, 486, 156), S(618, 500, 138), S(614, 514, 128)], np.array([11, 9.5, 8.5]) * Q, seg=12), FUR, "arm{s}", mirror=True)


FINGERS = ((612, 2), (633, 6), (656, 6), (677, 2))


def add_head(b):
    h = lambda n, X, Y, x, r, c=FUR, rot=(0, 0, 0), m=False: b.add(n, ell(hd(X, Y, x), np.array(r) * Q * BIG, rot=rot), c, "head", mirror=m)
    h("skull", 604, 197, 0, (40, 42, 33)); h("cheek", 604, 214, 22, (22, 32, 22), m=True)
    b.add("muzzle", tube([hd(592, 209), hd(562, 217), hd(539, 223)], np.array([28, 19.5, 13.5]) * Q * BIG, seg=20), FUR, "head")
    b.add("jaw", tube([hd(606, 228), hd(574, 236), hd(551, 238)], np.array([20, 13, 9]) * Q * BIG, seg=16), FUR, "head")
    b.add("lip", ell(hd(546, 227, 8), np.array((8.5, 15, 9)) * Q * BIG), FUR, "head", mirror=True)
    b.add("brow", tube([hd(565, 196, 10), hd(574, 184, 22), hd(590, 178, 33)], np.array([7.5, 9.5, 7]) * Q * BIG), FUR, "head", mirror=True)
    top = [(566, 183), (580, 166), (604, 158), (640, 160), (668, 178), (660, 196), (646, 190), (640, 204), (630, 192), (622, 206), (614, 200), (606, 214), (596, 214), (588, 222), (570, 219), (560, 212), (576, 211), (590, 204), (600, 192), (594, 184), (580, 186)]
    b.paint(poly(top, hyz, 0.003), DARK, on=["skull", "cheek", "brow", "muzzle"])


def add_marks(b):
    """The charcoal of saddle, back, sleeves, haunches and shins: ragged colour, no thickness."""
    saddle = [(600, 150), (640, 192), (652, 214), (646, 236), (660, 232), (656, 262), (672, 258), (676, 282), (692, 276), (702, 298), (716, 280), (724, 292), (734, 268), (742, 300), (744, 340), (754, 322), (757, 356), (764, 336), (762, 384), (770, 372), (764, 404), (776, 396), (900, 380), (900, 150)]
    b.paint(poly(saddle, yz, 0.0035), DARK, on=["torso", "delt", "arm", "trap", "lat"])
    hip = [(764, 356), (752, 372), (756, 392), (742, 396), (722, 420), (706, 446), (690, 482), (684, 504), (700, 492), (704, 510), (724, 482), (730, 494), (746, 462), (752, 470), (760, 436), (766, 440), (768, 400), (774, 388)]
    m = poly(hip, yz, 0.0035); b.paint(lambda P: m(P) * inside(0.066 - np.abs(P[:, 0]), 0.012), DARK, on=["torso", "leg", "thigh", "rump"])
    shin = [(690, 548), (704, 556), (712, 548), (722, 572), (732, 566), (744, 596), (752, 590), (750, 640), (742, 660), (738, 676), (728, 668), (722, 686), (712, 676), (702, 690), (690, 684), (690, 640), (712, 600)]
    b.paint(poly(shin, yz, 0.0035), DARK, on=["leg", "calf"])


def ragged(a0, a1, v0, v1, n, deep, seed):
    """A patch round a limb (degrees, share along it) whose ends are torn into points."""
    rs = np.random.RandomState(seed); A = np.linspace(a0, a1, 2 * n + 1)
    up = [(a, v0 + (0 if i % 2 else deep * rs.uniform(0.5, 1))) for i, a in enumerate(A)]; lo = [(a, v1 - (0 if i % 2 else deep * rs.uniform(0.5, 1))) for i, a in enumerate(A)]
    return up + lo[::-1]


def claw(b, name, P, r, bone, flat=0.7, axis=(1, 0, 0), side=(1.0, -0.4, 0)):
    """A long hooked claw, near black at its root, violet to its point, with a streak of light down its lit side."""
    P = [np.array(p, float) for p in P]; V, F = tube(P, np.array(r), seg=10, per=5); L = spline(P, n=60); t = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / 59.0
    N = V - L[(t * 59).astype(int)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); g = np.clip(N @ unit(*side), 0, 1)[:, None]
    C = ramp(t, CLAW) * (0.72 + 0.5 * g) + srgb("#B9A9DC") * (np.clip((g - 0.82) / 0.18, 0, 1) * np.interp(t, [0.1, 0.25, 0.75, 0.95], [0, 0.55, 0.45, 0])[:, None])
    b.add(name, outward((V, F)), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=True, surface="shell")
    R = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(r)), r); w = unit(*side); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); G = []
    for i in (9, 18, 28, 38, 47):                                                     # the poison's sheen: a faint lit line down the claw
        o = unit(*(w - T[i] * (w @ T[i]))); G.append(L[i] + o * R[i] * 0.90)
    b.add(name + "sheen", outward(tube(G, np.array([0.05, 0.26, 0.28, 0.22, 0.05]) * R.max(), seg=6, per=3)), "#A794D8", bone, fuse=False, mirror=True, glow=(0.36, 0.30, 0.55), surface="skin")


def add_claws(b):
    for i, ((X, e), (dX, L)) in enumerate(zip(FINGERS, ((-22, 118), (-4, 128), (20, 104), (30, 74)))):
        p = S(X, 520, 167 + e); q = lambda f, bow: S(X + dX * f - 10 * bow, 520 + L * f, 168 + e + 14 * math.sin(math.pi * f) - 16 * f)
        claw(b, f"claw{i}", [p, q(0.3, 0.7), q(0.66, 0.7), q(1.0, -0.4)], np.array([9.6, 10.2, 7.2, 0.7]) * Q, "arm{s}")
    claw(b, "thumbclaw", [S(614, 508, 129), S(608, 528, 121), S(610, 552, 118), S(618, 574, 121)], np.array([9, 9, 6.4, 0.7]) * Q, "arm{s}")
    # the climbing claws: three hooked over the toes and the great one behind the heel
    for i, (dx, X) in enumerate(((-21, 652), (2, 642), (25, 652))):
        x = 103 + dx * 1.08; claw(b, f"toeclaw{i}", [S(X + 8, 706, x), S(X - 9, 699, x + dx * 0.10), S(X - 25, 706, x + dx * 0.24), S(X - 33, 725, x + dx * 0.32)], np.array([11.5, 12.5, 8.6, 0.8]) * Q, "leg{s}", side=(0.5, -0.2, 0.85))
    claw(b, "heelclaw", [S(750, 660, 98), S(771, 663, 99), S(783, 684, 101), S(772, 721, 103)], np.array([12, 13, 9.5, 0.8]) * Q, "leg{s}", side=(0.6, 0.6, 0.4))


# --- the mane -------------------------------------------------------------------------------------------------------------
def add_mane(b):
    V, F = MANE.shape(); b.add("mane", (V, F), None, "head", tint=np.tile(srgb("#CFC6B2"), (len(V), 1)) * np.interp(V[:, 0] ** 2, [0, 0.008], [1.0, 0.9])[:, None], fuse=False, surface="hair")
    rs = np.random.RandomState(2903); n = 0
    # broad combed locks laid along it like shingles, from the back forward, each one's end lifting clear
    for t0, L, A in ((0.60, 0.36, (-62, -22, 20, 60)), (0.44, 0.42, (-80, -42, 0, 40, 80)), (0.28, 0.42, (-88, -56, -18, 22, 58, 90)), (0.13, 0.40, (-82, -44, 2, 46, 84)), (0.01, 0.34, (-70, -24, 28, 72))):
        for a in A:
            a = a + rs.uniform(-6, 6); g = rs.uniform(0.88, 1.12) * L; T = np.linspace(0, 1, 6); up = rs.uniform(0.7, 1.3)
            P = [MANE.at(a * (1 - 0.10 * f), min(t0 + g * f, 0.995), 0.90 + 0.13 * math.sin(math.pi * min(f * 1.2, 1)) + 0.95 * up * f ** 2.6) for f in T]
            nrm = MANE.at(a, t0 + g * 0.5, 2.0) - MANE.at(a, t0 + g * 0.5, 1.0); w = 0.030 * rs.uniform(0.85, 1.15)
            tress(b, f"lock{n}", P, [w * 0.45, w, w * 1.05, w * 0.8, w * 0.4, 0], [0.007, 0.010, 0.010, 0.009, 0.005, 0], "head", stops=CREAM, ridges=3, face=unit(*nrm), n=15, m=12, seed=n * 1.7, deep=0.16); n += 1
    # the quills, violet at their points
    R = ((((616, 112), (640, 80), (672, 56), (700, 46)), 6, 8.5), (((690, 92), (740, 78), (782, 78), (818, 90)), -22, 8.2), (((722, 116), (790, 122), (850, 152), (890, 196)), 24, 9.0), (((735, 130), (790, 150), (832, 178), (858, 206)), -40, 8.2),
         (((752, 158), (816, 184), (862, 222), (890, 268)), 46, 8.6), (((768, 190), (826, 230), (862, 268), (884, 312)), -26, 8.6), (((776, 215), (820, 256), (842, 292), (850, 330)), 30, 8.0), (((786, 262), (816, 300), (828, 336), (828, 372)), -44, 7.8),
         (((576, 160), (566, 128), (567, 100), (578, 78)), 5, 6.2))
    for i, (P, x, r) in enumerate(R):
        claw_tint(b, f"quill{i}", [S(X, Y, x * (0.8 + 0.9 * f)) for (X, Y), f in zip(P, (0, 0.33, 0.66, 1))], np.array([r * 0.8, r, r * 0.68, 0.6]) * Q, QUILL)
    # and cream ones among them, loose hairs that break the outline
    for i, (t, a, L, out) in enumerate(((0.10, -28, 0.17, 1.9), (0.12, 40, 0.18, 1.8), (0.22, 6, 0.20, 1.9), (0.24, 62, 0.19, 1.7), (0.26, -58, 0.19, 1.7), (0.34, 30, 0.21, 1.8), (0.38, -30, 0.21, 1.8), (0.44, 74, 0.20, 1.65), (0.46, -76, 0.20, 1.65), (0.50, 12, 0.22, 1.75), (0.58, 52, 0.20, 1.7), (0.60, -50, 0.20, 1.7), (0.70, 84, 0.17, 1.6), (0.72, -84, 0.17, 1.6))):
        claw_tint(b, f"hair{i}", [MANE.at(a, min(t + L * f, 0.99), 0.85 + (out - 0.85) * f ** 1.5) for f in (0, 0.35, 0.7, 1)], np.array([7.5, 8.5, 6.0, 0.6]) * Q, CREAM)
    for i, (P, x) in enumerate(((((566, 158), (540, 130), (531, 98)), 7), (((562, 156), (534, 136), (508, 140)), -9))):
        claw_tint(b, f"wisp{i}", [S(X, Y, x * (1 + 0.5 * f)) for (X, Y), f in zip(P, (0, 0.5, 1))], np.array([5.2, 4.4, 0.5]) * Q, CREAM)


def claw_tint(b, name, P, r, stops):
    V, F = tube(P, r, seg=9, per=5); L = spline(P, n=60); t = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / 59.0; V, F = outward((V, F)); C = ramp(t, stops)
    b.add(name, (V, F), None, "head", tint=C * (0.86 + 0.16 * np.clip((V - L[(t * 59).astype(int)])[:, 2] / 0.01, -1, 1))[:, None], fuse=False, surface="hair")


def add_ears(b):
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); P = [hd(622, 186, 27) * m, hd(630, 160, 36) * m, hd(641, 130, 41) * m, hd(652, 104, 42) * m]; f = unit(0.45 * s, -0.85, 0.1)
        V, F = lick(P, np.array([15, 15.5, 9, 0.8]) * Q * BIG, f, 0.42); b.add(f"ear{s}", (V, F), DARK, "head", fuse=False, surface="fur")
        P = [p + f * 0.0085 for p in [hd(623, 180, 28.5) * m, hd(630, 162, 37) * m, hd(638, 140, 41) * m, hd(645, 121, 42.5) * m]]
        V, F = lick(P, np.array([9, 9.5, 5.5, 0.6]) * Q * BIG, f, 0.35); b.add(f"earin{s}", (V, F), "#8A8480", "head", fuse=False, surface="skin")


def add_face(b, H):
    side = lambda X, Y: np.array(H.ray_cast(tuple(hd(X, Y, 80)), (-1, 0, 0))[0])
    M = [(541, 235), (550, 235.5), (562, 233), (574, 227), (586, 224), (597, 228)]; R = [side(*p) for p in M]; f = np.array(H.ray_cast(tuple(hd(500, 236)), (0, 1.0, 0))[0]); L = [r * (-1, 1, 1) for r in R[::-1]] + [f] + R
    b.add("mouth", outward(tube(L, np.array([1.2, 3, 3, 2.6, 2.4, 2.4, 2.4, 2.4, 2.4, 2.6, 3, 3, 1.2]) * Q, seg=7, per=3)), INK, "head", fuse=False, surface="skin")
    for i, (X, Y, l, r) in enumerate(((549, 233, 16, 4.4), (571, 227, 8, 3.0))):
        p = side(X, Y); b.add(f"fang{i}", lick([p + (-0.004, 0, 0.006), p + (0.002, 0, -l * Q * 0.5), p + (0.0, 0.002, -l * Q * BIG)], np.array([r, r * 0.8, 0.4]) * Q * BIG, (1, 0, 0), 0.8), "#EDEAE4", "head", fuse=False, mirror=True, surface="shell")
    b.add("nose", outward(ell(hd(529, 216), np.array((10.5, 8.5, 7.5)) * Q * BIG, rot=(20, 0, 0), sub=3)), "#2B2A30", "head", fuse=False, surface="skin")


def add_fringe(b, T, W):
    def P(X, Y, x, o, d, l):
        q = np.array(S(X, Y, x)); v = unit(*o); h = W.ray_cast(tuple(q + v * 0.12), tuple(-v)); return (np.array(h[0]) if h[0] is not None else q, o, d, l)
    F_ = Fur(b, W)
    for s, sd in ((1, "R"), (-1, "L")):
        for nm, X, Y, x, l, w, bone in (("elbow", 716, 340, 122, 0.075, 0.046, "arm"), ("elbow", 712, 362, 131, 0.062, 0.040, "arm"), ("calf", 740, 558, 95, 0.070, 0.046, "leg"), ("calf", 744, 582, 95, 0.056, 0.040, "leg")):      # one broad tuft over another, lying down the limb, its end alone clear
            q = P(X, Y, x * s, (0.35 * s if bone == "arm" else 0, 1, 0), None, 0)[0]; F_.tuft(nm + sd, q, (0.1 * s, 0.25, -1), l, w, [(0, FUR), (1, FURL)], bone + sd, flick=0.017, thick=0.34)
        tips(b, "jowl" + sd, [(hd(622, 206 + 11 * i, (38, 37, 31)[i] * s), (s, 0.2, 0), (0.25 * s, 0.8, -0.35 - 0.2 * i), 0.040) for i in range(3)], FUR, "head", w=0.020, off=0.5)
        tips(b, "epaul" + sd, [P(684 + 18 * i, 236 + 5 * i, 108 * s, (s, 0, 0.55), (0.55 * s, 0.2, -0.75), 0.034) for i in range(3)], DARK, "arm" + sd, w=0.018, off=0.4)
    at = caster(T, lambda x, Y: (S(500, Y, x), np.array([0, 1.0, 0])))                     # the breast's fur, a ragged bib a tone paler, lying down in a point
    R = [(18, 236), (44, 240), (50, 262), (42, 256), (40, 280), (31, 270), (28, 296), (18, 284), (13, 306), (7, 296), (0, 322)]
    b.add("bib", cutout(at, R + [(-x, y) for x, y in R[:-1][::-1]], 0.0035, 0.010, 9.0), "#A5A09C", "body", fuse=False, surface="fur")
    for x, y, l in ((-24, 250, 26), (24, 250, 26), (-11, 266, 28), (12, 262, 28), (0, 286, 24)):
        b.add(f"comb{x}", cutout(at, so.stroke([(x, y), (x * 0.8, y + l * 0.5), (x * 0.5, y + l)], 3.6), 0.0052, 0.006, 6.0), "#7C7774", "body", fuse=False, surface="fur")


def flow(ob, near):
    """The mane is the head's at the brow and the body's down the back."""
    H, B = ob.vertex_groups["head"], ob.vertex_groups["body"]
    for v in ob.data.vertices:
        h = float(1 - 0.92 * smoothstep(*near, v.co[1])); H.add([v.index], h, "REPLACE"); B.add([v.index], 1 - h, "REPLACE")


def clifflasher(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); parts = k.parts; k.parts = [p for p in parts if p["bone"] == "body"]; T = b.skin(0.0095); k.parts = [p for p in parts if p["bone"] == "armR"]; A = b.skin(0.0085); k.parts = parts
    n = len(k.parts); add_head(b); k.parts = parts[n:]; H = b.skin(0.0075); k.parts = parts; W = b.skin(0.0095)
    add_marks(b); add_claws(b); add_ears(b); add_face(b, H); add_fringe(b, T, W)
    at = ARM.at(A); b.add("sleeve", cutout(at, ragged(-20, 150, 40, 97, 5, 13, 5), 0.0026, 0.008, 9.0), DARK, "arm{s}", fuse=False, mirror=True, surface="fur")
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.035)
    add_mane(b); flow(b.build(name="mane"), (S(620, 0)[1], S(740, 0)[1]))
    O = [(-1.05, -0.62), (-0.55, 0.05), (0.1, 0.52), (0.7, 0.86), (1.05, 0.92), (0.95, 0.2), (0.5, -0.5), (-0.1, -0.86), (-0.65, -0.92)]
    look = lambda u, v: ramp(np.clip(v * 0.5 + 0.5, 0, 1), [(0, "#F4F2F6"), (0.7, "#E2DEEA"), (1, "#B9B2C8")])
    n = unit(0.60, -0.79, 0.08); p = np.array(H.ray_cast(tuple(hd(572, 200, 20) + n * 0.15), tuple(-n))[0])
    eyes_of(b, H, p, n, (0.0345, 0.0225), O, [(None, look, None), (so.oval(0.20, 0.66, (-0.02, -0.10), n=14), "#4A3D66", None), (so.oval(0.10, 0.44, (0.02, -0.06), n=10), INK, None)], INK, brow=(0.05, 0.62), line=0.32, fine=0.010, rim=1.24, shut="#17151C", lashes=([(-1.35, -0.75), (-0.6, 0.12), (0.2, 0.78), (0.85, 1.12), (1.22, 1.24)], 0.0080))
    k.export(out)


if __name__ == "__main__":
    clifflasher(*args())
