# Skorupi (No. 451) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/skorupi.py -- <the export's Skorupi.glb> <out.glb>
# From its two pictures: a scorpion that is mostly its frown. A broad low head with great slanted eyes and white pincers
# at its mouth, two balls for arms with a thorn in each, a tail of stacked plates light and dark that rises behind it to
# a ball with two horns. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
LILAC, LILACLT, LILACDK, DARK, DARKLT, DARKDK, WHITE, SHADE, BLUE, BLUEDK, INK = "#8E98CC", "#B0B8E2", "#666EA4", "#4C466E", "#6A6492", "#322E4C", "#F0EEEC", "#C2BFC6", "#2E9CC8", "#1C6C94", "#15141E"
B = L_.Short(290, 548, 0.0017, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def skorupi(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=LILAC: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="shell": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the dark body under and behind, the head
    A("body", tube([at(290, 470, 0.02), at(330, 484, -0.02), at(372, 480, -0.06)], [62 * Q, 66 * Q, 54 * Q], seg=34, per=9), c=DARK); A("head", ell(at(252, 392, 0.06), (100 * Q, 82 * Q, 66 * Q), sub=5), "head"); A("chin", ell(at(248, 440, 0.07), (72 * Q, 62 * Q, 36 * Q), sub=5), "head", LILACDK)
    # the pincers at its mouth
    for i, (L, R, d) in enumerate((([(172, 426), (160, 442), (166, 464), (194, 470)], [17, 25, 24, 6], (0.1, 0.115, 0.13, 0.142)), ([(196, 446), (206, 450), (212, 446)], [12, 9, 1], (0.142, 0.156, 0.16)), ([(326, 428), (322, 444), (304, 464), (274, 474)], [17, 27, 25, 6], (0.1, 0.12, 0.14, 0.152)), ([(284, 452), (270, 454), (262, 448)], [13, 9, 1], (0.152, 0.162, 0.164)))):
        J(f"pincer{i}", tube([at(x, y, e) for (x, y), e in zip(L, d)], [r * Q for r in R], seg=22, per=9), "head", WHITE)
    # the arms: a ball and a thorn
    for t, bn, c, r, d, S, sr in (("L", "armL", (126, 366), 57, 0.05, [(96, 350, 0.072), (66, 338, 0.088), (38, 328, 0.094)], 20), ("R", "armR", (384, 364), 65, 0.04, [(378, 338, 0.128), (374, 362, 0.166), (378, 396, 0.176)], 22)):
        A("ball" + t, ell(at(*c, d), (r * Q, r * Q, r * Q), sub=5), bn); A("joint" + t, tube([at((c[0] + 250) / 2, 392, 0.02), at(*c, d)], [28 * Q, 30 * Q], seg=22), bn); J("thorn" + t, tube([at(*p) for p in S], [sr * Q, sr * 0.72 * Q, 1 * Q], seg=22, per=10), bn, WHITE)
    # the legs: four short hooks a side... two of them seen
    for i, (bn, L, d) in enumerate((("legL", [(206, 470), (180, 486), (166, 510), (166, 540)], (0.07, 0.1, 0.112, 0.112)), ("legL", [(236, 480), (222, 498), (218, 520), (222, 544)], (0.09, 0.116, 0.126, 0.126)), ("legR", [(338, 480), (360, 480), (380, 502), (392, 542)], (0.05, 0.078, 0.09, 0.094)), ("legR", [(356, 474), (392, 474), (414, 498), (418, 540)], (0.01, 0.03, 0.04, 0.044)), ("hindL", [(250, 490), (228, 490), (208, 510), (202, 540)], (-0.08, -0.11, -0.12, -0.12)), ("hindR", [(360, 486), (384, 486), (402, 508), (406, 540)], (-0.1, -0.13, -0.14, -0.14)))):
        J(f"leg{i}", tube([at(x, y, e) for (x, y), e in zip(L, d)], [14 * Q, 14 * Q, 13 * Q, 2 * Q], seg=20, per=9), bn, LILAC if i % 2 == 0 else "#8089C0")
    # the tail: plates like lenses, each with a lip that points back, and the ball with its horns
    PL = [((400, 462), 50, 30, 0.5, DARK), ((436, 420), 50, 28, 0.3, LILAC), ((446, 368), 47, 27, 0.05, DARK), ((446, 316), 45, 26, -0.08, LILAC), ((438, 272), 40, 22, -0.2, DARK)]
    for i, (c, r, h, tl, cc) in enumerate(PL):
        p = np.array(at(*c, -0.07 + 0.006 * i)); ax = unit(*(UP + E * tl)); pr = [(r * math.cos(t) * Q, h * math.sin(t) * Q * (1 if t < 0 else 0.9)) for t in np.linspace(-math.pi / 2, math.pi / 2, 13)]; pr[0] = (0, pr[0][1]); pr[-1] = (0, pr[-1][1]); J(f"plate{i}", lathe(p, ax, pr, seg=40), "tail", cc); s = unit(*(E - ax * (E @ ax))); J(f"lip{i}", tube([p + s * r * 0.45 * Q, p + s * r * 0.95 * Q - ax * 1 * Q, p + s * r * 1.36 * Q - ax * 3 * Q], [h * 0.82 * Q, h * 0.52 * Q, 1 * Q], seg=24, per=9), "tail", cc)
    A("root", tube([at(360, 474, -0.05), at(404, 456, -0.07), at(436, 410, -0.066), at(446, 340, -0.058), at(436, 268, -0.05), at(420, 230, -0.045)], [36 * Q, 30 * Q, 26 * Q, 24 * Q, 22 * Q, 22 * Q], seg=22, per=9), "tail", DARK); J("bulb", ell(at(418, 212, -0.044), (57 * Q, 57 * Q, 56 * Q), sub=5), "tail", DARK)
    J("hornL", tube([at(386, 222, -0.02), at(356, 214, -0.012), at(338, 184, -0.012), at(354, 140, -0.016)], [17 * Q, 21 * Q, 17 * Q, 1 * Q], seg=22, per=10), "tail", WHITE); J("hornR", tube([at(438, 206, 0.024), at(468, 200, 0.02), at(490, 168, 0.012), at(450, 126, 0.006)], [17 * Q, 23 * Q, 18 * Q, 1 * Q], seg=22, per=10), "tail", WHITE)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.5 * smoothstep(0.0, -0.1, P @ N), LILACDK, on=["head", "ball"]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - (432 - 7 * np.abs(np.sin((X(P)[:, 0] - 248) / 17)) + 0.0016 * (X(P)[:, 0] - 248) ** 2)) * (P @ N > 0), LILACDK, on=["head"])
    for x, y, r in ((232, 344, 40), (104, 332, 20), (358, 322, 24)):
        b.paint(lambda P, x=x, y=y, r=r: 0.7 * np.exp(-((X(P)[:, 0] - x) / r) ** 2 - ((X(P)[:, 1] - y) / (r * 0.5)) ** 2) * (P @ N > 0.02), LILACLT, on=["head", "ball"])
    tree = b.skin(0.006, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(196, 366), (216, 346), (236, 364), (258, 340), (276, 362)], [(212, 430), (222, 422), (234, 430), (248, 422), (262, 430), (274, 422), (284, 430)]], 0.0, "head", 0.0013)
    ob = b.build(voxel=0.006, smooth=4, band=0.004, wband=0.034); C.share(ob, "head", "body", 0.8)
    for t in ("armL", "armR"):
        C.share(ob, t, "body", 0.85)
    EYE = [tuple(p[:2]) for p in C.spline([(x, y, 0) for x, y in ((-0.6, 1.0), (0.2, 0.7), (0.8, 0.05), (0.95, -0.6), (0.6, -0.98), (0.0, -0.8), (-0.55, -0.25), (-0.8, 0.45))], per=3, closed=True)]; EYE = [(-x, y) for x, y in EYE][::-1]
    def look(u, v):
        c = np.tile(srgb(BLUE), (len(u), 1)); c[v > 0.35] = srgb("#3EB2DC"); q = np.hypot((u + 0.12) / 0.26, (v + 0.12) / 0.17); c[q < 1] = srgb("#F6F8FA"); c[np.hypot((u + 0.12) / 0.19, (v + 0.12) / 0.125) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(277, 380, 0.06), N * 0.98 + E * 0.18), (at(183, 380, 0.06), N * 0.88 - E * 0.46)], (0.044, 0.067), EYE, look, LILAC, rimwide=1.06, cut=(0.12, 0.5), shut=0.7, lw=0.16); k.export(out)


if __name__ == "__main__":
    skorupi(*args())
