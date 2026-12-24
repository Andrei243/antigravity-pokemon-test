# Malamar (No. 687) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/malamar.py -- <the export's Malamar.glb> <out.glb>
# From its two pictures: a squid stood on its head, and pleased with itself. Its tentacles stream up like hair in a slow wind, a pink
# beak and hooded yellow eyes under them, a violet body set with lights, and two long sashes of arms falling from pink
# sleeves to white fins. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, TEAL, VIOLET, VIOLETDK, LILAC, LILACDK, PINK, PINKDK, YEL, WHITE, WHITEDK, INK = "#7A80B8", "#A6AADA", "#4E5488", "#5EC0CC", "#6A5478", "#463650", "#C6C2DE", "#918CB4", "#D8428C", "#982A60", "#F6F08C", "#F6F6FA", "#C4C4D6", "#17131A"
B = L_.Short(285, 546, 0.0018, 0.87); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def malamar(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(290, 262, 0.0), (296, 320, 0.0), (302, 380, 0.0), (306, 440, 0.0), (312, 492, 0.0)], [48, 72, 74, 48, 12], 44), c=VIOLET); A("head", ell(at(292, 226, 0.0), (52 * Q, 48 * Q, 50 * Q), sub=5), "head")
    # the hair of tentacles, teal within
    for i, (L, R) in enumerate((([(270, 212, 0.02), (258, 170, 0.04), (284, 128, 0.03), (296, 96, 0.0), (284, 72, -0.02)], [36, 33, 25, 14, 1]), ([(306, 208, 0.03), (330, 164, 0.05), (376, 132, 0.03), (398, 100, 0.0), (418, 68, -0.02)], [38, 33, 25, 14, 1]), ([(320, 216, 0.03), (368, 182, 0.045), (420, 180, 0.03), (460, 186, 0.0), (480, 164, -0.01), (474, 146, -0.01)], [38, 34, 26, 16, 8, 1]), ([(262, 214, 0.0), (236, 190, 0.02), (226, 168, 0.01), (218, 146, 0.0)], [30, 24, 14, 1]), ([(278, 206, -0.05), (270, 160, -0.09), (268, 126, -0.09), (246, 104, -0.09)], [36, 28, 16, 1]), ([(306, 206, -0.06), (344, 156, -0.10), (356, 110, -0.10), (370, 74, -0.09)], [38, 30, 17, 1]), ([(316, 214, -0.05), (380, 176, -0.09), (424, 158, -0.09), (446, 138, -0.08)], [38, 28, 15, 1]))):
        V, F = outward(T(L, R, 26)); V = np.array(V); S = np.array([at(*p) for p in L]); f = np.linspace(0, len(S) - 1, 60); C_ = np.stack([np.interp(f, range(len(S)), S[:, j]) for j in range(3)], 1); j = np.argmin(((V[:, None] - C_[None]) ** 2).sum(2), 1); o = V - C_[j]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; mid = np.array(at(300, 120, -0.05)); w = smoothstep(0.35, 0.6, (o * (lambda q: q / np.linalg.norm(q, axis=1)[:, None])(mid - C_[j] - N * 0.1)).sum(1)) * smoothstep(0.35, 0.6, j / 59.0); b.add(f"hair{i}", (V, F), None, "head", tint=srgb(BLUE) * (1 - w[:, None]) + srgb(TEAL) * w[:, None], fuse=False, surface="skin")
    # beak
    J("beak", T([(288, 206, 0.075), (284, 226, 0.112), (284, 246, 0.122), (288, 268, 0.10)], [7, 12, 11, 1], 22), "head", PINK, "shell"); J("chin", T([(290, 254, 0.085), (290, 272, 0.095), (292, 292, 0.085)], [19, 14, 1], 20), "head", VIOLETDK, "skin")
    # the arms: a pink sleeve over the shoulder, a sash, a fin at its end
    def sash(n, L, W_, bone, sleeve):
        P = np.array([at(*p) for p in L]); f = np.linspace(0, len(P) - 1, 36); C_ = np.stack([np.interp(f, range(len(P)), P[:, j]) for j in range(3)], 1); C_ = np.stack([np.convolve(np.pad(C_[:, j], 3, mode="edge"), np.ones(7) / 7, "valid") for j in range(3)], 1); w = np.interp(f, range(len(P)), W_); t = np.gradient(C_, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; s = np.cross(t, N); s = s / np.linalg.norm(s, axis=1)[:, None]; m = np.cross(s, t); V, F, K = [], [], []
        for i in range(36):
            for j in range(16): a = j * math.pi / 8; V.append(C_[i] + s[i] * math.cos(a) * w[i] * Q + m[i] * math.sin(a) * min(w[i], 5 + w[i] * 0.22) * Q)
            K += [srgb(PINK) if f[i] < sleeve else srgb(LILAC) * (1 - smoothstep(len(P) - 3.0, len(P) - 1.0, f[i])) + srgb(WHITE) * smoothstep(len(P) - 3.0, len(P) - 1.0, f[i])] * 16
        F = [[i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j] for i in range(35) for j in range(16)] + [list(range(16))[::-1], [35 * 16 + j for j in range(16)]]; b.add(n, outward((np.array(V), F)), None, bone, tint=np.array(K), fuse=False, surface="skin")
    sash("sashR", [(326, 254, -0.02), (364, 232, 0.02), (412, 230, 0.07), (440, 262, 0.095), (432, 300, 0.09), (402, 336, 0.08), (392, 392, 0.075), (406, 446, 0.075), (436, 500, 0.08), (468, 546, 0.08)], [16, 24, 30, 31, 24, 17, 17, 17, 14, 1], "armR", 3.6); sash("sashL", [(264, 242, 0.0), (230, 226, 0.02), (200, 238, 0.03), (190, 270, 0.035), (212, 310, 0.03), (228, 350, 0.02), (216, 396, 0.02), (172, 428, 0.025), (124, 450, 0.03), (80, 486, 0.035)], [14, 20, 23, 21, 17, 16, 17, 15, 11, 1], "armL", 2.6)
    pad(b, B, "finR", [(410, 440), (450, 456), (448, 474), (470, 546), (438, 504)], 0.075, WHITE, "armR", thick=0.014); pad(b, B, "finL", [(140, 442), (186, 408), (180, 434), (164, 442), (100, 474)], 0.026, WHITE, "armL", thick=0.014)
    # the fins it stands on
    for n, P, d, bn in (("a", [(336, 400), (372, 456), (348, 470), (334, 504), (342, 520), (384, 520), (424, 532), (386, 542), (330, 540), (316, 512), (318, 462)], 0.05, "legR"), ("b", [(250, 420), (226, 434), (254, 486), (284, 512), (270, 516), (214, 516), (252, 526), (308, 524), (308, 496), (290, 458)], -0.03, "legL"), ("c", [(330, 420), (352, 470), (340, 512), (380, 530), (310, 532), (300, 480)], -0.07, "legR"), ("d", [(290, 420), (262, 470), (276, 512), (240, 530), (310, 530), (318, 480)], 0.02, "legL")):
        pad(b, B, "foot" + n, P, d, WHITE, bn, thick=0.022, fields=[([P[0], P[1], P[2], P[-1]], LILAC)])
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(1.06, 0.98, 1.0 / np.maximum(0.05, np.abs(X(P)[:, 0] - (292 + 0.09 * (X(P)[:, 1] - 260))) / np.interp(X(P)[:, 1], [240, 300, 350, 390, 440, 492], [40, 62, 68, 62, 36, 2]) / 1.0)) * (X(P)[:, 1] > 270), LILAC, on=["body"]); b.paint(lambda P: 0.55 * smoothstep(0.02, -0.08, dep(P)), LILACDK, on=["body"])
    for x, y, a, c in ((264, 352, 9, 22), (308, 350, 11, 25), (268, 408, 8, 15), (308, 412, 10, 18), (282, 448, 5, 10), (308, 454, 5.5, 11), (268, 304, 13, 8)): b.paint(lambda P, x=x, y=y, a=a, c=c: smoothstep(1.12, 0.9, np.hypot((X(P)[:, 0] - x) / a, (X(P)[:, 1] - y) / c)) * (dep(P) > 0), YEL, on=["body"])
    b.paint(poly([(312, 304), (356, 290), (362, 300), (352, 314), (314, 324)], 0.0), YEL, on=["body"])
    b.build(voxel=0.0068, smooth=4, band=0.0032, wband=0.034)
    EYE = [(-0.95, 0.1), (-0.2, 0.15), (0.6, 0.35), (0.95, 0.1), (0.6, -0.6), (0.0, -0.95), (-0.65, -0.65)]
    def look(u, v):
        c = np.tile(srgb("#F4DC4A"), (len(u), 1)); c[np.hypot((u + 0.05) / 0.2, (v + 0.12) / 0.3) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(319, 238, 0.0), N * 0.92 + E * 0.38), (at(260, 236, 0.0), N * 0.92 - E * 0.38)], (0.034, 0.036), EYE, look, LILAC, rimwide=1.15, cut=(0.2, 0.25), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    malamar(*args())
