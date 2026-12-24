# Armarouge sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/armarouge.py -- <the export's Armarouge.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a gunner in gold. Two
# shoulders as big as its chest, each a cannon with a mouth above and a cuff below, on a body that is hardly there; legs planted
# wide and widening to the ground like bells, black to red. A black mask in a dark red hood with yellow slits in it, one bright
# eye looking out at the side, and over it a flame that blows away like a feather in a hat.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, so, ball, Z, Head, oval, Easel = tk.hy, tk.lx, tk.so, tk.ball, tk.Z, tk.Head, tk.oval, tk.Easel
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
cv = sibling("corviknight"); bell = cv.bell; mix = sibling("ceruledge").mix
GOLD, GOLDDK, GOLDLT, BLACK, SOOT, WINE, WINEDK, RED, REDDK, ORANGE, MAGENTA, WHITE, INK = "#F4DE1C", "#CDB010", "#FFF05A", "#2A2827", "#191817", "#7E2024", "#5C1518", "#EE1C14", "#B81410", "#FBB026", "#FA3C96", "#F8F4F0", "#0E0B0A"
q = 0.00214
cv.EDGE = GOLDLT          # the hem that bell lights is gold here


def stump(L, V, seg=26):
    """A tube along (X, Y, depth, half width in pixels) cut off flat by the ground."""
    W, F = tube([V.at(*p[:3]) for p in L], np.array([p[3] for p in L]) * V.q, seg=seg, per=7); W = np.array(W, float); W[:, 2] = np.maximum(W[:, 2], 0.0); return W, F


def muzzle(b, n, bone, c, axis, r, h, wall, colour=GOLD, dark=GOLDDK, seg=28, flare=1.0):
    """A ring of plate, open at the far end: c the middle of its near end, h how long."""
    a = unit(*axis); x = unit(*np.cross(a, (0.31, 0.2, 0.93))); y = np.cross(a, x); T = np.linspace(0, 2 * math.pi, seg, endpoint=False); R = [(r * 0.97, 0), (r * flare, h * 0.15), (r * flare, h * 0.92), (r * flare - wall * 0.3, h), (r * flare - wall * 0.8, h), (r * flare - wall, h * 0.9), (r * 0.8, h * 0.25)]
    W = [c + (x * math.cos(t) + y * math.sin(t)) * k + a * u for k, u in R for t in T] + [c + a * h * 0.25, np.array(c)]; m = len(R); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)] + [[(m - 1) * seg + j, (m - 1) * seg + (j + 1) % seg, m * seg] for j in range(seg)] + [[(j + 1) % seg, j, m * seg + 1] for j in range(seg)]
    C = np.array([srgb(colour) if i < 4 else srgb(dark) if i < 6 else srgb(dark) * 0.45 for i in range(m) for _ in T] + [srgb(dark) * 0.4, srgb(dark)]); b.add(n, outward((np.array(W), F)), None, bone, tint=C, fuse=False, surface="metal")


def add_body(b, V, B):
    V.flesh("trunk", "body", [(269, 158, 0, 27), (270, 180, 0, 33), (272, 202, 0, 33), (273, 222, 0, 27), (273, 238, 0, 25), (273, 256, 0, 27)], GOLD, seg=36, fuse=False); V.flesh("neck", "head", [(270, 140, 0, 13), (270, 164, 0, 15)], SOOT)
    bell(b, V, B, "collar", "body", [(270, 182, 0, 32), (269, 168, 0, 38), (268, 156, 0, 45), (267, 140, 0, 49)], [(40, 0.12, 40), (-40, 0.12, 40)], GOLD, GOLDDK, seg=36, rows=7)
    bell(b, V, B, "skirt", "body", [(273, 236, 0, 25), (272, 256, 0, 35), (270, 282, 0, 44), (268, 318, 0, 54)], [(0, 0.20, 26), (52, 0.16, 24), (-58, 0.16, 26), (112, 0.12, 30), (-112, 0.12, 30), (180, 0.16, 36)], GOLD, GOLDDK, seg=48, rows=8)
    for i, L in enumerate(([(254, 244, 6, 9), (230, 262, 6, 14), (203, 293, 0, 0.9)], [(292, 244, 0, 8), (306, 260, -4, 12), (321, 286, -8, 0.9)])):
        V.leaf(f"flap{i}", "body", L, GOLD, 0.35)


def add_guns(b, V):
    for t, bone, c, r, up, dn in (("L", "armL", (165, 162, 10), (63, 50, 52), ((186, 128, 6), (0.42, 0.9, -0.1), 31, 38), ((148, 196, 16), (-0.30, -0.95, 0.12), 36, 34)), ("R", "armR", (362, 180, -6), (49, 48, 48), ((366, 148, -10), (0.16, 0.97, -0.15), 25, 42), ((363, 214, -4), (0.10, -0.98, 0.1), 26, 32))):
        V.lump("gun" + t, bone, *c, r, GOLD, 14 if t == "L" else -6, sub=4); V.lump("gunb" + t, bone, c[0] + (8 if t == "L" else -4), c[1] + 12, c[2] + 14, (r[0] * 0.66, r[1] * 0.60, r[2] * 0.86), GOLD, 14, sub=3)
        muzzle(b, "mouth" + t, bone, V.at(*up[0]), V.way(*up[1]), up[2] * q, up[3] * q, 7 * q); muzzle(b, "cuff" + t, bone, V.at(*dn[0]), V.way(*dn[1]), dn[2] * q, dn[3] * q, 6 * q, flare=1.02)
    V.leaf("wedge", "armR", [(330, 176, 4, 14), (322, 154, 4, 10), (315, 134, 2, 1.0)], GOLD, 0.5)


def add_limbs(b, V):
    V.flesh("armL", "armL", [(238, 182, -4, 14), (214, 192, 2, 14), (190, 206, 10, 16), (172, 226, 16, 20), (156, 248, 22, 24), (146, 264, 26, 24)], BLACK); V.lump("handL", "armL", 135, 276, 30, (28, 22, 24), RED, 8, sub=4, fuse=True); V.flesh("thumbL", "armL", [(158, 258, 36, 11), (158, 272, 42, 13), (150, 284, 44, 9)], RED)
    V.flesh("armR", "armR", [(300, 180, -4, 13), (316, 202, 0, 15), (334, 226, 4, 18), (344, 248, 8, 21), (346, 268, 10, 21)], BLACK); V.lump("handR", "armR", 339, 287, 14, (21, 25, 20), RED, 14, sub=4, fuse=True); V.flesh("thumbR", "armR", [(350, 274, 28, 9), (348, 286, 34, 9), (342, 300, 32, 6)], RED)
    b.add("legL", stump([(250, 262, 0, 19), (240, 292, 2, 20), (228, 322, 6, 20), (212, 352, 10, 21), (200, 386, 14, 25), (190, 426, 18, 28), (183, 468, 20, 31), (180, 508, 20, 32)], V), BLACK, "legL"); b.add("legR", stump([(294, 268, 0, 18), (301, 300, 0, 18), (304, 336, 0, 19), (306, 368, 0, 20), (306, 400, 0, 24), (311, 440, 0, 27), (317, 480, 0, 31), (319, 512, 0, 32)], V), BLACK, "legR")
    y = lambda L: (lambda P: smoothstep(-1.4, 1.4, V.pic(P)[1] - np.interp(V.pic(P)[0], [p[0] for p in L], [p[1] for p in L])))
    b.paint(y([(200, 328), (222, 322), (240, 318), (248, 330)]), WINE, on=["legL"]); b.paint(y([(286, 339), (312, 326), (324, 330)]), WINE, on=["legR"]); b.paint(y([(182, 380), (190, 372), (218, 361), (228, 378)]), RED, on=["legL"]); b.paint(y([(284, 392), (300, 383), (322, 373), (330, 378)]), RED, on=["legR"])
    b.paint(y([(120, 222), (150, 216), (176, 222), (190, 214)]), WINE, on=["armL"]); b.paint(lambda P: 1 - y([(105, 270), (138, 264), (158, 247), (172, 252)])(P), WINE, on=["handL"]); b.paint(y([(105, 270), (138, 264), (158, 247), (172, 252)]), RED, on=["armL"]); b.paint(y([(318, 242), (366, 240)]), WINE, on=["armR"]); b.paint(lambda P: 1 - y([(316, 270), (338, 280), (352, 272), (368, 280)])(P), WINE, on=["handR"]); b.paint(y([(316, 270), (338, 280), (352, 272), (368, 280)]), RED, on=["armR"])
    b.paint(lambda P: 0.5 * smoothstep(6 * q, -26 * q, P @ V.N), INK, on=["leg", "arm", "hand"])


def add_head(b, V):
    V.lump("skull", "head", 269, 108, 0, (41, 43, 40), WINE, 0, sub=4, fuse=True); V.lump("mask", "head", 275, 122, 10, (34, 33, 33), BLACK, 0, sub=4, fuse=True)
    FACE = [(237, 108), (246, 90), (258, 82), (274, 78), (293, 77), (308, 92), (314, 112), (306, 136), (290, 148), (274, 157), (256, 148), (246, 130)]; near = lambda P: (P @ V.N > 2 * q); b.paint(lambda P: lx.poly_mask(*V.pic(P), FACE, edge=1.8) * near(P), BLACK, on=["skull"]); b.paint(lambda P: 1 - lx.poly_mask(*V.pic(P), FACE, edge=1.8) * near(P), WINE, on=["mask"])


def add_face(b, V, tree):
    M = lambda n, L, l=1.4, f=4.0: V.marks(n, "head", tree, L, d=100, lift=l, fine=f)
    for i, (x, y, a, h, t) in enumerate(((278, 110, 3.6, 7.6, -34), (301, 116, 3.4, 6.4, 30), (287, 137, 3.2, 6.4, 24))):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); D = lambda k: [(x + u * k * c - v * k * s, y + u * k * s + v * k * c) for u, v in ((0, -h), (a, 0), (0, h), (-a, 0))]; M(f"slitb{i}", [(D(1.7), INK)], 1.2); M(f"slit{i}", [(D(1.0), GOLD)], 2.4, 3)
    M("spark", [([(255, 126), (253, 118), (257, 112), (252, 106), (257, 101), (259, 108), (261, 115), (258, 120), (260, 127)], GOLD)], 2.0, 3)
    V.leaf("brow", "head", [(250, 76, 24, 7), (255, 88, 34, 6.5), (263, 101, 40, 0.8)], RED, 0.6); V.leaf("ear", "head", [(306, 108, 6, 6), (312, 104, 4, 5), (316, 99, 2, 0.8)], RED, 0.6); V.roll("strap", "head", [(228, 112, 4, 6), (240, 134, 20, 7), (257, 151, 26, 6.5), (276, 163, 24, 1.0)], RED, seg=12); V.roll("strapb", "head", [(228, 112, 4, 6), (238, 130, -22, 7), (262, 142, -34, 7), (296, 136, -26, 6), (312, 118, -6, 5)], RED, seg=12)
    V.roll("pinL", "head", [(232, 122, 2, 5), (220, 118, -6, 4.5), (208, 112, -14, 1)], ORANGE, seg=10); V.roll("pinR", "head", [(304, 137, 4, 4.5), (314, 131, 0, 4), (327, 123, -6, 0.8)], ORANGE, seg=10)


def add_flame(b, V):
    S = lambda n, L, c, d, th, f=6: V.sail(n, "flame", L, c, d, th, fine=f, smooth=3, glow=RED)
    MAIN = [(272, 74), (258, 66), (246, 66), (236, 72), (225, 68), (225, 58), (232, 50), (226, 40), (228, 24), (235, 12), (250, 4), (268, 4), (279, 9), (285, 0), (287, 14), (296, 22), (299, 40), (292, 54), (279, 62)]; S("fire0", MAIN, lambda X, Y: mix(RED, MAGENTA, (262 - X) / 34 * smoothstep(64, 44, Y)), -6, 11)
    S("fire1", [(258, 74), (240, 62), (238, 47), (224, 50), (205, 56), (190, 62), (178, 64), (168, 68), (160, 77), (174, 73), (184, 74), (178, 83), (187, 80), (192, 71), (202, 67), (210, 72), (211, 83), (230, 85), (240, 80)], lambda X, Y: mix(ORANGE, GOLD, (215 - X) / 40), -10, 7); S("fire2", [(240, 34), (216, 44), (206, 50), (200, 39), (195, 50), (187, 59), (208, 57), (236, 52)], MAGENTA, -13, 6)
    V.leaf("root", "flame", [(238, 86, 8, 5), (256, 73, 6, 9), (280, 66, -4, 3)], ORANGE, 0.6, glow=ORANGE)


def armarouge(src, out):
    k = Kit(src, coat="metal"); b = lx.Beast(k); V = Easel(b, q, 262, 508); B = Head(V, V.at(270, 200, 0), 14); add_head(b, V); face = b.skin(0.0078, 3); add_body(b, V, B); add_limbs(b, V);
    V.marks("chev", "body", V.tree("trunk"), [(sharp([(243, 198), (250, 192), (262, 204), (285, 212), (299, 206), (303, 197), (303, 208), (298, 219), (285, 231), (262, 219), (254, 204)]), RED), (sharp([(249, 227), (266, 238), (265, 258), (258, 255), (259, 241), (251, 234)]), RED), (sharp([(297, 230), (294, 238), (296, 252), (292, 247), (290, 238)]), RED)], d=100, lift=1.8, fine=6)
    add_guns(b, V); add_face(b, V, face); add_flame(b, V); b.build(voxel=0.0088, smooth=3, band=0.003, wband=0.035)
    hy.gaze(b, face, eyes_at(V, face, ((298, 131, 0.95), (256, 136, -0.35))), (9.5 * q, 8.5 * q), [(-1.0, -0.5), (-0.5, 0.35), (0.3, 0.8), (1.0, 0.8), (1.0, -0.2), (0.6, -0.9), (-0.4, -0.95)], [(None, WHITE, None), (so.oval(0.55, 0.8, (-0.05, 0.05)), RED, RED), (so.oval(0.2, 0.42, (-0.05, 0.3)), GOLDLT, None)], INK, brow=(0.1, 0.4), rim=1.2, line=0.5, fine=0.0068, base=0.0034, shut=GOLD)
    k.export(out)


if __name__ == "__main__":
    armarouge(*args())
