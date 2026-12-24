# Dhelmise (No. 781) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dhelmise.py -- <the export's Dhelmise.glb> <out.glb>
# From its two pictures: a wreck that learnt to swim. An anchor grown over with weed, its shank a neck and its stock a blind green bud,
# the ship's wheel hung behind it with a compass for its one eye, rusty flukes hooked either side and the weed trailing
# away underneath. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
WEED, WEEDLT, WEEDDK, RUST, RUSTLT, RUSTDK, MAUVE, MAUVELT, MAUVEDK, GOLD, GOLDLT, GOLDDK, GLASS, RED, DARK, INK = "#2C8890", "#5CB8BC", "#195A62", "#AE6E38", "#D09660", "#70421E", "#8E6C80", "#B494A6", "#604858", "#E6CC48", "#F8EC96", "#A88E1E", "#F4F2DC", "#D8452E", "#4E4038", "#17131A"
B = L_.Short(260, 546, 0.00182, 0.90); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def dhelmise(src, out):
    k = Kit(src, coat="leaf"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WEED: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the wheel behind: a mauve rim, a gold one within, spokes with their handles
    c = np.array(at(270, 172, -0.105)); d = unit(*(N * 0.97 + E * -0.16)); s = unit(*(E - d * (E @ d))); u = np.cross(s, d); u = u if u[2] > 0 else -u; el = lambda a, rx, ry, z: c + (s * math.cos(a) * rx + u * math.sin(a) * ry) * Q + d * z * Q
    def hoop(n, rx, ry, w, h, col, m="shell", seg=56):
        V = []; 
        for i in range(seg):
            a = i * 2 * math.pi / seg; V += [el(a, rx + p, ry + p, z) for p, z in ((w, h * 0.6), (w * 0.6, h), (-w * 0.6, h), (-w, h * 0.6), (-w, -h * 0.6), (-w * 0.6, -h), (w * 0.6, -h), (w, -h * 0.6))]
        F = [[i * 8 + j, i * 8 + (j + 1) % 8, ((i + 1) % seg) * 8 + (j + 1) % 8, ((i + 1) % seg) * 8 + j] for i in range(seg) for j in range(8)]; J(n, (np.array(V), F), "body", col, m)
    hoop("rim", 112, 128, 16, 20, MAUVE); hoop("inner", 86, 100, 13, 15, GOLD); J("hub", lathe(c - d * 16 * Q, d, [(0, 0), (26 * Q, 0), (30 * Q, 8 * Q), (26 * Q, 34 * Q), (0, 38 * Q)], seg=30), "body", MAUVE, "shell")
    for i, a in enumerate(np.deg2rad([8, 53, 98, 122, 172, 233, 278, 303])): J(f"spoke{i}", tube([c, el(a, 112, 128, 0)], [10 * Q, 10 * Q], seg=16, per=4), "body", MAUVE, "shell"); J(f"grip{i}", tube([el(a, 122, 138, 0), el(a, 142, 158, 0), el(a, 168, 184, 0), el(a, 188, 204, 0)], [8 * Q, 7 * Q, 13 * Q, 9 * Q], seg=20, per=6), "body", GOLD, "shell"); [J(f"stud{i}{w}", ell(el(a + w * 0.18, 113, 129, 20), (6 * Q,) * 3, sub=3), "body", MAUVEDK, "shell") for w in (-1, 1)]
    # the compass, its eye, and the broken one across from it
    for n, x, y, r, col, z in (("eye", 345, 158, 41, GLASS, 0.075), ("dead", 158, 186, 34, MAUVE, 0.0)):
        o = np.array(at(x, y, z)); J("case" + n, lathe(o - N * 0.05, N, [(0, 0), (r * Q, 0), (r * 1.10 * Q, 12 * Q), (r * 1.10 * Q, 34 * Q), (r * 0.98 * Q, 40 * Q), (r * 0.82 * Q, 38 * Q), (r * 0.80 * Q, 30 * Q), (0, 30 * Q)], seg=44), "body", GOLD, "shell")
        if n == "eye": A("lens", lathe(o - N * 0.02, N, [(0, 0), (r * 0.8 * Q, 0), (r * 0.8 * Q, 16 * Q), (r * 0.55 * Q, 21 * Q), (0, 23 * Q)], seg=40), c=GLASS)
        else: J("pane", lathe(o - N * 0.02, N, [(0, 0), (r * 0.8 * Q, 0), (r * 0.8 * Q, 16 * Q), (0, 18 * Q)], seg=40), "body", MAUVE, "shell")
    # the bud of a head and its leaves; the shank
    A("bud", ell(at(244, 152, 0.05), (52 * Q, 50 * Q, 50 * Q), sub=5)); A("cone", T([(222, 150, 0.09), (200, 146, 0.125), (182, 140, 0.15)], [36, 23, 3], 34)); A("shank", T([(240, 190, 0.03), (240, 260, 0.02), (240, 330, 0.02), (240, 380, 0.02)], [25, 24, 31, 40], 34)); [J(f"ring{i}", tube([np.array(at(x, y, z)) + (UP * math.cos(a) + unit(*(N * 0.55 + E * 0.83)) * math.sin(a)) * r * Q for a in np.linspace(0, 2 * math.pi, 33)], [0.0035] * 33, seg=8, per=2), "body", WEEDDK, "leaf") for i, (x, y, z, r) in enumerate(((228, 151, 0.080, 43), (212, 148, 0.107, 31)))]
    lf = lambda n, L, w, col=WEED, th=0.022: leaf(J, n, [at(*p) for p in L], w, "body", col, th)
    lf("topA", [(208, 132, 0.03), (172, 114, 0.03), (144, 76, 0.03)], 25); lf("topB", [(246, 120, 0.03), (232, 82, 0.03), (250, 52, 0.03), (242, 10, 0.03)], 17); lf("topC", [(272, 128, 0.06), (322, 104, 0.09), (364, 74, 0.10), (394, 24, 0.10)], 34); lf("lowA", [(222, 190, 0.06), (190, 204, 0.075), (154, 226, 0.075)], 18); lf("lowB", [(268, 188, 0.06), (302, 206, 0.085), (336, 214, 0.085)], 19); lf("topD", [(256, 126, 0.0), (290, 90, -0.05), (300, 46, -0.05)], 20, WEEDDK)
    # the arms of the anchor, rust at the ends
    LA = [(240, 384, 0.02), (186, 378, 0.02), (140, 352, 0.02), (112, 308, 0.02), (104, 262, 0.02), (112, 222, 0.02)]; RA = [(240, 384, 0.02), (300, 376, 0.02), (356, 344, 0.02), (398, 292, 0.02), (412, 232, 0.02), (412, 186, 0.02)]
    A("armL", T(LA, [46, 40, 33, 30, 25, 13], 32)); A("armR", T(RA, [46, 41, 36, 32, 27, 14], 32))
    for t, G in (("L", [(96, 196), (136, 246), (128, 258), (138, 270), (92, 262), (108, 236)]), ("R", [(420, 152), (428, 236), (372, 262), (384, 248), (366, 244), (404, 200)])): stone(b, "fluke" + t, [np.array(at(x, y, 0.02 + z)) for (x, y), zz in zip(G, (0.004, 0.02, 0.01, 0.01, 0.03, 0.03)) for z in (zz, -zz)], "body", RUST, RUSTLT, RUSTDK, 1)
    # weed trailing below
    for i, (L, r) in enumerate((([(118, 340, 0.03), (106, 372, 0.04), (110, 396, 0.045), (98, 422, 0.045)], 20), ([(176, 376, 0.05), (190, 420, 0.06), (202, 460, 0.06), (190, 494, 0.06)], 22), ([(236, 392, 0.05), (232, 450, 0.06), (252, 492, 0.06), (240, 546, 0.06)], 42), ([(286, 388, 0.05), (304, 430, 0.06), (290, 468, 0.06), (308, 516, 0.06)], 26), ([(330, 366, 0.05), (330, 404, 0.055), (322, 430, 0.055)], 20), ([(384, 326, 0.03), (396, 372, 0.045), (394, 412, 0.045), (410, 450, 0.045)], 26), ([(150, 366, -0.03), (150, 410, -0.045), (166, 446, -0.045)], 20), ([(210, 390, -0.03), (212, 450, -0.05), (196, 500, -0.05)], 28), ([(270, 390, -0.03), (276, 446, -0.05), (268, 486, -0.05)], 26), ([(346, 356, -0.03), (356, 404, -0.045), (344, 446, -0.045)], 22))): J(f"drip{i}", T(L, [r, r * 0.8, r * 0.5, 1][:len(L) - 1] + [1], 22), "body", WEED if i < 6 else WEEDDK, "leaf")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    zz = lambda P: 9 * np.abs(((X(P)[:, 1] / 15) % 1) * 2 - 1); b.paint(lambda P: smoothstep(-1.4, 1.4, 128 - X(P)[:, 0] + zz(P) - 0.55 * np.clip(X(P)[:, 1] - 320, 0, 99)) * (X(P)[:, 1] < 330), RUST, on=["armL"]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 0] - 366 + zz(P) - 0.2 * np.clip(X(P)[:, 1] - 300, 0, 99)) * (X(P)[:, 1] < 350), RUST, on=["armR"])
    for O in ([(158, 336), (178, 342), (170, 364), (152, 380)], [(184, 384), (196, 376), (204, 412), (186, 410)], [(262, 366), (276, 372), (276, 424), (256, 426)], [(288, 340), (308, 334), (296, 370)], [(328, 372), (346, 356), (354, 400), (334, 412)], [(210, 352), (222, 354), (212, 374)]): b.paint(poly(O, -9), RUST, on=["arm", "shank"])
    [b.paint(lambda P, x=x, y=y, r=r: smoothstep(1.3, -1.3, np.hypot((X(P)[:, 0] - x) / 0.8, X(P)[:, 1] - y) - r), DARK, on=["arm"]) for x, y, r in ((400, 278, 13), (410, 318, 17), (104, 276, 9), (114, 306, 11), (402, 240, 7))]; b.paint(lambda P: 0.45 * smoothstep(0.02, -0.08, dep(P)), WEEDDK, on=["bud", "shank"])
    b.build(voxel=0.007, smooth=4, band=0.0032, wband=0.036)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u_, v_):
        c_ = np.tile(srgb(GLASS), (len(u_), 1)); c_[(np.abs(u_) / 0.2 + np.abs(v_) / 0.92) < 1] = srgb(RED); return c_
    L_.eyes(b, k, B, [(at(345, 158, 0.1), N)], (0.055, 0.055), EYE, look, GLASS, rimwide=1.06, cut=(0.3, 0.35), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    dhelmise(*args())
