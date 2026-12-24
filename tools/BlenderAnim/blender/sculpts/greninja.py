# Greninja (No. 658) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/greninja.py -- <the export's Greninja.glb> <out.glb>
# From its two pictures: a ninja frog in a low crouch. Its own rose tongue wound round its neck and streaming behind like
# a scarf, a masked head with a blue visor's horn, one pale horn and one dark over a band of cyan, white-ringed eyes; one
# webbed hand planted before it, the other flung back, a leg folded and a leg stretched, white blisters on every joint.
# Laid out in the picture's pixels on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad; squash = sibling("hydreigon").squash
BLUE, BLUELT, NAVY, CYAN, CREAM, CREAMDK, ROSE, ROSEDK, WHITE, INK = "#2C55A8", "#4B7CCB", "#1B3570", "#74CDE6", "#EFE5A6", "#C4B66E", "#EA7F92", "#B84E66", "#F2F4F8", "#141722"
B = L_.Short(268, 545, 0.00165, 0.76); Q = B.q; at = B.at


def fin(k, name, O, d, bone, colour, thick=0.017):
    """A hard horn: the hull of an outline, thicker along its middle."""
    m = np.mean(O, 0); P = [at(x, y, d + s * thick * 0.25) for x, y in O for s in (1, -1)] + [at(m[0], m[1], d + s * thick) for s in (1, -1)]; V, F = hull(P, merge=5); k.add(name, (V, F), colour, bone, fuse=False, surface="skin")


def web(b, k, n, w, T, d, bone, r=9.5):
    """A webbed hand or foot: rays to round pads from the wrist w, pale skin between them; T: (X, Y, depth) of each pad."""
    p = np.array(at(*w, d))
    for i, t in enumerate(T):
        e = np.array(at(*t)); b.add(f"ray{n}{i}", tube([p, (p + e) / 2 + (0, 0, 0.004), e], [r * 1.05 * Q, r * 0.62 * Q, r * 0.7 * Q], seg=14, per=6), BLUE, bone); b.add(f"pad{n}{i}", ell(e, (r * 1.55 * Q, r * 1.55 * Q, r * 0.95 * Q), sub=4), BLUE, bone)
    for i in range(len(T) - 1):
        a, e = np.array(at(*T[i])), np.array(at(*T[i + 1])); m = p + ((a + e) / 2 - p) * 0.66; V, F = hull([x + y for x in (p, p + (a - p) * 0.86, p + (e - p) * 0.86, m) for y in ((0, 0, 0.0035), (0, 0, -0.0035), B.N * 0.003, -B.N * 0.003)], merge=4); k.add(f"web{n}{i}", (V, F), CREAM, bone, fuse=False, surface="skin")


def greninja(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone)
    A("trunk", tube([at(278, 412, 0.0), at(262, 438, 0.0), at(248, 458, -0.01)], [27 * Q, 30 * Q, 27 * Q], seg=30, per=8)); A("loin", tube([at(256, 460, 0.0), at(288, 458, 0.01)], [24 * Q, 23 * Q], seg=26))
    # the folded leg on our side, the stretched one, the feet
    A("legR", tube([at(280, 462, 0.02), at(318, 456, 0.055), at(350, 434, 0.08)], [23 * Q, 31 * Q, 26 * Q], seg=28, per=8), "legR"); A("shinR", tube([at(352, 438, 0.08), at(352, 470, 0.05), at(324, 494, 0.02)], [23 * Q, 15 * Q, 9 * Q], seg=22, per=8), "legR"); web(b, k, "R", (324, 494), [(298, 504, 0.035), (332, 508, 0.07), (374, 500, 0.05)], 0.02, "legR", 8.5)
    A("legL", tube([at(246, 464, -0.02), at(220, 460, -0.02), at(200, 444, -0.015)], [23 * Q, 27 * Q, 25 * Q], seg=26, per=8), "legL"); A("shinL", tube([at(200, 448, -0.015), at(172, 472, 0.0), at(140, 498, 0.01)], [25 * Q, 14 * Q, 9 * Q], seg=22, per=8), "legL"); web(b, k, "L", (140, 498), [(66, 524, 0.03), (110, 534, 0.055), (152, 522, 0.05)], 0.01, "legL", 9)
    # the planted arm before it, the other flung back
    A("armL", tube([at(262, 418, 0.05), at(242, 440, 0.095), at(240, 474, 0.105), at(238, 498, 0.105)], [20 * Q, 21 * Q, 12 * Q, 10 * Q], seg=20, per=8), "armL"); web(b, k, "H", (238, 498), [(184, 530, 0.125), (230, 542, 0.155), (284, 528, 0.13)], 0.105, "armL", 9.5)
    A("armR", tube([at(300, 412, -0.01), at(338, 366, -0.03), at(388, 332, -0.045), at(432, 302, -0.05), at(444, 294, -0.05)], [20 * Q, 14 * Q, 18 * Q, 8.5 * Q, 8.5 * Q], seg=20, per=8), "armR"); web(b, k, "A", (438, 298), [(440, 262, -0.035), (486, 250, -0.05), (496, 286, -0.05)], -0.05, "armR", 8)
    # the head, wide and flat, in its mask
    A("skull", ell(at(290, 376, 0.05), (56 * Q, 50 * Q, 40 * Q), sub=5), "head"); A("snout", tube([at(294, 392, 0.075), at(300, 406, 0.112)], [32 * Q, 16 * Q], seg=26, per=6), "head")
    X = lambda P: B.back(P)[0]
    fin(k, "hornL", [(176, 282), (240, 336), (258, 380), (244, 408), (232, 384), (222, 348)], 0.05, "head", CREAM, 0.02); fin(k, "hornR", [(333, 272), (342, 332), (334, 376), (314, 372), (318, 320)], 0.04, "head", NAVY, 0.018); fin(k, "visor", [(270, 306), (304, 352), (318, 384), (306, 422), (292, 384), (280, 350)], 0.128, "head", NAVY, 0.013)
    V, F = hull([at(x, y, d) for x, y, d in ((246, 330, 0.03), (330, 324, 0.02), (334, 352, 0.055), (250, 356, 0.07), (290, 340, 0.075), (290, 334, 0.0), (330, 326, -0.01))], merge=5); k.add("band", (V, F), CYAN, "head", fuse=False, surface="skin")
    # the tongue: once round the neck, then out behind
    n = 26; V = [at(281 + 56 * math.cos(a), 408 + 22 * math.sin(a) * 1.0, 0.045 + 0.085 * math.sin(a)) for a in np.linspace(-0.3, math.pi * 1.62, n)]; k.add("scarf", outward(tube(V, [15 * Q] * n, seg=18, per=3)), ROSE, "body", fuse=False, surface="skin")
    P = [at(228, 394, 0.02), at(200, 358, -0.01), at(158, 324, -0.03), at(122, 306, -0.035), at(94, 304, -0.035)]; k.add("tongue", outward(squash(tube(P, [12 * Q, 15 * Q, 18 * Q, 20 * Q, 16 * Q], seg=22, per=9), P, 0.62)), ROSE, "body", fuse=False, surface="skin")
    # the pale breast, white blisters on the joints
    pad(b, B, "breast", [(248, 414), (300, 414), (296, 446), (286, 466), (278, 456), (270, 480), (262, 458), (252, 462)], lambda u, v: 0.064 + 0 * v, CREAM, "body", thick=0.026)
    for i, (x, y, d, r, h, bone) in enumerate(((348, 428, 0.115, 21, 19, "legR"), (195, 442, 0.02, 21, 24, "legL"), (240, 450, 0.122, 17, 20, "armL"), (390, 330, -0.03, 23, 15, "armR"))):
        k.add(f"blister{i}", ell(at(x, y, d), (r * Q, 15 * Q, h * Q), rot=(0, 0, 31), sub=4), WHITE, bone, fuse=False, surface="skin")
    b.paint(lambda P: 0.6 * smoothstep(0.0, -0.1, P @ B.N), NAVY); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 1] - 440) / 16) ** 2) * (P @ B.N > 0.04), BLUELT, on=["leg", "trunk"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 1] - 352) / 12) ** 2), BLUELT, on=["skull"])
    ob = b.build(voxel=0.0055, smooth=4, band=0.004, wband=0.035)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.8)
    EYE = [(1.0, -0.15), (0.95, 0.0), (0.5, 0.2), (-0.3, 0.7), (-1.0, 1.0), (-0.95, 0.0), (-0.45, -0.75), (0.5, -0.7)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u - 0.0) / 0.42, (v + 0.12) / 0.55); c[q < 1] = srgb("#E86E86"); c[np.hypot((u - 0.0) / 0.13, (v + 0.12) / 0.4) < 1] = srgb(INK); return c
    f = unit(*(B.N * 0.9 + np.array([0, 0, 0.12]))); L_.eyes(b, k, B, [(at(264, 388, 0.05), unit(*(f - unit(*B.E) * 0.42))), (at(328, 384, 0.05), unit(*(f + unit(*B.E) * 0.5)))], (0.0285, 0.0225), EYE, look, BLUE, rimwide=1.1, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    greninja(*args())
