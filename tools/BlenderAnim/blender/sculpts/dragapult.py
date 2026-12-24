# Dragapult sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dragapult.py -- <the export's Dragapult.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a stealth
# bomber of a ghost. The head is an arrowhead as wide as the beast is long, dark above and rose beneath the swept wings, with
# yellow slits for eyes under heavy brows; on each wing stand two launching tubes, black inside, with a fin behind each,
# and out of them a Dreepy looks from either side. A small clawed body under it in a cream vest with rose chevrons; then
# sea green hips, webbed feet, and one great curl of a tail that thins away to nothing.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, hull, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, lock, so, ball, Z, Head, laid, Flank, line, oval, Easel = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.laid, tk.Flank, tk.line, tk.oval, tk.Easel
lit = sibling("regirock").lit; sharp = sibling("scorbunny").sharp
NAVY, NAVYDK, NAVYLT, ROSE, ROSEDK, ROSELT, CREAM, SEA, SEADK, SEALT, GHOST, MINT, MOSS, MOSSDK, YELLOW, RED, INK = "#3A5268", "#25364A", "#4E6A82", "#F0607C", "#C43E5C", "#FA8298", "#F6EBA8", "#4FC6C8", "#319094", "#7CE6E4", "#E2F6F4", "#A6E8C4", "#4F8272", "#355C52", "#F6EC2C", "#B01E3C", "#0F1218"
q = 0.00162


def add_body(b, V):
    V.flesh("trunk", "body", [(306, 132, -10, 33), (316, 160, -6, 39), (326, 190, -2, 40), (336, 216, 2, 42), (342, 238, 4, 48)], NAVY, seg=26); V.flesh("nape", "body", [(330, 150, -22, 26), (360, 184, -20, 28), (382, 214, -14, 22)], NAVY)
    V.flesh("hips", "body", [(330, 244, 6, 44), (344, 266, 8, 56), (362, 282, 6, 53), (350, 306, 4, 44)], SEA, seg=28); V.lump("rump", "body", 376, 282, -4, (40, 42, 44), SEA, fuse=True, sub=4)
    V.flesh("tail", "tail", [(344, 292, 4, 46), (344, 330, 4, 42), (328, 374, 4, 41), (292, 414, 4, 41), (240, 442, 4, 39), (176, 460, 4, 36.5), (112, 446, 4, 34), (62, 406, 4, 30.5), (37, 352, 4, 26.5), (48, 304, 4, 21), (84, 268, 4, 16.5), (118, 242, 4, 13), (130, 214, 4, 10.5), (120, 190, 4, 8), (118, 174, 4, 1.5)], SEA, seg=26, per=8)
    C = spline([V.at(*p) for p in ((342, 300, 4), (344, 330, 4), (328, 374, 4), (292, 414, 4), (240, 442, 4), (176, 460, 4), (112, 446, 4), (62, 406, 4), (37, 352, 4), (48, 304, 4), (84, 268, 4), (118, 242, 4), (130, 214, 4), (120, 190, 4), (118, 174, 4))], n=90)
    def fade(P):
        a = np.concatenate([np.argmin(((P[i:i + 4000, None] - C[None]) ** 2).sum(2), 1) for i in range(0, len(P), 4000)]) / 89; return smoothstep(0.5, 0.86, a)
    line_ = lambda P: (lambda p: p[1] - np.interp(p[0], [270, 290, 325, 345, 362, 385, 405], [238, 233, 234, 224, 210, 214, 224]))(V.pic(P)); b.paint(lambda P: smoothstep(-1.5, 1.5, line_(P)), SEA, on=["trunk", "nape"]); b.paint(lambda P: smoothstep(1.5, -1.5, line_(P)) * (V.pic(P)[0] < 398), NAVY, on=["hips", "rump"])
    b.paint(lambda P: 0.7 * smoothstep(6 * q, -34 * q, P @ V.N - V.K(V.pic(P)[0]) * q), SEADK, on=["hips", "rump", "tail"]); b.paint(fade, GHOST, on=["tail"]); b.paint(lambda P: 0.6 * smoothstep(-6 * q, -34 * q, P @ V.N - V.K(V.pic(P)[0]) * q), NAVYDK, on=["trunk", "nape"])


def paw(V, n, bone, root, tips, colour, w, d, seg=12):
    for i, (x, y, e) in enumerate(tips):
        V.roll(f"{n}{i}", bone, [(*root, d, w), ((root[0] + x) / 2, (root[1] + y) / 2, d + e * 0.6, w * 0.6), (x, y, d + e, 0.9)], colour, seg=seg, surface="skin")


def add_limbs(b, V):
    V.flesh("legL", "legL", [(300, 272, 6, 27), (276, 276, 2, 21), (260, 286, 0, 14), (250, 300, 2, 11.5), (246, 308, 4, 11)], SEA); paw(V, "toeL", "legL", (245, 304), ((240, 258, 4), (229, 272, 6), (219, 275, 8), (214, 288, 10)), SEA, 9, 6)
    V.flesh("legR", "legR", [(376, 268, 40, 24), (394, 262, 52, 17), (402, 252, 58, 12)], SEA); paw(V, "toeR", "legR", (401, 248), ((374, 201, 2), (393, 208, 6), (406, 208, 6), (418, 222, 2)), SEA, 10, 60)
    V.flesh("armL", "armL", [(290, 182, 16, 11), (276, 200, 22, 8.5), (266, 221, 26, 7), (248, 219, 32, 6), (234, 218, 36, 6.5), (229, 230, 38, 8)], NAVY); V.flesh("armR", "armR", [(338, 162, 38, 13), (350, 178, 44, 10), (356, 192, 50, 7.5), (344, 192, 56, 7), (336, 200, 58, 8.5), (335, 208, 58, 8.5)], NAVY)
    for t, a, X, Y, d, T in (("L", "armL", 229, 232, 39, ((217, 243), (219, 257), (230, 256), (240, 243))), ("R", "armR", 335, 208, 60, ((324, 216), (330, 233), (344, 233), (353, 218)))):
        for i, (x, y) in enumerate(T):
            V.roll(f"nail{t}{i}", a, [(X + (x - X) * 0.25, Y + (y - Y) * 0.15, d, 4), ((X + x) / 2 + (x - X) * 0.12, (Y + y) / 2, d + 5, 3.4), (x, y, d + 4, 0.6)], ROSE, seg=9)


VEST = [(264, 158), (282, 148), (304, 142), (326, 150), (340, 172), (350, 192), (358, 208), (342, 226), (322, 233), (304, 233), (289, 231), (286, 210), (281, 192), (272, 174)]


def add_vest(b, V, tree):
    b.paint(lambda P: lx.poly_mask(*V.pic(P), VEST, edge=2.0) * (P @ V.N - V.K(V.pic(P)[0]) * q > 0), CREAM, on=["trunk"]); V.marks("vest", "body", tree, [(VEST, CREAM)], d=110, lift=2.4, fine=9)
    V.marks("chev", "body", tree, [(sharp([(280, 184), (286, 161), (292, 159), (321, 163), (296, 166), (290, 170)]), ROSE), (sharp([(288, 204), (298, 176), (304, 175), (335, 182), (306, 182), (300, 186)]), ROSE), (sharp([(270, 166), (272, 153), (277, 152), (296, 150), (281, 157)]), ROSE)], d=110, lift=3.8, fine=6)


def hold(b, n, P, tones, seed, bone="head", merge=3):
    W, F = hull(P, merge=merge); b.add(n, (W, F), None, bone, tint=lit(W, F, tones, seed), fuse=False, surface="shell")


def add_head(b, V):
    A = V.at; X = lambda L: [A(*p) for p in L]; DARK, PINK = (NAVYDK, NAVY, NAVYLT), (ROSEDK, ROSE, ROSELT)
    W, F = hull(X([(204, 70, -34), (300, 76, -40), (318, 110, -40), (188, 172, 104), (150, 142, 58), (162, 104, 6), (268, 154, 74), (296, 146, 40), (256, 94, 58), (178, 96, 52), (214, 90, 46), (196, 154, 40), (290, 156, -10), (180, 140, -20), (226, 158, 88)]), merge=2); b.add("crown", (W, F), NAVY, "head")
    V.flesh("browR", "head", [(262, 92, 50, 8), (244, 112, 72, 13), (222, 136, 84, 9), (208, 150, 88, 3)], NAVY); V.flesh("browL", "head", [(186, 88, 34, 7), (180, 110, 58, 11), (182, 132, 76, 8), (186, 148, 88, 3)], NAVY)
    # the wings: a rose plate below, a dark one laid over its back
    R, L = [(270, 154, 58), (262, 150, 30), (300, 92, 20), (330, 134, 56), (430, 106, 50), (503, 75, 40), (400, 78, 18), (340, 100, 60)], [(162, 150, 40), (158, 98, -4), (112, 108, 34), (57, 46, -40), (110, 62, -34), (136, 88, 30)]
    hold(b, "wingR", X(R), PINK, 1); hold(b, "wingRb", X([(300, 86, -6), (340, 76, -8), (420, 72, 0), (500, 73, 34), (420, 98, 24), (330, 118, 14), (296, 120, 0)]), DARK, 2); hold(b, "wingL", X(L), PINK, 3); hold(b, "wingLb", X([(166, 128, -8), (176, 84, -24), (120, 56, -46), (60, 45, -44), (108, 92, -10)]), DARK, 4)
    # the tubes: a rose mouth with a black hole in it, narrowing back into a dark fin
    T = (("R0", (312, 49, 58), (345, 118, 78), (282, 118, 80), (320, 17, -14), ((308, 73), (333, 105), (292, 111))), ("R1", (359, 55, 46), (397, 99, 62), (343, 120, 66), (352, 37, -14), ((364, 74), (384, 94), (354, 100))), ("L0", (151, 48, 22), (172, 104, 44), (126, 112, 46), (232, 14, -40), ((149, 66), (153, 91), (138, 95))), ("L1", (121, 54, 2), (138, 92, 26), (108, 100, 28), (190, 30, -56), ((122, 68), (124, 82), (115, 79))))
    for n, t, r, l, f, h in T:
        c = (np.array(t, float) + r + l) / 3; back = c + (0, -6, -46); hold(b, "tube" + n, X([t, r, l, tuple(c * 0.35 + np.array(t) * 0.65 + (4, 2, -34)), tuple(back + (14, 14, 0)), tuple(back + (-14, 14, 0))]), PINK, 5); g = np.array(t, float)
        W = 26 if n[0] == "R" else 22; hold(b, "finn" + n, X([tuple(f), tuple(g + (W * 0.75, 24, -14)), tuple(g + (-W * 0.6, 24, -14)), tuple(g + (2, 6, -10)), tuple(g + (W * 0.5, 40, -44)), tuple(g + (-W * 0.4, 40, -44))]), DARK, 6)
        tr = V.tree("tube" + n); V.marks("hole" + n, "head", tr, [(sharp(list(h)), INK)], d=130, lift=1.4, fine=8)
    dreepy(b, V, "R", (311, 96, 78), (312, 124, 98), (313, 134, 100), 1.0, 0.0); dreepy(b, V, "L", (148, 90, 48), (138, 100, 62), (128, 106, 66), 0.86, -0.72)


def dreepy(b, V, t, a, m, c, k, turn):
    """A Dreepy looking out of its tube: a pale neck, a flat head like a leaf, two round eyes."""
    V.roll("neck" + t, "head", [(*a, 8.5 * k), ((a[0] + m[0]) / 2, (a[1] + m[1]) / 2 - 2, (a[2] + m[2]) / 2 + 5, 8.8 * k), (*m, 8 * k)], MINT, seg=14)
    f = V.way(math.sin(turn), -0.5, math.cos(turn)); s = unit(*np.cross(Z, f)); u = np.cross(f, s); C = V.at(*c); P = lambda x, y, z: C + (s * x + f * y + u * z) * k * q
    hold(b, "leaf" + t, [P(*p) for p in ((-33, -4, 6), (33, -4, 6), (-22, 4, 14), (22, 4, 14), (-24, 14, -4), (24, 14, -4), (0, 34, -4), (-6, 30, 0), (6, 30, 0), (0, 12, 13), (0, 16, -10), (-10, -8, 8), (10, -8, 8), (-15, 14, 9), (15, 14, 9))], (MOSSDK, MOSS, "#6A9E8C"), 8)
    for e in (1, -1):
        d = unit(*(f * 0.55 + u * 0.75 + s * e * 0.35)); p = P(e * 10.5, 17.5, 6.5); b.add(f"orb{t}{e}", outward(ball(p, np.array((5.2, 2.6, 6.2)) * k * q, unit(*np.cross(Z, d)), u, sub=3)), "#F4EE8A", "head", fuse=False, surface="skin"); b.add(f"orbp{t}{e}", outward(ball(p + d * 2.3 * k * q, np.array((1.3, 1.0, 2.4)) * k * q, unit(*np.cross(Z, d)), u, sub=2)), INK, "head", fuse=False, surface="skin")


def dragapult(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Easel(b, q, 286, 556, slope=0.22); add_head(b, V); face = b.skin(0.0076); add_body(b, V); add_limbs(b, V); tree = V.tree("trunk", "nape"); add_vest(b, V, tree); b.build(voxel=0.0086, smooth=3, band=0.004, wband=0.045)
    E = sibling("scorbunny").eyes_at(V, face, ((232, 146, 0.0), (171, 147, -0.5)))
    hy.gaze(b, face, [(p + V.N * 0.0, n) for p, n in E], (20 * q, 10 * q), [(-1.0, -0.72), (-0.3, -0.05), (0.35, 0.55), (0.85, 0.85), (1.0, 0.1), (0.4, -0.3), (-0.4, -0.7)], [(None, YELLOW, None), ([(-0.55, -0.2), (0.1, 0.42), (0.7, 0.9), (0.95, 0.75), (0.6, 0.35), (0.1, 0.05)], RED, None), (so.oval(0.07, 0.34, (0.52, 0.1)), INK, None)], INK, brow=(0.25, 0.45), rim=1.13, line=0.42, fine=0.011, base=0.003, shut="#F4E85A")
    k.export(out)


if __name__ == "__main__":
    dragapult(*args())
