# Great Tusk (No. 984) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/greattusk.py -- <the export's Great Tusk.glb> <out.glb>
# From its two pictures: an elephant from when things were worse. Slate-blue under a purple hide that hangs over it like armour, a crest of
# pink spikes from brow to tail, a segmented trunk as thick as a leg, tusks curled right over, and pink fur at its feet.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
HIDE, HIDELT, HIDEDK, BLUE, BLUELT, BLUEDK, PINK, PINKLT, PINKDK, BONE, BONELT, BONEDK, YEL, RED, INK = "#54407A", "#7C66A4", "#362752", "#90ACC4", "#BCD2E4", "#607C96", "#E43A6E", "#F87CA0", "#A81E48", "#EEE8D0", "#FCFAEC", "#C0B692", "#F2D63A", "#C42A48", "#17131A"
B = L_.Short(290, 438, 0.00208, 0.65); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def greattusk(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    from sculptkit import lumpy
    A("body", T([(180, 280, 0.05), (260, 282, 0.02), (340, 290, 0.0), (420, 300, -0.02)], [74, 92, 88, 60], 46)); A("head", ell(at(176, 292, 0.10), (74 * Q, 66 * Q, 74 * Q), sub=5), "head"); A("tailb", T([(420, 310, -0.02), (480, 318, -0.02), (520, 312, -0.02)], [40, 20, 6], 28), "tail")
    # the hide: a dome over the back, its flank edge flaring out, the tail's sheath
    V, F = T([(136, 240, 0.08), (186, 214, 0.05), (256, 206, 0.02), (330, 216, 0.0), (396, 246, -0.012), (446, 280, -0.02)], [36, 54, 63, 57, 40, 20], 46); V = np.array(V); V = V + N * ((V - np.array(at(260, 200, 0.02))) @ N)[:, None] * 0.50; J("dome", (V, F), "body", HIDE, "leather"); J("tailsh", T([(424, 262, -0.02), (470, 282, -0.02), (510, 292, -0.02), (544, 302, -0.02)], [34, 24, 15, 1.2], 28), "tail", HIDE, "leather")
    for s in (1, -1): J(f"skirt{s}", hull([np.array(at(*p)) for p in ((186, 208, 0.150 * s), (240, 184, 0.150 * s), (330, 208, 0.140 * s), (214, 246, 0.215 * s), (270, 250, 0.228 * s), (340, 262, 0.214 * s), (404, 280, 0.180 * s), (400, 250, 0.10 * s), (214, 244, 0.185 * s), (270, 246, 0.195 * s), (340, 258, 0.18 * s), (404, 276, 0.15 * s))], merge=4), "body", HIDE, "leather")
    J("earfar", hull([np.array(at(*p)) for p in ((44, 240, -0.03), (110, 222, 0.0), (130, 238, 0.02), (100, 250, 0.0), (110, 222, -0.03), (110, 244, -0.03))], merge=1), "earR", HIDE, "leather")
    # the trunk in its rings
    G = [(150, 232, 0.150), (136, 278, 0.195), (132, 326, 0.215), (142, 376, 0.218), (162, 412, 0.210)]; J("trunk", T(G, [50, 48, 47, 45, 42], 40), "head", HIDE, "leather"); J("trunkt", ell(at(166, 418, 0.205), (45 * Q, 42 * Q, 23 * Q), sub=5), "head", HIDE, "leather")
    for i, (x, y, z, r) in enumerate(((137, 266, 0.186, 51), (131, 308, 0.210, 50), (136, 350, 0.217, 49), (150, 390, 0.215, 47))): J(f"fold{i}", tube([np.array(at(x, y, z)) + (E * math.cos(a) + N * math.sin(a)) * r * Q for a in np.linspace(0, 2 * math.pi, 41)], [5 * Q] * 41, seg=10, per=1), "head", HIDEDK, "leather")
    # pink spikes: brow, trunk, back, tail
    sp = lambda n, x, y, u, v, d, w, bone, e=0.0: stone(b, n, [np.array(at(x - w, y + 4, d)), np.array(at(x + w, y + 4, d)), np.array(at(x, y + 6, d + 0.022)), np.array(at(x, y + 6, d - 0.022)), np.array(at((x + u) / 2 - w * 0.75, (y + v) / 2, d + e / 2)), np.array(at((x + u) / 2 + w * 0.6, (y + v) / 2, d + e / 2)), np.array(at(u, v, d + e))], bone, PINK, PINKLT, PINKDK, 1)
    for i, (x, y, u, v, d, w) in enumerate(((152, 204, 174, 158, 0.07, 13), (198, 166, 222, 126, 0.05, 15), (228, 150, 264, 114, 0.03, 18), (274, 140, 304, 122, 0.01, 14), (314, 146, 354, 118, 0.0, 18), (352, 166, 398, 150, -0.01, 17), (386, 192, 422, 178, -0.015, 14), (414, 218, 446, 208, -0.02, 13), (440, 256, 464, 238, -0.02, 11), (470, 272, 486, 260, -0.02, 8), (494, 282, 508, 272, -0.02, 7), (516, 290, 530, 280, -0.02, 6))): sp(f"spine{i}", x, y + 6, u, v, d, w * 1.35, "body" if i < 8 else "tail")
    for s in (1, -1): [sp(f"side{s}{i}", x, y, u, v, d * s, 9, "body", 0.012 * s) for i, (x, y, u, v, d) in enumerate(((172, 222, 170, 196, 0.15), (262, 166, 294, 146, 0.11), (222, 204, 236, 186, 0.165)))]
    for i, (x, y, z) in enumerate(((118, 276, 0.232), (136, 272, 0.260), (156, 276, 0.268), (112, 354, 0.268))): J(f"stud{i}", T([(x, y + 22, z - 0.004), (x, y + 4, z + 0.012), (x + 1, y - 18, z - 0.008)], [3, 9, 0.9], 14), "head", PINK, "shell")
    # the tusks, right over
    J("tuskL", T([(312, 392, 0.235), (300, 352, 0.262), (276, 290, 0.278), (240, 222, 0.268), (202, 194, 0.250), (174, 210, 0.245), (168, 248, 0.250)], [24, 25, 23, 20, 16, 11, 1.4], 30), "head", BONE, "shell"); J("tuskR", T([(106, 338, 0.120), (62, 334, 0.100), (24, 294, 0.080), (18, 240, 0.075), (50, 196, 0.085), (92, 190, 0.110), (122, 226, 0.140)], [22, 24, 23, 21, 17, 12, 1.4], 30), "head", BONE, "shell"); J("jowl", T([(218, 336, 0.130), (270, 362, 0.180), (308, 384, 0.215)], [40, 32, 25], 28), "head", BLUE, "skin")
    # legs and their pink fur
    for t, x, y0, y1, d, r, bn in (("L", 300, 336, 420, 0.105, 42, "legL"), ("R", 224, 340, 396, -0.075, 34, "legR"), ("hL", 406, 326, 384, 0.050, 40, "hindL"), ("hR", 350, 336, 380, -0.115, 34, "hindR")):
        A("leg" + t, T([(x, y0, d * 0.8), (x, y1 - 22, d)], [r * 1.1, r], 30), bn); c = np.array(at(x, y1 - 24, d)); J("fur" + t, ell(c, (r * 1.12 * Q, r * 1.10 * Q, 20 * Q), sub=4), bn, PINK, "fur")
        for i in range(14): a = i * math.pi / 7 + 0.15; v = E * math.cos(a) + N * math.sin(a); z_ = 12 if i % 2 else -6; J(f"tuft{t}{i}", tube([c + v * r * 0.70 * Q + UP * (14 + z_) * Q, c + v * r * 1.16 * Q + UP * z_ * Q, c + v * r * 1.46 * Q - UP * (20 - z_) * Q], [17 * Q, 14 * Q, 0.9 * Q], seg=12, per=6), bn, PINK, "fur")
        [J(f"nail{t}{i}", T([(x - 16 + 22 * i, y1 - 10, d + r * Q * (0.75 - 0.2 * abs(i))), (x - 22 + 24 * i, y1 + 2, d + r * Q * (1.05 - 0.2 * abs(i))), (x - 26 + 26 * i, y1 + 10, d + r * Q * (1.2 - 0.2 * abs(i)))], [11, 11, 2], 14), bn, BONE, "shell") for i in (-1, 0, 1)]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.35 * smoothstep(320, 380, X(P)[:, 1]), BLUEDK, on=["body", "leg"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for i, (x, y, r) in enumerate(((360, 298, 14), (374, 272, 9), (390, 294, 8))): h = tree.ray_cast(Vector(np.array(at(x, y, 0.6))), Vector(-N))[0]; J(f"mark{i}", ell(np.array(h), (r * Q, r * 0.35 * Q, r * 1.05 * Q), sub=3), "body", RED, "skin")
    J("lid", hull([np.array(at(*p)) for p in ((206, 278, 0.232), (240, 268, 0.236), (246, 282, 0.232), (212, 290, 0.236), (206, 278, 0.17), (246, 282, 0.17))], merge=1), "head", BLUEDK, "skin") if False else None
    b.build(voxel=0.0078, smooth=4, band=0.003, wband=0.038)
    EYE = [(-0.95, -0.30), (0.0, 0.10), (0.95, 0.55), (0.90, -0.30), (0.10, -0.70), (-0.6, -0.65)]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); c[np.hypot((u + 0.1) / 0.16, (v + 0.2) / 0.3) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(222, 284, 0.2), N * 0.93 + E * 0.36), (at(112, 288, 0.12), N * 0.36 - E * 0.93)], (0.034, 0.028), EYE, look, BLUELT, rimwide=1.1, cut=(0.15, 0.2), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    greattusk(*args())
