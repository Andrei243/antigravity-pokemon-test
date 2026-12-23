# Stridestorm (No. 5145 of our own, grown from Zapdos-Galar) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stridestorm.py -- <the export's Stridestorm.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/5145-Stridestorm.jpg) and the side view of its three-view sheet: a great
# orange runner on two bent, muscled legs, two black bands round each above the knee, a heavy hooked beak under a scowl,
# a crest of orange and black swept back off its crown, charcoal wings folded short along its flanks like a runner's
# arms, a torn black tail thrown up behind, and long bare shanks on black-taloned feet.
# Places are the side view's pixels (M), the head's a little larger (HS).
# To be shared: `girth` (a slanting band round a lofted limb), `talons` (a bird's foot planted on the ground).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, outward, sibling, args

ho = sibling("hoarsteed")
gl, Limb, ramp, Bird, cutout, so, ex, tone = ho.gl, ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone
Sheet = sibling("cobaltarch").Sheet
ease = sibling("aurelias").ease
vane = gl.vane

ORANGE, ORANGED, ORANGEL = "#DB6526", "#A84619", "#F08B45"
COAL, COALD, COALL = "#37352F", "#1F1E1B", "#504D45"
BLACK, HORN, HORND, HORNL = "#1D1C19", "#6F6660", "#443E3A", "#8F8680"
SHANK, SCALE, TALON, INK = "#4B413A", "#2D2823", "#1C1A18", "#1A1512"
Q = 0.0018
M = Sheet(690, 720, Q, -1)
BIG, PIV = 1.22, (612, 238)
HS = Sheet(PIV[0] + (690 - PIV[0]) / BIG, PIV[1] + (720 - PIV[1]) / BIG, Q * BIG, -1)


def quill(b, name, P, half, stops, bone, face, thick=0.018, tilt=6.0, mirror=False, n=16, dark=0.72, nicks=(), shaft=1.2, surface="fur"):
    """A feather along a curve: half its half width at each point, its hinder half in shade, a pale shaft between; nicks (where
    along it, on which side) are torn out of its vane."""
    L = spline(np.array(P, float), n=n); t = np.linspace(0, 1, n); l = np.interp(t, np.linspace(0, 1, len(half)), half); r = l.copy()
    for p, s in nicks:
        g = 1 - 0.5 * np.clip(1 - np.abs(t - p) / 0.06, 0, 1); l, r = (l * g, r) if s < 0 else (l, r * g)
    (V, F), f, g, s = vane(L, l, r, face, thick, tilt); C = ramp(f, stops) * np.where(g > 0.5, dark, np.where(np.abs(g) < 0.5, shaft, 1.0))[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, surface=surface)


def girth(b, name, limb, mid, wide, bone, colour, lift=0.005, slant=0.0, m=48, mirror=True):
    """A band round a lofted limb: mid and wide in its sections' own count, slant how much lower it runs behind."""
    a = np.linspace(0, 2 * math.pi, m, endpoint=False); K = len(limb.C) - 1; R = []
    for dt, h in ((-1, -0.012), (-0.96, lift * 0.7), (-0.7, lift), (0.7, lift), (0.96, lift * 0.7), (1, -0.012)):
        G = []
        for q in a:
            c, r = limb.ring(q, (mid - slant * math.cos(q) + dt * wide) / K); G.append(c + r + r / np.linalg.norm(r) * h)
        R.append(G)
    R = np.array(R); k = len(R); F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % k) * m + (j + 1) % m, ((i + 1) % k) * m + j] for i in range(k) for j in range(m)]
    b.add(name, outward((R.reshape(-1, 3), F)), colour, bone, fuse=False, mirror=mirror, surface="cloth")


def talons(b, at, bone, r=0.021, long=0.112, turn=8.0, lift=0.021):
    """A foot planted: three toes forward and one behind, each knuckled, with a hooked talon."""
    x, y = at
    for i, (a, L) in enumerate(((-31, 0.96), (2, 1.1), (35, 0.96), (182, 0.66))):
        q = math.radians(a + turn); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([x, y, lift]); L = long * L
        b.add(f"toe{i}", tube([o + (0, 0, 0.012), o + d * L * 0.36 + (0, 0, 0.013), o + d * L * 0.68 + (0, 0, 0.004), o + d * L], [r * 1.12, r, r * 0.92, r * 0.86], seg=14), SHANK, bone, mirror=True)
        e = o + d * L * 1.02; V, F = outward(tube([e - d * 0.006 + (0, 0, 0.004), e + d * 0.024 + (0, 0, 0.005), e + d * 0.044 - (0, 0, 0.006), e + d * 0.054 - (0, 0, 0.0195)], [r * 0.82, r * 0.7, r * 0.42, 0.0012], seg=9, per=3))
        b.add(f"talon{i}", (V, F), None, bone, tint=tone(V, F, (TALON, "#4A4641", "#0E0D0C")), fuse=False, mirror=True, surface="shell")


TRUNK = Limb(M, [(800, 370, 34, 0, 26), (770, 378, 50, 0, 44), (735, 384, 65, 0, 58), (690, 377, 80, 0, 67), (640, 368, 80, 0, 69), (600, 352, 74, 0, 63), (572, 336, 48, 0, 44)], ref=(0, 0, 1))
NECKL = Limb(M, [(604, 345, 62, 0, 56), (603, 300, 47, 0, 43), (608, 262, 39, 0, 36), (612, 228, 40, 0, 37), (610, 205, 38, 0, 37)])
LEG = Limb(M, [(690, 420, 58, 62, 47), (681, 462, 50, 71, 45), (680, 502, 49, 79, 43), (696, 533, 47, 85, 40), (726, 560, 37, 90, 32), (746, 576, 25, 93, 24)])
TARS = Limb(M, [(746, 574, 20, 93, 20), (750, 592, 20.5, 94, 20), (737, 625, 19, 97, 18), (720, 662, 19, 100, 18), (710, 690, 22, 101, 22)])


def add_body(b):
    b.add("trunk", TRUNK.shape(28), ORANGE, "body"); b.add("neck", NECKL.shape(24), ORANGE, "head"); b.add("rump", ell(M(788, 362), (0.055, 0.07, 0.06)), ORANGE, "tail")
    b.add("skull", ell(HS(604, 197), (0.071, 0.095, 0.0665)), ORANGE, "head"); b.add("snout", ell(HS(566, 200), (0.052, 0.055, 0.047)), ORANGE, "head")
    b.add("leg", LEG.shape(26), ORANGE, "leg{s}", mirror=True); b.add("tars", TARS.shape(20), SHANK, "leg{s}", mirror=True)
    b.add("calf", ell(M(704, 521, 84), (0.067, 0.08, 0.06), rot=(-30, 0, 0)), ORANGE, "leg{s}", mirror=True)
    talons(b, M(710, 0, 101)[:2], "leg{s}")
    b.paint(lambda P: 0.8 * smoothstep(0.58, 0.48, P[:, 2]) * (P[:, 2] > 0.4), ORANGED, on=["trunk"])
    b.paint(lambda P: 0.7 * smoothstep(0.11, 0.05, np.abs(P[:, 0])) * (P[:, 2] < 0.47), ORANGED, on=["leg", "calf"])
    b.paint(lambda P: 0.7 * np.exp(-((P[:, 1] + 0.06 - 0.35 * (0.33 - P[:, 2])) / 0.035) ** 2 - ((P[:, 2] - 0.33) / 0.035) ** 2) * (np.abs(P[:, 0]) > 0.1), ORANGEL, on=["leg", "calf"])
    b.paint(lambda P: 0.75 * smoothstep(0.87, 0.83, P[:, 2] - 0.5 * (P[:, 1] + 0.2)) * smoothstep(0.76, 0.8, P[:, 2]) * (P[:, 1] < -0.1), ORANGED, on=["neck", "snout"])
    b.paint(lambda P: 0.55 * np.exp(-((P[:, 2] - 0.7) / 0.07) ** 2 - (P[:, 0] / 0.08) ** 2) * (P[:, 1] < -0.1), ORANGEL, on=["trunk", "neck"])


def fluff(b, tree, rows, bone_of):
    """Rows of points on the breast, the neck and the back: each roots in the coat's own colour and parts only at its end."""
    n = 0
    for r, (z, y0, a0, a1, count, L, h) in enumerate(rows):
        for i in range(count):
            a = a0 + (a1 - a0) * (i + 0.5 * (r % 2) * 0.8) / (count - 0.6); p, nr = gl.cast(tree, a, z + 0.012 * math.sin(2.3 * i + r), y0)
            if p is None:
                continue
            d = np.array([0, 0, -1.0]) + nr * nr[2]; d = unit(*d); l = L * (1 + 0.16 * math.sin(1.9 * i + r))
            quill(b, f"fluff{n}", [p - d * l * 0.1 - nr * 0.022, p + d * l * 0.18 - nr * 0.004, p + d * l * 0.55 + nr * 0.0035, p + d * l + nr * 0.009], np.array([0.3, 0.9, 0.86, 0.02]) * h, [(0, ORANGE), (0.5, ORANGE), (1, (ORANGEL, "#E57532", ORANGE)[(i + r) % 3])], bone_of(z), tuple(nr), thick=0.011, n=8, tilt=0, dark=0.86, shaft=1.06); n += 1


def add_coat(b, tree):
    fluff(b, tree, [(0.605, -0.06, -32, 32, 3, 0.1, 0.031), (0.665, -0.08, -56, 56, 5, 0.11, 0.03), (0.735, -0.11, -84, 84, 5, 0.115, 0.03), (0.81, -0.14, -105, 105, 5, 0.1, 0.025)], lambda z: "body" if z < 0.76 else "head")
    for i, (X, Y, U, V_, x) in enumerate(((648, 270, 672, 282, 0.0), (650, 285, 692, 296, 0.02), (650, 285, 690, 298, -0.02), (690, 300, 728, 312, 0.012), (690, 302, 726, 316, -0.02), (735, 322, 770, 336, 0.0), (650, 222, 668, 250, 0.03), (650, 222, 668, 252, -0.03), (655, 200, 678, 230, 0.0), (650, 240, 662, 264, 0.0))):
        p, q = (HS if Y < 260 else M)(X, Y) + np.array([x, 0, 0]), (HS if Y < 260 else M)(U, V_) + np.array([x * 1.5, 0, 0]); d = (q - p) * 1.5; q = p + d
        quill(b, f"nape{i}", [p - d * 0.7 - (0, 0, 0.014), p + (0, 0, 0.0), p + d * 0.5 + (0, 0, 0.004), q], np.array([0.014, 0.024, 0.017, 0.0005]), [(0, ORANGE), (1, "#E87B38")], "head" if Y < 290 else "body", (0.3, 0.3, 0.9) if Y > 260 else (0.5, 0.8, 0.3), thick=0.022, n=9)
    for i, (X, Y, U, V_) in enumerate(((594, 206, 622, 196), (598, 214, 626, 212), (596, 222, 616, 228))):      # ragged cheek
        p, q = HS(X - 5, Y, 25), HS(U, V_, 43); quill(b, f"cheek{i}", [p, (p + q) / 2 + (0.006, 0, 0), q], np.array([0.004, 0.0165, 0.0005]), [(0, ORANGE), (0.5, ORANGE), (1, ORANGEL)], "head", (1, -0.1, 0.1), thick=0.016, n=7, mirror=True)


def add_head(b, tree):
    P = [HS(572, 199), HS(541, 199), HS(516, 207), HS(503, 228), HS(511, 254)]; V, F = tube(P, np.array([22, 21.5, 17.5, 10, 0.8]) * Q * BIG, seg=18, per=6); V = V * (0.82, 1, 1)
    V, F = outward((V, F)); C = tone(V, F, (HORN, HORNL, HORND)); L = spline(P, per=8); t = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1); g = smoothstep(0.7, 1.0, t)[:, None] * 0.6
    b.add("beak", (V, F), None, "head", tint=C * (1 - g) + srgb(HORND) * g, fuse=False, surface="shell")
    V, F = tube([HS(580, 215), HS(548, 224), HS(524, 227)], np.array([11, 10.5, 4]) * Q * BIG, seg=14, per=5); b.add("lowbeak", outward((V * (1.0, 1, 1), F)), HORND, "head", fuse=False, surface="shell")
    for s in (1, -1):                                                          # the corner of the mouth, the nostril
        b.add(f"gape{s}", outward(tube([HS(524, 221, 9 * s), HS(548, 216, 19 * s), HS(570, 212, 27 * s), HS(581, 215, 30 * s)], np.array([0.0025, 0.005, 0.006, 0.002]), seg=7, per=4)), INK, "head", fuse=False)
        b.add(f"nostril{s}", outward(ell(HS(537, 192, 15.5 * s), (0.005, 0.011, 0.006), sub=2)), INK, "head", fuse=False)
    B = [HS(545, 187, 6), HS(554, 179, 18), HS(567, 172, 26), HS(581, 166, 28), HS(596, 160, 25)]; V, F = outward(tube(B, [0.003, 0.0115, 0.0135, 0.0095, 0.001], seg=11, per=4)); b.add("brow", (V, F), None, "head", tint=tone(V, F, (ORANGE, ORANGEL, ORANGED)), fuse=False, mirror=True)
    # the crest: its middle feathers lean to +X, so that both cameras see them broad; the outer ones are pairs
    lean = 0.42; O, K = [(0, ORANGE), (0.6, "#E26F2D"), (1, ORANGEL)], [(0, COALD), (0.5, BLACK), (1, "#2C2B27")]
    H = lambda X, Y, x: HS(X, Y) + np.array([(X - 590) * Q * BIG * lean + x, 0, 0]); f = (0.8, -0.5, 0.3)
    for i, (L, h, c, x, nk) in enumerate((([(572, 188), (588, 146), (612, 118), (630, 102)], 9, K, -0.012, ()), ([(584, 188), (612, 137), (658, 108), (697, 72)], 9.5, O, 0.0, ()), ([(594, 190), (628, 143), (688, 112), (748, 62)], 14, K, 0.012, ((0.72, -1), (0.82, 1), (0.6, 1))), ([(602, 188), (632, 150), (656, 136), (680, 116)], 10, O, 0.028, ()), ([(610, 186), (656, 152), (702, 144), (736, 126)], 11, K, 0.004, ((0.7, 1), (0.84, 1))))):
        quill(b, f"crest{i}", [H(X, Y, x) for X, Y in L], np.array([0.3, 0.9, 1.05, 0.02]) * h * Q * BIG if i not in (2, 4) else np.array([0.3, 0.75, 1.08, 0.02]) * h * Q * BIG, c, "head", f, thick=0.03, n=20, nicks=nk)
    for i, (L, h, c) in enumerate((([(590, 180, 14), (636, 162, 31), (688, 178, 46), (738, 186, 56)], 10, O), ([(584, 176, 10), (620, 142, 24), (662, 132, 34), (700, 114, 42)], 10, K), ([(616, 180, 20), (664, 187, 38), (698, 200, 46), (724, 200, 50)], 8, O))):
        quill(b, f"side{i}", [HS(X, Y, x) for X, Y, x in L], np.array([0.45, 1.05, 0.85, 0.02]) * h * Q * BIG, c, "head", (0.75, -0.1, 0.6), thick=0.026, n=18, mirror=True)


def wing_at(X, Y, l=0.0):
    """The folded wing's skin: the side view's pixels, l out of it."""
    X, Y, l = (np.asarray(q, float) for q in np.broadcast_arrays(X, Y, l)); m = np.interp(X, [575, 620, 700, 780, 876], [358, 372, 388, 396, 392]); h = np.interp(X, [575, 620, 700, 780, 876], [28, 52, 52, 34, 14])
    x = np.interp(X, [572, 590, 625, 680, 740, 800, 876], [0.088, 0.118, 0.14, 0.148, 0.137, 0.118, 0.1]) + 0.022 * (1 - np.clip(np.abs(Y - m) / h, 0, 1.3) ** 2)
    return np.stack([x + l, (X - 690) * Q, (720 - Y) * Q], -1)


def add_wings(b):
    at = lambda u, v, l: wing_at(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u))))
    O = [(577, 372), (574, 352), (584, 332), (606, 322), (640, 320), (680, 328), (716, 344), (752, 360), (786, 374), (770, 404), (740, 424), (700, 434), (660, 430), (626, 414), (596, 394)]
    V, F = cutout(at, O, 0.006, 0.05, 20.0); b.add("wingbase", (V, F), None, "wing{s}", tint=tone(V, F, (COAL, COALL, COALD)), fuse=False, mirror=True)
    S = lambda c0, c1: [(0, c0), (0.6, c0), (1, c1)]; n = 0
    for tier, (lift, rows) in enumerate(((0.012, (([(606, 392), (680, 427), (775, 425), (880, 388)], 13), ([(612, 382), (690, 411), (775, 409), (856, 396)], 13), ([(618, 372), (690, 395), (765, 393), (850, 383)], 12.5), ([(624, 362), (690, 379), (752, 378), (808, 384)], 12), ([(628, 350), (690, 362), (742, 363), (794, 372)], 11.5), ([(632, 340), (680, 346), (722, 351), (762, 362)], 11))),
                                         (0.022, (([(590, 380), (630, 412), (676, 440)], 12), ([(596, 374), (650, 402), (704, 416)], 12.5), ([(602, 364), (660, 388), (722, 400)], 12.5), ([(606, 352), (664, 372), (726, 380)], 12.5), ([(610, 342), (662, 355), (718, 359)], 12), ([(612, 332), (650, 335), (694, 341)], 11))),
                                         (0.032, (([(580, 366), (606, 392), (640, 412)], 12), ([(584, 358), (618, 378), (660, 393)], 12.5), ([(588, 348), (624, 362), (664, 372)], 12.5), ([(594, 338), (626, 345), (662, 351)], 12))))):
        for i, (L, h) in enumerate(rows):
            quill(b, f"wing{n}", [wing_at(X, Y, lift + 0.003 * (i % 2)) for X, Y in L], np.array([0.7, 1.0, 0.95, 0.03]) * h * Q, S(COAL, COALL), "wing{s}", (1, -0.12, 0.12), thick=0.014, n=16, tilt=7, mirror=True, dark=0.62, shaft=1.25); n += 1
    V, F = outward(ell(wing_at(606, 352, 0.012), (0.026, 0.056, 0.05), sub=3)); b.add("wingcap", (V, F), None, "wing{s}", tint=tone(V, F, (COAL, COALL, COALD)), fuse=False, mirror=True)


def add_tail(b):
    e, o = unit(0.5, 0.866, 0), M(790, 0); n_ = np.array([0.866, -0.5, 0]); T = lambda X, Y, x=0.0: np.array([o[0], o[1], M(X, Y)[2]]) + e * (X - 790) * Q * 0.95 + n_ * x; f = (0.74, -0.6, 0.3); K = [(0, COALD), (0.4, BLACK), (1, "#302E2A")]
    for i, (L, h, x, nk) in enumerate((([(796, 345), (870, 285), (954, 216)], 16, 0.0, ((0.55, -1), (0.68, 1), (0.82, -1))), ([(796, 352), (875, 308), (950, 260)], 15, 0.018, ((0.6, 1), (0.75, -1))), ([(796, 360), (868, 334), (928, 312)], 13.5, 0.008, ((0.6, 1), (0.78, 1))), ([(794, 340), (842, 284), (888, 238)], 13, -0.012, ((0.62, -1), (0.78, 1))), ([(794, 352), (850, 312), (905, 286)], 13, -0.024, ((0.66, 1),)), ([(796, 364), (850, 352), (894, 344)], 11, -0.012, ((0.6, 1),)))):
        quill(b, f"tail{i}", [T(X, Y, x * (0.4 + 0.6 * j)) for j, (X, Y) in enumerate(L)], np.array([0.45, 1.05, 0.02]) * h * Q, K, "tail", f, thick=0.026, n=22, nicks=nk)
    for i, (U, V_, x) in enumerate(((816, 308, -0.012), (838, 308, 0.006), (848, 330, 0.02), (852, 352, 0.024), (840, 368, 0.016), (820, 388, 0.004), (842, 340, -0.026), (834, 360, -0.026))):
        p, q = T(778, 352, x * 0.4), T(U, V_, x * 1.3); quill(b, f"tuft{i}", [p, p * 0.45 + q * 0.55, q], [0.018, 0.03, 0.0005], [(0, ORANGE), (0.6, ORANGE), (1, ORANGEL)], "tail", f, thick=0.034, n=9)


def add_legs(b, tree):
    girth(b, "bandhigh", LEG, 1.0, 0.235, "leg{s}", BLACK, slant=0.17, lift=0.0035); girth(b, "bandlow", LEG, 1.72, 0.235, "leg{s}", BLACK, slant=0.15, lift=0.0035)
    c = M(748, 578, 94)
    for i in range(9):                                                         # the coat ends in points over the bare shank
        a = 2 * math.pi * i / 9 + 0.2; o = np.array([math.sin(a), -math.cos(a), 0]); p = c + o * (0.043, 0.048, 0) + (0, 0, 0.012 + 0.012 * (math.cos(a) > 0)); L = 0.062 + 0.012 * math.sin(3 * i)
        quill(b, f"cuff{i}", [p + (0, 0, 0.03) - o * 0.012, p + o * 0.004, p + o * 0.004 - o * 0.004 - (0, 0, L)], [0.015, 0.0205, 0.0005], [(0, ORANGE), (1, ORANGED if math.cos(a) < 0 else "#E57532")], "leg{s}", tuple(o + (0, 0, 0.2)), thick=0.014, n=7, mirror=True)
    at = TARS.at(tree, 0.03)
    for i, (v, w, h) in enumerate(((38, 34, 6.5), (51, 36, 6.5), (64, 36, 6.5), (77, 38, 6.5), (90, 42, 6))):      # broad scales down the front of the shank
        b.add(f"scale{i}", cutout(at, [(w * x, v + h * y) for x, y in ((-0.7, -0.85), (0.7, -0.85), (1, 0), (0.7, 0.85), (-0.7, 0.85), (-1, 0))], 0.0032, 0.008, 18.0), SCALE, "leg{s}", fuse=False, mirror=True, surface="scales")


def stridestorm(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0084)
    add_coat(b, tree); add_head(b, tree); add_wings(b); add_tail(b); add_legs(b, tree)
    def weigh(P, W, bi):
        h = W[:, bi["head"]] * (1 - smoothstep(0.7, 0.86, P[:, 2])); W[:, bi["head"]] -= h; W[:, bi["body"]] += h; return W
    k.weigh = weigh; ob = b.build(voxel=0.0084, smooth=4, band=0.006, wband=0.045); ease(ob, {"wing": 0.4, "tail": 0.7})
    almond = [(-1.1, -0.55), (-0.5, 0.02), (0.05, 0.36), (0.6, 0.62), (1.05, 0.74), (1.0, 0.0), (0.6, -0.68), (0.0, -0.9), (-0.6, -0.8)]
    ex.eyes_of(b, tree, HS(568, 191.5, 27), (0.84, -0.54, 0.06), (0.045, 0.0385), almond, [(None, "#F1EFEA", None), (so.oval(0.42, 0.6, (-0.08, -0.12), n=18), "#5E5A57", None), (so.oval(0.23, 0.34, (-0.1, -0.12), n=14), "#100E0D", None), (so.oval(0.12, 0.16, (0.08, 0.1), n=12), "#FFFFFF", None)],
               INK, brow=(-0.05, 0.42), line=0.3, rim=1.24)
    k.export(out)


if __name__ == "__main__":
    stridestorm(*args())
