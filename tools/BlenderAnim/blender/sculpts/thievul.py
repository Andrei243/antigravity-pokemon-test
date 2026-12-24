# Thievul (No. 828) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/thievul.py -- <the export's Thievul.glb> <out.glb>
# From its two pictures: a gentleman burglar. A lean red fox on long stockinged legs, a black mask with its points swept out, white brows and
# a curl of moustache, a deep white shirt front, and a tail carried round before it like a morning star. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
RED, REDLT, REDDK, BLACK, BLACKLT, WHITE, WHITEDK, YEL, INK = "#CC5E3A", "#EC8E68", "#8C3A22", "#403A3C", "#6A6264", "#F4F2F2", "#C2BEC8", "#F2E070", "#17131A"
B = L_.Short(280, 546, 0.00186, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def thievul(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", T([(150, 290, 0.0), (178, 316, 0.0), (214, 320, 0.0)], [54, 62, 54], 38)); A("body", T([(204, 316, 0.0), (270, 306, 0.0), (326, 310, 0.0), (350, 330, 0.0)], [54, 41, 47, 44], 40)); A("neck", T([(148, 282, 0.0), (136, 226, 0.0), (126, 190, 0.0)], [48, 32, 34], 32), "head"); A("head", ell(at(116, 180, 0.0), (45 * Q, 40 * Q, 42 * Q), sub=5), "head"); A("snout", T([(102, 194, 0.0), (76, 212, 0.0), (60, 234, 0.0)], [30, 19, 10], 28), "head"); J("nose", ell(at(56, 238, 0.0), (7 * Q, 8 * Q, 6 * Q), sub=3), "head", INK, "skin")
    J("shirt", T([(116, 236, 0.0), (110, 280, 0.0), (122, 330, 0.0), (152, 366, 0.0)], [22, 38, 44, 20], 34), "body", WHITE, "fur"); [J(f"fold{i}", T([(104 + 8 * i, 270, 0.03 * i), (102 + 10 * i, 326, 0.036 * i), (136 + 8 * i, 372, 0.022 * i)], [12, 17, 1], 18), "body", WHITE, "fur") for i in (-1, 0, 1)]; J("curl", T([(196, 366, 0.0), (214, 374, 0.0), (226, 364, 0.0), (228, 382, 0.0)], [14, 11, 8, 1], 18), "body", WHITEDK, "fur")
    # ears, the mask with its wings, the moustache
    for s, L in ((1, [(140, 156, 0.045), (150, 120, 0.065), (176, 90, 0.07)]), (-1, [(100, 152, -0.04), (84, 116, -0.05), (76, 72, -0.05)])): V, F = outward(T([L[0], L[1], (L[1][0] * 0.4 + L[2][0] * 0.6, L[1][1] * 0.4 + L[2][1] * 0.6, L[2][2]), L[2]], [21, 19, 11, 0.9], 26)); V = np.array(V); o = np.array(at(*L[1])); w = smoothstep(0.004, 0.012, (V - o) @ unit(*(E * 0.6 + N * 0.75 * s))) * smoothstep(0.0, 0.02, V[:, 2] - V[:, 2].min() - 0.012) * (1.0 if s > 0 else 0.0); b.add(f"ear{s}", (V, F), None, "head", tint=srgb(BLACK) * (1 - w[:, None]) + srgb(REDDK) * w[:, None], fuse=False, surface="fur")
    for s in (1, -1):
        G = [(134, 198, 0.050), (152, 191, 0.066), (166, 172, 0.080), (176, 150, 0.085)] if s > 0 else [(84, 194, -0.045), (68, 180, -0.062), (55, 156, -0.07), (48, 130, -0.07)]; J(f"mask{s}", T(G, [14, 20, 13, 1], 24), "head", BLACK, "fur"); J(f"maskb{s}", T([G[1], ((G[1][0] + (178 if s > 0 else 46)) / 2, (G[1][1] + 196) / 2, G[1][2]), ((180 if s > 0 else 44), 178 if s > 0 else 186, G[2][2])], [17, 11, 1], 20), "head", BLACK, "fur"); J(f"tash{s}", T([(74, 226, 0.026 * s), (88, 238, 0.044 * s), (102, 236, 0.055 * s), (106, 226, 0.058 * s)], [4, 5.5, 4, 0.8], 14), "head", BLACK, "fur")
    # legs in stockings
    for t, L, fx, fy, d, r in (("L", [(196, 320, 0.055), (182, 380, 0.065), (156, 430, 0.065), (138, 498, 0.065)], 114, 522, 0.07, 1.0), ("R", [(184, 330, -0.055), (200, 390, -0.06), (212, 440, -0.06), (204, 490, -0.06)], 184, 510, -0.055, 0.92)):
        A("leg" + t, T(L, [48 * r, 29 * r, 21 * r, 16 * r], 28), "leg" + t); A("paw" + t, T([(L[3][0], fy - 14, d), (fx, fy, d + 0.006)], [17 * r, 16 * r], 22), "leg" + t, BLACK); [J(f"toe{t}{i}", ell(at(fx - 8 + 2 * i, fy + 3, d + 0.022 * (i - 1) + 0.008), (13 * Q, 10 * Q, 11 * Q), sub=3), "leg" + t, BLACK, "fur") for i in range(3)]
    for t, L, fx, fy, d, r in (("L", [(340, 316, 0.06), (322, 380, 0.075), (330, 430, 0.08), (312, 480, 0.08)], 296, 506, 0.085, 1.0), ("R", [(320, 326, -0.06), (270, 390, -0.07), (268, 440, -0.075), (256, 490, -0.075)], 234, 512, -0.07, 0.95)):
        A("hind" + t, T(L, [54 * r, 37 * r, 21 * r, 16 * r], 30), "hind" + t); A("hpaw" + t, T([(L[3][0], fy - 14, d), (fx, fy, d + 0.006)], [17 * r, 16 * r], 22), "hind" + t, BLACK)
    # the tail and its star
    L = [(356, 304, 0.0), (406, 338, 0.0), (450, 384, 0.01), (462, 430, 0.03), (430, 474, 0.055), (390, 482, 0.08)]; A("tail", T(L, [26, 34, 50, 62, 62, 52], 40), "tail"); J("browR", T([(102, 172, 0.066), (116, 168, 0.082), (132, 172, 0.082)], [2, 6.5, 2], 14), "head", WHITE, "fur"); J("browL", T([(90, 172, 0.040), (80, 170, 0.012), (76, 174, -0.012)], [2, 6, 2], 14), "head", WHITE, "fur"); c = np.array(at(332, 470, 0.115)); J("mace", ell(c, (56 * Q, 50 * Q, 54 * Q), sub=5), "tail", BLACK, "fur")
    for i in range(22):
        h = 1 - 2 * (i + 0.5) / 22; a = i * 2.39996 + 0.4; v = E * math.cos(a) * math.sqrt(1 - h * h) + N * math.sin(a) * math.sqrt(1 - h * h) + UP * h
        if v @ E > 0.72: continue
        g_ = unit(*np.cross(v, UP * 0.5 + N * 0.4 + E * 0.2)); f_ = np.cross(g_, v); J(f"point{i}", hull([c + v * 40 * Q + (g_ * math.cos(t_) + f_ * math.sin(t_)) * 25 * Q for t_ in np.linspace(0, 2 * math.pi, 6)[:-1]] + [c + v * 84 * Q], merge=2), "tail", BLACK, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    zz = lambda P, w_=12: np.abs(((X(P)[:, 0] / w_) % 1) * 2 - 1); [b.paint(lambda P, y=y, k_=k_, x0=x0: smoothstep(-1.2, 1.2, X(P)[:, 1] - y - k_ * (X(P)[:, 0] - x0)), BLACK, on=[n]) for n, y, k_, x0 in (("legL", 424, 0.3, 160), ("legR", 430, 0.1, 210), ("hindL", 440, 0.0, 0), ("hindR", 446, 0.0, 0))]; b.paint(lambda P: smoothstep(1.3, -1.3, X(P)[:, 0] - 408 - 20 * np.abs(((X(P)[:, 1] / 34) % 1) * 2 - 1)) * (X(P)[:, 1] > 400), BLACK, on=["tail"])
    b.paint(poly([(170, 262), (196, 262), (240, 270), (290, 262), (330, 270), (360, 310), (368, 350), (356, 362), (340, 340), (330, 306), (300, 286), (256, 286), (210, 280)], -9), BLACK, on=["body", "chest", "hindL", "hindR"]); b.paint(lambda P: 0.4 * smoothstep(330, 372, X(P)[:, 1]) * (X(P)[:, 1] < 420), REDDK, on=["body", "chest", "hindR", "legR"]); b.paint(poly([(66, 200), (88, 186), (92, 200), (78, 218), (70, 214)], -9), WHITE, on=["snout", "head"]); b.paint(poly([(92, 166), (150, 168), (152, 202), (120, 206), (98, 200)], -9), BLACK, on=["head", "snout"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.98, -0.45), (-0.2, 0.05), (0.6, 0.3), (0.98, 0.45), (0.75, -0.35), (0.1, -0.85), (-0.6, -0.8)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.05) / 0.42, (v + 0.2) / 0.5); c[q < 1] = srgb(YEL); c[q < 0.45] = srgb(INK); return c
    from sculptkit import polygon
    tr = b.skin(0.0066, 4) if False else None
    L_.eyes(b, k, B, [(at(116, 190, 0.05), N * 0.88 - E * 0.47), (at(82, 188, -0.02), -N * 0.55 - E * 0.83)], (0.040, 0.034), EYE, look, BLACKLT, rimwide=1.0, cut=(0.15, 0.2), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    thievul(*args())
