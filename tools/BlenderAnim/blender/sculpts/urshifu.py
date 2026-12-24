# Urshifu, the Single Strike Style, sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/urshifu.py -- <the export's Urshifu.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a master of one
# blow, sunk into his stance. The knees are wide and the thighs level, one fist drawn up beside the face and the other
# held before the belt, gold knuckles out; grey fur, a black sash down the front with ragged ends, a white slash across
# the breast; black tufts stand up round the knee, and from the headband two white brows stream away like a scarf.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, loop, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, lock, so, ball, Z, Head, laid, Flank, line, oval, Easel = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.laid, tk.Flank, tk.line, tk.oval, tk.Easel
sharp = sibling("scorbunny").sharp
GREY, GREYDK, GREYLT, BLACK, SOOT, WHITE, SHADE, GOLD, GOLDDK, INK = "#686D73", "#494D53", "#7E848A", "#1E2523", "#323B38", "#F4F4F4", "#C7C8CC", "#F6DE24", "#CFB012", "#121514"
q = 0.00205


def add_body(b, V):
    V.flesh("trunk", "body", [(250, 356, -6, 44), (246, 326, -2, 44), (242, 294, 0, 50), (240, 260, 0, 60), (240, 230, 0, 62), (238, 206, 0, 48), (232, 188, 4, 34)], GREY, seg=30); V.lump("pecR", "body", 264, 236, 34, (32, 28, 26), GREY, fuse=True); V.lump("pecL", "body", 206, 232, 32, (31, 28, 26), GREY, fuse=True); V.lump("trap", "body", 262, 198, -10, (36, 24, 34), GREY, 24, fuse=True)
    V.flesh("legL", "legL", [(232, 362, 8, 45), (206, 368, 34, 46), (176, 374, 54, 42), (160, 396, 60, 33), (157, 424, 58, 27), (158, 452, 54, 23), (160, 476, 52, 23)], GREY, seg=24); V.flesh("legR", "legR", [(276, 366, 0, 48), (306, 372, 14, 51), (334, 380, 20, 44), (348, 402, 18, 33), (353, 428, 14, 25), (357, 454, 12, 21), (359, 476, 12, 21)], GREY, seg=24)
    V.flesh("armL", "armL", [(192, 228, 6, 38), (166, 246, 14, 32), (138, 256, 22, 28), (120, 240, 30, 29), (120, 212, 38, 28), (130, 186, 44, 24), (144, 174, 50, 21)], GREY, seg=24); V.flesh("armR", "armR", [(290, 220, 2, 38), (318, 246, 14, 35), (337, 276, 26, 29), (326, 292, 42, 25), (306, 288, 60, 22), (290, 276, 72, 18)], GREY, seg=24)
    b.paint(lambda P: 0.6 * smoothstep(-6 * q, -44 * q, P @ V.N), GREYDK, on=["trunk", "trap", "leg"]); b.paint(lambda P: 0.45 * smoothstep(388, 418, V.pic(P)[1]) * (V.pic(P)[0] > 195) * (V.pic(P)[1] < 425), GREYDK, on=["leg"]); b.paint(lambda P: 0.55 * np.exp(-(((np.stack(V.pic(P), 1) - (322, 352)) / (30, 16)) ** 2).sum(1)) * (P @ V.N > 0), GREYLT, on=["legR"])
    # the feet: black wraps, white knuckles, gold claws
    for t, X, Y, d, k in (("L", 160, 484, 54, 1.0), ("R", 358, 482, 14, 1.0)):
        V.lump("wrap" + t, "leg" + t, X, Y - 4, d, (25, 15, 30), BLACK, sub=4); a = -0.55 if t == "L" else 0.95; f = V.way(math.sin(a), 0, math.cos(a)); s = np.cross(Z, f); c = V.at(X, Y, d)
        for i in (-1, 0, 1):
            o = c + s * i * 15 * q; lo = lambda u, h: o + f * (u - 3 * abs(i)) * q + Z * h * q; b.add(f"knob{t}{i}", outward(ball(lo(30, 7), np.array((9, 11, 8)) * q, s, Z, sub=3)), WHITE, "leg" + t, fuse=False, surface="fur"); b.add(f"claw{t}{i}", outward(tube([lo(28, -5), lo(42, -4), lo(54, -9), lo(66, -13.5)], np.array([9, 9.5, 7, 1.2]) * q, seg=12, per=4)), GOLD, "leg" + t, fuse=False, surface="shell")
    b.paint(lambda P: smoothstep(-3, 3, V.pic(P)[1] - np.interp(V.pic(P)[0], [128, 142, 150, 157, 164, 176, 184], [440, 462, 452, 412, 455, 468, 446])), BLACK, on=["legL"]); b.paint(lambda P: smoothstep(-3, 3, V.pic(P)[1] - np.interp(V.pic(P)[0], [330, 342, 356, 368, 376], [438, 460, 474, 460, 432])), BLACK, on=["legR"])


def add_fists(b, V):
    """Two fists: a white back, four gold fingers rolled up tight, the thumb across them."""
    def fist(t, c, way, up, back):
        f, u = unit(*way), None; w = np.array(up, float); w = unit(*(w - f * (w @ f))); s = np.cross(f, w); C = np.array(c); a = "arm" + t; P = lambda x, y, z: C + (s * x + f * y + w * z) * q
        b.add("palm" + t, outward(ball(P(0, -4, 0), np.array((23, 17, 18)) * q, s, w, sub=3)), WHITE, a, fuse=False, surface="fur")
        for i in range(4):
            x = -16.5 + 11 * i; b.add(f"knuck{t}{i}", outward(ball(P(x, 7, 13), np.array((6.6, 10, 7.5)) * q, s, w, sub=3)), WHITE, a, fuse=False, surface="fur"); k = 1 - 0.08 * abs(i - 1.2)
            b.add(f"finger{t}{i}", outward(tube([P(x, 14 * k, 8), P(x, 21 * k, 3), P(x, 21 * k, -6), P(x, 13 * k, -12), P(x, 5, -9)], np.array([6, 7, 7, 6.6, 5]) * q, seg=12, per=4)), GOLD, a, fuse=False, surface="shell")
        b.add("thumb" + t, outward(tube([P(back * 22, -4, -4), P(back * 21, 10, -9), P(back * 12, 21, -13), P(back * 1, 24, -13)], np.array([7.5, 8, 7.5, 4]) * q, seg=12, per=4)), GOLD, a, fuse=False, surface="shell")
    fist("L", V.at(150, 181, 58), V.way(0.75, -0.25, 0.75), V.way(0.35, 0.95, 0.0), 1); fist("R", V.at(272, 266, 82), V.way(-0.25, -0.55, 0.85), V.way(0.35, 0.8, 0.5), -1)


SASH = [(152, 212), (184, 210), (206, 218), (228, 229), (232, 233), (214, 236), (218, 252), (228, 268), (242, 284), (256, 292), (268, 282), (300, 292), (300, 322), (292, 340), (232, 340), (228, 322), (206, 316), (222, 313), (206, 296), (223, 301), (205, 279), (221, 283), (213, 264), (206, 247), (196, 232), (182, 222)]


def add_marks(b, V, tree):
    M = lambda n, L, l=1.4, f=11.0, **kw: V.marks(n, "under", tree, L, d=110, lift=l, fine=f, **kw)
    b.paint(lambda P: lx.poly_mask(*V.pic(P), SASH, edge=2.0) * (P @ V.N > 0), BLACK, on=["trunk", "pec"]); M("sash", [(SASH, BLACK)], 1.0, 18)
    M("slash", [([(160, 209), (178, 203), (200, 200), (222, 210), (250, 226), (254, 234), (240, 239), (222, 233), (232, 236), (214, 226), (190, 214)], WHITE), ([(219, 238), (244, 236), (252, 246), (246, 250), (258, 256), (262, 268), (258, 288), (244, 278), (230, 260)], WHITE), ([(276, 236), (290, 237), (291, 252), (276, 256), (264, 256), (268, 246)], WHITE), ([(266, 232), (268, 214), (264, 190), (274, 190), (290, 202), (312, 214), (330, 236), (333, 246), (316, 236), (302, 226), (288, 226)], WHITE)], 2.6, 14)
    M("mid", [([(254, 230), (262, 234), (274, 238), (266, 244), (266, 262), (258, 262), (258, 246), (242, 240), (254, 238)], BLACK), ([(280, 230), (296, 225), (312, 230), (330, 246), (304, 238), (300, 250), (292, 252), (292, 236)], BLACK), ([(252, 172), (262, 184), (268, 206), (268, 222), (258, 232), (254, 216), (258, 196)], BLACK)], 4.0, 14)
    V.marks("kite", "body", V.tree("flap0", "belt"), [(sharp([(243, 300), (254, 306), (264, 294), (276, 306), (286, 298), (270, 343)]), WHITE)], d=140, lift=1.8, fine=9)


def add_cloth(b, V):
    V.leaf("belt", "body", [(232, 330, 32, 20), (252, 318, 44, 26), (276, 316, 42, 26), (296, 330, 28, 20)], BLACK, 0.5); V.leaf("flap0", "body", [(262, 296, 48, 24), (268, 330, 56, 30), (276, 372, 62, 27), (292, 420, 62, 23), (312, 458, 58, 14), (333, 490, 52, 0.8)], BLACK, 0.3, seg=14); V.leaf("flap0b", "body", [(276, 390, 58, 20), (288, 440, 58, 16), (312, 486, 54, 0.8)], BLACK, 0.3); V.leaf("flap0c", "body", [(300, 420, 56, 15), (318, 452, 54, 9), (334, 474, 50, 0.8)], BLACK, 0.3)
    V.leaf("flap1", "body", [(232, 386, 12, 26), (222, 420, 10, 24), (236, 452, 8, 15), (262, 474, 4, 0.8)], BLACK, 0.4); V.leaf("flap1b", "body", [(240, 400, 6, 20), (248, 440, 4, 14), (285, 468, 0, 0.8)], BLACK, 0.4); V.leaf("tail", "body", [(258, 350, -40, 22), (254, 372, -60, 20), (252, 400, -66, 0.8)], GREYDK, 0.7)
    # the tufts round the knees
    c = V.at(188, 366, 48); e = unit(*(V.at(158, 382, 62) - V.at(228, 362, 10))); y = unit(*(Z - e * (Z @ e))); x = np.cross(y, e)
    for i in range(13):
        a = 2 * math.pi * i / 13 + 0.2; r = x * math.cos(a) + y * math.sin(a); up = unit(*(r * 0.5 + Z * 0.75 - e * 0.35 * 0)); h = 74 if y @ r > 0.35 else 48 if y @ r > -0.3 else 26
        lock(b, f"tuftL{i}", [c + e * 10 * q + r * 34 * q, c + e * 6 * q + r * 49 * q + up * h * 0.3 * q, c + r * 50 * q + up * h * 0.7 * q, c - e * 4 * q + r * 44 * q + up * h * 1.15 * q], np.array([17, 18, 11, 0.8]) * q, r, BLACK if i % 2 else SOOT, "legL", f=0.42, fuse=False, seg=9)
    for i, L in enumerate(([(354, 384, 12, 18), (374, 346, 8, 18), (381, 316, 4, 12), (379, 288, 0, 0.8)], [(362, 392, 24, 16), (382, 366, 22, 13), (391, 334, 16, 0.8)], [(336, 360, -8, 17), (344, 332, -14, 14), (343, 304, -18, 0.8)], [(320, 346, -16, 13), (320, 334, -22, 9), (319, 320, -26, 0.8)], [(350, 384, -14, 17), (366, 350, -26, 15), (366, 312, -32, 0.8)])):
        V.leaf(f"tuftR{i}", "legR", L, GREY if i % 2 == 0 else GREYDK, 0.45)


def add_head(b, V, H):
    r = lambda *p: np.array(p) * q; b.add("skull", H.ball(0, 0, 0, r(35, 38, 36)), GREY, "head"); b.add("cheek", H.ball(0, 6 * q, -14 * q, r(36, 32, 26)), GREY, "head"); V.flesh("neck", "head", [(236, 184, 14, 30), (240, 206, 8, 34)], GREY)
    b.add("muzzle", outward(H.ball(0, 36 * q, -14 * q, r(20, 20, 15))), GOLD, "head", fuse=False, surface="skin"); b.add("jaw", outward(H.ball(0, 32 * q, -25 * q, r(17, 17, 9))), GOLD, "head", fuse=False, surface="skin"); b.add("nose", outward(H.ball(0, 54 * q, -7 * q, r(10, 7, 6.5))), INK, "head", fuse=False, surface="shell")
    K = lambda n, L, c, f=0.55, ax=None: lock(b, n, spline([H(x * q, y * q, z * q) for x, y, z, w in L], n=8), np.maximum(spline([(i, p[3], 0) for i, p in enumerate(L)], n=8)[:, 1], 0.6) * q, H.F if ax is None else ax, c, "head", f=f, fuse=False, seg=12)
    K("crest0", [(0, -2, 28, 14), (0, -6, 48, 13), (2, -8, 76, 0.8)], GREY); K("crest1", [(10, -12, 26, 12), (12, -18, 44, 10), (14, -22, 62, 0.8)], GREY); K("crest2", [(-12, -10, 26, 12), (-16, -14, 42, 10), (-20, -16, 58, 0.8)], GREYDK)
    T = np.linspace(0, 2 * math.pi, 28, endpoint=False); b.add("band", outward(loop([H(math.sin(t) * 36.5 * q, math.cos(t) * 39 * q, (9 - 3 * math.cos(t)) * q) for t in T], 5.8 * q, seg=10, per=2)), BLACK, "head", fuse=False, surface="fur")
    for i, t in enumerate((-2.6, -1.75, -0.95, -0.36, 0.36, 0.95, 1.75, 2.6)):
        h = (30, 26, 34, 40)[min(i, 7 - i)]; o = H.way(math.sin(t), math.cos(t), 0); K(f"spike{i}", [(math.sin(t) * 36, math.cos(t) * 38, 7, 8), (math.sin(t) * 42, math.cos(t) * 44, 14 + h * 0.3, 7.5), (math.sin(t) * 45, math.cos(t) * 46, 12 + h, 0.7)], BLACK, 0.5, o)
    for s in (1, -1):
        for i, (x, z) in enumerate(((9, 0), (14, 1), (19, -1))):
            K(f"browt{s}{i}", [(s * x, 37 - abs(x) * 0.25, z, 3.4), (s * (x + 1), 40 - abs(x) * 0.28, z + 10, 3.0), (s * (x + 1), 39 - abs(x) * 0.3, z + 21 - 3 * i, 0.5)], WHITE, 0.5)
    # the brows: two long flat streamers with torn ends
    G = lambda n, L, f=0.2: V.leaf(n, "head", L, WHITE, f, surface="fur", seg=12)
    A = [(246, 156, -14, 5), (260, 142, -18, 8), (261, 116, -20, 9), (262, 92, -20, 10), (278, 74, -20, 10), (304, 62, -20, 9.5), (322, 48, -20, 12)]; B_ = [(248, 154, -26, 5), (268, 134, -34, 8), (276, 108, -38, 10), (268, 84, -40, 11), (262, 60, -40, 12), (264, 48, -40, 12)]
    for n, L, E in (("brow0", A, [(337, 14), (351, 26), (312, 32)]), ("brow1", B_, [(271, 26), (278, 38), (255, 40)])):
        P = np.array(L, float); W = spline(P[:, :3], per=4); w = spline([(i, v, 0) for i, v in enumerate(P[:, 3])], per=4)[:, 1]; lock(b, n, [V.at(*p) for p in W], w * q, V.N * 0.9 + V.E * 0.3, WHITE, "head", f=0.22, fuse=False, seg=12)
        X, Y, d, v = L[-1]; X0, Y0 = L[-2][:2]
        for i, (x, y) in enumerate(E):
            G(f"{n}tip{i}", [(X0 * 0.4 + X * 0.6, Y0 * 0.4 + Y * 0.6, d, v * 0.7), ((X + x) / 2, (Y + y) / 2, d, v * 0.62), (x, y, d, 0.6)], 0.28)
    V.leaf("knot", "head", [(240, 162, -6, 8), (256, 150, -18, 7), (276, 128, -30, 5), (278, 118, -34, 0.8)], BLACK, 0.4)


def urshifu(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Easel(b, q, 256, 494); H = Head(V, V.at(222, 164, 26), 46, 6); add_head(b, V, H); face = b.skin(0.0088); add_body(b, V); tree = b.skin(0.0112, 3); add_cloth(b, V); add_marks(b, V, tree); add_fists(b, V); b.build(voxel=0.0112, smooth=3, band=0.004, wband=0.055); E = []
    for s in (1, -1):
        d = H.way(s * 0.45, 1, 0.02); h = face.ray_cast(Vector(H(s * 15 * q, 0, -1 * q) + d * 0.25), Vector(-d)); E.append((np.array(h[0]), d))
    hy.gaze(b, face, E, (8.6 * q, 6.4 * q), [(-1.0, -0.75), (-0.4, 0.05), (0.4, 0.75), (1.0, 1.0), (0.95, 0.0), (0.4, -0.8), (-0.4, -0.95)], [(None, WHITE, None), (so.oval(0.46, 0.62, (0.0, -0.1)), INK, None), (so.oval(0.16, 0.18, (-0.14, 0.12)), "#FFFFFF", None)], INK, brow=(0.1, 0.5), rim=1.24, line=0.42, fine=0.009, base=0.003, shut="#D8DADF")
    k.export(out)


if __name__ == "__main__":
    urshifu(*args())
