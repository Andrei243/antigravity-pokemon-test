# Gorebyss (No. 368) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gorebyss.py -- <the export's Gorebyss.glb> <out.glb>
# From its two pictures: a ribbon of pink silk with a needle at one end. The brow rises out of the beak in one line, runs
# down the back and up again to a tail like a hand mirror; a plume laid back, a thread of a beard, two shells pinned at
# its breast. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
PINK, PINKLT, PINKDK, PURPLE, PURPLELT, WHITE, INK = "#EE9CC4", "#FACCE0", "#C06A98", "#A484C2", "#C8B0DC", "#FAFAF8", "#17131A"
B = L_.Short(275, 476, 0.0018, 0.8); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * B.k * (x - B.X0) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def gorebyss(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=PINK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    L = [(40, 324), (98, 288), (150, 262), (216, 246), (286, 284), (330, 352), (372, 412), (418, 430), (446, 398), (455, 334), (470, 264), (494, 216)]; R = [2, 13, 42, 57, 50, 45, 39, 29, 20, 14, 10, 6]; S = np.array(C.spline([at(x, y, 0.0) for x, y in L], per=9))
    for i in range(11):
        bn = "head" if i < 3 else "seg2" if i < 5 else "seg1" if i < 7 else "tail"; A(f"loop{i}", tube([tuple(p) for p in S[i * 9:(i + 1) * 9 + 1:3]], [(R[i] + (R[i + 1] - R[i]) * j / 3) * Q for j in range(4)], seg=36, per=3), bn)
    A("brow", ell(at(178, 256, 0.0), (56 * Q, 48 * Q, 52 * Q), sub=5), "head")
    J("mirror", ell(at(502, 208, 0.0), (21 * Q, 9 * Q, 50 * Q), rot=(0, 0, 0), sub=5), "tail", PURPLE)
    sibling("hydreigon").B = B; P = [at(*p) for p in ((150, 214, 0.0), (192, 170, 0.0), (276, 148, 0.0), (330, 130, 0.0), (380, 100, 0.0))]; V, F = outward(sibling("hydreigon").squash(tube(P, [r * Q for r in (9, 15, 17, 14, 1)], seg=24, per=10), P, 0.6)); w = smoothstep(312, 318, np.array(B.back(V)[0][:, 0]))[:, None]; b.add("plume", (V, F), None, "head", tint=srgb(PINK) * (1 - w) + srgb(PURPLE) * w, fuse=False, surface="skin")
    J("beard", T([(196, 306, 0.02), (230, 330, 0.03), (250, 362, 0.03), (252, 396, 0.025)], [13, 11, 7, 1], 20), "head", PINK)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N + 0.61 * B.k * (B.back(P)[0][:, 0] - B.X0) * Q; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    b.paint(lambda P: 0.45 * smoothstep(0.02, -0.1, dep(P)), PINKDK); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 212) / 54) ** 2 - ((X(P)[:, 1] - 206) / 12) ** 2), PINKLT, on=["loop", "brow"])
    for lo, hi in ((325, 341), (370, 396)):
        b.paint(lambda P, lo=lo, hi=hi: smoothstep(lo - 1.4, lo + 1.4, X(P)[:, 1] + 0.12 * (X(P)[:, 0] - 450)) * smoothstep(hi + 1.4, hi - 1.4, X(P)[:, 1] + 0.12 * (X(P)[:, 0] - 450)) * (X(P)[:, 0] > 408), WHITE, on=["loop"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for s, bn in ((1, "finR"), (-1, "finL")):
        c = np.array(at(318, 350, 0.085 * s)); J("shell" + bn, ell(c, (22 * Q, 11 * Q, 25 * Q), sub=4), bn, PURPLE, "shell"); J("knob" + bn, ell(np.array(at(324, 380, 0.088 * s)), (15 * Q, 9 * Q, 11 * Q), sub=4), bn, PURPLE, "shell")
        for i in (-1, 0, 1):
            J(f"rib{bn}{i}", T([(318 + i * 5, 330, 0.085 * s + s * 0.017), (318 + i * 12, 350, 0.085 * s + s * (0.022 - 0.004 * abs(i))), (320 + i * 9, 370, 0.085 * s + s * 0.014)], [1.6, 2.2, 1.6], 10), bn, PURPLELT, "shell")
        for i, (x, y, u, v) in enumerate(((178, 238, 20, -22), (170, 236, 8, -26))):
            h = tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.35 * s), Vector(-N * s))[0]; h = np.array(h); J(f"lash{bn}{i}", tube([h, h + (E * u * 0.6 - UP * v * 0.5) * Q + N * s * 0.012, h + (E * u - UP * v) * Q + N * s * 0.016], [2.2 * Q, 2 * Q, 1 * Q], seg=10, per=5), "head", INK)
    b.build(voxel=0.006, smooth=4, band=0.003, wband=0.03)
    a = np.linspace(0, 2 * math.pi, 29)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.02) / 0.56, v / 0.66); c[q < 1] = srgb(INK); c[np.hypot((u + 0.02) / 0.22, v / 0.4) < 1] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(168, 268, 0.0), N * 0.98 - E * 0.1), (at(168, 268, 0.0), -N * 0.98 - E * 0.1)], (0.0285, 0.0475), EYE, look, PINK, rimwide=1.07, cut=(0.25, 0.4), shut=0.8, lw=0.2); k.export(out)


if __name__ == "__main__":
    gorebyss(*args())
