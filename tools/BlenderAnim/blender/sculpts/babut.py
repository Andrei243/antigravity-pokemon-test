# Babut, the Pebble Face Pokémon (Carpathia No. 10080), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/babut.py -- <the export's Babut.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10080-Babut.jpg) and its brief (CP-dex-2-mountains, "80. Babut: a
# pebble"): a lopsided boulder the wind has worn a sleepy old face into. It is wider at its foot than at its crown and flat
# behind; planes are worn into its sides, with an edge where two of them meet. The front bulges into a heavy brow over two deep
# hollows, each with a worn rim, a dark wall and a paler floor; a bump of a nose stands between them; the mouth is one long
# crease between two thin lips, a cheek at its end. Lichen has taken hold in crusts that stand a little proud, yellow with
# orange buttons, thickest over the shoulder to the picture's right and on round the back. Two small feet, half hidden.
#
# Measured on the picture (of its height of 637 pixels, feet and all): breadth 1.02, the crown at a tenth down 0.60, the foot at
# nine tenths 0.78; the right hollow 0.14 by 0.12, its worn rim 0.25 by 0.21; the mouth 0.57 long; a foot 0.13 broad.
#
# The whole stone is one skin: a point is a way out from its middle, put where the picture's outline, the worn planes and the
# face have it (Stone.at), and its colours are cut into it along the picture's own lines (Cut, from coloanel.py), so that
# nothing is laid on it. Everything is the body's bone, and the feet the legs'.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, _ico, srgb, smoothstep, unit, EYE_STATES, sibling, args

c_ = sibling("coloanel")
View, Cut, Laid, outside, stroke, curve = c_.View, c_.Cut, c_.Laid, c_.outside, c_.stroke, c_.curve

U = 0.355 / 642
MX, MY = 515.0, 522.0                                                                  # the stone's middle on the picture
AT, BACK = View(MX, 834, U), View(MX, 834, U, back=True)
Z = lambda *L: [(180 + x / 2, 190 + y / 2) for x, y in L]                              # read off the picture enlarged twice from (180, 190)

# ==== the colours, sampled on the picture ============================================================================================
BASE, SHADE, DEEP, PALE = "#A5A59B", "#858377", "#6C6A5F", "#CBCAC4"
RIM, HOLLOW, FLOOR, INK = "#7E7B6F", "#504E46", "#928F84", "#26241F"
LICHEN, CRUST, BUTTON = "#F0C211", "#54430F", "#E98212"

# ==== the outline and the planes =====================================================================================================
OUTLINE = [(490, 206), (560, 212), (630, 230), (680, 254), (717, 290), (740, 324), (762, 357), (787, 384), (804, 412), (817, 462), (829, 520), (839, 572), (841, 604), (836, 640), (819, 682), (791, 712), (760, 744), (720, 775), (680, 793), (600, 811), (500, 815),
           (400, 798), (320, 770), (270, 742), (240, 706), (215, 662), (194, 622), (192, 590), (200, 548), (212, 508), (228, 474), (232, 440), (235, 405), (243, 377), (265, 349), (300, 310), (330, 270), (370, 243), (420, 222), (455, 210)]
NEAR, FAR = 288.0, 214.0                                                               # how far it stands to the camera and away from it
# (which, the way it looks: right, up, near; how far from the middle; how soft its edge)
PLANES = [("side", (0.82, 0.08, 0.57), 266, 6), ("shoulder", (0.50, 0.64, 0.58), 270, 7), ("haunch", (0.52, -0.60, 0.60), 262, 7), ("belly", (-0.12, -0.84, 0.53), 270, 8), ("mask", (-0.36, -0.02, 0.93), 268, 16), ("brow", (-0.12, 0.70, 0.70), 276, 12), ("temple", (-0.88, 0.20, 0.42), 292, 8),
          ("back", (0.04, 0.10, -0.99), 186, 6), ("backR", (-0.70, 0.12, -0.70), 214, 6), ("backL", (0.70, 0.30, -0.65), 214, 6), ("nape", (-0.10, 0.76, -0.64), 236, 6), ("rump", (0.32, -0.62, -0.72), 236, 6), ("heel", (-0.44, -0.58, -0.68), 238, 6), ("flank", (0.96, -0.24, -0.16), 296, 6), ("sole", (0.02, -0.98, -0.17), 279, 10)]
WAY = {n: unit(*w) for n, w, _, _ in PLANES}
LOOK = unit(-0.36, -0.02, 0.93)                                                        # the way its face looks, from the camera's

# ==== the face, on the picture =======================================================================================================
SOCKET = {1: curve(Z((512, 530), (520, 495), (545, 478), (600, 474), (670, 486), (730, 508), (775, 540), (800, 580), (832, 632), (826, 668), (795, 694), (745, 712), (690, 706), (635, 690), (590, 655), (548, 610), (522, 570)), closed=True),
          -1: curve(Z((122, 510), (150, 462), (195, 440), (245, 435), (292, 446), (308, 482), (302, 535), (282, 590), (245, 632), (200, 655), (150, 652), (115, 625), (108, 580)), closed=True)}
HOLE = {1: curve(Z((563, 520), (572, 492), (595, 480), (640, 488), (695, 503), (722, 528), (738, 565), (735, 600), (714, 625), (680, 630), (640, 625), (602, 606), (576, 578)), closed=True),
        -1: curve(Z((168, 530), (178, 500), (205, 480), (262, 458), (290, 470), (300, 508), (292, 550), (268, 583), (238, 594), (202, 585), (178, 562)), closed=True)}
GROUND = {1: curve(Z((555, 590), (570, 566), (608, 550), (655, 546), (700, 558), (728, 582), (742, 612), (735, 645), (640, 650), (565, 625)), closed=True), -1: curve(Z((160, 572), (182, 548), (222, 528), (272, 518), (305, 520), (305, 560), (270, 605), (200, 605)), closed=True)}
EYE = {1: ((505.0, 468.0), 42.0, 31.0, 21.0), -1: ((297.0, 453.0), 31.0, 30.0, -14.0)}     # middle, half breadth, half height, how far it leans
MOUTH = curve(Z((86, 760), (108, 750), (128, 753), (155, 763), (240, 761), (285, 766), (345, 778), (440, 782), (520, 787), (620, 806), (700, 814), (772, 817), (785, 809), (800, 816), (818, 829)))
o_, h_ = {s: outside(SOCKET[s]) for s in (1, -1)}, {s: outside(HOLE[s]) for s in (1, -1)}
mouth_, bag_, under_ = stroke(MOUTH, 0), stroke(curve(Z((520, 655), (590, 712), (680, 738), (770, 728), (838, 690))), 0), stroke(curve(Z((255, 846), (340, 866), (450, 884), (560, 884))), 0)
bagL_ = stroke(curve(Z((90, 640), (150, 678), (215, 676), (270, 640))), 0)
crease_ = stroke(curve(Z((780, 758), (845, 770), (885, 805), (892, 840))), 0)

bump = lambda q, c, r, turn=0.0: (lambda x, y, t: np.exp(-((x * math.cos(t) + y * math.sin(t)) / r[0]) ** 2 - ((y * math.cos(t) - x * math.sin(t)) / r[1]) ** 2))(q[:, 0] - c[0], q[:, 1] - c[1], math.radians(turn))
ridge = lambda d, w: np.exp(-(d / w) ** 2)


class Stone:
    """The stone's skin: a way out from its middle (right, up, near) put in its place, all in the picture's pixels."""

    def __init__(self):
        q = np.array(curve(OUTLINE, 10, True)) - (MX, MY); a = np.arctan2(-q[:, 1], q[:, 0]); r = np.hypot(*q.T); i = np.argsort(a); self.a, self.r = np.concatenate([a[i] - 2 * math.pi, a[i], a[i] + 2 * math.pi]), np.tile(r[i], 3)

    def worn(self, A):
        """The boulder with its planes worn, and how far each point lay over each plane."""
        A = A / np.linalg.norm(A, axis=1, keepdims=True); f = np.hypot(A[:, 0], A[:, 1]); z = np.abs(A[:, 2]); n = np.where(A[:, 2] > 0, 2.3, 2.5); k = (f ** n + z ** n) ** (-1 / n); R = np.interp(np.arctan2(A[:, 1], A[:, 0]), self.a, self.r)
        u = A[:, :2] / np.maximum(f, 1e-9)[:, None]; P = np.concatenate([u * (R * f * k)[:, None], (np.where(A[:, 2] > 0, NEAR, FAR) * np.sign(A[:, 2]) * z * k)[:, None]], 1)
        P[:, 2] += 7 * np.sin(P[:, 0] / 61 + 0.4) * np.cos(P[:, 1] / 74) * (1 - f ** 4); E = {}
        for name, _, d, s in PLANES:
            e = P @ WAY[name] - d; E[name] = e; P = P - (s * np.logaddexp(0, e / s))[:, None] * WAY[name]
        return P, E

    @staticmethod
    def pixel(P):
        return np.stack([P[:, 0] + MX, MY - P[:, 1]], 1)

    def face(self, P, hole=1.0):
        """What the wind has done to the front: how far it is pushed out along the face's own look."""
        q = self.pixel(P); d = np.zeros(len(q)); near = smoothstep(-20, 60, P[:, 2])
        d += 27 * bump(q, (500, 398), (80, 27), 6) + 23 * bump(q, (296, 392), (46, 24), -8) - 6 * bump(q, (392, 378), (24, 30)) - 7 * bump(q, (440, 340), (190, 16))      # the brow: two loaves of it, and a dip over each
        d += 13 * bump(q, (386, 480), (36, 62)) + 7 * bump(q, (384, 532), (62, 26))                                                                                   # the nose
        for s in (1, -1):
            a, b = o_[s](q), h_[s](q); d -= 17 * smoothstep(2, -20, a); d -= hole * 40 * smoothstep(2.5, -8, b); d += 3.5 * ridge(b - 8, 5) * smoothstep(-2, 6, b)
        d += 9 * ridge(bag_(q), 11) + 6 * ridge(bagL_(q), 9)
        m = mouth_(q); y = np.interp(q[:, 0], MOUTH[:, 0], MOUTH[:, 1]); in_ = smoothstep(214, 246, q[:, 0]) * smoothstep(604, 560, q[:, 0])
        d += in_ * (11 * ridge(q[:, 1] - y + 17, 13) + 12 * ridge(q[:, 1] - y - 17, 12)) - 13 * ridge(m, 6.5) - 6 * ridge(under_(q), 13)                                # two lips with the crease between them
        d += 12 * bump(q, (612, 603), (24, 30)) + 7 * bump(q, (212, 566), (14, 24)) - 5 * ridge(crease_(q), 9)                                                         # the cheeks
        for L, w, deep in CRACKS: d -= deep * ridge(stroke(L, 0)(q), w)
        return d * near

    def lump(self, P):
        """How far the crusts lift a point: a lip at the edge, a button's round swell on top."""
        s, b, p = CROP(P, True); return np.maximum(5.0 * smoothstep(2.0, -6.0, p), 2.8 * smoothstep(2.0, -5.0, s)) + 2.4 * smoothstep(1.0, -6.0, b)

    def at(self, A, hole=1.0, lift=0.0):
        P, _ = self.worn(A); n = P / np.array([325.0, 305.0, 250.0]) ** 2; n = n / np.linalg.norm(n, axis=1, keepdims=True); G = P + LOOK * self.face(P, hole)[:, None] + n * (self.lump(P) + lift)[:, None]
        V = AT(G[:, 0] + MX, MY - G[:, 1], G[:, 2]); V[:, 2] = np.maximum(V[:, 2], 9 * U); return V


    def ways(self, place, A, e):
        """The way out of a form at each point, asked of the form a little to each side of it, so that no sliver of the skin tells it."""
        A = A / np.linalg.norm(A, axis=1, keepdims=True); r = np.where(np.abs(A[:, 1:2]) < 0.9, (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)); a = np.cross(A, r); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(A, a)
        n = np.cross(place(A + a * e) - place(A - a * e), place(A + b * e) - place(A - b * e)); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15); return n * np.where((n * (place(A) - AT(MX, MY))).sum(1) < 0, -1, 1)[:, None]

    def calm(self, P):
        """Where a line is drawn the skin is lit as the stone round it is: 1 on the line, nought a little off it."""
        q = self.pixel(P); d = np.min([mouth_(q) - 3, np.abs(h_[1](q)) + 3, np.abs(h_[-1](q)) + 3, crease_(q) + 1, under_(q) + 1] + [stroke(L, 0)(q) for L, _, _ in CRACKS], 0); return smoothstep(13, 6, d) * smoothstep(-20, 10, P[:, 2])


# ==== its cracks, its lichen =========================================================================================================
CRACKS = [(curve(Z((1005, 252), (948, 312), (925, 370), (906, 432))), 5, 4), (curve(Z((895, 482), (905, 530), (938, 598))), 5, 4), (curve(Z((1168, 362), (1180, 410), (1196, 470))), 5, 4), (curve(Z((1192, 520), (1182, 600), (1160, 672), (1116, 732), (1086, 862))), 6, 5),
          (curve(Z((1165, 992), (1080, 1024), (995, 1048), (930, 1120), (875, 1160))), 6, 5), (curve(Z((95, 960), (130, 1002), (175, 1032))), 5, 3)]
PATCH = [Z((775, 105), (802, 93), (842, 97), (866, 116), (905, 121), (890, 88), (940, 80), (1000, 95), (1080, 160), (1130, 235), (1112, 254), (1086, 262), (1060, 268), (1036, 250), (1028, 222), (1006, 221), (986, 232), (962, 232), (960, 265), (940, 292), (916, 297), (913, 335), (898, 346), (881, 335), (879, 315), (858, 308), (836, 295), (815, 300), (797, 284), (801, 262), (830, 262), (838, 248), (818, 235), (822, 215), (855, 212), (862, 195), (850, 178), (825, 180), (808, 165), (780, 150), (767, 130)),
         Z((298, 156), (300, 110), (370, 70), (460, 35), (512, 52), (502, 92), (492, 118), (470, 134), (440, 150), (416, 140), (395, 136), (380, 152), (366, 172), (340, 179), (328, 162)), Z((365, 236), (384, 214), (400, 196), (434, 186), (453, 200), (456, 213), (470, 207), (489, 205), (493, 219), (480, 229), (460, 229), (440, 246), (415, 268), (395, 272), (380, 259)),
         Z((38, 768), (58, 784), (63, 812), (61, 829), (86, 827), (99, 845), (90, 860), (70, 860), (76, 885), (73, 905), (91, 935), (93, 966), (78, 968), (40, 950), (5, 880), (5, 800), (20, 770)), Z((725, 1020), (745, 1009), (775, 1013), (806, 1010), (846, 991), (862, 1005), (886, 1020), (880, 1041), (850, 1056), (830, 1080), (802, 1101), (780, 1116), (745, 1116), (714, 1105), (724, 1084), (746, 1070), (735, 1054)),
         Z((1193, 660), (1199, 635), (1218, 629), (1233, 650), (1231, 675), (1256, 690), (1280, 705), (1275, 740), (1280, 772), (1263, 801), (1240, 811), (1227, 790), (1232, 765), (1204, 741), (1212, 715), (1194, 690)), Z((1010, 312), (1030, 290), (1060, 289), (1083, 315), (1085, 346), (1072, 362), (1054, 345), (1035, 335), (1012, 333))]
SPOT = Z((290, 262), (712, 127), (855, 396), (985, 382), (1122, 587), (1253, 630), (716, 976), (892, 962), (936, 1003), (563, 70), (1186, 918)); SPOT_R = [(9, 7), (9, 7), (10, 11), (8, 8), (10, 15), (7, 9), (10, 8), (9, 8), (11, 9), (8, 6), (7, 7)]
DOTS = Z((748, 205), (667, 222), (155, 926), (1168, 760), (1199, 824), (1047, 454), (189, 998), (1286, 830)); DOTS_R = [(14, 10), (8, 7), (8, 10), (10, 12), (8, 11), (10, 12), (9, 8), (7, 9)]
KNOB = Z((888, 243), (915, 176), (990, 158), (813, 125), (944, 203), (385, 106), (453, 108), (777, 1073), (1226, 690), (1250, 762), (1050, 313)); KNOB_R = [(14, 14), (13, 11), (12, 11), (7, 6), (6, 5), (11, 7), (9, 7), (8, 7), (6, 7), (6, 6), (5, 5)]


def moved(L, middle, to, k=1.0, turn=0.0, flip=False):
    """A shape of the front used again behind: about its middle, turned, grown and set down elsewhere (the back camera's pixels)."""
    q = (np.array(L, float) - middle) * ((-k, k) if flip else (k, k)); t = math.radians(turn); return np.stack([q[:, 0] * math.cos(t) - q[:, 1] * math.sin(t), q[:, 0] * math.sin(t) + q[:, 1] * math.cos(t)], 1) + to


def oval(c, r, n=14, turn=0.0):
    t = np.arange(n) * 2 * math.pi / n; w = 1 + 0.10 * np.sin(3 * t + c[0]) + 0.07 * np.sin(2 * t + c[1]); a = math.radians(turn); x, y = np.cos(t) * r[0] * w, np.sin(t) * r[1] * w; return np.stack([c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)], 1)


BPATCH = [moved(PATCH[0][:4] + PATCH[0][6:], (650, 285), (392, 330), 1.22, -12, True), moved(PATCH[4], (580, 717), (640, 640), 1.35, 24), moved(PATCH[2], (394, 305), (470, 690), 1.35, -20, True), moved(PATCH[5], (798, 550), (712, 452), 1.15, 30), moved(PATCH[6], (703, 353), (560, 300), 1.3, 40), oval((440, 258), (19, 16))]
BSPOT = [((480, 408), (11, 9)), ((330, 470), (9, 10)), ((566, 560), (10, 9)), ((420, 612), (9, 8)), ((600, 380), (9, 8)), ((720, 590), (8, 9)), ((300, 600), (10, 12))]; BDOTS = [((520, 455), (12, 10)), ((360, 520), (9, 11)), ((650, 520), (9, 8)), ((560, 700), (9, 8)), ((640, 300), (8, 7))]
BKNOB = [((372, 332), (15, 14)), ((457, 286), (11, 10)), ((336, 288), (11, 11)), ((436, 356), (9, 8)), ((636, 640), (11, 10)), ((466, 694), (9, 8)), ((708, 452), (8, 8))]


def crops():
    """How far a point lies outside the nearest crust, and the nearest orange button: the front's on the picture's pixels, the
    back's on the other camera's. A crust at the outline goes on round it and ends in a ragged edge of its own."""
    f = [outside(curve(L, 3, True)) for L in PATCH]; sf, sb = [outside(oval(c, r)) for c, r in zip(SPOT, SPOT_R)], [outside(oval(c, r)) for c, r in BSPOT]; o = [outside(oval(c, r)) for c, r in zip(DOTS, DOTS_R)]; n = [outside(oval(c, r)) for c, r in zip(KNOB, KNOB_R)]
    bf = [outside(curve(L, 3, True)) for L in BPATCH]; bo = [outside(oval(c, r)) for c, r in BDOTS]; bn = [outside(oval(c, r)) for c, r in BKNOB]
    def crop(P, apart=False):
        g = smoothstep(4, -24, P[:, 2]) * 13; q = np.stack([P[:, 0] + MX + 0.3 * g * np.sin(P[:, 2] / 10), MY - P[:, 1] + g * np.sin(P[:, 2] / 7.3 + 1)], 1); w = np.stack([MX - P[:, 0], MY - P[:, 1]], 1); rag = 11 * np.sin(P[:, 1] / 13) + 6 * np.sin(P[:, 0] / 7 + 1); front, back = -(P[:, 2] + 62 + rag), P[:, 2] + 8 + rag
        near = lambda L, x, side: np.maximum(np.min([g(x) for g in L], 0), side)
        fore, aft = 12 - P[:, 2], P[:, 2] + 12; dots = np.minimum(near(o, q, fore), near(bo, w, aft)); spots = np.minimum(near(sf, q, fore), near(sb, w, aft))                       # what is small does not go round the outline
        patch = np.minimum(near(f, q, front), near(bf, w, back)); a, b = np.minimum(patch, np.minimum(dots, spots)), np.minimum(dots + 0.2, np.minimum(near(n, q, fore), near(bn, w, aft))); return (a, b, patch) if apart else (a, b)
    return crop


CROP = crops()
# behind, on the other camera's pixels: cracks along the edges of its planes, and the light on their turns
BCRACKS = [curve(L) for L in ([(700, 330), (668, 352), (650, 392), (643, 450), (645, 512)], [(640, 560), (622, 600), (560, 640), (505, 662)], [(250, 650), (320, 652), (392, 672), (452, 700)], [(520, 760), (516, 730), (524, 700)], [(236, 420), (252, 470), (246, 530)], [(420, 470), (404, 500), (410, 528)])]
BPALES = [curve(L) for L in ([(270, 372), (300, 330), (342, 296)], [(560, 232), (610, 250), (648, 278)], [(622, 420), (618, 470), (622, 520)], [(300, 628), (352, 634), (398, 648)])]


# thin lines the picture draws on the face: under the hollows, over the brows, across the lips
LINES = [curve(L) for L in ([(451, 494), (464, 514), (486, 531), (520, 542), (560, 546), (584, 539)], [(234, 498), (244, 512), (266, 517), (286, 511)], [(436, 400), (440, 382), (452, 368), (470, 360)], [(268, 380), (284, 366), (310, 358)], [(301, 540), (302, 552), (306, 563)], [(433, 540), (431, 558), (428, 573)], [(482, 598), (483, 608)], [(300, 584), (297, 600)])]


# ==== painting =======================================================================================================================
SHADES = curve(Z((1010, 250), (944, 318), (915, 380), (902, 432), (880, 480), (888, 536), (928, 600), (925, 660), (906, 720), (912, 765), (940, 800), (946, 870), (900, 960), (830, 1030), (760, 1068), (680, 1072), (580, 1078), (440, 1108), (330, 1092), (240, 1062), (165, 1018), (128, 1000), (70, 940), (0, 900), (0, 1400), (1400, 1400), (1400, 330), (1150, 300)), 4, True)
DEEPS = [curve(Z((130, 1060), (200, 1090), (290, 1130), (400, 1166), (560, 1186), (700, 1200), (800, 1176), (900, 1142), (945, 1105), (1000, 1044), (1150, 1002), (1230, 952), (1300, 850), (1400, 850), (1400, 1400), (100, 1400)), 4, True), curve(Z((1166, 330), (1216, 410), (1226, 440), (1216, 500), (1240, 590), (1282, 690), (1296, 790), (1300, 860), (1400, 860), (1400, 330)), 4, True)]
PALES = [Z((520, 150), (545, 120), (600, 100), (623, 105), (600, 125), (560, 137)), Z((178, 377), (210, 345), (280, 339), (306, 371), (270, 367), (215, 376)), Z((528, 397), (545, 370), (610, 352), (641, 360), (615, 380), (560, 399)), Z((666, 366), (705, 363), (760, 385), (782, 418), (750, 402), (690, 386)),
         Z((957, 655), (985, 648), (1030, 700), (1053, 760), (1045, 812), (1000, 860), (945, 912), (978, 820), (985, 740)), Z((955, 986), (975, 935), (1010, 905), (1029, 908), (1015, 942)), Z((540, 618), (572, 660), (637, 703), (600, 700), (558, 662)), Z((163, 682), (230, 660), (282, 610), (272, 645), (222, 678)), Z((350, 814), (400, 809), (520, 819), (470, 829), (400, 826)),
         Z((432, 92), (480, 68), (560, 62), (640, 62), (760, 68), (890, 88), (890, 40), (640, 10), (480, 30)), Z((300, 190), (240, 262), (170, 345), (125, 420), (118, 500), (90, 500), (90, 400), (170, 290), (260, 190))]
GREYS = [Z((190, 335), (270, 320), (340, 330), (420, 356), (500, 346), (576, 328), (560, 350), (500, 382), (430, 392), (360, 386), (325, 358), (270, 340)), Z((240, 835), (330, 848), (460, 878), (578, 877), (540, 896), (430, 904), (375, 898), (300, 866)), Z((776, 752), (850, 768), (892, 806), (892, 840), (868, 812), (820, 780)), Z((100, 742), (240, 742), (345, 760), (520, 768), (640, 788), (790, 792), (840, 832), (790, 838), (620, 822), (440, 796), (240, 776), (120, 768))]


def tone(C, f):
    """The picture's colours as they are to be painted where the game's light makes them f of what they are."""
    s = np.where(C <= 0.0031308, C * 12.92, 1.055 * np.maximum(C, 0) ** (1 / 2.4) - 0.055); s = s / np.maximum(f, s.max(1) / 0.96)[:, None]; return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


def add_stone(L, S):
    blines = [stroke(q, 0) for q in BCRACKS + BPALES]
    V, F = _ico(4); c = Cut(V, F, BASE); W = lambda A: S.worn(A)[0]; pix = lambda A: S.pixel(W(A)); fore = lambda A, d, at=0.0: np.maximum(d, -(W(A)[:, 2] - at))
    lines = [stroke(MOUTH, 0)] + [stroke(q, 0) for q, _, _ in CRACKS] + [stroke(q, 0) for q in LINES]; shapes = [o_[1], o_[-1], outside(SHADES)] + [outside(q) for q in DEEPS + GREYS]; fine = [h_[1], h_[-1]] + [outside(curve(q, 3, True)) for q in PALES]
    def size(P):
        q = S.pixel(P); a = np.min([g(q) for g in lines], 0); b = np.min([np.abs(g(q)) for g in shapes], 0); s, k = CROP(P); b = np.minimum(b, np.minimum(np.abs(s), np.abs(k))); front = P[:, 2] > -30
        d = np.min([np.abs(g(q)) for g in fine], 0); w = np.stack([MX - P[:, 0], MY - P[:, 1]], 1); r = np.min([g(w) for g in blines], 0)
        h = np.where(front, np.minimum(np.minimum(4.4 + 0.9 * np.maximum(a - 3, 0), 11 + 0.8 * np.maximum(b - 5, 0)), 7.5 + 0.8 * np.maximum(d - 4, 0)), np.minimum(10 + 0.8 * np.maximum(np.minimum(np.abs(s), np.abs(k)) - 5, 0), 4.6 + 0.8 * np.maximum(r - 3, 0))); return np.clip(h, 4.4, 34)
    c.refine(W, size, 8)
    # the planes behind, each in a tone of its own
    for name, col in (("backR", SHADE), ("rump", SHADE), ("heel", DEEP), ("flank", SHADE)): c.fill(lambda A: np.maximum(-S.worn(A)[1][name], W(A)[:, 2] + 6), col)
    # the front, as the picture has it
    far = lambda A, d: fore(A, d, -6.0); c.fill(lambda A: far(A, outside(SHADES)(pix(A))), SHADE); [c.fill(lambda A: far(A, outside(q)(pix(A))), DEEP) for q in DEEPS]
    for q in GREYS: c.fill(lambda A: far(A, outside(curve(q, 3, True))(pix(A))), SHADE)
    for q in PALES: c.fill(lambda A: far(A, outside(curve(q, 3, True))(pix(A))), PALE)
    for s in (1, -1): c.fill(lambda A: far(A, o_[s](pix(A))), RIM); c.fill(lambda A: far(A, h_[s](pix(A)) - 3.4), INK); c.fill(lambda A: far(A, h_[s](pix(A))), HOLLOW); c.fill(lambda A: far(A, np.maximum(h_[s](pix(A)) + 5.0, outside(GROUND[s])(pix(A)))), FLOOR)
    half = np.interp(np.linspace(0, 1, len(MOUTH)), (0, 0.06, 0.5, 0.94, 1), (1.6, 3.4, 3.7, 3.4, 1.4)); c.fill(lambda A: far(A, stroke(MOUTH, half)(pix(A))), INK)
    for q in LINES: n = len(q); c.fill(lambda A: far(A, stroke(q, 1.9 * np.sin(np.linspace(0.1, 1, n) * math.pi * 0.94) + 0.2)(pix(A))), INK)
    for q, _, _ in CRACKS: n = len(q); c.fill(lambda A: far(A, stroke(q, 2.6 * np.sin(np.linspace(0.12, 1, n) * math.pi * 0.93) + 0.3)(pix(A))), INK)
    aft = lambda A, d: np.maximum(d, W(A)[:, 2] + 8); bpix = lambda A: (lambda P: np.stack([MX - P[:, 0], MY - P[:, 1]], 1))(W(A))
    for q in BPALES: n = len(q); c.fill(lambda A: aft(A, stroke(q, 6.5 * np.sin(np.linspace(0.1, 1, n) * math.pi * 0.94) + 0.4)(bpix(A))), PALE)
    for q in BCRACKS: n = len(q); c.fill(lambda A: aft(A, stroke(q, 2.7 * np.sin(np.linspace(0.12, 1, n) * math.pi * 0.93) + 0.3)(bpix(A))), INK)
    # the lichen: its dark lip, its crust, its buttons
    c.fill(lambda A: CROP(W(A))[0], CRUST); c.fill(lambda A: CROP(W(A))[0] + 2.0, LICHEN); c.fill(lambda A: CROP(W(A))[1], CRUST); c.fill(lambda A: CROP(W(A))[1] + 1.6, BUTTON)
    X = S.at(c.A); m = c.A[c.F].mean(1); P, E = S.worn(m); dim = np.where(P[:, 2] > -6, outside(SHADES)(S.pixel(P)) < 0, np.max([E[n] for n in ("backR", "rump", "heel", "flank")], 0) > 0); P = W(c.A)
    round_ = lambda A: (lambda p: AT(p[:, 0] + MX, MY - p[:, 1], p[:, 2]))(W(A)); great = S.ways(round_, c.A, 0.05); N = S.ways(S.at, c.A, 0.011); k = S.calm(P)[:, None]; N = N * (1 - k) + great * k; N /= np.linalg.norm(N, axis=1, keepdims=True)
    Laid_add(L, "stone", X, c, "body", dim=dim, great=great, N=N); return c


def around(V, F):
    w = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros((len(V), 3)); [np.add.at(N, F[:, j], w) for j in range(3)]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-15)


def Laid_add(L, name, V, c, bone, dim=None, great=None, N=None, f0=1.0, **kw):
    """A smooth skin put in. dim: the faces painted in the shade; great: the way out of the stone's great form at each point. Where
    the picture has the stone lit and its great form would turn from the light (the chin), the skin is shaded as if it did not, so
    that light and paint change along one line; the paint in the shade is a little paler, since the light leaves it."""
    F = c.F; N = around(V, F) if N is None else N; f = np.full(len(F), 1.05)
    if dim is not None:
        f[dim] = 0.77; w = smoothstep(-0.12, 0.12, great @ c_.FORE); one = lambda X: X / np.linalg.norm(X, axis=1, keepdims=True); lit, off = N, N
        for v, q in ((AT, w), (BACK, 1 - w)):
            s = v.R * c_.SUN[0] + c_.HIGH * c_.SUN[1] + (c_.FORE if v is AT else -c_.FORE) * c_.SUN[2]; g = great @ s; lit = one(lit + s * (q * np.maximum(0.24 - g, 0) * 1.25)[:, None]); lit = one(lit + s * (q * np.maximum(0.15 - lit @ s, 0) * 1.1)[:, None]); off = one(off - s * (q * np.maximum(g + 0.10, 0) * 1.1)[:, None])
        N = np.where(dim[:, None, None], off[F], lit[F])
    else: f[:] = f0
    c.C = tone(c.C.reshape(-1, 3), np.repeat(f, 3)).reshape(-1, 3, 3); L.add(name, V, c, bone, surface="cloth", smooth=True, ways=N, **kw)


def add_feet(L, S, skin):
    """Two pebbles, let into its underside where it hangs lowest over them."""
    P = S.worn(skin.A)[0]
    for bone, px, f, r in (("legR", 622, 8, (52, 40, 36)), ("legL", 366, -12, (44, 42, 32))):
        q = P[np.abs(P[:, 0] + MX - px) < 16]; f = f + float(np.median(q[np.argsort(q[:, 1] * math.cos(c_.P_) + q[:, 2] * math.sin(c_.P_))[:25], 2]))
        V, F = _ico(4); c = Cut(V, F, "#6B685C"); c.fill(lambda A: np.hypot((A[:, 0] + 0.10) / 0.55, (A[:, 1] + 0.42) / 0.34) - 1 + 9 * (A[:, 2] < 0), "#8D8A7E"); c.fill(lambda A: 0.12 - A[:, 1], "#5B594F"); A = c.A / np.linalg.norm(c.A, axis=1, keepdims=True); k = (np.abs(A) ** 2.2).sum(1) ** (-1 / 2.2); Q = A * k[:, None] * np.array(r, float); Q[:, 1] = np.maximum(Q[:, 1] + 32, 0); Q[:, ::2] *= (0.80 + 0.20 * smoothstep(0, 40, Q[:, 1]))[:, None]
        X = (Q[:, :1] * c_.RIGHT + Q[:, 1:2] * c_.HIGH + Q[:, 2:] * c_.FORE + (px - MX) * c_.RIGHT + f * c_.FORE) * U; Laid_add(L, "foot" + bone, X, c, bone)


# ==== the eyes: a floor of paler stone in the hollow, or a lid of stone grown over it ================================================
def eyes(L, S, skin, state):
    for s in (1, -1):
        (cx, cy), a, b, lean = EYE[s]; t = math.radians(lean); W = lambda A: S.pixel(S.worn(A)[0]); front = lambda A: S.worn(A)[0][:, 2] > 0
        own = lambda A: (lambda x, y: np.stack([(x * math.cos(t) + y * math.sin(t)) * s, -(y * math.cos(t) - x * math.sin(t))], 1))(W(A)[:, 0] - cx, W(A)[:, 1] - cy)          # outward and up, in pixels
        near = np.hypot(*(W(skin.A)[skin.F].mean(1) - (cx, cy)).T) < 75; near &= front(skin.A)[skin.F].all(1); piece = lambda col: (lambda c: (c.keep(near), c.C.__setitem__(slice(None), srgb(col)), c)[2])(Cut(skin.A, skin.F, col))
        def only(c, d): s_ = c.cut(d(c.A)); c.keep(s_[c.F].sum(1) < 0)
        if state in ("Open", "Fierce"):
            c = piece(FLOOR); g = outside(GROUND[s]); only(c, lambda A: np.maximum(h_[s](W(A)) + 14.0, g(W(A)) + 7.0)); Laid_add(L, f"floor{s}", S.at(c.A, lift=1.5), c, "body", N=np.tile(c_.unit(*(c_.TOWARD + c_.HIGH * 0.4)), (len(c.A), 1)), f0=1.05, shade=1)
        if state == "Open": continue
        c = piece("#9C9A8F" if state == "Fierce" else BASE); c.refine(lambda A: S.worn(A)[0], lambda P: np.full(len(P), 4.5), 3); only(c, lambda A: h_[s](W(A)) + 0.5)
        if state == "Fierce":
            cut = lambda A: 3.0 + 0.55 * own(A)[:, 0] - own(A)[:, 1]; only(c, cut); c.fill(lambda A: -(cut(A) + 7.0), INK)
        else:
            x = np.linspace(-1, 1, 17) * a * 0.80; line = {"Shut": np.stack([x, 4 - 13 * (1 - (x / x[-1]) ** 2)], 1), "Smile": np.stack([x, -9 + 19 * (1 - (x / x[-1]) ** 2)], 1), "Squeeze": np.array([(0.62 * a, 0.52 * b), (-0.62 * a, 0.0), (0.62 * a, -0.52 * b)])}[state]
            c.fill(lambda A: stroke(line, 4.2)(own(A)), INK)
        d = smoothstep(0, -26, h_[s](W(c.A))); Laid_add(L, f"lid{s}", S.at(c.A, hole=0.0, lift=0.0) + (c_.TOWARD * (2.0 * U)) + (d * 7 * U)[:, None] * c_.TOWARD, c, "body", shade=1)


def babut(src, out):
    k = Kit(src, coat="cloth"); L = Laid(k); S = Stone(); skin = add_stone(L, S); add_feet(L, S, skin); L.build()
    for state in EYE_STATES: eyes(L, S, skin, state); L.build(f"eyes.{state}")
    k.export(out)


if __name__ == "__main__":
    babut(*args())
