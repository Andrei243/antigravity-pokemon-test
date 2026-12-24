# Beldum (No. 374) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/beldum.py -- <the export's Beldum.glb> <out.glb>
# From its two pictures: one arm of a machine with an eye in its elbow. A cut ball of steel on a black joint, a beam
# reaching over it from the shoulder, a barrel of a body and a collar with three white claws behind. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
STEEL, STEELLT, STEELDK, JOINT, RED, WHITE, INK = "#5E9ABE", "#92C6E0", "#386884", "#1E1C24", "#E03450", "#ECEAE8", "#17131A"
B = L_.Short(270, 392, 0.00145, 0.8); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * 0.8 * (x - 270) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def beldum(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=STEEL: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    c = np.array(at(136, 286, 0.0)); A("ball", ell(c, (70 * Q,) * 3, sub=5), "head"); ga = math.pi * (3 - math.sqrt(5)); D0 = [np.array([math.sqrt(1 - z * z) * math.cos(ga * i), math.sqrt(1 - z * z) * math.sin(ga * i), z]) for i in range(34) for z in (1 - 2 * (i + 0.5) / 34,)]; eye = unit(*(N * 0.66 - E * 0.6 - UP * 0.46)); J("facets", hull([c + d * 80 * Q for d in D0 if d @ eye < 0.62] + [c + eye * 74 * Q * 0.92 + d * 0 for d in (0,)], merge=4), "head", STEEL, "metal")
    J("joint", T([(192, 276, 0.0), (222, 274, 0.0), (250, 276, 0.0)], [44, 50, 52], 34), "body", JOINT)
    ax = unit(*(np.array(at(440, 300, 0.0)) - np.array(at(232, 272, 0.0)))); o = np.array(at(232, 272, 0.0)); L = np.linalg.norm(np.array(at(440, 300, 0.0)) - o); s = unit(*np.cross(ax, UP)); u = np.cross(s, ax)
    ring = lambda t, r, n, q=0.0, e=1.0: [o + ax * L * t + (s * math.cos(a) * e + u * math.sin(a)) * r * Q for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]
    J("barrel", hull(ring(0.02, 52, 10) + ring(0.2, 74, 10) + ring(0.92, 88, 10) + ring(1.0, 86, 10), merge=2), "body", STEEL, "metal")
    for i in range(5):
        a = 0.3 + i * 2 * math.pi / 5; d = s * math.cos(a) + u * math.sin(a); w = np.cross(ax, d); P = [o + ax * L * t + d * r * Q + w * x * Q for t, r, x in ((0.04, 60, 10), (0.04, 60, -10), (0.3, 86, 34), (0.3, 86, -34), (0.86, 96, 36), (0.86, 96, -36), (0.2, 60, 0), (0.9, 70, 0))]; J(f"plate{i}", hull(P, merge=2), "body", STEELLT if i % 2 == 0 else STEEL, "metal")
    J("collar", lathe(o + ax * L * 0.86, ax, [(0, 0), (100 * Q, 0), (106 * Q, 6 * Q), (106 * Q, 66 * Q), (98 * Q, 74 * Q), (0, 74 * Q)], seg=44), "tail", STEEL, "metal"); J("back", lathe(o + ax * (L * 0.86 + 74 * Q), ax, [(0, -0.002), (82 * Q, -0.002), (80 * Q, 6 * Q), (0, 8 * Q)], seg=36), "tail", STEELDK, "metal")
    for i in range(3):
        a = math.pi / 2 + i * 2 * math.pi / 3 - 0.35; p = o + ax * (L * 0.86 + 72 * Q) + (s * math.cos(a) + u * math.sin(a)) * 62 * Q; J(f"claw{i}", tube([p, p + ax * 34 * Q, p + ax * 74 * Q - (s * math.cos(a) + u * math.sin(a)) * 8 * Q], [27 * Q, 19 * Q, 1 * Q], seg=22, per=8), "tail", WHITE, "shell")
    # the beam over its head
    def beam(n, S, col):
        P = []
        for x, y0, y1, w in S:
            P += [at(x, y, d) for y in (y0, y1) for d in (w, -w)]
        J(n, hull(P, merge=2), "body", col, "metal")
    beam("beam0", [(40, 194, 216, 0.022), (54, 190, 222, 0.028)], STEELLT); beam("beam1", [(50, 191, 219, 0.026), (182, 154, 196, 0.044)], STEEL); beam("beam2", [(180, 154, 198, 0.044), (212, 156, 222, 0.05), (262, 184, 236, 0.05)], STEEL); beam("beam3", [(204, 154, 214, 0.05), (262, 184, 236, 0.05), (398, 196, 240, 0.046)], STEELLT)
    b.build(voxel=0.0048, smooth=3, band=0.003, wband=0.02)
    a = np.linspace(0, 2 * math.pi, 29)[:-1]; EYE = [(math.cos(t), math.sin(t) * (1 - 0.08 * abs(math.cos(t)))) for t in a]
    def look(u, v):
        c = np.tile(srgb(JOINT), (len(u), 1)); q = np.hypot(u + 0.08, v); c[q < 0.56] = srgb(RED); c[q < 0.3] = srgb("#8A1428"); c[q < 0.2] = srgb(INK); c[np.hypot(u + 0.26, v - 0.22) < 0.12] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(c, eye)], (46 * Q, 42 * Q), EYE, look, "#8FA8B8", rimwide=1.0, cut=(0.25, 0.35), shut=0.9, lw=0.2, lift=0.006); k.export(out)


if __name__ == "__main__":
    beldum(*args())
