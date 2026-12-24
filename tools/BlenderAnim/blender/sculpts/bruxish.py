# Bruxish (No. 779) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bruxish.py -- <the export's Bruxish.glb> <out.glb>
# From its two pictures: a fish that has seen itself and approves. A diamond of a body painted pink over yellow with spots of sky blue,
# a heavy-lidded purple eye in a gold ring, great pink lips round a grindstone of teeth, a club of a feeler and small vain
# fins. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
PINK, PINKLT, PINKDK, YEL, YELDK, SKY, SKYLT, SKYDK, PURPLE, PURPLELT, PURPLEDK, LIP, LIPDK, WHITE, INK = "#E070B0", "#F4A6D2", "#A84480", "#F2DC54", "#BCA028", "#84D0E0", "#B8EAF4", "#4C9CB0", "#9460B8", "#BC90DA", "#643A86", "#DE5C9C", "#A03068", "#FAFAF8", "#17131A"
B = L_.Short(250, 440, 0.0020, 0.74); Q = B.q; SL = lambda x: -0.61 * B.k * (x - B.X0) * B.q; at = lambda x, y, d: B.at(x, y, d + SL(x)); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def bruxish(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=PINK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the body: a lozenge swept from the lips to the tail
    M = [(74, 344, 26, 30), (110, 334, 42, 36), (150, 318, 74, 46), (196, 312, 104, 54), (240, 316, 112, 56), (290, 318, 98, 50), (340, 314, 70, 38), (386, 306, 42, 24), (424, 304, 24, 13)]; f = np.linspace(0, 8, 60); C = [np.convolve(np.pad(np.interp(f, range(9), [p[j] for p in M]), 4, mode="edge"), np.ones(9) / 9, "valid") for j in range(4)]; V = [np.array(at(C[0][i], C[1][i], 0.0)) + (UP * math.sin(a) * C[2][i] + N * math.cos(a) * C[3][i]) * Q for i in range(60) for a in np.linspace(0, 2 * math.pi, 45)[:-1]]; F = [[i * 44 + j, i * 44 + (j + 1) % 44, (i + 1) * 44 + (j + 1) % 44, (i + 1) * 44 + j] for i in range(59) for j in range(44)] + [list(range(44))[::-1], [59 * 44 + j for j in range(44)]]; A("body", outward((np.array(V), F)))
    # lips and the grindstone between them
    mo = np.array(at(82, 344, 0.0)); J("maw", ell(np.array(at(86, 346, 0.0)), (46 * Q, 42 * Q, 25 * Q), sub=4), "body", WHITE, "shell")
    for n, y0, y1, r in (("up", 326, 338, 15), ("low", 368, 352, 16)):
        P = [(158, 346, 0.090), (120, y1, 0.092), (76, y0 + 2, 0.070), (46, y0, 0.0), (76, y0 + 2, -0.070), (120, y1, -0.092), (158, 346, -0.090)]; J("lip" + n, T(P, [3, r * 0.75, r, r * 1.05, r, r * 0.75, 3], 24), "body", LIP, "skin")
    J("cupid", T([(56, 316, 0.018), (50, 316, 0.0), (56, 316, -0.018)], [9, 13, 9], 20), "body", LIP, "skin")
    # the feeler, fins, tail
    A("stalk", T([(196, 232, 0.0), (208, 196, 0.0), (222, 174, 0.0)], [26, 15, 13], 24)); J("club", T([(214, 192, 0.0), (228, 166, 0.0), (240, 146, 0.0), (250, 134, 0.0)], [13, 24, 30, 24], 30), "body", PURPLE, "skin")
    lean = lambda k_=0.0: (lambda u, v: SL(u) + k_); pad(b, B, "dorsal", soft([(244, 220), (262, 202), (296, 196), (326, 206), (344, 236), (372, 238), (392, 254), (408, 276), (416, 300), (376, 298), (320, 272), (262, 250)], 1), lean(), SKY, "body", thick=0.026); pad(b, B, "keel", soft([(240, 400), (290, 396), (330, 374), (364, 344), (396, 322), (408, 340), (406, 382), (372, 394), (350, 424), (310, 436), (270, 434)], 1), lean(), PURPLE, "body", thick=0.026)
    pad(b, B, "tail", soft([(396, 292), (448, 272), (484, 254), (516, 262), (522, 286), (504, 306), (500, 316), (518, 336), (520, 360), (496, 374), (464, 356), (440, 332), (396, 318)], 1), lean(), PURPLE, "tail", thick=0.034, fields=[([(450, 306), (478, 288), (520, 284), (504, 304), (500, 318), (520, 342), (482, 330)], SKY)])
    for s in (1, -1): [J(f"fin{s}{i}", T([(270, 350, 0.095 * s), ((270 + u) / 2, (350 + v) / 2, z * s), (u, v, z * s)], [16, 18, 12], 22), "body", PURPLE if i < 2 else SKY, "skin") for i, (u, v, z) in enumerate(((340, 344, 0.135), (322, 372, 0.13), (298, 382, 0.125)))]
    # three lashes over the eye
    for s in (1, -1): [J(f"lash{s}{i}", T([(222 + 6 * i, 268 - 4 * i, (0.108 - 0.002 * i) * s), (246 + 5 * i, 252 - 5 * i, 0.122 * s), (274 + 4 * i, 226 + 4 * i, 0.105 * s)], [5, 7, 1.5], 14), "body", SKY, "skin") for i in range(3)]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    al = lambda fn: (b.paint(fn, None) if False else None); P2 = lambda O: (lambda P: smoothstep(1.3, -1.3, U.apart(X(P), O)))
    b.paint(P2([(110, 300), (150, 298), (176, 290), (196, 262), (210, 288), (204, 330), (190, 372), (226, 392), (262, 380), (312, 360), (348, 356), (380, 336), (366, 306), (334, 314), (336, 292), (366, 288), (396, 318), (420, 316), (420, 340), (340, 440), (240, 452), (150, 420), (110, 380)]), YEL, on=["body"]); b.paint(P2([(66, 300), (120, 300), (146, 322), (156, 356), (148, 392), (120, 404), (66, 390)]), SKY, on=["body"]); b.paint(P2([(118, 282), (150, 254), (168, 256), (166, 280), (146, 292), (124, 292)]), SKY, on=["body"]); b.paint(P2([(190, 336), (206, 330), (240, 330), (262, 340), (262, 384), (226, 390), (200, 372)]), PINK, on=["body"])
    [b.paint(lambda P, x=x, y=y, r=r: smoothstep(1.4, -1.4, np.hypot(X(P)[:, 0] - x, X(P)[:, 1] - y) - r), SKY, on=["body"]) for x, y, r in ((308, 278, 25), (276, 332, 15), (232, 354, 11), (208, 340, 5))]; b.paint(lambda P: smoothstep(1.4, -1.4, np.hypot((X(P)[:, 0] - 232) / 34, (X(P)[:, 1] - 284) / 44) * 34 - 34), YEL, on=["body"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    # teeth ruled on the white
    for s in (1, -1):
        for i in range(6): x = 58 + 16 * i; h = [np.array(at(x + dx, y, 0.0)) + N * s * 46 * Q * math.sqrt(max(0.02, 1 - ((x + dx - 86) / 46) ** 2) * max(0.02, 1 - ((y - 346) / 27) ** 2)) for dx, y in ((-5, 332), (3, 342), (-4, 352), (4, 362))]; J(f"rule{s}{i}", tube(h, [0.0022] * 4, seg=8, per=3), "body", "#A8A6B0")
    b.build(voxel=0.0064, smooth=4, band=0.0028, wband=0.036)
    EYE = [(-0.9, -0.15), (-0.5, 0.35), (0.1, 0.62), (0.7, 0.95), (0.98, 0.45), (0.85, -0.45), (0.35, -0.98), (-0.35, -0.98), (-0.8, -0.65)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u - 0.1) / 0.42, (v + 0.2) / 0.62); c[q < 1] = srgb(LIP); c[q < 0.45] = srgb(PURPLEDK); c[v > 0.02 + 0.55 * u] = srgb(PURPLE); return c
    L_.eyes(b, k, B, [(at(232, 284, 0.0), N * 0.98 - E * 0.1), (at(232, 284, 0.0), -N * 0.98 - E * 0.1)], (0.046, 0.066), EYE, look, YEL, rimwide=1.08, cut=(0.15, 0.3), shut=0.85, lw=0.2); k.export(out)


if __name__ == "__main__":
    bruxish(*args())
