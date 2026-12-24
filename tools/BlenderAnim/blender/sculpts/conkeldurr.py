# Conkeldurr sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/conkeldurr.py -- <the export's Conkeldurr.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): an old foreman who leans on
# two concrete columns as another would on a stick. Everything is arms: shoulders wider than he is tall, roped with pink veins that
# stand out of the skin, great hands hooked over the tops of the pillars; between them a clown of a face, a red ball for a nose, one
# sour eye under a heavy lid; and all of it on a short waist and bandy legs. The pillars are round, cracked and broken off below.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
from sculptkit import outward, spline


def depth(V, tree, X, Y):
    """How far the skin stands before the body's plane at a pixel; the plane itself off its edge."""
    h = tree.ray_cast(tuple(V.at(X, Y, 160)), tuple(-V.N)); return 0.0 if h[0] is None else float(V.deep(np.array([h[0]]))[0])


SKIN, SKINDK, SKINLT, VEIN, VEINDK, STONE, STONEDK, STONELT, CRACK, NOSE, NOSELT, BEARD, WHITE, INK = "#C68E62", "#8E5E3C", "#E8B88C", "#DC8496", "#A8566A", "#A2A9AD", "#7C8282", "#C9D0D4", "#6A7072", "#D43A50", "#F07882", "#A4A8AA", "#F6F6F4", "#16120E"
q = 0.00174


class Pressed(Low):
    """What stands out at the sides is drawn in a little, or the game's board would cut the pillars."""

    def at(V, X, Y, d=0.0):
        e = X - 255; return Low.at(V, X if abs(e) < 55 else 255 + math.copysign(55 + (abs(e) - 55) * 0.88, e), Y, d)

    def pic(V, P):
        X, Y = Low.pic(V, P); e = X - 255; return np.where(np.abs(e) < 55, X, 255 + np.sign(e) * (55 + (np.abs(e) - 55) / 0.88)), Y


def column(V, x, d, y0, y1, r, seg=40):
    """A round column with flat ends, broken off unevenly below."""
    rows = [(y0, 0.02), (y0, 0.96), (y0 + 2, 1.0), (y0 + 50, 1.0), ((y0 + y1) / 2, 1.0), (y1 - 50, 1.0), (y1 - 14, 1.0), (None, 1.0), (y1 - 9, 0.92), (y1 - 9, 0.02)]; W = []
    for y, g in rows:
        c = V.at(x, y1 if y is None else y, d)
        for i in range(seg):
            t = 2 * math.pi * i / seg; jag = V.q * (7 * abs(math.sin(2.5 * t + x)) + 4 * abs(math.sin(5.5 * t))) if y is None else 0.0; W.append(c + r * g * V.q * (math.cos(t) * V.E + math.sin(t) * V.N) + jag * Z)
    return np.array(W), [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(rows) - 1) for i in range(seg)]


def conkeldurr(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Pressed(b, q, 255, 492, slope=-0.12)
    V.lump("chest", "body", 278, 268, 0, (72, 74, 58), SKIN, 0, sub=5, fuse=True); V.flesh("waist", "body", [(290, 320, 0, 48), (292, 350, 0, 40), (288, 376, 0, 46)], SKIN, seg=26); V.lump("hips", "body", 284, 394, 0, (73, 45, 50), SKIN, 0, sub=4, fuse=True)
    V.flesh("legR", "legR", [(318, 402, 8, 44), (334, 434, 16, 31), (332, 458, 22, 20), (330, 480, 26, 17)], SKIN, seg=22); V.flesh("footR", "legR", [(332, 484, 26, 13), (312, 490, 46, 11), (296, 494, 58, 6)], SKIN, seg=16); V.flesh("legL", "legL", [(246, 402, 4, 44), (228, 434, 8, 31), (230, 458, 12, 20), (232, 480, 14, 17)], SKIN, seg=22); V.flesh("footL", "legL", [(236, 482, 14, 13), (214, 488, 24, 11), (198, 491, 30, 6)], SKIN, seg=16)
    V.lump("ballL", "armL", 190, 268, 0, (52, 66, 48), SKIN, 0, sub=5, fuse=True); V.flesh("foreL", "armL", [(176, 280, -8, 48), (142, 272, -26, 42), (124, 242, -40, 31), (116, 206, -42, 21), (108, 186, -30, 17)], SKIN, seg=24); V.lump("ballR", "armR", 350, 264, 4, (56, 74, 50), SKIN, 0, sub=5, fuse=True); V.flesh("foreR", "armR", [(362, 276, -12, 52), (400, 268, -36, 48), (430, 244, -46, 37), (438, 208, -40, 25), (430, 184, -22, 19)], SKIN, seg=24)
    palm = lambda n, bone, L: V.flesh(n, bone, L, SKIN, seg=16)
    palm("palmL", "armL", [(120, 186, -28, 17), (90, 188, -12, 16), (62, 190, -8, 14)]); palm("f0L", "armL", [(62, 190, -4, 13), (54, 192, 28, 14), (50, 204, 48, 15), (52, 212, 52, 13)]); palm("f1L", "armL", [(104, 182, -8, 15), (102, 180, 26, 16), (99, 193, 50, 16), (99, 202, 54, 13)]); palm("thumbL", "armL", [(122, 200, -30, 15), (146, 216, 0, 14), (150, 236, 22, 15), (147, 246, 30, 13)])
    palm("palmR", "armR", [(438, 184, -20, 18), (404, 182, 0, 16), (374, 180, 6, 15)]); palm("f0R", "armR", [(374, 176, 6, 15), (370, 176, 50, 17), (366, 190, 78, 16), (366, 198, 82, 13)]); palm("f1R", "armR", [(436, 182, 0, 16), (434, 180, 48, 17), (432, 196, 78, 16), (433, 206, 82, 13)]); palm("thumbR", "armR", [(388, 200, -30, 16), (350, 214, 14, 14), (334, 232, 44, 14), (332, 248, 52, 13)])
    V.lump("skull", "head", 253, 246, 48, (47, 56, 45), SKIN, 0, sub=5, fuse=True); face = b.skin(0.0076, 4); V.flesh("knob", "head", [(258, 200, 42, 20), (262, 184, 42, 14), (268, 164, 42, 22), (272, 156, 42, 17)], SKIN, seg=20); tree = b.skin(0.0094, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["chest", "waist", "hips", "leg", "foot", "ball", "fore", "palm", "f0", "f1", "thumb", "skull", "knob"]; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: 0.5 * smoothstep(0, -60, D(P)), SKINDK, on=on); b.paint(lambda P: 0.5 * smoothstep(296, 344, Y(P)) * smoothstep(380, 350, Y(P)), SKINDK, on=["chest", "waist", "ball"]); b.paint(sun((258, 210), (20, 12), 0.8), SKINLT, on=["skull"]); b.paint(sun((280, 382), (34, 18), 0.6), SKINLT, on=["hips", "waist"]); b.paint(sun((152, 250), (14, 22), 0.6), SKINLT, on=["foreL", "ballL"]); b.paint(sun((268, 158), (10, 12), 0.7), SKINLT, on=["knob"])
    for i, (bone, r, P) in enumerate((("armL", 8.5, [(204, 214), (186, 236), (178, 268), (186, 302), (212, 334)]), ("armL", 8.5, [(222, 216), (206, 240), (200, 270), (208, 304), (236, 334)]), ("armL", 6.5, [(150, 226), (168, 218), (186, 222)]), ("armR", 9, [(342, 200), (326, 220), (316, 254), (320, 296), (342, 332)]), ("body", 7, [(334, 196), (312, 206), (296, 224)]), ("body", 7, [(276, 296), (288, 316), (308, 332), (334, 336)]), ("body", 6.5, [(260, 304), (263, 326), (270, 346)]), ("legL", 6.5, [(246, 368), (233, 378), (236, 400)]), ("legR", 7, [(344, 370), (324, 382), (310, 398)]))):
        P = [tuple(p[:2]) for p in spline([(*p, 0) for p in P], n=13)]; L = [(x, y, depth(V, tree, x, y) + r * 0.35, r) for x, y in P]; L[0] = (*L[0][:3], r * 0.5); L[-1] = (*L[-1][:3], r * 0.4); V.roll(f"vein{i}", bone, L, VEIN if i % 2 == 0 else "#CE7688", seg=12, surface="skin")
    for x, y, d in ((150, 262, -78), (180, 262, -56)):
        V.roll(f"veinb{x}", "armL", [(x - 6, 214, d + 40, 4), (x, 236, d + 8, 7), (x + 2, 268, d, 7.5), (x, 300, d + 10, 7), (x - 4, 322, d + 36, 4)], VEIN, seg=10, surface="skin"); V.roll(f"veinc{x}", "armR", [(560 - x + 6, 206, d + 30, 4), (560 - x, 230, d - 2, 7.5), (560 - x, 266, d - 8, 8), (560 - x, 302, d + 4, 7.5), (560 - x + 2, 328, d + 34, 4)], VEIN, seg=10, surface="skin")
    for n, bone, x, d, y0, r in (("pillarL", "armL", 90, 0, 208, 47), ("pillarR", "armR", 400, 26, 199, 56)):
        y1 = 490 + 0.17 * d; W, F_ = column(V, x, d, y0, y1, r); XX, YY = V.pic(W); o = W - np.array([V.at(x, yy, d) for yy in YY]); o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9
        l = smoothstep(0.2, 1.0, o @ unit(*(V.N * 0.9 - V.E * 0.4)))[:, None]; dk = (0.8 * smoothstep(y1 - 34, y1 - 6, YY))[:, None]; b.add(n, outward((W, F_)), None, bone, tint=(srgb(STONE) * (1 - l) + srgb(STONELT) * l) * (1 - dk) + srgb(STONEDK) * dk, fuse=False, surface="shell")
        ps = V.tree(n); C = [((68, 214), (67, 252), (54, 272), (58, 286)), ((54, 272), (46, 275)), ((104, 376), (105, 420), (109, 436)), ((88, 390), (92, 398), (105, 404)), ((126, 214), (127, 240), (124, 262), (126, 280))] if n == "pillarL" else [((380, 206), (385, 222), (384, 248), (401, 269), (426, 254), (432, 240)), ((401, 269), (384, 280)), ((400, 398), (400, 440), (390, 476)), ((400, 432), (420, 420), (423, 412))]
        V.marks(n + "c", bone, ps, [(line(*P, w=1.9), CRACK) for P in C] + ([(oval(98, 284, 2.4, 2, 0), CRACK), (oval(103, 312, 2.6, 2, 0), CRACK), (oval(107, 336, 2.4, 2, 0), CRACK), (oval(76, 306, 6.5, 8, 0), STONEDK), (oval(128, 344, 3.5, 9, 0), STONEDK)] if n == "pillarL" else [(oval(405, 315, 3, 2.2, 0), CRACK), (oval(403, 336, 3, 2.2, 0), CRACK), (oval(392, 358, 2.4, 2.4, 0), CRACK), (oval(361, 434, 6.5, 6.5, 0), STONEDK), (oval(446, 286, 4, 8, 0), STONEDK)]), d=170, lift=0.9, fine=8)
        V.marks(n + "b", bone, ps, [(line(*[(2 * x - a_, b_) for a_, b_ in P], w=1.9), CRACK) for P in C[:2]], d=0, lift=0.9, fine=8, out=-V.N)
    V.lump("nose", "head", 221, 256, 96, (24, 22.5, 22), NOSE, 0, sub=4, surface="shell"); V.lump("noses", "head", 215, 246, 114, (6, 4.5, 3), NOSELT, 0, sub=2, surface="shell")
    M = lambda n, L, l=0.9: V.marks(n, "head", face, L, d=170, lift=l, fine=6); M("beard", [(sharp([(226, 280), (243, 282), (268, 296), (239, 312), (220, 292)]), BEARD)], 3.0); M("smile", [(line((232, 272), (252, 271), (266, 266), (277, 259), w=1.8), "#4A3018")]); M("brow", [(line((214, 228), (238, 228), (260, 228), w=1.8), "#4A3018"), (line((206, 236), (240, 236), (274, 236), w=1.6), "#4A3018")])
    b.build(voxel=0.0098, smooth=4, band=0.0045, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((258, 245, 0.30), (211, 243, -0.80))), (18 * q, 10.5 * q), [(-1.0, 0.72), (0.0, 0.76), (1.0, 0.72), (0.86, -0.25), (0.40, -0.95), (-0.40, -0.95), (-0.86, -0.25)], [(None, INK, None), (so.oval(0.66, 0.86, (0, 0.30)), WHITE, None), (so.oval(0.40, 0.56, (0, 0.44)), INK, None), (so.oval(0.14, 0.18, (0, 0.46)), WHITE, None)], INK, brow=(0.05, 0.6), rim=1.04, line=0.42, fine=0.0095, base=0.0020)
    k.export(out)


if __name__ == "__main__":
    conkeldurr(*args())
