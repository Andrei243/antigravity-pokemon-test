# Cetiberg (No. 2975 of our own, grown from Cetitan) sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cetiberg.py -- <the export's Cetiberg.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2975-Cetiberg.jpg) and its three-view sheet, in the pixels of whose side
# view the places are written (S): Cetitan's ball of a whale come down on four legs under the weight of what it carries: an
# iceberg of peaks grown out of its back and stepping down to its tail, snow lying over its shoulders and hanging in
# tongues down its flanks; the horn of its face grown into a great clear spike, two heavy tusks of ice at the corners of a
# sullen mouth, a grooved pale throat, forelegs like an ape's with ice at the elbows, and a torn fluke.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
Limb, ramp, Bird, cutout, so, ex, tone, ice_horn = ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone, ho.horn
line = sibling("abyssaurus").line
torn = sibling("glacichthys").torn
build_worn = sibling("scimitail").build_worn
ease = sibling("aurelias").ease

SKIN, SHADE, DEEP = "#8FB2C8", "#6F93AE", "#597A96"
THROAT, GROOVE = "#AFC6D4", "#6E8AA0"
SNOW, SNOWDK, SNOWLT = "#C8DBE6", "#9CBACC", "#D6E6EE"
ICE = ("#86B5C6", "#C3E3EC", "#5488A0")
CLEAR = ("#76A9BC", "#B4DAE6", "#477C94")
INK = "#1E2C38"
Q = 0.00205


class Side:
    q = Q

    def __call__(self, X, Y, x=0.0):
        return np.array([x * Q, (688 - X) * Q * 0.97, (572 - Y) * Q])


S = Side()
TRUNK = Limb(S, [(448, 482, 15, 0, 17), (485, 442, 28, 0, 30), (540, 412, 43, 0, 46), (590, 392, 72, 0, 78), (650, 386, 94, 0, 102), (715, 384, 104, 0, 114), (775, 380, 98, 0, 110), (818, 380, 78, 0, 92)], ref=(0, 0, 1))
SKULL = Limb(S, [(790, 352, 68, 0, 84), (828, 352, 50, 0, 78), (856, 362, 36, 0, 66), (878, 374, 22, 0, 54), (888, 380, 13, 0, 46)], ref=(0, 0, 1))
POUCH = Limb(S, [(884, 404, 16, 0, 50), (862, 416, 34, 0, 64), (825, 426, 50, 0, 78), (780, 430, 54, 0, 90), (735, 432, 50, 0, 92)], ref=(0, 0, 1))
ARM = Limb(S, [(752, 372, 50, 96, 40), (748, 418, 42, 112, 38), (758, 456, 42, 120, 38), (786, 500, 34, 124, 34), (799, 526, 28, 124, 31), (802, 541, 27, 124, 32)])
LEG = Limb(S, [(608, 400, 54, 78, 44), (606, 448, 45, 94, 42), (592, 490, 33, 102, 35), (582, 520, 29, 104, 32), (584, 539, 30, 104, 33)])


def add_body(b):
    b.add("trunk", TRUNK.shape(30), SKIN, "body"); b.add("skull", SKULL.shape(28), SKIN, "head"); b.add("pouch", POUCH.shape(28), THROAT, "head")
    b.add("tailmass", tube([S(560, 402), S(500, 432), S(462, 468)], [0.095, 0.064, 0.036], seg=20), SKIN, "tail")
    b.add("arm", ARM.shape(22), SKIN, "leg{s}", mirror=True); b.add("leg", LEG.shape(22), SKIN, "hind{s}", mirror=True)
    b.add("shoulder", ell(S(752, 366, 98), (0.08, 0.098, 0.1)), SKIN, "leg{s}", mirror=True)
    b.add("jowl", ell(S(832, 382, 66), (0.036, 0.05, 0.044)), SKIN, "head", mirror=True)
    # fists it walks on, and broad hind feet
    b.add("fist", ell(S(800, 550, 124), (0.074, 0.074, 0.044)), SKIN, "leg{s}", mirror=True)
    b.add("foot", ell(S(594, 554, 104), (0.072, 0.084, 0.036)), SKIN, "hind{s}", mirror=True)
    for i in range(4):
        q = (i - 1.5) / 1.5; b.add(f"knuckle{i}", tube([S(812 - 5 * q * q, 545, 124 + 27 * q), S(829 - 9 * q * q, 551, 124 + 29 * q), S(829 - 9 * q * q, 560, 124 + 29 * q)], [0.02, 0.0225, 0.0195]), SKIN, "leg{s}", mirror=True)
    b.add("thumb", tube([S(786, 548, 95), S(794, 556, 88), S(806, 562, 87)], [0.02, 0.02, 0.0175]), SKIN, "leg{s}", mirror=True)
    for i in range(4):
        q = (i - 1.5) / 1.5; c = S(630 - 9 * q * q, 560, 104 + 27 * q); b.add(f"toe{i}", ell(c, (0.021, 0.03, 0.022)), SKIN, "hind{s}", mirror=True)
        P = [c + p for p in ((0.013, -0.012, 0.012), (-0.013, -0.012, 0.012), (0.014, -0.014, -0.016), (-0.014, -0.014, -0.016), (0.006, -0.046, -0.018), (-0.006, -0.046, -0.018), (0, -0.036, 0.002))]
        V, F = hull(P); b.add(f"nail{i}", (V, F), None, "hind{s}", tint=tone(V, F, ("#B3D5E0", "#D6EBF1", "#7FA9BA")), fuse=False, mirror=True, surface="shell")
    lit = lambda P, f: 0.5 + 0.25 * (np.sin(f * P[:, 0] * 1.1 + 7 * P[:, 2] * 3) * np.sin(f * P[:, 1] + 1.3) + np.sin(f * 0.6 * P[:, 2] + f * 0.5 * P[:, 1] + 2) * np.sin(f * 1.7 * P[:, 1] - f * 1.3 * P[:, 2]))
    b.paint(lambda P: 0.8 * inside(P[:, 2] - 0.3 - 0.03 * np.sin(11 * P[:, 1]), 0.05), SHADE, on=["trunk", "tailmass"])
    b.paint(lambda P: 0.55 * smoothstep(0.2, 0.16, np.abs(P[:, 0])) * inside(P[:, 2] - 0.3, 0.03), DEEP, on=["arm", "leg"])
    b.paint(lambda P: 0.6 * smoothstep(0.07, 0.02, P[:, 2]), SHADE, on=["fist", "foot", "knuckle", "toe", "thumb"])
    # frost: blown patches on the shoulder, the forearm and the thigh
    def frost(P):
        o = np.minimum(np.minimum(np.linalg.norm((P[:, 1:] - S(757, 372)[1:]) / (0.085, 0.085), axis=1), np.linalg.norm((P[:, 1:] - S(792, 520)[1:]) / (0.055, 0.075), axis=1)), np.linalg.norm((P[:, 1:] - S(612, 425)[1:]) / (0.05, 0.085), axis=1))
        return 0.9 * smoothstep(1.15, 0.7, o + 0.9 * (lit(P, 95) - 0.5)) * (np.abs(P[:, 0]) > 0.17)
    b.paint(frost, SNOW, on=["arm", "leg", "shoulder", "fist", "knuckle"])


def add_snow(b, tree):
    """The blanket over the back, its edge hanging in tongues, and a second over the brow of the neck."""
    rs = np.random.RandomState(4); E = []
    v = np.arange(14, 97, 4.1)
    for s in (1, -1):
        side = [(s * (np.interp(q, [14, 40, 60, 75, 97], [42, 58, 66, 60, 46]) + (15 if i % 2 else -9) * rs.uniform(0.5, 1.25) * np.interp(q, [14, 48], [0.3, 1])), q) for i, q in enumerate(v)]; E += side if s > 0 else side[::-1]
    V, F = cutout(TRUNK.at(tree, 0.06), E, 0.014, 0.022, 7.5); N = V[:, 2]
    b.add("snow", (V, F), None, "body", tint=ex.lit(V, F, (SNOWDK, SNOW, SNOWLT)), fuse=False, surface="skin")
    O = [(56, -2), (64, 12), (50, 20), (52, 30), (36, 35), (22, 44), (10, 38), (0, 46), (-10, 38), (-22, 44), (-36, 35), (-52, 30), (-50, 20), (-64, 12), (-56, -2)]
    V, F = cutout(SKULL.at(tree, 0.06), O, 0.012, 0.02, 7.5); b.add("snowhead", (V, F), None, "head", tint=ex.lit(V, F, (SNOWDK, SNOW, SNOWLT)), fuse=False, surface="skin")


# ==== the iceberg ============================================================================================================
def peak(b, name, X, Y, x, tip, r, seed, bone="body", cap=0.42, seg=8, lean=0.0):
    """A peak of ice from its foot (X, Y, x) to its tip, r its half sizes across and along at the foot: faces flat, each its own
    tone, and a cap of snow over its top whose edge runs down in points."""
    rs = np.random.RandomState(seed); base, top = S(X, Y, x), S(*tip); fs = (0.0, 0.22, 0.45, 0.68, 0.86); gs = (1.0, 0.8, 0.54, 0.31, 0.15); G = []
    ph = rs.uniform(0, 6); wob = rs.uniform(-0.16, 0.16, (len(fs), seg)); ridge = 1 + 0.17 * np.cos(np.arange(seg) * math.pi)       # every other corner a buttress
    for i, (f, g) in enumerate(zip(fs, gs)):
        c = base + (top - base) * f; a = ph + 2 * math.pi * (np.arange(seg) + rs.uniform(-0.12, 0.12, seg)) / seg; q = g * (ridge if i < 4 else 1) * (1 + wob[i])
        G.append(np.stack([c[0] + np.cos(a) * r[0] * Q * q, c[1] + np.sin(a) * r[1] * Q * q, c[2] + rs.uniform(-0.05, 0.05, seg) * (top - base)[2] * (i > 0)], 1))
    G = np.array(G); V, F = [], []
    def face(*q):
        F.append(list(range(len(V), len(V) + len(q)))); V.extend(q)
    for i in range(len(fs) - 1):
        for j in range(seg):
            k = (j + 1) % seg
            if (i + j) % 2: face(G[i][j], G[i][k], G[i + 1][k]); face(G[i][j], G[i + 1][k], G[i + 1][j])
            else: face(G[i][j], G[i][k], G[i + 1][j]); face(G[i][k], G[i + 1][k], G[i + 1][j])
    for j in range(seg):
        face(G[-1][j], G[-1][(j + 1) % seg], top)
    face(*G[0][::-1]); V, F = outward((np.array(V), F)); C = tone(V, F, ICE)
    for f in F:
        C[f] = C[f].mean(0) * rs.uniform(0.86, 1.12)
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="shell")
    # the snow: the same faces a little further out, cut off along a line of points
    m = seg * 2; A = np.arange(m) / 2.0; low = 1 - cap * np.where(np.arange(m) % 2 == 0, 1.35, 0.62) * rs.uniform(0.8, 1.15, m); R = []
    def on(j, f, out_):
        i = min(max(np.searchsorted(fs, f) - 1, 0), len(fs) - 2) if f < fs[-1] else len(fs) - 1; j0, j1, w = int(j) % seg, (int(j) + 1) % seg, j - int(j); ring = lambda n: G[n][j0] * (1 - w) + G[n][j1] * w
        p = ring(i) + (ring(i + 1) - ring(i)) * (f - fs[i]) / (fs[i + 1] - fs[i]) if i < len(fs) - 1 else ring(i) + (top - ring(i)) * (f - fs[i]) / (1 - fs[i])
        c = base + (top - base) * f; d = p - c; d[2] = 0; L = max(np.linalg.norm(d), 1e-6); return p + d / L * out_ + (0, 0, out_ * 0.4)
    for h, o in ((0.97, 0.007), (0.6, 0.0095), (0.25, 0.0095), (0.0, 0.006), (0.02, -0.006), (0.5, -0.006)):
        R.append(np.array([on(j, min(l + (1 - l) * h, 0.985), o) for j, l in zip(A, low)]))
    V, F = ex.solid(np.array(R)); V2, F2 = [], []
    for f in F:
        F2.append(list(range(len(V2), len(V2) + len(f)))); V2.extend(V[f])
    V2 = np.array(V2); b.add(name + "cap", (V2, F2), None, bone, tint=tone(V2, F2, (SNOW, SNOWLT, SNOWDK)), fuse=False, surface="skin")


def add_berg(b):
    peak(b, "main", 692, 318, 0, (694, 166, 4), (96, 78), 3, cap=0.44, seg=9)
    peak(b, "back", 624, 330, -6, (616, 236, -8), (66, 44), 8, cap=0.42); peak(b, "fore", 768, 312, -10, (768, 236, -12), (52, 34), 12, cap=0.45)
    peak(b, "near", 676, 340, 62, (684, 252, 58), (44, 44), 21, cap=0.42); peak(b, "far", 682, 340, -62, (676, 246, -60), (44, 44), 23, cap=0.42)
    peak(b, "nearb", 722, 338, 58, (724, 280, 62), (34, 30), 31, cap=0.45, seg=7); peak(b, "nearc", 632, 356, 52, (628, 292, 54), (36, 32), 33, cap=0.42, seg=7); peak(b, "farc", 634, 356, -54, (628, 290, -58), (36, 32), 37, cap=0.42, seg=7)
    peak(b, "stepa", 580, 362, 4, (566, 284, 4), (52, 38), 41, cap=0.45, seg=7); peak(b, "stepb", 544, 386, 0, (530, 318, 0), (42, 32), 43, "tail", cap=0.45, seg=7)
    peak(b, "stepc", 512, 412, 0, (496, 356, 0), (32, 28), 47, "tail", cap=0.45, seg=6); peak(b, "stepd", 484, 438, 0, (466, 394, 0), (24, 22), 53, "tail", cap=0.45, seg=6)


# ==== the head ===============================================================================================================
def add_head(b, tree):
    ice_horn(b, "horn", [S(852, 362), S(878, 324), S(918, 260), S(962, 172)], [0.071, 0.067, 0.045, 0.006], CLEAR, "head", seg=7, n=9, seed=6, flat=0.92, vary=0.13)
    for i, (P, r) in enumerate((([S(858, 340, 18), S(870, 316, 22), S(884, 292, 21)], 0.026), ([S(856, 342, -18), S(864, 318, -23), S(874, 298, -23)], 0.026), ([S(850, 338, 2), S(856, 314, 2), S(868, 288, 0)], 0.026))):
        ice_horn(b, f"hornlet{i}", P, [r, r * 0.75, 0.003], CLEAR, "head", seg=5, n=3, seed=i + 3, vary=0.13)
    for s in (1, -1):
        ice_horn(b, f"tusk{s}", [S(824, 384, 68 * s), S(836, 420, 82 * s), S(856, 462, 86 * s), S(888, 505, 76 * s)], [0.043, 0.046, 0.035, 0.003], ICE, "head", seg=7, n=8, seed=9, flat=0.85, vary=0.08)
    # the lip: one heavy pale roll, its corners drawn down
    L = [S(846, 410, 71), S(862, 397, 65), S(879, 390, 48), S(890, 387, 24), S(893, 386, 0), S(890, 387, -24), S(879, 390, -48), S(862, 397, -65), S(846, 410, -71)]
    V, F = tube(L, [0.009, 0.0165, 0.0185, 0.0185, 0.0185, 0.0185, 0.0185, 0.0165, 0.009], seg=12, per=5); b.add("lip", outward((V, F)), None, "head", tint=ex.lit(V, F, ("#8FA9BB", "#C2D4DE", "#D8E6EC")), fuse=False, surface="skin")
    M = [p + unit(p[0] * 2, -0.6, 0.1) * 0.0065 + (0, 0, 0.0165) for p in L]; b.add("mouthline", outward(tube(M[1:-1], [0.003, 0.0055, 0.006, 0.006, 0.006, 0.0055, 0.003], seg=7, per=5)), "#465C70", "head", fuse=False, surface="skin")
    for i, a in enumerate((-72, -52, -33, -16, 0, 16, 33, 52, 72)):                     # the grooves of the throat
        t = np.linspace(0, 1, 7); P = [POUCH.ring(math.radians(180 - a * (1 - 0.12 * u) * 1.0), 0.06 + 0.72 * u) for u in t]; line(b, tree, f"groove{i}", [c + r for c, r in P], 0.0052, GROOVE, "head", n=18, lift=0.0005)
    for s in (1, -1):
        c = np.array(tree.ray_cast(Vector(S(874, 362, 26 * s) + (0, -0.1, 0.1)), Vector(unit(0, 0.7, -0.7)))[0]); b.add(f"nostril{s}", ell(c, (0.0095, 0.012, 0.0065), rot=(35, 0, -25 * s), sub=2), INK, "head", fuse=False)
        # the brow: a ledge of frozen snow that runs down to the horn
        P = [S(820, 332, 74 * s), S(840, 332, 72 * s), S(858, 342, 60 * s), S(868, 354, 46 * s)]; V, F = tube(P, [0.014, 0.0245, 0.0225, 0.007], seg=10, per=4); b.add(f"brow{s}", outward((V, F)), None, "head", tint=ex.lit(V, F, (SNOWDK, SNOW, SNOWLT)), fuse=False, surface="skin")
        for i, (P, w) in enumerate((([(826, 344, 77), (814, 360, 82), (818, 376, 80)], 0.0042), ([(806, 330, 86), (796, 352, 92), (802, 376, 91)], 0.0042), ([(838, 374, 72), (850, 378, 68), (862, 376, 62)], 0.0042))):
            line(b, tree, f"fold{s}{i}", [S(X, Y, x * s) for X, Y, x in P], w, SHADE, "head", n=12)


def add_ice(b):
    """Splinters at the elbows, and the fluke."""
    for i, (P, r) in enumerate((([(752, 480, 134), (724, 458, 146), (694, 434, 150)], 0.044), ([(768, 506, 138), (744, 494, 150), (722, 480, 154)], 0.034))):
        for s in (1, -1):
            ice_horn(b, f"elbow{s}{i}", [S(X, Y, x * s) for X, Y, x in P], [r, r * 0.62, 0.003], ICE, "leg" + "RL"[s < 0], seg=5, n=4, seed=i + 2, vary=0.12)
    torn(b, "fluke", [S(462, 474, 2), S(450, 480, 34), S(438, 496, 68), S(428, 522, 90), S(424, 546, 96)], [0.032, 0.056, 0.057, 0.04, 0.004], unit(0, 0.72, 0.69), [(0, "#4F859C"), (0.45, "#7DB0C3"), (0.8, "#A9D2DF"), (1, "#CDE8F0")], "tail", (0.42, 0.6, 0.76, 0.9), (0.97,), thick=0.022, mirror=True, n=48, nv=9, deep=0.4, seed=2)


def cetiberg(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); tree = b.skin(0.0105)
    add_snow(b, tree); add_berg(b); add_head(b, tree); add_ice(b)
    for s in (1, -1):                                                         # creases at the wrist, the elbow and the knee
        for i, (L, X, a, z, bone) in enumerate(((ARM, 0, 60, 0.86, "leg"), (ARM, 0, 50, 0.44, "leg"), (LEG, 0, 60, 0.52, "hind"), (LEG, 0, 55, 0.76, "hind"))):
            P = [L.ring(math.radians(q), z + 0.012 * math.sin(q * 0.05)) for q in np.linspace(a - 34, a + 34, 7)]; line(b, tree, f"fold{bone}{s}{i}", [(c + r) * (s, 1, 1) for c, r in P], 0.0045, SHADE, bone + "RL"[s < 0], n=14)
    build_worn(b, ["snow", "groove", "fold"], voxel=0.0105, smooth=4, band=0.009, wband=0.06)
    ease(k.ob, {"tail": 0.6})
    n = unit(0.84, -0.52, 0.06); h = tree.ray_cast(Vector(S(845, 359, 50) + n * 0.3), Vector(-n)); p = np.array(h[0])
    almond = [(-1.0, -0.3), (-0.5, 0.3), (0.1, 0.62), (0.7, 0.62), (1.0, 0.25), (0.75, -0.45), (0.15, -0.8), (-0.55, -0.72)]
    disc = lambda r, c=(0, 0), e=1.4: [(c[0] + r * math.cos(t), c[1] + r * e * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    ex.eyes_of(b, tree, p, n, (0.0285, 0.0205), almond, [(None, "#C3D3DC", None), (disc(0.66, (-0.06, -0.05), 1.3), "#22364A", None), (disc(0.17, (-0.24, 0.22)), "#FFFFFF", None)], INK, brow=(0.02, 0.5), line=0.3, rim=1.26)
    k.export(out)


if __name__ == "__main__":
    cetiberg(*args())
