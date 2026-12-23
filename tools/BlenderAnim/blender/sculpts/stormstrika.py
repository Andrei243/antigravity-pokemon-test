# Stormstrika (No. 2523 of our own, grown from Zebstrika) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stormstrika.py -- <the export's Stormstrika.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2523-Stormstrika.jpg) and the side view of its three-view sheet,
# whose own pixels most outlines here are written in: a tall black horse striped with lightning, its stripes alight; a
# mane that has become a storm, thick with torn points down the neck, from which two long bolts fork away behind it; a
# tail that is a bolt too; blue-lit eyes; steel hooves, sparks round each fetlock.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, lathe, loop, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
states = sibling("raitenko").states
loft = sibling("gulpereel").loft
lick = sibling("kirinine").lick
build_worn = sibling("scimitail").build_worn
so = sibling("somnarna")

BLACK, SOFT, SHADE, HOOF, HOOFL, EARIN = "#25262D", "#30323B", "#191A20", "#4C5661", "#8796A4", "#41607C"
BOLT, EDGE, SKY, VIOLET, WHITE = "#E6F8FF", "#A9DAFA", "#C4E2FA", "#A3B4EC", "#FBFFFF"
GLOW = (0.55, 0.8, 1.0)
BLUE, YELLOW = "#4FA8FF", "#FFD23C"

Q = 1.045 / 667                                                         # a pixel of the sheet's side view, in the model
at2 = lambda X, Y: ((np.asarray(X, float) - 695) * Q, (715 - np.asarray(Y, float)) * Q)
z1 = lambda P: [(420 + x / 3, 210 + y / 3) for x, y in P]                 # places read off the sheet enlarged: thrice, and twice
z2 = lambda P: [(440 + x / 2, 40 + y / 2) for x, y in P]
HC, HK = np.array([508.0, 240.0]), 1.13                                   # the head is made larger about its poll
big = lambda P: [tuple(HC + (np.array(p) - HC) * HK) for p in P]


class Limb:
    """A lofted part given by sections (X, Y, half depth, half width) in the sheet's pixels; at(X, Y, lift) puts a place of
    the side view on its skin, wrapped round it, so that marks drawn from the side do not smear where it turns away."""

    def __init__(self, rows):
        R = np.array(rows, float); y, z = at2(R[:, 0], R[:, 1]); self.C = np.stack([y, z], 1); self.h, self.w = R[:, 2] * Q, R[:, 3] * Q
        T = np.gradient(self.C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); self.U = np.stack([-T[:, 1], T[:, 0]], 1)

    def shape(self, seg=26):
        return loft([((0, *c), (1, 0, 0), (0, *u), w, h) for c, u, w, h in zip(self.C, self.U, self.w, self.h)], seg=seg)

    def dense(self):
        n = 120; t = np.linspace(0, len(self.C) - 1, n); f = lambda A: np.stack([np.interp(t, np.arange(len(A)), A[:, i]) for i in range(A.shape[1])], 1)
        return f(self.C), f(self.U), f(self.h[:, None])[:, 0], f(self.w[:, None])[:, 0]

    def rays(self, side=1):
        C, U, h, w = self.dense()
        def ray(X, Y):
            p = np.array(at2(X, Y)); i = int(((C - p) ** 2).sum(1).argmin()); s = float(np.clip((p - C[i]) @ U[i] / h[i], -0.999, 0.999)); c = math.sqrt(1 - s * s)
            c0 = np.array([0, *(C[i] + (p - C[i]) - U[i] * ((p - C[i]) @ U[i]))]); e = np.array([side * w[i] * c, *(U[i] * h[i] * s)]); L = np.linalg.norm(e)
            return c0 + e * (1 + 0.16 / L), -e / L
        return ray


TRUNK = Limb([(826, 424, 34, 34), (806, 420, 56, 58), (762, 421, 67, 68), (710, 432, 75, 72), (660, 437, 74, 70), (608, 434, 78, 71), (562, 428, 80, 68), (536, 432, 52, 48)])
NECK = Limb([(572, 392, 70, 58), (562, 356, 60, 46), (550, 318, 49, 36), (533, 283, 42, 30), (516, 254, 37, 28), (504, 236, 26, 24)])
HEAD = Limb([(*p, h * HK, w * HK) for p, h, w in zip(big([(506, 236), (489, 256), (472, 277), (456, 297), (442, 312)]), (25, 34, 28, 21, 20), (22, 28, 24, 18, 18))])


def add_body(b):
    b.add("trunk", TRUNK.shape(), BLACK, "body"); b.add("neck", NECK.shape(), BLACK, "head"); b.add("head", HEAD.shape(20), BLACK, "head")
    j = big([(496, 279)])[0]; y, z = at2(*j); b.add("jaw", ell((0.012, y, z), (0.04, 0.047, 0.046)), BLACK, "head", mirror=True)
    j = big([(441, 324)])[0]; y, z = at2(*j); b.add("lip", ell((0, y, z), (0.027, 0.032, 0.018), rot=(35, 0, 0)), BLACK, "head")
    y, z = at2(812, 428); b.add("croup", ell((0, y, z), (0.083, 0.06, 0.09)), BLACK, "body")
    y, z = at2(556, 455); b.add("breast", ell((0.038, y, z), (0.052, 0.055, 0.075)), BLACK, "body", mirror=True)
    # fore legs: a shoulder deep in the chest, a long forearm, a knee, a fine cannon
    F = [at2(X, Y) for X, Y in ((590, 455), (584, 505), (580, 560), (582, 600), (581, 650), (577, 672))]
    x = [0.052, 0.062, 0.066, 0.067, 0.068, 0.068]
    b.add("shoulder", ell((0.056, F[0][0], F[0][1] + 0.01), (0.056, 0.066, 0.1)), BLACK, "leg{s}", mirror=True)
    b.add("fore", tube([(a, *p) for a, p in zip(x, F)], [0.066, 0.049, 0.036, 0.0325, 0.028, 0.031]), BLACK, "leg{s}", mirror=True)
    b.add("knee", ell((0.067, F[3][0] - 0.004, F[3][1] + 0.018), (0.036, 0.037, 0.042)), BLACK, "leg{s}", mirror=True)
    # hind legs: a great thigh, the hock standing back, the cannon under it
    G = [at2(X, Y) for X, Y in ((790, 440), (786, 495), (808, 545), (829, 578), (822, 630), (812, 668))]
    x = [0.05, 0.066, 0.07, 0.07, 0.07, 0.07]
    b.add("thigh", ell((0.052, G[0][0] - 0.004, G[0][1] - 0.02), (0.064, 0.082, 0.112), rot=(-12, 0, 0)), BLACK, "hind{s}", mirror=True)
    b.add("hind", tube([(a, *p) for a, p in zip(x, G)], [0.075, 0.062, 0.042, 0.036, 0.029, 0.031]), BLACK, "hind{s}", mirror=True)
    for nm, y0, bn in (("fore", at2(573, 0)[0], "leg{s}"), ("hind", at2(808, 0)[0], "hind{s}")):
        V, F_ = lathe((0.068, y0, 0), (0, 0, 1), [(0, 0.0), (0.049, 0.0), (0.05, 0.012), (0.043, 0.04), (0.035, 0.066), (0, 0.068)], seg=22)
        V[:, 1] -= (0.068 - V[:, 2]) * 0.34; n = np.arctan2(V[:, 0] - 0.068, -(V[:, 1] - y0))
        C = ramp(V[:, 2] / 0.066, [(0, "#3D4650"), (0.4, HOOF), (0.9, "#5E6A76"), (1, "#39414B")]); C = np.where((np.abs(n - 0.35) < 0.3)[:, None], srgb(HOOFL), C)
        b.add("hoof" + nm, (V, F_), None, bn, tint=C, fuse=False, mirror=True, surface="metal")
    # ears, on the head (their own joints stand clear of these roots): pointed, their hollows blue-grey and turned out a little
    e = [at2(*p) for p in big([(500, 240), (497, 215), (489, 184)])]
    P = [(0.03, e[0][0], e[0][1] - 0.012), (0.042, e[1][0], e[1][1]), (0.05, e[2][0], e[2][1])]; ax = unit(0.6, -0.8, 0.1)
    V, F_ = blade(P, [0.024, 0.0275, 0.002], ax, 0.45); b.add("ear", outward((V, F_)), BLACK, "head", fuse=False, mirror=True)
    P = [np.array(p) + ax * 0.0095 for p in P]; P[2] = P[1] + (P[2] - P[1]) * 0.72
    V, F_ = blade(P, [0.013, 0.0165, 0.001], ax, 0.3); b.add("earin", outward((V, F_)), EARIN, "head", fuse=False, mirror=True)
    b.paint(lambda P: 0.8 * smoothstep(0.45, 0.56, P[:, 2]), SOFT); b.paint(lambda P: 0.8 * smoothstep(0.36, 0.3, P[:, 2]) * (np.abs(P[:, 0]) < 0.045), SHADE)


STRIPES = dict(
    neck=[[(322, 92), (352, 88), (332, 124), (322, 185), (304, 134)], [(372, 95), (452, 150), (402, 195), (387, 250), (350, 278), (330, 285), (303, 330), (322, 268), (352, 240), (350, 205), (372, 165)],
          [(450, 172), (508, 245), (456, 272), (422, 310), (412, 345), (390, 400), (386, 362), (350, 388), (303, 475), (328, 372), (382, 318), (408, 248)], [(508, 268), (556, 345), (482, 387), (462, 432), (377, 492), (328, 575), (352, 478), (418, 418), (443, 348)]],
    trunk=[[(585, 380), (628, 392), (588, 502), (556, 560), (540, 532), (470, 567), (380, 655), (408, 588), (478, 528), (538, 478)], [(652, 425), (706, 440), (663, 560), (652, 593), (710, 588), (674, 690), (630, 775), (646, 642), (592, 650), (638, 540)],
           [(736, 440), (790, 440), (778, 518), (803, 530), (812, 586), (884, 512), (834, 640), (766, 755), (772, 612), (742, 550)], [(850, 450), (900, 430), (868, 490), (838, 518)],
           [(1036, 420), (1086, 425), (1034, 502), (938, 547), (918, 608), (948, 598), (908, 692), (870, 760), (886, 657), (854, 662), (906, 568), (927, 508), (998, 478)],
           [(520, 595), (522, 660), (566, 772), (560, 822), (532, 780), (480, 684), (422, 704), (370, 772), (396, 688), (478, 638)], [(704, 705), (694, 838), (644, 838), (664, 790)], [(822, 730), (820, 826), (772, 830), (792, 790)], [(412, 515), (374, 592), (330, 655), (318, 720), (314, 655), (346, 578)]],
    rump=[[(1100, 440), (1150, 482), (1114, 556), (1054, 597), (1024, 682), (972, 750), (1006, 660), (1016, 578), (1086, 528)], [(1212, 552), (1232, 612), (1184, 653), (1095, 712), (1121, 648), (1178, 612)],],
    hind=[[(1226, 706), (1218, 766), (1164, 803), (1090, 882), (1126, 788), (1178, 766)], [(1090, 662), (1069, 730), (1080, 760), (1050, 852), (1026, 905), (992, 862), (1028, 815), (1052, 700)],
          [(1210, 890), (1220, 945), (1184, 992), (1120, 1024), (1080, 995), (1128, 955), (1132, 985), (1180, 943)], [(1285, 1130), (1280, 1165), (1235, 1230), (1230, 1185), (1258, 1150)]],
    fore=[[(488, 850), (546, 935), (546, 990), (484, 906), (450, 942), (444, 1008), (434, 930)], [(500, 1130), (520, 1175), (506, 1215), (518, 1290), (490, 1220), (496, 1180), (486, 1150)]],
    head=[[(268, 84), (246, 112), (210, 126), (186, 128), (210, 108), (244, 92)], [(246, 136), (226, 190), (192, 212), (142, 262), (166, 206), (204, 186), (212, 168)], [(196, 196), (150, 212), (114, 240), (142, 200), (190, 180)]])


def add_stripes(b, tree):
    n = 0
    for s in (1, -1):
        side = lambda X, Y, s=s: (np.array([0.35 * s, *at2(X, Y)]) + (0, -0.088, 0), unit(-s * 0.94, 0.34, 0))         # legs: from the side and a little before
        for part, ray, bone in (("neck", NECK.rays(s), "head"), ("trunk", TRUNK.rays(s), "body"), ("rump", TRUNK.rays(s), "body"), ("head", HEAD.rays(s), "head"), ("fore", side, "leg"), ("hind", side, "hind")):
            f = caster(tree, ray)
            for O in STRIPES[part]:
                O = z1(O); O = big(O) if part == "head" else O
                P, F = cutout(f, O, 0.0045, 0.012, 9.0)
                C = ramp(np.abs(P[:, 0]) * 0 + P[:, 2], [(0.0, EDGE), (0.36, EDGE), (0.5, BOLT), (1.0, WHITE)])
                b.add(f"stripe{n}", (P, F), None, bone + ("R" if s > 0 else "L") if part in ("fore", "hind") else bone, tint=C, fuse=False, glow=GLOW, surface="skin"); n += 1
        # the haunch from behind, between the flank's stripes and the tail
        f = caster(tree, lambda x, z, s=s: (np.array([x * s * 0.001 + 0.12 * s, 0.5, z * 0.001 + 0.02]), unit(-0.42 * s, -1, -0.06)))
        for O in ([(12, 512), (44, 497), (88, 462), (92, 438), (50, 472), (16, 488)], [(6, 452), (40, 440), (84, 398), (88, 374), (46, 412), (12, 428)], [(14, 392), (44, 374), (78, 334), (78, 314), (44, 348), (20, 368)], [(22, 300), (52, 282), (66, 256), (44, 266), (24, 282)]):
            P, F = cutout(f, O, 0.0045, 0.012, 18.0)
            b.add(f"stripe{n}", (P, F), None, "hind" + ("R" if s > 0 else "L"), tint=ramp(P[:, 2], [(0.0, EDGE), (0.36, EDGE), (0.5, BOLT), (1.0, WHITE)]), fuse=False, glow=GLOW, surface="skin"); n += 1
    # the blaze, down from the forelock between the eyes
    f = caster(tree, lambda x, Y: (np.array([x, *at2(*(HC + (np.array([470.0, Y]) - HC) * HK))]) + np.array([0, -0.2, 0.12]), unit(0, 0.86, -0.51)))
    b.add("blaze", cutout(f, [(-0.02, 238), (0.02, 238), (0.026, 252), (0.012, 266), (0.004, 290), (-0.008, 270), (-0.022, 256)], 0.0045, 0.012, 9.0), WHITE, "head", fuse=False, glow=GLOW)


CREST = np.array([(190, 494), (226, 500), (236, 530), (249, 552), (269, 572), (298, 590), (328, 604), (343, 618), (362, 655)], float)
CROWN = z2([(45, 425), (42, 370), (55, 280), (74, 325), (92, 246), (118, 205), (114, 258), (138, 240), (146, 210), (176, 178), (230, 142), (197, 198), (170, 225), (240, 220), (262, 198), (330, 178), (353, 135), (347, 183), (354, 198), (322, 212), (290, 234), (345, 232), (400, 255), (425, 300), (400, 330), (355, 350), (436, 362), (386, 386), (465, 392), (392, 418), (488, 414), (396, 450), (500, 493), (402, 488), (370, 532), (425, 525), (447, 555), (503, 534), (449, 584), (408, 555), (420, 572), (392, 590), (428, 598), (396, 612), (432, 645), (380, 660), (330, 640), (300, 590), (270, 530), (235, 480), (190, 430), (130, 410), (90, 420)])
LONG = z2([(260, 232), (330, 228), (390, 250), (445, 266), (505, 300), (596, 348), (648, 308), (655, 283), (700, 248), (752, 182), (738, 233), (748, 246), (782, 230), (820, 233), (870, 200), (868, 176), (960, 116), (1090, 62), (984, 142), (897, 210), (918, 216), (872, 243), (842, 274), (822, 312), (822, 268), (742, 284), (694, 304), (668, 350), (688, 360), (663, 380), (690, 396), (622, 424), (582, 458), (560, 482), (538, 424), (488, 370), (438, 336), (390, 340), (330, 345), (270, 320)])
HIGH = z2([(330, 250), (392, 252), (430, 230), (478, 198), (494, 157), (548, 122), (606, 80), (600, 118), (614, 113), (638, 77), (700, 44), (838, 8), (764, 63), (668, 102), (716, 104), (642, 139), (594, 159), (588, 204), (574, 244), (520, 252), (482, 290), (430, 300), (350, 300)])
TAIL = z2([(690, 640), (765, 626), (778, 606), (774, 630), (825, 612), (882, 630), (842, 640), (898, 690), (948, 828), (897, 768), (932, 892), (890, 850), (890, 905), (920, 924), (936, 955), (950, 940), (974, 876), (1006, 862), (976, 914), (1006, 900), (1018, 826), (974, 794), (1000, 775), (1032, 712), (1026, 770), (1044, 812), (1036, 862), (1056, 864), (1068, 840), (1070, 790), (1036, 750), (1060, 713), (1155, 624), (1088, 740), (1116, 748), (1088, 772), (1098, 826), (1082, 878), (1027, 908), (1007, 984), (952, 1018), (932, 1100), (904, 1022), (870, 962), (866, 1062), (833, 936), (822, 878), (842, 822), (846, 718), (798, 680), (720, 690)])


def storm(turn, crest, thick):
    """The plane a bolt lies in: it leaves the crest and swings out toward +X by turn degrees; thick, half its thickness, is
    a function of how far it has gone (in the model's measure)."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); N = np.array([c, -s, 0])
    def f(X, Y, l):
        X, Y = np.asarray(X, float), np.asarray(Y, float); X0 = crest(Y); d = (X - X0) * Q; g = np.maximum(d, 0); y0, z = at2(X0, Y)
        return np.stack([g * s, y0 + np.minimum(d, 0) + g * c, z], -1) + N * (np.asarray(l) * thick(g))[:, None]
    return f


def add_mane(b):
    crest = lambda Y: np.interp(Y, CREST[:, 0], CREST[:, 1]); th = lambda g: np.interp(g, [0, 0.08, 0.2, 0.75], [0.034, 0.026, 0.0145, 0.0055])
    f = storm(28, crest, th); sky = lambda P: ramp((P[:, 2] - 0.56) / 0.4 + 0.5 * np.clip(-(P[:, 1] + 0.05), -0.4, 0.3), [(0, VIOLET), (0.3, "#B4C6F2"), (0.62, SKY), (1, "#D6EEFC")])
    def plate(name, O, f, lift, tone, bone, fine=16.0):
        P, F = cutout(f, O, lift, lift * 2, fine); b.add(name, (P, F), None, bone, tint=tone(P) if callable(tone) else np.tile(srgb(tone), (len(P), 1)), fuse=False, glow=GLOW, surface="skin")
    plate("crown", CROWN, f, 1.0, sky, "head"); plate("long", LONG, f, 1.25, sky, "head"); plate("high", HIGH, f, 1.1, sky, "head")
    vein = lambda name, L, w, lift, f=f, bone="head": plate(name, z2(so.stroke(L, w)), f, lift, WHITE, bone, 9.0)
    vein("vein0", [(192, 296), (230, 268), (320, 258), (410, 288)], 26, 1.42); vein("vein1", [(380, 278), (455, 292), (520, 345), (570, 392), (640, 370)], 24, 1.5); vein("vein2", [(620, 385), (655, 322), (705, 272), (830, 250), (890, 196), (985, 120)], 15, 1.6)
    vein("vein3", [(420, 268), (530, 236), (566, 205), (572, 150), (628, 112), (690, 70), (780, 32)], 15, 1.45)
    for i, L in enumerate(([(215, 400), (290, 385), (320, 372), (400, 380)], [(262, 445), (330, 455), (350, 440), (420, 455)], [(300, 505), (350, 500), (380, 480), (440, 482)], [(330, 560), (362, 548), (400, 552)], [(180, 300), (230, 250), (310, 215)])):
        vein(f"spark{i}", L, 13, 1.25)
    # it is no board: torn locks stand off it to both sides, down the neck and over the poll
    for i, (X, Y, L, up) in enumerate(((505, 214, 0.12, 0.9), (525, 226, 0.12, 0.62), (548, 240, 0.12, 0.45), (568, 262, 0.115, 0.3), (585, 290, 0.105, 0.2), (600, 320, 0.09, 0.12), (616, 344, 0.075, 0.1))):
        for s in (1, -1):
            y, z = at2(X, Y); p = np.array([0.012 * s, y, z - 0.012]); d = unit((0.36 if i else 0.08) * s, 1 - 0.75 * up, up); e = unit((0.62 if i else 0.1) * s, 0.9 - 0.4 * up, up * 0.6 + 0.12); l = L * (1.0 if (i + (s > 0)) % 2 else 0.78)
            b.add(f"lock{i}{s}", lick([p, p + d * l * 0.4, p + d * l * 0.62 + e * l * 0.16, p + d * l * 0.7 + e * l * 0.42], [0.02, 0.0205, 0.012, 0.001], (s, 0, 0.3), 0.6), (SKY, "#B9CDF4")[i % 2], "head", fuse=False, glow=GLOW, surface="skin")
    y, z = at2(481, 222)
    for i, (x, dy, l) in enumerate(((0.0, -0.022, 0.1), (0.02, -0.006, 0.075), (-0.02, -0.006, 0.08))):                       # the forelock
        p = np.array([x, y - 0.008, z]); b.add(f"forelock{i}", lick([p + (0, 0.03, 0.02), p + (x * 0.2, dy, 0.012), p + (x * 0.5, dy * 1.8 - 0.012, -l * 0.42), p + (x * 0.2, dy * 2.1 - 0.026, -l * 0.85)], [0.018, 0.018, 0.012, 0.001], (0, 1, 0.4), 0.5), "#DDF2FD", "head", fuse=False, glow=GLOW, surface="skin")
    g = storm(38, lambda Y: np.full(np.shape(Y), 803.0), lambda q: np.interp(q, [0, 0.1, 0.3], [0.024, 0.016, 0.006]))
    low = lambda P: ramp((P[:, 2] - 0.2) / 0.36, [(0, "#A9B9EE"), (0.5, "#BCD2F5"), (1, SKY)])
    plate("tail", TAIL, g, 1.0, low, "tail"); vein("tailvein0", [(740, 655), (815, 645), (860, 710), (862, 800), (880, 850), (880, 905)], 17, 1.4, g, "tail"); vein("tailvein1", [(880, 900), (928, 1010), (975, 950), (1030, 880), (1080, 845), (1082, 780), (1065, 742), (1110, 680)], 14, 1.6, g, "tail")


def add_sparks(b):
    """Sparks close round each fetlock: three short jagged arcs that never close into a band, two small bolts standing off."""
    for nm, X, bn in (("fore", 579, "leg"), ("hind", 815, "hind")):
        y = at2(X, 0)[0]
        for s, sd in ((1, "R"), (-1, "L")):
            c = np.array([0.068 * s, y, 0.092])
            for j, (t0, t1, h, col) in enumerate(((-2.3, -0.7, 0.012, BLUE), (0.2, 1.7, -0.004, BLUE), (-1.0, 0.2, 0.032, YELLOW))):       # short jagged arcs, each open at both ends
                P = [c + (0.048 * math.cos(t) * s, 0.048 * math.sin(t), h + (0.0, 0.013, -0.006, 0.014, 0.002)[i]) for i, t in enumerate(np.linspace(t0, t1, 5))]
                b.add(f"arc{nm}{sd}{j}", outward(tube(P, [0.001, 0.0042, 0.0048, 0.0042, 0.001], seg=6, per=1)), col, bn + sd, fuse=False, glow=col, surface="skin")
            for j, (a, L, col) in enumerate(((-0.35, 0.07, BLUE), (2.6, 0.055, BLUE))):
                o = np.array([math.cos(a), math.sin(a), 0]) * (s, 1, 1); p = c + o * 0.054; u = np.array([0, 0, 1.0]); q = np.array([-o[1], o[0], 0])
                b.add(f"spit{nm}{sd}{j}", outward(tube([p, p + u * L * 0.35 + o * 0.022, p + u * L * 0.45 + o * 0.006 + q * 0.008, p + u * L + o * 0.024], [0.006, 0.007, 0.006, 0.001], seg=6, per=1)), col, bn + sd, fuse=False, glow=col, surface="skin")


def stormstrika(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0084)
    add_stripes(b, tree); add_mane(b); add_sparks(b)
    # nostrils and the line of the mouth
    n = np.array(big([(440, 306)])[0]); f = caster(tree, HEAD.rays(1)); g = caster(tree, HEAD.rays(-1)); m = big(z1([(48, 345), (75, 345), (100, 325)]))
    for i, h in enumerate((f, g)):
        b.add(f"nostril{i}", cutout(h, [(n[0] + x, n[1] + y) for x, y in so.oval(5.5, 4.0, n=14)], 0.0015, 0.008, 4.0), "#0B0B0E", "head", fuse=False, surface="skin")
        b.add(f"mouth{i}", cutout(h, so.stroke(m, 3.4), 0.0015, 0.008, 4.0), "#0B0B0E", "head", fuse=False, surface="skin")
    build_worn(b, ("stripe", "blaze", "nostril", "mouth"), voxel=0.0084, smooth=5, band=0.01, wband=0.05)
    p = np.array(big([(477, 262)])[0]); E = [so.Face(tree, *[np.array(q) for q in ((0.045, *at2(*p)), (0.86, -0.46, 0.22))], s, up=(0, 0.35, 1)) for s in (1, -1)]
    a, h = 0.034, 0.0225
    almond = lambda g: so.clip([(x, y + 0.12 * x) for x, y in so.oval(a * g, h * g, p=1.7)], 0.52 * h * g, 0.42)
    lit = lambda u, v: ramp(np.hypot((u - 0.1 * a) / a, v / h), [(0, "#FFFFFF"), (0.35, "#C9F4FF"), (0.75, "#58C2FF"), (1, "#3AA0F0")])
    def lay(state):
        for f, sd in zip(E, "RL"):
            so.eye(b, f, "eye" + sd, state, [(almond(1.24), "#0E1016", None, 0.006), (almond(1.0), lit, GLOW, 0.0085)], (a, h), "#4DB4FF" if state != "Fierce" else "#0E1016", brow=(0.12, 0.62), line=0.42, fine=0.012)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    stormstrika(*args())
