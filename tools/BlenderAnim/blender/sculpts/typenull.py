# Type: Null (No. 772) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/typenull.py -- <the export's Type: Null.glb> <out.glb>
# From its two pictures, turned about: a made beast wearing its own lock. An axe of a helm bolted over the head, a plank of a mask with one
# slit and crossed brackets behind it, a collar of grey strips, a dark hound's body, green talons before, paws scaled in
# violet behind and a fish's tail. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
STEEL, STEELLT, STEELDK, CLAY, CLAYLT, CLAYDK, DARK, DARKLT, DARKDK, GREEN, GREENLT, GREENDK, VIOLET, BLUE, WHITE, INK = "#A4A2A8", "#D4D2D8", "#6E6C74", "#C8967A", "#E6BEA6", "#8E6048", "#544A46", "#7A6E68", "#362E2C", "#4E8C74", "#80BCA2", "#2E5C4A", "#665690", "#2E64A6", "#EDEEF4", "#17131A"
B = L_.Short(275, 548, 0.00184, 0.86); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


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


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def typenull(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=DARK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    P3 = lambda G: [np.array(at(*p)) for p in G]
    A("chest", T([(320, 350, 0.0), (300, 392, 0.0)], [60, 58], 38)); A("body", T([(310, 372, 0.0), (250, 356, 0.0), (190, 344, 0.0), (160, 360, 0.0)], [58, 46, 45, 48], 40)); A("neck", T([(322, 340, 0.0), (344, 290, 0.0), (362, 250, 0.0)], [48, 38, 40], 32), "head"); A("core", ell(at(366, 252, 0.0), (48 * Q, 42 * Q, 46 * Q), sub=5), "head", CLAY)
    # the mask: a box about the face, cut for one eye; cheek plate, wheel with its cross
    stone(b, "brow", P3([(330, 208, z) for z in (0.066, -0.066)] + [(392, 204, z) for z in (0.066, -0.066)] + [(414, 236, z) for z in (0.046, -0.046)] + [(414, 252, z) for z in (0.046, -0.046)] + [(326, 252, z) for z in (0.086, -0.086)] + [(372, 236, z) for z in (0.092, -0.092)]), "head", CLAY, CLAYLT, CLAYDK, 2)
    stone(b, "jaw", P3([(330, 284, z) for z in (0.092, -0.092)] + [(338, 322, z) for z in (0.086, -0.086)] + [(424, 306, z) for z in (0.055, -0.055)] + [(434, 320, z) for z in (0.05, -0.05)] + [(384, 296, z) for z in (0.090, -0.090)] + [(352, 330, z) for z in (0.07, -0.07)] + [(326, 262, z) for z in (0.088, -0.088)]), "head", CLAY, CLAYLT, CLAYDK, 2); [stone(b, f"horn{s}", P3([(404, 208, 0.03 * s), (424, 230, 0.03 * s), (408, 230, 0.055 * s), (414, 214, 0.012 * s), (430, 196, 0.034 * s)]), "head", CLAY, CLAYLT, CLAYDK, 1) for s in (1, -1)]
    for s in (1, -1):
        o = np.array(at(328, 238, 0.088 * s)); d = unit(*(N * s * 0.94 - E * 0.25)); s_ = unit(*np.cross(d, UP)); u_ = np.cross(s_, d); J(f"wheel{s}", lathe(o - d * 12 * Q, d, [(0, 0), (31 * Q, 0), (31 * Q, 20 * Q), (24 * Q, 24 * Q), (22 * Q, 20 * Q), (0, 20 * Q)], seg=34), "head", CLAY, "shell"); [J(f"cross{s}{i}", hull([o + d * z * Q + (a_ * x * 16 + c_ * y * 5) * Q for x in (-1, 1) for y in (-1, 1) for z in (6, 11)], merge=1), "head", GREEN, "shell") for i, (a_, c_) in enumerate(((s_, u_), (u_, s_)))]
        # brackets like fletched darts
        for i, (p, q, z0, z1) in enumerate((((316, 262, 0.09), (206, 196, 0.11), 1, 1), ((322, 300, 0.09), (304, 362, 0.135), 1, 1), ((402, 316, 0.05), (462, 352, 0.075), 1, 1))):
            a_, c_ = np.array(at(p[0], p[1], p[2] * s)), np.array(at(q[0], q[1], q[2] * s)); v = unit(*(c_ - a_)); g_ = unit(*np.cross(v, N)); L_n = np.linalg.norm(c_ - a_); w = (15, 13, 12)[i]; pr = [(0.0, 0.8), (0.42, 0.62), (0.52, 1.35), (0.62, 0.6), (0.72, 1.5), (1.0, 0.03)] if i != 1 else [(0.0, 1.0), (0.45, 1.6), (0.62, 0.8), (1.0, 0.05)]
            for j, ((f0, w0), (f1, w1)) in enumerate(zip(pr, pr[1:])): stone(b, f"dart{s}{i}{j}", [a_ + v * L_n * f + g_ * w * k_ * w_ * Q + N * z * Q for f, w_ in ((f0, w0), (f1, w1)) for k_ in (-1, 1) for z in (-5, 5)], "head", CLAY, CLAYLT, CLAYDK, 1)
            J(f"gem{s}{i}", ell(a_ + v * L_n * (0.30 if i != 1 else 0.42) + N * s * 6 * Q, (9 * Q, 4 * Q, 6 * Q), sub=3), "head", GREEN, "shell")
    # the axe of a helm and the band that holds it
    stone(b, "blade", P3([(340, 82, 0.03), (340, 82, -0.03), (330, 190, 0.045), (330, 190, -0.045), (440, 92, 0.012), (440, 92, -0.012), (420, 158, 0.022), (420, 158, -0.022), (392, 206, 0.012), (392, 206, -0.012), (380, 150, 0.06), (380, 150, -0.06)]), "head", STEEL, STEELLT, STEELDK, 2); stone(b, "tip", P3([(436, 88, 0.013), (436, 88, -0.013), (418, 162, 0.022), (418, 162, -0.022), (474, 130, 0.006), (474, 130, -0.006), (468, 210, 0.0), (448, 164, 0.012), (448, 164, -0.012), (452, 104, 0.01), (452, 104, -0.01)]), "head", STEELLT, WHITE, STEELDK, 2)
    stone(b, "fletch", P3([(350, 88, 0.032), (350, 88, -0.032), (340, 186, 0.046), (340, 186, -0.046), (280, 72, 0.018), (280, 72, -0.018), (262, 186, 0.026), (262, 186, -0.026)]), "head", STEEL, STEELLT, STEELDK, 2); [stone(b, f"fletchb{i}", P3([(286, y0, 0.02), (286, y0, -0.02), (280, y1, 0.024), (280, y1, -0.024), (262, (y0 * 0.6 + y1 * 0.4) - 6, 0.014), (262, (y0 * 0.6 + y1 * 0.4) - 6, -0.014), (260, y1 - 4, 0.014), (260, y1 - 4, -0.014)]), "head", STEEL, STEELLT, STEELDK, 1) for i, (y0, y1) in enumerate(((74, 106), (112, 146), (152, 188)))]
    stone(b, "band", P3([(344, 100, 0.050), (344, 100, -0.050), (392, 108, 0.046), (392, 108, -0.046), (366, 206, 0.076), (366, 206, -0.076), (320, 194, 0.076), (320, 194, -0.076), (350, 150, 0.080), (350, 150, -0.080)]), "head", CLAY, CLAYLT, CLAYDK, 2)
    # the collar of strips
    o = np.array(at(338, 306, 0.0)); ax = unit(*(np.array(at(306, 380, 0.0)) - o)); s_ = N; u_ = np.cross(ax, s_)
    for j, (r0, r1, L, n_, z) in enumerate(((38, 84, 96, 13, 0), (46, 96, 78, 12, 0.24))):
        for i in range(n_): a = i * 2 * math.pi / n_ + z; v = s_ * math.cos(a) + u_ * math.sin(a); g_ = np.cross(ax, v); p = o - ax * 6 * Q; stone(b, f"strip{j}{i}", [p + v * (r + e) * Q + ax * h * Q + g_ * w * k_ * Q for r, h, w in ((r0, 0, 8), ((r0 + r1) / 2 + 10, L * 0.45, 15), (r1, L * (0.92 + 0.1 * (i % 2)), 17)) for k_ in (-1, 1) for e in (-3, 3)], "head", STEEL if j else STEELLT, STEELLT, STEELDK, 2)
    # talons before
    for t, L, FT, s in (("L", [(300, 398, 0.07), (238, 436, 0.09), (250, 486, 0.10)], ((214, 536, 0.09), (262, 546, 0.13), (304, 528, 0.12), (226, 524, 0.05)), 1), ("R", [(316, 398, -0.06), (356, 446, -0.08), (400, 498, -0.09)], ((380, 530, -0.06), (430, 534, -0.05), (472, 526, -0.08), (440, 512, -0.13)), -1)):
        A("leg" + t, T(L[:2], [48, 25], 28), "leg" + t); J("shin" + t, T([(L[1][0], L[1][1] - 6, L[1][2]), L[2]], [22, 15], 22), "leg" + t, GREEN, "scales"); [J(f"spur{t}{i}", T([(L[1][0] + (L[2][0] - L[1][0]) * f + 8, L[1][1] + (L[2][1] - L[1][1]) * f, L[1][2]), (L[1][0] + (L[2][0] - L[1][0]) * f + (26 if t == "R" else -22), L[1][1] + (L[2][1] - L[1][1]) * f - (16 if t == "R" else 4), L[1][2])], [11, 0.9], 14), "leg" + t, GREEN, "scales") for i, f in enumerate((0.15, 0.55, 0.9))]
        x, y, z = L[2]; [J(f"toe{t}{i}", T([(x, y, z), ((x + u) / 2, (y + v) / 2 - 8, (z + w) / 2), (u * 0.8 + x * 0.2, v * 0.86 + y * 0.14 - 4, w), (u, v, w)], [15, 13, 11, 1], 20), "leg" + t, GREEN, "scales") for i, (u, v, w) in enumerate(FT)]
    # paws behind, scutes of violet
    for t, L, s in (("L", [(172, 356, 0.05), (166, 400, 0.07), (130, 434, 0.07), (130, 500, 0.07)], 1), ("R", [(196, 360, -0.05), (206, 410, -0.07), (212, 450, -0.07), (214, 496, -0.07)], -1)):
        A("hind" + t, T(L, [48, 36, 22, 19], 28), "hind" + t); x, y, z = L[3]; A("paw" + t, ell(at(x + 12, y + 16, z), (32 * Q, 27 * Q, 17 * Q), sub=4), "hind" + t); [J(f"pad{t}{i}", ell(at(x + 20 + 5 * i, y + 20, z + 0.03 * (i - 1) * s + 0.02 * s), (17 * Q, 11 * Q, 13 * Q), sub=3), "hind" + t, DARK, "fur") for i in range(3)]
        G = (((148, 336), (142, 356), (142, 376), (124, 452), (124, 470)) if t == "L" else ((196, 446), (198, 464))); [J(f"scute{t}{i}", ell(at(gx, gy, z + 0.024 * s), (15 * Q, 14 * Q, 12 * Q), sub=3), "hind" + t, VIOLET, "scales") for i, (gx, gy) in enumerate(G)]
    # the tail of a fish
    pad(b, B, "fin", MX(soft([(100, 238), (150, 270), (180, 310), (188, 342), (160, 344), (120, 372), (92, 384), (112, 346), (104, 316), (92, 276)], 1)), 0.0, WHITE, "tail", thick=0.022, fields=[(MX([(108, 262), (128, 292), (140, 326), (134, 330), (122, 296), (104, 270)]), STEEL)]); J("finb", T([(84, 224, 0.0), (120, 250, 0.0), (156, 286, 0.0), (176, 326, 0.0), (180, 350, 0.0)], [1.5, 9, 13, 15, 15], 20), "tail", BLUE, "scales"); J("finc", T([(178, 346, 0.0), (140, 362, 0.0), (104, 384, 0.0), (82, 384, 0.0)], [13, 9, 7, 1], 18), "tail", BLUE, "scales"); [J(f"barb{i}", T([(x, y, 0.0), (u, v, 0.0)], [9, 0.9], 12), "tail", BLUE, "scales") for i, (x, y, u, v) in enumerate(((122, 252, 134, 236), (150, 280, 164, 264), (170, 312, 186, 300)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    b.paint(lambda P: 0.4 * smoothstep(390, 440, X(P)[:, 1]), DARKDK, on=["body", "chest", "hind", "leg"]); b.paint(poly([(346, 252), (398, 236), (416, 252), (412, 288), (380, 300), (350, 288)], -9), INK, on=["core"]); b.paint(lambda P: 0.35 * np.exp(-((X(P)[:, 0] - 200) / 40) ** 2 - ((X(P)[:, 1] - 306) / 12) ** 2), DARKLT, on=["body"])
    b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.95, -0.55), (0.0, 0.1), (0.95, 0.65), (0.95, 0.0), (0.4, -0.7), (-0.4, -0.95)]
    def look(u_, v_):
        c = np.tile(srgb("#D8DCE8"), (len(u_), 1)); c[np.hypot((u_ + 0.05) / 0.42, (v_ + 0.12) / 0.6) < 1] = srgb("#7C8AA8"); c[np.hypot((u_ + 0.05) / 0.18, (v_ + 0.12) / 0.32) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(384, 270, 0.0), N * 0.92 + E * 0.4), (at(384, 270, 0.0), -N * 0.92 + E * 0.4)], (0.033, 0.030), EYE, look, "#6A6470", rimwide=1.0, cut=(0.2, 0.3), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    typenull(*args())
