# Rotom (No. 479) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rotom.py -- <the export's Rotom.glb> <out.glb>
# From its two pictures: a spark with a grin. An orange ball drawn up into a horn, with a bud under its chin, inside a
# glow of pale blue that keeps its outline all round; two bolts of plasma for arms that only just touch it. The glow and
# the bolts lie in the plane both of the game's cameras look at square on. The pictures face right and are mirrored. In
# the picture's pixels (512) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
ORANGE, ORANGELT, ORANGEDK, GLOW, GLOWDK, WHITE, BLUE, INK = "#EE7634", "#FAA060", "#BC4E1C", "#8CDCEC", "#5CB4CC", "#F4F8FA", "#2C62D8", "#1C2038"
B = L_.Short(256, 452, 0.0019, 0.84); Q = B.q; MX = lambda X: 512 - X; at = lambda X, Y, d=0.0: B.at(MX(X), Y, d); E, N, UP = -unit(*B.E), B.N, np.array([0, 0, 1.0])


def rotom(src, out):
    k = Kit(src, coat="plastic"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=ORANGE: b.add(n, s, c, bone); M = lambda O: [(MX(x), y) for x, y in O]
    A("ball", ell(at(228, 214, 0.0), (50 * Q, 49 * Q, 45 * Q), sub=5)); A("horn", tube([at(222, 190, 0.0), at(212, 160, 0.0), at(200, 124, 0.0), at(188, 86, 0.0)], [27 * Q, 18 * Q, 12.5 * Q, 5.5 * Q], seg=26, per=9)); A("bud", ell(at(240, 267, 0.0), (20 * Q, 19 * Q, 14 * Q), sub=5))
    # the glow: a cushion behind and before nothing, seen as a rim from both sides
    c = np.array((228, 214)); ring = [(228 + 63 * math.cos(math.radians(t)), 214 - 59 * math.sin(math.radians(t))) for t in (62, 40, 18, 0, -18, -36, -52)]; left = [(228 + 63 * math.cos(math.radians(t)), 214 - 59 * math.sin(math.radians(t))) for t in (-140, -158, -180, -202, -222)]
    O = [(179, 62)] + ring + [(268, 262), (262, 278), (258, 300), (256, 334), (246, 312), (232, 284), (214, 274)] + left + [(181, 160), (178, 110)]
    pad(b, B, "glow", M(O), 0.0, GLOW, "body", thick=0.011, step=5.0)
    # the bolts
    L = [(188, 252), (160, 292), (142, 318), (202, 321), (150, 368), (104, 408), (56, 450), (92, 394), (128, 341), (86, 338), (134, 298)]; LW = [[(170, 272), (138, 312), (130, 328), (108, 328), (140, 300)], [(150, 330), (182, 330), (142, 366), (124, 356)], [(120, 362), (136, 372), (92, 410)]]
    R = [(282, 233), (336, 242), (390, 252), (360, 282), (408, 310), (457, 338), (366, 330), (276, 321), (308, 298), (338, 274), (312, 256)]; RW = [[(306, 244), (366, 256), (342, 272), (324, 256)], [(336, 284), (370, 304), (362, 319), (300, 315)], [(376, 308), (416, 327), (370, 320)]]
    pad(b, B, "boltL", M(L), 0.0, GLOW, "armL", thick=0.026, fields=[(M(w), WHITE) for w in LW], step=4.0); pad(b, B, "boltR", M(R), 0.0, GLOW, "armR", thick=0.026, fields=[(M(w), WHITE) for w in RW], step=4.0)
    X = lambda P: np.stack([MX(B.back(P)[0][:, 0]), B.back(P)[0][:, 1]], 1); b.paint(lambda P: 0.7 * np.exp(-((X(P)[:, 0] - 212) / 17) ** 2 - ((X(P)[:, 1] - 183) / 9) ** 2) * (np.abs(P @ N) > 0.01), ORANGELT, on=["ball", "horn"]); b.paint(lambda P: 0.65 * smoothstep(232, 262, X(P)[:, 1]), ORANGEDK, on=["ball"])
    tree = b.skin(0.005, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(243, 222), (250, 227), (258, 227), (266, 220)]], 0.0, "body", 0.0016)
    b.build(voxel=0.005, smooth=4, band=0.004, wband=0.03)
    a = np.linspace(0, 2 * math.pi, 21)[:-1]; t = 0.42; EYE = [(0.76 * math.cos(s) * math.cos(t) - math.sin(s) * math.sin(t), 0.76 * math.cos(s) * math.sin(t) + math.sin(s) * math.cos(t)) for s in a]
    def look(u, v):
        r = lambda u_, v_: np.hypot((u_ * math.cos(t) + v_ * math.sin(t)) / 0.76, -u_ * math.sin(t) + v_ * math.cos(t)); q = r(u, v); cc = np.tile(srgb("#FAFCFE"), (len(u), 1)); cc[q < 0.62] = srgb(BLUE); cc[q < 0.3] = srgb(INK); cc[np.hypot((u + 0.12) / 0.13, (v - 0.26) / 0.15) < 1] = 1.0; return cc
    L_.eyes(b, k, B, [(at(222, 211, 0.0), N * 0.98 - E * 0.1), (at(262, 202, 0.0), N * 0.7 + E * 0.7)], (0.031, 0.0375), EYE, look, ORANGE, rimwide=1.1, cut=(0.12, 0.5), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    rotom(*args())
