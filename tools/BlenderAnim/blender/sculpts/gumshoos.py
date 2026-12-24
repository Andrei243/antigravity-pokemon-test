# Gumshoos (No. 735) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gumshoos.py -- <the export's Gumshoos.glb> <out.glb>
# From its two pictures, turned about: a detective on the last night of a long case. A mongoose slumped upright under a helmet of
# yellow hair, a red nose and a grin of clenched teeth beneath one weary eye, ragged coat sleeves, and a tail laid out
# behind. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, YEL, YELLT, YELDK, WHITE, GREY, NOSE, CLAW, INK = "#8E6A54", "#B08E78", "#604434", "#E0C858", "#F6E88E", "#AE9434", "#FAFAF8", "#B8BCC4", "#D86A74", "#3E3638", "#17131A"
B = L_.Short(300, 546, 0.00184, 0.84); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def gumshoos(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("base", T([(352, 444, 0.0), (352, 400, 0.0), (368, 350, 0.0), (372, 300, 0.0)], [86, 88, 76, 66], 44)); A("neck", T([(372, 306, 0.0), (386, 256, 0.0), (406, 210, 0.0)], [66, 66, 70], 40), "head"); A("head", ell(at(424, 218, 0.0), (74 * Q, 68 * Q, 68 * Q), sub=5), "head"); A("muzzle", T([(446, 246, 0.0), (468, 250, 0.0)], [44, 33], 30), "head"); A("hump", ell(at(330, 316, 0.0), (52 * Q, 60 * Q, 46 * Q), sub=5))
    # the hair, a helmet with a heavy fringe
    def cap(V):
        V = V.copy(); f = V @ E; V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * (0.25 + 0.55 * np.clip(f, 0, 1)), V[:, 2]); return V * (1 + 0.14 * np.clip(f, 0, 1) ** 2)[:, None]
    J("hair", ell(at(432, 188, 0.0), (86 * Q, 79 * Q, 70 * Q), deform=cap, sub=5), "head", YEL, "fur"); J("hairb", T([(440, 178, 0.0), (396, 168, 0.0), (362, 176, 0.0)], [60, 60, 26], 36), "head", YEL, "fur")
    for i, (x, z) in enumerate(((512, 0.0), (500, 0.045), (482, 0.085), (460, 0.112), (500, -0.045), (482, -0.085), (460, -0.112))): J(f"lock{i}", T([(446, 152, z * 0.55), (490 - (512 - x) * 0.7, 186, z * 1.02), (x + 4, 211, z * 1.06)], [22, 25, 3], 20), "head", YEL, "fur")
    J("nose", ell(at(500, 238, 0.0), (18 * Q, 21 * Q, 16 * Q), sub=4), "head", NOSE, "skin"); [J(f"ear{s}", T([(370, 214, 0.10 * s), (362, 204, 0.128 * s), (366, 186, 0.13 * s)], [24, 22, 12], 22), "ear" if False else "head", BROWN, "fur") for s in (1, -1)]; [J(f"earin{s}", ell(at(366, 204, 0.152 * s), (12 * Q, 9 * Q, 17 * Q), sub=3), "head", CLAW, "skin") for s in (1, -1)]
    # the grin: clenched teeth set round the muzzle, a yellow beard below
    for i, a in enumerate(np.linspace(-2.0, 2.0, 13)):
        o = np.array(at(456, 259, 0.0)); v = E * math.cos(a) + N * math.sin(a); g_ = np.cross(v, UP); rr = 44 - 3 * abs(math.sin(a)); up = 1 if i % 2 else -1; J(f"tooth{i}", hull([o + v * (rr - 8) * Q + g_ * w * Q + UP * z * Q for w in (-7.5, 7.5) for z in (-9, 9)] + [o + v * rr * Q + g_ * w * Q + UP * z * Q for w, z in ((-7, 9 * up), (7, 9 * up), (0, -9 * up), (-6, 0), (6, 0))], merge=1), "head", WHITE if i % 2 else "#E2E0DA", "shell")
    J("lip", tube([np.array(at(456, 274, 0.0)) + (E * math.cos(a) * 40 + N * math.sin(a) * 40) * Q for a in np.linspace(-2.0, 2.0, 15)], [0.8 * Q] + [8 * Q] * 13 + [0.8 * Q], seg=16, per=3), "head", BROWN, "fur"); [J(f"beard{i}", T([(462 - 8 * abs(i), 272, 0.018 * i), (466 - 9 * abs(i), 286, 0.022 * i), (466 - 10 * abs(i), 306 - 5 * (abs(i) % 2), 0.024 * i)], [11, 8, 0.8], 14), "head", YEL, "fur") for i in (-3, -2, -1, 0, 1, 2, 3)]
    # arms in ragged sleeves, haunches, feet
    for s in (1, -1):
        t = "R" if s < 0 else "L"; t = "L" if s < 0 else "R"; A("arm" + t, T([(372, 316, 0.105 * s), (356, 360, 0.14 * s), (372, 398, 0.15 * s)], [40, 33, 24], 28), "arm" + t); [J(f"rag{t}{i}", T([(362, 380, 0.15 * s), ((362 + u) / 2, (380 + v) / 2, z * s), (u, v, z * s)], [22, 14, 0.9], 18), "arm" + t, BROWN, "fur") for i, (u, v, z) in enumerate(((398, 434, 0.16), (376, 446, 0.165), (342, 440, 0.16), (324, 416, 0.15)))]; [J(f"coat{t}{i}", T([(p, q, 0.10 * s), ((p + u) / 2, (q + v) / 2 - 2, 0.12 * s), (u, v, 0.11 * s)], [32, 20, 0.9], 20), "body", BROWN, "fur") for i, (p, q, u, v) in enumerate(((296, 376, 196, 404), (288, 398, 174, 446), (300, 356, 230, 362)))]
        x, fx, d = ((300, 294, 0.09) if s > 0 else (404, 416, -0.08)); gy = 540 if s > 0 else 506; A("leg" + t, T([(x + 6, 440, d * 0.8), (x, 486, d), (fx, gy - 22, d)], [70, 42, 30], 34), "leg" + t); A("foot" + t, T([(fx, gy - 16, d), (fx + 22, gy - 12, d + 0.02 * s)], [24, 18], 24), "leg" + t); [J(f"claw{t}{i}", T([(fx + 22 + 3 * i, gy - 12, d + 0.026 * (i - 1)), (fx + 34 + 3 * i, gy - 8, d + 0.028 * (i - 1)), (fx + 46 + 2 * i, gy + 1, d + 0.03 * (i - 1))], [9, 7, 0.8], 14), "leg" + t, CLAW, "shell") for i in range(3)]
    A("tail", T([(290, 466, -0.02), (224, 488, -0.03), (160, 498, -0.04), (100, 494, -0.045)], [52, 34, 25, 15], 30), "tail"); [J(f"tip{i}", T([(150, 490, z), ((150 + u) / 2, (490 + v) / 2, z), (u, v, z)], [18, 13, 0.9], 18), "tail", c, "fur") for i, (u, v, z, c) in enumerate(((52, 448, -0.045, YEL), (44, 468, -0.03, YEL), (60, 492, -0.03, YEL), (106, 508, -0.045, BROWN), (56, 460, -0.06, YEL)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    bl = lambda P: np.interp(X(P)[:, 1], [256, 300, 360, 420, 480, 520], [384, 394, 398, 392, 366, 330]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 0] - bl(P)) * smoothstep(-1.4, 1.4, X(P)[:, 1] - 262), YEL, on=["base", "neck"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - (478 + 0.02 * (290 - X(P)[:, 0]))) * (X(P)[:, 0] < 262), YEL, on=["tail"]); b.paint(lambda P: 0.4 * smoothstep(0.02, -0.16, dep(P)), BROWNDK, on=["base", "hump", "tail"]); b.paint(lambda P: 0.3 * smoothstep(450, 520, X(P)[:, 1]), BROWNDK, on=["base", "leg"])
    b.build(voxel=0.0072, smooth=4, band=0.0032, wband=0.038)
    EYE = [(-0.98, 0.25), (0.0, 0.3), (0.98, 0.3), (0.85, -0.5), (0.3, -0.95), (-0.4, -0.95), (-0.9, -0.45)]
    def look(u_, v_):
        c = np.tile(srgb(WHITE), (len(u_), 1)); c[(np.abs(v_ + 0.02) < 0.13) & (np.abs(u_ + 0.15) < 0.36)] = srgb(INK); c[v_ > 0.12] = srgb(GREY); return c
    L_.eyes(b, k, B, [(at(450, 226, 0.0), N * 0.86 + E * 0.5 - UP * 0.05), (at(450, 226, 0.0), -N * 0.86 + E * 0.5 - UP * 0.05)], (0.044, 0.042), EYE, look, BROWN, rimwide=1.08, cut=(0.2, 0.25), shut=0.85, lw=0.2); k.export(out)


if __name__ == "__main__":
    gumshoos(*args())
