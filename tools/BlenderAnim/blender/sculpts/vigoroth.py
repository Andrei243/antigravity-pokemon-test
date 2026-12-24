# Vigoroth (No. 288) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/vigoroth.py -- <the export's Vigoroth.glb> <out.glb>
# From its two pictures: a sloth that cannot sit still. Bent low and roaring with one long arm to the sky and the other to
# the ground, a red flame of a crest over ringed eyes, a brown rim to a mouth all teeth. In the picture's pixels (560)
# on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
FUR, FURLT, FURDK, RED, REDDK, BROWN, MOUTH, TONGUE, CLAW, WHITE, INK = "#ECEAE6", "#FFFFFF", "#AEAAB0", "#E03E54", "#9E2438", "#8E6A4C", "#7C2434", "#E67C88", "#4A484E", "#FCFCFA", "#17131A"
B = L_.Short(270, 548, 0.00178, 0.9); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def vigoroth(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=FUR: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("trunk", T([(256, 330, 0.0), (288, 376, 0.0), (326, 424, 0.0), (350, 452, 0.0)], [74, 72, 64, 52], 44)); A("head", ell(at(196, 294, 0.05), (66 * Q, 62 * Q, 58 * Q), sub=5), "head"); A("jaw", ell(at(188, 346, 0.075), (46 * Q, 44 * Q, 48 * Q), sub=5), "head"); A("neck", T([(210, 310, 0.03), (254, 324, 0.0)], [54, 62], 34), "head")
    A("armR", T([(280, 306, 0.01), (318, 246, 0.02), (346, 188, 0.03), (356, 130, 0.035), (346, 112, 0.035)], [52, 40, 33, 29, 27], 32), "armR"); A("armL", T([(222, 366, 0.06), (178, 408, 0.09), (164, 456, 0.10), (182, 504, 0.115), (206, 520, 0.12)], [50, 38, 34, 30, 26], 32), "armL")
    for i, L in enumerate(([(334, 102, 0.035), (320, 90, 0.04), (302, 82, 0.04)], [(356, 96, 0.035), (348, 78, 0.04), (328, 66, 0.04)])):
        J(f"clawR{i}", T(L, [15, 11.5, 0.8], 18), "armR", CLAW, "shell")
    for i, L in enumerate(([(218, 520, 0.135), (236, 508, 0.14), (246, 484, 0.14)], [(228, 530, 0.125), (248, 524, 0.13), (258, 498, 0.13)])):
        J(f"clawL{i}", T(L, [14, 11, 0.8], 18), "armL", CLAW, "shell")
    A("legR", T([(350, 456, 0.02), (376, 476, 0.05), (362, 500, 0.06), (380, 512, 0.075)], [50, 40, 24, 18], 28), "legR"); A("legL", T([(306, 450, -0.05), (270, 484, -0.05), (262, 516, -0.05), (244, 530, -0.04)], [46, 34, 24, 18], 28), "legL")
    for t, L in (("R", ([(376, 512, 0.09), (394, 520, 0.105), (410, 532, 0.11)], [(388, 508, 0.075), (408, 514, 0.085), (424, 526, 0.09)])), ("L", ([(240, 530, -0.03), (222, 536, -0.02), (206, 546, -0.015)], [(250, 536, -0.05), (232, 542, -0.045), (218, 548, -0.04)]))):
        for i, P in enumerate(L):
            J(f"toe{t}{i}", T(P, [12, 9, 0.8], 16), "leg" + t, CLAW, "shell")
    for i, P in enumerate(([(386, 440, -0.03), (420, 418, -0.05), (438, 374, -0.06)], [(388, 446, -0.03), (418, 436, -0.055), (434, 406, -0.065)], [(384, 452, -0.03), (410, 450, -0.05), (430, 444, -0.06)])):
        J(f"tail{i}", T(P, [24, 18, 0.8], 18), "body", FUR, "fur")
    # crest, nose, the tufts at its cheeks, throat and elbow
    for i, P in enumerate(([(160, 304, 0.155), (150, 270, 0.165), (164, 236, 0.15), (172, 212, 0.13)], [(162, 300, 0.15), (166, 262, 0.16), (178, 240, 0.14), (184, 226, 0.13)], [(156, 300, 0.155), (140, 276, 0.155), (142, 250, 0.14), (156, 226, 0.13)])):
        J(f"crest{i}", T(P, [14, 25, 16, 0.8], 24), "head", RED, "fur")
    J("nose", ell(at(148, 314, 0.165), (16 * Q, 12 * Q, 11 * Q), sub=4), "head", RED); J("ear", T([(236, 262, 0.02), (240, 246, 0.018), (230, 232, 0.018)], [18, 12, 0.8], 18), "head", FUR, "fur"); J("earL", T([(166, 258, -0.03), (160, 240, -0.035), (166, 226, -0.035)], [18, 12, 0.8], 18), "head", FUR, "fur")
    for i, (x, y, u, v, d) in enumerate(((240, 312, 24, -10, 0.09), (246, 328, 26, 6, 0.09), (242, 344, 22, 20, 0.09), (196, 400, -32, 2, 0.13), (202, 412, -26, 20, 0.13), (206, 420, -14, 34, 0.13), (232, 330, 20, -4, -0.03))):
        J(f"tuft{i}", T([(x - u * 0.5, y - v * 0.5, d - 0.01), (x + u * 0.4, y + v * 0.4, d + 0.004), (x + u * 1.3, y + v * 1.3, d)], [15, 11, 0.8], 14), "head" if i not in (3, 4, 5) else "body", FUR, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["head", "jaw", "neck"]; OP = [(144, 326), (170, 318), (202, 316), (216, 326), (216, 352), (206, 374), (182, 382), (160, 372), (150, 350)]; RIM = [(138, 322), (170, 312), (206, 308), (228, 320), (230, 356), (216, 388), (182, 398), (150, 386), (138, 352)]; b.paint(lambda P: 0.42 * smoothstep(0.0, -0.14, dep(P)), FURDK); b.paint(lambda P: 0.35 * smoothstep(440, 510, X(P)[:, 1]), FURDK, on=["trunk", "leg"]); b.paint(poly(RIM, 0.0), BROWN, on=HD); b.paint(poly(OP, 0.0), MOUTH, on=HD); b.paint(poly([(162, 358), (186, 346), (212, 344), (206, 366), (184, 376), (166, 370)], 0.0), TONGUE, on=HD)
    for O in ([(300, 356), (326, 364), (330, 382), (306, 384)], [(326, 396), (352, 408), (352, 424), (330, 422)]):
        b.paint(poly(O, 0.0), BROWN, on=["trunk"]); b.paint(lambda P, O=O: smoothstep(1.3, -1.3, U.apart(X(P), [(x + 14, y) for x, y in O])) * (dep(P) < 0), BROWN, on=["trunk"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    pp = ((182, 294, N * 0.97 + E * 0.2 + UP * 0.05), (134, 294, N * 0.7 - E * 0.7 + UP * 0.05)); H = []
    for x, y, n in pp:
        n = unit(*n); h = np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.05)) + n * 0.4), Vector(-n))[0]); H.append((h, n)); b.paint(lambda P, h=h: smoothstep(0.050, 0.0465, np.linalg.norm((P - h) * [1, 1, 0.95], axis=1)), BROWN, on=["head", "jaw"])
    n = unit(*(N * 0.97 + E * 0.1)); h = np.array(tree.ray_cast(Vector(np.array(at(351, 146, 0.0)) + n * 0.4), Vector(-n))[0]); b.paint(lambda P: smoothstep(19 * Q + 0.0016, 19 * Q - 0.0016, np.linalg.norm(P - h, axis=1)), RED, on=["armR"])
    for i, (x, y, r, l) in enumerate(((154, 324, 7, 18), (198, 318, 8, 20), (176, 320, 5, 12), (168, 380, 8, -18), (200, 378, 8, -18))):
        d = max(on(x, y + (3 if l > 0 else 6)), 0.08) - 0.003; J(f"fang{i}", T([(x, y - (5 if l > 0 else -5), d - 0.008), (x, y + l * 0.45, d + 0.005), (x, y + l, d + 0.003)], [r, r * 0.75, 0.8], 14), "head", WHITE, "shell")
    b.build(voxel=0.0066, smooth=4, band=0.0032, wband=0.036)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.2) / 0.2, (v + 0.04) / 0.32) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, H, (0.032, 0.035), EYE, look, BROWN, rimwide=1.05, cut=(0.22, 0.5), shut=0.95, lw=0.2); k.export(out)


if __name__ == "__main__":
    vigoroth(*args())
