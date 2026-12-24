# Reshiram (No. 643) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/reshiram.py -- <the export's Reshiram.glb> <out.glb>
# From its two pictures: a white dragon of fire, feathered like a great bird. A long neck clasped in two rings, a wolfish
# head with a hard blue eye and a mane that streams back in a long wave; one wing raised high, its long feathers swept
# back and three small claws at its wrist, the other held out before it; a round haunch tufted with plumes over a clawed
# foot; and behind it the engine of a tail, a drum of strands held in hoops. The pictures face right and are mirrored (M).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, torus, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad; thorn = sibling("arceus").thorn
WHITE, SHADE, DEEP, SILVER, SILVERDK, INK = "#DDE3EC", "#B2BDD1", "#8E9BB4", "#C3CEE4", "#8E9CBC", "#15181F"
B = U.Board(212, 552, 0.0014, 0.0); Q = B.q
M = lambda X: 560 - X
at = lambda X, Y, d=0.0: B.at(M(X), Y, d)


def spike(k, name, p, q, r, d, bone, bend=0.0, colour=WHITE, fuse=True, e=None, **kw):
    """A tuft or a claw between two places of the picture, thick at the first and drawn to a point; e the depth of its point."""
    a, b_ = np.array(at(*p, d)), np.array(at(*q, d if e is None else e)); n = np.cross(b_ - a, B.N); n = n / np.linalg.norm(n) * bend * Q
    k.add(name, outward(tube([a - (b_ - a) * 0.15, a + (b_ - a) * 0.3 + n * 0.8, a + (b_ - a) * 0.68 + n, b_], [r * Q, r * 0.92 * Q, r * 0.55 * Q, r * 0.05 * Q], seg=16, per=6)), colour, bone, fuse=fuse, **kw)


def reshiram(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone)
    A("trunk", tube([at(302, 372, -0.01), at(350, 344, 0.0), at(396, 302, 0.015), at(418, 262, 0.02)], [58 * Q, 68 * Q, 55 * Q, 34 * Q], seg=34, per=8)); A("neck", tube([at(414, 276, 0.02), at(424, 226, 0.025), at(426, 178, 0.03), at(436, 132, 0.035)], [37 * Q, 24 * Q, 20 * Q, 23 * Q], seg=26, per=8))
    # the haunch, its plumes, the shank and the foot; the far leg behind
    A("haunch", ell(at(302, 368, 0.075), (66 * Q, 58 * Q, 68 * Q), sub=5), "legR"); A("shank", tube([at(284, 410, 0.09), at(252, 448, 0.09), at(256, 488, 0.095), at(270, 516, 0.1)], [40 * Q, 23 * Q, 18 * Q, 24 * Q], seg=24, per=8), "legR")
    for i, (p, q, r) in enumerate((((268, 512), (344, 549), 15), ((262, 516), (300, 550), 15), ((258, 508), (198, 526), 13))):
        spike(k, f"toeR{i}", p, q, r, 0.1, "legR", 6 if i < 2 else -4); a = np.array(at(*q, 0.1)); c = np.array(at(*p, 0.1)); k.add(f"clawR{i}", outward(tube([a + (c - a) * 0.5, a + (c - a) * 0.25, a - (c - a) * 0.03], [r * 0.72 * Q, r * 0.5 * Q, 0.001], seg=14, per=5)), SILVER, "legR", fuse=False, surface="shell")
    A("farhaunch", tube([at(372, 372, -0.06), at(404, 420, -0.065), at(424, 452, -0.06)], [48 * Q, 28 * Q, 16 * Q], seg=22, per=8), "legL")
    for i, (p, q) in enumerate((((420, 448), (452, 492)), ((424, 456), (418, 498)))):
        spike(k, f"toeL{i}", p, q, 12, -0.055, "legL", 3); a = np.array(at(*q, -0.055)); c = np.array(at(*p, -0.055)); k.add(f"clawL{i}", outward(tube([a + (c - a) * 0.45, a - (c - a) * 0.03], [8 * Q, 0.001], seg=12)), SILVER, "legL", fuse=False, surface="shell")
    for i, (p, q, r, n) in enumerate((((288, 316), (288, 252), 15, -5), ((272, 324), (212, 236), 16, -8), ((262, 336), (140, 240), 17, -12), ((254, 350), (108, 262), 16, -10), ((252, 366), (96, 300), 14, -6), ((330, 420), (430, 462), 15, 6), ((350, 408), (412, 440), 13, 4))):
        spike(k, f"plume{i}", p, q, r, 0.085 - 0.006 * i, "legR" if i < 5 else "body", n)
    for i, (p, q, r) in enumerate((((404, 286), (396, 330), 12), ((416, 280), (420, 338), 14), ((430, 270), (442, 318), 12), ((418, 172), (398, 142), 9), ((404, 262), (380, 226), 13))):
        spike(k, f"tuft{i}", p, q, r, 0.055, "body", 3)
    # the head: a wolf's muzzle, tufted cheeks, two ears swept back, the mane that streams in a wave
    A("skull", ell(at(440, 106, 0.045), (34 * Q, 32 * Q, 27 * Q), sub=5)); A("muzzle", tube([at(448, 106, 0.05), at(478, 110, 0.055), at(505, 116, 0.06)], [24 * Q, 15 * Q, 7 * Q], seg=22, per=8)); A("chin", tube([at(446, 122, 0.05), at(474, 126, 0.055), at(494, 125, 0.058)], [15 * Q, 10 * Q, 4 * Q], seg=18, per=6))
    for i, (p, q, r, d) in enumerate((((430, 90), (386, 46), 12, 0.075), ((428, 88), (398, 62), 10, 0.02), ((434, 126), (452, 156), 10, 0.075), ((428, 124), (430, 156), 9, 0.06))):
        spike(k, f"ear{i}", p, q, r, d, "body", 3)
    P = [(436, 92, 0.04), (392, 84, 0.03), (356, 104, 0.0), (352, 146, -0.02), (330, 180, -0.03), (274, 184, -0.04), (222, 188, -0.05), (166, 206, -0.06)]; A("mane", B.flat(tube([at(*p) for p in P], [21 * Q, 25 * Q, 25 * Q, 24 * Q, 22 * Q, 17 * Q, 13 * Q, 1.5 * Q], seg=22, per=8), -0.01, 0.9)); spike(k, "maneA", (270, 178), (206, 170), 10, -0.045, "body", -4); spike(k, "maneB", (244, 192), (186, 220), 8, -0.05, "body", 3)
    for i, (x, y, r) in enumerate(((426, 186, 27), (422, 218, 30))):
        k.add(f"ring{i}", torus(at(x, y, 0.027), unit(*(np.array([0, 0, 1.0]) + B.E * 0.08 * -1)), r * Q, 0.0085, seg=52, rseg=12), SILVER, "body", fuse=False, surface="metal")
    # the great wing: an arm and one torn sheet of feathers; the small one before the breast
    A("armR", tube([at(398, 288, 0.075), at(372, 220, 0.09), at(348, 140, 0.08), at(326, 62, 0.06), at(312, 34, 0.05)], [30 * Q, 22 * Q, 17 * Q, 15 * Q, 10 * Q], seg=22, per=8), "wingR")
    W = [(392, 284), (356, 258), (324, 208), (272, 162), (222, 146), (176, 152), (112, 184), (160, 134), (118, 142), (84, 162), (134, 112), (92, 124), (48, 146), (104, 92), (72, 104), (32, 122), (78, 76), (128, 42), (186, 22), (252, 14), (312, 22), (336, 60), (358, 140), (384, 216), (408, 270)]
    pad(b, B, "wingR", [(M(x), y) for x, y in W], lambda u, v: 0.085 - 0.03 * np.clip((280 - v) / 260, 0, 1), WHITE, "wingR", thick=0.017, step=8.0)
    for i, (p, q, n) in enumerate((((326, 96), (60, 128), 14), ((332, 128), (84, 150), 12), ((338, 160), (110, 172), 8))):
        L = [at(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - n * math.sin(t * math.pi) * 1.6, 0.112 - 0.024 * (1 - (p[1] - 90) / 200) - 0.004 * t) for t in np.linspace(0, 1, 9)]; k.add(f"crease{i}", outward(tube(L, [0.0008] + [0.0024] * 7 + [0.0006], seg=8, per=3)), DEEP, "wingR", fuse=False)
    for i, (p, q) in enumerate((((318, 34), (356, 40)), ((324, 48), (366, 62)), ((328, 64), (358, 82)))):
        spike(k, f"wrist{i}", p, q, 8, 0.06, "wingR", 3, SILVER, False, surface="shell")
    A("armL", tube([at(426, 254, -0.03), at(462, 222, -0.05), at(500, 184, -0.05)], [22 * Q, 20 * Q, 12 * Q], seg=20, per=8), "wingL"); pad(b, B, "wingL", [(M(x), y) for x, y in [(432, 276), (446, 214), (478, 184), (506, 172), (518, 186), (500, 214), (470, 250), (446, 288)]], -0.05, WHITE, "wingL", thick=0.02)
    for i, q in enumerate(((536, 162), (548, 176), (536, 192))):
        spike(k, f"hand{i}", (504, 180), q, 7, -0.05, "wingL", 2, SILVER, False, surface="shell")
    # the engine: strands from the hip, two broad hoops round them, torn ends and a ribbon that curls up
    ax = unit(*(np.array(at(96, 372, -0.05)) - np.array(at(260, 362, -0.02)))); x_ = unit(*np.cross((0, 0, 1.0), ax)); y_ = np.cross(ax, x_); o = np.array(at(262, 362, -0.03))
    A("root", tube([at(292, 364, -0.02), at(246, 362, -0.03), at(206, 364, -0.035)], [44 * Q, 30 * Q, 24 * Q], seg=24, per=8), "tail")
    for i in range(12):
        a = 2 * math.pi * i / 12; c, s = math.cos(a), math.sin(a); R = lambda t: Q * np.interp(t, [0, 0.35, 0.7, 1], [26, 45, 43, 30]); L = [o + ax * t * 150 * Q + (x_ * c + y_ * s) * R(t) for t in (0, 0.3, 0.6, 0.85)]; tip = o + ax * (176 + 30 * (i % 3 == 0) + 12 * (i % 2)) * Q + (x_ * c + y_ * s) * Q * (30 + 26 * (i % 3 == 0)); k.add(f"strand{i}", outward(tube(L + [tip], [7 * Q, 9 * Q, 9.5 * Q, 8.5 * Q, 0.8 * Q], seg=10, per=6)), WHITE if i % 2 else SHADE, "tail", fuse=False)
    for i, (t, r) in enumerate(((0.28, 57), (0.62, 60))):
        ob = torus(o + ax * t * 150 * Q, ax, r * Q, 0.0135, seg=64, rseg=14); k.add(f"hoop{i}", ob, SILVER, "tail", fuse=False, surface="metal")
    P = [(176, 330, -0.05), (128, 318, -0.05), (124, 284, -0.055), (164, 258, -0.06), (160, 224, -0.06)]; k.add("ribbon", outward(tube([at(*p) for p in P], [9 * Q, 14 * Q, 13 * Q, 10 * Q, 1 * Q], seg=16, per=8)), WHITE, "tail", fuse=False)
    from mathutils import Vector
    tree = b.skin(0.0065, 4); L = [np.array(tree.ray_cast(Vector(at(x, y, 0.5)), Vector(-B.N))[0]) for x, y in ((502, 119), (486, 121), (468, 121), (456, 117))]; k.add("mouth", outward(tube(L, [0.001, 0.0024, 0.0024, 0.0008], seg=8, per=5)), DEEP, "body", fuse=False)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.75 * smoothstep(0.02, -0.12, P @ B.N), SHADE); b.paint(lambda P: 0.5 * smoothstep(330, 470, X(P)[:, 1]), SHADE); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 1] - 252) / 22) ** 2) * (np.abs(X(P)[:, 0] - M(420)) < 40), SHADE, on=["trunk", "neck"])
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.035)
    for t in "LR":
        C.share(ob, "wing" + t, "body", 0.45)
    C.share(ob, "legR", "body", 0.75); EYE = [(-1.0, -0.6), (-0.3, 0.0), (0.45, 0.45), (1.0, 0.7), (0.9, 0.0), (0.4, -0.55), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb("#2FA8DC"), (len(u), 1)); q = np.hypot((u - 0.02) / 0.3, (v + 0.1) / 0.5); c[q < 1] = srgb("#1766A0"); c[np.hypot((u - 0.02) / 0.13, (v + 0.1) / 0.3) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(462, 101, 0.045), B.N * s - B.E * 0.36 + np.array([0, 0, 0.12])) for s in (1, -1)], (0.0235, 0.0145), EYE, look, WHITE, rimwide=1.28, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    reshiram(*args())
