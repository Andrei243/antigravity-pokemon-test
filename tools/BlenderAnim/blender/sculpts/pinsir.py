# Pinsir (No. 127) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pinsir.py -- <the export's Pinsir.glb> <out.glb>
# From its two pictures: a stag beetle in a rage, off the ground with it. A barrel of a body in bands, a mouth standing
# open on edge with a ladder of teeth, two great horns set with thorns, arms like wire that end in claws, and round
# stumps of legs kicked wide. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; blade = sibling("eternatus").blade
BROWN, BROWNLT, BROWNDK, HORN, HORNLT, HORNDK, WHITE, BLACK, INK = "#A2826E", "#C0A28E", "#74594A", "#CDC9CC", "#ECEAEC", "#9A969E", "#F4F2EC", "#1C1719", "#17130F"
B = L_.Short(288, 512, 0.0018, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def pinsir(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="shell": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("barrel", tube([at(308, 246, 0.0), at(312, 296, 0.0), at(326, 348, 0.0), at(338, 394, 0.0)], [82 * Q, 101 * Q, 105 * Q, 84 * Q], seg=48, per=9))
    # the horns and their thorns
    HN = (("L", [(236, 246), (196, 218), (164, 180), (146, 136), (160, 94)], (32, 33, 28, 19, 1.5), (0.03, 0.044, 0.05, 0.05, 0.05)), ("R", [(350, 222), (372, 186), (378, 140), (354, 84), (300, 36)], (32, 34, 31, 22, 1.5), (0.0, 0.004, 0.008, 0.012, 0.016)))
    for t, L, R, d in HN:
        P = [at(x, y, e) for (x, y), e in zip(L, d)]; J("horn" + t, tube(P, [r * Q for r in R], seg=28, per=11), "head", HORN); S = np.array(C.spline(P, per=20)); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; rr = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, len(R)), R) * Q
        for i, (f, a) in enumerate(((0.3, 0.2), (0.36, 2.9), (0.46, 1.4), (0.54, -0.1), (0.6, 3.2), (0.72, 0.5), (0.78, 2.6), (0.5, 4.6), (0.34, 4.2), (0.68, 4.9))):
            j = int(f * (len(S) - 1)); tx = T[j]; u = unit(*np.cross(tx, N)); w = np.cross(u, tx); o = u * math.cos(a) + w * math.sin(a) * (1 if w @ N > 0 else -1); blade(b, f"thorn{t}{i}", S[j] + o * rr[j] * 0.7, S[j] + o * (rr[j] + 15 * Q), 7.5 * Q, 7.5 * Q, tx, "head", HORNLT, mid=0.3)
    # arms like wire
    for t, bn, L, R, d in (("L", "armL", [(224, 332), (196, 326), (150, 312), (120, 272), (92, 224)], (15, 13, 9.5, 8.5, 9.5), (0.05, 0.066, 0.078, 0.084, 0.086)), ("R", "armR", [(404, 280), (450, 276), (482, 268), (490, 226), (492, 176)], (17, 13, 12, 10, 11), (-0.004, 0.0, 0.004, 0.008, 0.01))):
        J("arm" + t, tube([at(x, y, e) for (x, y), e in zip(L, d)], [r * Q for r in R], seg=20, per=11), bn, BROWN)
        for i, j in enumerate((1, 2)):
            J(f"elbow{t}{i}", ell(at(*L[j], d[j]), ((R[j] + 4) * Q,) * 3, sub=4), bn, BROWNLT if i else BROWN)
    A("shoulderR", ell(at(406, 280, -0.004), (30 * Q, 29 * Q, 28 * Q), sub=5)); A("shoulderL", ell(at(226, 332, 0.05), (22 * Q, 22 * Q, 21 * Q), sub=5))
    for t, bn, p, r, d, CL in (("L", "armL", (84, 206), 21, 0.088, (((66, 200), (42, 186)), ((86, 186), (92, 152)), ((102, 204), (128, 192)))), ("R", "armR", (488, 154), 24, 0.012, (((468, 146), (452, 122)), ((486, 132), (478, 110)), ((506, 142), (514, 118))))):
        J("palm" + t, ell(at(*p, d), (r * Q, r * 0.9 * Q, r * Q), sub=5), bn, BROWN)
        for i, (m, e) in enumerate(CL):
            q = (np.array(m, float) + e) / 2 + ((0, -4) if i == 1 else (0, 5)); J(f"claw{t}{i}", tube([at(*m, d + 0.008), at(*q, d + 0.02), at(*e, d + 0.022)], [9.5 * Q, 8.5 * Q, 1.5 * Q], seg=16, per=9), bn, HORNLT)
    # the legs: stumps, kicked wide, blunt claws
    for t, bn, h, p, r, d, CL in (("L", "legL", (284, 416, 0.05), (252, 444), 44, 0.084, (((226, 452), (196, 474), 0.11), ((250, 480), (254, 508), 0.1), ((238, 440), (222, 446), 0.15))), ("R", "legR", (404, 380, 0.02), (438, 372), 44, 0.05, (((452, 404), (458, 434), 0.06), ((418, 372), (402, 386), 0.118), ((448, 352), (452, 368), 0.12)))):
        A("hip" + t, tube([at(*h), at(*p, d)], [32 * Q, 34 * Q], seg=24), bn); A("leg" + t, ell(at(*p, d), (r * Q, r * Q, r * Q), sub=5), bn)
        for i, (m, e, dd) in enumerate(CL):
            J(f"nail{t}{i}", tube([at(*m, dd), at((m[0] + e[0]) / 2, (m[1] + e[1]) / 2, dd + 0.008), at(*e, dd + 0.004)], [13 * Q, 13 * Q, 6 * Q], seg=18, per=8), bn, HORNLT)
    # painted: light and dark, the bands
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; band = lambda P: X(P)[:, 1] + 0.18 * (X(P)[:, 0] - 312) - 0.0011 * (X(P)[:, 0] - 312) ** 2 * np.sign(dep(P) + 1e-9) + 0.0
    b.paint(lambda P: 0.55 * smoothstep(0.02, -0.12, dep(P)), BROWNDK, on=["barrel", "leg", "shoulder"]); b.paint(lambda P: 0.45 * smoothstep(376, 460, X(P)[:, 1]), BROWNDK, on=["barrel"]); b.paint(lambda P: 0.7 * np.exp(-((X(P)[:, 0] - 268) / 24) ** 2 - ((X(P)[:, 1] - 198) / 12) ** 2) * (dep(P) > 0), BROWNLT, on=["barrel"])
    M = lambda P: np.hypot((X(P)[:, 0] - 302 - 0.12 * (X(P)[:, 1] - 314)) / 39, (X(P)[:, 1] - 314) / 53)
    for y in (306, 352, 392, 420):
        b.paint(lambda P, y=y: smoothstep(1.9, 0.9, np.abs(band(P) - y)) * ((M(P) > 1.12) | (dep(P) < 0)), "#4E3A30", on=["barrel"])
    b.paint(lambda P: smoothstep(1.03, 0.97, M(P)) * (dep(P) > 0.05), BLACK, on=["barrel"])
    from mathutils import Vector
    tree = b.skin(0.0062, 4); hit = lambda x, y: np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.6), Vector(-N))[0])
    for i in range(6):                                  # the ladder of teeth, in from both sides
        y = 280 + 13.5 * i; hw = 39 * math.sqrt(max(0.05, 1 - ((y - 314) / 53) ** 2)); cx = 302 + 0.12 * (y - 314)
        for s in (1, -1):
            x0, x1 = cx + s * (hw - 5), cx + s * 4; a, m, e = hit(x0, y - 3), hit((x0 + x1) / 2, y - 1), hit(x1, y + 2); J(f"tooth{i}{s}", tube([a - N * 0.002, m - N * 0.001, e - N * 0.001], [5 * Q, 4.8 * Q, 1.5 * Q], seg=14, per=7), "body", WHITE)
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.034)
    for t in ("legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, 1.0), (0.0, 0.35), (1.0, -0.35), (0.75, -0.85), (-0.2, -0.8), (-0.9, 0.0)]; EYE = [(-x, y) for x, y in EYE][::-1]
    def look(u, v):
        c = np.tile(srgb("#FBFAF6"), (len(u), 1)); c[np.hypot((u + 0.2) / 0.17, (v + 0.2) / 0.42) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(320, 242, 0.0), N * 0.97 + E * 0.1), (at(254, 264, 0.0), N * 0.86 - E * 0.5)], (0.0355, 0.029), EYE, look, BROWN, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    pinsir(*args())
