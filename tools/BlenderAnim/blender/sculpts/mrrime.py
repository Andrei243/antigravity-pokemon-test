# Mr. Rime (No. 866) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mrrime.py -- <the export's Mr. Rime.glb> <out.glb>
# From its two pictures: a song-and-dance man of ice. A bowler with a bat's wings on it, a hooded face with rings for eyes and a moustache, a
# navy tailcoat round a great belly with a clown's nose for its button, white gloves flung wide, and a cane that is an icicle.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
NAVY, NAVYLT, NAVYDK, FACE, WHITE, BLUE, BLUELT, BLUEDK, ICE, ICELT, ICEDK, NOSE, YEL, INK = "#544C78", "#7E76A4", "#342E50", "#F4C8D0", "#F8F8FA", "#3E78D0", "#6CA0EC", "#244E96", "#7CCCF0", "#C8ECFC", "#4A98C8", "#C84C70", "#F2C638", "#17131A"
B = L_.Short(266, 548, 0.00180, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def mrrime(src, out):
    k = Kit(src, coat="cloth"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=NAVY: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    from sculptkit import slab
    A("belly", ell(at(244, 338, 0.0), (114 * Q, 106 * Q, 96 * Q), sub=6)); A("collar", T([(268, 276, 0.0), (272, 246, 0.0)], [72, 62], 40)); A("hips", ell(at(246, 408, 0.0), (99 * Q, 90 * Q, 58 * Q), sub=5), "body", BLUE)
    A("hood", ell(at(272, 196, 0.0), (88 * Q, 78 * Q, 78 * Q), sub=6), "head"); A("face", ell(at(272, 204, 0.040), (66 * Q, 62 * Q, 54 * Q), sub=5), "head", FACE)
    # the bowler and its wings
    ax_ = unit(*(UP * 0.95 - N * 0.10 + E * 0.10)); c = np.array(at(270, 138, -0.01)); e1 = unit(*np.cross(ax_, N)); e2 = np.cross(ax_, e1); n_ = 60; prof = ((1, 62), (30, 58), (50, 44), (60, 22), (63, 4), (90, -8), (108, -20), (110, -26), (104, -28), (80, -18), (1, -12)); V = [c + (e1 * math.cos(t) + e2 * math.sin(t)) * r * Q + ax_ * h * Q for r, h in prof for t in np.linspace(0, 2 * math.pi, n_ + 1)[:-1]]; m_ = len(prof); F = [[i * n_ + j, i * n_ + (j + 1) % n_, ((i + 1) % m_) * n_ + (j + 1) % n_, ((i + 1) % m_) * n_ + j] for i in range(m_) for j in range(n_)]; J("hat", (np.array(V), F), "head", NAVY, "cloth"); J("band", tube([c + (e1 * math.cos(t) + e2 * math.sin(t)) * 64 * Q + ax_ * 6 * Q for t in np.linspace(0, 2 * math.pi, 61)], [5.5 * Q] * 61, seg=12, per=1), "head", NAVYDK, "cloth")
    for s, O in ((-1, [(206, 160), (152, 128), (134, 86), (112, 76), (84, 86), (42, 130), (66, 128), (108, 126), (84, 176), (126, 158), (200, 184)]), (1, [(326, 214), (384, 194), (420, 170), (440, 184), (458, 256), (440, 236), (420, 214), (402, 266), (390, 244), (326, 240)])): J(f"wing{s}", slab([((x - 266) * Q, -(y - 200) * Q) for x, y in soft(O, 1)], np.array(at(266, 200, -0.02)), E * B.k, UP, 0.034), "head", NAVY, "cloth")
    # face, buttons, shirt front
    J("tash", T([(234, 212, 0.158), (258, 206, 0.176), (284, 202, 0.176), (306, 216, 0.166), (322, 236, 0.150)], [1.4, 11, 13, 11, 1.4], 24), "head", NAVY, "fur"); J("tashb", T([(238, 214, 0.156), (258, 220, 0.166), (280, 212, 0.172)], [1.4, 8, 6], 18), "head", NAVY, "fur"); J("knob", ell(at(228, 342, 0.196), (48 * Q, 26 * Q, 36 * Q), sub=5), "body", NOSE, "skin")
    J("scarfR", ell(at(334, 274, 0.055), (17 * Q, 16 * Q, 17 * Q), sub=4), "body", NAVY, "cloth"); J("scarfL", ell(at(200, 272, 0.045), (15 * Q, 15 * Q, 15 * Q), sub=4), "body", NAVY, "cloth")
    # arms, gloves, cane
    J("armL", T([(202, 278, 0.04), (170, 260, 0.05), (146, 234, 0.06)], [10, 9.5, 9], 20), "armL", BLUE, "skin"); J("gloveL", T([(144, 236, 0.062), (122, 218, 0.068), (84, 208, 0.075), (50, 204, 0.078)], [20, 27, 23, 11], 30), "armL", WHITE, "cloth"); J("thumbL", T([(126, 222, 0.075), (130, 196, 0.080), (130, 184, 0.080)], [13, 10, 6], 20), "armL", WHITE, "cloth"); [J(f"fingL{i}", T([(74, 204 + 10 * i, 0.075 + 0.010 * i), (46, 200 + 9 * i, 0.078 + 0.014 * i)], [11, 8], 18), "armL", WHITE, "cloth") for i in (-1, 1)]
    J("armR", T([(338, 278, 0.04), (366, 292, 0.05), (404, 288, 0.07)], [10, 9.5, 9], 20), "armR", BLUE, "skin"); J("gloveR", T([(400, 292, 0.075), (424, 296, 0.080), (446, 304, 0.080)], [22, 35, 26], 32), "armR", WHITE, "cloth"); J("thumbR", T([(412, 312, 0.105), (402, 322, 0.115), (398, 332, 0.112)], [12, 11, 8], 20), "armR", WHITE, "cloth"); [J(f"fingR{i}", T([(424 + 13 * i, 312, 0.110), (428 + 12 * i, 330, 0.115)], [10, 8], 18), "armR", WHITE, "cloth") for i in (0, 1)]
    G = [np.array(at(*p)) for p in ((494, 302, 0.055), (462, 290, 0.075), (420, 314, 0.095), (458, 334, 0.095), (442, 384, 0.09), (486, 416, 0.085), (512, 492, 0.08))]; H = [G[0]]
    for a_, p, z_ in zip(G, G[1:], G[2:]): H += [p + (a_ - p) * 0.14, p + (z_ - p) * 0.14]
    H.append(G[-1]); J("cane", tube(H, [2 * Q] + [11 * Q] * (len(H) - 2) + [7 * Q], seg=18, per=4), "armR", ICE, "shell")
    # legs, spats, the toes of ice
    A("legL", T([(200, 432, 0.02), (192, 456, 0.025), (200, 486, 0.02)], [52, 42, 21], 32), "legL", BLUE); A("legR", T([(296, 432, 0.02), (310, 452, 0.03), (320, 484, 0.03)], [54, 44, 20], 32), "legR", BLUE)
    J("spatL", T([(202, 484, 0.02), (200, 502, 0.025), (178, 512, 0.03)], [24, 28, 24], 30), "legL", NAVY, "cloth"); J("toeL", T([(182, 514, 0.03), (156, 512, 0.042), (134, 504, 0.05), (122, 496, 0.05)], [24, 38, 43, 36], 36), "legL", ICE, "shell"); J("spatR", T([(320, 484, 0.03), (322, 502, 0.035), (334, 508, 0.04)], [23, 28, 24], 30), "legR", NAVY, "cloth"); J("toeR", T([(330, 510, 0.045), (356, 474, 0.055), (382, 434, 0.06), (390, 418, 0.06)], [22, 35, 41, 26], 36), "legR", ICE, "shell")
    V, F = T([(330, 508, 0.085), (356, 474, 0.112), (380, 436, 0.125), (386, 426, 0.12)], [14, 25, 30, 18], 30); V = np.array(V); o = np.array(at(358, 470, 0.110)); V = V - N * ((V - o) @ N)[:, None] * 0.72; J("sole", (V, F), "legR", ICEDK, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(134, 380), (156, 376), (180, 392), (214, 404), (250, 404), (284, 394), (312, 374), (358, 380), (360, 470), (130, 470)], -9), BLUE, on=["belly", "hips"]); b.paint(lambda P: smoothstep(-1.3, 1.3, X(P)[:, 1] - 392) * (P @ N < -0.02), BLUE, on=["belly", "hips"]); b.paint(poly([(170, 376), (204, 330), (228, 294), (236, 296), (258, 336), (294, 370), (270, 394), (238, 406), (204, 398)], 0.02), WHITE, on=["belly", "hips"]); [b.paint(lambda P, x=x, y=y: smoothstep(0.12, -0.12, np.hypot((X(P)[:, 0] - x) / 10, (X(P)[:, 1] - y) / 20) - 1) * (P @ N > 0), YEL, on=["belly"]) for x, y in ((158, 338), (304, 344))]; b.paint(lambda P: 0.8 * smoothstep(1.2, -0.4, np.abs(X(P)[:, 0] - 222 - 0.02 * X(P)[:, 1])) * (X(P)[:, 1] > 410) * (P @ N > 0), BLUEDK, on=["hips"])
    b.paint(poly([(206, 188), (222, 160), (270, 150), (322, 160), (340, 194), (332, 236), (300, 258), (250, 256), (214, 232)], 0.02), FACE, on=["hood", "face"]); b.paint(lambda P: 1.0 * (P @ N <= 0.02), NAVY, on=["face"])
    b.build(voxel=0.0078, smooth=4, band=0.0032, wband=0.036)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        q = np.hypot((u + 0.05) / 0.66, (v + 0.02) / 0.72); c = np.tile(srgb(WHITE), (len(u), 1)); c[q < 1] = srgb(YEL); c[(q > 0.42) & (q < 0.62)] = srgb("#A87C14"); c[q <= 0.42] = srgb("#FFF6D0"); c[q < 0.0] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(312, 194, 0.1), N * 0.92 + E * 0.36), (at(252, 182, 0.1), N * 0.97 - E * 0.2)], (0.028, 0.043), EYE, look, FACE, rimwide=1.0, cut=(0.3, 0.35), shut=1.0, lw=0.2); k.export(out)


if __name__ == "__main__":
    mrrime(*args())
