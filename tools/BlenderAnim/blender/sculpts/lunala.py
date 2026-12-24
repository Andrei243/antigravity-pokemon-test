# Lunala sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lunala.py -- <the export's Lunala.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View; solgaleo.py's flat, roll
# and line): a bat whose wings close round it like the horns of the moon. Two scalloped sails with the night sky in them,
# held in golden crescents from tip to tip; white bones along their upper edges that burst into claws at the wrist; four
# golden stars hung from the points; a slight body with a glowing cage of ribs, a gold staff down it to a crescent of a
# tail; and a small pale face in a ring of gold, one eye rose red.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

so_ = sibling("solgaleo"); hy, lx, lock, so, ball, limb, Z, plume, Head, pane, laid, Flank, flat, line, oval, roll = so_.hy, so_.lx, so_.lock, so_.so, so_.ball, so_.limb, so_.Z, so_.plume, so_.Head, so_.pane, so_.laid, so_.Flank, so_.flat, so_.line, so_.oval, so_.roll
cutout = hy.cutout
NIGHT, DEEP, BRIGHT, GLOW, GOLD, GOLDLT, BONE, WHITE, SHADE, ROSE, NAVY, INK = "#4A12A8", "#2B0A78", "#6A22D8", "#BFD8F6", "#F2D75A", "#F8E88A", "#F4F3FA", "#F2F1F8", "#BFBBD4", "#F2416E", "#1E1548", "#15102E"
q = 0.0017
V = hy.View(q, 300, 500)
H = Head(V, V(315, 214, 0.05), 24)
FACE = Flank(V, H)
O = unit(*(V.N + 0.17 * Z))


def W(X):
    """How near the wings stand: the far one falls back a little, the near one swings round toward you."""
    X = np.asarray(X, float); return -0.13 * np.clip((280 - X) / 245, 0, 1) ** 1.2 + 0.32 * np.clip((X - 345) / 130, 0, 1) ** 1.15 - 0.005


SAILL = [(300, 268), (283, 274), (262, 290), (240, 306), (212, 290), (185, 273), (165, 254), (149, 218), (142, 178), (146, 142), (157, 119), (173, 108), (155, 103), (137, 107), (132, 125), (121, 146), (102, 167), (76, 178), (81, 190), (71, 202), (83, 225), (86, 262), (82, 300), (71, 322), (92, 331), (80, 347), (110, 351), (139, 363), (157, 383), (164, 402), (176, 411), (186, 394), (202, 387), (216, 392), (229, 406), (240, 400), (241, 386), (253, 374), (271, 373), (288, 384), (300, 398)]
SAILR = [(336, 400), (344, 390), (362, 375), (383, 365), (392, 374), (398, 402), (402, 384), (409, 376), (414, 400), (421, 402), (428, 372), (444, 350), (446, 328), (442, 310), (452, 310), (454, 285), (450, 240), (453, 196), (440, 170), (443, 130), (429, 115), (413, 86), (405, 65), (391, 55), (379, 60), (374, 76), (390, 79), (402, 96), (412, 132), (417, 175), (413, 216), (402, 250), (384, 277), (345, 270), (330, 268)]


def sky(P):
    """The night in the wings: bright toward the body, deep at the edges."""
    X, Y = V.pic(P); r = np.hypot((X - 318) / 190, (Y - 280) / 150); g = smoothstep(1.25, 0.1, r)[:, None]; C = srgb(DEEP) * (1 - g) + srgb(NIGHT) * g; h = smoothstep(0.42, 0.0, np.hypot((X - 330) / 210, (Y - 300) / 170))[:, None]; C = C * (1 - h) + srgb(BRIGHT) * h
    f = 0.5 + 0.5 * np.sin(X * 0.09 + 2.2 * np.sin(Y * 0.031)) * np.cos(Y * 0.07 - X * 0.02); return C * (0.86 + 0.24 * f)[:, None]


def add_sails(b):
    at = lambda u, v, l: flat(V, np.ravel(u), np.ravel(v), W(np.ravel(u)) + np.ravel(np.broadcast_to(l, np.shape(np.ravel(u)))))
    for n, bone, O_ in (("sailL", "wingL", SAILL), ("sailR", "wingR", SAILR)):
        Q = [tuple(p) for p in spline([(*p, 0) for p in O_], per=3, closed=True)[:, :2]]; S = cutout(at, Q, 0.0065, 0.0065, 10.0); b.add(n, outward(S), None, bone, tint=sky(np.array(S[0])), fuse=False, surface="skin")
    # a sail of the body's own behind the two, so that no light shows between them as they beat
    W_ = [(246, 303), (262, 291), (283, 276), (300, 268), (330, 268), (345, 271), (372, 277), (392, 290), (394, 372), (383, 366), (362, 376), (344, 391), (336, 402), (324, 440), (312, 440), (300, 399), (288, 385), (271, 374), (253, 375), (244, 384)]; S = cutout(lambda u, v, l: at(u, v, np.ravel(l) - 0.0145), W_, 0.0055, 0.0055, 10.0); b.add("sailM", outward(S), None, "body", tint=sky(np.array(S[0])), fuse=False, surface="skin")
    D = [("L", [[(106, 217), (120, 220), (128, 232), (115, 227)], [(129, 308), (119, 319), (107, 320), (114, 311)], [(173, 335), (176.5, 349), (173, 363), (170.5, 349)], [(205, 335), (213, 345), (216, 361), (208, 351)], oval(118, 272, 1.7, 1.7, n=8), oval(196, 350, 1.8, 1.8, n=8), oval(104, 292, 1.4, 1.4, n=8), oval(137, 210, 1.5, 1.5, n=8), oval(258, 340, 1.8, 1.8, n=8), oval(146, 335, 1.4, 1.4, n=8), oval(232, 352, 1.5, 1.5, n=8), oval(120, 180, 1.4, 1.4, n=8)]),
         ("R", [[(440, 181), (438, 195), (430, 201), (431, 190)], [(428, 279), (436, 289), (437, 299), (430, 292)], [(403, 322), (405, 338), (403, 352), (400.5, 338)], [(416, 322), (419, 338), (418, 352), (414, 338)], oval(372, 330, 1.8, 1.8, n=8), oval(432, 240, 1.4, 1.4, n=8), oval(427, 330, 1.4, 1.4, n=8)])]
    from mathutils.bvhtree import BVHTree
    for t, M in D:
        for s, l in (("a", 0.0082), ("b", -0.0082)):
            for i, A in enumerate(M):
                b.add(f"glint{t}{s}{i}", outward(cutout(lambda u, v, k, l=l: at(u, v, np.ravel(k) + l), A, 0.0012, 0.0012, 9.0)), BONE, "wing" + t, fuse=False, surface="skin")


def add_moons(b):
    at = lambda X, Y, l: flat(V, X, Y, W(X) + np.asarray(l)); gold = lambda X, Y: np.tile(srgb(GOLD), (len(X), 1))
    pane(b, "moonL", "wingL", at, [(187, 121), (179, 98), (150, 82), (110, 94), (75, 129), (48, 180), (36, 240), (38, 300), (56, 360), (90, 414), (130, 455), (172, 477)], [(187, 121), (170, 105), (150, 103), (122, 115), (98, 141), (75, 178), (60, 226), (59, 280), (70, 327), (91, 372), (126, 421), (172, 477)], 0.019, 0.019, gold, n=60, m=11, surface="shell")
    pane(b, "moonR", "wingR", at, [(371, 90), (366, 60), (374, 29), (390, 19), (411, 29), (440, 80), (463, 140), (475, 210), (476, 290), (465, 360), (440, 420), (396, 493)], [(371, 90), (377, 70), (389, 55), (403, 62), (421, 91), (441, 131), (453, 180), (457, 240), (453, 310), (443, 362), (424, 421), (396, 493)], 0.019, 0.019, gold, n=60, m=11, surface="shell")
    for i, (t, L) in enumerate((("L", [(50, 180, 5), (66, 184, 9), (91, 202, 0.7)]), ("L", [(52, 345, 5), (72, 338, 8.5), (97, 328, 0.7)]), ("R", [(466, 157, 4), (456, 167, 7), (440, 172, 0.7)]), ("R", [(466, 339, 4), (456, 326, 7), (441, 311, 0.7)]))):
        roll(b, V, f"thorn{i}", "wing" + t, [(X, Y, float(W(X)) + 0.008, w) for X, Y, w in L], GOLDLT, seg=10)
    for i, (t, X, Y, a) in enumerate((("L", 166, 411, 0.1), ("L", 236, 405, 0.35), ("R", 391, 405, 0.1), ("R", 414, 410, 0.0))):
        b.add(f"star{i}", lx.star(V(X, Y, float(W(X))), V.N * 0.95 + V.E * (0.3 if t == "R" else -0.1), Z, 25 * q, 6.5 * q, 0.017, points=4, turn=math.pi / 2 + a, puff=0.5), GOLDLT, "wing" + t, fuse=False, surface="shell")


def add_bones(b):
    K = lambda n, t, L, o=0.008: roll(b, V, n, t, [(X, Y, float(W(X)) + o, w) for X, Y, w in L], BONE, seg=10, per=6)
    K("armL", "wingL", [(288, 270, 5), (264, 288, 4), (241, 306, 4.5), (214, 291, 4), (186, 272, 5), (170, 262, 7), (155, 236, 5), (144, 200, 3), (142, 172, 2.6), (147, 138, 2.6), (158, 118, 2.4), (173, 108, 1.2)], 0.0); K("armR", "wingR", [(343, 270, 5), (364, 274, 4), (384, 278, 4.5), (396, 258, 5), (406, 240, 7), (413, 214, 4.5), (417, 176, 2.8), (412, 132, 2.6), (402, 96, 2.6), (390, 79, 2.4), (375, 76, 1.2)], 0.0)
    for i, L in enumerate(([(172, 262, 6), (157, 253, 4.5), (141, 243, 0.7)], [(172, 264, 6), (160, 277, 4.5), (147, 294, 0.7)], [(175, 266, 6), (176, 292, 4), (176, 322, 0.7)], [(178, 266, 6), (188, 292, 4), (198, 320, 0.7)], [(240, 305, 5), (241, 315, 4), (241, 328, 0.7)], [(174, 262, 4), (176, 247, 2.6), (190, 240, 0.7)], [(180, 266, 4), (186, 250, 2.8), (204, 241, 0.7)])):
        K(f"clawL{i}", "wingL", L)
    for i, L in enumerate(([(385, 279, 5), (386, 290, 4), (388, 306, 0.7)], [(404, 246, 6), (402, 272, 4), (403, 299, 0.7)], [(407, 246, 6), (410, 272, 4), (412, 298, 0.7)], [(410, 243, 6), (417, 260, 4), (426, 274, 0.7)], [(402, 240, 4), (398, 215, 2.8), (380, 208, 0.7)], [(410, 236, 4), (415, 222, 3), (418, 205, 0.7)])):
        K(f"clawR{i}", "wingR", L)


def add_body(b):
    b.add("body", hy.turned(V, [(256, 0), (262, 20), (276, 33), (300, 36), (326, 33), (352, 28), (384, 20), (420, 14.5), (452, 14), (466, 9), (472, 0)], lambda y: 317 + 4 * smoothstep(330, 420, y), deep=0.8), NIGHT, "body")
    b.paint(lambda P: 0.55 * smoothstep(330, 400, V.pic(P)[1]), DEEP, on=["body"]); b.paint(lambda P: 0.95 * np.exp(-(((np.stack(V.pic(P), 1) - (316, 303)) / (26, 26)) ** 2).sum(1)) * (P @ V.N > 0), GLOW, on=["body"])
    limb(b, V, "neck", "head", [(315, 238, 0.045, 8), (315, 254, 0.03, 8), (314, 268, 0.012, 12)], GOLD)


def add_cage(b, tree):
    def on(L):
        R = []
        for X, Y, w in L:
            h = tree.ray_cast(Vector(V(X, Y, 0.0) + 0.4 * O), Vector(-O))[0]; R.append((np.array(h) if h is not None else V(X, Y, 0.0), w))
        return R
    for i, L in enumerate(([(305, 263, 4.5), (307, 285, 5.5), (311, 315, 4.5), (318, 351, 0.8)], [(290, 268, 5), (287, 284, 5), (296, 303, 5), (311, 318, 4.5), (326, 313, 5), (339, 298, 5), (344, 280, 5), (343, 266, 5)], [(311, 318, 5), (302, 328, 4), (291, 341, 0.8)], [(318, 316, 5), (331, 328, 4), (347, 344, 0.8)], [(320, 262, 4), (333, 263, 4.5), (344, 268, 4)], [(319, 265, 4), (317, 285, 4), (311, 300, 2.5)], [(292, 270, 3), (302, 266, 4), (308, 266, 3)], [(300, 296, 3), (311, 294, 3.5), (326, 296, 3), (337, 290, 2)])):
        S = on(L); b.add(f"rib{i}", outward(tube([p + O * 0.001 for p, w in S], np.array([w for p, w in S]) * q, seg=10, per=6)), BONE, "body", fuse=False, surface="shell")
    for i, L in enumerate(([(290, 270, 0.03, 5), (283, 260, 0.035, 3.6), (268, 256, 0.035, 0.7)], [(343, 268, 0.03, 5), (349, 252, 0.035, 3.6), (364, 243, 0.035, 0.7)])):
        roll(b, V, f"horn{i}", "body", L, BONE, seg=10)
    f = 0.036; R = lambda n, L, c=GOLD: roll(b, V, n, "body", L, c, seg=12)
    R("staff", [(321, 382, f, 3.4), (321, 410, f - 0.004, 3.4), (322, 440, f - 0.006, 4.2), (322, 474, f - 0.012, 8)]); R("fork0", [(322, 388, f, 4), (315, 383, f, 4), (305, 372, f, 0.7)]); R("fork1", [(321, 388, f, 4), (328, 381, f, 4), (339, 366, f, 0.7)]); R("boss", [(322, 460, f, 2), (322, 472, f + 0.002, 7), (323, 484, f - 0.004, 1)], GOLDLT)
    pane(b, "anchor", "body", lambda X, Y, l: flat(V, X, Y, 0.012 + 0.0002 * np.abs(np.asarray(X) - 322) + np.asarray(l)), [(273, 453), (293, 479), (322, 489), (355, 478), (381, 441)], [(273, 453), (296, 465), (322, 469), (350, 460), (381, 441)], 0.017, 0.017, lambda X, Y: np.tile(srgb(GOLD), (len(X), 1)), n=40, m=11, surface="shell")


def add_head(b):
    b.add("skull", H.ball(0, 0, -0.004, (0.052, 0.05, 0.051)), WHITE, "head"); b.add("snout", H.ball(0, 0.038, -0.022, (0.026, 0.02, 0.018)), WHITE, "head")
    b.paint(lambda P: (lambda h: smoothstep(-0.002, 0.002, h[2] - 0.0 - 0.012 * np.cos(h[0] / 0.05 * 3.0)))(H.back(P)), NAVY, on=["skull"])
    roll(b, V, "halo", "head", [(307, 163, 0.03, 0.8), (289, 178, 0.03, 4.5), (278, 203, 0.03, 7), (282, 226, 0.03, 9.5), (298, 241, 0.03, 11.5), (320, 246, 0.03, 12.5), (342, 235, 0.03, 12), (354, 212, 0.03, 9.5), (351, 186, 0.03, 6.5), (340, 171, 0.03, 4), (326, 163, 0.03, 0.8)], GOLD, seg=16, per=8)
    P = lambda n, L, c, f=0.5: plume(b, V, n, "head", L, c, f=f, fuse=False, seg=14)
    P("hood", [(302, 226, 0.02, 20), (292, 200, 0.02, 15), (296, 180, 0.02, 8), (308, 162, 0.02, 0.8)], NIGHT); P("crest", [(324, 212, 0.022, 17), (314, 194, 0.026, 10), (309, 178, 0.026, 5), (308, 163, 0.024, 0.8)], WHITE); P("sweep", [(326, 204, 0.0, 13), (337, 196, 0.005, 8), (339, 182, 0.01, 4.5), (332, 170, 0.012, 0.8)], SHADE)
    P("streak", [(297, 218, 0.052, 3), (294, 202, 0.05, 4), (295, 187, 0.044, 0.7)], WHITE, 0.4)


def lunala(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); add_body(b); add_head(b); tree = b.skin(0.0066); add_sails(b); add_moons(b); add_bones(b); add_cage(b, tree); b.build(voxel=0.0066, smooth=3, band=0.004, wband=0.03)
    h = tree.ray_cast(Vector(V(320, 218, 0.05) + 0.3 * O), Vector(-O)); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.5)); m = FACE.turn(p[None])[0]; nm = n - 2 * (n @ H.S) * H.S
    E = [(-1.0, -0.62), (-0.62, 0.2), (-0.1, 0.72), (0.45, 0.6), (0.95, 0.1), (0.98, -0.6), (0.3, -0.8), (-0.4, -0.8)]
    hy.gaze(b, tree, [(p, n), (m, nm)], (0.0225, 0.0205), E, [(None, NAVY, None), ([(-0.62, -0.55), (-0.4, 0.1), (-0.05, 0.62), (0.1, 0.25), (0.72, 0.2), (0.45, -0.2), (0.6, -0.62)], ROSE, None), (so.oval(0.16, 0.2, (-0.22, -0.2)), "#FFD3E2", None)], INK, brow=(0.2, 0.35), rim=1.12, line=0.3, fine=0.01, base=0.004, shut="#F27A9C")
    k.export(out)


if __name__ == "__main__":
    lunala(*args())
