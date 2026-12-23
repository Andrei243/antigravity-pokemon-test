# Sanzienel, the little spirit of the yellow bedstraw (Carpathia No. 10176), sculpted from nothing on the skeleton and clips of
# the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sanzienel.py -- <the export's Sanzienel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10176-Sanzienel.jpg) and its brief (CP-dex-4a, "176. Sanzienel"): a
# spirit a hand tall that flies over the hayfields on Midsummer's Eve. Its hair is one great round head of tiny four-petalled
# flowers, and so is its skirt; out of the hair looks a small golden face with big eyes; it wears green leaves folded over
# one another; its arms and legs are bare twigs with a leaf at the joint; two twig feelers bear lit buds, a larger one hangs lit
# behind it, and it has two pairs of clear veined wings.
#
# Sanziana (sanziana.py) is what it becomes: the wings are made by her pane, the flowers and the lit bud are hers in kind.
# blooms (a skin set with little flowers) is for whoever needs one.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

c_ = sibling("clopotel"); z_ = sibling("sanziana")
v_, u_, m, mix, flat = c_.v_, c_.u_, c_.m, c_.mix, c_.flat
TOWARD, RIGHT, UP, Place = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place

GOLD, GOLDLT, GOLDDK, DEEP, EYE = "#F6C32E", "#FFE566", "#DD9C1E", "#B87A18", "#C9781A"
SKIN, SKINLT, SKINDK, BLUSH, INK = "#F5DB78", "#FFEFA6", "#DDAF4E", "#F0A05E", "#4B2C12"
LEAF, LEAFLT, LEAFDK, LEAFDP = "#74983A", "#A2C457", "#4F7029", "#38521D"
TWIG, TWIGLT, TWIGDK = "#7F7A40", "#A9A25C", "#565129"
WINGS = dict(z_.PAL, wing="#F2F4F0", vein="#B9B09B")
AT = Place(490, 896, 0.000754, 0.071)
HAIR, HR = np.array(AT(490, 335, 0)), (178, 170, 164)                                             # the round of its hair: across, deep, high
FACE, FR = (463, 397), (94, 88)


def blooms(V, N, P, G, r, light, rs, ground, high=10.0):
    """A skin (its points V and their normals N) set close with little four-petalled flowers at P, turned to G, each r across its
    half, light 0..1: how far each point is raised, in pixels, and the skin's colours. One skin, not a heap of flowers, so
    the game's ink keeps to its outline."""
    best, next_, C = np.full(len(V), -1.0), np.full(len(V), -1.0), ground.copy()
    for i in range(len(P)):
        k = unit(*G[i]); d = V - P[i]; near = np.where((np.linalg.norm(d, axis=1) < r[i] * 1.5) & (N @ k > 0.2))[0]
        if not len(near): continue
        u = np.cross(k, UP if abs(k[2]) < 0.9 else RIGHT); u /= np.linalg.norm(u); w = np.cross(k, u); x, y = d[near] @ u, d[near] @ w; a = np.arctan2(y, x) + rs.uniform(0, math.pi / 2); q = np.hypot(x, y) / r[i]; lobe = 0.44 + 0.62 * np.abs(np.sin(2 * a)) ** 0.75; f = 1 - q / lobe; on = f > best[near]; next_[near] = np.maximum(next_[near], np.where(on, best[near], f)); j = near[on]; f, q = f[on], q[on]; best[j] = f
        c = mix(mix(flat(GOLDDK, len(j)), GOLD, np.full(len(j), smoothstep(0, 0.45, light[i]))), GOLDLT, np.full(len(j), 0.55 * smoothstep(0.35, 1, light[i]))); c = mix(c, GOLDDK, smoothstep(0.42, 0.24, q) * 0.4); c = mix(c, EYE, smoothstep(0.26, 0.15, q)); C[j] = c
    g = smoothstep(0.0, 0.1, best) * (1 - 0.8 * smoothstep(0.14, 0.03, best - next_) * (next_ > 0)); return high * (np.minimum(smoothstep(-0.05, 0.3, best), 0.35 + 0.65 * smoothstep(0, 0.2, best - next_)) - 0.45), ground * (1 - g[:, None]) + C * g[:, None]


def loose(P, N, r, light, rs):
    """Whole flowers that stand up out of the rest, at P looking along N: a skin and its colours."""
    n = 24; ang = np.linspace(0, 2 * math.pi, n, endpoint=False); lobe = 0.42 + 0.6 * np.abs(np.sin(2 * ang)) ** 0.6; V, F, C = [], [], []
    for i in range(len(P)):
        k = unit(*N[i]); u = np.cross(k, UP if abs(k[2]) < 0.9 else RIGHT); u /= np.linalg.norm(u); w = np.cross(k, u); a = ang + rs.uniform(0, math.pi / 2); R = r[i]; o = P[i]; d = u * np.cos(a)[:, None] + w * np.sin(a)[:, None]; b = len(V) * (2 * n + 2)
        V.append(np.vstack([o + d * (R * lobe)[:, None] + k * (R * 0.16 * (lobe - 0.42))[:, None], o + d * R * 0.27 + k * R * 0.2, o + k * R * 0.32, o - k * R * 0.45])); c = np.tile(mix(flat(GOLD, 1), GOLDLT, np.array([0.45 + 0.55 * light[i]])), (2 * n + 2, 1)); C.append(mix(c, EYE, np.concatenate([np.where(lobe < 0.6, 0.45, 0), np.full(n, 0.15), [1, 1]])))
        F += [[b + j, b + (j + 1) % n, b + n + (j + 1) % n, b + n + j] for j in range(n)] + [[b + n + j, b + n + (j + 1) % n, b + 2 * n] for j in range(n)] + [[b + (j + 1) % n, b + j, b + 2 * n + 1] for j in range(n)]
    return (np.vstack(V), F), np.vstack(C)


def strewn(n, spin=0.0):
    """n places spread evenly over a ball."""
    i = np.arange(n) + 0.5; z = 1 - 2 * i / n; a = math.pi * (1 + 5 ** 0.5) * i + spin; q = np.sqrt(1 - z * z); return np.stack([np.cos(a) * q, np.sin(a) * q, z], 1)


def frame(x, y, z):
    return RIGHT * np.asarray(x)[..., None] + TOWARD * np.asarray(y)[..., None] + UP * np.asarray(z)[..., None]


def window(px, py):
    return np.hypot((px - FACE[0]) / FR[0], (py - FACE[1]) / FR[1])


def lightness(P, o, h, rs):
    """Brighter toward the light, over and to the left; each flower a little its own."""
    q = (P - o) / h; return np.clip(0.5 + 0.42 * (q @ unit(*(UP * 0.8 - RIGHT * 0.45))) + rs.uniform(-0.2, 0.24, len(P)), 0, 1)


def bed(k, name, o, R, fr, n, spin, r, bone, seed, window_=None, bend=1.0):
    """A round of flowers: a ball of the half sizes R about o in the frame fr."""
    U = AT.U; rs = np.random.RandomState(seed); V, F = ell((0, 0, 0), (1, 1, 1), sub=5); f = lambda z: np.sign(z) * np.abs(z) ** bend; X = np.stack([V @ RIGHT, V @ TOWARD, V[:, 2]], 1); P = o + fr(X[:, 0] * R[0], X[:, 1] * R[1], f(X[:, 2]) * R[2]) * U; N = fr(X[:, 0] / R[0], X[:, 1] / R[1], X[:, 2] / R[2]); N /= np.linalg.norm(N, axis=1, keepdims=True)
    Q = strewn(n, spin) + rs.uniform(-0.04, 0.04, (n, 3)); Q /= np.linalg.norm(Q, axis=1, keepdims=True); E = o + fr(Q[:, 0] * R[0], Q[:, 1] * R[1], f(Q[:, 2]) * R[2]) * U; G = fr(Q[:, 0] / R[0], Q[:, 1] / R[1], Q[:, 2] / R[2]); size = rs.uniform(r * 0.92, r * 1.1, n)
    if window_:                                                                                                              # a ring of them round its face
        px, py, t = AT.back(E); keep = (t < 0) | (window(px, py) > 1.24); a = np.linspace(0, 2 * math.pi, 17, endpoint=False) + 0.12; x, z = (FACE[0] + np.cos(a) * FR[0] * 1.1 - 490) / R[0], (335 - FACE[1] - np.sin(a) * FR[1] * 1.1) / R[2]; y = np.sqrt(np.maximum(1 - x ** 2 - z ** 2, 0.02)); E = np.vstack([E[keep], o + fr(x * R[0], y * R[1], z * R[2]) * U]); G = np.vstack([G[keep], fr(x / R[0], y / R[1], z / R[2])]); size = np.concatenate([size[keep], np.full(17, r * 0.82)])
    L = lightness(E, o, max(R) * U, rs); ground = mix(flat("#A5680F", len(P)), DEEP, lightness(P, o, max(R) * U, np.random.RandomState(1))); h, C = blooms(P, N, E, G, size * U, L, rs, ground); P = P + N * h[:, None] * U
    if window_:
        px, py, t = AT.back(P); P = P - TOWARD * (smoothstep(1.0, 0.93, window(px, py)) * (t > 0) * np.maximum(t - 70, 0) * U)[:, None]
    m.tint(k, name, outward((P, F)), C, bone, surface="fur"); pick = list(range(len(E) - 17, len(E), 2)) if window_ else [0]; far = np.min([np.linalg.norm(E - E[i], axis=1) for i in pick], axis=0); G = G / np.linalg.norm(G, axis=1, keepdims=True)
    while far.max() > 56 * U:                                                                                                # spread as evenly as they will go
        pick.append(int(far.argmax())); far = np.minimum(far, np.linalg.norm(E - E[pick[-1]], axis=1))
    S, D = loose(E[pick] + G[pick] * 6 * U, G[pick], rs.uniform(32, 36, len(pick)) * U, L[pick], rs); m.tint(k, name + "flowers", S, D, bone, surface="fur")


def add_hair(k):
    bed(k, "hair", HAIR, HR, frame, 172, 0.4, 29, "head", 12, True)


def add_skirt(k):
    tip = unit(*(UP + RIGHT * -0.12)); side = unit(*(RIGHT - tip * (RIGHT @ tip))); bed(k, "skirt", np.array(AT(496, 648, 0)), (128, 122, 68), lambda x, y, z: side * np.asarray(x)[..., None] + TOWARD * np.asarray(y)[..., None] + tip * np.asarray(z)[..., None], 92, 1.1, 28, "body", 5, bend=0.8)


def add_face(k):
    U = AT.U; V, F = ell((0, 0, 0), (1, 1, 1), sub=5); P = AT(FACE[0], FACE[1], 88) + frame((V @ RIGHT) * 99, (V @ TOWARD) * 80, V[:, 2] * 92) * U; px, py, t = AT.back(P); C = mix(flat(SKIN, len(P)), SKINLT, smoothstep(70, 10, np.hypot(px - 445, py - 372)) * 0.6); C = mix(C, SKINDK, np.maximum(smoothstep(0.72, 1.02, window(px, py)) * 0.55, smoothstep(520, 556, px) * 0.4))
    for x, y in ((396, 434), (512, 436)): C = mix(C, BLUSH, smoothstep(1, 0.35, np.hypot((px - x) / 25, (py - y) / 16)) * (t > 60) * 0.85)
    S = outward((P, F)); m.tint(k, "face", S, C, "head", surface="skin"); tree = m.tree_of(S)
    c_.brush(k, tree, AT, "smile", [(427, 445), (437, 452), (449, 453), (461, 448), (468, 441)], (1.8, 3.6, 4, 3.6, 1.8), INK, "head"); c_.brush(k, tree, AT, "nose", [(436, 426), (441, 429), (446, 426)], (1.4, 2.4, 1.4), "#D58F3E", "head")
    for i, L in enumerate(([(398, 354), (410, 348), (423, 353)], [(476, 353), (489, 348), (503, 355)])): c_.brush(k, tree, AT, f"brow{i}", L, (2.4, 5, 2.6), "#96601E", "head")
    return tree


def add_green(k):
    """The leaves it wears, one over the other, and a collar of them."""
    U = AT.U; V, F = m.loft([(AT(484, y, 0), w * U, w * 0.86 * U, w * 0.86 * U) for y, w in ((470, 36), (500, 44), (530, 45), (565, 47), (605, 54), (630, 56))], TOWARD, side=RIGHT, seg=32); m.tint(k, "bodice", (V, F), flat(LEAFDK, len(V)), "body", surface="leaf")
    green = lambda q: (lambda a, b: mix(mix(mix(flat(LEAF, len(a)), LEAFLT, smoothstep(-0.2, 0.5, b * q) * 0.6), LEAFDK, smoothstep(0.35, 0.0, a) * 0.5), LEAFDP, np.maximum(smoothstep(0.13, 0.05, np.abs(b)), smoothstep(0.88, 0.98, np.abs(b))) * 0.8))
    for i in range(7):                                                                                                       # folded round it, points down
        a = 2 * math.pi * i / 7 + 0.15; h = RIGHT * math.sin(a) + TOWARD * 0.88 * math.cos(a); P = [AT(484, y, 0) + h * w * U for y, w in ((478, 40), (510, 51), (550, 53), (596, 60 + 3 * (i % 2)), (634, 66))]; v_.petal(k, AT, f"fold{i}", None, h, 27, green(1 if i % 2 else -1), "body", points=P, prof=((0, 0.6), (0.3, 0.95), (0.55, 1.0), (0.85, 0.7), (1, 0.2)), cup=-0.3, na=13, nb=9, thick=5, lining=LEAFDP, step=(3, 4), surface="leaf")
    for i, (deg, L, drop, w) in enumerate(((-88, 104, 26, 24), (-38, 82, 66, 25), (8, 74, 84, 27), (52, 84, 56, 24), (92, 106, 18, 24), (138, 92, 34, 26), (180, 88, 44, 27), (222, 92, 34, 26))):
        a = math.radians(deg); h = RIGHT * math.sin(a) + TOWARD * math.cos(a); P = [AT(484, y, 0) + h * r * U for r, y in ((26, 490), (50, 494), (50 + (L - 50) * 0.55, 498 + drop * 0.35), (L, 502 + drop))]; v_.petal(k, AT, f"collar{i}", None, h * 0.7 + UP * 0.8, w, green(1), "body", points=P, prof=((0, 0.35), (0.3, 0.9), (0.55, 1.0), (0.82, 0.6), (1, 0.03)), cup=0.25, na=13, nb=9, thick=5, lining=LEAFDP, step=(3, 4), under=0.4, surface="leaf")


def leaflet(k, name, P, w, bone, share=None, tone=LEAFLT, face=None):
    f = lambda a, b: mix(mix(flat(LEAF, len(a)), tone, smoothstep(-0.05, 0.1, b) * 0.75), LEAFDP, smoothstep(0.2, 0.08, np.abs(b)) * 0.8); v_.petal(k, AT, name, P, TOWARD + UP * 0.3 if face is None else face, w, f, bone, share=share, prof=((0, 0.2), (0.25, 0.8), (0.5, 1.0), (0.8, 0.62), (1, 0.05)), cup=0.3, na=11, nb=7, thick=5, lining=LEAFDK, step=(3, 3), surface="leaf")


def twig(P):
    s = np.sin((P[:, 0] * 0.7 + P[:, 2] * 0.5 + P[:, 1]) * 300 + 2 * np.sin(P[:, 2] * 90)); return mix(mix(flat(TWIG, len(P)), TWIGLT, smoothstep(0.2, 1, s) * 0.4), TWIGDK, smoothstep(-0.4, -1, s) * 0.35)


def add_limbs(k):
    U = AT.U; T = lambda L, r: tube(AT.line(L), np.array(r) * U, seg=12, per=5)
    for b, B, x0, x1 in (("armL", [([(446, 508, 24), (418, 536, 38), (394, 566, 50), (362, 590, 58), (336, 606, 62)], (13, 12, 11, 10.5, 11)), ([(342, 602, 60), (312, 615, 66), (284, 618, 68)], (11, 9, 6)), ([(334, 606, 62), (312, 628, 72), (298, 638, 76)], (10, 8, 6)), ([(338, 606, 62), (330, 626, 70), (322, 641, 72)], (10, 8, 6))], 452, 420),
                          ("armR", [([(526, 510, 20), (560, 538, 40), (594, 566, 62), (626, 588, 78), (648, 602, 84)], (13, 12, 11, 10.5, 11)), ([(642, 600, 82), (672, 604, 88), (698, 608, 90)], (11, 9, 6)), ([(646, 602, 84), (668, 616, 94), (686, 626, 98)], (10, 8, 6)), ([(644, 602, 84), (654, 622, 92), (662, 638, 94)], (10, 8, 6))], 528, 560)):
        share = lambda P, b=b, x0=x0, x1=x1: (lambda q: {b: q, "body": 1 - q})(0.92 * smoothstep(x0, x1, AT.back(P)[0]) + 0.04); u_.skin_piece(k, "twig" + b, [T(*q) for q in B], twig, b, 0.0036, share=share, surface="leaf")
        for i, (P, w) in enumerate((([(352, 598, 62), (330, 594, 70), (308, 598, 74)], 9), ([(396, 562, 52), (386, 548, 60), (384, 530, 62)], 8)) if b == "armL" else (([(632, 594, 80), (646, 586, 88), (668, 588, 92)], 9), ([(594, 564, 64), (608, 554, 70), (616, 538, 72)], 8))): leaflet(k, f"{b}leaf{i}", P, w * 1.25, b, share)
    for i, L in enumerate(([(468, 690, 14), (476, 740, 20), (496, 790, 26), (514, 830, 24), (522, 862, 24), (528, 894, 32)], [(520, 690, 6), (506, 742, 26), (532, 776, 14), (552, 802, 0), (561, 828, -4), (571, 862, 4)])):
        u_.skin_piece(k, f"leg{i}", [T(L, (15, 13.5, 12, 11, 13.5, 6))], twig, "body", 0.0036, surface="leaf")
        for j, (P, w) in enumerate((([(516, 846, 28), (502, 838, 34), (490, 828, 36)], 9), ([(519, 852, 14), (532, 838, 8), (538, 820, 6)], 8)) if i == 0 else (([(554, 812, 4), (552, 796, 10), (556, 780, 12)], 9), ([(558, 818, 0), (568, 808, -6), (576, 798, -8)], 8))): leaflet(k, f"ankle{i}{j}", P, w * 1.25, "body")


def add_buds(k):
    """The feelers with their lit buds, and the great one behind it in its cup of leaves."""
    U = AT.U; T = lambda L, r: tube(AT.line(L), np.array(r) * U, seg=10, per=5); lamp = "#FFD95A"
    def bud(name, c, d, w, h, bone):
        V, F = ell((0, 0, 0), (1, 1, 1), sub=3); d = unit(*d); x = unit(*np.cross(d, TOWARD)); y = np.cross(d, x); z = V[:, 2]; W = np.array(AT(*c)) + ((x * V[:, :1] + y * V[:, 1:2]) * (1 - 0.2 * z[:, None]) * w + d * z[:, None] * h) * U; px, py, t = AT.back(W); r = np.hypot((px - c[0]), (py - c[1])) / ((w + h) / 2)
        m.tint(k, name, outward((W, F)), mix(mix(flat("#F0A93A", len(W)), "#FFDD5C", smoothstep(0.95, 0.65, r)), "#FFFBCF", smoothstep(0.62, 0.35, r)), bone, surface="skin", glow=lamp)
    for i, (L, r, L2, big, small) in enumerate((([(400, 268, 112), (382, 232, 106), (371, 196, 92), (379, 158, 84)], (10, 9, 8, 7.5), [(377, 224, 104), (362, 214, 104), (351, 204, 104)], (386, 138, 84), (348, 196, 104)), ([(540, 272, 116), (556, 232, 110), (561, 192, 96), (549, 156, 88)], (10, 9, 8, 7.5), [(560, 222, 108), (578, 210, 106), (592, 196, 104)], (545, 135, 88), (596, 184, 104)))):
        u_.skin_piece(k, f"feeler{i}", [T(L, r), T(L2, (8, 7, 6))], twig, "head", 0.0034, surface="leaf"); bud(f"bud{i}", big, np.array(AT(*big)) - AT(*L[2]), 15, 20, "head"); bud(f"budlet{i}", small, np.array(AT(*small)) - AT(*L2[0]), 9.5, 13, "head")
    d = unit(*(RIGHT * 0.45 - UP * 0.9 - TOWARD * 0.35)); bud("lamp", (634, 742, -58), d, 57, 64, "body"); c = np.array(AT(634, 742, -58)); x = unit(*np.cross(d, TOWARD)); y = np.cross(d, x); u_.cord_of(k, "lampstalk", np.array([AT(560, 668, -36), AT(584, 676, -44), c - d * 52 * U]), 11 * U, TWIG, "body", surface="leaf", ends=1)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.2; h = x * math.cos(a) + y * math.sin(a); f = lambda a, b: mix(mix(flat(LEAF, len(a)), LEAFLT, smoothstep(-0.05, 0.1, b) * 0.7), LEAFDP, np.maximum(smoothstep(0.16, 0.06, np.abs(b)), smoothstep(0.86, 0.97, np.abs(b))) * 0.8)
        v_.petal(k, AT, f"lampleaf{i}", None, h - d * 0.2, 25, f, "body", points=[c - d * 62 * U + h * 6 * U, c - d * 54 * U + h * 34 * U, c - d * 34 * U + h * 60 * U, c - d * (14 - 8 * (i % 2)) * U + h * 84 * U], prof=((0, 0.4), (0.3, 0.95), (0.55, 1.0), (0.82, 0.6), (1, 0.03)), cup=-0.2, na=13, nb=9, thick=5, lining=LEAFDK, step=(3, 4), surface="leaf")


def add_wings(k):
    U = AT.U; six = tuple((0.12 + 0.068 * i, 1 if i % 2 else -1) for i in range(10)); four = tuple((0.16 + 0.085 * i, 1 if i % 2 else -1) for i in range(7))
    for b, s in (("L", -1), ("R", 1)):
        share = lambda P, b=b: (lambda q: {f"wing{b}": 0.55 + 0.4 * q, "body": 0.45 - 0.4 * q})(smoothstep(60, 180, np.abs(AT.back(P)[0] - 490)))
        for i, (A, B, w, bow, tw) in enumerate((((490 + 26 * s, 520), (176, 296) if s < 0 else (888, 296), 62 if s < 0 else 66, 0.07, six), ((490 + 26 * s, 532), (246, 560) if s < 0 else (802, 562), 37, 0.05, four))):
            out = unit(*(RIGHT * s - TOWARD * 0.22)); o = np.array(AT(*A, -52 - 16 * i)); dx, dy = abs(B[0] - A[0]), A[1] - B[1]; d = out * dx / (out @ (RIGHT * s)) + UP * dy; L = np.linalg.norm(d); e = np.cross(np.cross(out, UP), d / L); e = e if e[2] > 0 else -e
            z_.pane(k, f"pane{b}{i}", [o + (d * t + e * L * bow * math.sin(math.pi * t)) * U for t in np.linspace(0, 1, 6)], out, UP, w, tw, WINGS, f"wing{b}", share, U, rib=3.8, twig=1.9)


def look(u, v):
    C = mix(flat("#A85F12", len(u)), "#F7B62E", smoothstep(0.25, -0.75, v)); C[np.hypot((u - 0.03) / 0.44, (v - 0.05) / 0.5) < 1] = srgb("#3A1D0B"); C[np.hypot(u, v) > 0.86] = srgb("#6B3A12"); C[np.hypot((u + 0.27) / 0.33, (v - 0.42) / 0.3) < 1] = (1, 1, 1); C[np.hypot((u - 0.34) / 0.16, (v + 0.42) / 0.14) < 1] = srgb("#FFF3C0"); C[(np.hypot(u, v) > 0.8) & (v > 0.12)] = srgb(INK); return C


def sanzienel(src, out):
    k = Kit(src, coat="skin"); add_hair(k); add_skirt(k); tree = add_face(k); add_green(k); add_limbs(k); add_buds(k); add_wings(k); u_.build(k, None)
    c_.round_eyes(k, tree, AT, ((409, 396), (499, 398)), (23, 28), look, SKIN, INK, "head", line=0.16)
    k.export(out)


if __name__ == "__main__":
    sanzienel(*args())
