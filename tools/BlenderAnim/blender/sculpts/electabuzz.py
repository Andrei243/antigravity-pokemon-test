# Electabuzz (No. 125) sculpted again from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/electabuzz.py -- <the export's Electabuzz.glb> <out.glb>
# From its two pictures: a prize fighter with a storm in his belly. A pear of a body with a bolt across it, one arm
# cocked over his head and the other thrown out in a punch with a fist as big as his face; a wide flat head, shouting,
# with two knobbed feelers and two spikes; short bowed legs, a ringed tail. In the picture's pixels (560) on latias.py's
# shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; blade = sibling("eternatus").blade
YELLOW, YELLOWLT, YELLOWDK, BLACK, WHITE, MOUTH, TONGUE, INK = "#ECC23C", "#FADF78", "#B48A22", "#2E343C", "#F4F2EC", "#A8424E", "#E08890", "#15151A"
B = L_.Short(262, 540, 0.0018, 0.8); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def electabuzz(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=YELLOW: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="fur": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    ARMS = {"L": ([(186, 292), (152, 236), (150, 196), (180, 150), (222, 124)], (19, 21, 24, 28, 28), (-0.02, -0.045, -0.055, -0.05, -0.036)), "R": ([(286, 292), (330, 274), (376, 266), (424, 278), (456, 290)], (20, 21, 26, 35, 38), (0.02, 0.05, 0.08, 0.11, 0.124))}
    LEGS = {"L": ([(182, 424), (150, 440), (132, 466), (126, 488)], (30, 25, 23, 26), (0.02, 0.05, 0.066, 0.074)), "R": ([(276, 424), (298, 448), (302, 474), (312, 500)], (30, 25, 23, 26), (0.0, 0.016, 0.02, 0.03))}
    A("trunk", tube([at(240, 268, 0.0), at(236, 316, 0.0), at(230, 366, 0.0), at(230, 398, 0.0)], [58 * Q, 76 * Q, 90 * Q, 80 * Q], seg=40, per=9))
    for t in "LR":
        L, R, D_ = ARMS[t]; A("arm" + t, tube([at(*p, d) for p, d in zip(L, D_)], [r * Q for r in R], seg=26, per=10), "arm" + t); L, R, D_ = LEGS[t]; A("leg" + t, tube([at(*p, d) for p, d in zip(L, D_)], [r * Q for r in R], seg=24, per=9), "leg" + t)
    # the fists
    A("fistL", ell(at(240, 118, -0.03), (33 * Q, 30 * Q, 29 * Q), sub=5), "armL"); A("fistR", ell(at(480, 300, 0.13), (42 * Q, 40 * Q, 38 * Q), sub=5), "armR")
    for i, (p, m, e) in enumerate((((236, 96, 0.0), (260, 104, 0.014), (262, 128, 0.02)), ((226, 98, 0.012), (246, 108, 0.03), (246, 132, 0.032)), ((246, 94, -0.02), (270, 104, -0.01), (270, 126, 0.0)), ((250, 96, -0.045), (276, 106, -0.036), (274, 124, -0.02)))):
        A(f"fingL{i}", tube([at(*p), at(*m), at(*e)], [10 * Q, 11 * Q, 9 * Q], seg=16, per=8), "armL")
    for i, (p, m, e) in enumerate((((496, 270, 0.15), (522, 292, 0.158), (518, 322, 0.156)), ((484, 270, 0.17), (508, 296, 0.18), (504, 330, 0.172)), ((470, 274, 0.182), (490, 302, 0.196), (486, 334, 0.184)), ((458, 282, 0.186), (468, 310, 0.2), (468, 334, 0.186)))):
        A(f"fingR{i}", tube([at(*p), at(*m), at(*e)], [12 * Q, 13.5 * Q, 11 * Q], seg=16, per=8), "armR")
    A("thumbR", tube([at(446, 296, 0.17), at(438, 318, 0.182), at(452, 330, 0.186)], [13 * Q, 12 * Q, 10 * Q], seg=16, per=8), "armR")
    for i, (bn, r, tips) in enumerate((("armL", (150, 196, -0.05), ((116, 194), (124, 214), (134, 172))), ("armR", (372, 262, 0.09), ((364, 232), (384, 236), (350, 242))))):
        for j, t in enumerate(tips):
            J(f"tuft{i}{j}", tube([at(r[0], r[1], r[2]), at((r[0] + t[0]) / 2, (r[1] + t[1]) / 2, r[2]), at(t[0], t[1], r[2] - 0.004)], [16 * Q, 12 * Q, 1 * Q], seg=18, per=8), bn, YELLOW)
    # the head: broad and flat, cheeks out to points, the jaw dropped
    A("head", ell(at(238, 222, 0.036), (80 * Q, 66 * Q, 48 * Q), sub=5), "head"); A("cheekR", tube([at(280, 232, 0.034), at(308, 246, 0.026), at(326, 252, 0.02)], [40 * Q, 22 * Q, 6 * Q], seg=24, per=9), "head"); A("cheekL", tube([at(196, 232, 0.05), at(172, 246, 0.05), at(160, 252, 0.05)], [36 * Q, 20 * Q, 6 * Q], seg=24, per=9), "head"); A("snout", ell(at(214, 246, 0.108), (34 * Q, 26 * Q, 22 * Q), sub=5), "head"); A("jaw", ell(at(228, 280, 0.072), (42 * Q, 38 * Q, 23 * Q), sub=5), "head")
    for i, (L, R, d) in enumerate((([(196, 196), (176, 180), (152, 170)], (13, 7, 7), (0.06, 0.066, 0.07)), ([(260, 192), (280, 182), (296, 178)], (15, 8, 7), (0.03, 0.02, 0.016)))):
        J(f"feeler{i}", tube([at(x, y, e) for (x, y), e in zip(L, d)], [r * Q for r in R], seg=18, per=8), "head", YELLOW); J(f"knob{i}", ell(at(L[2][0] + (-6 if i == 0 else 6), L[2][1] - 4, d[2]), (13 * Q, 13 * Q, 13 * Q), sub=4), "head", YELLOWLT)
    for i, (L, d) in enumerate((([(208, 188), (202, 148), (194, 104)], 0.06), ([(226, 186), (224, 142), (218, 92)], 0.04))):
        J(f"spike{i}", tube([at(x, y, d) for x, y in L], [12 * Q, 8 * Q, 0.8 * Q], seg=18, per=9), "head", YELLOW)
    # the feet and their claws
    for t, p, d, TO in (("L", (112, 500), 0.084, [((92, 504), (62, 512), 0.1), ((108, 512), (94, 526), 0.124), ((138, 500), (150, 506), 0.05)]), ("R", (328, 510), 0.044, [((348, 518), (360, 538), 0.072), ((364, 512), (388, 526), 0.05), ((300, 506), (290, 512), 0.0)])):
        A("foot" + t, ell(at(*p, d), (34 * Q, 30 * Q, 20 * Q), sub=5), "leg" + t)
        for i, (m, e, dd) in enumerate(TO):
            A(f"toe{t}{i}", tube([at(*p, d), at(*m, dd)], [16 * Q, 14 * Q], seg=18, per=7), "leg" + t); J(f"claw{t}{i}", tube([at(*(np.array(m) * 0.9 + np.array(e) * 0.1), dd), at(*((np.array(m) + e) / 2), dd + 0.004), at(*e, dd + 0.004)], [10 * Q, 9 * Q, 1 * Q], seg=16, per=8), "leg" + t, WHITE, "shell")
    TL = [(250, 440, -0.06), (290, 462, -0.08), (336, 454, -0.086), (376, 426, -0.086), (408, 386, -0.08)]; A("tail", tube([at(*p) for p in TL], [16 * Q, 15 * Q, 14 * Q, 14 * Q, 13.5 * Q], seg=22, per=10), "tail")
    # painted: the bolt, the slashes, the V on the brow, the rings of the limbs
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.55 * smoothstep(0.0, -0.11, dep(P)), YELLOWDK, on=["trunk", "head", "arm", "leg"]); b.paint(lambda P: 0.45 * smoothstep(400, 450, X(P)[:, 1]), YELLOWDK, on=["trunk"])
    b.paint(poly([(158, 318), (182, 300), (212, 306), (238, 302), (222, 326), (262, 320), (190, 402), (200, 356), (146, 366)]), BLACK, on=["trunk"]); b.paint(poly([(322, 324), (280, 344), (212, 392), (262, 384), (322, 356)]), BLACK, on=["trunk"]); b.paint(poly([(322, 372), (296, 384), (262, 410), (296, 408), (322, 394)]), BLACK, on=["trunk"])
    for i, y in enumerate((296, 332, 368, 402)):
        b.paint(lambda P, y=y: smoothstep(9, 7, np.abs(X(P)[:, 1] - y - 0.16 * np.abs(X(P)[:, 0] - 240)) + 0.05 * np.abs(X(P)[:, 0] - 240)) * (dep(P) < -0.045), BLACK, on=["trunk"])
    b.paint(poly([(168, 194), (206, 220), (258, 184), (252, 206), (204, 246), (178, 216)], 0.04), BLACK, on=["head"])
    def rings(name, key, tab, stripes):
        L, R, D_ = tab; S = np.array(C.spline([at(*p, d) for p, d in zip(L, D_)], per=30)); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; t = t / t[-1]
        def f(P):
            i = np.argmin(((P[:, None] - S[None]) ** 2).sum(2), 1); u = t[i]; return np.clip(sum(smoothstep(w + 0.006, w - 0.006, np.abs(u - c)) for c, w in stripes), 0, 1)
        b.paint(f, BLACK, on=[name])
    rings("armL", "L", ARMS["L"], ((0.08, 0.05), (0.26, 0.045), (0.62, 0.05), (0.78, 0.04))); rings("armR", "R", ARMS["R"], ((0.1, 0.05), (0.27, 0.035), (0.4, 0.025), (0.62, 0.035), (0.74, 0.035))); rings("legL", "L", LEGS["L"], ((0.3, 0.08), (0.62, 0.09))); rings("legR", "R", LEGS["R"], ((0.3, 0.09), (0.62, 0.09))); rings("tail", "t", ([p[:2] for p in TL], None, [p[2] for p in TL]), ((0.14, 0.05), (0.34, 0.05), (0.54, 0.05), (0.73, 0.045), (0.9, 0.035)))
    b.paint(poly([(192, 262), (216, 264), (250, 256), (284, 240), (278, 268), (252, 290), (222, 296), (200, 284)], 0.03), MOUTH, on=["head", "snout", "jaw", "cheek"]); b.paint(poly([(204, 282), (226, 274), (256, 272), (264, 278), (244, 292), (220, 294)], 0.05), TONGUE, on=["head", "snout", "jaw"])
    from mathutils import Vector
    tree = b.skin(0.0062, 4); hit = lambda x, y: np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.6), Vector(-N))[0])
    for i, (x, y, L) in enumerate(((198, 262, 13), (262, 252, 20))):
        h = hit(x, y); blade(b, f"fang{i}", h - N * 0.004, h + N * 0.004 - UP * L * Q, 6.5 * Q, 5 * Q, E, "head", WHITE, mid=0.25)
    Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(200, 240), (203, 243)], [(214, 240), (217, 242)]], 0.0, "head", 0.002)
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.034); C.share(ob, "tail", "body", 0.6)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, 0.9), (0.0, 0.4), (1.0, -0.2), (0.7, -0.75), (-0.2, -0.75), (-0.9, 0.1)]; EYE = [(-x, y) for x, y in EYE][::-1]
    def look(u, v):
        c = np.tile(srgb("#FBFAF4"), (len(u), 1)); c[np.hypot((u + 0.15) / 0.2, (v + 0.12) / 0.42) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(230, 230, 0.05), N * 0.98 + E * 0.08), (at(178, 224, 0.05), N * 0.8 - E * 0.6)], (0.0265, 0.0225), EYE, look, YELLOW, rimwide=1.16, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    electabuzz(*args())
