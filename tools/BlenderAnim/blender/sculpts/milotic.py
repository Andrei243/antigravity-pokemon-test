# Milotic sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/milotic.py -- <the export's Milotic.glb> <out.glb>
#
# From the references: a serpent of pale cream whose neck rises like a swan's out of one great standing coil; behind the
# coil its body turns to sky blue under a black net of large scales and comes round to a tail held up as a fan of four
# blue petals, a red one in each. A small face bowed like a swan's under a tall pointed crest, a red brow over each deep
# red eye, two red feelers that sweep up and curl over like the halves of a heart, and from behind the brows two long red
# fins that fall like hair, broad and torn at their ends.
# The body, the fan and the hair are traced in the 3D picture's own pixels as the game's front camera sees them: px(X, Y,
# away) is a pixel of the picture and how far behind the middle it lies. The back camera looks from the other side, so it
# sees the same shape turned round. Its weights go by the distance along the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

fi = sibling("finneon")
Vane, ramp, cutout, eyes_of, so, round_px = fi.Vane, fi.ramp, fi.cutout, fi.eyes_of, fi.so, fi.round_px
Bird = fi.Bird

CREAM, CREAM2, CREAM3 = "#E9DCB0", "#F4EBCA", "#CFBD8E"
RED, RED2, RED3 = "#E33F5F", "#F55A76", "#BC2C4C"
BLUE, BLUE2, BLUE3, NET, INK = "#0FA2E4", "#38BDF4", "#0A84C8", "#15171E", "#2A0C16"
E, N, UP = np.array([0.853, 0.522, 0.0]), np.array([-0.522, 0.853, 0.0]), np.array([0, 0, 1.0])      # right, away and up of the front camera
S = 0.00228


def px(X, Y, away=0.0):
    return E * (X - 185) * S + N * away + UP * (502 - Y) * S


# the middle of its body from the tail's root to the nape: pixels, half its thickness, how far away
ROWS = [(361, 291, 8, 0.115), (376, 313, 12.5, 0.115), (404, 333, 15.5, 0.115), (434, 352, 17.5, 0.115), (450, 380, 18.5, 0.115), (435, 408, 20.5, 0.12), (398, 415, 23, 0.13), (352, 401, 25, 0.15), (312, 377, 27, 0.17), (270, 347, 29, 0.195), (225, 325, 30, 0.21),
        (178, 315, 29, 0.205), (133, 325, 29, 0.165), (97, 350, 34, 0.095), (83, 388, 38.5, 0.02), (103, 430, 45, -0.055), (158, 453, 49.5, -0.1), (213, 434, 49.5, -0.115), (242, 390, 43, -0.115), (239, 342, 35.5, -0.095), (225, 296, 28.5, -0.075), (209, 257, 24, -0.06), (194, 224, 22, -0.05)]
LINE = spline([px(x, y, d) for x, y, _, d in ROWS], n=420); RAD = np.interp(np.linspace(0, 1, 420), np.linspace(0, 1, len(spline([(r[2], 0, 0) for r in ROWS]))), spline([(r[2], 0, 0) for r in ROWS])[:, 0]) * S
_k = spline([(i, 0, 0) for i in range(len(ROWS))], per=8)[:, 0]; _q = spline([px(x, y, d) for x, y, _, d in ROWS], per=8); _s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))]); LONG = _s[-1]
KEY = np.interp(np.linspace(0, LONG, 420), _s, _k); RAD = np.interp(KEY, np.arange(len(ROWS)), [r[2] * S for r in ROWS])      # each sample's row, its radius
T, SIDE, OUT = frames(LINE)
TURNS = np.concatenate([[0], np.cumsum(LONG / 419 / (2.15 * (RAD[1:] + RAD[:-1]) / 2))])                               # how many scales along it is
BLUE_TO = 11.55                                                                                                        # the row where the blue gives way to cream


def along(P):
    P = np.asarray(P, float)
    return np.concatenate([((q[:, None] - LINE[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(len(P) // 3000, 1))])


def add_body(b):
    b.add("coil", tube(LINE[::6], RAD[::6], seg=26, per=1), CREAM, "body")
    def turn(P):
        j = along(P); d = P - LINE[j]; return j, np.arctan2((d * OUT[j]).sum(1), (d * SIDE[j]).sum(1)) / (2 * math.pi)
    def blue(P):
        j, a = turn(P); return inside(KEY[j] + 0.22 * np.cos(4 * math.pi * a) - BLUE_TO, 0.03), j, a
    def net(P):
        w, j, a = blue(P); u, v = TURNS[j], 2 * a; p, q = (u + v) % 1, (u - v) % 1; d = np.minimum(np.minimum(p, 1 - p), np.minimum(q, 1 - q)) * 1.5 * RAD[j]
        rim = inside(np.abs(KEY[j] + 0.22 * np.cos(4 * math.pi * a) - BLUE_TO) - 0.075, 0.03)
        return np.maximum(inside(d - np.clip(RAD[j] * 0.21, 0.0055, 0.0125), 0.004) * w, rim) * smoothstep(0.35, 0.9, KEY[j])
    lit = lambda P: ((P - LINE[along(P)]) @ unit(0.3, -0.5, 0.8)) / RAD[along(P)]
    b.paint(lambda P: 0.8 * smoothstep(0.2, 0.85, lit(P)), CREAM2); b.paint(lambda P: 0.75 * smoothstep(-0.25, -0.9, lit(P)), CREAM3)
    b.paint(lambda P: blue(P)[0], BLUE); b.paint(lambda P: 0.75 * blue(P)[0] * smoothstep(0.1, 0.8, lit(P)), BLUE2); b.paint(lambda P: 0.7 * blue(P)[0] * smoothstep(-0.3, -0.9, lit(P)), BLUE3)
    b.paint(net, NET)


H, G = np.array([-0.004, -0.064, 0.688]), 1.15                                    # the head's middle and how much it is grown about it


def h(*q):
    return H + np.array(q) * G


def add_head(b):
    b.add("skull", ell(h(0, 0.012, 0.012), np.array([0.079, 0.086, 0.08]) * G), CREAM, "head"); b.add("face", tube([h(0, -0.01, -0.012), h(0, -0.05, -0.062), h(0, -0.076, -0.103)], np.array([0.072, 0.053, 0.0285]) * G, seg=22), CREAM, "head")
    b.add("cheek", ell(h(0.034, -0.024, -0.03), np.array([0.044, 0.056, 0.054]) * G), CREAM, "head", mirror=True)
    b.add("crest", tube([h(0, -0.004, 0.05), h(0, -0.006, 0.1), h(0, -0.004, 0.152), h(0, 0.0, 0.203), h(0, 0.004, 0.25)], np.array([0.06, 0.04, 0.026, 0.0155, 0.003]) * G, seg=20), CREAM, "head")
    lit = lambda P: inside(H[2] - 0.13 - P[:, 2], 0.01) * inside(np.hypot(P[:, 0] - H[0], P[:, 1] - H[1]) - 0.16, 0.01)
    b.paint(lambda P: 0.85 * lit(P) * smoothstep(-0.01, -0.09, P[:, 1] - H[1]) * smoothstep(-0.1, 0.02, P[:, 2] - H[2]), CREAM2)
    b.paint(lambda P: 0.7 * lit(P) * smoothstep(0.19, 0.25, P[:, 2] - H[2]), CREAM2)


EYE, LOOK = h(0.063, -0.058, -0.014), unit(0.72, -0.69, 0.04)
BROW = [(157, 213), (153, 197), (157, 181), (167, 166), (181, 157), (196, 159), (210, 166), (219, 180), (222, 200), (214, 204), (206, 190), (192, 184), (180, 194), (169, 205), (161, 212)]


def add_brows(b, tree):
    P = [((x - 181) * S * 0.92, (207 - y) * S * 1.12) for x, y in spline([(x, y, 0) for x, y in BROW], per=5, closed=True)[:, :2]]
    for s in (1, -1):
        m = np.array([s, 1, 1]); f = so.Face(tree, EYE * m + (H[0] * (1 - s), 0, 0), LOOK, 1) if s > 0 else so.Face(tree, (EYE - (2 * H[0], 0, 0)), LOOK, -1)
        V, F = cutout(f.at, P, 0.0125, 0.008, 0.013); d = V - f.p; q = np.array(P); e = np.roll(q, -1, 0) - q; w = np.stack([d @ f.x, d @ f.y], 1)
        g = np.clip(((w[:, None] - q[None]) * e[None]).sum(2) / np.maximum((e * e).sum(1), 1e-12), 0, 1); near = np.sqrt(((w[:, None] - q[None] - g[..., None] * e[None]) ** 2).sum(2)).min(1)
        V = V - f.n * (0.0105 * (1 - smoothstep(0, 0.017, near)))[:, None]                                     # its edge comes down to the skin
        b.add(f"brow{s}", (V, F), None, "head", tint=ramp(near / 0.02, [(0, RED3), (0.35, RED), (1, RED2)]), fuse=False, surface="skin")
    for s, L in ((1, [(172, 206, -0.132), (196, 180, -0.125), (222, 146, -0.1), (245, 111, -0.08), (257, 86, -0.07), (254, 74, -0.065), (242, 74, -0.06), (224, 87, -0.055)]),
                 (-1, [(133, 199, -0.098), (111, 184, -0.095), (86, 163, -0.08), (67, 143, -0.065), (62, 128, -0.055), (70, 115, -0.05), (90, 109, -0.045), (118, 112, -0.04)])):
        V, F = outward(tube([px(*q) for q in L], [0.0128, 0.0122, 0.0108, 0.0098, 0.009, 0.0085, 0.0075, 0.004], seg=10, per=6)); b.add(f"feeler{s}", (V, F), RED, "head", fuse=False, surface="skin")


def flow(axis):
    """The red of a long fin: folds that run down it, darker along one side."""
    A = np.array(axis, float)
    def tone(P):
        L = spline([(x, y, w) for x, y, w in A], n=60); j = ((P[:, None] - L[None, :, :2]) ** 2).sum(2).argmin(1); t = np.gradient(L[:, :2], axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
        v = ((P - L[j, :2]) * np.stack([t[j, 1], -t[j, 0]], 1)).sum(1) / L[j, 2]
        return ramp(v, [(-1.0, RED3), (-0.72, RED), (-0.2, RED), (0.05, RED2), (0.3, RED), (0.52, RED2), (0.8, RED), (1.0, RED3)])
    return tone


NEAR = ([(203, 160), (226, 199), (247, 232), (271, 262), (298, 293), (326, 318), (348, 341)], [(329, 340), (345, 381), (306, 369), (304, 390)], [(304, 390), (279, 362), (260, 334), (244, 304), (231, 273), (221, 243), (211, 214), (196, 180)], [(200, 170, 8), (232, 235, 14), (262, 288, 22), (292, 330, 30), (325, 365, 36)])
FAR = ([(172, 200), (174, 250), (187, 286), (197, 320), (201, 350), (197, 380), (187, 396)], [(182, 386), (150, 416), (151, 387), (135, 395)], [(135, 395), (150, 364), (157, 335), (159, 300), (157, 262), (150, 205)], [(160, 200, 10), (166, 260, 10), (177, 310, 19), (174, 355, 25), (166, 405, 28)])


def add_hair(b, long):
    """The two fins that fall from behind the brows; long: how far their ends come, against his. Longer ones swing out, over the coil."""
    for s, (right, torn, left, axis), away, lean, bend in ((1, NEAR, -0.03, 0.17, 0.05), (-1, FAR, -0.018, 0.27, -0.05)):
        o = np.array(axis[0][:2], float)
        def g(P):
            Q = []
            for p in P:
                d = np.array(p, float) - o; w = (long - 1) * float(smoothstep(60, 200, np.hypot(*d))); a = -math.radians(24 if s > 0 else -40) * w; d = d * (1 + w); Q.append(tuple(o + (d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a))))
            return Q
        smooth = lambda P: [tuple(q[:2]) for q in spline([(x, y, 0) for x, y in P], per=5)]
        f = Vane(b, f"hair{s}", "head", px(o[0], o[1], away), o, E, UP + N * (lean + (0 if s > 0 else 0.3 * (long - 1))), S, cup=bend, mirror=False)
        f.shape(smooth(g(right)) + g(torn) + smooth(g(left))[1:], 0.01, flow([(*g([q[:2]])[0], q[2] * (1 + (long - 1) * 0.5)) for q in axis]), smooth=False, fine=15, bulge=0.009)


PETALS = [([(357, 292), (341, 270), (325, 236), (317, 205), (319, 178), (329, 146), (344, 160), (357, 185), (364, 215), (365, 252)], round_px((348, 237), 10.5, 33, turn=8), 0.012),
          ([(359, 290), (350, 245), (349, 205), (356, 172), (380, 131), (391, 158), (394, 190), (389, 222), (378, 258), (366, 288)], [(362, 275), (365, 240), (361, 210), (369, 198), (377, 210), (375, 245)], 0.004),
          ([(361, 290), (378, 238), (394, 194), (412, 168), (438, 152), (438, 180), (430, 210), (413, 240), (388, 270)], [(367, 277), (383, 240), (389, 217), (400, 210), (405, 219), (393, 246)], -0.004),
          ([(362, 292), (394, 246), (420, 213), (445, 198), (469, 193), (462, 222), (443, 251), (411, 277), (380, 291)], [(376, 281), (400, 250), (414, 235), (424, 234), (421, 248), (401, 271)], -0.012)]


def add_fan(b):
    o = np.array([360.0, 290.0]); f = Vane(b, "fan", "tailFin", px(361, 292, 0.115), o, E, UP, S * 1.1, cup=0.12, mirror=False)
    for petal, heart, shift in PETALS:
        f.shape(petal, 0.0085, (BLUE3, BLUE2), per=5, edge=20, fine=15, bulge=0.0015, shift=shift); f.shape(heart, 0.019, (RED, RED2), per=4, edge=8, fine=15, shift=shift)


# the red eye: its inner side cut slantwise by the brow, u outward
CUT = [(-0.92, -0.9), (-0.45, -1.0), (0.1, -0.98), (0.62, -0.7), (0.94, -0.2), (0.96, 0.3), (0.74, 0.72), (0.34, 1.0), (0.0, 0.42), (-0.4, -0.14)]


def milotic(src, out, long=1.0):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b); tree = b.skin(0.0078, 5)
    add_brows(b, tree); add_hair(b, long); add_fan(b)
    def weigh(P, W, bi):
        # by the distance along the body, each joint's turn passed softly to the next
        t = KEY[along(P)]; q = P - H; t = np.where((np.hypot(q[:, 0], q[:, 1]) < 0.17) & (q[:, 2] > -0.06 + 1.9 * np.clip(q[:, 1] + 0.02, -0.12, 0.2)), 22.0, t); W[:] = 0
        J = [("tailFin", -9), ("tail", 3.5), ("body", 7.5), ("seg1", 9.6), ("seg2", 12.2), ("seg3", 15.2), ("seg4", 16.6), ("seg5", 18.2), ("seg6", 20.0), ("seg7", 21.0), ("head", 21.8), (None, 99)]
        at = lambda e, w: smoothstep(e - w, e + w, t)
        for (bone, a), (_, c) in zip(J, J[1:]):
            W[:, bi[bone]] = (1 if a < 0 else at(a, 0.4 if a > 19 else 1.0)) - (0 if c > 90 else at(c, 0.4 if c > 19 else 1.0))
        return np.maximum(W, 0)
    k.weigh = weigh; b.build(voxel=0.0078, smooth=5, band=0.005)
    eyes_of(b, tree, EYE, LOOK, (0.032, 0.0415), CUT, [(None, lambda u, v: ramp((u + 1) / 2, [(0, "#8E0A30"), (0.7, "#BE1240"), (1, "#D42A54")]), None), (so.oval(0.5, 0.5, (0.06, -0.1)), "#120810", None), (so.oval(0.24, 0.24, (0.0, -0.02)), "#FFFFFF", None)], INK, brow=(0.12, 0.75), line=0.22, fine=0.012, rim=1.12, base=0.002)
    k.export(out)


if __name__ == "__main__":
    milotic(*args())
