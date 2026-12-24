# Inteleon (No. 818) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/inteleon.py -- <the export's Inteleon.glb> <out.glb>
# From its two pictures: a secret agent of a lizard, all length and poise. Legs crossed at the shin, one gloved finger up
# and the other hand across; a waist like a wrist, a long thin neck; a narrow head with a heavy gold lid under a sail of
# a crest, a thin membrane folded down its back like a coat tail, a tail that sweeps the ground and curls. Laid out in
# the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted, pad = L_.U, L_.C, L_.D, L_.g, L_.painted, L_.pad
SKY, SKYLT, SKYDK, BLUE, BLUEDK, BLACK, BLACKLT, YELLOW, YELLOWDK, WHITE, INK = "#66B2D4", "#96D0E8", "#3E82A4", "#2A56A4", "#1C3A72", "#3A3B40", "#5A5C64", "#E2DA68", "#B0A640", "#F2F2F2", "#17181C"
B = U.Board(272, 550, 0.0014, 0.0); Q = B.q; at = B.at; E, N, UP = B.E, B.N, np.array([0, 0, 1.0])


def inteleon(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=SKY: b.add(n, s, c, bone)
    # the neck, the narrow trunk, the hips
    A("neck", tube([at(276, 152, 0.0), at(278, 176, 0.0), at(272, 200, 0.0)], [12 * Q, 10 * Q, 16 * Q], seg=22, per=8)); A("trunk", tube([at(272, 200, 0.0), at(262, 232, 0.0), at(252, 274, 0.0), at(250, 318, 0.0)], [16 * Q, 22 * Q, 20 * Q, 25 * Q], seg=28, per=8), c=BLUE)
    # the legs, crossed; long feet
    A("legR", tube([at(244, 322, 0.012), at(222, 354, 0.026), at(208, 404, 0.034), at(216, 424, 0.04), at(256, 460, 0.046), at(288, 488, 0.046), at(294, 504, 0.05)], [21 * Q, 16 * Q, 12 * Q, 11.5 * Q, 10.5 * Q, 10 * Q, 13 * Q], seg=20, per=9), "legR", BLACK)
    A("legL", tube([at(256, 324, -0.012), at(250, 362, -0.012), at(238, 420, -0.01), at(232, 474, -0.008), at(226, 512, -0.004)], [20 * Q, 16 * Q, 11.5 * Q, 9.5 * Q, 12.5 * Q], seg=20, per=9), "legL", BLACK)
    for i, (p, m, q, d) in enumerate((((292, 502), (286, 520), (280, 534), 0.066), ((296, 504), (296, 524), (296, 541), 0.072), ((300, 502), (306, 520), (310, 534), 0.06))):
        A(f"toeR{i}", tube([at(*p, 0.05), at(*m, d), at(*q, d + 0.006)], [10 * Q, 7.5 * Q, 3.5 * Q], seg=14, per=6), "legR", BLACK)
    for i, (p, m, q, d) in enumerate((((222, 512), (188, 530), (160, 541), -0.004), ((224, 514), (200, 535), (178, 545), 0.012), ((226, 516), (214, 536), (200, 546), 0.022))):
        A(f"toeL{i}", tube([at(*p, -0.004), at(*m, d), at(*q, d + 0.003)], [11 * Q, 8 * Q, 3.5 * Q], seg=14, per=6), "legL", BLACK)
    # the arms: thin, folded at the elbow, the gloves
    A("armR", tube([at(284, 208, 0.018), at(276, 238, 0.045), at(262, 246, 0.058), at(236, 222, 0.062), at(208, 204, 0.06)], [10 * Q, 8 * Q, 7.5 * Q, 7 * Q, 8 * Q], seg=16, per=8), "armR"); A("armL", tube([at(256, 206, 0.0), at(226, 226, 0.016), at(214, 243, 0.03), at(240, 232, 0.05), at(272, 218, 0.064)], [10 * Q, 7.5 * Q, 7 * Q, 7 * Q, 7.5 * Q], seg=16, per=8), "armL")
    A("gloveR", tube([at(210, 206, 0.06), at(198, 182, 0.06), at(194, 162, 0.06)], [8.5 * Q, 10 * Q, 15 * Q], seg=18, per=8), "armR", BLACK); A("gloveL", tube([at(264, 222, 0.062), at(284, 214, 0.07), at(296, 212, 0.072)], [8.5 * Q, 12 * Q, 13 * Q], seg=18, per=8), "armL", BLACK)
    FG = (("armR", [[(204, 156), (206, 128), (201, 100)], [(192, 150), (172, 138), (156, 140)], [(188, 157), (166, 152), (149, 158)], [(188, 164), (168, 167), (154, 176)], [(206, 170), (219, 160), (224, 146)]], (0.064, 0.066, 0.07, 0.058, 0.066)), ("armL", [[(300, 206), (314, 196), (330, 196)], [(302, 212), (318, 212), (326, 220)], [(300, 218), (314, 224), (318, 234)], [(294, 222), (302, 234), (300, 244)], [(288, 222), (284, 236), (278, 244)]], (0.07, 0.076, 0.08, 0.08, 0.078)))
    for bn, L, d in FG:
        for i, f in enumerate(L):
            A(f"finger{bn}{i}", tube([at(x, y, d[i]) for x, y in f], [6 * Q, 5.2 * Q, 4.4 * Q], seg=12, per=6), bn, BLACK)
    # the head: a long wedge, the heavy lid
    A("skull", ell(at(264, 122, 0.008), (31 * Q, 29 * Q, 38 * Q), rot=(0, 14, 0), sub=5), "head"); A("snout", tube([at(258, 138, 0.012), at(244, 156, 0.018), at(234, 166, 0.021)], [23 * Q, 14 * Q, 8 * Q], seg=24, per=8), "head"); A("jowl", tube([at(272, 146, 0.008), at(252, 164, 0.014)], [17 * Q, 9 * Q], seg=20), "head")
    # the sail on its head: yellow with a blue leading edge, scalloped behind
    pad(b, B, "sail", [(248, 94), (258, 70), (282, 40), (312, 20), (336, 14), (343, 26), (330, 52), (318, 66), (322, 76), (306, 92), (302, 106), (318, 114), (330, 124), (326, 142), (306, 162), (290, 178), (284, 160), (292, 130), (284, 104), (266, 88)], -0.006, YELLOW, "head", thick=0.015)
    k.add("edge", outward(tube([at(x, y, -0.004) for x, y in ((246, 104), (254, 74), (278, 42), (308, 20), (336, 13))], [5 * Q, 8 * Q, 8 * Q, 6 * Q, 1.5 * Q], seg=16, per=8)), BLUE, "head", fuse=False, surface="skin")
    # the membrane down its back
    pad(b, B, "coat", [(276, 212), (290, 232), (300, 280), (318, 344), (333, 412), (326, 418), (310, 396), (292, 344), (280, 296), (272, 250)], -0.034, YELLOW, "body", thick=0.015); pad(b, B, "coatL", [(262, 226), (274, 262), (278, 320), (272, 384), (262, 380), (256, 320), (252, 262)], -0.046, YELLOWDK, "body", thick=0.013)
    # the tail
    TL = [(262, 326, -0.02), (276, 380, -0.034), (278, 436, -0.034), (274, 486, -0.03), (296, 522, -0.026), (330, 518, -0.026), (352, 476, -0.028), (352, 420, -0.03), (350, 360, -0.03), (362, 306, -0.03), (384, 290, -0.03), (402, 316, -0.03), (402, 350, -0.029), (386, 368, -0.028), (378, 354, -0.028)]; A("tail", tube([at(*p) for p in TL], [r * Q for r in (20, 22, 23, 22, 17, 13, 11.5, 10.5, 10, 8.5, 7.5, 6.5, 5.5, 5, 4)], seg=20, per=9), "tail")
    X = lambda P: B.back(P)[0]
    b.paint(painted(B, [(245, 262), (258, 288), (262, 306), (246, 322), (232, 304), (236, 280)], ease=False), WHITE, on=["trunk"]); b.paint(lambda P: smoothstep(306, 312, X(P)[:, 1]) * (X(P)[:, 1] > 316 - 0.35 * np.abs(X(P)[:, 0] - 248)), BLACK, on=["trunk"]); b.paint(lambda P: 0.55 * smoothstep(0.0, -0.045, P @ N), BLUEDK, on=["trunk"]); b.paint(lambda P: 0.5 * smoothstep(0.0, -0.05, P @ N), SKYDK, on=["skull", "tail", "neck", "arm"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 0] - 206) / 4) ** 2 - ((X(P)[:, 1] - 390) / 34) ** 2), BLACKLT, on=["legR"])
    b.paint(lambda P: smoothstep(1.06, 0.96, np.hypot((X(P)[:, 0] - 266) / 25, (X(P)[:, 1] - 119 - 0.12 * (X(P)[:, 0] - 266)) / 22)) * (P @ N > 0.012), YELLOW, on=["skull", "snout"]); b.paint(lambda P: smoothstep(1.06, 0.96, np.hypot((X(P)[:, 0] - 250) / 22, (X(P)[:, 1] - 119) / 22)) * (P @ N < -0.005), YELLOW, on=["skull", "snout"])
    tree = b.skin(0.0054, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(234, 164), (252, 164), (268, 154), (282, 144)]], 0, "head", 0.0014)
    ob = b.build(voxel=0.005, smooth=4, band=0.004, wband=0.028); C.share(ob, "tail", "body", 0.6)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, -0.55), (-0.4, 0.05), (0.3, 0.25), (1.0, 0.3), (0.95, -0.25), (0.4, -0.8), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F4F3EC"), (len(u), 1)); q = np.hypot((u - 0.06) / 0.42, (v + 0.16) / 0.66); c[q < 1] = srgb("#E0A83C"); c[np.hypot((u - 0.06) / 0.14, (v + 0.16) / 0.34) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(269, 137, 0.01), N * s - E * 0.34 + UP * 0.04) for s in (1, -1)], (0.0265, 0.019), EYE, look, YELLOW, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    inteleon(*args())
