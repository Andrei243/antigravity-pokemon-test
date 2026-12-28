# Delfinel (Carpathia No. 10129, Water) sculpted again from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/delfinel.py -- <the export's Delfinel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10129-Delfinel.jpg) and its brief (CP-dex-3, "129"): a plump dolphin
# calf at the top of its leap: a high round brow, a short beak thrown open in a laugh over a pink tongue, a great merry eye;
# grey blue above and cream below with one clean border that sweeps from the corner of its mouth along the flank; pointed
# flippers held out, a back fin that rolls up in one turn like a snail, a slim stock and two pointed flukes. Under it the
# wave it leaps from, which its brief names: water in one mass, a great breaker that curls over on one side, a splash thrown
# up on the other, a small one breaking before and one behind, each under a thick roll of foam with fingers; and its drops.
#
# The calf is laid out in the picture's own pixels by stiucuta.py's Swim (a body turned some way off the skeleton's line, as
# the front camera sees it); the wave stands on the plane that camera sees, so that both cameras have the breaker's curl in
# profile, and hangs on root while the calf rides its body above it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, earclip, sibling, args

s = sibling("stiucuta"); Swim, soft, UPZ, K, R = s.Swim, s.soft, s.UPZ, s.K, s.R
ramp, mix, tint, build, surface_of, lay_eyes = s.ramp, s.mix, s.tint, s.build, s.surface_of, s.lay_eyes

GREY, DEEP, LITE, BELLY, LOW = "#80969F", "#5A6D79", "#ABBEC6", "#F1EBCD", "#CDBBA8"
MOUTH, TONGUE, TONGUE2, INK = "#6E3240", "#EE8D86", "#F7AEA4", "#17222E"
SEA, LIGHT, DARK, ABYSS, FOAM, FOAMLT, FOAMDK = "#56ABDA", "#9DD5EC", "#3680B5", "#255C94", "#BFDBEA", "#DAE8F0", "#86B8D7"
PX = 1400.0
W = Swim(540, 430, PX, -22, off=(0.0, 0.0, 0.315))
U = 1 / PX

# ==== the calf ================================================================================================================
# its sections from the brow to the root of the flukes: the picture's top and bottom of each, half its width (px)
ROWS = [(274, 250, 278, 306, 28), (285, 216, 294, 336, 62), (312, 184, 322, 372, 90), (352, 164, 352, 412, 110), (406, 155, 380, 454, 123), (470, 165, 430, 498, 129), (540, 198, 488, 526, 131), (602, 256, 538, 548, 125),
        (648, 320, 572, 574, 110), (680, 398, 592, 598, 90), (690, 480, 602, 618, 68), (680, 562, 604, 628, 47), (662, 616, 608, 640, 31), (654, 640, 614, 654, 24)]


def form(rows, seg=36, per=6, sq=2.0, end=(0.55, 0.45)):
    """A closed body through sections, each across from its top to its bottom, rounded over at both ends."""
    A = np.array([W.at(x, y) for x, y, *_ in rows]); B = np.array([W.at(r[2], r[3]) for r in rows]); w = np.array([(r[4] * U, 0, 0) for r in rows])
    A, B, w = spline(A, per=per), spline(B, per=per), spline(w, per=per)[:, 0]; c, v = (A + B) / 2, (A - B) / 2; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    t = np.linspace(0, 2 * math.pi, seg, endpoint=False); x, y = (np.sign(q) * np.abs(q) ** (2 / sq) for q in (np.sin(t), np.cos(t))); ring = lambda i, g, o: c[i] + T[i] * o + np.outer(x, W.N) * w[i] * g + np.outer(y, v[i]) * g
    h0, h1 = np.linalg.norm(v[0]) * end[0] * 1.6, np.linalg.norm(v[-1]) * end[1] * 1.6
    L = [ring(0, 0.45, -h0 * 0.88), ring(0, 0.8, -h0 * 0.58)] + [ring(i, 1, 0) for i in range(len(c))] + [ring(-1, 0.8, h1 * 0.58), ring(-1, 0.45, h1 * 0.88)]; n = len(L)
    V = np.vstack(L + [c[0] - T[0] * h0, c[-1] + T[-1] * h1]); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    return outward((V, F + [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]))


def fin(lead, trail, thick, nt=22, nc=9, tip=0.12, bow=0.0):
    """A fleshy fin between its leading and its trailing edge, each from root to tip: round before, thin behind. Gives the
    shape, and for each point how far out it is, how far back, and which face it is on."""
    A, B = spline(lead, n=nt), spline(trail, n=nt); g = np.linspace(0, 1, nt); c = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, nc)); S = np.gradient((A + B) / 2, axis=0); V, Q = [], []
    for i in range(nt):
        d = B[i] - A[i]; n = np.cross(d, S[i]); n /= max(np.linalg.norm(n), 1e-9); h = thick * (1 - (1 - tip) * g[i] ** 1.5)
        prof = 1.48 * np.sqrt(c) * (1 - c) ** 0.85 + 0.02
        for f, cc in ((1, c), (-1, c[::-1][1:-1])):
            p = prof if f > 0 else prof[::-1][1:-1]
            for q, w in zip(cc, p): V.append(A[i] + d * q + n * (f * w * h + bow * math.sin(math.pi * q) * g[i])); Q.append((g[i], q, f))
    m = 2 * nc - 2; V.append((A[0] + B[0]) / 2); V.append((A[-1] + B[-1]) / 2); Q += [(0, 0.5, 1), (1, 0.5, 1)]
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(nt - 1) for j in range(m)] + [[nt * m, (j + 1) % m, j] for j in range(m)] + [[nt * m + 1, (nt - 1) * m + j, (nt - 1) * m + (j + 1) % m] for j in range(m)]
    return outward((np.array(V), F)), np.array(Q)


def bright(u, v):
    """A great merry eye: its white at the two sides, a deep iris that lightens below, a tall pupil, a great light and a small."""
    c = np.tile(srgb("#F4F8FA"), (len(u), 1)); o = lambda x, y, a, b: np.hypot((u - x) / a, (v - y) / b) - 1; c = mix(c, "#CBD6E6", smoothstep(0.35, 0.5, u) * smoothstep(0.0, 0.2, v)); c = mix(c, "#16243A", inside(o(-0.05, 0.04, 0.68, 0.96), 0.07)); c = mix(c, "#5B7A90", inside(o(-0.05, 0.04, 0.58, 0.84), 0.07) * smoothstep(-0.12, -0.28, v))
    c = mix(c, "#0B1526", inside(o(-0.05, -0.02, 0.36, 0.62), 0.08)); c = mix(c, "#FFFFFF", inside(o(-0.27, 0.4, 0.26, 0.3), 0.12)); return mix(c, "#D9E8F0", inside(o(0.17, -0.5, 0.13, 0.13), 0.25))


ROUND = soft([(-1.0, -0.45), (-0.98, 0.1), (-0.74, 0.66), (-0.28, 0.98), (0.3, 0.98), (0.78, 0.66), (1.0, 0.1), (0.96, -0.5), (0.7, -0.9), (0.2, -0.98), (-0.4, -0.94), (-0.82, -0.82)], 60)
# the open mouth in the picture: its lower lip and its upper, each from before the snout to the corner; how far to the side they stand is asked of the skin
LOWER_LIP = [(196, 332), (264, 329), (277, 334), (284, 351), (290, 366), (300, 375), (315, 377), (332, 367), (349, 343), (370, 314)]
UPPER_LIP = [(196, 304), (229, 304), (245, 303), (270, 312), (293, 321), (318, 325), (345, 321), (370, 314)]
JAW = [(274, 331, 276, 383, 23), (287, 332, 291, 402, 39), (306, 332, 313, 406, 50), (330, 330, 336, 409, 64), (360, 326, 364, 420, 80)]
BEAK = [(236, 266, 238, 306, 26), (250, 258, 252, 312, 40), (276, 254, 280, 326, 50), (308, 255, 312, 336, 61), (350, 262, 352, 336, 76)]



def add_calf(k):
    k.add("trunk", form(ROWS), GREY, "body")
    k.add("beak", form(BEAK, end=(0.75, 0.4), sq=2.15), GREY, "head"); k.add("jaw", form(JAW, end=(0.7, 0.4), sq=2.1), BELLY, "head")
    # the mouth, cut through from side to side where the picture has its lips on the near side of the head
    tree = surface_of(k, 0.006, 3); lip = lambda P: [W.own(x, y, 0.0) if x < 266 else W.back(W.cast(tree, x, y)[0][None])[0] for x, y in P]; lo, hi = lip(LOWER_LIP), lip(UPPER_LIP)
    def prism(G, side):
        n = len(G); q = np.array([g[1:] for g in G]); turn = (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() < 0; T = [list(t) for t in earclip(q * ((-1, 1) if turn else (1, 1)))]
        return outward((np.array([W.put(np.array((sd * w, *p))) for sd in (1, -1) for p, w in zip(q, side)]), [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [t[::-1] for t in T] + [[n + i for i in t] for t in T]))
    G = lo + hi[-2::-1]; k.add("gape", prism(G, [0.13] * len(G)), MOUTH, "head", carve=True)
    # the dark within, a little inside the lips, and the tongue that lies along the lower one
    G = np.array(lo[2:] + hi[-2:2:-1]); c = G[:, 1:].mean(0); d = G[:, 1:] - c; d /= np.linalg.norm(d, axis=1, keepdims=True); wide = np.maximum(np.abs(G[:, 0]) - 10 * U, 0.005); G[:, 1:] += d * np.where(np.arange(len(G)) < 4, 2, 9)[:, None] * U; front = max(lo[2][1], hi[3][1]) - 2 * U; G[:, 1] = np.minimum(G[:, 1], front)
    k.mouth = prism(list(G), wide); L = spline(np.array(lo[3:9]), per=4); m = len(L); t = np.linspace(0, 1, m); h = 21 * U * np.sqrt(np.clip(1 - (2 * t - 1.0) ** 4, 0.02, 1)) * np.interp(t, [0, 0.35, 1], [0.8, 1.0, 0.85]); a = np.linspace(0, 2 * math.pi, 28, endpoint=False); p = lambda q: np.sign(q) * np.abs(q) ** 0.8
    V = np.array([W.put(np.array((max(abs(l[0]) - 5 * U, 0.006) * x, l[1], l[2] + 13 * U + e * y))) for l, e in zip(L, h) for x, y in zip(p(np.sin(a)), p(np.cos(a)))]); F = [[i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j] for i in range(m - 1) for j in range(28)] + [[j for j in range(27, -1, -1)], [(m - 1) * 28 + j for j in range(28)]]
    k.tongue = outward((V, F)), np.tile(p(np.cos(a)), m); k.lips = np.array(sorted(lo, key=lambda q: q[1])), np.array(sorted(hi, key=lambda q: q[1]))


def calf_skin(k, P, C):
    """The hide: grey blue, deeper down the back of the stock, a light along the crown; cream from the mouth to the tail under one
    clean border, with freckles beside it."""
    q = W.shown(P); o = W.back(P); C = C.copy()
    grey = lambda *a, **kw: W.region(*a, **kw)(P)
    C[:] = srgb(GREY); C = mix(C, DEEP, 0.8 * grey([(652, 304), (674, 362), (686, 424), (688, 490), (678, 562), (656, 628), (642, 664), (700, 720), (780, 640), (790, 420), (720, 320)], edge=6))
    C = mix(C, LITE, 0.9 * grey([(268, 262), (276, 226), (298, 192), (330, 170), (400, 158), (460, 166), (524, 194), (548, 210), (500, 170), (440, 140), (350, 140), (280, 180), (255, 240)], edge=8)); C = mix(C, LITE, 0.9 * inside(np.hypot((q[:, 0] - 352) / 25, (q[:, 1] - 184) / 14) - 1, 0.25)); C = mix(C, LITE, 0.8 * grey([(222, 284), (236, 268), (262, 258), (300, 260), (262, 250), (226, 258), (212, 284)], edge=5))
    lip, top = k.lips; under = 1 - (o[:, 1] > lip[0, 1]) * smoothstep(-0.002, 0.002, o[:, 2] - 0.5 * (np.interp(o[:, 1], lip[:, 1], lip[:, 2]) + np.interp(o[:, 1], top[:, 1], top[:, 2])))      # before the corner of the mouth only the jaw is cream
    cream = under * grey([(364, 316), (384, 313), (410, 316), (432, 327), (451, 344), (466, 367), (478, 386), (500, 408), (540, 428), (585, 437), (614, 449), (631, 470), (631, 492), (619, 501), (636, 514), (648, 545), (647, 590), (638, 634), (624, 668), (600, 700), (540, 660), (480, 590), (380, 540), (280, 460), (236, 420), (236, 350), (240, 310), (300, 300), (350, 306)], edge=4.5)
    C = mix(C, BELLY, cream); C = mix(C, LOW, cream * grey([(560, 592), (590, 588), (640, 592), (670, 600), (650, 700), (590, 700), (540, 640)], edge=4))
    for x, y, a, b, t in ((460, 317, 14, 10, 28), (485, 306, 7.5, 7.5, 0), (484, 331, 7, 7, 0), (642, 458, 12, 14, -20), (664, 446, 7.5, 8, 0), (662, 478, 7, 7, 0), (646, 500, 9, 9, 0)):
        c, z = math.cos(math.radians(t)), math.sin(math.radians(t)); u, v = (q[:, 0] - x) * c + (q[:, 1] - y) * z, (q[:, 1] - y) * c - (q[:, 0] - x) * z; C = mix(C, BELLY, inside(np.hypot(u / a, v / b) - 1, 0.4))
    return C


def add_fins(k):
    T = lambda Q, lit=1.0: mix(mix(ramp(Q[:, 0], [(0, GREY), (1, GREY)]), LITE, lit * 0.9 * np.exp(-((Q[:, 1] - 0.13) / 0.09) ** 2) * smoothstep(0.02, 0.2, Q[:, 0]) * smoothstep(1.0, 0.8, Q[:, 0])), DEEP, 0.75 * smoothstep(0.55, 0.8, Q[:, 1]))
    L = [(496, 372, 0.056), (488, 408, 0.09), (498, 446, 0.106), (520, 482, 0.12), (550, 508, 0.13), (580, 522, 0.136)]; B = [(556, 372, 0.056), (574, 406, 0.09), (586, 440, 0.108), (591, 472, 0.121), (590, 500, 0.131), (582, 522, 0.136)]
    for sd, bone in ((1, "finR"), (-1, "finL")):
        g = lambda P: [W.at(*p) if sd > 0 else W.flip(W.at(*p)) for p in P]; V, Q = fin(g(L), g(B), 0.0185, tip=0.4)
        hold = lambda P, Q=Q, b=bone: {b: 0.75 * smoothstep(0.0, 0.3, Q[:, 0]) + 0.0, "body": 1 - 0.75 * smoothstep(0.0, 0.3, Q[:, 0])}; tint(k, f"flipper{sd}", V, T(Q), bone, share=hold, surface="skin")
    # flukes: broad to both sides of the slim stock, swept back to points
    for sd, L, B in ((1, [(664, 600, 0.012), (682, 652, 0.046), (716, 712, 0.1), (711, 784, 0.136)], [(612, 640, -0.012), (616, 720, 0.0), (668, 756, 0.084), (705, 786, 0.136)]),
                     (-1, [(604, 604, -0.012), (580, 648, -0.046), (531, 692, -0.1), (511, 742, -0.138)], [(650, 640, 0.012), (614, 720, 0.0), (568, 736, -0.09), (514, 746, -0.138)])):
        V, Q = fin([W.at(*p) for p in L], [W.at(*p) for p in B], 0.019, tip=0.35, nt=24); hold = lambda P: {"tail": 0.8 + 0 * P[:, 0], "body": 0.2 + 0 * P[:, 0]}; tint(k, f"fluke{sd}", V, T(Q, 0.9), "tail", share=hold, surface="skin")
    # the back fin: a broad root that sweeps up and back and rolls in on itself once, like a snail
    c = lambda P, g=1.04: [W.at(648 + (x - 648) * g, 244 + (y - 244) * g) for x, y in P]
    P = spline([W.at(536, 262), W.at(566, 236)] + c([(604, 210), (640, 201), (668, 212), (682, 238), (674, 264), (652, 275), (633, 264), (631, 245), (645, 238), (653, 247)]), per=9); m = len(P); r = np.interp(np.linspace(0, 11, m), range(12), [60, 47, 33, 25, 22, 21, 19.5, 17.5, 15, 12.5, 10.5, 9]) * U * 1.06; t = np.linspace(0, 11, m)
    D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); A = np.cross(W.N, D); A /= np.linalg.norm(A, axis=1, keepdims=True); a = np.linspace(0, 2 * math.pi, 18, endpoint=False); f = np.interp(t, [0, 2, 5, 11], [0.72, 0.8, 0.95, 1.0])
    V = (P[:, None] + (r[:, None] * np.cos(a))[..., None] * A[:, None] + (np.maximum(r * f, 0.0125)[:, None] * np.sin(a))[..., None] * W.N).reshape(-1, 3); V = np.vstack([V, P[0], P[-1] + D[-1] * r[-1] * 0.6]); F = [[i * 18 + j, i * 18 + (j + 1) % 18, (i + 1) * 18 + (j + 1) % 18, (i + 1) * 18 + j] for i in range(m - 1) for j in range(18)] + [[m * 18, (j + 1) % 18, j] for j in range(18)] + [[m * 18 + 1, (m - 1) * 18 + j, (m - 1) * 18 + (j + 1) % 18] for j in range(18)]
    w = np.append(np.tile(np.cos(a), m), [0, 0]); tt = np.append(np.repeat(t, 18), [0, 11]); up = np.sign(((P[20] - W.at(*[648, 244])) @ A[20])); w = w * up                      # w: 1 on the outer side of the roll
    C = np.tile(srgb(GREY), (len(V), 1)); C = mix(C, LITE, 0.9 * smoothstep(0.62, 0.9, w) * smoothstep(0.8, 1.8, tt) * smoothstep(6.2, 5.0, tt)); C = mix(C, DEEP, smoothstep(0.05, -0.55, w) * smoothstep(2.2, 3.6, tt)); C = mix(C, "#3E5463", smoothstep(-0.55, -0.9, w) * smoothstep(3.0, 4.0, tt))
    top = lambda V, tt=tt: {"dorsal": 0.7 * smoothstep(0.5, 3.0, tt), "body": 1 - 0.7 * smoothstep(0.5, 3.0, tt)}
    tint(k, "curl", outward((V, F)), C, "dorsal", share=top, surface="skin"); e = ell((0, 0, 0), (46 * U, 0.0085, 37 * U), sub=3); V = W.at(634, 250) + e[0][:, :1] * W.F + e[0][:, 1:2] * W.N + e[0][:, 2:] * UPZ
    tint(k, "heart", outward((V, e[1])), mix(np.tile(srgb(GREY), (len(V), 1)), "#3E5463", smoothstep(612, 624, W.shown(V)[:, 0])), "dorsal", share=lambda V: {"dorsal": 0.6 + 0 * V[:, 0], "body": 0.4 + 0 * V[:, 0]}, surface="skin")


# ==== the wave ================================================================================================================
O = W.deep(547, 868, -0.016); O[2] = 0.0
# each breaker: from and to which way round it stands (degrees: 0 the picture's right, 90 toward the front camera, 180 its left), its size, where along
# it is greatest and for how long, and its section as it stands there: (px out from the middle, px up), from its inner foot over its crest to the lip and back under it
GREAT = [(-20, -12), (-6, 14), (28, 62), (62, 118), (100, 174), (140, 212), (184, 228), (226, 218), (258, 192), (276, 158), (272, 128), (250, 118), (222, 130), (192, 140), (162, 136), (142, 118), (132, 92), (136, 60), (156, 30), (200, 6), (204, -12), (90, -12)]
SPLASH = [(40, -12), (62, 16), (100, 56), (130, 112), (158, 172), (190, 220), (224, 240), (246, 232), (250, 204), (238, 166), (220, 126), (207, 86), (202, 44), (208, 8), (208, -12), (120, -12)]
LOWER = [(70, -12), (90, 14), (114, 44), (144, 72), (178, 88), (212, 86), (238, 68), (244, 44), (224, 36), (198, 38), (182, 24), (190, 6), (208, 0), (208, -12), (150, -12)]
BREAKERS = [("great", 126, 250, 1.0, 0.36, GREAT, 6, 10.6, 0.8, 0.45), ("splash", 34, -66, 0.84, 0.45, SPLASH, 6, 8.6, 0, 0), ("fore", 124, 2, 0.95, 0.62, LOWER, 4, 7.4, 0, 0), ("aft", 232, 338, 0.52, 0.5, GREAT, 7.3, 10.2, 0, 0)]


def place(a, r, z):
    a = np.radians(a); return O + (R * np.cos(a)[..., None] + K * 0.88 * np.sin(a)[..., None]) * (r * U)[..., None] + UPZ * (z * U)[..., None]


class Breaker:
    """A breaker as one solid: its section swept round the foot of the wave, drawn in to nothing at both ends."""

    def __init__(self, name, a0, a1, H, peak, prof, crest, tip, e0, e1, nu=44):
        self.e0, self.e1 = e0, e1; self.name, self.crest, self.tip, self.a0, self.a1, self.H, self.peak = name, crest, tip, a0, a1, H, peak; q = spline([(r, z, 0) for r, z in prof], per=3)[:, :2]; m = len(q); u = np.linspace(0.01, 0.99, nu); self.m, self.q = m, q
        V = np.vstack([self.section(x) for x in u]); turn = (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() < 0; T = [list(t) for t in earclip(q * ((-1, 1) if turn else (1, 1)))]; T = [t[::-1] for t in T] if turn else T
        F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(nu - 1) for j in range(m)] + [t[::-1] for t in T] + [[(nu - 1) * m + i for i in t] for t in T]
        self.shape = outward((V, F)); u = np.linspace(0, 1, 170); self.V = np.vstack([self.section(x) for x in u]); self.at_u, self.at_v = np.repeat(u, m), np.tile(np.arange(m) / 3.0, len(u))

    def grow(self, u):
        g = np.clip(np.where(u < self.peak, u / self.peak, (1 - u) / (1 - self.peak)), 0, 1); e = np.where(u < self.peak, self.e0, self.e1); return e + (1 - e) * (1 - (1 - g) ** 2.9)

    def section(self, u, q=None):
        q = self.q if q is None else q; g = max(float(self.grow(np.array(u))) * self.H, 0.04); a = self.a0 + (self.a1 - self.a0) * u; return place(np.full(len(q), a), 204 + (q[:, 0] - 204) * g, np.where(q[:, 1] > 0, q[:, 1] * g, np.maximum(q[:, 1], -40 * g)))

    def on(self, u, v):
        """The place at u along it and v along its section (the number of its point)."""
        i = min(max(v, 0) * 3, self.m - 1); j = int(i); f = i - j; q = self.q[j] * (1 - f) + self.q[min(j + 1, self.m - 1)] * f; return self.section(u, q[None])[0]


# the foam's fingers: where along the breaker, how thick, how far out past the lip and how far down (or up) it reaches, how far it leans along it
FINGERS = dict(great=[(0.03, 0.95, 10, 34, -4), (0.14, 1.15, 26, 20, -6), (0.27, 1.25, 18, 46, 4), (0.4, 1.05, 28, 22, 8), (0.54, 1.2, 16, 40, -8), (0.7, 1.0, 14, 20, 6), (0.86, 0.85, 8, 24, 0)],
               splash=[(0.14, 1.05, 24, -6, 10), (0.31, 1.25, 14, -32, -4), (0.48, 1.4, 6, -50, 4), (0.65, 1.15, 16, -26, -6), (0.82, 1.0, 22, -2, 0)],
               fore=[(0.2, 1.1, 14, 6, -6), (0.4, 1.35, 16, 20, 4), (0.62, 1.2, 18, 4, 8), (0.82, 1.35, 30, -20, 10)], aft=[(0.14, 0.8, 10, 14, 6), (0.3, 1.1, 18, 40, -6), (0.48, 0.9, 14, 16, 6), (0.64, 1.1, 18, 36, 6), (0.82, 0.8, 10, 14, -4)])
ROLLS = dict(great=[(7.4, 32), (9.3, 32)], splash=[(6.6, 25)], fore=[(5.2, 23)], aft=[(8.7, 30)])


def add_wave(k):
    B = [Breaker(*b) for b in BREAKERS]; t = np.linspace(0, 2 * math.pi, 48, endpoint=False); rows = [(196, -12), (200, -2), (192, 12), (150, 22), (80, 26)]; n = len(rows)
    V = np.vstack([place(np.degrees(t), np.full(48, float(r)), np.full(48, float(z))) for r, z in rows] + [place(np.zeros(1), np.zeros(1), np.array([z])) for z in (-12.0, 27.0)])
    k.add("pool", outward((V, [[i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j] for i in range(n - 1) for j in range(48)] + [[n * 48, (j + 1) % 48, j] for j in range(48)] + [[n * 48 + 1, (n - 1) * 48 + j, (n - 1) * 48 + (j + 1) % 48] for j in range(48)])), SEA, "root")
    for b in B:
        k.add("water" + b.name, b.shape, SEA, "root"); g = lambda u: float(b.grow(np.array(u))) * b.H; u = np.linspace(0.05 if b.e0 < 0.5 else 0.0, 0.95, 30)
        for j, (v, fat) in enumerate(ROLLS[b.name]): k.add(f"foam{b.name}r{j}", tube([b.on(x, v) for x in u], [fat * U * (0.3 + 0.7 * g(x)) * (1 + 0.13 * math.sin(x * 23 + fat) + 0.07 * math.sin(x * 41)) for x in u], seg=14, per=2), FOAM, "root")
        for i, (x, w, o, z, l) in enumerate(FINGERS[b.name]):
            v = ROLLS[b.name][-1]; q, h = b.on(x, v[0]), 0.35 + 0.65 * g(x); a = math.radians(b.a0 + (b.a1 - b.a0) * x); d, e = R * math.cos(a) + K * math.sin(a), -R * math.sin(a) + K * math.cos(a); w, o, z, l = (y * U * h for y in (w * 24, o, z, l))
            k.add(f"foam{b.name}f{i}", tube([q - d * w * 0.3, q + d * o * 0.75 - UPZ * z * 0.4 + e * l * 0.4, q + d * o - UPZ * z + e * l], [w * 1.12, w * 1.02, w * 0.84], seg=12, per=5), FOAM, "root")
    return B


def wave_skin(B, k, name):
    """The water's colours: mid blue with broad pale streaks down the breakers' backs, deep in their hollows, foam that laps back
    over each crest in uneven lobes, white on its tops alone."""
    X = np.vstack([b.V for b in B]); I = np.vstack([np.stack([np.full(len(b.V), n), b.at_u, b.at_v], 1) for n, b in enumerate(B)]); kd = KDTree(len(X))
    for i, v in enumerate(X.tolist()): kd.insert(v, i)
    kd.balance()
    def skin(P, C):
        Q = [kd.find(p) for p in P.tolist()]; w, u, v = I[[q[1] for q in Q]].T; far_ = np.array([q[2] for q in Q]); deepin = far_ * PX; near = far_ < 0.05; foam = smoothstep(0.25, 0.75, np.clip((C - srgb(SEA)) @ (srgb(FOAM) - srgb(SEA)) / ((srgb(FOAM) - srgb(SEA)) ** 2).sum(), 0, 1))
        f = np.array([q[:3] for q in k.surfaces[name][1]]); N = np.zeros_like(P); c = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]])
        for i in range(3): np.add.at(N, f[:, i], c)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); out = np.tile(srgb(SEA), (len(P), 1)); z = P[:, 2] * PX
        for n, b in enumerate(B):
            on, cr = (w == n) & near, b.crest; ph = u * abs(b.a1 - b.a0) / 200.0; back, hollow, top = on & (v < cr + 0.6), on & (v >= b.tip), on & (v >= cr + 0.6) & (v < b.tip); g = np.maximum(b.grow(u) * b.H, 0.25)
            wave = np.sin(2 * math.pi * (ph * 6.3 + 0.03 * v + 0.13 * n)) + 0.5 * np.sin(2 * math.pi * (ph * 3.1 + 0.2)); out = mix(out, DARK, back * 0.9 * smoothstep(-0.6, -0.85, wave) * smoothstep(0.7, 1.6, v)); out = mix(out, LIGHT, back * smoothstep(0.8, 1.0, wave) * smoothstep(1.4, 2.4, v))
            t = np.clip(z / g / 135, 0, 1); st = np.sin(2 * math.pi * (ph * 6.6 - 0.05 * v + 0.3)) + 0.4 * np.sin(2 * math.pi * (ph * 2.9)); hue = ramp(t, [(0, SEA), (0.06, SEA), (0.28, DARK), (0.6, ABYSS), (1, ABYSS)]); hue = mix(hue, SEA, 0.85 * smoothstep(0.5, 0.75, st) * smoothstep(0.9, 0.55, t)); hue = mix(hue, LIGHT, 0.95 * smoothstep(1.0, 1.15, st) * smoothstep(0.75, 0.4, t)); out = np.where(hollow[:, None], hue, out)
            if b.e0 > 0.5:                                                                        # its near end: the curl seen from the side, streaks that follow it, foam along its inner edge
                face = on & (u < 0.02) & (deepin > 3.0); out = mix(out, SEA, face); out = mix(out, LIGHT, face * (smoothstep(10, 13, deepin) * smoothstep(21, 18, deepin)) * smoothstep(1.6, 2.2, v) * smoothstep(5.8, 5.2, v)); out = mix(out, DARK, face * smoothstep(27, 30, deepin) * smoothstep(41, 38, deepin) * smoothstep(1.2, 2.4, v) * smoothstep(5.0, 4.0, v)); out = mix(out, DARK, face * smoothstep(b.tip + 2.6, b.tip + 3.4, v) * smoothstep(26, 20, deepin))
                foam = np.maximum(foam, face * smoothstep(2.5, -2.5, deepin - np.interp(v, [4.6, 5.6, 7, 9, 10.6, 12, 13.6, 14.6], [0, 26, 60, 60, 40, 24, 12, 0])))
            lobe = 0.75 + 0.55 * np.sin(2 * math.pi * (ph * 4.3 + 0.2)) + 0.4 * np.sin(2 * math.pi * (ph * 7.1 + 0.55)); edge = cr + 0.5 - np.clip(0.75 * lobe, 0.0, 1.25); foam = np.maximum(foam, np.maximum(back * smoothstep(-0.2, 0.2, v - edge), top))
        pool = ~near; out = mix(out, DARK, pool * 0.6 * smoothstep(0.3, 0.6, np.sin(2 * math.pi * np.linalg.norm((P - O)[:, :2], axis=1) * PX / 70)))
        ph = u * 5.0; low = smoothstep(-0.25, 0.25, v - (8.7 + 0.7 * np.sin(2 * math.pi * ph) + 0.3 * np.sin(2 * math.pi * ph * 2.3))) * np.isin(w, (0, 3)); white = ramp(np.clip(N[:, 2] * 0.5 + 0.5 - 0.16 * low, 0, 1), [(0.0, FOAMDK), (0.3, FOAMDK), (0.44, FOAM), (0.74, FOAM), (0.86, FOAMLT), (1, FOAMLT)]); return out * (1 - foam[:, None]) + white * foam[:, None]
    return skin


def drop(k, name, x, y, d, r, long=1.0, way=(0, 1.0)):
    """A drop of spray: round, or drawn out to a point the way it flew from; a light on its upper side."""
    p = W.deep(x, y, d * U); V, F = ell((0, 0, 0), (1, 1, 1), sub=3); a = unit(*(R * way[0] + UPZ * way[1])); b = unit(*np.cross(K, a)); c = np.cross(a, b); h = V[:, 2]; g = np.where(h > 0, 1 - 0.55 * np.clip(h, 0, 1) * (long > 1.15), 1); P = p + (V[:, :1] * b + V[:, 1:2] * c) * (r * U * g)[:, None] + np.outer(np.where(h > 0, h * (2 * long - 1), h) * r * U, a)
    n = V[:, :1] * b + V[:, 1:2] * c + V[:, 2:] * a; e = n @ unit(*(-0.45 * R + 0.8 * UPZ)); tint(k, name, outward((P, F)), ramp(e, [(-1, DARK), (-0.45, SEA), (-0.1, "#7FC6E8"), (0.45, LIGHT), (0.62, FOAMLT), (1, FOAMLT)]), "root", surface="skin")


DROPS = [(286, 588, 60, 17, 1.7, (-0.5, 0.86)), (420, 600, 90, 16, 1.5, (-0.86, 0.45)), (812, 512, 30, 19, 1.6, (0.34, 0.94)), (738, 566, 40, 14, 1.0, (0, 1)), (846, 604, -20, 13, 1.3, (0.8, 0.5)), (846, 700, 20, 14, 1.2, (0.9, 0.3)), (246, 634, 10, 13, 1.1, (-0.9, 0.3)), (250, 752, 60, 13, 1.1, (-0.6, 0.6)),
         (590, 600, -190, 16, 1.6, (0.3, 0.95)), (700, 566, -150, 13, 1.0, (0, 1))]


def delfinel(src, out):
    k = Kit(src, coat="skin")
    # the wave first, a piece of its own; then the calf, which the eyes lie on
    B = add_wave(k)
    for i, d in enumerate(DROPS): drop(k, f"drop{i}", *d)
    build(k, skin=wave_skin(B, k, "wave"), voxel=0.0058, smooth=4, band=0.011, wband=0.02, name="wave")
    add_calf(k); add_fins(k)
    cs = np.array([(W.at(r[0], r[1]) + W.at(r[2], r[3])) / 2 for r in ROWS]); line, at = spline(cs, per=8), np.arange((len(cs) - 1) * 8 + 1) / 8
    def weigh(P, w, bi):
        q = at[np.concatenate([((p[:, None] - line[None]) ** 2).sum(2).argmin(1) for p in np.array_split(P, max(len(P) // 2000, 1))])]; h, t = smoothstep(6.0, 3.2, q), 0.8 * smoothstep(7.5, 12.0, q); fl = w[:, bi["tail"]] / np.maximum(w.sum(1), 1e-9); t = np.maximum(t, 0.8 * fl); o = np.zeros_like(w); o[:, bi["head"]] = h; o[:, bi["tail"]] = t; o[:, bi["body"]] = 1 - h - t; return o
    k.weigh = weigh; tree = surface_of(k, 0.0043, 4)
    tint(k, "maw", k.mouth, np.tile(srgb(MOUTH), (len(k.mouth[0]), 1)), "head", surface="skin"); tint(k, "tongue", k.tongue[0], ramp(k.tongue[1], [(-1, TONGUE), (0.5, TONGUE), (0.8, TONGUE2), (1, TONGUE2)]), "head", surface="skin")
    W.line(k, tree, "smile", [(362, 318), (370, 312), (379, 309), (386, 313)], [1.4, 3.6, 3.6, 1.2], INK, "head")
    build(k, skin=lambda P, C: calf_skin(k, P, C), voxel=0.0043, smooth=4, band=0.008, wband=0.03)
    E = W.eyes(k, 413, 270, 0.09, (0.86, 0.5, 0.08), reach=0.002)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0228, 0.0254), ROUND, bright, GREY, INK, rimwide=1.17, shut=1.0, line=0.18, **(dict(rings=16, segs=54) if st in ("Open", "Fierce") else dict(rings=20, segs=64))))
    k.export(out)


if __name__ == "__main__":
    delfinel(*args())
