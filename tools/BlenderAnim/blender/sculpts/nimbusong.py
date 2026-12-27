# Nimbusong (No. 2334 of our own) sculpted again from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nimbusong.py -- <the export's Nimbusong.glb> <out.glb>
# From its drawing: a choir bird that hangs in the air as one great crescent. A long neck rises out of a mantle of cloud
# that lies round its shoulders like an open collar; under the mantle the wings of cloud are folded in long lobes, and below
# them the gown streams away behind, lifts and curls over in two wisps. From the crown a comb of indigo points and long
# plumes that arch back over it, under it a sheaf of the same plumes that sweeps forward, each ending in gold round a dark
# eye. It is laid out in the drawing's own pixels, turned over so that it looks to the left (at): a place on the picture and
# a depth, on the plane both of the game's cameras look at; the plane is swung a little, so that the bird looks forward.
# The cloud is a mesh of its own, coloured by how each point looks at the sky and by how much sky it sees (daylight).
# The skeleton: body (0, 0, 0.371), wings (0.1, 0.02, 0.391), tail (0, 0.16, 0.261), head (0, -0.08, 0.671), legs (0.05, 0, 0.211).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, spread, outward, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
solid = sibling("excavabbit").solid
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

DEEP, BLUE, FACE, PALE = "#2A5FA6", "#3277BE", "#3A84CA", "#74BCE8"
INDIGO, VIOLET = "#2C3F9C", "#4C68CE"
STEM, STEMLT, VANE, VANELT, VANEDK = "#4FA2CE", "#7CC4E4", "#2E6CB6", "#4D92D0", "#214F92"
GOLD, GOLDDK, NAVY = "#E2BC58", "#B98C3A", "#232C6A"
BILL, BILLLT, BILLDK, LEG, LEGLT, CLAW = "#8CBBDA", "#B4D8EC", "#5C8CB4", "#3A78B2", "#5A9CCC", "#D8C08A"
TOP, CLOUD, SHADE, FOLD = "#D8E6EF", "#BDD9EB", "#8DB6D8", "#6896C2"
WHITE, INK = "#DDEEF8", "#122047"

E, N, Q = np.array([0.853, 0.522, 0]), np.array([0.522, -0.853, 0]), 0.00128


def at(X, Y, s=0.0):
    """A place of the turned drawing, s metres nearer the viewer than the bird's own plane."""
    return (X - 270) * Q * E + (0.4 * (290 - X) * Q + s) * N + np.array([0, 0, (719 - Y) * Q])


def line(L):
    return [at(*p) for p in L]


# ==== the head: laid out looking straight ahead in the drawing's pixels (side, ahead of the skull's middle, up from it) ===============
YAW, BIG = math.radians(-34), 1.32
HC = at(196, 163, 0.012)
FWD, SIDE = np.array([math.sin(YAW), -math.cos(YAW), 0]), np.array([math.cos(YAW), math.sin(YAW), 0])


def h(x, y, z):
    return HC + (SIDE * x + FWD * y + np.array([0, 0, z])) * Q * BIG


def hs(shape):
    V, F = shape; V = np.asarray(V, float)
    return HC + (np.outer(V[:, 0], SIDE) + np.outer(V[:, 1], FWD) + np.outer(V[:, 2], (0, 0, 1))) * Q * BIG, F


NECK = [(173, 356, 0.018), (171, 330, 0.02), (183, 298, 0.018), (198, 272, 0.014), (210, 245, 0.01), (217, 218, 0.008), (216, 190, 0.008), (206, 170, 0.01)]
NR = [31, 26, 24.5, 24.5, 24.5, 24.5, 26, 27]


def add_bird(b):
    P = line(NECK); r = [q * Q * 1.06 for q in NR]
    b.add("neck", tube(line([(206, 456, 0.0), (184, 402, 0.012)]) + P[:5], [38 * Q, 38 * Q] + r[:5], seg=24), BLUE, "body"); b.add("neckup", tube(P[4:], r[4:], seg=24), BLUE, "head")
    # paler down the front of the throat, its border one long line
    L = spline(P, n=70); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(np.tile(SIDE, (70, 1)), T); A /= np.linalg.norm(A, axis=1)[:, None]
    A *= np.sign(A @ FWD)[:, None]; R = np.interp(np.linspace(0, 1, 70), np.linspace(0, 1, 8), r)
    def ahead(P):
        j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); return ((P - L[j]) * A[j]).sum(1) / R[j], j / 69
    def throat(P):
        a, t = ahead(P); return inside(np.interp(t, [0, 0.3, 0.7, 0.86, 0.92], [-0.35, -0.28, -0.18, 0.1, 1.4]) - a, 0.13)
    b.paint(throat, PALE, on=["neck"])
    b.paint(lambda P: 0.8 * smoothstep(-0.35, -0.95, ahead(P)[0]), DEEP, on=["neck"])
    # the skull runs down into the bill; the cheek carries a pale patch
    H = lambda n, s, c=FACE, **kw: b.add(n, hs(s), c, "head", **kw)
    H("skull", ell((0, 0, 0), (24, 36, 23), sub=4)); H("crown", ell((0, -10, 7), (19, 27, 19))); H("lore", tube([(0, 14, -2), (0, 36, -14)], [21, 16], seg=18)); H("cheek", ell((9, -2, -15), (15, 21, 15)), mirror=False); H("cheek2", ell((-9, -2, -15), (15, 21, 15)))
    def inhead(P):
        q = (P - HC) / (Q * BIG); return q @ SIDE, q @ FWD, q[:, 2]
    def patch(P):
        x, y, z = inhead(P); return inside(np.hypot((y + 3) / 23, (z + 18 + 0.1 * y) / 9.5) - 1, 0.1) * (np.abs(x) > 6)
    b.paint(patch, PALE, on=["cheek", "skull", "lore"])
    b.paint(lambda P: 0.55 * smoothstep(8, 24, inhead(P)[2]), BLUE, on=["skull", "crown"])
    V, F = tube([(0, 28, -10), (0, 44, -14.5), (0, 56, -22), (0, 62, -34), (0, 61.5, -49)], [18.5, 15.5, 11.5, 6.2, 0.8], seg=18, per=6); V = V * (0.82, 1, 1)
    b.add("bill", outward(hs((V, F))), None, "head", tint=ramp(V[:, 2] + 0.35 * V[:, 1], [(-32, BILLDK), (-6, BILL), (12, BILLLT)]), fuse=False, surface="shell")
    V, F = tube([(0, 22, -26), (0, 40, -31), (0, 54, -36)], [12.5, 9.5, 2.5], seg=14, per=5)
    b.add("lowbill", outward(hs((V * (0.84, 1, 1), F))), BILLDK, "head", fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", outward(hs(ell((10.5 * s, 46, -10), (2, 5, 2.2), rot=(-20, 0, 0), sub=2))), "#355F88", "head", fuse=False)
        V, F = tube([(12 * s, 28, 1), (19.5 * s, 18, 9.5), (22.5 * s, 3, 12.5), (21.5 * s, -15, 14)], [1.8, 3.2, 3.4, 0.8], seg=12, per=6)
        b.add(f"brow{s}", outward(hs((V, F))), "#8FCBEB", "head", fuse=False)


def add_comb(b):
    """Indigo points swept back off the crown, blue where they leave it."""
    k = 0
    for L, w in (([(9, 2, 10), (13, -22, 26), (17, -44, 47), (17, -52, 74)], 9), ([(13, -10, 6), (20, -36, 14), (26, -62, 25), (29, -79, 45)], 9), ([(15, -20, -3), (22, -42, -4), (28, -58, 0), (31, -70, 9)], 6.5), ([(5, 14, 14), (7, 0, 30), (9, -14, 48), (9, -20, 66)], 6.5)):
        for s in (1, -1):
            f = 1.0 if s > 0 else 0.92
            P = np.array(L, float) * (s, f, f + (0.12 if s < 0 else 0)); n = 26; C = spline(P, n=n); t = np.linspace(0, 1, n)
            V, F = tube(C, w * np.interp(t, [0, 0.25, 0.55, 0.8, 1], [0.8, 1.05, 0.95, 0.6, 0.05]), seg=12, per=1); j = ((V[:, None] - C[None]) ** 2).sum(2).argmin(1); V[:, 0] = C[j, 0] + (V[:, 0] - C[j, 0]) * 0.5
            b.add(f"comb{k}", outward(hs((V, F))), None, "head", tint=ramp(t[j], [(0.1, FACE), (0.38, VIOLET), (0.9, INDIGO)]), fuse=False); k += 1


# ==== the plumes =======================================================================================================================
def plume(b, name, L, wide, bone, eye=0.6, stem=0.32, light=True, thick=0.0095, n=60, m=13):
    """A long plume on the drawing's plane: a smooth stem that opens into a vane and closes to a hooked point; from eye on
    a border of gold round a dark field with a crescent in it. L: pixels with a depth each; wide: its broadest half, pixels."""
    P = spline(line(L), n=140); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s /= s[-1]; t = np.concatenate([np.linspace(0, eye, 22, endpoint=False), np.linspace(eye, 1, n - 22)])
    S = np.stack([np.interp(t, s, P[:, i]) for i in range(3)], 1); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; W = np.cross(T, N); W /= np.linalg.norm(W, axis=1)[:, None]; B = np.cross(W, T)
    w = wide * Q * np.interp(t, [0, eye * 0.55, eye * 0.92, eye + (1 - eye) * 0.3, eye + (1 - eye) * 0.6, eye + (1 - eye) * 0.84, 1], [stem, stem * 1.5, 0.9, 1.0, 0.76, 0.36, 0.03])
    v = np.linspace(-1, 1, m); f = thick * np.sqrt(np.clip(1 - v ** 2, 0, 1)); rnd = np.interp(t, [0, eye * 0.6, eye], [1.6, 1.15, 1.0])
    ring = [np.vstack([S[i] + np.outer(v * w[i], W[i]) + np.outer(np.minimum(f * rnd[i], w[i] * 0.9), B[i]), (S[i] + np.outer(v * w[i], W[i]) - np.outer(np.minimum(f * rnd[i], w[i] * 0.9), B[i]))[::-1][1:-1]]) for i in range(n)]
    vv = np.concatenate([v, v[::-1][1:-1]]); u = np.repeat(t, len(vv)); a = np.tile(vv, n); q = (u - eye) / (1 - eye)
    A, C = (STEM, STEMLT) if light else (VANEDK, VANE)
    K = ramp(u, [(0, A), (eye * 0.55, A if light else VANEDK), (eye, VANE)]); K[np.abs(a) < 0.2] = ramp(u, [(0, C), (eye, VANELT)])[np.abs(a) < 0.2]
    K[(a > 0.62) & (q < 0)] *= 0.8
    def over(K, d, c):                                                      # c where d is below nought, soft over one step of the net
        x = np.clip(0.5 - d, 0, 1)[:, None]; return K * (1 - x) + (srgb(c) if isinstance(c, str) else c) * x
    K = over(K, (0.02 + 0.13 * (1 - np.abs(a)) - q) * 34, np.where((a > 0.05)[:, None], srgb(GOLDDK) * 1.15, srgb(GOLD)))
    K = over(K, np.maximum((np.abs(a) - 0.72 + 0.5 * np.clip(q - 0.42, 0, 1)) * 6, np.maximum(0.2 + 0.07 * np.abs(a) - q, q - 0.66 + 0.16 * np.abs(a)) * 34), NAVY)
    V, F = solid(np.array(ring)); K = np.vstack([K, K[:1], K[-1:]])
    b.add(name, (V, F), None, bone, tint=np.clip(K, 0, 1), fuse=False, surface="fur")
    i = int(np.abs(t - (eye + 0.4 * (1 - eye))).argmin()); r = w[i] * 0.42; c = np.radians(np.linspace(35, 325, 13))        # the crescent, on both faces
    for s in (1, -1):
        C = [S[i] + T[i] * r * 1.15 * math.cos(x) + W[i] * r * math.sin(x) + B[i] * s * thick * 0.92 for x in c]
        b.add(f"{name}moon{s}", outward(tube(C, r * np.interp(np.linspace(0, 1, 13), [0, 0.5, 1], [0.08, 0.36, 0.08]), seg=6, per=1)), GOLD, bone, fuse=False)


def add_plumes(b):
    c = lambda x, y, z: (np.array([0, 0, 0]) + h(x, y, z))
    root = {"a": (212, 124, 0.02), "b": (196, 122, 0.0), "c": (222, 128, 0.0)}
    plume(b, "crest0", [root["a"], (238, 92, 0.03), (285, 76, 0.045), (335, 86, 0.055), (375, 118, 0.06), (412, 158, 0.06), (440, 180, 0.055), (474, 176, 0.05)], 20, "head", eye=0.63)
    plume(b, "crest1", [root["b"], (212, 90, -0.015), (252, 70, -0.03), (310, 78, -0.035), (370, 96, -0.03), (430, 88, -0.03), (480, 76, -0.035), (524, 98, -0.04), (556, 138, -0.045)], 17, "head", eye=0.74, stem=0.36)
    plume(b, "crest2", [root["c"], (262, 100, 0.0), (330, 92, 0.0), (400, 96, 0.0), (465, 108, 0.0), (520, 138, 0.0), (562, 184, 0.0), (598, 238, 0.0)], 24, "head", eye=0.7, stem=0.32)
    plume(b, "crest3", [(232, 126, -0.02), (290, 108, -0.04), (360, 118, -0.05), (430, 128, -0.05), (486, 144, -0.05), (520, 180, -0.05), (538, 216, -0.05), (538, 256, -0.05)], 19, "head", eye=0.7, stem=0.34)
    plume(b, "crest4", [(226, 122, 0.035), (268, 98, 0.05), (308, 112, 0.055), (336, 138, 0.055), (356, 160, 0.055), (386, 180, 0.055)], 13, "head", eye=0.58, stem=0.42)
    # the sheaf under it: out of the gown, forward and up again
    plume(b, "tail0", [(352, 560, 0.0), (318, 602, 0.01), (250, 642, 0.02), (176, 654, 0.03), (122, 618, 0.035), (88, 560, 0.035), (36, 502, 0.035)], 25, "tail", eye=0.66, stem=0.5, light=False)
    plume(b, "tail1", [(344, 556, -0.03), (300, 598, -0.035), (238, 626, -0.04), (182, 618, -0.045), (142, 572, -0.05), (118, 518, -0.05), (64, 462, -0.05)], 23, "tail", eye=0.66, stem=0.5, light=False)
    plume(b, "tail2", [(360, 562, 0.035), (332, 612, 0.045), (284, 652, 0.055), (232, 682, 0.06), (180, 692, 0.06), (108, 672, 0.06)], 21, "tail", eye=0.6, stem=0.52, light=False)
    plume(b, "tail3", [(368, 566, 0.02), (360, 612, 0.03), (338, 648, 0.035), (312, 672, 0.035), (290, 706, 0.035)], 18, "tail", eye=0.5, stem=0.55, light=False)


def add_feet(b):
    """Four small limbs let down out of the gown: a wrist, three curled toes and a spur."""
    for i, (L, bone, big) in enumerate((([(200, 436, 0.03), (194, 470, 0.045), (182, 505, 0.052), (186, 530, 0.055)], "legR", 1.0), ([(222, 470, -0.03), (232, 488, -0.03), (214, 518, -0.03), (218, 540, -0.028)], "legL", 0.95), ([(306, 536, 0.045), (282, 552, 0.055), (262, 570, 0.06), (258, 582, 0.06)], "legR", 0.95))):
        P = line(L); b.add(f"shank{i}", outward(tube(P, np.array([20, 14, 11, 10]) * Q * big, seg=14, per=6)), LEG, bone, fuse=False, surface="scales")
        o = P[-1]
        for j, (a, l) in enumerate(((-38, 30), (0, 34), (36, 31), (170, 18))):
            q = math.radians(a) + YAW * 0.8; d = np.array([math.sin(q), -math.cos(q), 0]); l = l * Q * big; dn = np.array([0, 0, -1.0])
            T = [o, o + d * l * 0.5 + dn * l * 0.2, o + d * l * 0.72 + dn * l * 0.72]
            b.add(f"toe{i}{j}", outward(tube(T, np.array([8.5, 7.5, 5.5]) * Q * big, seg=10, per=4)), LEGLT, bone, fuse=False, surface="scales")
            b.add(f"claw{i}{j}", outward(tube([T[2] + d * 0.001, T[2] + dn * l * 0.28 + d * 0.0015, T[2] + dn * l * 0.55 - d * 0.004], np.array([5.2, 3.9, 0.5]) * Q * big, seg=8, per=3)), CLAW, bone, fuse=False, surface="shell")


# ==== the cloud ========================================================================================================================
def add_cloud(b):
    G = lambda n, X, Y, s, r, bone="body", flat=0.86, sub=3: b.add(n, ell(at(X, Y, s), (r * Q, r * Q * flat, r * Q * 0.94), rot=(0, 0, 31.5), sub=sub), CLOUD, bone)
    S = lambda n, L, R, bone="body", seg=20: b.add(n, tube(line(L), [q * Q for q in R], seg=seg, per=8), CLOUD, bone)
    # the mantle: a thick roll, high behind the neck, that falls forward over each shoulder and leaves the breast open
    S("near", [(300, 268, -0.01), (318, 292, 0.045), (268, 310, 0.075), (212, 340, 0.08), (188, 380, 0.07), (190, 410, 0.055)], [44, 36, 30, 25, 22, 15])
    S("far", [(300, 268, -0.01), (318, 288, -0.055), (262, 296, -0.085), (194, 292, -0.09), (152, 320, -0.08), (148, 372, -0.065), (156, 430, -0.05), (168, 478, -0.045)], [44, 36, 30, 27, 25, 22, 22, 19])
    for i, q in enumerate(((292, 234, 0.0, 51), (348, 242, 0.0, 45), (356, 294, 0.02, 39), (312, 300, 0.066, 47), (260, 306, 0.082, 41), (213, 336, 0.088, 38), (188, 382, 0.076, 34), (191, 414, 0.06, 23), (246, 240, -0.03, 40), (236, 262, -0.062, 38), (322, 350, 0.055, 31),
                           (318, 294, -0.074, 47), (262, 302, -0.098, 44), (206, 298, -0.1, 41), (186, 254, -0.07, 35), (153, 290, -0.09, 39), (133, 336, -0.08, 34), (142, 388, -0.07, 34), (153, 442, -0.058, 34), (170, 484, -0.05, 28), (204, 362, -0.1, 42), (202, 424, -0.1, 43), (194, 480, -0.078, 35), (322, 350, -0.055, 31))):
        G(f"roll{i}", *q)
    # under it the wings of cloud, folded: a smooth body and long lobes that lie back and down along it
    S("trunk", [(262, 372, 0.0), (292, 430, 0.0), (330, 498, 0.0), (392, 540, 0.0), (470, 540, 0.0)], [54, 62, 68, 58, 44], seg=26)
    for s, bn in ((1, "wingR"), (-1, "wingL")):
        S(f"lobeA{s}", [(222, 392, 0.09 * s), (230, 414, 0.096 * s)], [33, 32], bn); S(f"lobeE{s}", [(244, 456, 0.098 * s), (264, 468, 0.092 * s)], [31, 27], bn)
        S(f"lobeB{s}", [(284, 384, 0.075 * s), (302, 440, 0.092 * s), (332, 488, 0.088 * s)], [27, 27, 25], bn)
        S(f"lobeC{s}", [(334, 384, 0.06 * s), (370, 424, 0.076 * s), (388, 446, 0.072 * s)], [28, 38, 33], bn)
    for i, q in enumerate(((366, 394, 0.0, 34), (412, 416, 0.0, 43), (442, 462, 0.0, 38), (478, 494, -0.01, 36), (520, 516, -0.01, 34))):
        G(f"back{i}", *q)
    # the gown streams away behind, lifts and curls over; a lesser wisp beside it
    S("train", [(330, 520, 0.0), (404, 556, 0.0), (476, 560, 0.0), (536, 544, 0.0), (570, 510, 0.0), (590, 468, 0.0), (622, 438, 0.0), (670, 430, 0.0), (712, 446, 0.0), (736, 480, 0.0), (738, 520, 0.0)], [66, 54, 44, 40, 34, 27, 22, 19, 13, 9, 2.5], "tail", seg=24)
    S("wisp", [(556, 524, -0.045), (600, 506, -0.05), (636, 480, -0.05), (672, 468, -0.05), (698, 486, -0.05), (700, 520, -0.05)], [32, 21, 17, 13, 8, 2.5], "tail", seg=16)
    for i, q in enumerate(((324, 534, 0.048, 45), (388, 572, 0.034, 47), (450, 580, 0.026, 47), (514, 566, 0.014, 44), (566, 524, 0.008, 37), (606, 432, 0.0, 36), (662, 421, 0.0, 32), (702, 436, 0.0, 17), (642, 474, -0.05, 22), (674, 465, -0.05, 18), (298, 550, -0.055, 37), (234, 522, -0.062, 39), (360, 578, -0.05, 43), (440, 580, -0.044, 45), (536, 506, 0.0, 26), (584, 474, 0.0, 34))):
        G(f"hem{i}", *q, bone="tail" if q[0] > 400 else "body")
    S("tongue", [(392, 494, 0.055), (424, 514, 0.062), (462, 524, 0.052), (496, 524, 0.036)], [13, 14, 11, 3], "tail", seg=14)


def daylight(ob, tones, way=(-0.3, -0.35, 0.88), reach=0.075, rays=40):
    """The cloud's colours: by how each point looks at the light and by how much of the sky it sees past its neighbours,
    so that a mass is lit as one and only the folds between two masses darken."""
    me = ob.data; P = np.array([v.co[:] for v in me.vertices]); M = np.array([v.normal[:] for v in me.vertices]); tree = BVHTree.FromPolygons(P.tolist(), [list(f.vertices) for f in me.polygons])
    D = spread(rays); open_ = np.zeros(len(P))
    for i in range(len(P)):
        c = D @ M[i]; Z = D[c > 0.12]; c = c[c > 0.12]; o = Vector(P[i] + M[i] * 0.004); s = 0.0
        for d, k in zip(Z.tolist(), c.tolist()):
            q = tree.ray_cast(o, Vector(d), reach)[3]; s += k * (1.0 if q is None else (q / reach) ** 0.8 * 0.8)
        open_[i] = s / c.sum()
    # a little ironed over the skin, or each ray's own edge shows
    E_ = np.array([e.vertices[:] for e in me.edges]); many = np.bincount(E_.ravel(), minlength=len(P))
    for _ in range(3):
        open_ = 0.5 * open_ + 0.5 * (np.bincount(E_[:, 0], open_[E_[:, 1]], len(P)) + np.bincount(E_[:, 1], open_[E_[:, 0]], len(P))) / np.maximum(many, 1)
    lit = M @ unit(*way); x = 0.5 * lit + 1.9 * (open_ - 0.82); C = ramp(x, tones)
    loops = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", loops)
    me.color_attributes["Color"].data.foreach_set("color", np.concatenate([C[loops], np.ones((len(loops), 1))], 1).astype(np.float32).ravel())
    return x


def share(ob, bone, to, much):
    """much(P) of what hangs on a bone stays there and the rest goes with another."""
    A, B = ob.vertex_groups[bone], ob.vertex_groups[to]; P = np.array([v.co[:] for v in ob.data.vertices]); S = much(P)
    for v in ob.data.vertices:
        w = {q.group: q.weight for q in v.groups}; a = w.get(A.index, 0)
        if a > 0:
            A.add([v.index], a * float(S[v.index]), "REPLACE"); B.add([v.index], w.get(B.index, 0) + a * (1 - float(S[v.index])), "REPLACE")


# ==== the eyes =========================================================================================================================
ALMOND = [(-1.0, -0.62), (-0.55, -0.02), (0.0, 0.3), (0.55, 0.5), (1.0, 0.62), (0.9, -0.05), (0.5, -0.62), (-0.05, -0.92), (-0.6, -0.94)]


def look(u, v):
    c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.05) / 0.56, (v + 0.14) / 0.86)
    c[q < 1] = srgb("#5FA8DC"); c[np.hypot((u + 0.05) / 0.3, (v + 0.12) / 0.56) < 1] = srgb(INK); c[np.hypot((u + 0.26) / 0.15, (v - 0.12) / 0.2) < 1] = srgb("#FFFFFF")
    return c


def nimbusong(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_cloud(b)
    ob = k.build(voxel=0.008, smooth=3, band=0.014, wband=0.05, name="cloud")
    daylight(ob, [(-0.6, FOLD), (-0.22, SHADE), (0.06, CLOUD), (0.42, TOP)])
    for t in "LR":
        share(ob, "wing" + t, "body", lambda P: np.full(len(P), 0.3))
    along = lambda P: 0.55 * smoothstep(0.05, 0.4, P @ E)
    share(ob, "tail", "body", along)
    add_bird(b); add_comb(b); add_plumes(b); add_feet(b)
    ob = b.build(voxel=0.0058, smooth=4, band=0.005, wband=0.04)
    share(ob, "tail", "body", lambda P: 0.5 * smoothstep(0.24, 0.05, P[:, 2]))
    share(ob, "head", "body", lambda P: np.interp(P @ E, [0.0, 0.32], [1.0, 0.6]) * smoothstep(0.46, 0.62, P[:, 2]))
    n = unit(0.8, 0.58, 0.08); V = []
    for s in (1, -1):
        m = SIDE * n[0] * s + FWD * n[1] + np.array([0, 0, n[2]]); V.append((steady(k, h(20.5 * s, 13, -0.5), m, reach=0.0018), m))
    k.eye_states(lambda state: lay_eyes(k, state, V, (0.0235, 0.0165), ALMOND, look, FACE, INK, rimwide=1.24, shut=1.05, line=0.16 if state == "Squeeze" else 0.2, rings=28, segs=88))
    k.export(out)


if __name__ == "__main__":
    nimbusong(*args())
