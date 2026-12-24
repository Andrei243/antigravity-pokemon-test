# Gourgeist (No. 711) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gourgeist.py -- <the export's Gourgeist.glb> <out.glb>
# From its two pictures: a lantern that sings. A brown gourd carved with a grin and lit from inside, a gold throat rising to a small
# sly face, long rose hair that is also its arms, one flung out and one hanging, and a curl on top like a stalk. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, GOLD, GOLDLT, GOLDDK, ROSE, ROSELT, ROSEDK, FIRE, FIRELT, INK = "#665242", "#8A725E", "#42342A", "#C4994E", "#E4C27C", "#8E6A2E", "#EC9480", "#FABEAC", "#B8604E", "#F8D848", "#FFF4A0", "#17131A"
B = L_.Short(270, 492, 0.00192, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def gourgeist(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    c = np.array(at(264, 378, 0.0)); V, F = ell((0, 0, 0), (1, 1, 1), sub=5); V = np.array(V); a = np.arctan2(V @ N, V @ E); h = V[:, 2]; r = 1 - 0.045 * np.abs(np.cos(a * 4)) ** 6 * (1 - h ** 2); w = np.where(h > 0, 1 - 0.30 * h ** 1.5, 1.0); A("gourd", (c + (np.outer(V @ E, E) * (102 * r * w)[:, None] + np.outer(V @ N, N) * (98 * r * w)[:, None]) * Q + np.outer(h * 108, UP) * Q, F))
    A("throat", T([(236, 330, 0.0), (228, 280, 0.0), (218, 226, 0.0), (212, 180, 0.0)], [58, 37, 29, 31], 38), "head", GOLD); [J(f"foot{i}", T([(x, y, z), ((x + u) / 2, (y + v) / 2, z), (u, v, z)], [30, 19, 0.9], 22), "body", BROWN, "shell") for i, (x, y, u, v, z) in enumerate(((240, 456, 226, 492, 0.0), (338, 420, 384, 430, 0.0), (300, 440, 318, 482, -0.09), (190, 420, 156, 440, -0.05)))]
    # the hair: a cap, locks, two arms, the curl
    A("cap", ell(at(204, 166, 0.0), (40 * Q, 38 * Q, 33 * Q), sub=5), "head", ROSE)
    def ribbon(n, L, W_, bone, col=ROSE, flat=0.42):
        P = np.array([at(*p) for p in L]); f = np.linspace(0, len(P) - 1, 34); C = np.stack([np.interp(f, range(len(P)), P[:, j]) for j in range(3)], 1); C = np.stack([np.convolve(np.pad(C[:, j], 3, mode="edge"), np.ones(7) / 7, "valid") for j in range(3)], 1); C[0], C[-1] = P[0], P[-1]; w = np.interp(f, range(len(P)), W_); t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; s = np.cross(t, N); s = s / np.linalg.norm(s, axis=1)[:, None]; m = np.cross(s, t); V = np.array([C[i] + s[i] * math.cos(j * math.pi / 9) * w[i] * Q + m[i] * math.sin(j * math.pi / 9) * w[i] * flat * Q for i in range(34) for j in range(18)]); F = [[i * 18 + j, i * 18 + (j + 1) % 18, (i + 1) * 18 + (j + 1) % 18, (i + 1) * 18 + j] for i in range(33) for j in range(18)] + [list(range(18))[::-1], [33 * 18 + j for j in range(18)]]; J(n, (V, F), bone, col, "fur")
    ribbon("lockF", [(196, 146, 0.03), (194, 184, 0.062), (190, 220, 0.066), (206, 242, 0.05)], [20, 24, 21, 1], "head", flat=0.5); ribbon("lockB", [(218, 156, -0.02), (252, 186, -0.05), (284, 208, -0.055), (306, 246, -0.05)], [22, 28, 26, 1], "head", ROSEDK); ribbon("lockC", [(200, 158, -0.04), (180, 200, -0.06), (184, 240, -0.06)], [26, 24, 1], "head", ROSEDK); ribbon("lockD", [(222, 156, 0.03), (244, 178, 0.045), (262, 204, 0.04)], [18, 17, 1], "head")
    ribbon("armR", [(212, 154, 0.0), (246, 170, 0.03), (290, 178, 0.06), (330, 160, 0.085), (372, 122, 0.10), (408, 104, 0.10)], [22, 18, 18, 24, 32, 26], "armR"); [ribbon(f"fingR{i}", [(396, 106, 0.10), ((404 + u) / 2, (106 + v) / 2, 0.104), (u, v, 0.10)], [17, 13, 1], "armR", flat=0.55) for i, (u, v) in enumerate(((398, 66), (460, 92), (464, 148)))]
    ribbon("armL", [(190, 162, 0.0), (168, 194, 0.02), (150, 232, 0.035), (134, 268, 0.045), (150, 304, 0.045), (142, 344, 0.045), (128, 378, 0.045)], [20, 16, 19, 22, 24, 28, 23], "armL"); [ribbon(f"fingL{i}", [(132, 370, 0.045), ((130 + u) / 2 - 2, (374 + v) / 2, 0.05), (u, v, 0.045)], [15, 11, 1], "armL", flat=0.55) for i, (u, v) in enumerate(((102, 390), (132, 424), (156, 398)))]
    a = np.linspace(0, 1, 26); P = [(186, 144), (168, 128), (160, 98), (172, 74), (196, 66), (220, 72), (232, 92), (226, 116)]; g_ = np.linspace(0, 7, 26); J("curl", tube([at(np.interp(x, range(8), [p[0] for p in P]), np.interp(x, range(8), [p[1] for p in P]), 0.0) for x in g_], np.interp(g_, range(8), [20, 21, 20, 18, 17, 14, 9, 0.9]) * Q, seg=26, per=2), "head", BROWNLT, "fur"); J("curlb", tube([at(np.interp(x, range(8), [p[0] for p in P]) + 5 * math.cos(x * 0.8), np.interp(x, range(8), [p[1] for p in P]) + 6, 0.018) for x in np.linspace(0, 4.5, 16)], np.interp(np.linspace(0, 4.5, 16), range(6), [17, 15, 12, 8, 4, 1]) * Q, seg=20, per=2), "head", ROSE, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(198, 276), (252, 266), (264, 268), (250, 300), (236, 346), (216, 312)], 0.0), GOLD, on=["gourd", "throat"]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - 272 - 74 * np.clip(1 - np.abs(X(P)[:, 0] - 234) / 34, 0, 1)) * 1.0, BROWN, on=["throat"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.14, dep(P)), BROWNDK, on=["gourd"])
    # the grin, cut and lit: an edge of dark gold, fire within
    TR = [(188, 356), (222, 390), (190, 398), (182, 392)], [(276, 334), (308, 372), (258, 388)]; MO = [(182, 402), (208, 424), (234, 428), (240, 398), (248, 400), (268, 420), (292, 400), (308, 380), (306, 412), (290, 440), (262, 456), (230, 460), (202, 444)]
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    from sculptkit import polygon
    def lit(n, O, inn, col, eps):
        m = np.mean(O, axis=0); K = [tuple(m + (np.array(p) - m) * inn) for p in O]; p = np.array(at(*m, on(*m))); r = max(math.hypot(x - m[0], y - m[1]) for x, y in K) * 1.02
        k.decal(p, N, (r * Q, r * Q), col, eps=eps, rings=14, segs=120, outline=polygon([((x - m[0]) / r, (m[1] - y) / r) for x, y in K]))
    for i, O in enumerate(TR): lit(f"cut{i}", O, 1.12, GOLDDK, 0.004); lit(f"lit{i}", O, 0.86, FIRE, 0.0056)
    for i, O in enumerate(([(182, 402), (208, 424), (234, 428), (240, 424), (240, 460), (230, 460), (202, 444)], [(236, 398), (248, 400), (268, 420), (276, 440), (262, 456), (236, 460)], [(264, 418), (292, 400), (308, 380), (306, 412), (290, 440), (262, 456)])): lit(f"grin{i}", O, 1.05, GOLDDK, 0.004 + 0.0003 * i)
    for i, O in enumerate(([(190, 414), (208, 430), (242, 434), (242, 453), (230, 454), (206, 439)], [(240, 408), (248, 408), (268, 427), (274, 440), (260, 450), (238, 454)], [(264, 426), (292, 408), (303, 396), (301, 410), (287, 435), (262, 450)])): lit(f"glow{i}", O, 1.0, FIRE, 0.0064 + 0.0003 * i)
    Z.seams(k, tree, [[(204, 218), (212, 224), (222, 222), (228, 214)]], 0.0, "head", 0.0026)
    b.build(voxel=0.0072, smooth=4, band=0.0032, wband=0.036)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(FIRE), (len(u), 1)); c[np.hypot(u / 0.6, v / 0.75) < 1] = srgb(FIRELT); return c
    L_.eyes(b, k, B, [(at(226, 196, 0.0), N * 0.95 + E * 0.25)], (0.017, 0.031), EYE, look, GOLD, rimwide=1.14, cut=(0.25, 0.5), shut=1.1, lw=0.24); k.export(out)


if __name__ == "__main__":
    gourgeist(*args())
