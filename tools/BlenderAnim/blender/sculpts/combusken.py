# Combusken (No. 256) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/combusken.py -- <the export's Combusken.glb> <out.glb>
# From its two pictures: a young cock in the middle of a kick. A yellow column of a neck with no shoulders, orange breeches,
# one grey foot planted and the other thrown up sole foremost, both arms flung wide in ragged sleeves with three white
# claws in each. The female's crest is the shorter. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
YELLOW, YELLOWLT, YELLOWDK, ORANGE, ORANGELT, ORANGEDK, BEAK, GREY, GREYDK, CLAW, IRIS, INK = "#F6D266", "#FCEBA6", "#C4983A", "#E6703A", "#F49A66", "#A8461E", "#EE8A3C", "#A29A94", "#6E6662", "#F4F2EE", "#EA7A3A", "#17131A"
B = L_.Short(285, 548, 0.0018, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def combusken(src, out, female=False):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=YELLOW: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", T([(311, 216, 0.0), (306, 262, 0.0), (300, 306, 0.0), (296, 342, 0.0)], [49, 45, 46, 54], 40), "head"); A("chest", T([(296, 330, 0.0), (286, 376, 0.0)], [54, 56], 40)); A("hips", ell(at(284, 404, 0.0), (62 * Q, 60 * Q, 56 * Q), sub=5), c=ORANGE)
    A("thighL", T([(296, 414, -0.03), (296, 430, -0.03)], [54, 52], 36), "legR", ORANGE); A("thighR", T([(250, 384, 0.06), (200, 360, 0.11), (184, 362, 0.12)], [52, 52, 48], 36), "legL", ORANGE)
    # the foot that stands
    A("shin", T([(274, 470, -0.03), (246, 488, -0.02), (238, 506, -0.01)], [19, 15, 16], 22), "legR", GREY)
    def talon(n, p, q, r, bn, d0, d1):
        v = np.array([q[0] - p[0], q[1] - p[1]], float); v /= np.hypot(*v); A(n, T([(*p, d0), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (d0 + d1) / 2 + 0.006), (*q, d1)], [r * 1.15, r, r * 0.85], 18), bn, GREY); e = (d1 - d0) * 0.3; J(n + "c", T([(q[0] - v[0] * 5, q[1] - v[1] * 5, d1), (q[0] + v[0] * 12, q[1] + v[1] * 12, d1 + e), (q[0] + v[0] * 30, q[1] + v[1] * 30 + 2, d1 + e)], [r * 0.82, r * 0.66, 0.8], 14), bn, CLAW, "shell")
    for i, (q, d) in enumerate((((212, 520), 0.05), ((254, 522), 0.075), ((276, 512), 0.0), ((222, 488), -0.05))):
        talon(f"toeS{i}", (238, 506), q, 11, "legR", -0.01, d)
    # the foot that kicks
    J("knee", ell(at(200, 366, 0.205), (24 * Q, 12 * Q, 27 * Q), sub=4), "legL", GREY); A("shinK", T([(204, 376, 0.18), (184, 384, 0.215), (174, 352, 0.225)], [20, 18, 21], 22), "legL", GREY)
    for i, (q, d) in enumerate((((146, 300), 0.245), ((180, 296), 0.25), ((120, 318), 0.24), ((172, 398), 0.24))):
        talon(f"toeK{i}", (174, 350) if i < 3 else (178, 376), q, 12, "legL", 0.225, d)
    # the arms, their sleeves ragged, three claws each
    for t, L, dr, CL in (("L", [(262, 296, 0.05), (206, 252, 0.09), (150, 222, 0.11), (126, 210, 0.115)], (-0.92, 0.38), ((52, 196), (54, 216), (64, 236))), ("R", [(332, 306, -0.02), (388, 336, -0.04), (444, 370, -0.05), (468, 384, -0.052)], (0.86, -0.5), ((516, 440), (502, 440), (488, 432)))):
        A("arm" + t, T(L, [27, 23, 27, 27], 26), "arm" + t); x, y, d = L[3]; v = E * dr[0] + UP * dr[1]; shag(J, "cuff" + t, at(x, y, d), v, 26 * Q, 11, 0.042, "arm" + t, YELLOW, lift=0.55, seed=2)
        for i, (u, w) in enumerate(CL):
            J(f"claw{t}{i}", T([(x, y + (i - 1) * 11, d + (i - 1) * 0.004), ((x + u) / 2, (y + w) / 2 - 4, d + 0.008), (u, w, d + 0.004)], [11, 10, 0.8], 16), "arm" + t, CLAW, "shell")
    s = 0.76 if female else 1.0; sibling("hydreigon").B = B
    for i, (x, y, d, r) in enumerate(((284, 130, 0.03, 14), (384, 92, 0.0, 17), (418, 150, -0.02, 14))):
        x, y = 318 + (x - 318) * s, 176 + (y - 176) * s; P = [at(318, 182, d * 0.5), at((318 + x) / 2 + 2, (178 + y) / 2, d), at(x, y, d)]; J(f"plume{i}", sibling("hydreigon").squash(tube(P, [8 * Q, r * Q, 0.8 * Q], seg=20, per=10), P, 0.6), "head", ORANGE, "fur")
    shag(J, "tuft", at(316, 178, 0.0), UP, 15 * Q, 7, 0.03, "head", YELLOW, lift=0.8, seed=3); shag(J, "ruffA", at(300, 312, 0.0), -UP * 0.9 - E * 0.1, 50 * Q, 13, 0.05, "body", YELLOW, lift=0.45, seed=5)
    J("beak", T([(270, 238, 0.0), (250, 246, 0.0), (226, 252, 0.0)], [19, 13, 1.5], 20), "head", BEAK, "shell"); J("beakb", T([(270, 252, 0.0), (254, 258, 0.0), (238, 259, 0.0)], [13, 9, 1.2], 18), "head", "#D0682A", "shell"); J("tail", T([(250, 436, -0.06), (222, 444, -0.09), (186, 450, -0.10)], [26, 20, 1], 20), "body", ORANGE, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    zz = lambda P: 346 + 26 * (np.abs(((np.arctan2(dep(P), (X(P)[:, 0] - 288) * Q) * 9 / (2 * math.pi)) % 1) * 2 - 1) - 0.5); BO = ["chest", "hips", "head"]; b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - zz(P)), ORANGE, on=BO); b.paint(lambda P: 0.45 * smoothstep(400, 470, X(P)[:, 1]), ORANGEDK, on=["hips", "thighL"]); b.paint(lambda P: 0.45 * smoothstep(370, 408, X(P)[:, 1]), ORANGEDK, on=["thighR"]); b.paint(lambda P: 0.4 * smoothstep(0.0, -0.08, dep(P)), YELLOWDK, on=["head", "arm"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 296) / 20) ** 2 - ((X(P)[:, 1] - 184) / 9) ** 2) * (dep(P) > 0), YELLOWLT, on=["head"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.03)
    EYE = [(-0.9, 0.0), (-0.2, 0.75), (0.75, 1.0), (0.95, 0.0), (0.4, -0.9), (-0.45, -0.8)]
    def look(u, v):
        c = np.tile(srgb(IRIS), (len(u), 1)); c[np.hypot((u + 0.05) / 0.2, (v + 0.05) / 0.5) < 1] = srgb(INK); c[np.hypot(u + 0.12, v - 0.28) < 0.13] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(292, 228, 0.0), N * 0.97 - E * 0.2), (at(292, 228, 0.0), -N * 0.97 - E * 0.2)], (0.0245, 0.0375), EYE, look, YELLOW, rimwide=1.1, cut=(0.3, 0.5), shut=1.1, lw=0.22); k.export(out)


if __name__ == "__main__":
    combusken(*args())
