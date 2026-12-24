# Toucannon (No. 733) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/toucannon.py -- <the export's Toucannon.glb> <out.glb>
# From its two pictures: a big gun of a bird. A bill as long as its body, banded yellow through red to soot and drooping with its own
# weight, a bored blue eye behind it, white shirt front, heavy black wings with red showing at the rump. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLACK, BLACKLT, BLACKDK, WHITE, WHITEDK, YEL, GOLD, ORANGE, RED, REDDK, GREY, LEG, LEGDK, BLUE, BLUEDK, INK = "#48464A", "#706E74", "#2C2A2E", "#F6F6F6", "#C2C2CC", "#F4D848", "#F0AC38", "#EC7A3A", "#D8482E", "#9A2C1C", "#9C9CA2", "#58B8DC", "#2E7C9E", "#58B8E8", "#3452A0", "#17131A"
B = L_.Short(290, 546, 0.0018, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def toucannon(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(332, 128, 0.0), (58 * Q, 54 * Q, 60 * Q), sub=5), "head"); A("neck", T([(334, 150, 0.0), (326, 200, 0.0), (312, 256, 0.0), (318, 310, 0.0)], [54, 50, 66, 78], 42), "head"); A("body", T([(312, 268, 0.0), (326, 330, 0.0), (356, 386, 0.0), (392, 420, 0.0)], [74, 86, 72, 44], 44))
    # the bill: one great curve, banded
    M = [(322, 130), (284, 132), (236, 134), (184, 150), (134, 180), (88, 222), (54, 268), (34, 298)]; R = [58, 57, 56, 52, 45, 34, 19, 1]; f = np.linspace(0, 7, 90); C = np.stack([np.interp(f, range(8), [p[j] for p in M]) for j in (0, 1)], 1); C = np.stack([np.convolve(np.pad(C[:, j], 6, mode="edge"), np.ones(13) / 13, "valid") for j in (0, 1)], 1); C[-1] = M[-1]; r = np.interp(f, range(8), R); P = np.array([at(x, y, 0.0) for x, y in C]); t = np.gradient(P, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; m = 40; V, K = [], []
    for i in range(90):
        s = N; u = np.cross(t[i], s); u = u if u[2] > 0 else -u
        for j in range(m):
            a = j * 2 * math.pi / m; V.append(P[i] + s * math.cos(a) * r[i] * 0.80 * Q + u * math.sin(a) * r[i] * (1.0 if math.sin(a) > 0 else 0.92) * Q); q = f[i] + 0.25 * math.sin(a); K.append(srgb(RED if math.sin(a) < -0.58 and q < 4.3 else YEL if q < 1.9 else GOLD if q < 2.75 else ORANGE if q < 3.5 else RED if q < 4.35 else BLACK))
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(89) for j in range(m)] + [list(range(m))[::-1], [89 * m + j for j in range(m)]]; b.add("bill", outward((np.array(V), F)), None, "head", tint=np.array(K), fuse=False, surface="shell")
    J("strap", lathe(np.array(at(314, 131, 0.0)), unit(*(E * -1.0 + UP * 0.02)), [(0, 0), (55 * Q, 0), (60 * Q, 4 * Q), (60 * Q, 13 * Q), (54 * Q, 18 * Q), (0, 18 * Q)], seg=44), "head", BLACK, "fur"); [J(f"nostril{s}", ell(np.array(at(258, 108, 0.0)) + N * s * 40 * Q, (16 * Q, 7 * Q, 18 * Q), sub=3), "head", BLACK, "shell") for s in (1, -1)]
    # wings
    for t, s in (("R", 1), ("L", -1)):
        A("wing" + t, T([(374, 256, 0.10 * s), (384, 320, 0.125 * s), (400, 372, 0.115 * s), (430, 396, 0.09 * s)], [38, 52, 46, 26], 36), "wing" + t); [J(f"prim{t}{i}", T([(x, y, z * s), ((x + u) / 2, (y + v) / 2 + 6, z * s), (u, v, z * s * 0.9)], [28, 20, 1], 20), "wing" + t, BLACK, "fur") for i, (x, y, u, v, z) in enumerate(((416, 380, 490, 372, 0.10), (408, 396, 462, 400, 0.105)))]
    for i, (u, v, z) in enumerate(((468, 358, 0.02), (484, 392, 0.03), (492, 416, 0.0), (470, 446, 0.03), (446, 466, 0.02), (478, 372, -0.04), (482, 428, -0.04), (456, 452, -0.04))): J(f"rump{i}", T([(392, 410, z * 0.7), ((392 + u) / 2, (410 + v) / 2, z), (u, v, z)], [24, 18, 1.2], 20), "tail", RED, "fur")
    J("tail", T([(396, 420, -0.02), (426, 462, -0.025), (450, 500, -0.02), (490, 516, -0.015)], [38, 32, 28, 18], 30), "tail", BLACK, "fur"); [J(f"tip{i}", T([(462, 508, z), ((462 + u) / 2 + 4, (508 + v) / 2, z), (u, v, z)], [18, 13, 1], 18), "tail", BLACK, "fur") for i, (u, v, z) in enumerate(((522, 484, 0.0), (526, 510, 0.0), (516, 530, 0.02), (520, 526, -0.03)))]
    for t, L, d in (("L", [(316, 398, -0.04), (322, 434, -0.04), (342, 462, -0.04), (314, 498, -0.04)], -0.04), ("R", [(374, 404, 0.05), (380, 440, 0.05), (392, 470, 0.05), (360, 510, 0.05)], 0.05)):
        A("thigh" + t, T([(L[0][0], L[0][1] - 24, d), L[1]], [52, 25], 30), "leg" + t); J("shin" + t, T([(L[1][0] + 6, L[1][1] - 2, d), L[2], L[3]], [12, 10.5, 11.5], 20), "leg" + t, LEG, "scales"); x, y = L[3][:2]
        for i, (u, v, z) in enumerate(((-66, 14, 0.0), (-50, 26, 0.045), (-14, 30, 0.065), (44, 14, -0.03))): J(f"toe{t}{i}", T([(x, y, d), (x + u * 0.5, y + v * 0.4, d + z * 0.7), (x + u, y + v, d + z)], [11.5, 11, 10], 18), "leg" + t, LEG, "scales"); J(f"claw{t}{i}", T([(x + u * 0.92, y + v * 0.9, d + z), (x + u * 1.16, y + v * 1.06 + 1, d + z * 1.1), (x + u * 1.38, y + v * 1.2 + 4, d + z * 1.1)], [10.5, 8, 0.8], 16), "leg" + t, BLACK, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    edge = lambda P: np.interp(X(P)[:, 1], [150, 180, 214, 240, 300, 360, 380], [352, 350, 346, 334, 330, 344, 350]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 0] - edge(P)) * smoothstep(-1.4, 1.4, X(P)[:, 1] - 166) * smoothstep(1.4, -1.4, X(P)[:, 1] - 360 + 14 * np.abs(((X(P)[:, 0] / 44) % 1) * 2 - 1)), WHITE, on=["head", "neck", "body"]); b.paint(lambda P: 0.8 * smoothstep(-1.4, 1.4, X(P)[:, 1] - 332 - 18 * np.abs(((X(P)[:, 0] / 44 + 0.4) % 1) * 2 - 1)) * smoothstep(1.4, -1.4, X(P)[:, 0] - edge(P)) * smoothstep(1.4, -1.4, X(P)[:, 1] - 360 + 14 * np.abs(((X(P)[:, 0] / 44) % 1) * 2 - 1)), GREY, on=["neck", "body"])
    b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(346, 146), (368, 140), (384, 158), (384, 184), (370, 198), (352, 184), (344, 164)])), YEL, on=["head", "neck"]); b.paint(lambda P: 0.35 * np.exp(-((X(P)[:, 0] - 380) / 26) ** 2 - ((X(P)[:, 1] - 272) / 18) ** 2), BLACKLT, on=["wing"])
    b.build(voxel=0.007, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-0.95, 0.15), (0.0, 0.2), (0.95, 0.35), (0.9, -0.3), (0.5, -0.85), (-0.1, -0.98), (-0.7, -0.7)]
    def look(u, v):
        c = np.tile(srgb(BLUE), (len(u), 1)); c[v > -0.12] = srgb(BLUEDK); c[np.hypot((u + 0.2) / 0.26, (v - 0.05) / 0.3) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(348, 108, 0.0), N * 0.95 - E * 0.2 + UP * 0.2), (at(348, 108, 0.0), -N * 0.95 - E * 0.2 + UP * 0.2)], (0.036, 0.042), EYE, look, BLUE, rimwide=1.08, cut=(0.15, 0.2), shut=0.85, lw=0.2); k.export(out)


if __name__ == "__main__":
    toucannon(*args())
