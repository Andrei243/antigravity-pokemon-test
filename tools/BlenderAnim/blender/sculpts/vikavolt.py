# Vikavolt (No. 738) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/vikavolt.py -- <the export's Vikavolt.glb> <out.glb>
# From its two pictures: a rail gun with a beetle to fly it. Two long jaws toothed along the inside and trimmed in yellow, a faceted
# brow over a hard gold glare, wing cases thrown up like fins and clear round wings spread behind them. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
TEAL, TEALLT, TEALDK, YEL, YELLT, YELDK, ORANGE, ORANGEDK, DARK, DARKLT, WING, WINGDK, WHITE, INK = "#2C6A80", "#5C9CB2", "#184456", "#F0D84A", "#FBF09A", "#B89C1E", "#DE7C40", "#A24E1E", "#46424A", "#6E6A74", "#D8DEEC", "#A4AEC8", "#F4F4F6", "#17131A"
B = L_.Short(282, 520, 0.00185, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def vikavolt(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=DARK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("face", ell(at(255, 300, 0.06), (54 * Q, 46 * Q, 42 * Q), sub=5), "head", ORANGE); A("thorax", T([(258, 270, 0.0), (276, 220, -0.07), (296, 176, -0.14)], [62, 58, 50], 38)); A("abdomen", T([(290, 190, -0.12), (308, 154, -0.20), (318, 130, -0.27)], [50, 44, 22], 36), c=WING)
    P3 = lambda G: [np.array(at(*p)) for p in G]
    # brow and helm in facets
    stone(b, "helm", P3([(258, 212, 0.045), (194, 250, 0.05), (330, 242, 0.05), (200, 284, 0.085), (324, 274, 0.085), (230, 262, 0.125), (292, 258, 0.125), (262, 286, 0.155), (260, 230, 0.10), (214, 270, 0.02), (312, 262, 0.02), (262, 250, -0.02)]), "head", TEAL, TEALLT, TEALDK, 3); [stone(b, f"brow{i}", P3(G), "head", TEAL, TEALLT, TEALDK, 2) for i, G in enumerate(([(262, 296, 0.152), (214, 276, 0.115), (200, 266, 0.07), (222, 262, 0.12), (250, 272, 0.14), (216, 270, 0.06)], [(262, 296, 0.152), (306, 270, 0.115), (322, 260, 0.07), (300, 256, 0.12), (272, 270, 0.14), (306, 264, 0.06)]))]
    # the jaws: a spur out to the side, then the long blade, yellow on its outer face, toothed within
    for t, w, SP, BL, TT in (("L", -1, [(212, 306, 0.09), (132, 280, 0.05), (180, 330, 0.10), (218, 330, 0.12), (200, 296, 0.04)], [(178, 316), (222, 318), (214, 360), (176, 500), (168, 500)], ((214, 356), (206, 398), (198, 440))), ("R", 1, [(300, 304, 0.09), (392, 326, 0.05), (330, 332, 0.10), (294, 332, 0.12), (316, 294, 0.04)], [(334, 326), (292, 322), (284, 364), (208, 510), (218, 514)], ((280, 362), (262, 404), (238, 446)))):
        stone(b, "spur" + t, P3(SP), "head", TEAL, TEALLT, TEALDK, 2); d0 = lambda y: 0.115 + 0.00042 * (y - 316); a, i_, c, q, z = BL; stone(b, "jaw" + t, P3([(*a, 0.075), (*i_, 0.09), (*a, 0.125), (*i_, 0.145), (*c, d0(360) - 0.03), (*c, d0(360) + 0.03), (*q, d0(500) - 0.014), (*q, d0(500) + 0.014), (*z, d0(500) - 0.014), (*z, d0(500) + 0.010)]), "head", TEAL, TEALLT, TEALDK, 2)
        stone(b, "trim" + t, P3([(a[0] - 4 * -w * -1, a[1] - 8, 0.095), (a[0] + 34 * -w, a[1] + 6, 0.150), (a[0] + 4 * w, a[1] - 14, 0.132), (z[0] + (3 if w < 0 else 2), 482 if w < 0 else 494, d0(490) + 0.016), (z[0] - 2 * -w, 478 if w < 0 else 490, d0(490) - 0.01), (a[0] + 22 * -w, a[1] + 40, 0.152)]), "head", YEL, YELLT, YELDK, 1); stone(b, "tipe" + t, P3([(z[0] - 6, z[1] - 10, d0(500)), (q[0] + 8, q[1] - 10, d0(500)), (z[0] - 10, z[1] + 6, d0(500) + 0.004), (q[0] + 12, q[1] + 8, d0(500) + 0.004), ((z[0] + q[0]) / 2, z[1] - 4, d0(500) + 0.024), ((z[0] + q[0]) / 2, z[1] - 4, d0(500) - 0.018)]), "head", TEAL, TEALLT, TEALDK, 1); stone(b, "trimb" + t, P3([(SP[1][0] - 2 * -w * -1, SP[1][1] + 2, 0.06), (SP[2][0] - 14 * -w * -1, SP[2][1] - 10, 0.122), (SP[0][0] - 12 * -w, SP[0][1] + 6, 0.135), (SP[2][0] + 6 * -w, SP[2][1] + 2, 0.128), (SP[2][0], SP[2][1] - 8, 0.09)]), "head", YEL, YELLT, YELDK, 1)
        for j, (x, y) in enumerate(TT): stone(b, f"tooth{t}{j}", P3([(x + 4 * w, y - 12, d0(y) - 0.012), (x + 4 * w, y - 12, d0(y) + 0.02), (x + 2 * w, y + 14, d0(y) + 0.02), (x + 2 * w, y + 14, d0(y) - 0.012), (x - 16 * w, y + 4, d0(y) + 0.006)]), "head", TEAL, TEALLT, TEALDK, 1)
    # wing cases
    stone(b, "caseL", P3([(192, 48, -0.02), (168, 96, 0.0), (166, 172, 0.02), (196, 236, 0.035), (240, 182, 0.05), (214, 104, 0.03), (196, 180, 0.075), (188, 100, 0.03), (206, 170, -0.02), (190, 70, -0.03)]), "wingL", TEAL, TEALLT, TEALDK, 3); stone(b, "caseR", P3([(454, 86, -0.02), (408, 112, 0.0), (326, 194, 0.05), (336, 254, 0.035), (392, 212, 0.02), (440, 142, 0.0), (356, 210, 0.078), (430, 118, 0.02), (360, 196, -0.02), (444, 100, -0.03)]), "wingR", TEAL, TEALLT, TEALDK, 3)
    # the clear wings, ribbed; the legs
    WL = soft([(272, 200), (244, 176), (160, 186), (92, 202), (40, 214), (66, 186), (116, 158), (176, 142), (236, 142), (282, 156)], 1); WR = soft([(290, 196), (330, 178), (400, 210), (470, 254), (522, 290), (504, 248), (462, 202), (404, 164), (340, 144), (292, 156)], 1); rb = lambda p, q: ([p, (q[0] - 2, q[1] - 3), (q[0] + 2, q[1] + 3)], WINGDK)
    pad(b, B, "wingL", WL, lambda u, v: -0.10 - 0.00012 * (280 - u), WING, "wingL", thick=0.012, fields=[rb((276, 180), (60, 204)), rb((276, 176), (100, 172)), rb((272, 168), (170, 146))]); pad(b, B, "wingR", WR, lambda u, v: -0.10 - 0.00012 * (u - 280), WING, "wingR", thick=0.012, fields=[rb((290, 180), (508, 280)), rb((290, 174), (480, 224)), rb((292, 168), (400, 164))])
    for i, L in enumerate(([(210, 238, -0.03), (184, 268, -0.01), (170, 306, 0.0), (152, 330, 0.004)], [(236, 226, -0.09), (208, 252, -0.09), (184, 284, -0.08), (170, 302, -0.07)], [(316, 252, -0.02), (344, 282, 0.0), (352, 330, 0.01), (346, 372, 0.012)], [(322, 236, -0.08), (356, 262, -0.08), (376, 300, -0.07), (388, 334, -0.06)])): J(f"leg{i}", T(L[:3], [12, 13, 11], 20), "body", DARK, "shell"); J(f"shoe{i}", T([L[2], ((L[2][0] + L[3][0]) / 2, (L[2][1] + L[3][1]) / 2, L[3][2] + 0.006), L[3]], [11.5, 9, 0.9], 18), "body", WHITE, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(1.2, -1.2, np.abs(X(P)[:, 1] - 168 + 0.2 * (X(P)[:, 0] - 306)) - 6), YEL, on=["abdomen"]); b.paint(lambda P: smoothstep(1.2, -1.2, np.abs(X(P)[:, 1] - 148 + 0.2 * (X(P)[:, 0] - 306)) - 4), YEL, on=["abdomen"]); b.paint(lambda P: 0.45 * smoothstep(316, 340, X(P)[:, 1]), ORANGEDK, on=["face"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(234, 322), (246, 330), (256, 326), (268, 330), (282, 320)], [(256, 326), (256, 338)]], 0.0, "head", 0.003)
    b.build(voxel=0.0068, smooth=4, band=0.0032, wband=0.034)
    EYE = [(-0.98, -0.75), (-0.2, -0.05), (0.98, 0.85), (0.9, 0.0), (0.45, -0.75), (-0.2, -0.95)]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); c[(v > -0.2 + 0.7 * u) & (v < 0.05 + 0.75 * u)] = srgb(INK); c[np.hypot((u - 0.1) / 0.16, (v + 0.12) / 0.26) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(286, 306, 0.1), N * 0.94 + E * 0.28), (at(224, 308, 0.1), N * 0.94 - E * 0.30)], (0.043, 0.036), EYE, look, ORANGE, rimwide=1.08, cut=(0.2, 0.3), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    vikavolt(*args())
