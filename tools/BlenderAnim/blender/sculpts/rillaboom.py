# Rillaboom (No. 812) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rillaboom.py -- <the export's Rillaboom.glb> <out.glb>
# From its two pictures: a gorilla that is all shoulders. Arms like tree trunks planted on their knuckles before it, in
# cuffs of great torn leaves; a small dark face with an orange muzzle, a scowl of a pale brow and a curl of vine, deep in
# a mane of pointed leaves with a fold down each; the pale breast and scars. Short bent legs far behind the fists. Laid
# out in the picture's pixels (512) on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted
HIDE, HIDELT, HIDEDK, FACE, CREAM, CREAMDK, GREEN, GREENDK, GREENLT, ORANGE, ORANGEDK, INK = "#5A484A", "#75605F", "#3E3134", "#2C2628", "#B4A48E", "#8C7E6C", "#1E8A4A", "#14693A", "#36A75E", "#EE7A34", "#C4562A", "#1A1618"
B = L_.Short(256, 502, 0.00155, 0.95); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def leaf(b, name, p, d, face, L, W, bone, colour):
    """A stiff leaf with a fold down its middle: p its root, d the way it points, face the way its fold stands up."""
    p, d = np.array(p, float), unit(*d); f = unit(*(np.array(face) - d * (np.array(face) @ d))); s = np.cross(d, f); h = W * 0.42
    b.add(name, hull([p - s * W * 0.55, p + s * W * 0.55, p + d * L * 0.38 - s * W, p + d * L * 0.38 + s * W, p + d * L * 0.42 + f * h, p + f * h * 0.8, p + d * L * 0.4 - f * h * 0.5, p - f * h * 0.4, p + d * L], merge=2), colour, bone, fuse=False, surface="leaf")


def rillaboom(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=HIDE: b.add(n, s, c, bone)
    # the trunk
    A("chest", ell(at(262, 214, 0.0), (92 * Q, 84 * Q, 66 * Q), sub=5)); A("belly", tube([at(268, 250, 0.0), at(278, 300, -0.02), at(272, 346, -0.05)], [76 * Q, 62 * Q, 56 * Q], seg=32, per=8))
    # the legs, far behind the fists
    A("legL", tube([at(246, 344, -0.06), at(214, 372, -0.04), at(208, 410, -0.06), at(220, 444, -0.075)], [48 * Q, 42 * Q, 34 * Q, 28 * Q], seg=24, per=8), "legL"); A("legR", tube([at(308, 344, -0.1), at(336, 374, -0.12), at(350, 412, -0.15), at(352, 444, -0.16)], [48 * Q, 42 * Q, 33 * Q, 27 * Q], seg=24, per=8), "legR")
    for t, bn, L in (("L", "legL", ((222, 452, -0.07), (196, 464, -0.03), (164, 468, -0.01))), ("R", "legR", ((354, 454, -0.16), (372, 468, -0.12), (386, 472, -0.09)))):
        A("foot" + t, tube([at(*p) for p in L], [29 * Q, 24 * Q, 14 * Q], seg=22, per=8), bn, CREAM); p = np.array(at(*L[2]))
        for i in range(4):
            A(f"toe{t}{i}", ell(p + E * (i - 1.2) * 14 * Q * (1 if t == "L" else 0.8) + N * (0.018 - 0.004 * abs(i - 1.5)) + UP * (-3 * Q), (10 * Q, 10 * Q, 10 * Q)), bn, CREAM)
    # the arms
    A("armL", tube([at(172, 186, 0.0), at(144, 208, 0.03), at(136, 262, 0.07), at(124, 320, 0.11), at(104, 392, 0.14)], [50 * Q, 45 * Q, 35 * Q, 44 * Q, 38 * Q], seg=28, per=9), "armL"); A("armR", tube([at(350, 178, -0.01), at(378, 206, 0.02), at(388, 256, 0.07), at(408, 316, 0.115), at(420, 392, 0.14)], [52 * Q, 48 * Q, 41 * Q, 50 * Q, 42 * Q], seg=28, per=9), "armR")
    HANDS = (("L", "armL", (90, 432, 0.145), (42, 40), [((74, 462), (52, 484)), ((88, 468), (72, 492)), ((102, 466), (94, 492))], ((116, 432), (138, 462))), ("R", "armR", (428, 432, 0.15), (47, 42), [((396, 470), (398, 494)), ((420, 474), (426, 496)), ((444, 474), (452, 494)), ((462, 466), (472, 488))], ((386, 430), (346, 460))))
    for t, bn, c, (rx, rz), FG, th in HANDS:
        A("palm" + t, ell(at(*c), (rx * Q, 34 * Q, rz * Q), sub=5), bn, CREAM)
        for i, (p, e) in enumerate(FG):
            A(f"fing{t}{i}", tube([at(*c), at(*p, c[2] + 0.026), at(*e, c[2] + 0.012)], [16 * Q, 14.5 * Q, 11.5 * Q], seg=16, per=7), bn, CREAM)
        A("thumb" + t, tube([at(*th[0], c[2] + 0.02), at((th[0][0] + th[1][0]) / 2, (th[0][1] + th[1][1]) / 2 - 3, c[2] + 0.035), at(*th[1], c[2] + 0.036)], [16 * Q, 15 * Q, 12 * Q], seg=16, per=6), bn, CREAM)
    # the cuffs: two rings of leaves about each forearm
    for t, bn, p0, p1, r in (("L", "armL", at(125, 316, 0.108), at(102, 396, 0.14), 45 * Q), ("R", "armR", at(407, 312, 0.112), at(422, 396, 0.145), 51 * Q)):
        p0, p1 = np.array(p0), np.array(p1); ax = unit(*(p1 - p0)); u = unit(*np.cross(ax, N)); v = np.cross(u, ax)
        A("sleeve" + t, tube([p0 - ax * 6 * Q, p0 + ax * 28 * Q, p0 + ax * 62 * Q], [r * 1.05, r * 1.16, r * 1.24], seg=30, per=6), bn, GREEN)
        for i in range(9):
            a = 2 * math.pi * (i + 0.5) / 9; q = u * math.cos(a) + v * math.sin(a); leaf(b, f"cuff{t}{i}", p0 + ax * 40 * Q + q * r * 1.06, ax + q * 0.42, q, (76 + 10 * (i % 2)) * Q, 27 * Q, bn, (GREEN, GREENDK, GREENLT)[i % 3])
    # the head and its muzzle, the ears
    A("skull", ell(at(228, 132, 0.10), (50 * Q, 46 * Q, 46 * Q), sub=5), "head", FACE); A("nape", tube([at(244, 150, 0.03), at(232, 140, 0.09)], [62 * Q, 48 * Q], seg=24), "head", FACE); A("muzzle", ell(at(223, 166, 0.158), (25 * Q, 21 * Q, 28 * Q), sub=5), "head", ORANGE); A("browL", tube([at(196, 119, 0.158), at(212, 116, 0.172), at(228, 126, 0.176)], [9 * Q, 11 * Q, 9 * Q], seg=16), "head", CREAM); A("browR", tube([at(262, 116, 0.15), at(246, 114, 0.168), at(230, 126, 0.176)], [9 * Q, 11 * Q, 9 * Q], seg=16), "head", CREAM); A("sprig", tube([at(229, 122, 0.176), at(230, 104, 0.168)], [9 * Q, 4 * Q], seg=12), "head", CREAM)
    for i, (x, s, d) in enumerate(((180, -1, 0.118), (276, 1, 0.142))):
        k.add(f"ear{i}", hull([np.array(at(*p)) for p in ((x, 146, d), (x, 118, d), (x + s * 14, 114, d), (x + s * 30, 116, d - 0.012), (x + s * 12, 152, d), (x + s * 6, 130, d + 0.018))], merge=3), FACE, "head", fuse=False, surface="fur"); k.add(f"earin{i}", hull([np.array(at(*p)) for p in ((x + s * 5, 138, d + 0.014), (x + s * 14, 122, d + 0.012), (x + s * 25, 119, d - 0.001), (x + s * 12, 143, d + 0.007), (x + s * 12, 130, d + 0.019))], merge=3), "#4A3E40", "head", fuse=False, surface="fur")
    # the mane: a dark heart, then leaves over it in rows, each pointing away from the crown
    c = np.array(at(256, 106, 0.022)); R = np.array((106 * Q, 98 * Q, 74 * Q)); A("mane", ell(c, tuple(R * 0.9), sub=5), "head", GREENDK); crown = np.array(at(250, 74, 0.09)); n = 0; J = 74
    for i in range(J):
        z = 1 - 1.72 * (i + 0.5) / J; a = i * 2.39996; r = math.sqrt(max(0, 1 - z * z)); w = np.array((r * math.cos(a), r * math.sin(a), z)); p = c + w * R * 0.92; X, dd = B.back(p[None]); X, dd = X[0], dd[0]
        if dd > 0.045 and 160 < X[0] < 306 and X[1] > 80:
            continue
        o = unit(*(w / R)); e = p - crown; e = e - o * (e @ o); e = unit(*e) if np.linalg.norm(e) > 1e-4 else UP; leaf(b, f"mane{n}", p - o * 6 * Q, e * 0.92 + o * 0.5 + UP * (-0.12), o, (50 + 9 * (i % 3)) * Q, (24 + 3 * (i % 2)) * Q, "head", (GREEN, GREENDK, GREENLT, GREEN)[i % 4]); n += 1
    for i, (x, y, d, ex, ey, L, W, cc) in enumerate(((200, 74, 0.128, -0.45, 1, 36, 23, GREEN), (262, 72, 0.13, 0.4, 1, 36, 23, GREENLT), (176, 90, 0.108, -0.8, 1, 46, 24, GREENLT), (300, 86, 0.1, 0.8, 1, 48, 26, GREEN), (160, 126, 0.09, -0.1, 1, 66, 22, GREEN), (318, 124, 0.075, 0.08, 1, 74, 27, GREEN), (334, 110, 0.06, 0.35, 1, 66, 27, GREENDK), (150, 118, 0.07, -0.35, 1, 58, 24, GREENDK), (231, 62, 0.12, 0.0, 1, 36, 25, GREENDK), (352, 128, 0.02, 0.7, 1, 60, 26, GREEN))):
        leaf(b, f"fringe{i}", at(x, y, d), E * ex - UP * ey + N * 0.22, N + UP * 0.2, L * Q, W * Q, "head", cc)
    b.add("vine", outward(tube([at(*p) for p in ((222, 74, 0.145), (208, 82, 0.172), (206, 100, 0.186), (216, 118, 0.2), (232, 138, 0.208), (248, 156, 0.212), (252, 170, 0.212), (242, 178, 0.212), (233, 170, 0.212), (238, 161, 0.214), (243, 167, 0.215))], [q * Q for q in (3, 5, 5.6, 5.6, 5.4, 5.2, 5, 5, 4.6, 4, 3)], seg=14, per=8)), GREENLT, "head", fuse=False, surface="leaf")
    # leaves at its waist and down its back
    for i, (x, y, d, ex, ey, L, W, ff) in enumerate(((228, 304, 0.06, 0.9, 0.7, 48, 20, N), (352, 302, 0.05, -1.0, 0.6, 50, 20, N), (232, 236, -0.08, -0.3, 1, 74, 30, -N), (270, 230, -0.095, 0, 1, 80, 32, -N), (310, 236, -0.088, 0.3, 1, 74, 30, -N), (252, 292, -0.105, -0.1, 1, 60, 26, -N), (292, 292, -0.105, 0.1, 1, 60, 26, -N), (190, 246, -0.02, -0.1, 1, 54, 22, -E))):
        leaf(b, f"waist{i}", at(x, y, d), E * ex - UP * ey + (N * 0.12 if ff is N else -N * 0.2), ff, L * Q, W * Q, "body", (GREEN, GREENDK, GREENLT)[i % 3])
    # the breast, the scars, the shoulders
    b.paint(lambda P: 0.55 * smoothstep(0.02, -0.07, P @ N) , HIDEDK, on=["chest", "belly", "leg", "arm"]); X = lambda P: B.back(P)[0]
    b.paint(painted(B, [(177, 206), (200, 214), (224, 222), (242, 246), (246, 218), (254, 238), (268, 218), (272, 224), (306, 214), (340, 206), (338, 240), (326, 264), (300, 274), (274, 268), (256, 266), (236, 272), (208, 272), (188, 250)], ease=False), CREAM, on=["chest", "belly"])
    for O in ([(222, 278), (246, 286), (266, 300), (254, 302), (270, 314), (248, 312), (238, 298)], [(338, 278), (316, 288), (292, 300), (304, 303), (290, 316), (316, 312), (326, 298)]):
        b.paint(painted(B, O, ease=False), CREAM, on=["chest", "belly"])
    for O, t in (([(120, 176), (134, 160), (152, 164), (146, 182), (134, 190), (122, 206), (116, 194)], "armL"), ([(350, 164), (372, 170), (386, 158), (400, 178), (402, 206), (390, 190), (376, 200), (364, 186)], "armR")):
        b.paint(painted(B, O, ease=False), CREAM, on=[t, "chest"])
    b.paint(lambda P: 0.5 * smoothstep(0.1, 0.06, P[:, 2]), CREAMDK, on=["palm", "fing", "foot", "toe"]); b.paint(lambda P: smoothstep(1.15, 0.85, np.hypot((X(P)[:, 0] - 222) / 13, (X(P)[:, 1] - 143) / 5)) * (P @ N > 0.12), INK, on=["muzzle", "skull"])
    tree = b.skin(0.0062, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(201, 172), (212, 171), (226, 173), (244, 172)]], 0.1, "head", 0.0014)
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.035)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.8)
    EYE = [(-1.0, -0.25), (0.0, 0.32), (1.0, 0.95), (1.0, 0.05), (0.4, -0.7), (-0.5, -0.8)]
    def look(u, v):
        cc = np.tile(srgb("#F6F1EA"), (len(u), 1)); q = np.hypot((u + 0.0) / 0.5, (v + 0.12) / 0.62); cc[q < 1] = srgb("#EE7432"); cc[q < 0.42] = srgb(INK); return cc
    L_.eyes(b, k, B, [(at(251, 133, 0.12), N * 0.96 + E * 0.24), (at(206, 134, 0.13), N * 0.96 - E * 0.2)], (0.0245, 0.019), EYE, look, FACE, rimwide=1.1, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    rillaboom(*args())
