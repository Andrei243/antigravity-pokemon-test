# Clauncher (No. 692) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/clauncher.py -- <the export's Clauncher.glb> <out.glb>
# From its two pictures: a shrimp that is mostly one claw. A hammer of a pincer as big as its head, two long yellow feelers, a sleepy
# gold eye under a heavy lid, black bands down a curled back and a small claw held in reserve. In the picture's pixels (560)
# on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
CYAN, CYANLT, CYANDK, NAVY, NAVYLT, NAVYDK, SOOT, GOLD, GOLDDK, EYE_, WHITE, INK = "#6CC0E8", "#A8E0F8", "#3E86B0", "#2E6CB4", "#6C9EDC", "#1C4276", "#4E4C54", "#F2C444", "#B88C1C", "#F6C23C", "#FAFAF8", "#17131A"
B = L_.Short(280, 548, 0.0019, 0.72); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def clauncher(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=CYAN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(272, 442, 0.02), (92 * Q, 90 * Q, 88 * Q), sub=5), "head"); A("body", T([(290, 442, -0.05), (350, 440, -0.12), (392, 452, -0.17), (424, 462, -0.20)], [84, 66, 44, 26], 40)); A("tail", T([(420, 460, -0.20), (452, 460, -0.225), (478, 452, -0.24)], [26, 17, 8], 26), "tail")
    ax = [np.array(at(*p)) for p in ((306, 442, -0.07), (350, 440, -0.12), (392, 452, -0.17), (424, 462, -0.20), (452, 460, -0.225), (478, 452, -0.24))]; [J(f"band{i}", lathe(np.array(at(x, y, d)) - v * 7 * Q, v, [(0, 0), (r * Q, 0), ((r + 4) * Q, 4 * Q), ((r + 4) * Q, 12 * Q), ((r - 2) * Q, 17 * Q), (0, 17 * Q)], seg=44), "body" if i < 3 else "tail", SOOT, "shell") for i, (x, y, d, r) in enumerate(((342, 440, -0.112, 69), (386, 450, -0.163, 48), (418, 460, -0.196, 30), (444, 460, -0.219, 20.5))) for v in [unit(*(ax[min(5, i + 2)] - ax[i]))]]
    pad(b, B, "fan0", [(460, 456), (474, 432), (496, 414), (494, 440), (482, 458)], -0.215, SOOT, "tail", thick=0.02); pad(b, B, "fan1", [(466, 462), (486, 442), (518, 424), (532, 432), (514, 456), (484, 470)], -0.235, SOOT, "tail", thick=0.02); pad(b, B, "fan2", [(462, 462), (490, 466), (512, 482), (488, 486), (466, 476)], -0.25, SOOT, "tail", thick=0.02)
    # the great claw: a wrist, a band, the hammer, a yellow thumb under it
    A("wrist", T([(236, 452, 0.06), (206, 432, 0.10), (192, 428, 0.11)], [36, 46, 56], 32), "armR"); V = ell((0, 0, 0), (1, 1, 1), sub=5); V, F = (np.array(V[0]), V[1]); o = np.array(at(140, 458, 0.13))
    x, y, z = V[:, 0].copy(), V[:, 1].copy(), V[:, 2].copy(); w = 1 - 0.75 * np.clip(-x, 0, 1) ** 2.2; P = o + np.outer(x * 86, E) * Q + np.outer(y * 58 * w, N) * Q + np.outer(z * 76 * w - 44 * np.clip(-x, 0, 1) ** 1.6 - 30 * (z < 0) * z * 0.8, UP) * Q; J("claw", (P, F), "armR", CYAN, "shell")
    v = unit(*(E * 0.86 - UP * 0.42 + N * -0.1)); J("cuff", lathe(np.array(at(178, 444, 0.125)) - v * 8 * Q, v, [(0, 0), (71 * Q, 0), (74 * Q, 5 * Q), (71 * Q, 21 * Q), (0, 21 * Q)], seg=48), "armR", SOOT, "shell"); J("thumb", T([(176, 500, 0.135), (150, 508, 0.145), (118, 510, 0.145), (100, 500, 0.14)], [13, 13, 9, 1], 22), "armR", GOLD, "shell")
    # feelers, mouth legs, walking legs, the small claw
    for i, (L, r) in enumerate((([(224, 432, 0.115), (222, 388, 0.13), (236, 326, 0.13), (280, 268, 0.12)], 7), ([(256, 440, 0.12), (276, 386, 0.14), (320, 326, 0.15), (390, 272, 0.15)], 7))): J(f"feeler{i}", T(L, [r, r, r * 0.8, 0.9], 16), "head", GOLD, "shell")
    for i, (x, y, u, v_, d) in enumerate(((210, 480, 182, 518, 0.10), (222, 490, 208, 528, 0.12), (240, 494, 236, 530, 0.125), (256, 494, 258, 520, 0.12))): J(f"beard{i}", T([(x, y, d - 0.02), ((x + u) / 2 - 2, (y + v_) / 2, d + 0.005), (u, v_, d)], [13, 10, 0.9], 18), "head", CYAN, "shell")
    A("armb", T([(332, 482, 0.03), (356, 488, 0.05)], [20, 18], 22), "legR"); J("cuffb", T([(352, 482, 0.055), (372, 480, 0.06), (384, 484, 0.06)], [20, 23, 16], 24), "legR", SOOT, "shell"); J("clawb", T([(374, 488, 0.065), (364, 512, 0.075), (344, 546, 0.075)], [23, 23, 1], 26), "legR", CYAN, "shell"); J("clawc", T([(384, 496, 0.055), (382, 518, 0.06), (362, 540, 0.07)], [14, 12, 1], 20), "legR", CYANDK, "shell")
    for i, (x, y, d, u, v_, bn) in enumerate(((382, 484, -0.10, 392, 520, "hindR"), (408, 484, -0.13, 420, 514, "hindR"), (430, 480, -0.16, 446, 506, "hindR"), (300, 500, -0.12, 296, 536, "hindL"), (330, 500, -0.16, 332, 530, "hindL"), (250, 508, -0.06, 240, 540, "legL"))): J(f"leg{i}", T([(x, y, d), ((x + u) / 2 + 6, (y + v_) / 2, d + 0.01), (u, v_, d + 0.005)], [12, 9, 1], 16), bn, CYAN, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.45 * smoothstep(478, 520, X(P)[:, 1]), CYANDK, on=["head", "body"]); b.paint(lambda P: 0.35 * smoothstep(0.02, -0.2, dep(P)), CYANDK, on=["body"]); b.paint(lambda P: 0.6 * smoothstep(1.0, 0.0, np.abs(np.hypot((X(P)[:, 0] - 250) / 100, (X(P)[:, 1] - 440) / 118) - 0.93) * 60) * (X(P)[:, 0] > 280), CYANDK, on=["head", "body"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 250) / 34) ** 2 - ((X(P)[:, 1] - 384) / 20) ** 2) * (dep(P) > 0), CYANLT, on=["head"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(226, 464), (260, 466), (300, 452), (340, 432)], [(268, 452), (276, 436), (292, 428), (310, 430), (322, 440)]], 0.0, "head", 0.0034)
    b.build(voxel=0.0074, smooth=4, band=0.0035, wband=0.04)
    EYE = [(-0.98, 0.0), (0.0, 0.30), (0.98, 0.62), (0.9, -0.3), (0.45, -0.85), (-0.1, -0.98), (-0.7, -0.65)]
    def look(u, v):
        c = np.tile(srgb(EYE_), (len(u), 1)); c[np.hypot((u + 0.12) / 0.2, (v - 0.0) / 0.3) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(302, 466, 0.1), N * 0.95 + E * 0.3), (at(214, 460, 0.08), N * 0.55 - E * 0.83)], (0.053, 0.050), EYE, look, CYAN, rimwide=1.08, cut=(0.2, 0.3), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    clauncher(*args())
