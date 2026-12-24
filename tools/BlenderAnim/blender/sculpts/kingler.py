# Kingler (No. 99) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kingler.py -- <the export's Kingler.glb> <out.glb>
# From its two pictures: a crab that is an escort for its own claw. The one is taller than all the rest of it, a cavern
# of a grip with a dark throat; the other a mere hook. A crown of five spines, a scowl over a pale jaw with tusks and a
# saw of teeth, thin legs braced under the weight. In the picture's pixels (560) on krabby.py's way of a Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

K_ = sibling("krabby"); L_, U, C, D, g = K_.L_, K_.U, K_.C, K_.D, K_.g
ORANGE, ORANGELT, ORANGEDK, CREAM, CREAMLT, CREAMDK, DARK, WHITE, INK = "#E2622E", "#F49466", "#A8421C", *(getattr(K_, n) for n in ("CREAM", "CREAMLT", "CREAMDK", "DARK", "WHITE", "INK"))
B = K_.B = L_.Short(270, 546, 0.0019, 0.68); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0]); horn = K_.horn


def kingler(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=ORANGE: b.add(n, s, c, bone)
    A("shell", ell(at(252, 450, 0.0), (90 * Q, 84 * Q, 50 * Q), sub=5)); A("jaw", ell(at(252, 484, 0.012), (97 * Q, 90 * Q, 46 * Q), sub=5), c=CREAM); A("lip", tube([at(162, 454, 0.05), at(202, 472, 0.15), at(252, 478, 0.178), at(302, 470, 0.15), at(342, 450, 0.05)], [14 * Q, 17 * Q, 18 * Q, 17 * Q, 14 * Q], seg=20, per=9), c=CREAM)
    K_.at, K_.N = at, N; on = K_.seat(b)
    for i, (L, d) in enumerate((([(174, 464), (164, 442), (166, 408)], 0.115), ([(330, 460), (340, 436), (336, 402)], 0.105))):
        d = on(*L[0]) - 0.008; horn(b, f"tusk{i}", L, [17, 14, 1], [d - 0.02, d + 0.002, d + 0.002], "body", CREAMLT, CREAM, 0.8)
    for i, (x, y, d, h) in enumerate(((186, 462, 0.128, 17), (206, 466, 0.155, 16), (226, 468, 0.175, 14), (276, 468, 0.176, 14), (296, 464, 0.158, 17), (316, 458, 0.13, 18))):
        d = on(x, y) - 0.004; horn(b, f"saw{i}", [(x, y + 8), (x, y + 6 - h * 0.4), (x, y + 6 - h)], [9, 6.5, 0.8], [d - 0.014, d - 0.004, d - 0.004], "body", CREAMLT, CREAM, 0.8)
    for i, (r, t, d) in enumerate((((216, 418), (162, 396), 0.02), ((228, 412), (184, 362), 0.02), ((244, 408), (234, 334), 0.02), ((264, 408), (282, 332), 0.016), ((284, 412), (330, 374), 0.01))):
        r, t = np.array(r, float), np.array(t, float); horn(b, f"crown{i}", [tuple(r), tuple((r + t) / 2), tuple(t)], [13, 10, 5], d, "body", ORANGE, ORANGEDK, 1.0, light=ORANGELT)
    # the great claw
    horn(b, "great", [(352, 408), (344, 358), (350, 308), (364, 272), (372, 264)], [3, 34, 42, 33, 24], (0.1, 0.094, 0.084, 0.076, 0.07), "armR", ORANGE, ORANGEDK, 0.8, light=ORANGELT); horn(b, "back", [(368, 296), (416, 322), (444, 366), (446, 424), (432, 472), (398, 492), (356, 474)], [36, 34, 25, 24, 29, 25, 3], (0.07, 0.066, 0.064, 0.064, 0.07, 0.08, 0.1), "armR", ORANGE, ORANGEDK, 0.8, light=ORANGELT); horn(b, "throat", [(398, 346), (408, 392), (404, 440), (386, 470)], [26, 46, 46, 24], (0.06, 0.058, 0.058, 0.066), "armR", DARK, INK, 0.45); horn(b, "wristR", [(334, 482), (380, 498), (424, 472), (430, 452)], [14, 13, 14, 18], (0.0, 0.02, 0.04, 0.05), "armR", CREAM, CREAMDK, 1.0)
    # the small one
    horn(b, "small", [(118, 452), (86, 420), (78, 384), (96, 350), (142, 338)], [20, 27, 26, 20, 1.5], (0.1, 0.1, 0.1, 0.1, 0.1), "armL", ORANGE, ORANGEDK, 0.8, light=ORANGELT); horn(b, "smallb", [(112, 446), (134, 424), (136, 396), (124, 372)], [19, 21, 17, 2], (0.104, 0.108, 0.108, 0.106), "armL", ORANGE, ORANGEDK, 0.8); horn(b, "smallin", [(104, 412), (108, 384), (116, 362)], [15, 15, 9], 0.096, "armL", DARK, INK, 0.5); horn(b, "wristLa", [(180, 486), (148, 498), (120, 494)], [13, 11, 12], (0.05, 0.08, 0.094), "armL", CREAM, CREAMDK, 1.0); horn(b, "wristLb", [(120, 496), (110, 474), (114, 452)], [12, 10, 13], (0.094, 0.098, 0.1), "armL", CREAM, CREAMDK, 1.0)
    # the legs
    for t, KN, f, toes, dd in (("L", (134, 506), (84, 530), ((52, 542), (66, 545)), (0.0, 0.03, 0.04)), ("L", (160, 508), (134, 536), ((112, 545), (124, 547)), (0.1, 0.15, 0.17)), ("L", (142, 494), (104, 524), ((82, 540), (94, 543)), (-0.08, -0.13, -0.15)), ("R", (384, 506), (450, 530), ((482, 540), (512, 538)), (0.0, 0.0, 0.0)), ("R", (358, 508), (396, 536), ((416, 545), (432, 543)), (0.09, 0.14, 0.16)), ("R", (384, 496), (430, 522), ((454, 538), (466, 534)), (-0.08, -0.14, -0.16))):
        r = (190, 494) if t == "L" else (316, 494); n = f"{t}{KN[0]}"; horn(b, "thigh" + n, [r, ((r[0] + KN[0]) / 2, (r[1] + KN[1]) / 2 - 4), KN], [15, 12, 12], dd, "leg" + t, CREAM, CREAMDK, 1.0); horn(b, "shin" + n, [KN, ((KN[0] + f[0]) / 2, (KN[1] + f[1]) / 2), f], [13, 10, 10], [dd[2], dd[2], dd[2] * 1.04], "leg" + t, CREAM, CREAMDK, 1.0)
        for m, (x, y) in enumerate(toes):
            horn(b, f"toe{n}{m}", [f, ((f[0] + x) / 2, (f[1] + y) / 2 - 2), (x, y)], [11, 8, 1.5], [dd[2] * 1.04, dd[2] * 1.05 + 0.008 * m, dd[2] * 1.05 + 0.014 * m], "leg" + t, CREAMLT, CREAMDK, 1.0)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; rim = lambda P: 462 + 0 * dep(P); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - rim(P)), ORANGE, on=["shell", "jaw", "lip"]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - rim(P)), CREAM, on=["shell", "jaw", "lip"]); b.paint(lambda P: 0.55 * smoothstep(494, 530, X(P)[:, 1]), CREAMDK, on=["jaw", "shell"]); b.paint(lambda P: 0.5 * smoothstep(0.0, -0.13, dep(P)) * (X(P)[:, 1] < 462), ORANGEDK, on=["shell"])
    for x in (196, 312):
        b.paint(lambda P, x=x: smoothstep(1.6, 0.8, np.abs(np.hypot((X(P)[:, 0] - x) / 42, (X(P)[:, 1] - 526) / 26) - 1) * 26) * (dep(P) > 0), CREAMDK, on=["jaw"])
    b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.03)
    EYE = [(-1.0, -0.15), (0.0, 0.4), (0.9, 0.9), (1.0, 0.1), (0.6, -0.6), (-0.4, -0.7)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u - 0.12) / 0.2, v / 0.3) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(288, 434, 0.0), N * 0.95 + E * 0.18 + UP * 0.2), (at(214, 440, 0.0), N * 0.95 - E * 0.18 + UP * 0.2)], (0.0415, 0.031), EYE, look, ORANGE, rimwide=1.14, cut=(0.12, 0.5), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    kingler(*args())
