# Yveltal (No. 717) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/yveltal.py -- <the export's Yveltal.glb> <out.glb>
# From its two pictures: a crimson bird of ruin whose every end is a hand. Two wings and a tail, each a red palm that
# breaks into long black claws, the near wing curled round like a fist and the far one flung wide; a hooked head between
# black feathers, a grey mane that rises like smoke, two small grey talons, black veins over the red. Laid out in the
# picture's pixels on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

Z = sibling("zekrom"); L_, U, C, D, g = Z.L_, Z.U, Z.C, Z.D, Z.g; squash = sibling("hydreigon").squash
RED, REDLT, REDDK, BLACK, BLACKLT, GREY, GREYLT, GREYDK, INK = "#C6242E", "#E8565A", "#86161F", "#2C2A33", "#4A4753", "#8E8D98", "#B4B3BC", "#63626D", "#17161B"
B = L_.Short(284, 530, 0.00135, 0.9); Q = B.q; at = B.at
Z.B, Z.Q, Z.at = B, Q, at; sibling("hydreigon").B = B


def claw(k, name, L, R, d, bone, colour=BLACK, flat=0.72, surface="shell"):
    """A long bent claw or a feather: a tube to a point, a lighter ridge along its upper side."""
    P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=20, per=8), P, flat)); S = np.array(C.spline(P, per=20)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; lt = {BLACK: BLACKLT, GREY: GREYLT, RED: REDLT}.get(colour, colour)
    c = srgb(colour) + (srgb(lt) - srgb(colour)) * smoothstep(0.25, 0.9, o @ unit(*(B.N * 0.55 + np.array([0, 0, 0.8]))))[:, None]; k.bird.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def yveltal(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone)
    # the body: a breast, and the long curve of it down into the tail's palm
    A("breast", tube([at(352, 214, 0.02), at(404, 226, 0.0), at(434, 268, -0.01)], [32 * Q, 47 * Q, 44 * Q], seg=30, per=8)); A("spine", tube([at(430, 256, -0.01), at(442, 306, -0.01), at(418, 358, 0.0), at(366, 404, 0.01), at(322, 422, 0.02)], [45 * Q, 34 * Q, 29 * Q, 32 * Q, 40 * Q], seg=30, per=8)); A("palmT", B.flat(tube([at(340, 414, 0.02), at(284, 424, 0.03), at(246, 420, 0.035)], [42 * Q, 54 * Q, 42 * Q], seg=30, per=8), 0.03, 0.62))
    # the far wing, flung wide; the near one curled
    A("armL", tube([at(376, 212, -0.03), at(310, 196, -0.05), at(246, 176, -0.05), at(196, 158, -0.045)], [34 * Q, 27 * Q, 27 * Q, 36 * Q], seg=26, per=8), "wingL"); A("palmL", B.flat(tube([at(206, 160, -0.045), at(164, 146, -0.04), at(136, 140, -0.035)], [40 * Q, 48 * Q, 38 * Q], seg=28, per=8), -0.04, 0.6), "wingL")
    A("armR", tube([at(406, 222, 0.045), at(456, 196, 0.08), at(500, 192, 0.09)], [36 * Q, 31 * Q, 33 * Q], seg=26, per=8), "wingR")
    # the head: a hooked wedge, thrust forward
    A("skull", ell(at(326, 204, 0.055), (40 * Q, 30 * Q, 29 * Q), rot=(0, -18, 0), sub=5), "head"); A("beak", tube([at(316, 208, 0.062), at(290, 224, 0.074), at(272, 240, 0.078)], [23 * Q, 13 * Q, 2.5 * Q], seg=22, per=8), "head"); A("jaw", tube([at(330, 226, 0.05), at(304, 238, 0.06), at(288, 246, 0.064)], [16 * Q, 10 * Q, 2.5 * Q], seg=18, per=6), "head")
    # the hands of claws: the tail's, the far wing's, the near wing's
    for i, (L, R, d) in enumerate((([(272, 392), (238, 362), (206, 356), (166, 342)], [23, 20, 15, 1], [0.045, 0.06, 0.065, 0.06]), ([(248, 402), (200, 392), (158, 392), (106, 366)], [23, 21, 17, 1], [0.045, 0.055, 0.055, 0.05]), ([(244, 424), (196, 434), (164, 432), (116, 422)], [22, 20, 15, 1], 0.045), ([(254, 440), (216, 458), (186, 464), (146, 470)], [21, 19, 14, 1], 0.035), ([(274, 452), (246, 486), (232, 500), (214, 522)], [22, 20, 15, 1], 0.03), ([(306, 446), (300, 464), (292, 478)], [18, 13, 1], 0.05))):
        claw(k, f"tail{i}", L, R, d, "body")
    for i, (L, R, d) in enumerate((([(156, 126), (136, 104), (108, 62)], [23, 18, 1], -0.03), ([(134, 128), (92, 120), (62, 112), (30, 106)], [20, 17, 13, 1], [-0.03, -0.02, -0.02, -0.025]), ([(122, 140), (76, 138), (46, 146), (12, 168)], [20, 17, 13, 1], [-0.03, -0.02, -0.02, -0.025]), ([(126, 156), (90, 160), (68, 176), (50, 206)], [19, 16, 12, 1], -0.03), ([(148, 172), (122, 182), (106, 200), (94, 230)], [19, 16, 12, 1], -0.035))):
        claw(k, f"far{i}", L, R, d, "wingL")
    for i, (L, R, d) in enumerate((([(500, 170), (482, 138), (470, 112), (452, 78)], [27, 25, 17, 1], [0.09, 0.085, 0.08, 0.07]), ([(520, 178), (486, 158), (442, 152), (396, 156)], [25, 24, 17, 1], [0.1, 0.125, 0.135, 0.135]), ([(530, 196), (548, 232), (540, 284), (506, 342)], [28, 28, 21, 1], [0.08, 0.075, 0.08, 0.085]), ([(520, 200), (506, 236), (478, 258), (432, 288)], [26, 24, 18, 1], [0.105, 0.13, 0.14, 0.14]), ([(518, 186), (482, 196), (450, 210), (410, 238)], [24, 22, 16, 1], [0.115, 0.14, 0.15, 0.15]))):
        claw(k, f"near{i}", L, R, d, "wingR")
    k.add("knuckle", ell(at(520, 192, 0.082), (35 * Q, 30 * Q, 38 * Q), sub=4), BLACK, "wingR", fuse=False, surface="shell")
    # black feathers about the head, the grey mane, red tatters under the wings
    for i, (L, R, d) in enumerate((([(314, 186), (298, 164), (286, 136)], [15, 13, 1], 0.075), ([(334, 184), (330, 160), (344, 132)], [15, 13, 1], 0.08), ([(350, 190), (362, 166), (384, 142)], [15, 13, 1], 0.082), ([(316, 188), (300, 178), (280, 160)], [12, 10, 1], 0.03), ([(344, 194), (352, 170), (356, 146)], [13, 11, 1], 0.03))):
        claw(k, f"crest{i}", L, R, d, "head", surface="fur")
    claw(k, "mane0", [(404, 246), (392, 190), (382, 150), (408, 100), (436, 78), (478, 38)], [18, 33, 40, 32, 20, 1], [0.05, 0.05, 0.015, 0.0, 0.0, 0.0], "body", GREY, 0.75, "fur"); claw(k, "mane1", [(396, 170), (354, 148), (328, 132), (318, 108)], [32, 26, 16, 1], [0.0, -0.005, -0.01, -0.01], "body", GREY, 0.75, "fur"); claw(k, "mane2", [(396, 210), (416, 240), (408, 272)], [26, 18, 1], [0.055, 0.06, 0.062], "body", GREY, 0.7, "fur")
    for i, (p, q, r, d) in enumerate((((296, 222), (292, 262), 12, 0.03), ((324, 232), (332, 268), 13, 0.03), ((352, 240), (366, 276), 13, 0.025), ((470, 222), (474, 262), 14, 0.075))):
        claw(k, f"rag{i}", [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q], [r, r * 0.8, 1], d, "head" if i < 2 else "body", RED, 0.6, "fur")
    # the two talons
    for n, L, d, T in (("legL", [(410, 312), (366, 318), (330, 302), (312, 294)], [0.02, 0.04, 0.05, 0.055], ((-28, -14), (-32, 6), (-10, 32))), ("legR", [(438, 302), (450, 330), (444, 352)], [0.03, 0.05, 0.06], ((-24, 14), (-8, 28), (14, 22)))):
        A(n, tube([at(x, y, e) for (x, y), e in zip(L, d)], [r * Q for r in ([20, 16, 13, 16] if n == "legL" else [22, 16, 14])], seg=20, per=8), n)
        for i, (x, y) in enumerate(T):
            p, z = L[-1], d[-1]; claw(k, f"talon{n}{i}", [p, (p[0] + x * 0.65, p[1] + y * 0.5 - 4), (p[0] + x, p[1] + y)], [11, 9, 0.8], [z, z + 0.016, z + 0.02], n, GREY, 0.9)
    # black veins over the red
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.55 * smoothstep(0.0, -0.09, P @ B.N), REDDK); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 288) / 40) ** 2 - ((X(P)[:, 1] - 416) / 22) ** 2), REDLT, on=["palmT"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 176) / 30) ** 2 - ((X(P)[:, 1] - 142) / 18) ** 2), REDLT, on=["palmL"])
    tree = b.skin(0.0066, 4)
    Z.seams(k, tree, [[(434, 312), (404, 360), (356, 392), (300, 404), (276, 396)], [(412, 366), (372, 412), (318, 434), (290, 450)], [(352, 396), (330, 416), (276, 420), (246, 412)], [(446, 262), (452, 304), (432, 344)]], 0, "body", 0.0048); Z.seams(k, tree, [[(300, 196), (258, 184), (232, 170), (196, 166), (160, 166)], [(258, 184), (240, 158), (206, 144), (158, 130)]], 0, "wingL", 0.0046); Z.seams(k, tree, [[(410, 208), (446, 192), (480, 196)], [(432, 222), (462, 214), (486, 216)]], 0, "wingR", 0.0044); Z.seams(k, tree, [[(284, 230), (306, 208), (334, 196), (360, 196)], [(300, 238), (322, 224), (352, 218)]], 0, "head", 0.0034)
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.035)
    for t in ("wingR", "wingL"):
        C.share(ob, t, "body", 0.5)
    C.share(ob, "head", "body", 0.75); EYE = [(-1.0, -0.65), (-0.3, -0.05), (0.4, 0.5), (1.0, 0.9), (0.85, 0.0), (0.35, -0.6), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#4FD0E0"), (len(u), 1)); c[np.hypot((u - 0.02) / 0.2, (v + 0.1) / 0.55) < 1] = srgb(INK); c[np.hypot((u + 0.12) / 0.1, (v - 0.12) / 0.16) < 1] = 1.0; return c
    L_.eyes(b, k, B, [(at(306, 212, 0.055), B.N - unit(*B.E) * 0.32 + np.array([0, 0, 0.12])), (at(304, 216, 0.05), -B.N * 0.8 - unit(*B.E) * 0.3 - np.array([0, 0, 0.55]))], (0.0245, 0.0155), EYE, look, RED, rimwide=1.22, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    yveltal(*args())
