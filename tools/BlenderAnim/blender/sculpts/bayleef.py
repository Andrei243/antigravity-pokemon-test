# Bayleef sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bayleef.py -- <the export's Bayleef.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a small long-necked
# dinosaur the colour of butter, solid as a table on four round legs. One long leaf like a boomerang springs from a stalk on its brow,
# bitten out on its inner side; and round the foot of its neck stand curled leaves, each a plump bud with two seams, apart from one another.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, outward, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across
BUTTER, BUTTERDK, BUTTERLT, LEAF, LEAFDK, LEAFLT, SEAM, WHITE, RED, INK = "#F1DC5C", "#C2A232", "#FBF0A0", "#86B354", "#557F36", "#A9D46E", "#3F6228", "#F7F7F4", "#D4142E", "#17100C"
q = 0.00174
BUDS = [((198, 320, -12), (146, 299, -26), 16.5), ((190, 344, 6), (127, 359, 6), 16), ((194, 354, 30), (148, 414, 46), 17), ((220, 352, 44), (248, 418, 66), 19), ((242, 340, 38), (301, 373, 58), 18.5), ((246, 320, 18), (317, 299, 24), 16), ((246, 312, -16), (282, 274, -34), 15), ((214, 330, -34), (190, 366, -72), 17), ((236, 332, -36), (268, 356, -74), 17)]


def bud(V, n, root, tip, w):
    r, t = np.array(root, float), np.array(tip, float); s = np.unique(np.concatenate([np.linspace(0.05, 0.95, 15), [0, 0.004, 0.015, 0.03, 0.97, 0.985, 0.996, 1, 0.355, 0.375, 0.395, 0.665, 0.685, 0.705]])); W, F = tube([V.at(*(r + (t - r) * x)) for x in s], w * V.q * np.maximum(1 - np.abs(2 * s - 1) ** 2.5, 0.0004) ** 0.5, seg=16, per=1)
    W = np.array(W, float); a, e = V.at(*r), V.at(*t); d = e - a; u = ((W - a) @ d) / (d @ d); o = W - a - u[:, None] * d; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9; k = (0.7 * smoothstep(0.35, 0.0, u) + 0.35 * np.clip(-(o @ Z), 0, 1))[:, None].clip(0, 1); l = (0.75 * np.clip(o @ unit(*(Z + V.N * 0.5)), 0, 1) ** 2)[:, None]; ring = np.maximum(smoothstep(0.016, 0.006, np.abs(u - 0.375)), smoothstep(0.016, 0.006, np.abs(u - 0.685)))[:, None]
    c = (srgb(LEAF) * (1 - k) + srgb(LEAFDK) * k) * (1 - l) + srgb(LEAFLT) * l; V.b.add(n, outward((W, F)), None, "body", tint=c * (1 - ring) + srgb(SEAM) * ring, fuse=False, surface="leaf")


def add_body(b, V):
    V.flesh("trunk", "body", [(224, 374, 0, 50), (256, 378, 0, 60), (298, 384, 0, 60), (330, 396, 0, 50)], BUTTER, seg=30); V.flesh("neck", "body", [(228, 358, 0, 46), (225, 328, 0, 34), (223, 300, 0, 27), (223, 276, 0, 24)], BUTTER, seg=24); V.flesh("tail", "tail", [(326, 372, -2, 38), (354, 362, -6, 27), (373, 345, -10, 13), (383, 333, -12, 4.5)], BUTTER)
    for n, bone, L, w in (("legR", "legR", [(272, 394, 32, 38), (277, 434, 42, 30), (281, 472, 46, 27), (281, 484, 46, 26)], 282), ("legL", "legL", [(208, 392, -16, 38), (203, 440, -26, 26), (201, 470, -28, 23), (201, 477, -28, 22)], 196), ("hindR", "hindR", [(334, 400, 26, 42), (342, 440, 32, 31), (347, 472, 34, 27), (347, 482, 34, 25)], 347), ("hindL", "hindL", [(290, 402, -34, 40), (284, 440, -42, 28), (280, 466, -44, 24), (280, 474, -44, 23)], 276)):
        V.flesh(n, bone, L, BUTTER, seg=22); x, y, d, r = L[-1]; g = 494 + 0.17 * (d + r)
        for i, (o, z) in enumerate(((-13, 0.80), (0, 0.98), (13, 0.80))):
            (V.lump(f"{n}n{i}", bone, w + o, g - 7, d + r * z, (8, 7, 8), WHITE, 0, sub=3) if i == 1 else V.lump(f"{n}t{i}", bone, w + o, g - 7, d + r * z, (7, 7.5, 7), BUTTER, 0, sub=3))
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k: (lambda P: k * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); on = ["trunk", "neck", "leg", "hind", "tail"]
    b.paint(lambda P: 0.5 * smoothstep(0, -56, D(P)), BUTTERDK, on=on); b.paint(lambda P: 0.55 * smoothstep(404, 440, Y(P)), BUTTERDK, on=["trunk"]); b.paint(sun((284, 356), (34, 18), 0.6), BUTTERLT, on=["trunk"]); b.paint(sun((278, 424), (13, 38), 0.5), BUTTERLT, on=["legR"]); b.paint(sun((222, 300), (10, 34), 0.5), BUTTERLT, on=["neck"])
    for i, B in enumerate(BUDS):
        bud(V, f"bud{i}", *B)


def add_head(b, V):
    V.flesh("throat", "head", [(224, 284, 0, 24), (224, 258, 0, 26), (222, 236, 2, 32)], BUTTER, seg=24); V.lump("skull", "head", 209, 220, 6, (42, 43, 42), BUTTER, 0, sub=5, fuse=True); V.flesh("snout", "head", [(200, 230, 10, 34), (184, 236, 16, 27), (175, 240, 20, 21)], BUTTER, seg=24)
    D = V.deep; b.paint(lambda P: 0.45 * smoothstep(0, -40, D(P)), BUTTERDK, on=["skull", "snout", "throat"]); b.paint(lambda P: 0.5 * smoothstep(250, 270, V.pic(P)[1]) * smoothstep(290, 272, V.pic(P)[1]), BUTTERDK, on=["snout", "throat"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (200, 194)) / (24, 14)) ** 2).sum(1)), BUTTERLT, on=["skull"])
    shade = lambda X, Y: srgb(LEAFLT) + (srgb("#6F9C48") - srgb(LEAFLT)) * smoothstep(210, 80, np.asarray(Y))[:, None]
    V.sail("blade", "leaf", [(131, 225), (133, 207), (142, 185), (155, 163), (172, 141), (195, 118), (222, 97), (250, 80), (270, 71), (286, 65), (283, 76), (270, 103), (259, 124), (244, 138), (246, 127), (243, 120), (235, 118), (222, 121), (210, 132), (206, 143), (208, 150), (214, 153), (224, 154), (216, 161), (196, 172), (172, 180), (158, 186), (148, 198), (140, 212), (137, 224)], shade, lambda X, Y: 24 - 0.16 * (np.asarray(X) - 131), 4.5, fine=7, surface="leaf")
    V.roll("stalk", "leaf", [(133, 223, 23, 4), (145, 220, 23, 4.4), (160, 216, 22, 6)], LEAF, seg=12, surface="leaf"); V.lump("bract", "leaf", 163, 214, 22, (6, 14, 13), LEAF, 14, sub=3)


def bayleef(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 262, 494, slope=-0.36); add_head(b, V); face = b.skin(0.0074, 4); add_body(b, V)
    M = lambda n, L, l=0.9, f=5.0: V.marks(n, "head", face, L, d=150, lift=l, fine=f); M("nostril", [(oval(173, 252, 1.8, 2.6, 20), "#6A5418")]); M("mouth", [(line((186, 257), (204, 251), (222, 243), w=1.4), "#A8862A")]); M("brow", [(line((195, 211), (196, 207), (199, 205), w=1.3), "#A8862A")])
    b.build(voxel=0.0084, smooth=5, band=0.005, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((210, 224, 0.15),)) + [across(V, face, 206, 222, tip=0.8, turn=-0.5)], (12.5 * q, 18.5 * q), [(-0.95, 0.1), (-0.55, 0.78), (0.1, 1.0), (0.72, 0.6), (1.0, -0.2), (0.92, -0.72), (-0.7, -1.02), (-0.95, -0.5)], [(None, WHITE, None), (so.oval(0.78, 1.15, (-0.36, 0.0)), RED, None), (so.oval(0.34, 0.56, (-0.24, -0.06)), INK, None), (so.oval(0.26, 0.26, (-0.42, 0.42)), "#FFFFFF", None)], INK, brow=(0.1, 0.5), rim=1.09, line=0.3, fine=0.0095, base=0.0016)
    k.export(out)


if __name__ == "__main__":
    bayleef(*args())
