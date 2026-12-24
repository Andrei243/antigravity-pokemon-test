# Frogadier sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/frogadier.py -- <the export's Frogadier.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a frog that has not decided to
# move yet. A long flat blue head with a crest swept back, one great lidded eye half shut; a scarf of foam, each bubble a ball, that
# trails away behind; arms and folded legs as thin as pipes, one hand planted and one flung out, all with round white or blue tips.
#
# pressed(lo, hi, f) serves others too: an easel that draws in what stands out past lo and hi, for a picture too wide for the board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
DARK, DARKDK, DARKLT, LIGHT, LIGHTDK, LIGHTLT, FOAM, FOAMDK, WHITE, YELLOW, LID, INK = "#2350A2", "#142F68", "#4A7CCE", "#38A6DC", "#1C6E9E", "#7CD0F4", "#F6F4E8", "#D6D2BE", "#F8F8F4", "#F6E468", "#4CC4EE", "#121420"
q = 0.00098


def pressed(lo, hi, f):
    class Pressed(Low):
        def at(V, X, Y, d=0.0):
            return Low.at(V, lo + (X - lo) * f if X < lo else hi + (X - hi) * f if X > hi else X, Y, d)

        def pic(V, P):
            X, Y = Low.pic(V, P); return np.where(X < lo, lo + (X - lo) / f, np.where(X > hi, hi + (X - hi) / f, X)), Y
    return Pressed


def frogadier(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = pressed(120, 270, 0.76)(b, q, 215, 492, slope=-0.22)
    V.lump("skull", "head", 160, 212, 2, (60, 54, 56), DARK, 0, sub=5, fuse=True); V.flesh("snout", "head", [(132, 236, 8, 40), (100, 238, 14, 28), (70, 239, 18, 15), (49, 239, 20, 4)], DARK, seg=26); V.lump("bulge", "head", 153, 208, 36, (35, 43, 26), DARK, 0, sub=4, fuse=True); V.lump("bulgel", "head", 120, 200, -38, (33, 41, 26), DARK, 0, sub=4, fuse=True); V.flesh("crest", "head", [(176, 184, 0, 28), (214, 171, 0, 14), (254, 166, 0, 1.2)], DARK, seg=18); V.flesh("crest2", "head", [(130, 178, -22, 24), (156, 160, -28, 9), (177, 155, -32, 1.2)], DARK, seg=16); face = b.skin(0.0045, 4)
    V.flesh("trunk", "body", [(214, 286, 0, 36), (232, 322, 0, 41), (252, 356, 0, 38), (262, 376, 0, 28)], LIGHT, seg=26)
    V.flesh("armL", "armL", [(206, 304, 8, 13), (180, 330, 14, 10), (160, 372, 18, 9), (150, 416, 20, 9), (145, 456, 22, 10)], LIGHT, seg=16); V.flesh("armR", "armR", [(236, 276, 20, 13), (284, 272, 16, 9.5), (336, 275, 14, 10), (376, 297, 18, 9), (412, 320, 22, 9)], LIGHT, seg=16)
    V.flesh("handL", "armL", [(146, 456, 22, 12), (132, 472, 26, 14), (112, 480, 30, 10)], DARK, seg=16); V.flesh("handR", "armR", [(408, 318, 22, 11), (422, 332, 26, 14), (430, 342, 28, 10)], DARK, seg=16)
    for n, bone, root, T in (("L", "armL", (124, 476, 28), ((55, 468, 34), (74, 485, 42), (126, 492, 44))), ("R", "armR", (424, 334, 26), ((464, 346, 24), (426, 351, 40), (402, 382, 32)))):
        for i, (x, y, d) in enumerate(T):
            r = np.array(root, float); t = np.array((x, y, d), float); V.flesh(f"digit{n}{i}", bone, [(*r, 9), (*(r * 0.5 + t * 0.5), 7), (*(r * 0.12 + t * 0.88), 6)], DARK, seg=12); u = t - r; V.lump(f"tip{n}{i}", bone, x, y, d, (16, 8.5, 11) if abs(u[0]) > abs(u[1]) * 0.8 else (9, 17, 9), WHITE, 0 if n == "L" else (12 if i == 0 else -28 if i == 1 else 12), sub=3, surface="shell")
    V.flesh("thighR", "legR", [(266, 374, 10, 25), (284, 362, 22, 27), (302, 352, 28, 22)], LIGHT, seg=22); V.flesh("shinR", "legR", [(302, 358, 28, 19), (312, 396, 28, 13), (318, 440, 28, 10.5), (318, 474, 28, 13)], LIGHT, seg=18); V.flesh("thighL", "legL", [(246, 372, -10, 27), (214, 364, -30, 25), (188, 366, -42, 19)], LIGHT, seg=22); V.flesh("shinL", "legL", [(190, 370, -42, 16), (208, 404, -40, 12), (224, 440, -38, 10.5), (222, 468, -36, 12)], LIGHT, seg=18)
    for n, bone, root, T in (("R", "legR", (318, 478, 28), ((284, 487, 48), (330, 490, 62), (366, 486, 30))), ("L", "legL", (220, 472, -36), ((150, 480, -26), (184, 486, -12), (240, 482, -20)))):
        for i, (x, y, d) in enumerate(T):
            r = np.array(root, float); t = np.array((x, y, d), float); V.flesh(f"web{n}{i}", bone, [(*r, 11), (*(r * 0.5 + t * 0.5), 8.5), (*(r * 0.15 + t * 0.85), 7)], LIGHT, seg=12); V.lump(f"toe{n}{i}", bone, x, y, d, (20, 8.5, 13), DARK, 0, sub=3)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); low = lambda P: smoothstep(-1.8, 1.8, Y(P) - np.interp(X(P), [40, 49, 75, 120, 165, 190, 200, 216, 240], [232, 239, 245, 256, 264, 256, 254, 268, 276]))
    b.paint(lambda P: 0.45 * smoothstep(0, -56, D(P)), DARKDK, on=["skull", "bulge", "crest"]); b.paint(sun((166, 176), (22, 10), 0.6), DARKLT, on=["skull", "bulge", "crest"]); b.paint(sun((98, 226), (18, 8), 0.5), DARKLT, on=["snout"]); b.paint(low, LIGHT, on=["skull", "snout"]); b.paint(lambda P: 0.5 * low(P) * smoothstep(262, 284, Y(P)), LIGHTDK, on=["skull", "snout"]); b.paint(lambda P: 0.5 * smoothstep(0, -34, D(P)), LIGHTDK, on=["trunk", "thigh", "shin"]); b.paint(lambda P: 0.5 * smoothstep(370, 400, Y(P)), LIGHTDK, on=["trunk"]); b.paint(sun((290, 348), (10, 10), 0.7), LIGHTLT, on=["thighR"]); b.paint(lambda P: lx.poly_mask(X(P), Y(P), [(238, 282), (264, 280), (290, 320), (296, 360), (276, 346), (256, 326)], edge=2.0), DARK, on=["trunk"])
    for i, (x, y, d, r) in enumerate(((251, 230, 0, 29), (242, 258, 32, 28), (212, 286, 42, 31), (172, 300, 46, 29), (142, 288, 24, 25), (190, 282, 30, 28), (292, 247, -22, 28), (326, 266, -34, 22), (366, 268, -42, 19), (402, 262, -48, 16), (206, 232, -40, 27), (172, 254, -46, 26), (148, 274, -20, 24), (232, 244, -34, 27))):
        V.lump(f"foam{i}", "body", x, y, d, (r, r, r), FOAM if i % 3 else "#EDEAD8", 0, sub=4 if r > 24 else 3)
    V.lump("spotR", "head", 77, 228, 29, (12, 7, 5), WHITE, -10, sub=3, surface="skin"); V.lump("spotL", "head", 60, 224, 6, (9, 6.5, 6), WHITE, -10, sub=3, surface="skin")
    M = lambda n, L, l=0.9: V.marks(n, "head", face, L, d=130, lift=l, fine=5); M("lip", [(line((52, 240), (75, 245), (120, 256), (165, 264), (188, 256), w=1.3), DARKDK)])
    b.build(voxel=0.0056, smooth=4, band=0.003, wband=0.028)
    lid = [(-1.2, 0.18), (0, 0.22), (1.2, 0.18), (1.2, 1.2), (-1.2, 1.2)]; bar = [(-1.2, 0.06), (0, 0.10), (1.2, 0.06), (1.2, 0.24), (0, 0.28), (-1.2, 0.24)]
    hy.gaze(b, face, eyes_at(V, face, ((151, 212, 0.05),)) + [across(V, face, 130, 202, tip=0.9, turn=-0.4)], (26 * q, 34.5 * q), so.oval(1.0, 1.0), [(None, YELLOW, None), (so.oval(0.34, 0.60, (0.30, -0.18)), INK, None), (so.oval(0.09, 0.22, (0.30, -0.10)), "#FFFFFF", None), (lid, LID, None), (bar, DARKDK, None)], INK, brow=(0.05, 0.4), rim=1.06, line=0.22, fine=0.0088, base=0.0012)
    k.export(out)


if __name__ == "__main__":
    frogadier(*args())
