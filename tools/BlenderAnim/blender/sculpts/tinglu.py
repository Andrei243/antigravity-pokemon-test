# Ting-Lu sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tinglu.py -- "<the export's Ting-Lu.glb>" <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it faces as the others do, on the plane the game's front
# camera sees (skeledirge.py's Low): a stag made of a hillside. Blocks of earth in layers, tan over cream over red over brown, on
# four columns with red hems; a neck held out like a beam; and set down on the head a bronze cauldron wider than the shoulders,
# green with age, full of earth, whose broken legs and handles are the antlers.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, outward, args, sibling

sk = sibling("skeledirge"); tk = sk.tk; Low = sk.Low; hy, lx, so, ball, Z, oval, line = tk.hy, tk.lx, tk.so, tk.ball, tk.Z, tk.oval, tk.line
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
hold = sibling("dragapult").hold
TAN, TANDK, CREAM, RED, REDDK, BROWN, BROWNDK, BRONZE, BRONZEDK, BRONZELT, RUST, EARTH, INK, FIRE, GOLD = "#C79F80", "#9C785C", "#E3C8B2", "#8A2A22", "#611A15", "#80644A", "#574230", "#4A7C74", "#2C504C", "#78ABA0", "#7A4234", "#5C4632", "#1A1614", "#F0301C", "#FFD028"
q = 0.00222
METAL = (BRONZEDK, BRONZE, BRONZELT)


def strata(V, n, bone, X, Y, d, r, bands, tilt=0.0, p=3.6, cols=44, rows=22, dark=0.0, flat=0.0):
    """A boulder with flat sides in layers of earth, each with a clean edge: a box rounded by p, built of rows from its top down.
    bands: (how far down it begins, from -1 at the top to 1, colour), the first at -1; dark: how much the last one darkens;
    flat: how far the bands' own edge dips toward the picture's right."""
    a = math.radians(tilt); e = V.m * V.E; u, w = e * math.cos(a) - Z * math.sin(a), Z * math.cos(a) + e * math.sin(a); E_ = [t for t, _ in bands[1:]]; S = sorted(set(np.round(np.sin(np.linspace(-math.pi / 2, math.pi / 2, rows)), 4).tolist() + E_)); T = [(t, next(c for y, c in bands[::-1] if t > y or y == -1)) for t in S]
    for t in E_:
        i = next(i for i, g in enumerate(T) if g[0] == t); T.insert(i + 1, (t, next(c for y, c in bands if y == t)))
    A = np.linspace(0, 2 * math.pi, cols, endpoint=False); ca, sa = np.cos(A), np.sin(A); k = (np.abs(ca) ** p + np.abs(sa) ** p) ** (-1 / p); W, C = [], []; last = bands[-1][0]
    for t, c in T:
        g = max(1 - abs(t) ** p, 1e-6) ** (1 / p); y = t + flat * ca * k * g; q_ = srgb(c) * (1 - dark * np.clip((t - last) / (1 - last), 0, 1))
        W += [V.at(X, Y, d) + (u * x * r[0] * g + V.N * z * r[2] * g - w * h * r[1]) * V.q for x, z, h in zip(ca * k, sa * k, y)]; C += [q_] * cols
    m = len(T); F = [[i * cols + j, i * cols + (j + 1) % cols, (i + 1) * cols + (j + 1) % cols, (i + 1) * cols + j] for i in range(m - 1) for j in range(cols)] + [list(range(cols))[::-1], [(m - 1) * cols + j for j in range(cols)]]; V.b.add(n, outward((np.array(W), F)), None, bone, tint=np.array(C), fuse=False, surface="shell")


def layers(b, V, on, L):
    """Paint in strata: L is (colour, X, Y) from the top down, each beginning under the line through its points."""
    for c, X, Y in L:
        b.paint(lambda P, X=X, Y=Y: (lambda x, y: smoothstep(-1.6, 1.6, y - np.interp(x, X, Y)))(*V.pic(P)), c, on=on)


def across(V, tree, X, Y, tip=0.55, turn=0.8):
    """The place on the far side of a head opposite the pixel, and the way it looks."""
    o = V.at(X, Y, 0); h = tree.ray_cast(tuple(o - V.N * 0.5), tuple(V.N)); return np.array(h[0]), unit(*(-V.N * tip + V.m * V.E * turn))


def add_body(b, V):
    strata(V, "rump", "body", 122, 318, 0, (57, 60, 57), [(-1, TAN), (-0.32, CREAM), (-0.04, RED), (0.17, BROWN)], -8, p=3.4, dark=0.35, flat=-0.05); strata(V, "mid", "body", 210, 306, 0, (63, 93, 67), [(-1, TAN), (-0.46, CREAM), (-0.23, RED), (-0.04, BROWN)], -5, p=4.2, dark=0.45); strata(V, "hump", "body", 206, 236, 0, (47, 32, 50), [(-1, TAN), (0.95, TAN)], -8, p=3.4)
    V.leaf("tail", "tail", [(122, 288, 0, 34), (76, 291, 0, 28), (26, 309, 0, 5)], TAN, 0.7, fuse=True); V.b.add("neck", tube([V.at(x, y, d) for x, y, d in ((240, 294, 0), (280, 292, 0), (330, 286, 0), (378, 280, 0))], np.array([42, 40, 32, 27]) * V.q, seg=4 * 6, per=6), BROWN, "body"); layers(b, V, ["neck"], [(CREAM, [200, 420], [200, 200]), (RED, [262, 330, 400], [257, 256, 254]), (BROWN, [262, 330, 400], [269, 268, 262])]); b.paint(lambda P: 0.5 * smoothstep(284, 316, V.pic(P)[1]), BROWNDK, on=["neck"])


def add_legs(b, V):
    for t, X, d, Y in (("legR", 246, 46, 0), ("legL", 190, -44, 2), ("hindR", 104, 44, 8), ("hindL", 50, -40, 12)):
        front = t.startswith("leg"); S = 1 if front else -1; k = X + (6 if front else -10); s = X + (12 if front else -22)
        V.lump("knee" + t, t, k, 376 + Y * 0.6, d, (29, 26, 26), RED, 0, sub=4, fuse=True); b.paint(lambda P: 0.5 * smoothstep(384, 402, V.pic(P)[1]), REDDK, on=["knee" + t]); strata(V, "thigh" + t, t, X, 330 + Y, d, (36, 48, 32), [(-1, TAN), (-0.24, CREAM), (0.58, RED)], 7 * S, p=2.7, cols=36, rows=18, flat=-0.06)
        L = [(s - 2 * S, 398, d, 26), (s, 430, d, 29), (s + 1 * S, 470, d, 32), (s + 2 * S, 512, d, 34)]; W, F = tube([V.at(*p[:3]) for p in L], np.array([p[3] for p in L]) * V.q, seg=28, per=7); W = np.array(W, float); W[:, 2] = np.maximum(W[:, 2], 0.0); dk = np.clip((W[:, 2] - 0.05) / 0.16, 0, 1)[:, None]
        b.add("shin" + t, outward((W, F)), None, t, tint=srgb(BROWNDK) * (1 - dk) * 0.45 + srgb(BROWN) * (1 - (1 - dk) * 0.45), fuse=False, surface="shell"); c = V.at(s + 2 * S, 0, d); A = np.linspace(0, 2 * math.pi, 28, endpoint=False); H = [(33.6, 0), (36.0, 1.5), (35.4, 16), (30.0, 19)]; W = [np.array((c[0], c[1], h * q)) + (V.E * math.cos(a) + V.N * math.sin(a)) * r * q for r, h in H for a in A]
        b.add("hem" + t, outward((np.array(W), [[i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j] for i in range(3) for j in range(28)] + [list(range(28))[::-1], [84 + j for j in range(28)]])), RED, t, fuse=False, surface="shell"); hold(b, "toe" + t, [np.array((c[0], c[1], 0)) + V.E * V.m * u * q + V.N * v * q + Z * w * q for u in (24, 50) for v in (-13, 13) for w in (0, 13)], (REDDK, RED, "#A83A30"), 3, t)
        if not front:
            V.leaf("spur" + t, t, [(s - 14, 424, d, 16), (s - 20, 400, d, 12), (s - 32, 371, d, 1.5)], BROWN, 0.7, seg=8)


def add_head(b, V):
    strata(V, "head", "head", 399, 280, 4, (38, 21, 30), [(-1, TANDK), (-0.72, BROWN)], 6, p=5.0, dark=0.35, cols=40); strata(V, "browpl", "head", 370, 262, 4, (36, 9, 27), [(-1, CREAM), (0.9, CREAM)], 4, p=4.0, cols=36, rows=12)
    for i, L in enumerate(([(372, 300, 6, 16), (372, 318, 6, 11), (373, 334, 6, 5)], [(388, 302, 10, 18), (389, 324, 10, 13), (388, 343, 10, 6)], [(406, 300, 6, 14), (404, 314, 6, 9), (402, 324, 6, 4)])):
        V.leaf(f"beard{i}", "head", L, BROWN if i != 1 else TANDK, 0.8, seg=8)
    return V.tree("head", "browpl")


def add_bowl(b, V):
    c = V.at(383, 118, 4); seg = 64; R = [(0, 136), (26, 134), (50, 125), (70, 107), (83, 84), (90, 58), (92.5, 32), (94, 10), (94, 0), (91, -2.5), (86, -1), (84, 8), (84, 14), (56, 9), (26, 4), (0, 2)]; T = np.linspace(0, 2 * math.pi, seg, endpoint=False); W, C = [], []; rnd = np.random.RandomState(7); S = [(rnd.uniform(0, 6.283), rnd.uniform(0, 130), rnd.uniform(0.10, 0.30), rnd.uniform(8, 22), i % 3) for i in range(26)]
    prof = np.array([(np.interp(t, range(len(R)), [r[0] for r in R]), np.interp(t, range(len(R)), [r[1] for r in R]), t) for t in np.linspace(0, len(R) - 1, 61)])
    for r, y, t in prof:
        for a in T:
            W.append(c + (V.E * math.cos(a) + V.N * math.sin(a)) * max(r, 0.4) * q - Z * y * q)
            if t > 11.4:
                k = srgb(EARTH) * (0.85 + 0.25 * math.sin(a * 5 + r * 0.2))
            elif t > 9.4:
                k = srgb(BRONZEDK)
            else:
                k = srgb(BRONZE) * (1 - 0.35 * smoothstep(60, 136, y)) + srgb(BRONZEDK) * 0.35 * smoothstep(60, 136, y)
                for sa, sy, wa, wy, kind in S:
                    g = math.exp(-((((a - sa + math.pi) % (2 * math.pi) - math.pi) / wa) ** 2 + ((y - sy) / wy) ** 2)); k = k * (1 - 0.6 * g) + srgb((BRONZELT, RUST, BRONZEDK)[kind]) * 0.6 * g
            W_ = np.clip(k, 0, 1); C.append(W_)
    n = len(prof); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    b.add("bowl", outward((np.array(W), F)), None, "head", tint=np.array(C), fuse=False, surface="metal"); tr = V.tree("bowl"); K = lambda n, L, o=None, l=1.0, c=BRONZEDK: V.marks(n, "head", tr, [(p, c) for p in L], d=200 if o is None else 0, lift=l, fine=8, out=o)
    LINES = [line((343, 143), (372, 142), (400, 143), w=2.6), line((343, 143), (336, 168), (324, 194), w=2.6), line((400, 143), (394, 168), (390, 192), w=2.6), line((400, 143), (430, 145), (458, 149), w=2.6), line((390, 192), (416, 198), (440, 201), w=2.6), line((458, 149), (455, 176), (440, 201), w=2.6)]; K("frame", LINES); K("seal", [line((417, 165), (434, 167), w=2), line((434, 167), (432, 180), w=2), line((432, 180), (416, 177), w=2), line((416, 177), (417, 165), w=2)]); K("frameb", LINES, -V.N)
    K("rust", [sharp([(388, 137), (400, 131), (407, 132), (418, 143), (390, 142)]), oval(352, 172, 11, 15, 10)], None, 0.9, RUST)
    H = lambda n, L, c=BRONZE, sg=16: V.roll(n, "head", L, c, seg=sg, per=6, surface="metal"); Hd = lambda n, P: hold(b, n, [V.at(*p) for p in P], METAL, len(n), "head")
    H("ant0", [(334, 122, -24, 15), (318, 98, -30, 14), (300, 78, -36, 13), (280, 62, -40, 11), (268, 42, -42, 8.5), (263, 12, -44, 3)]); H("ant1", [(304, 82, -36, 11), (295, 56, -40, 10), (290, 16, -42, 9)]); H("ant2", [(300, 126, -34, 11), (304, 98, -36, 9)]); H("ant3", [(456, 122, -20, 9), (464, 92, -22, 7), (471, 58, -24, 3)]); H("ant4", [(416, 122, -60, 13), (417, 108, -60, 10), (417, 98, -60, 3)]); H("ant5", [(420, 124, 62, 8), (424, 100, 66, 6.5), (426, 82, 68, 2.5)])
    for i, (x, y, d, r) in enumerate(((320, 90, -18, 9),)):
        V.lump(f"scar{i}", "head", x, y, d, (r, r * 1.3, 4), RUST, -30, sub=2)
    H("legf", [(357, 188, 82, 8), (357, 204, 92, 17), (354, 226, 92, 13), (350, 256, 84, 2.5)], "#5C968C"); V.lump("legfs", "head", 360, 213, 107, (6, 8, 3), RUST, 10, sub=2); V.lump("legfs1", "head", 347, 203, 105, (4, 5, 3), RUST, 30, sub=2); H("legb", [(400, 196, -78, 10), (400, 214, -88, 15), (398, 240, -84, 3)])
    Hd("earR", [(480, 138, 8), (497, 134, 6), (512, 150, 4), (506, 178, 6), (482, 219, 10), (466, 224, 12), (462, 196, 14), (482, 138, -18), (510, 152, -18), (480, 216, -16), (464, 220, -12), (476, 170, -10)]); Hd("earRr", [(488, 135, 7), (499, 133, 5), (512, 149, 3), (500, 150, 8), (490, 140, -10), (508, 150, -12)]); Hd("earL", [(292, 124, 10), (268, 140, 10), (270, 158, 10), (290, 204, 12), (302, 216, 12), (300, 170, 18), (294, 126, -16), (268, 142, -16), (290, 204, -14)]); H("foot", [(436, 226, 8, 22), (454, 244, 8, 18), (463, 262, 6, 9)])


def tinglu(src, out):
    k = Kit(src, coat="shell"); b = lx.Beast(k); V = Low(b, q, 238, 496, flip=True, slope=0.5); face = add_head(b, V); only = V.tree("head"); add_body(b, V); add_legs(b, V); add_bowl(b, V)
    V.marks("mask", "head", face, [(sharp([(368, 259), (384, 262), (402, 267), (420, 272), (404, 277), (388, 277), (370, 283), (376, 272)]), INK), (sharp([(416, 296), (422, 283), (427, 296)]), FIRE), (sharp([(427.5, 296), (431.5, 285), (435, 296)]), FIRE)], d=140, lift=1.6, fine=6)
    b.build(voxel=0.0102, smooth=2, band=0.004, wband=0.05); E = eyes_at(V, only, ((390, 269.5, 0.0),)) + [across(V, only, 394, 270)]
    hy.gaze(b, only, E, (12.5 * q, 5.0 * q), [(-1.0, -0.9), (-0.3, 0.0), (0.4, 0.7), (1.0, 1.0), (0.9, 0.0), (0.3, -0.7), (-0.4, -1.0)], [(None, FIRE, FIRE), (so.oval(0.22, 0.62, (0.15, 0.1)), GOLD, GOLD)], INK, brow=(0.05, 0.6), rim=1.2, line=0.5, fine=0.0080, base=0.0044, shut=FIRE)
    k.export(out)


if __name__ == "__main__":
    tinglu(*args())
