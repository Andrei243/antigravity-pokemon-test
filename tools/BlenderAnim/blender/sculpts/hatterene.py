# Hatterene (No. 858) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hatterene.py -- <the export's Hatterene.glb> <out.glb>
# From its two pictures: a small pale face that hides in its own hair. A witch's hat, a great orb of hair that goes from sky blue to pink with the
# face at a parting in it, a waist, a bell of pink curls over white that frills out at the floor, and one long blue lock
# that ends in a claw. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
SKY, SKYLT, SKYDK, PINK, PINKLT, PINKDK, WHITE, WHITEDK, FACE, FACEDK, MAUVE, INK = "#A6D2EA", "#D2ECF8", "#6E9EC0", "#F2BAC6", "#FAD8E0", "#C4808E", "#F8F4F6", "#CDC6D2", "#E2DCEC", "#A79EBC", "#B098A6", "#17131A"
B = L_.Short(320, 546, 0.00176, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])

def hatterene(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=PINK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("orb", ell(at(345, 212, 0.0), (82 * Q, 80 * Q, 88 * Q), sub=6), "head", SKY); A("waist", T([(366, 296, 0.0), (366, 322, 0.0), (364, 348, 0.0)], [38, 47, 34], 40)); A("bell", T([(362, 350, 0.0), (346, 392, 0.0), (344, 424, 0.0), (342, 468, 0.0), (330, 506, 0.0), (326, 530, 0.0)], [34, 64, 66, 48, 38, 46], 46))
    for i in range(9): a = i * 2 * math.pi / 9 + 0.2; r = 62 + 14 * (i % 3) + (28 if 2.6 < a < 3.7 else 0); v = E * math.cos(a) + N * math.sin(a); c = np.array(at(326, 512, 0.0)); A(f"frill{i}", tube([c + v * 22 * Q + UP * 10 * Q, c + v * 46 * Q - UP * 14 * Q, c + v * r * Q - UP * 25 * Q], [21 * Q, 17 * Q, 5 * Q], seg=20, per=8), "body", WHITE)
    # the hat: a turned brim tipped back, a cone bent over
    ax_ = unit(*(UP * 0.74 - N * 0.60 + E * 0.24)); c = np.array(at(334, 150, -0.05)); e1 = unit(*np.cross(ax_, N)); e2 = np.cross(ax_, e1); n_ = 56; prof = ((1, 6), (84, 4), (104, -5), (110, -10), (106, -15), (82, -6), (1, -4)); V = [c + (e1 * math.cos(t) + e2 * math.sin(t)) * r * Q + ax_ * h * Q for r, h in prof for t in np.linspace(0, 2 * math.pi, n_ + 1)[:-1]]; F = [[i * n_ + j, i * n_ + (j + 1) % n_, ((i + 1) % 7) * n_ + (j + 1) % n_, ((i + 1) % 7) * n_ + j] for i in range(7) for j in range(n_)]; J("brim", (np.array(V), F), "head", SKY, "fur"); J("cone", tube([c - ax_ * 2 * Q, c + ax_ * 34 * Q, np.array(at(384, 86, -0.12)), np.array(at(408, 48, -0.13)), np.array(at(427, 14, -0.13))], [70 * Q, 48 * Q, 30 * Q, 16 * Q, 1.2 * Q], seg=36, per=9), "head", SKY, "fur")
    # the long lock and its claw
    J("lock", T([(250, 186, 0.02), (224, 214, 0.04), (207, 270, 0.05), (201, 346, 0.055)], [15, 12, 10, 10], 24), "head", SKY, "fur"); J("cuff", ell(at(202, 366, 0.055), (21 * Q, 21 * Q, 20 * Q), sub=5), "head", PINK, "fur"); J("palm", ell(at(202, 404, 0.055), (28 * Q, 26 * Q, 27 * Q), sub=5), "head", SKY, "fur"); [J(f"claw{i}", T([(x, y, 0.06), ((x + u) / 2, (y + v) / 2, 0.075), (u, v, 0.075)], [11, 12, 2.5], 20), "head", SKY, "fur") for i, (x, y, u, v) in enumerate(((186, 410, 126, 433), (194, 420, 168, 480), (210, 420, 222, 480), (196, 416, 190, 470)))]
    # the face at the parting, the wisp under it
    A("face", ell(at(317, 194, 0.110), (29 * Q, 26 * Q, 33 * Q), sub=5), "head", FACE); J("bang", T([(300, 160, 0.120), (322, 156, 0.138), (346, 176, 0.136), (352, 206, 0.132)], [3, 9, 10, 3], 20), "head", SKY, "fur"); J("bangb", T([(300, 160, 0.12), (286, 182, 0.112), (284, 206, 0.112)], [4, 8, 3], 18), "head", SKY, "fur"); J("curl", T([(284, 212, 0.112), (300, 230, 0.130), (324, 228, 0.142), (334, 214, 0.142)], [4, 9, 8, 0.9], 18), "head", SKY, "fur"); J("wisp", T([(320, 224, 0.140), (336, 232, 0.143), (348, 252, 0.142)], [2, 7, 0.9], 14), "head", WHITE, "fur"); J("wispb", T([(330, 226, 0.142), (346, 230, 0.139), (356, 240, 0.137)], [2, 5, 0.9], 14), "head", WHITE, "fur"); [J(f"lidm{i}", T([(x, y, z), (x + 2, y - 6, z), (x + 5, y - 13, z - 0.002)], [1, 2.2, 0.8], 10), "head", PINK, "skin") for i, (x, y, z) in enumerate(((296, 178, 0.150), (304, 175, 0.155), (322, 174, 0.156), (331, 176, 0.152)))]
    # curls of pink over the white
    for i, (L, r) in enumerate((([(350, 362, 0.055), (324, 392, 0.098), (300, 424, 0.090), (302, 456, 0.080), (326, 460, 0.090), (332, 446, 0.092)], 13), ([(364, 356, 0.055), (386, 388, 0.090), (396, 424, 0.080), (390, 452, 0.076), (378, 440, 0.090), (384, 426, 0.095)], 13), ([(316, 404, 0.108), (322, 424, 0.118), (342, 430, 0.122), (348, 418, 0.122)], 8), ([(392, 404, 0.085), (384, 418, 0.105), (366, 416, 0.115), (366, 404, 0.118)], 8))): J(f"swirl{i}", T(L, [r * 0.7] + [r] * (len(L) - 2) + [1], 20), "body", PINK, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(-18, 18, X(P)[:, 1] - 250), PINK, on=["orb"]); b.paint(lambda P: smoothstep(-10, 10, X(P)[:, 1] - 462), WHITE, on=["bell"]); b.paint(poly([(350, 372), (366, 372), (384, 400), (392, 430), (386, 480), (306, 480), (304, 440), (320, 404)], 0.0), WHITE, on=["bell"]); [b.paint(lambda P, x=x, y=y, rx=rx, ry=ry: smoothstep(0.08, -0.08, np.hypot((X(P)[:, 0] - x) / rx, (X(P)[:, 1] - y) / ry) - 1) * (P @ N > 0), WHITE, on=["orb"]) for x, y, rx, ry in ((352, 154, 16, 11), (382, 164, 10, 7), (264, 214, 5, 8))]
    b.build(voxel=0.0066, smooth=4, band=0.0028, wband=0.034)
    0 and k.decal(np.array(at(380, 298, 0.075)), unit(*(N * 0.9 + E * 0.35)), (0.021, 0.021), MAUVE, eps=0.004, rings=8, segs=32, outline=[(0.0, 1.0), (0.28, 0.28), (1.0, 0.0), (0.28, -0.28), (0.0, -1.0), (-0.28, -0.28), (-1.0, 0.0), (-0.28, 0.28)]) if False else None
    EYE = [(-0.95, -0.25), (-0.6, 0.45), (0.0, 0.72), (0.6, 0.62), (0.98, 0.30), (0.75, -0.35), (0.1, -0.72), (-0.6, -0.68)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot((u - 0.1) / 0.14, (v - 0.12) / 0.34) < 1] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(328, 190, 0.15), N * 0.96 + E * 0.2), (at(302, 192, 0.15), N * 0.93 - E * 0.36)], (0.0215, 0.0195), EYE, look, FACE, rimwide=1.0, cut=(0.2, 0.25), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    hatterene(*args())
