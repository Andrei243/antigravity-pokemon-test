# Hypnoskye (No. 5144 of our own, grown from Articuno-Galar) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hypnoskye.py -- <the export's Hypnoskye.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/5144-Hypnoskye.jpg), which looks the other way and is mirrored here: a
# purple bird of prey hovering upright, pale cold eyes, long curling plumes blown back off its crown, half-open wings
# whose last feathers have come loose and hang in the air before them as blades of violet light, and a train of dark
# feathers that sweeps down and round under its feet to one great plume with an open eye of light in it.
# Places are the drawing's pixels as the front camera sees them (cam, W for the wing's plane), the body's the side view's (M).
# To be shared: `quill` (a two-toned feather along a curve), `shard_of_light` (a floating blade with a pale edge),
# `gaze` (an eye of light on both faces of a plume).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, outward, sibling, args

ho = sibling("hoarsteed")
gl, Limb, ramp, Bird, cutout, so, ex, tone = ho.gl, ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone
Sheet = sibling("cobaltarch").Sheet
ease = sibling("aurelias").ease
vane, lock = gl.vane, gl.lock

BODY, BODYD, NECK_, HEAD_, FACE = "#5F2B7E", "#43205F", "#7D49A8", "#875CB8", "#A08FD2"
ARM, QUILL, QUILLD, TRAIN, TRAIND = "#83479F", "#4B2A78", "#30195A", "#3E2069", "#22103E"
SLATE, SLATED, CLAW, INK = "#3F3852", "#2A2438", "#1E1A28", "#24123C"
VIOLET, PALE = "#8B4DF0", "#E6C8FF"
GLOW = (0.28, 0.1, 0.5)
Q = 0.00116
RIGHT, AWAY, UP = unit(0.853, 0.522, 0), unit(-0.522, 0.853, 0), np.array([0, 0, 1.0])
FRONT = (0.5, -0.83, 0.2)
QS = 0.00163
M = Sheet(782, 787, QS, 1)
BIG, PIV = 1.24, (806, 238)
HS = Sheet(PIV[0] - (PIV[0] - 782) / BIG, PIV[1] + (787 - PIV[1]) / BIG, QS * BIG, 1)
POINT = ((0, 0.5, 0.5), (0.18, 0.8, 0.8), (0.42, 1, 1), (0.66, 0.92, 0.88), (0.82, 0.66, 0.6), (0.93, 0.32, 0.28), (1, 0.02, 0.02))


def cam(X, Y, d=0.0):
    """A place of the drawing, mirrored, in the plane the front camera sees broad, d behind the body's axis."""
    return RIGHT * (640 - X) * Q + AWAY * d + UP * (0.134 + (985 - Y) * Q)


# the wing's plane: out and a little back
EX = unit(0.927, 0.375, 0); WN = np.cross(EX, UP); ROOT = np.array([0.066, 0.004, 0.795])


def W(X, Y, off=0.0):
    a, z = (640 - X) * 0.00099, (408 - Y) * 0.00106; return ROOT + EX * a + UP * z + WN * (off - 0.16 * a * a)


def quill(b, name, P, half, stops, bone, face=FRONT, thick=0.015, tilt=6.0, mirror=False, shape=None, n=None, dark=0.72, glow=None, surface="fur"):
    """A feather along a curve: half its half width at each point (or one number under a shape), its hinder half in shade and a
    pale shaft between; stops its colours from root to tip."""
    P = np.array(P, float); n = n or (9 if len(P) < 3 else 18); L = spline(P, n=n) if len(P) > 2 else P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]; t = np.linspace(0, 1, n)
    if shape is None:
        l = r = np.interp(t, np.linspace(0, 1, len(half)), half)
    else:
        q = np.array(shape); l, r = half * np.interp(t, q[:, 0], q[:, 1]), half * np.interp(t, q[:, 0], q[:, 2])
    (V, F), f, g, s = vane(L, l, r, face, thick, tilt); C = ramp(f, stops) * np.where(g > 0.5, dark, np.where(np.abs(g) < 0.5, 1.22, 1.0))[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, glow=glow, surface=surface)


def shard_of_light(b, name, at, p, q, w, bone, mirror=False, seed=0):
    """A blade of light that has left its feather: from p to q in the pixels of at, w its half width; a pale rim and a violet heart."""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; e = np.array([-d[1], d[0]])
    O = [(1.0, 0.0), (0.84, 0.42), (0.6, 0.82), (0.36, 1.0), (0.24, 0.92), (0.16, 0.5), (0.02, 0.62), (0.09, 0.18), (-0.1, 0.0), (0.05, -0.2), (0.1, -0.72), (0.2, -0.62), (0.3, -0.98), (0.5, -0.72), (0.76, -0.36)]
    def lay(tag, k, thick, stops, inset):
        R = [p + d * (inset + (t - inset) * k) * L + e * s * w * k for t, s in O]; V, F = cutout(lambda u, v, l: np.array([at(x, y, h) for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u))))]), R, thick / 2, thick, 45.0)
        A, B = at(*p), at(*q); t = np.clip((V - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1); b.add(name + tag, (V, F), None, bone, tint=ramp(t, stops), fuse=False, mirror=mirror, glow=GLOW, surface="skin")
    lay("rim", 1.0, 0.012, [(0, "#B98AF6"), (0.5, "#DDBBFF"), (1, "#F2E2FF")], 0.4); lay("heart", 0.66, 0.0175, [(0, "#6A2FD6"), (0.45, "#9556F2"), (1, "#CB98FC")], 0.34)


TRUNK = Limb(M, [(818, 268, 34, 0, 31), (824, 298, 41, 0, 40), (815, 330, 47, 0, 44), (793, 362, 48, 0, 43), (771, 392, 39, 0, 36), (752, 418, 25, 0, 25)])
NECKL = Limb(M, [(822, 292, 36, 0, 34), (811, 258, 31, 0, 28), (806, 232, 27, 0, 25), (814, 212, 25, 0, 24)])


def add_body(b):
    b.add("trunk", TRUNK.shape(26), BODY, "body"); b.add("neck", NECKL.shape(24), NECK_, "head"); b.add("skull", ell(HS(832, 206), (0.0475, 0.0585, 0.0475)), HEAD_, "head"); b.add("snout", ell(HS(850, 209), (0.03, 0.035, 0.029)), HEAD_, "head")
    b.add("rump", ell(M(745, 408), (0.045, 0.055, 0.05)), BODY, "tail")
    b.paint(lambda P: 0.85 * smoothstep(0.02, 0.07, P[:, 1] + 0.7 * (P[:, 2] - 0.8)), BODYD, on=["trunk"]); b.paint(lambda P: 0.6 * smoothstep(-0.05, 0.02, P[:, 1]), BODY, on=["neck"])
    c = HS(845, 206); b.paint(lambda P: 0.85 * np.exp(-((P[:, 1] - c[1]) / 0.034) ** 2 - ((P[:, 2] - c[2] + 0.004) / 0.019) ** 2), FACE, on=["skull", "snout"])


def add_coat(b, tree):
    n = 0
    for r, (z, y0, a1, count, L, h, bone) in enumerate(((0.715, -0.03, 40, 4, 0.125, 0.024, "body"), (0.76, -0.03, 62, 5, 0.12, 0.024, "body"), (0.808, -0.03, 80, 6, 0.115, 0.0235, "body"), (0.858, -0.035, 100, 6, 0.1, 0.021, "head"))):      # the breast: its points root in the coat's own colour and only their ends part
        for i in range(count):
            a = -a1 + 2 * a1 * (i + 0.5 * (r % 2) * 0.8) / (count - 0.6); p, nr = gl.cast(tree, a, z + 0.01 * math.sin(2.3 * i + r), y0)
            if p is None:
                continue
            d = np.array([0, 0, -1.0]) + nr * nr[2]; d = unit(*d); l = L * (1 + 0.14 * math.sin(1.9 * i + r))
            quill(b, f"breast{n}", [p - d * l * 0.2 - nr * 0.008, p + nr * 0.002, p + d * l * 0.45 + nr * 0.007, p + d * l + nr * 0.004], np.array([0.4, 0.9, 1.0, 0.03]) * h, [(0, NECK_), (0.55, NECK_), (1, ("#9A66C6", "#8C5ABA")[(i + r) % 2])], bone, face=tuple(nr), thick=0.012, n=8, tilt=0, dark=0.86); n += 1
    gl.coat(b, tree, "back", [(0.68, 0.0, 120, 240, 5, 0.12, 0.055), (0.74, -0.02, 115, 245, 5, 0.12, 0.055), (0.8, -0.03, 115, 245, 5, 0.11, 0.05)], lambda a, z, r, i: (BODY, "#6B338C", BODYD)[(i + 2 * r) % 3], "body", flick=0.16)
    for i, (X, Y, x, d, L) in enumerate(((800, 198, 0.0, (0, 1, 0.12), 0.075), (797, 208, 0.022, (0.35, 1, -0.15), 0.075), (797, 208, -0.022, (-0.35, 1, -0.15), 0.075), (791, 222, 0.0, (0, 1, -0.4), 0.08), (789, 236, 0.022, (0.3, 1, -0.7), 0.08), (789, 236, -0.022, (-0.3, 1, -0.7), 0.08), (787, 250, 0.0, (0, 1, -0.9), 0.085), (812, 186, 0.012, (0.15, 1, 0.5), 0.055))):
        b.add(f"shock{i}", lock(HS(X, Y) + (x, 0, 0), d, L, 0.036, 0.02, up=(0, 0.2, 1), flick=0.14), (HEAD_, NECK_, "#6C3C96")[i % 3], "head", fuse=False)
    for i, (X, Y, d) in enumerate(((820, 214, (0.42, 1, -0.05)), (823, 223, (0.42, 1, -0.45)))):
        b.add(f"cheek{i}", lock(HS(X, Y) + (0.045 - 0.006 * i, 0, 0), d, 0.058, 0.03, 0.016, up=(1, 0, 0.3), flick=0.1), ("#9A70CA", NECK_)[i], "head", fuse=False, mirror=True)


def add_head(b):
    H = HS(832, 206); gl.beak(b, H + (0, -0.012, 0.0), lambda t: ramp(t, [(0, "#6A6088"), (0.4, SLATE), (1, SLATED)]), SLATED, size=0.6)
    P = [HS(858, 199) + (0.01, 0, 0), HS(849, 196) + (0.026, 0, 0), HS(838, 196) + (0.041, 0, 0.002), HS(825, 194) + (0.05, 0, 0.007), HS(812, 190) + (0.053, 0, 0.012)]
    V, F = outward(tube(P, [0.006, 0.0105, 0.0125, 0.0095, 0.0015], seg=10, per=4)); b.add("brow", (V, F), None, "head", tint=tone(V, F, (HEAD_, "#A583D2", "#5E3488")), fuse=False, mirror=True)
    S = [(0, "#6B3C96"), (0.3, "#7E49B4"), (0.7, "#9A62D6"), (1, "#B98AF0")]
    for i, (L, h, d0, d1) in enumerate((([(688, 262), (640, 256), (585, 246), (545, 220), (528, 160)], 13, 0.0, 0.07), ([(690, 254), (645, 238), (600, 208), (578, 158), (552, 95)], 14.5, -0.01, 0.0), ([(694, 250), (658, 224), (630, 188), (630, 135), (614, 85)], 14, -0.02, -0.06), ([(700, 246), (672, 220), (657, 192), (661, 168), (675, 148)], 11, -0.03, -0.1))):
        n = len(L); quill(b, f"plume{i}", [cam(X, Y, d0 - 0.06 + (d1 - d0) * j / (n - 1)) for j, (X, Y) in enumerate(L)], np.array([0.42, 0.62, 0.85, 1.0, 0.92, 0.6, 0.03]) * h * Q, S, "head", thick=0.02, n=20, dark=0.7)


FEATHERS = [((438, 232), (292, 152), 17), ((448, 252), (291, 209), 17), ((458, 272), (306, 257), 16), ((468, 292), (335, 288), 15), ((478, 308), (346, 309), 15), ((490, 322), (373, 344), 15), ((505, 333), (371, 397), 15.5), ((520, 344), (392, 421), 15), ((536, 354), (414, 438), 15),
            ((552, 363), (441, 449), 14.5), ((567, 371), (471, 459), 14), ((581, 377), (501, 466), 13.5), ((595, 382), (531, 473), 13), ((608, 387), (560, 474), 12.5), ((620, 392), (587, 470), 12)]


def add_wings(b):
    face = tuple(WN)
    kw = dict(bone="wing{s}", mirror=True, face=face)
    for i, (p, q, w) in enumerate(FEATHERS):
        o = -0.004 + 0.0014 * (i % 3); quill(b, f"long{i}", [W(*p, o), W((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 4, o), W(*q, o)], w * 0.00112, [(0, QUILLD), (0.5, "#412369"), (0.85, "#53307F"), (1, "#5F3A90")], shape=POINT, n=12, tilt=5, **kw)
    for row, (reach, w, off, st) in enumerate(((0.62, 14.5, 0.009, [(0, "#40215F"), (0.6, "#563086"), (1, "#6A3F9E")]), (0.36, 13, 0.0175, [(0, "#5E2F80"), (0.6, "#74419A"), (1, "#8A55B2")]))):
        for sg in (1, -1):
            for i, (p, q, _) in enumerate(FEATHERS):
                p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); e = p + (q - p) / L * (L * reach if L < 130 else 130 * reach + (L - 130) * 0.4 * reach); o = (off + 0.0012 * (i % 2)) * sg
                quill(b, f"cov{row}{sg > 0}{i}", [W(*p, o), W(*e, o)], w * 0.0011, st, shape=POINT, n=8, tilt=5 * sg, thick=0.012, **kw)
    A = [(655, 402), (606, 384), (556, 368), (519, 332), (490, 280), (462, 246), (424, 214), (388, 200)]
    V, F = outward(tube([W(*p) for p in A], [0.041, 0.037, 0.033, 0.0295, 0.0265, 0.022, 0.015, 0.003], seg=14, per=4)); b.add("arm", (V, F), None, "wing{s}", tint=tone(V, F, (ARM, "#A067BC", "#5A2D78")), fuse=False, mirror=True)
    for i, (X, Y, U, V_) in enumerate(((560, 366, 515, 325), (522, 330, 482, 262), (495, 285, 455, 236), (470, 250, 418, 208), (610, 384, 556, 362))):      # points along its upper edge
        quill(b, f"edge{i}", [W(X, Y), W((X + U) / 2 - 3, (Y + V_) / 2 - 3), W(U, V_ - 8)], [0.012, 0.0165, 0.012, 0.0005], [(0, ARM), (1, "#A46DC4")], "wing{s}", face=face, mirror=True, thick=0.026, n=9)
    for i, (p, q, w) in enumerate((((306, 190), (112, 48), 21), ((302, 236), (92, 134), 21), ((312, 282), (118, 232), 20), ((342, 322), (178, 314), 15), ((376, 356), (252, 384), 15), ((452, 456), (408, 492), 10.5), ((492, 470), (438, 518), 10.5), ((532, 482), (500, 528), 10.5), ((574, 482), (553, 520), 9.5))):
        q = tuple(np.array(p) + (np.array(q) - np.array(p)) * (0.94 if i < 5 else 1.15)); shard_of_light(b, f"light{i}", W, p, q, w * 1.12, "wing{s}", mirror=True)


def add_train(b):
    S = [(0, "#4B2570"), (0.35, TRAIN), (0.75, "#2E1654"), (1, "#472678")]; S2 = [(0, "#5C2F80"), (0.5, "#4A277A"), (1, "#5B338C")]
    T = [([(600, 516), (545, 545), (492, 559), (444, 560)], 9, S2), ([(600, 526), (520, 568), (440, 584), (372, 566)], 11, S2), ([(600, 536), (500, 592), (390, 612), (298, 584)], 13, S2), ([(596, 546), (480, 610), (340, 642), (230, 694)], 16, S), ([(592, 556), (450, 632), (300, 700), (204, 836)], 20, S), ([(592, 562), (440, 652), (300, 750), (244, 868)], 21, S), ([(588, 568), (430, 672), (312, 800), (287, 944)], 22, S),
         ([(588, 574), (430, 690), (332, 830), (346, 930), (392, 978)], 23, S), ([(586, 580), (440, 684), (350, 790), (368, 880), (462, 938), (556, 972)], 24, S), ([(590, 586), (500, 652), (412, 702), (394, 750), (408, 802)], 14, S2), ([(590, 590), (470, 662), (386, 750), (368, 812), (396, 864)], 16, S), ([(586, 590), (430, 692), (366, 790), (398, 872), (488, 893)], 15, S2), ([(596, 588), (562, 620), (522, 648)], 11, S2), ([(592, 590), (532, 632), (468, 668)], 12, S2)]
    for i, (L, h, st) in enumerate(T):
        n = len(L); d = 0.105 + 0.013 * ((i * 5) % 7 - 3); quill(b, f"train{i}", [cam(X, Y, 0.085 + (d - 0.085) * min(j / (n - 1) * 2, 1)) for j, (X, Y) in enumerate(L)], np.array([0.55, 0.8, 0.95, 1.0, 0.92, 0.66, 0.3, 0.02]) * h * Q, st, "tail", n=22, thick=0.018, dark=0.66)
    # the one that carries the eye: down, round and forward under the feet
    MAIN = [(588, 574), (452, 662), (346, 762), (338, 862), (430, 926), (556, 938), (640, 912), (704, 888)]; DEEP = [0.085, 0.1, 0.105, 0.1, 0.078, 0.045, 0.022, 0.008]
    quill(b, "main", [cam(X, Y, d) for (X, Y), d in zip(MAIN, DEEP)], np.array([0.6, 0.85, 1.0, 1.05, 1.05, 0.95, 0.75, 0.5]) * 25 * Q, S, "tail", n=34, thick=0.024, dark=0.66)
    for i, (p, m, q, h) in enumerate((((470, 930), (560, 948), (632, 964), 11), ((400, 905), (470, 948), (470, 962), 11), ((560, 938), (640, 938), (690, 960), 12), ((520, 936), (560, 915), (578, 878), 10), ((575, 934), (612, 905), (622, 856), 11), ((610, 924), (645, 890), (656, 826), 12), ((620, 922), (690, 930), (750, 950), 12))):
        quill(b, f"barb{i}", [cam(X, Y, 0.05 - 0.004 * i) for X, Y in (p, m, q)], np.array([0.5, 1, 0.75, 0.02]) * h * Q, S2 if i % 2 else S, "tail", n=11, thick=0.016, dark=0.7)


# the great plume, its outline and what is drawn in it, about its own middle and larger than drawn
MID, GROW = np.array([768.0, 852.0]), 1.2
LEAFO = [(640, 908), (650, 872), (653, 838), (677, 868), (680, 830), (696, 800), (712, 830), (716, 806), (734, 784), (746, 806), (760, 782), (784, 766), (791, 784), (812, 772), (836, 768), (840, 783), (872, 762), (868, 784), (928, 768), (884, 802), (892, 804), (866, 818), (868, 846), (842, 850), (850, 886), (816, 880), (798, 926), (770, 906), (752, 946), (724, 916), (688, 954), (670, 920)]


def plume_at(u, v, l=0.0):
    X, Y = MID + (np.array([u, v], float) - MID) * GROW; r = np.hypot(u - MID[0], v - MID[1]) * Q; return cam(X, Y, 0.0 + 0.9 * r * r) - AWAY * l


def gaze(b, bone):
    """The eye of light, stacked so that both faces of the plume show it."""
    at = lambda u, v, l: np.array([plume_at(x, y, h) for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u))))])
    def lay(nm, O, thick, colour, glow=GLOW, fine=26.0):
        V, F = cutout(at, O, thick / 2, thick, fine); b.add(nm, (V, F), colour if isinstance(colour, str) else None, bone, tint=None if isinstance(colour, str) else colour(V), fuse=False, glow=glow, surface="skin")
    inv = lambda V: MID + (np.stack([640 - (V @ RIGHT) / Q, 985 - (V[:, 2] - 0.134) / Q], 1) - MID) / GROW
    lay("plume", LEAFO, 0.02, lambda V: ramp(np.linalg.norm((inv(V) - MID) / (110, 78), axis=1), [(0, "#6A3BC2"), (0.5, "#5A2FA6"), (0.9, "#3A1C68"), (1.3, TRAIND)]), glow=None)
    aura = spline([(672, 896, 0), (706, 846, 0), (742, 806, 0), (790, 792, 0), (852, 786, 0), (832, 822, 0), (806, 872, 0), (762, 900, 0), (712, 900, 0)], per=4, closed=True)[:, :2]
    lay("aura", aura, 0.0255, "#C9A4FF"); lid = lambda k: [tuple(np.array((760, 850)) + (np.array(p) - (760, 850)) * k) for p in spline([(690, 884, 0), (714, 846, 0), (748, 816, 0), (788, 806, 0), (836, 796, 0), (822, 828, 0), (796, 868, 0), (758, 888, 0), (720, 890, 0)], per=4, closed=True)[:, :2]]
    lay("lid", lid(0.93), 0.030, "#5B2BC0"); disc = lambda r, c=(758, 848): [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
    lay("iris", disc(31), 0.035, "#C6EEFF"); lay("pupil", disc(20), 0.0395, "#7A49E0"); lay("dark", disc(11), 0.043, "#4B22A6"); lay("glint", disc(7.5, (768, 834)), 0.0465, "#FFFFFF")
    for i, (P, h) in enumerate((([(846, 792), (872, 776), (892, 772)], 4.5), ([(700, 836), (716, 812), (722, 800)], 4), ([(800, 880), (826, 858), (838, 846)], 4), ([(748, 906), (770, 894), (786, 884)], 3.5), ([(820, 846), (846, 828), (856, 812)], 3.5))):
        for g in (1, -1):
            quill(b, f"ray{i}{g}", [plume_at(X, Y, 0.0105 * g) for X, Y in P], np.array([0.2, 1, 0.05]) * h * Q * GROW, [(0, "#C9A4FF"), (1, "#8D5BEA")], bone, n=7, thick=0.007, glow=GLOW, dark=1.0, surface="skin")


def hypnoskye(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0072)
    gl.legs(b, (BODY, "#6B338C", BODYD), SLATE, CLAW, hip=(0.046, 0.022, 0.64), knee=(0.052, 0.045, 0.548), foot=(0.058, 0.004, 0.45), r=0.0145, toes=0.066, thigh=0.048, cuff=7)
    add_coat(b, tree); add_head(b); add_wings(b); add_train(b); gaze(b, "tail")
    def weigh(P, W_, bi):
        h = W_[:, bi["head"]] * (1 - smoothstep(0.78, 0.9, P[:, 2])); W_[:, bi["head"]] -= h; W_[:, bi["body"]] += h; return W_
    k.weigh = weigh; ob = b.build(voxel=0.0072, smooth=4, band=0.006, wband=0.035); ease(ob, {"wing": 0.45, "tail": 0.6})
    almond = [(-1.05, -0.5), (-0.5, 0.16), (0.05, 0.5), (0.6, 0.66), (1.05, 0.62), (0.8, -0.1), (0.3, -0.62), (-0.35, -0.72)]
    look = lambda u, v: ramp(np.hypot(u, v), [(0, "#FFFFFF"), (0.5, "#DDF6FF"), (1, "#9CCBF2")])
    ex.eyes_of(b, tree, HS(843, 206) + (0.037, 0, 0), (0.8, -0.6, 0.08), (0.0335, 0.027), almond, [(None, look, (0.3, 0.45, 0.6))], INK, brow=(0.02, 0.42), line=0.3, rim=1.3, shut="#CFE9FA")
    k.export(out)


if __name__ == "__main__":
    hypnoskye(*args())
