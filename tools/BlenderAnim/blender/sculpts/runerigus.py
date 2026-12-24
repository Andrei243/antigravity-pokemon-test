# Runerigus (No. 867) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/runerigus.py -- <the export's Runerigus.glb> <out.glb>
# From its two pictures: a curse that picked up its own tablet. Slabs of pale stone cut to a crooked figure, each with its line of red paint,
# one violet eye in a painted face, black fingers and a black cord that ties the loose pieces on. In the picture's pixels
# (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
STONE_, STONELT, STONEDK, RED, DARK, DARKLT, VIOLET, VIOLETLT, INK = "#C6B8B8", "#E4DADA", "#8E7E80", "#E0383A", "#4A4C52", "#6C6E76", "#8E54D0", "#C8A0F4", "#17131A"
B = L_.Short(280, 548, 0.0021, 0.74); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def runerigus(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=STONE_: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    from sculptkit import slab
    def plate(n, O, d0, d1, bone, sk=(6, 4)):
        """A slab of stone: its painted face, its bevelled back, a dark rim behind."""
        c = np.mean(O, axis=0); m_ = len(O); lay = [np.array([at(c[0] + (x - c[0]) * f + g_ * sk[0], c[1] + (y - c[1]) * f + g_ * sk[1], d) for x, y in O]) for f, d, g_ in ((0.94, d1, 0), (1.0, d1 - 0.012, 0), (1.0, d0 + 0.012, 1), (0.94, d0, 1))]; V, F, K = [], [], []; L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
        def face(P):
            q = np.cross(P[1] - P[0], P[2] - P[0]); a = float(np.clip(q @ L / max(1e-12, np.linalg.norm(q)), -1, 1)); i0 = len(V); V.extend(P); F.append(list(range(i0, i0 + len(P)))); K.extend([srgb(STONE_) * (1 - abs(a)) + srgb(STONELT if a > 0 else STONEDK) * abs(a)] * len(P))
        vol = sum(O[i][0] * O[(i + 1) % m_][1] - O[(i + 1) % m_][0] * O[i][1] for i in range(m_)); s_ = 1 if vol < 0 else -1; idx = list(range(m_))[::s_]; ctr = [lay[0].mean(0), lay[3].mean(0)]
        from mathutils.geometry import tessellate_polygon as tess
        T_ = tess([[Vector((x, y, 0)) for x, y in O]])
        for t in T_:
            for g_, w in ((0, N), (3, -N)):
                P = [lay[g_][i] for i in t]; P = P if np.cross(P[1] - P[0], P[2] - P[0]) @ w > 0 else P[::-1]; face(P)
        for a_ in range(3):
            for i in range(m_): j = (i + 1) % m_; P = [lay[a_][i], lay[a_][j], lay[a_ + 1][j], lay[a_ + 1][i]]; P = P if s_ < 0 else P[::-1]; face(P)
        b.add(n, (np.array(V), F), None, bone, tint=np.array(K), fuse=False, surface="shell")
    from mathutils import Vector
    red = lambda n, L, d, bone, r=2.7: J(n, T([(x, y, d) for x, y in L], [r] * len(L), 8), bone, RED, "skin"); cord = lambda n, L, R, bone: J(n, T(L, R, 18), bone, DARK, "skin")
    # neck, trunk and foot: one crooked spine of slabs
    plate("neckb", [(262, 252), (300, 240), (336, 246), (352, 268), (340, 298), (352, 330), (338, 372), (240, 364), (258, 330), (274, 300)], -0.10, 0.035, "body"); plate("trunk", [(240, 362), (338, 370), (372, 424), (360, 484), (318, 532), (245, 530), (210, 486), (256, 484), (275, 458), (268, 432), (232, 430)], -0.09, 0.055, "body")
    for i, L in enumerate(([(252, 384), (276, 398), (318, 390), (334, 384)], [(236, 420), (268, 418), (310, 404), (346, 410)], [(258, 366), (272, 384), (290, 414)], [(290, 420), (306, 440), (306, 468), (292, 496), (262, 512), (236, 512)], [(328, 398), (344, 430), (342, 468), (324, 500), (294, 520), (262, 524)], [(306, 446), (344, 440)], [(306, 470), (340, 478)], [(292, 496), (314, 512)], [(262, 512), (258, 526)])): red(f"rune{i}", L, 0.057, "body")
    # the face
    plate("face", [(150, 278), (206, 238), (300, 272), (297, 328), (256, 357), (178, 326)], 0.045, 0.165, "body", (10, 6)); A("socket", ell(at(228, 281, 0.158), (25 * Q, 10 * Q, 13 * Q), sub=5), "body", DARK)
    for i, L in enumerate(([(178, 316), (184, 302), (174, 290), (170, 274), (182, 262), (198, 266), (210, 256), (234, 258), (258, 272), (266, 290), (280, 292), (284, 280)], [(284, 280), (290, 296), (280, 306), (262, 304), (236, 300), (204, 302), (192, 310), (196, 328)], [(200, 304), (210, 315), (220, 304), (230, 315), (240, 304), (250, 314), (260, 305)], [(200, 318), (230, 318), (264, 316)], [(222, 344), (244, 346), (250, 336), (240, 328), (228, 330)])): red(f"paint{i}", L, 0.168, "body")
    J("chin", ell(at(280, 346, 0.050), (24 * Q, 20 * Q, 18 * Q), sub=4), "body", DARK, "skin")
    # the left arm, the loose hand, the loose stone
    plate("armA", [(42, 346), (100, 302), (156, 278), (172, 300), (166, 330), (134, 332), (130, 364), (70, 380), (44, 376)], 0.01, 0.105, "armL"); [red(f"armr{i}", L, 0.107, "armL") for i, L in enumerate(([(54, 352), (104, 316), (156, 292)], [(72, 362), (104, 336), (160, 316)], [(84, 332), (94, 346)], [(108, 316), (118, 332)], [(134, 304), (140, 324)]))]
    for i, (x, y, u, v) in enumerate(((56, 374, 52, 398), (80, 376, 82, 398), (104, 370, 112, 392), (134, 336, 152, 352))): cord(f"fingA{i}", [(x, y, 0.055), ((x + u) / 2, (y + v) / 2, 0.062), (u, v, 0.066)], [10, 10, 9], "armL")
    plate("armB", [(396, 236), (470, 238), (500, 290), (502, 334), (420, 328), (424, 290), (396, 282)], 0.0, 0.10, "body"); [red(f"armbr{i}", L, 0.102, "body") for i, L in enumerate(([(404, 246), (440, 250), (462, 272), (470, 304)], [(404, 262), (428, 266), (444, 286), (448, 306)], [(440, 250), (432, 268)], [(464, 276), (446, 290)]))]
    for i, (x, y, u, v) in enumerate(((422, 324, 408, 346), (444, 330, 444, 358), (468, 332, 472, 360), (494, 330, 512, 342))): cord(f"fingB{i}", [(x, y, 0.045), ((x + u) / 2, (y + v) / 2, 0.055), (u, v, 0.060)], [10, 10, 9], "body")
    plate("loose", [(380, 450), (402, 412), (448, 408), (467, 440), (452, 482), (404, 490)], 0.0, 0.09, "armR"); [red(f"looser{i}", L, 0.092, "armR") for i, L in enumerate(([(414, 474), (406, 450), (418, 428), (440, 424), (452, 436), (444, 450), (432, 446)], [(406, 450), (396, 442)], [(430, 476), (424, 460), (430, 446)]))]
    cord("ropeB", [(400, 260, 0.03), (376, 260, 0.02), (376, 286, 0.0), (364, 304, -0.02), (334, 314, -0.03)], [6, 6, 6, 6, 8], "body"); cord("ropeT", [(428, 482, 0.045), (438, 510, 0.075), (412, 542, 0.095), (350, 536, 0.105), (258, 510, 0.105), (188, 530, 0.10), (140, 532, 0.09), (130, 512, 0.08), (150, 504, 0.06), (184, 514, 0.02), (216, 494, 0.0)], [12, 8, 7, 7, 7, 7, 7, 7, 6.5, 6.5, 7], "tail")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.build(voxel=0.0060, smooth=3, band=0.0028, wband=0.030)
    EYE = [(-0.98, 0.0), (-0.5, 0.62), (0.0, 0.85), (0.5, 0.62), (0.98, 0.0), (0.5, -0.62), (0.0, -0.85), (-0.5, -0.62)]
    def look(u, v):
        c = np.tile(srgb(VIOLET), (len(u), 1)); c[np.hypot(u / 0.62, (v + 0.2) / 0.7) < 1] = srgb(VIOLETLT); c[np.hypot(u / 0.13, v / 0.62) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(228, 281, 0.17), N)], (0.034, 0.024), EYE, look, DARKLT, rimwide=1.0, cut=(0.25, 0.25), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    runerigus(*args())
