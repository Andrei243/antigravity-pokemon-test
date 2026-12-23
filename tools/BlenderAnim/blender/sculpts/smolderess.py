# Smolderess (No. 2758 of our own, grown from Salazzle) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/smolderess.py -- <the export's Smolderess.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2758-Smolderess.jpg) and the side view of its three-view sheet, whose
# own pixels the places here are written in: Salazzle risen to her full height as an empress: a slender black lizard drawn
# all over with lit lines of pink and coral, a crown of flame-bright petals from her brow to her nape, narrow golden eyes,
# smoke that smoulders off both shoulders, and a long tail that sweeps out, rises and forks into two fins.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
lick = sibling("kirinine").lick
ca = sibling("cobaltarch")
Sheet, Limb = ca.Sheet, ca.Limb
ex = sibling("excavabbit")
so = sibling("somnarna")
orc = sibling("orchimantis")
build_worn = sibling("scimitail").build_worn

HIDE, HIDEL, BELLY, JAW = "#29282E", "#3A3841", "#473D4D", "#403A47"
PINK, CORAL, ORANGE, CLAW, INK = "#F43FAE", "#FB6A62", "#FF9155", "#E845A6", "#0D0C10"
GP, GC = (0.75, 0.05, 0.4), (0.8, 0.14, 0.12)
Q = 0.70 / 1365
S = Sheet(620, 1400, Q, 1)
HC, BIG = np.array([622.0, 322.0]), 1.36                                       # head and crown made larger about the nape
hd = lambda X, Y, x=0.0: S(*(HC + (np.array([X, Y], float) - HC) * BIG), x * BIG)

TORSO = Limb(S, [(628, 408, 40, 0, 44), (642, 455, 58, 0, 66), (655, 515, 68, 0, 80), (660, 580, 64, 0, 74), (654, 670, 53, 0, 56), (640, 760, 57, 0, 64), (622, 850, 70, 0, 84), (612, 915, 54, 0, 62)])
OUTWAY = np.array([0.72, 0.69, 0])                                             # the way her tail sweeps: broad to both of the game's cameras
tl = lambda d, Y: S(560, Y) + OUTWAY * d * Q + np.array([0, 0.0, 0])
TAIL = [S(596, 850), tl(20, 940), tl(90, 1060), tl(190, 1190), tl(310, 1290), tl(425, 1308), tl(515, 1240), tl(548, 1130), tl(525, 1030), tl(500, 950)]
TAILR = np.array([66, 62, 55, 48, 42, 37, 33, 29, 25, 20]) * Q


def add_body(b):
    b.add("torso", TORSO.shape(26), HIDE, "body")
    b.add("neck", tube([S(632, 440), S(618, 375), hd(618, 318), hd(640, 270)], np.array([47, 44, 48, 52]) * Q), HIDE, "head")
    b.add("skull", ell(hd(652, 240), np.array((52, 62, 50)) * Q * BIG), HIDE, "head")
    b.add("snout", tube([hd(690, 252), hd(732, 266), hd(764, 278)], np.array([39, 29, 18]) * Q * BIG), HIDE, "head")
    b.add("jaw", tube([hd(672, 278), hd(715, 290), hd(752, 291)], np.array([33, 22, 13]) * Q * BIG), HIDE, "head")
    b.add("brow", ell(hd(690, 216, 30), np.array((15, 28, 12)) * Q * BIG, rot=(-20, 0, -14)), HIDE, "head", mirror=True)
    b.add("tail", tube(TAIL, TAILR, seg=18), HIDE, "tail")
    for tag, P, R in (("thigh", ((606, 870, 54), (640, 950, 64), (668, 1030, 72)), (62, 56, 42)), ("shin", ((668, 1030, 72), (605, 1115, 80), (556, 1190, 86)), (42, 35, 28)), ("shank", ((554, 1192, 86), (572, 1290, 92), (604, 1352, 96)), (28, 26, 25)), ("sole", ((600, 1358, 96), (650, 1372, 98)), (27, 22))):
        b.add(tag, tube([S(*p) for p in P], np.array(R) * Q), HIDE, "leg{s}", mirror=True)
    for i, (x0, x1, X1) in enumerate(((84, 64, 716), (97, 98, 738), (112, 136, 716))):
        b.add(f"toe{i}", tube([S(640, 1372, x0), S(684, 1370, (x0 + x1) / 2), S(X1, 1384, x1)], np.array([19, 17, 13]) * Q), HIDE, "leg{s}", mirror=True)
    front = lambda P, w: inside(np.abs(P[:, 0]) - w, 0.004)
    b.paint(lambda P: front(P, np.interp(P[:, 2], [0.24, 0.29, 0.4, 0.46, 0.52], [0.012, 0.026, 0.022, 0.028, 0.02])) * (P[:, 1] < -0.012) * (P[:, 2] < S(0, 400)[2]), BELLY, on=["torso"])
    b.paint(lambda P: smoothstep(hd(0, 281)[2], hd(0, 287)[2], P[:, 2]) * (P[:, 1] < hd(662, 0)[1]) * inside(hd(0, 330)[2] - P[:, 2], 0.004), JAW, on=["jaw", "snout", "neck"])
    def under(P):
        L = spline(TAIL, n=120); d = np.linalg.norm(P[:, None] - L[None], axis=2); i = d.argmin(1); return smoothstep(-0.25, -0.5, (P - L[i])[:, 2] / np.interp(i / 119, np.linspace(0, 1, len(TAILR)), TAILR))
    b.paint(under, BELLY, on=["tail"])


def add_claws(b):
    for i, (X, x) in enumerate(((716, 64), (738, 98), (716, 136))):
        p = S(X - 6, 1378, x); b.add(f"claw{i}", lick([p, p + (0, -0.014, 0.004), p + (0, -0.026, -0.002), p + (0, -0.034, -0.0095)], [0.0062, 0.0074, 0.005, 0.0008], (1, 0, 0), 0.9), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")
    p = S(552, 1352, 90); b.add("spur", lick([p + (0, -0.012, 0.01), p + (0, 0, 0.0), p + (0, 0.008, -0.016)], [0.0065, 0.0062, 0.0008], (1, 0, 0), 0.9), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def line(b, nm, at, P, w, bone, coral=False, lift=0.0018, fine=0.009):
    b.add(nm, cutout(at, so.stroke(P, w), lift, 0.004, fine), CORAL if coral else PINK, bone, fuse=False, glow=GC if coral else GP)


def add_marks(b, tree):
    """The lit lines: over the breast and the throat from the front, over ribs and thighs from the side, a scroll down the back."""
    fr = caster(tree, lambda x, Y: (np.array([x * Q, -0.3, S(0, Y)[2]]), np.array([0, 1.0, 0]))); at = lambda u, v, l: fr(np.asarray(u) / Q, np.asarray(v) / Q, l)
    bk = caster(tree, lambda x, Y: (np.array([x * Q, 0.3, S(0, Y)[2]]), np.array([0, -1.0, 0]))); back = lambda u, v, l: bk(np.asarray(u) / Q, np.asarray(v) / Q, l)
    k = lambda P, s=1: [(x * s * Q, y * Q) for x, y in P]; w = 10.5 * Q
    for s in (1, -1):
        t = "RL"[s < 0]
        for i, (P, g, c) in enumerate((([(34, 338), (20, 362), (0, 388)], 1, 0), ([(42, 378), (26, 405), (0, 432)], 1, 0), ([(72, 452), (48, 464), (24, 484), (6, 470)], 1.1, 0), ([(66, 500), (52, 540), (60, 572), (36, 606), (10, 640), (1, 690)], 1.45, 0),
                                       ([(1, 640), (2, 720), (0, 800)], 1.0, 0), ([(58, 612), (38, 640), (34, 700), (42, 776)], 1.0, 0), ([(56, 742), (40, 790), (48, 868)], 1.9, 1))):
            bone = "head" if i < 2 else "body"; line(b, f"front{i}{t}", at, k(P, s), w * g, bone, c)
        b.add(f"dot{t}", cutout(at, so.oval(6.5 * Q, 7.5 * Q, (24 * s * Q, 514 * Q), n=12), 0.0018, 0.004, 0.009), PINK, "body", fuse=False, glow=GP)
        for i, P in enumerate(([(22, 540), (40, 566), (18, 610), (34, 660), (20, 715)], [(30, 770), (56, 796), (66, 850)])):
            line(b, f"back{i}{t}", back, k(P, s), w * 1.1, "body", i == 1)
        side = caster(tree, lambda X, Y, s=s: (S(X, Y) * (0, 1, 1) + np.array([0.3 * s, 0, 0]), np.array([-1.0 * s, 0, 0]))); sd = lambda u, v, l, side=side: side(np.asarray(u) / Q, np.asarray(v) / Q, l)
        for i, (P, g, bn) in enumerate((([(628, 588), (652, 604), (684, 640)], 1.5, "body"), ([(652, 660), (668, 700), (690, 770)], 1.7, "body"), ([(600, 815), (592, 850), (622, 890), (604, 930)], 1.8, "leg" + t), ([(656, 862), (632, 905), (662, 950), (652, 1010)], 1.8, "leg" + t), ([(590, 1100), (604, 1130), (580, 1170)], 1.1, "leg" + t))):
            line(b, f"side{i}{t}", sd, k(P), w * g, bn, True)
    b.add("gem", cutout(at, k([(0, 604), (17, 556), (15, 532), (6, 540), (0, 528), (-6, 540), (-15, 532), (-17, 556)]), 0.003, 0.006, 0.01), CORAL, "body", fuse=False, glow=GC)
    b.add("gemin", cutout(at, k([(0, 578), (9, 554), (0, 538), (-9, 554)]), 0.0042, 0.004, 0.01), PINK, "body", fuse=False, glow=GP)
    # the tail: waves of coral along both flanks, then sparks, fading toward the fork
    n = 160; L = spline(TAIL, n=n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(TAILR)), TAILR)
    for s, view in ((1, unit(0.52, -0.85, 0.2)), (-1, unit(-0.5, 0.85, 0.25))):
        def tube_at(u, v, l, view=view):
            P = []
            for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u)))):
                j = min(max(a * 10, 0), 1) * (n - 1); f = lambda M: np.array([np.interp(j, np.arange(n), M[:, i]) for i in range(3)]); p, t, r = f(L), unit(*f(T)), np.interp(j, np.arange(n), R); o = unit(*(view - t * (view @ t))); w = np.cross(t, o); c = c / r; hit = tree.ray_cast(Vector(p + (o * math.cos(c) + w * math.sin(c)) * 0.12), Vector(-(o * math.cos(c) + w * math.sin(c)))); q = np.array(hit[0]) if hit[0] is not None and np.linalg.norm(np.array(hit[0]) - p) < r * 1.6 else p + (o * math.cos(c) + w * math.sin(c)) * r
                P.append(q + (o * math.cos(c) + w * math.sin(c)) * h)
            return np.array(P)
        t = "FB"[s < 0]
        for i, (P, g, c) in enumerate((([(0.013, 0.01), (0.019, -0.008), (0.026, 0.008), (0.034, -0.004)], 1.4, 1), ([(0.036, 0.009), (0.043, -0.006), (0.05, 0.004), (0.058, -0.002)], 1.25, 1), ([(0.061, 0.007), (0.066, 0.0), (0.072, -0.004)], 1.1, 0))):
            line(b, f"tail{i}{t}", tube_at, P, w * g, "tail", c, fine=0.0045)
        for i, (a, c, r) in enumerate(((0.035, -0.013, 1), (0.0595, -0.007, 1.1), (0.075, 0.004, 1.3), (0.0785, -0.004, 0.8), (0.082, 0.003, 1.2), (0.0865, -0.001, 1.3), (0.091, 0.002, 0.9))):
            b.add(f"spark{i}{t}", cutout(tube_at, so.oval(0.0011 * r, 0.0036 * r, (a, c), n=12), 0.0018, 0.004, 0.0045), CORAL, "tail", fuse=False, glow=GC)


FORK = [(1040, 912), (985, 858), (955, 812), (992, 824), (958, 790), (926, 750), (972, 766), (940, 705), (906, 640), (902, 575), (924, 500), (966, 436), (1012, 402), (1042, 396), (996, 450), (966, 520), (964, 600), (976, 655), (995, 690), (1010, 640), (1050, 588), (1108, 543), (1150, 500), (1185, 446), (1228, 414), (1290, 404), (1246, 456), (1200, 488), (1176, 522), (1164, 566), (1136, 616), (1126, 684), (1096, 748), (1074, 804), (1084, 818), (1108, 786), (1104, 850), (1094, 912)]


def add_fork(b):
    q = 0.000359 * 1.3; o = np.array(TAIL[-1]) + (0, 0, -0.012); e = unit(0.86, 0.5, 0); N = unit(*np.cross(e, (0, 0, 1.0)))
    def place(X, Y):
        u, v = (X - 1066) * q, (905 - Y) * q; return o + e * (u + 0.1 * v) + np.array([0, 0, v]) + N * (0.55 * u * abs(u) / 0.08 + 0.15 * v * v / 0.2)
    at = ca.sheetblade(place, N, FORK, 0.0085, 0.0022, 40); hue = lambda X, Y: ramp((905 - Y) / 500 + 0.1 * np.sin(X * 0.05), [(0.0, HIDE), (0.12, "#552A40"), (0.45, "#84345A"), (0.85, "#B84A76"), (1.05, "#D8648C")])
    orc.plate(b, "fork", at, FORK, 1.0, 2.0, hue, "tail", 34.0, surface="skin")
    for f, side in enumerate((1.18, -1.18)):
        for i, P in enumerate(([(972, 742), (930, 660), (918, 590), (940, 510), (986, 440)], [(922, 625), (938, 592), (958, 604), (962, 640), (946, 660), (936, 638)], [(1052, 770), (1066, 720), (1110, 660), (1116, 600), (1150, 540), (1210, 456)], [(1112, 610), (1072, 598), (1046, 626), (1048, 662), (1076, 664), (1080, 640)])):
            b.add(f"forkline{f}{i}", cutout(at, so.stroke(P, 15 if i % 2 == 0 else 11), side, 0.35 * side, 24.0), PINK, "tail", fuse=False, glow=GP)


def add_crown(b, tree):
    """The crown: petals from the brow over the skull to the nape in three rows, coral at the heart and pink at the tip."""
    c = hd(636, 250); n = 0; cols = ("#FFA24E", "#FF7C50", "#E92F9A")
    mid = [(76, 1.02), (106, 1.24), (138, 1.16), (170, 1.12), (203, 1.0), (238, 0.8)]
    for (tilt, scale, off) in ((0, 1.0, 0), (40, 0.98, 12)):
        for s in ((1, -1) if tilt else (1,)):
            for i, (g, l) in enumerate(mid):
                g = math.radians(g + off + (6 if tilt and i == 0 else 0)); f = np.array([0, -math.cos(g), math.sin(g)]); t = math.radians(tilt * (0.75 if i > 4 else 1)); d = unit(*(f * math.cos(t) + np.array([s * math.sin(t), 0, 0])))
                h = tree.ray_cast(Vector(c + d * 0.3), Vector(-d)); p = np.array(h[0]) if h[0] is not None else c + d * 0.06; L = 0.086 * l * scale; back = np.array([0, 0.25, -0.1]) * L * (1 if g < 2.2 else -0.1)
                x = np.array([s if tilt else 0.55, -0.55, 0.25]) if g < 2.0 else np.array([s if tilt else 0.75, -0.2, 0.5]); W = 0.066 * (0.8 + 0.2 * l) * scale
                orc.frond(b, f"petal{n}", [p - d * 0.014, p + d * L * 0.45, p + d * L * 0.8 + back * 0.4, p + d * L * 1.12 + back], [W * 0.5, W * 0.96, W * 0.86, W * 0.42, 0.001], x, "head", cols, cup=0.22, thick=0.0075, nu=5, nv=9, seed=n, rim=0.52); n += 1
    # the band on her brow, five points
    f = so.Face(tree, hd(690, 205), (0, -0.72, 0.7)); u = 0.001 * BIG; O = [(-26, -5), (-26, 5), (-16, 8), (0, 10), (16, 8), (26, 5), (26, -5), (15, -6), (0, -24), (-15, -6)]
    for i, (x, y, l) in enumerate(((-17, 6, 0.038), (0, 7, 0.052), (17, 6, 0.038))):
        p = f.at([x * u], [y * u], [0.002])[0]; d = unit(x * 0.018, -0.3, 1); V, F = lick([p - d * 0.006, p + d * l * 0.3, p + d * l * 0.7, p + d * l], [0.0105, 0.0088, 0.0048, 0.0008], (0, 1, 0.3), 0.6); b.add(f"point{i}", (V, F), None, "head", tint=ramp((V - p) @ d / l, [(0, "#F8586E"), (0.35, "#EF3FA4"), (1, "#FF86D2")]), fuse=False, surface="skin")
    orc.plate(b, "band", f.at, [(x * u, y * u) for x, y in O], 0.0045, 0.009, lambda a, v: ramp(v / u, [(-24, ORANGE), (-6, "#F8586E"), (8, "#EF3FA4")]), "head", 0.008, surface="skin")


def add_smoke(b):
    """Smoke off both shoulders: a thick waved tongue each, coral where it is born, plum and then ash as it goes, a second behind."""
    tones = [(0, "#D8665E"), (0.18, "#B04C66"), (0.42, "#7A3F68"), (0.72, "#54405C"), (1, "#4B4650")]
    def tongue(nm, P, R, k0=0.0, k1=1.0, flat=0.62, axis=(0.5, -0.8, 0.3)):
        V, F = tube(spline(P, n=34), np.interp(np.linspace(0, 1, 34), np.linspace(0, 1, len(R)), R) * (1 + 0.1 * np.sin(np.linspace(0, 1, 34) * 19)), seg=12, per=1); L = spline(P, n=200); i = np.linalg.norm(V[:, None] - L[None], axis=2).argmin(1); a = unit(*axis); d = (V - L[i]) @ a; V = V - np.outer(d * (1 - flat), a); t = k0 + (k1 - k0) * i / 199
        C = ramp(t, tones); lit = smoothstep(0.3, 0.75, (V - L[i]) @ unit(0.2, -0.4, 0.9) / np.interp(i / 199, np.linspace(0, 1, len(R)), R)); C = C + (ramp(np.clip(t - 0.2, 0, 1), tones) - C) * (0.65 * lit)[:, None]
        b.add(nm, outward((V, F)), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="skin")
    for s in (1, -1):
        g = 1.0 if s > 0 else 0.9
        p = lambda X, Y, x: S(X, Y, x * s)
        tongue(f"smoke{s}", [p(626, 474, 78), p(560, 452, 104), p(488, 462, 126), p(430, 420, 132), p(424, 356, 146), p(372, 312, 166), p(312, 318, 176), p(270, 276, 188)], np.array([22, 44, 50, 44, 41, 30, 16, 1.5]) * Q * g)
        tongue(f"wisp{s}", [p(500, 474, 124), p(448, 504, 146), p(394, 496, 160), p(360, 452, 170), p(330, 446, 178)], np.array([22, 26, 20, 12, 1.5]) * Q * g, 0.3, 1.0)
        tongue(f"curl{s}", [p(610, 470, 92), p(604, 512, 104), p(590, 540, 108)], np.array([18, 13, 1.5]) * Q * g, 0.05, 0.3)


def add_arms(b):
    for s, t in ((1, "R"), (-1, "L")):
        bone = "arm" + t; f = 0 if s > 0 else 16; A = [S(X, Y, x * s) for X, Y, x in ((632, 476, 78), (618, 560, 108), (612, 648, 128), (658, 736, 142), (704 + f, 806, 146))]
        b.add("arm" + t, tube(A, np.array([33, 29, 25, 22, 19]) * Q), HIDE, bone); b.add("hand" + t, ell(S(718 + f, 836, 146 * s), np.array((21, 23, 28)) * Q, rot=(-25, 0, 0)), HIDE, bone)
        for i, (X, Y, x, X1, Y1, x1) in enumerate(((728, 850, 130, 742, 912, 120), (736, 856, 145, 756, 924, 142), (734, 852, 160, 752, 916, 166), (704, 834, 128, 706, 876, 108))):
            p, e = S(X + f, Y, x * s), S(X1 + f, Y1, x1 * s); d = unit(*(e - p)); b.add(f"finger{i}{t}", tube([p, (p + e) / 2 + (0, -0.005, 0.002), e], np.array([13.5, 12.5, 11]) * Q), HIDE, bone)
            b.add(f"nail{i}{t}", lick([e - d * 0.004, e + d * 0.012 + (0, -0.002, 0), e + d * 0.022, e + d * 0.032 + (0, 0.004, 0)], [0.0062, 0.0068, 0.0045, 0.0008], (1, 0, 0), 0.9), CLAW, bone, fuse=False, surface="shell")
    tree = b.skin(0.0052)
    for s, t in ((1, "R"), (-1, "L")):
        side = caster(tree, lambda X, Y, s=s: (S(X, Y) * (0, 1, 1) + np.array([0.3 * s, 0, 0]), np.array([-1.0 * s, 0, 0]))); at = lambda u, v, l, side=side: side(np.asarray(u) / Q, np.asarray(v) / Q, l); k = lambda P: [(x * Q, y * Q) for x, y in P]
        for i, (P, g) in enumerate((([(602, 520), (622, 536), (650, 524)], 1.1), ([(600, 552), (616, 566), (640, 556)], 0.95), ([(610, 636), (606, 668), (640, 700), (650, 738), (684, 780)], 1.1))):
            line(b, f"armline{i}{t}", at, k(P), 10.5 * Q * g, "arm" + t, i < 2, fine=0.007)


def add_face(b, tree):
    near = lambda p, r=0.0: (lambda q: np.array(q[0]) + np.array(q[1]) * r)(tree.find_nearest(Vector(p)))
    for s in (1, -1):
        L = [near(hd(X, Y, x * s)) for X, Y, x in ((781, 284, 3), (768, 288, 14), (735, 283, 27), (700, 284, 36), (672, 278, 44), (658, 262, 48))]
        b.add(f"smile{s}", outward(tube(spline(L, n=18), np.interp(np.linspace(0, 1, 18), [0, 0.8, 1], [0.0026, 0.0032, 0.0016]), seg=6, per=1)), INK, "head", fuse=False)
        b.add(f"nostril{s}", ell(near(hd(768, 266, 10 * s)), (0.0022, 0.0042, 0.0026), sub=2), INK, "head", fuse=False)
        # the liner: from the inner corner down the snout, from the outer one up and back
        for i, (P, r) in enumerate((([(722, 250, 30), (736, 260, 26), (752, 266, 19)], 0.0026), ([(676, 234, 45), (658, 220, 46), (640, 206, 47)], 0.0034))):
            Z = [near(hd(X, Y, x * s), 0.0006) for X, Y, x in P]; b.add(f"liner{i}{s}", outward(tube(spline(Z, n=10), r * np.array([0.7, 1, 1, 1, 1, 0.9, 0.8, 0.6, 0.4, 0.2]), seg=6, per=1)), PINK, "head", fuse=False, glow=GP)
        for i, (X, Y, x, r) in enumerate(((640, 236, 48, 0.0058), (624, 244, 48, 0.0034), (606, 300, 46, 0.0052), (612, 324, 46, 0.0044))):
            p = near(hd(X, Y, x * s)); b.add(f"fleck{i}{s}", ell(p, (0.0024, r, r * 0.55), rot=(-25 if i < 2 else 55, 0, 0), sub=3), CORAL, "head", fuse=False, glow=GC)


def smolderess(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); tree = b.skin(0.0056)
    add_claws(b); add_marks(b, tree); add_fork(b); add_crown(b, tree); add_smoke(b); add_face(b, tree)
    build_worn(b, ["front", "back", "side", "tail", "spark", "dot", "gem"], voxel=0.0056, smooth=4, band=0.005, wband=0.03)
    gold = lambda u, v: ramp(np.hypot(u * 0.8, v * 0.9 + 0.12), [(0, "#FFE36B"), (0.4, "#FFC94A"), (0.75, "#FB8A3C"), (1.0, "#EE4A4E")])
    almond = [(-1.0, -0.42), (-0.45, 0.22), (0.1, 0.62), (0.65, 0.78), (1.1, 0.72), (0.86, 0.1), (0.45, -0.5), (-0.1, -0.78), (-0.6, -0.72)]
    ex.eyes_of(b, tree, hd(700, 240, 40), (0.76, -0.63, 0.14), (0.0245, 0.0165), almond,
               [(None, gold, (0.8, 0.5, 0.15)), (so.oval(0.13, 0.72, (-0.05, 0.0), n=14, p=1.5), "#1A0C12", None), (so.oval(0.12, 0.17, (-0.26, 0.3), n=10), "#FFFBEA", None)], INK, brow=(0.18, 0.5), line=0.34, rim=1.2, fine=0.007, shut="#F58A5C")
    add_arms(b)
    b.build(voxel=0.0052, smooth=4, band=0.005, wband=0.02, name="arms")
    k.export(out)


if __name__ == "__main__":
    smolderess(*args())
