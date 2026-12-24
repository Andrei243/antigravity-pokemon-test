# Manectric (No. 310) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/manectric.py -- <the export's Manectric.glb> <out.glb>
# From its two pictures: a hound that is its own lightning rod. A yellow steeple of a crest over a blue mask, a boss like
# a mace on each haunch with spikes of the same yellow, cuffs at the forefeet and a tail bent like a bolt. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, YELLOW, YELLOWLT, YELLOWDK, RED, WHITE, INK = "#4E9ED0", "#86C6EA", "#2C6C98", "#F0DC78", "#FAF0B4", "#BCA040", "#D8344A", "#FAFAF8", "#17131A"
B = L_.Short(285, 546, 0.0019, 0.76); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def spikes(b, n, root, tips, r, bone, colour):
    for i, (x, y, d) in enumerate(tips):
        R = np.array(root, float); t = np.array([x, y, d], float); v = t - R; m = R + v * 0.5; b.add(f"{n}{i}", outward(tube([at(*(R + v * 0.12)), at(*m), at(*t)], [r * Q, r * 0.62 * Q, 0.8 * Q], seg=18, per=8)), colour, bone, fuse=False, surface="fur")


def manectric(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", ell(at(214, 384, 0.0), (60 * Q, 62 * Q, 62 * Q), sub=5)); A("trunk", T([(220, 376, 0.0), (280, 366, 0.0), (340, 362, 0.0)], [56, 50, 52], 34)); A("rump", ell(at(362, 372, 0.0), (52 * Q, 52 * Q, 54 * Q), sub=5)); A("neck", T([(222, 270, 0.0), (228, 316, 0.0), (222, 352, 0.0)], [52, 48, 50], 34), "head", YELLOW)
    A("skull", ell(at(226, 246, 0.0), (62 * Q, 52 * Q, 48 * Q), sub=5), "head", YELLOW); A("snout", T([(200, 268, 0.0), (160, 282, 0.0), (120, 292, 0.0)], [44, 29, 14]), "head", YELLOW); A("steeple", T([(224, 236, 0.0), (220, 176, 0.0), (217, 120, 0.0), (215, 68, 0.0)], [66, 45, 22, 1.5], 36), "head", YELLOW)
    for i, d in enumerate((0.06, -0.06)):
        A(f"spire{i}", T([(252, 240, d), (246, 190, d * 1.02), (236, 132, d * 0.9)], [36, 24, 1.5]), "head", YELLOW)
    # legs
    for n, L, R, bn in (("foreR", [(238, 400, 0.055), (244, 446, 0.06), (236, 500, 0.06), (230, 520, 0.062)], (32, 21, 17, 17), "legR"), ("foreL", [(200, 400, -0.05), (194, 446, -0.055), (188, 490, -0.055), (184, 510, -0.055)], (30, 19, 16, 16), "legL"), ("hindR", [(368, 410, 0.05), (376, 444, 0.06), (392, 466, 0.06), (374, 506, 0.06), (366, 520, 0.062)], (42, 30, 20, 16, 16), "hindR"), ("hindL", [(330, 410, -0.06), (324, 446, -0.065), (328, 470, -0.07), (300, 504, -0.07), (290, 514, -0.07)], (38, 26, 19, 15, 15), "hindL")):
        A(n, T(L, R), bn); x, y, d = L[-1]; A("paw" + n, T([(x, y + 6, d), (x - 16, y + 12, d + 0.008), (x - 26, y + 13, d + 0.01)], [17, 16, 12]), bn)
        for i in (-1, 0, 1):
            J(f"claw{n}{i}", T([(x - 28 + i * 1, y + 12, d + 0.012 + i * 0.015), (x - 38, y + 14, d + 0.012 + i * 0.017), (x - 46, y + 21, d + 0.012 + i * 0.018)], [6.5, 5, 0.8], 12), bn, WHITE, "shell")
    for n, x, y, d, bn in (("R", 232, 500, 0.06, "legR"), ("L", 186, 490, -0.055, "legL")):
        J("cuff" + n, T([(x + 3, y - 14, d), (x, y + 8, d)], [22, 24], 22), bn, YELLOW, "fur")
        for i in range(8):
            a = i * math.pi / 4 + 0.3; p = np.array(at(x + 2, y - 4, d)); v = E * math.cos(a) + N * math.sin(a); J(f"cuff{n}{i}", tube([p + v * 14 * Q, p + v * 27 * Q + UP * 12 * Q * (1 if i % 2 else -0.8), p + v * 40 * Q + UP * 28 * Q * (1 if i % 2 else -0.7)], [12 * Q, 8 * Q, 0.8 * Q], seg=12, per=6), bn, YELLOW, "fur")
    # the bosses and their spikes, the ruff of the breast, the tail
    for s, bn in ((1, "R"), (-1, "L")):
        J("boss" + bn, ell(at(362, 392, 0.072 * s), (56 * Q, 44 * Q, 60 * Q), sub=5), "body", YELLOW, "fur"); spikes(b, "mace" + bn, (360, 388, 0.075 * s), ((330, 284, 0.10 * s), (392, 268, 0.10 * s), (440, 322, 0.09 * s), (444, 392, 0.10 * s)), 30, "body", YELLOW)
    spikes(b, "mane", (322, 340, 0.0), ((316, 262, 0.0), (284, 296, 0.0)), 26, "body", YELLOW)
    for i, (x, y, d, u, v) in enumerate(((168, 372, 0.03, -20, 22), (180, 398, 0.07, -14, 30), (206, 414, 0.10, -6, 34), (236, 404, 0.115, 4, 32), (176, 352, 0.06, -22, 18), (168, 392, -0.05, -18, 26), (208, 384, 0.115, -10, 30), (238, 372, 0.12, 6, 30))):
        J(f"ruff{i}", T([(x + 10, y - 16, d - 0.035), (x + u * 0.4, y + v * 0.35, d + 0.008), (x + u * 1.35, y + v * 1.15, d + 0.034)], [24, 14, 0.8], 14), "body", BLUE, "fur")
    Tl = lambda O: [(x, y) for x, y in O]; pad(b, B, "tail", Tl([(366, 340), (396, 312), (420, 312), (398, 222), (434, 280), (462, 334), (446, 362), (404, 384), (372, 380)]), -0.0, BLUE, "tail", thick=0.034)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(1.4, -1.4, U.apart(X(P), [(100, 300), (124, 284), (152, 274), (184, 262), (214, 246), (232, 250), (216, 264), (222, 280), (206, 306), (160, 316), (110, 314)])), BLUE, on=["skull", "snout"]); b.paint(lambda P: smoothstep(1.4, -1.4, U.apart(X(P), [(160, 300), (300, 300), (290, 330), (262, 340), (236, 366), (212, 342), (176, 334)])) * 0 + smoothstep(1.4, -1.4, X(P)[:, 1] - 340 - 24 * np.exp(-((X(P)[:, 0] - 236) / 16) ** 2)), YELLOW, on=["neck"]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - 340 - 24 * np.exp(-((X(P)[:, 0] - 236) / 16) ** 2)), BLUE, on=["neck"])
    b.paint(lambda P: 0.45 * smoothstep(0.03, -0.08, dep(P)), YELLOWDK, on=["steeple", "spire"]); b.paint(lambda P: 0.45 * smoothstep(0.0, -0.1, dep(P)), BLUEDK, on=["chest", "trunk", "rump", "fore", "hind", "paw"]); b.paint(lambda P: 0.5 * smoothstep(398, 440, X(P)[:, 1]), BLUEDK, on=["chest", "trunk"])
    for s in (1, -1):
        b.paint(lambda P, s=s: smoothstep(1.1, 0.9, np.hypot((X(P)[:, 0] - 276) / 7, (X(P)[:, 1] - 248) / 15)) * (dep(P) * s > 0), INK, on=["skull", "spire", "steeple"])
    tree = b.skin(0.0062, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(112, 302), (138, 304), (164, 300)]], 0.0, "head", 0.0026); b.add("nose", outward(ell(at(110, 290, 0.0), (9 * Q, 10 * Q, 8 * Q))), INK, "head", fuse=False, surface="skin")
    b.build(voxel=0.006, smooth=3, band=0.003, wband=0.03)
    EYE = [(-1.0, -0.4), (-0.2, 0.15), (0.6, 0.7), (1.0, 0.85), (0.8, -0.3), (0.2, -0.95), (-0.5, -0.9)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.2) / 0.5, (v + 0.25) / 0.7); c[q < 1] = srgb(RED); c[q < 0.42] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(196, 256, 0.0), N * 0.97 - E * 0.12 + UP * 0.1), (at(196, 256, 0.0), -N * 0.97 - E * 0.12 + UP * 0.1)], (0.041, 0.029), EYE, look, YELLOW, rimwide=1.12, cut=(0.18, 0.5), shut=0.95, lw=0.22); k.export(out)


if __name__ == "__main__":
    manectric(*args())
