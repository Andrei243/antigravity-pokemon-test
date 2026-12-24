# Iron Crown (No. 1023) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ironcrown.py -- <the export's Iron Crown.glb> <out.glb>
# From its two pictures: a stag assembled from teal pipe. A tall collared neck with a white keel, a small steel face under horns of light
# in gold sockets, gold and silver blades folded at its flanks, legs hung from white joints and cuffed in cyan. In the
# picture's pixels (560) on latias.py's shortened Board, the picture turned about.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
TEAL, TEALLT, TEALDK, CYAN, CYANLT, GOLD, GOLDLT, GOLDDK, PALE, PALEDK, SILVER, SILVERDK, HOOF, INK = "#24909E", "#5CC4D0", "#125A66", "#48F0DC", "#B4FFF4", "#E8B82E", "#FBE08A", "#AE8212", "#F0EEEE", "#BCB8C0", "#AEC0C8", "#7A8E98", "#3C3C46", "#17131A"
B = L_.Short(280, 548, 0.00170, 0.90); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def leaf(J, n, P, w, bone, col, thick=0.012, m="leaf", back=None):
    """A long leaf along points of the world, widest past its middle, pointed at both ends, a keel down it."""
    P = [np.array(p) for p in P]; f = np.linspace(0, len(P) - 1, 15); C = np.stack([np.interp(f, range(len(P)), [p[j] for p in P]) for j in range(3)], 1); C[1:-1] = (C[:-2] + C[1:-1] * 2 + C[2:]) / 4; t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; g_ = np.array(back if back is not None else N, float); s = np.cross(t, g_); s = s / np.linalg.norm(s, axis=1)[:, None]; m_ = np.cross(s, t); h = np.interp(np.linspace(0, 1, 15), [0, 0.12, 0.35, 0.62, 0.85, 1], [0.18, 0.45, 0.85, 1.0, 0.62, 0.02]) * w * Q; k_ = np.interp(np.linspace(0, 1, 15), [0, 0.5, 1], [0.7, 1, 0.1]) * thick
    V = np.concatenate([[c - a * r, c + b_ * k * 0.5, c + a * r, c - b_ * k * 0.5] for c, a, b_, r, k in zip(C, s, m_, h, k_)]); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(14) for j in range(4)] + [[3, 2, 1, 0], [56, 57, 58, 59]]; J(n, (V, F), bone, col, m)


def ironcrown(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=TEAL: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    P3 = lambda G: [np.array(at(*p)) for p in G]
    A("body", T([(236, 306, -0.02), (286, 310, 0.0), (330, 312, 0.03)], [46, 47, 54], 40)); A("loin", T([(268, 330, 0.0), (318, 334, 0.02)], [41, 41], 34), "body", PALE); A("collar", T([(328, 330, 0.035), (328, 270, 0.03), (322, 222, 0.02)], [38, 56, 54], 40), "neck"); A("neckt", T([(326, 260, 0.03), (324, 200, 0.02), (324, 150, 0.02)], [43, 39, 35], 36), "neck")
    A("helm", T([(316, 142, 0.02), (318, 112, 0.02), (312, 92, 0.01)], [37, 37, 30], 36), "head"); A("face", T([(332, 122, 0.035), (356, 122, 0.055), (372, 124, 0.065)], [31, 25, 13], 32), "head", PALE); J("brim", tube([np.array(at(310, 90, 0.008)) + (E * math.cos(a) + N * math.sin(a)) * 33 * Q for a in np.linspace(0, 2 * math.pi, 41)], [4.5 * Q] * 41, seg=10, per=1), "head", TEAL, "metal"); J("ring", tube([np.array(at(324, 158, 0.02)) + (E * math.cos(a) + N * math.sin(a)) * 36.5 * Q for a in np.linspace(0, 2 * math.pi, 41)], [2.2 * Q] * 41, seg=8, per=1), "head", TEALDK, "metal"); J("lipc", tube([np.array(at(322, 214, 0.02)) + (E * math.cos(a) + N * math.sin(a)) * 54 * Q for a in np.linspace(0, 2 * math.pi, 49)], [4.5 * Q] * 49, seg=10, per=1), "neck", TEAL, "metal")
    J("visor", hull(P3([(312, 96, 0.075), (344, 92, 0.090), (378, 96, 0.075), (322, 108, 0.088), (350, 104, 0.100), (380, 104, 0.078), (344, 92, 0.02), (378, 96, 0.05), (380, 104, 0.055)]), merge=2), "head", CYAN, "metal"); stone(b, "keel", P3([(352, 176, 0.075), (332, 226, 0.112), (356, 232, 0.122), (366, 224, 0.108), (346, 284, 0.120), (352, 176, 0.03), (334, 232, 0.05), (366, 224, 0.05), (346, 284, 0.05)]), "neck", PALE, "#FFFFFF", PALEDK, 2)
    [J(f"vent{i}", hull(P3([(*p, 0.108) for p in G] + [(*p, 0.070) for p in G]), merge=1), "neck", CYAN, "metal") for i, G in enumerate(([(300, 182), (320, 176), (318, 192)], [(300, 206), (320, 204), (302, 190)]))]
    # horns: gold sockets, then two bends of light
    for s, G in ((1, [(346, 92, 0.055), (320, 72, 0.05), (274, 66, 0.045), (254, 24, 0.035), (206, 12, 0.02)]), (-1, [(376, 94, 0.03), (354, 72, 0.015), (332, 60, 0.005), (318, 22, -0.005), (280, 20, -0.02)])):
        H = [np.array(at(*p)) for p in G]; J(f"sock{s}", tube([H[0] + (H[1] - H[0]) * t for t in np.linspace(0, 1, 25)], [(8.5 + 1.6 * abs(math.sin(i * math.pi / 6))) * Q for i in range(25)], seg=16, per=1), "head", GOLD, "metal"); K_ = [H[1]]
        for a_, p, z_ in zip(H[1:], H[2:], H[3:]): K_ += [p + (a_ - p) * 0.12, p + (z_ - p) * 0.12]
        K_.append(H[4]); n_ = len(K_); J(f"horn{s}", tube(K_, [8 * Q] * (n_ - 2) + [6.5 * Q, 0.9 * Q], seg=16, per=4), "head", CYAN, "metal"); J(f"hornu{s}", tube([p - UP * 4.5 * Q for p in K_[:3]], [6 * Q, 6 * Q, 2 * Q], seg=12, per=4), "head", GOLD, "metal"); [J(f"clip{s}{i}", tube([K_[i] + (K_[i + 1] - K_[i]) * t for t in (0.45, 0.55)], [9 * Q] * 2, seg=14, per=2), "head", SILVER, "metal") for i in (0, 2)]
    # blades at the flank and the rump
    for s, d in ((1, 0.115), (-1, -0.105)): [leaf(J, f"wing{s}{i}", [at(300 - 3 * i, 292, d), at(282 - 6 * i, 262 + 4 * i, d + 0.018 * s), at(u, v, d + 0.034 * s)], 13, "body", GOLD, 0.014, "metal") for i, (u, v) in enumerate(((222, 222), (230, 240), (240, 258), (252, 274)))]
    for i, G in enumerate(([(226, 288, -0.02), (204, 262, -0.03), (208, 238, -0.03), (184, 230, -0.03)], [(220, 292, -0.01), (194, 280, -0.02), (196, 258, -0.02), (180, 252, -0.02)], [(220, 298, -0.03), (200, 292, -0.04), (198, 274, -0.04), (186, 270, -0.04)])): J(f"tail{i}", T(G, [10, 10, 7, 0.9], 18), "tail", SILVER, "metal")
    # legs
    for t, J_, G, SH, d, bn, r in (("L", None, [(278, 300), (286, 350), (278, 384), (296, 404)], [(270, 384), (270, 478), (270, 506), (270, 536)], 0.090, "legL", 1.0), ("R", None, [(352, 304), (370, 340), (386, 366), (406, 376)], [(384, 372), (368, 450), (360, 478), (356, 512)], -0.030, "legR", 0.95), ("hL", (208, 326), [(222, 314), (204, 354), (196, 374), (182, 386)], [(190, 372), (183, 446), (182, 474), (182, 504)], 0.055, "hindL", 0.92), ("hR", None, [(246, 330), (244, 360), (240, 380), (236, 390)], [(240, 370), (238, 430), (238, 456), (238, 488)], -0.095, "hindR", 0.86)):
        J("thigh" + t, T([(G[0][0], G[0][1], d * 0.85), (G[1][0], G[1][1], d + 0.012), (G[2][0], G[2][1], d + 0.006), (G[3][0], G[3][1], d)], [34 * r, 30 * r, 17 * r, 2], 28), bn, TEAL, "metal"); (a0, b0), (a1, b1), (a2, b2), (a3, b3) = SH; J("shin" + t, T([(a0, b0, d), (a1, b1, d)], [14 * r, 25 * r], 26), bn, TEAL, "metal"); J("hoof" + t, T([(a1, b1 - 4, d), (a2, b2, d), (a3, b3, d + 0.003)], [26 * r, 28 * r, 31 * r], 28), bn, SILVER, "metal"); J_ and J("joint" + t, ell(at(J_[0], J_[1], d + 0.02), (24 * Q, 16 * Q, 28 * Q), sub=4), bn, PALE, "metal"); J("toe" + t, T([(a3 + 6, b3 - 6, d + 0.015), (a3 + 20, b3 + 1, d + 0.03), (a3 + 30, b3 + 6, d + 0.035)], [14, 14, 8], 20), bn, HOOF, "shell")
        ax = unit(*(np.array(at(a2, b2, d)) - np.array(at(a1, b1, d)))); e1 = unit(*np.cross(ax, N)); e2 = np.cross(ax, e1); o = np.array(at(a1, b1, d)); fr = unit(*(N * 0.8 + E * 0.6)); n_ = 48; tri = lambda a: max(0.0, 1 - abs(math.atan2(math.sin(a), math.cos(a))) / 0.75)
        R_ = [e1 * math.cos(a) + e2 * math.sin(a) for a in np.linspace(0, 2 * math.pi, n_ + 1)[:-1]]; aa = [math.acos(float(np.clip(v @ unit(*(fr - ax * (fr @ ax))), -1, 1))) for v in R_]; G3 = [[o + ax * h(a) * Q + v * w * r * Q for v, a in zip(R_, aa)] for w, h in ((29.5, lambda a: -10), (32, lambda a: 14 + 24 * tri(a)), (25, lambda a: 14 + 24 * tri(a)), (24, lambda a: -10))]; J("cuff" + t, (np.array(sum(G3, [])), [[i * n_ + j, i * n_ + (j + 1) % n_, ((i + 1) % 4) * n_ + (j + 1) % n_, ((i + 1) % 4) * n_ + j] for i in range(4) for j in range(n_)]), bn, CYAN, "metal")
    dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(326, 104), (344, 100), (392, 104), (392, 150), (344, 152), (322, 134)], -9), PALE, on=["face", "helm"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    line("mouth", [(340, 138), (356, 132), (372, 134)], 0.0022, INK, "head"); line("cheek", [(334, 124), (344, 116), (352, 122)], 0.0018, PALEDK, "head")
    b.build(voxel=0.0058, smooth=4, band=0.0026, wband=0.030)
    EYE = [(-0.98, -0.30), (-0.3, 0.10), (0.5, 0.45), (0.98, 0.50), (0.75, -0.30), (0.1, -0.70), (-0.6, -0.65)]
    def look(u, v):
        c = np.tile(srgb("#1C6E74"), (len(u), 1)); q = np.hypot((u - 0.02) / 0.34, (v + 0.12) / 0.5); c[q < 1] = srgb(CYAN); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(342, 113, 0.05), N * 0.95 + E * 0.3), (at(342, 113, 0.05), -N * 0.95 + E * 0.3)], (0.022, 0.017), EYE, look, PALE, rimwide=1.0, cut=(0.15, 0.2), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    ironcrown(*args())
