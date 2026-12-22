# Izvorana, the mountain spring spirit (Carpathia No. 10102), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/izvorana.py -- <the export's Izvorana.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10102-Izvorana.jpg) and its brief (CP-dex-2, "102. Izvorana: the
# mountain spring spirit"): a slim maiden poured from a stream. A calm face, water for hair that runs from her crown down one
# side of her and breaks off in drops, arms held a little out with long streamers of water falling from them, and a gown of
# falling water from the shoulders to the ground, narrow at the waist, that spreads and pools in a round lip among smooth
# mossy pebbles. On her head a wreath of ferns and watercress. (The picture's gown leaves her body in sight; here the water
# falls over all of her.)
#
# The picture looks to the right and the game shows a model looking to the left: it is laid out mirrored (a place's px is
# 1024 less the picture's), in the spirits' frame of valvoara.py.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

v_ = sibling("valvoara")
u_, m, ramp, mix, flat = v_.u_, v_.m, v_.ramp, v_.mix, v_.flat
TOWARD, RIGHT, UP = v_.TOWARD, v_.RIGHT, v_.UP
Bunch = sibling("cerbel").Bunch

WATER, LIGHT, DEEP, FOAM, SKIN, SKINLT, INK = "#55C2D6", "#9FE9E8", "#2B7FB8", "#E3FBFA", "#7FDCE4", "#B4F2F0", "#2C4478"
FERN, FERNLT, FERNDK = "#5F9644", "#86B95A", "#3C6A3A"
AT = v_.Place(500, 950, 0.00115, 0.0)
GLOSS = "shell"


def water(t, gr, ang, k=0.0):
    """Running water: deep in its folds, pale along its crests, white where it breaks at its end."""
    C = flat(WATER, len(t)); C = mix(C, LIGHT, smoothstep(0.25, 0.95, np.sin(ang * 3 + 5 * t + k)) * 0.85); C = mix(C, DEEP, smoothstep(0.12, 0.75, gr) * 0.85)
    C = mix(C, FOAM, smoothstep(0.86, 1.0, np.sin(ang * 3 + 1.1 * np.sin(t * 4) + k + 0.6)) * smoothstep(0.1, 0.3, t) * 0.7); return mix(C, FOAM, smoothstep(0.72, 1.0, t) * 0.6)


def add_gown(k, at):
    D = v_.Drape(at, [(316, 440, 552, 0, 30, 30), (345, 430, 562, 0, 45, 40), (382, 438, 546, 0, 44, 36), (414, 446, 530, 0, 35, 31), (450, 433, 546, 0, 45, 43), (500, 417, 566, 0, 58, 56), (570, 406, 582, 0, 72, 72), (650, 386, 596, 0, 88, 92), (740, 352, 620, 0, 108, 120),
                      (820, 308, 662, 0, 132, 150), (880, 274, 722, 0, 154, 174), (918, 262, 742, 0, 164, 184), (938, 268, 736, 0, 160, 180), (950, 290, 712, 0, 140, 160)])
    n = 17; f0 = u_.fan(-180, 180, n, 6, wob=0.4); L = [[(316, p - 30), (440, p - 8 + 14 * math.sin(i * 1.3)), (640, p + 10 + 8 * math.sin(i * 2.1)), (950, p + 4)] for i, p in enumerate(f0)]
    fold = u_.pleats(L, [(316, 1), (420, 3), (520, 6), (700, 13), (860, 20), (920, 22), (950, 12)], ref=19)
    def tone(T, Y, s):
        q = np.sin(np.radians(T * 7) + 1.6 * np.sin(Y * 0.017) + 0.5 * np.sin(Y * 0.05)); C = flat(WATER, len(T)); C = mix(C, "#6FD6D2", 0.6 * smoothstep(0, 1, np.sin(np.radians(T * 2.0) + Y * 0.012)))
        C = mix(C, LIGHT, smoothstep(0.35, 0.95, q) * 0.8); C = mix(C, DEEP, np.maximum(s * 0.85, smoothstep(-0.55, -1.0, q) * 0.55)); C = mix(C, FOAM, smoothstep(0.9, 0.985, q) * smoothstep(0.1, 0.7, np.sin(Y * 0.031 + T * 0.05)) * 0.9)
        C = mix(C, FOAM, smoothstep(326, 316, Y) * 0.7); return mix(C, FOAM, smoothstep(908, 935, Y) * (1 - s) * 0.45)
    D.cloth((-180, 180), lambda T: 322 + 9 * np.cos(np.radians(2 * T)) + 12 * np.exp(-((T + 34) / 26) ** 2), 949, relief=fold, tone=tone, nu=190, nv=62, closed=True).lay(k, "gown", share=u_.grounded(at, 600, 900), thick=4, lining=DEEP, step=(2, 8), surface=GLOSS)
    # a swathe of water that crosses her from the shoulder to the hip and falls down her side
    for i, (P, w) in enumerate((([(452, 330, 28), (478, 362, 46), (516, 398, 38), (548, 442, 34), (566, 510, 44), (572, 600, 64), (590, 700, 88), (626, 800, 112), (668, 880, 128)], (5, 13, 14, 15, 20, 24, 24, 20, 3)), ([(548, 330, 20), (516, 370, 44), (470, 406, 36), (436, 456, 36), (420, 530, 52), (404, 630, 72), (376, 740, 92), (340, 840, 100)], (4, 10, 11, 14, 17, 18, 15, 2)))):
        v_.stream(k, at, f"swathe{i}", P, w, [q * 0.45 for q in w], lambda t, g, a, i=i: mix(water(t, g, a, i), LIGHT, 0.3), share=u_.grounded(at, 600, 900), flutes=6, amp=0.22, twist=0.8, n=40, seg=20, surface=GLOSS)


def add_arms(k, at):
    def tone(P):
        px, py, t = at.back(P); q = np.sin(px * 0.045 - py * 0.05); return mix(mix(flat(SKIN, len(P)), SKINLT, smoothstep(0.3, 0.95, q) * 0.8), WATER, smoothstep(-0.3, -0.95, q) * 0.6)
    v_.arm(k, at, "armskinL", [(446, 336, -4), (424, 380, 4), (406, 426, 14), (366, 462, 38), (326, 486, 56)], (19, 17.5, 15.5, 13.5, 10.5), tone, "armL", fw=-RIGHT * 0.92 - UP * 0.42 + TOWARD * 0.3, side=TOWARD * 0.6 + UP * 0.7, size=66, curls=((8, 16, 12), (4, 14, 10), (8, 14, 10), (12, 18, 12)), thumb=(0.7, 0.3), splay=0.2, surface=GLOSS)
    v_.arm(k, at, "armskinR", [(546, 336, 4), (570, 380, 8), (594, 420, 18), (636, 450, 40), (680, 482, 56)], (19, 17.5, 15.5, 13.5, 10.5), tone, "armR", fw=RIGHT * 0.92 - UP * 0.45 + TOWARD * 0.3, side=TOWARD * 0.6 + UP * 0.7, size=66, curls=((-8, -16, -12), (-4, -14, -10), (-8, -14, -10), (-12, -18, -12)), thumb=(0.7, -0.3), splay=0.2, surface=GLOSS)
    A = [("armL", [(436, 392, -2), (394, 470, 4), (338, 548, 6), (296, 626, 4), (284, 700, 6), (304, 760, 10), (336, 806, 14)], (14, 32, 37, 36, 33, 23, 2), 0), ("armL", [(400, 440, 14), (374, 520, 24), (352, 600, 30), (344, 668, 30), (354, 716, 28)], (12, 20, 19, 12, 1.5), 1), ("armL", [(330, 540, -6), (286, 600, -14), (258, 650, -16), (252, 706, -14)], (16, 19, 13, 1.5), 2), ("armL", [(292, 670, 18), (270, 730, 22), (278, 786, 20)], (16, 13, 1.5), 3),
         ("armR", [(566, 384, 6), (616, 466, 12), (684, 540, 14), (734, 620, 10), (748, 700, 8), (724, 766, 10), (684, 812, 14)], (14, 32, 37, 36, 33, 23, 2), 4), ("armR", [(606, 430, 18), (646, 510, 28), (690, 590, 32), (702, 660, 30), (698, 716, 28)], (12, 20, 19, 12, 1.5), 5), ("armR", [(700, 540, 4), (748, 590, -2), (780, 640, -6), (790, 696, -6)], (16, 19, 13, 1.5), 6), ("armR", [(744, 660, 16), (770, 722, 18), (764, 782, 16)], (16, 13, 1.5), 7)]
    for b, P, w, i in A:
        v_.stream(k, at, f"ribbon{i}", P, w, [q * 0.36 for q in w], lambda t, g, a, i=i: water(t, g, a, i * 1.7), bone=b, share=v_.reach(at, b, 700, 430, other="body", most=1.0), flutes=7, amp=0.26, twist=0.9, n=30, seg=26, surface=GLOSS)


def add_hair(k, H, at):
    def cap(P):
        q = (P - H.o) @ H.M / H.s; c = np.sin(np.arctan2(q[:, 0], -q[:, 1]) * 7 + q[:, 2] * 5); return mix(mix(flat(WATER, len(P)), LIGHT, smoothstep(0.2, 0.9, c) * 0.8), DEEP, smoothstep(-0.4, -0.95, c) * 0.6)
    v_.cap(k, H, cap, surface=GLOSS)
    L = [([(530, 158, -16), (590, 200, -14), (622, 270, -14), (616, 350, -18), (580, 404, -20), (524, 422, -18)], (30, 47, 50, 47, 34, 3), 0), ([(476, 150, -40), (500, 220, -58), (520, 300, -64), (512, 370, -62), (488, 418, -56)], (52, 58, 52, 34, 3), 1), ([(516, 156, 22), (556, 204, 30), (580, 262, 26), (590, 326, 18), (606, 372, 14)], (22, 27, 25, 17, 2), 2),
         ([(560, 190, 0), (612, 220, 4), (650, 256, 4), (664, 306, 2), (666, 330, 2)], (16, 19, 14, 10, 6), 3), ([(610, 300, -6), (640, 336, -4), (650, 372, -4), (652, 392, -4)], (16, 13, 9, 6), 4), ([(560, 176, 10), (598, 196, 14), (624, 208, 14), (636, 222, 12)], (13, 12, 9, 5), 5),
         ([(436, 176, -10), (414, 220, -14), (404, 270, -16), (412, 318, -14), (436, 340, -12)], (18, 25, 26, 18, 2), 6), ([(424, 190, 4), (400, 226, 6), (388, 262, 6), (386, 290, 6)], (12, 13, 9, 5), 7)]
    for P, w, i in L:
        P, w = [(480 + (P[0][0] - 480) * 0.6, 132, P[0][2] * 0.55)] + P, (8,) + tuple(w)
        v_.stream(k, at, f"hair{i}", P, w, [q * 0.55 for q in w], lambda t, g, a, i=i: water(t, g, a, i * 2.3), "head", flutes=8, amp=0.24, twist=1.0, n=28, seg=30, surface=GLOSS, full=0.12)
    # the two sweeps that part on her brow
    for i, (P, w) in enumerate((([(454, 152, 46), (482, 162, 56), (510, 186, 52), (526, 222, 38), (532, 262, 20)], (6, 15, 18, 15, 2)), ([(456, 152, 46), (440, 172, 44), (430, 204, 32), (424, 244, 18)], (6, 12, 12, 2)))):
        v_.stream(k, at, f"brow{i}", P, w, [q * 0.5 for q in w], lambda t, g, a, i=i: mix(water(t, g, a, i), LIGHT, 0.35), "head", flutes=5, amp=0.18, twist=0.6, n=20, seg=18, surface=GLOSS, full=0.1)


def add_wreath(k, H, at):
    B = Bunch(); U = at.U; rs = np.random.RandomState(5); g = ("#5F9644", "#74A84E", "#4C8040")
    for ring in range(3):                                                                                                                    # a bed of moss heaped over the crown, so that no scalp shows
        for i in range((22, 15, 7)[ring]):
            a = 2 * math.pi * (i + 0.5 * ring) / (22, 15, 7)[ring]; r = (0.44, 0.3, 0.13)[ring]; c = H.at(r * math.sin(a), 0.05 - r * 1.1 * math.cos(a), (0.46, 0.6, 0.67)[ring] + rs.uniform(-0.03, 0.04)); d = unit(math.sin(a) * 0.8 * (r + 0.1) * 2, -math.cos(a) * 0.8 * (r + 0.1) * 2, 0.9); q = 0.15 * H.s
            B.add(ell(c, (q, q, q * 0.8), sub=1), g[i % 3]); B.leaf(c + d * q * 0.5, d + rs.normal(0, 0.25, 3), 0.28 * H.s, 0.2 * H.s, FERNLT, FERNDK, face=UP + TOWARD * 0.6, n=4, fat=1.0)
    for i in range(46):                                                                                                                      # moss and small leaves all round
        a = 2 * math.pi * i / 46; r = 1 + rs.uniform(-0.05, 0.06); c = H.at(0.47 * math.sin(a) * r, 0.03 - 0.51 * math.cos(a) * r, 0.36 + rs.uniform(-0.05, 0.1) + 0.05 * math.cos(a)); q = 0.1 * rs.uniform(0.8, 1.2) * H.s
        B.add(ell(c, (q, q, q * 0.9), sub=1), g[i % 3])
    def cress(px, py, t, d, L, seed):
        """A stalk of watercress: round leaves in pairs and one at its end."""
        q = np.random.RandomState(seed); o = np.array(at(px, py, t)); d = unit(*d); s = unit(*np.cross(d, TOWARD)); f = unit(*(TOWARD + UP * 0.35)); L = L * U; P = [o + d * L * v + s * L * 0.14 * math.sin(v * 3) for v in np.linspace(0, 1, 5)]; B.stalk(P, 2.6 * U, FERNDK, seg=5, per=2)
        for c, r in [(P[-1] + d * 8 * U, 15)] + [(P[j] + s * e * 14 * U + d * 3 * U, 12.5) for j in (2, 3) for e in (1, -1)] + [(P[1] + s * 11 * U, 10)]:
            V, F = ell((0, 0, 0), (r * U, r * U * 0.86, r * U * 0.17), sub=2); M = np.stack([s, d, f], 1); W = V @ M.T + c + f * 3 * U; B.add((W, F), mix(flat("#6FA64B" if q.rand() > 0.4 else "#8CC060", len(V)), FERNDK, np.maximum(smoothstep(0.72, 0.95, np.hypot(V[:, 0], V[:, 1] / 0.86) / (r * U)) * 0.75, smoothstep(0.2, 0.06, np.abs(V[:, 0]) / (r * U)) * 0.4)))
    for i, (x, y, t, dx, dy, dt, L) in enumerate(((440, 120, 24, -0.5, 1, 0.2, 40), (462, 112, 34, -0.1, 1, 0.3, 42), (420, 140, 14, -1, 0.6, 0.1, 40), (486, 116, 30, 0.2, 1, 0.3, 30), (424, 164, 24, -1, -0.5, 0.3, 30), (408, 150, -10, -1, 0.1, -0.2, 32), (446, 122, -30, -0.4, 1, -0.5, 38), (490, 114, -46, 0.1, 1, -0.5, 36), (530, 120, -34, 0.5, 1, -0.4, 34), (536, 150, 40, 0.5, -0.9, 0.4, 30), (560, 166, 16, 0.8, -0.8, 0.3, 32), (450, 142, 58, -0.5, 0.2, 0.8, 18), (500, 140, 54, 0.3, 0.4, 0.8, 20), (560, 160, -20, 0.8, -0.7, -0.3, 30), (440, 160, -54, -0.5, -0.6, -0.6, 30), (500, 150, -66, 0.2, 0.2, -1, 26))):
        cress(x, y, t, RIGHT * dx + UP * dy + TOWARD * dt, L, i)
    for i, (x, y, t, dx, dy, dt, L, w, b) in enumerate(((534, 132, 6, 0.42, 1, 0.1, 96, 25, 0.12), (548, 142, 14, 1.0, 0.42, 0.25, 104, 25, -0.12), (550, 156, 12, 1.0, -0.06, 0.2, 90, 22, -0.1), (512, 124, -10, -0.05, 1, -0.1, 74, 19, -0.12), (540, 134, -34, 0.8, 0.85, -0.35, 86, 22, 0.1))):
        d = RIGHT * dx + UP * dy + TOWARD * dt; B.fern(at(x, y, t), d, L * U * 1.12, w * U * 1.25, FERNLT if i % 2 else "#74AA4E", FERNDK if i < 4 else FERN, face=TOWARD + UP * 0.25, pairs=7, bend=b, r=3.0 * U)
    B.put(k, "wreath", "head")


def add_stones(k, at):
    U = at.U; rs = np.random.RandomState(2)
    from sculptkit import lumpy
    for i, (x, t, r, moss) in enumerate(((744, 34, 30, 1), (684, 118, 44, 1), (622, 172, 26, 0), (300, 66, 46, 1), (358, 140, 28, 0), (270, 20, 22, 0), (420, -186, 34, 1), (560, -192, 28, 0), (690, -120, 36, 1))):
        o = np.array(at(x, 950 - r * 0.42, t)); V, F = ell((0, 0, 0), np.array([1.12, 1.0, 0.74]) * r * U, rot=(0, rs.uniform(-10, 10), rs.uniform(0, 90)), sub=3); V[:, 2] = np.maximum(V[:, 2], -r * 0.42 * U); z = V[:, 2] / (r * U)
        C = mix(mix(flat("#8E979B", len(V)), "#B9C1C2", smoothstep(0.2, 0.7, z) * 0.7), "#62696F", smoothstep(0.05, -0.4, z) * 0.7)
        if moss:
            C = mix(C, "#79A24B", smoothstep(0.42, 0.5, z + 0.09 * np.sin(V[:, 0] * 260) * np.sin(V[:, 1] * 230)))
        m.tint(k, f"stone{i}", outward((V + o, F)), C, "root", surface="shell")


def add_drops(k, at):
    for i, (x, y, t, r, b) in enumerate(((676, 352, 0, 8, "head"), (660, 414, -4, 7, "head"), (384, 314, 6, 7, "head"), (644, 238, 12, 6, "head"), (254, 734, -14, 9, "body"), (794, 722, -6, 9, "body"), (344, 838, 14, 8, "body"), (670, 846, 14, 8, "body"))):
        k.add(f"drop{i}", outward(ell(at(x, y, t), np.array([0.8, 0.8, 1.15]) * r * at.U, sub=2)), LIGHT, b, fuse=False, surface=GLOSS)


EYE, EYEN, EYEH = (0.205, -0.43, -0.05), (0.38, -1, 0.0), (0.118, 0.15)
ROUND = v_.soft([(-0.9, -0.1), (-0.62, 0.62), (0.0, 0.96), (0.62, 0.78), (1.12, 0.42), (0.94, -0.2), (0.5, -0.82), (-0.1, -0.96), (-0.68, -0.66)])


def izvorana(src, out):
    k = Kit(src, coat=GLOSS); at = AT; H = m.Head(at(478, 198, 2), 3, -10, 124 * at.U)
    v_.visage(k, H, SKIN, surface="skin")
    k.add("neck", tube(at.line([(488, 240, -4), (492, 276, -4), (494, 316, -2)]), np.array([22, 18.5, 24]) * at.U, seg=16, per=5), SKIN, "head", surface="skin")
    v_.body(k, at, "yoke", ((494, 300, -2, 22, 18, 20), (495, 320, -2, 54, 24, 26), (495, 350, 0, 56, 36, 32), (494, 384, 0, 46, 34, 28)), SKIN)
    tree = m.tree_of(k._fuse(0.0062, 3)); v_.smile(k, H, tree, "mouth", [(-0.1, -0.325), (-0.04, -0.352), (0.04, -0.352), (0.1, -0.325)], 0.017, INK)
    for s in (1, -1):
        u_.stroke(k, f"eyebrow{s}", H, tree, [(0.1 * s, 0.185), (0.2 * s, 0.215), (0.31 * s, 0.175)], 0.015 * H.s, "#3E7FB0")
    add_gown(k, at); add_arms(k, at); add_hair(k, H, at); add_wreath(k, H, at); add_stones(k, at); add_drops(k, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; f = (np.linalg.norm(q * (1, 1, 0.9), axis=1) < 0.72) * 1.0; px, py, _ = at.back(P); C = flat(SKIN, len(P)); C = mix(C, SKINLT, f * smoothstep(-0.15, -0.42, q[:, 1]) * 0.8); C = mix(C, WATER, np.maximum(f * smoothstep(-0.46, -0.6, q[:, 2]), smoothstep(300, 272, py) * (1 - f)) * 0.8)
        for s in (1, -1):
            C = mix(C, "#A9C8F0", f * smoothstep(1.0, 0.3, np.linalg.norm((q - (0.3 * s, -0.36, -0.24)) / (0.12, 0.4, 0.075), axis=1)) * 0.9)
        return C
    u_.build(k, skin, voxel=0.0062, smooth=3, band=0.008, wband=0.028)
    look = v_.gaze([(0, "#7FB4EC"), (0.5, "#3F66B4"), (1, "#24346E")], white="#EAFBFC", lash="#22346A", pupil="#1C2856", size=(0.72, 0.9), glint=0.26, low="#4E8FBE", outline=ROUND, slit=(0.45, 0.45))
    H.eyes(k, EYE, EYEN, np.array(EYEH) * H.s, look, srgb("#8CDCE6"), srgb("#22346A"), line=0.16, lift=0.0036, rings=22, segs=64, outline=ROUND)
    k.export(out)


if __name__ == "__main__":
    izvorana(*args())
