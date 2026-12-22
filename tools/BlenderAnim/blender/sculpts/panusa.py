# Panusa, the maize spirit (Carpathia No. 10042), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/panusa.py -- <the export's Panusa.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10042-Panusa.jpg) and its brief (CP-dex-1, "42. Panusa"): the corn
# doll that walks the stubble when the wind gets up. A thin girl made of dry maize husks and twine, floating a hand over the
# ground: a pale cracked mask with two amber lights for eyes in the shade of a husk hood; a tight bodice crossed with rope
# and bound at the waist; puffed sleeves tied off at the elbow, torn cuffs under them, twig arms and long thin fingers. Her
# gown is three falls of long torn husks, all blown to one side, and from behind the hood her hair of corn silk streams out
# on the same wind.
#
# In the spirits' frame of valvoara.py; the twine is strigoion.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

v_ = sibling("valvoara")
u_, m, ramp, mix, flat = v_.u_, v_.m, v_.ramp, v_.mix, v_.flat
TOWARD, RIGHT, UP = v_.TOWARD, v_.RIGHT, v_.UP
rope = sibling("strigoion").rope

HUSK, HUSKLT, HUSKDK = "#C9B484", "#DFCD9F", "#8A7248"
TAN, OCHRE, GREEN = "#C69A66", "#B98F52", "#ABAF72"
HOOD, HOODLT, HOODIN = "#BBA97F", "#D3C298", "#5F513B"
MASK, MASKDK, CRACK = "#E6DCBF", "#C2B48F", "#4F4030"
SILK, SILKLT, SILKDK = "#E08F1F", "#F7BD4C", "#A85E12"
TWINE = dict(rope="#8A6D4A", ropedk="#5F4830")
AMBER, INK = "#FFB42E", "#3A2A1C"
AT = v_.Place(490, 1000, 0.001007, 0.112)


def husk_tone(base, seed=0.0, n=9):
    """The dry fibre of a husk: long streaks, darker toward its foot and at its torn end."""
    def f(a, b):
        s = np.sin(b * n + 0.8 * np.sin(a * 5 + seed) + seed); C = mix(flat(base, len(a)), HUSKLT, smoothstep(0.3, 1.0, s) * 0.55); C = mix(C, HUSKDK, smoothstep(-0.35, -1.0, s) * 0.55); C = mix(C, HUSKDK, smoothstep(0.22, 0.0, a) * 0.45 + smoothstep(0.86, 1.0, a) * 0.35); return C
    return f


def rent(seed, deep=0.55):
    """A husk's torn edge: notches that open toward its end, unlike on its two sides."""
    rs = np.random.RandomState(seed); c = [(rs.uniform(0.5, 0.92), rs.uniform(0.05, 0.09), rs.uniform(0.3, 1.0) * deep) for _ in range(4)]
    def f(A, B):
        r = np.ones_like(A)
        for i, (a, w, d) in enumerate(c):
            side = B > 0 if i % 2 else B < 0; r -= np.where(side & (np.abs(B) > 0.5), d * np.clip((A - a) / w + 1, 0, 1) * (A < a) + 0.0, 0.0)
        return np.clip(r, 0.2, 1)
    return f


def husk(k, at, name, w, base, seed, pts=None, points=None, face=TOWARD, bone="body", share=None, na=17, cup=-0.2, thick=5, long_=0.05):
    v_.petal(k, at, name, pts, face, w, husk_tone(base, seed * 1.7), bone, share=share, points=points, prof=((0, 0.42), (0.25, 0.78), (0.5, 1.0), (0.72, 0.9), (0.86, 0.5), (0.94, 0.2), (1, 0.02)), cup=cup, edge=rent(seed), na=na, nb=9, thick=thick, lining=HUSKDK, step=(1, 4), surface="leaf", wave=0.05, under=0.45)


# ---- the gown ------------------------------------------------------------------------------------------------------------------------
GOWN = [(404, 440, 545, 0, 38, 36), (440, 432, 556, 0, 48, 46), (520, 398, 604, 2, 74, 76), (620, 362, 662, 6, 104, 108), (720, 334, 712, 10, 126, 134), (820, 312, 760, 14, 140, 154), (920, 296, 800, 16, 150, 168)]


def add_gown(k, at):
    D = v_.Drape(at, GOWN); U = at.U
    D.cloth((-180, 180), 412, u_.around([(-180, 800), (-90, 770), (0, 790), (90, 830), (180, 800)]), relief=lambda T, Y: (8 * smoothstep(440, 640, Y) * np.sin(np.radians(T * 17)) - 10 * smoothstep(420, 500, Y), smoothstep(0, -1, np.sin(np.radians(T * 17)))), tone=lambda T, Y, s: mix(flat("#9C8558", len(T)), "#6E5A3A", s * 0.7 + 0.2 * smoothstep(600, 800, Y)), nu=140, nv=14, closed=True).lay(k, "slip", thick=5, lining="#5E4C32", step=(4, 5), surface="leaf")
    rs = np.random.RandomState(11); COL = (HUSK, TAN, GREEN, HUSK, OCHRE, HUSKLT, TAN, HUSK, GREEN, OCHRE)
    #        count, first, top, foot, how it may vary, half breadth, off the gown, where its tone starts
    for j, (n, a0, y0, y1, vary, w, out, c0) in enumerate(((14, 6, 520, 872, 46, 43, 2, 0), (12, -8, 440, 724, 46, 47, 9, 3), (10, 10, 414, 604, 40, 42, 17, 6))):
        for i in range(n):
            th = a0 + 360 * i / n + rs.uniform(-5, 5); low = y1 + rs.uniform(-1, 1) * vary; blow = 0.5 + 0.5 * math.sin(math.radians(th))                                       # those on the picture's right fly out furthest
            t = np.linspace(0, 1, 7); Y = y0 + (low - y0) * t; lean = 16 * (j + 1) * 0.6 * math.cos(math.radians(th)); T = th + lean * t ** 1.8 + 3 * np.sin(t * 5 + i); O = out + (10 + 34 * blow) * t ** 2.4 * (1.0 if j else 1.1)
            Pt = D.put(T, np.minimum(Y, 918), O) - UP * np.maximum(Y - 918, 0)[:, None] * U + RIGHT * (30 * (0.3 + blow) * np.maximum(t - 0.55, 0) ** 1.5 * 3)[:, None] * U + UP * (26 * blow * np.maximum(t - 0.7, 0) * 3)[:, None] * U
            A = np.radians(np.interp(np.linspace(0, 1, 17), t, T)); f = np.sin(A)[:, None] * RIGHT + np.cos(A)[:, None] * TOWARD + UP * 0.2
            husk(k, at, f"husk{j}_{i}", w * rs.uniform(0.85, 1.12), COL[(i * 3 + c0) % 10], j * 20 + i, points=Pt, face=f)
    for i in range(5):                                                                                               # the rope round her waist
        y = 384 + 10.5 * i; w = [D0 for D0 in np.linspace(0, 360, 49)]; W = v_.Drape(at, [(370, 437, 547, 0, 36, 34), (400, 439, 544, 0, 38, 36), (440, 434, 553, 0, 46, 44)]); rope(k, f"belt{i}", W.put(np.array(w), y + 5 * np.sin(np.radians(np.array(w) * 1 + i * 80)), 4), 6.6 * U, TWINE)


# ---- bodice, sleeves, hands ----------------------------------------------------------------------------------------------------------------
def add_bodice(k, at):
    U = at.U; D = v_.Drape(at, [(246, 474, 528, -2, 26, 26), (268, 456, 550, -2, 34, 32), (300, 441, 564, 0, 41, 37), (340, 442, 556, 0, 42, 36), (384, 441, 545, 0, 36, 33), (420, 437, 549, 0, 40, 38)]); f = husk_tone(HUSK)
    D.cloth((-180, 180), 250, 420, relief=lambda T, Y: (2.2 * np.sin(np.radians(T * 22)), smoothstep(0, -1, np.sin(np.radians(T * 22)))), tone=lambda T, Y, s: mix(mix(flat(HUSK, len(T)), HUSKLT, smoothstep(0.2, 1, np.sin(np.radians(T * 11 + Y))) * 0.6), HUSKDK, s * 0.6), nu=132, nv=14, closed=True).lay(k, "bodice", thick=5, lining=HUSKDK, step=(4, 4), surface="leaf")
    for i, L in enumerate(([(8, 262), (0, 300), (-22, 345), (-44, 386)], [(-34, 262), (-22, 300), (6, 345), (34, 386)], [(196, 262), (184, 310), (150, 386)], [(152, 262), (170, 310), (208, 386)])):
        q = spline([(a, b, 0) for a, b in L], n=16); rope(k, f"cross{i}", D.put(q[:, 0], q[:, 1], 6), 5.4 * U, TWINE)
    N = v_.Drape(at, [(226, 468, 534, -4, 34, 34), (290, 468, 538, -2, 36, 34)])
    for i in range(4):
        w = np.linspace(0, 360, 37); rope(k, f"collar{i}", N.put(w, 246 + 10 * i + 2.5 * np.sin(np.radians(w + i * 90)), 2), 6.2 * U, TWINE, bone="head", share=lambda P: {"head": np.full(len(P), 0.5), "body": np.full(len(P), 0.5)})
    for s, X in ((-1, [(462, 270), (440, 274), (412, 270), (402, 298)]), (1, [(540, 270), (566, 270), (598, 262), (612, 290)])):          # torn epaulets
        for i, (dx, dy, t) in enumerate(((44, -8, 14), (52, 8, 0), (46, 26, 26), (44, 22, -28))):
            a = (500 + s * 40, 268, 4); husk(k, at, f"epaulet{s}{i}", 15, HUSK, i + 5 * (s > 0), pts=[a, (a[0] + s * dx * 0.55, 268 + dy * 0.2, t * 0.6), (a[0] + s * dx, 272 + dy, t)], face=UP + TOWARD * 0.4 + RIGHT * s * 0.3, na=11, thick=4)


def add_arms(k, at):
    U = at.U; twig = lambda P: mix(mix(flat("#C9B586", len(P)), HUSKLT, smoothstep(0.2, 1, np.sin(P[:, 0] * 260 + P[:, 2] * 90)) * 0.6), HUSKDK, smoothstep(0.2, 1, np.sin(P[:, 0] * 260 + 3 + P[:, 2] * 90)) * 0.5)
    puff = lambda t, g, a: mix(mix(flat(HUSK, len(t)), HUSKLT, smoothstep(0.2, 1, np.sin(a * 6 + t)) * 0.6), HUSKDK, smoothstep(0.15, 0.9, g) * 0.7)
    for b, s, L, W, tie, E, h, fw in (("armL", -1, [(462, 284, 0), (432, 306, 8), (414, 346, 14), (404, 390, 20)], (24, 30, 31, 15), (404, 391, 20), (([(400, 398, 24), (356, 430, 34), (322, 446, 38), (284, 440, 40)], 24), ([(400, 400, 28), (364, 446, 44), (330, 476, 52), (300, 494, 54)], 24), ([(406, 400, 26), (396, 440, 40), (384, 480, 44), (372, 510, 42)], 22), ([(410, 398, 14), (408, 440, 14), (400, 480, 14), (388, 506, 14)], 20), ([(398, 398, 8), (370, 440, 0), (344, 470, -4), (314, 480, -6)], 22)), [(404, 392, 20), (366, 446, 32), (322, 492, 44), (298, 516, 50)], -RIGHT * 0.52 - UP * 0.86 + TOWARD * 0.15),
                                       ("armR", 1, [(544, 284, 0), (572, 306, 4), (592, 344, 8), (608, 390, 14)], (24, 30, 31, 15), (609, 391, 14), (([(612, 398, 20), (654, 424, 30), (698, 436, 34), (752, 458, 34)], 24), ([(612, 402, 24), (644, 446, 40), (690, 470, 46), (742, 490, 46)], 24), ([(608, 402, 24), (616, 446, 36), (630, 486, 40), (650, 516, 38)], 22), ([(604, 398, 12), (608, 444, 10), (614, 476, 10), (622, 508, 10)], 20), ([(614, 398, 4), (646, 440, -4), (676, 476, -8), (700, 510, -8)], 22)), [(609, 392, 14), (642, 446, 26), (680, 508, 36), (692, 532, 40)], RIGHT * 0.36 - UP * 0.92 + TOWARD * 0.18)):
        v_.stream(k, at, f"sleeve{b}", L, W, [q * 0.95 for q in W], puff, b, flutes=13, amp=0.13, twist=0.2, n=18, seg=44, surface="leaf", full=0.4)
        c = np.array(at(*tie)); d = unit(*(np.array(at(*h[1])) - np.array(at(*L[2])))); x = unit(*np.cross(d, TOWARD)); y = np.cross(d, x); w = np.linspace(0, 2 * math.pi, 25)
        for i in range(3):
            rope(k, f"tie{b}{i}", [c + d * (i - 1) * 10 * U + (x * math.cos(t) + y * math.sin(t)) * 20 * U for t in w], 5.8 * U, TWINE, bone=b)
        if s > 0:
            for i, q in enumerate(((46, -26), (54, 4))):
                rope(k, f"knot{i}", spline(at.line([(622, 384, 22), (622 + q[0] * 0.5, 378 + q[1] * 0.3, 24), (622 + q[0], 384 + q[1], 20)]), n=8), 5 * U, TWINE, bone=b)
        for i, (Pt, w_) in enumerate(E):
            husk(k, at, f"cuff{b}{i}", w_, (HUSK, TAN, HUSKLT, HUSK, OCHRE)[i], i + 7 * (s > 0) + 40, pts=Pt, face=TOWARD + UP * 0.5, bone=b, na=15)
        v_.arm(k, at, f"armskin{b}", h, (13, 13, 9.5, 8.5), twig, b, fw=fw, side=TOWARD * 0.85 - RIGHT * 0.3 * s, size=118, curls=((4, 14, 10), (-4, 8, 8), (2, 12, 8), (8, 18, 12)), thumb=(0.6, 0.35), splay=0.2, fat=0.72, voxel=0.0046, surface="leaf")
        c = np.array(at(*h[2])); d = unit(*(np.array(at(*h[3])) - np.array(at(*h[2])))); x = unit(*np.cross(d, TOWARD)); y = np.cross(d, x)
        for i in range(2):
            rope(k, f"wrist{b}{i}", [c + d * (i * 9) * U + (x * math.cos(t) + y * math.sin(t)) * 12.5 * U for t in w], 4.6 * U, TWINE, bone=b)


def add_legs(k, at):
    U = at.U; tone = lambda P: mix(mix(flat("#CBB98C", len(P)), HUSKLT, smoothstep(0.2, 1, np.sin(P[:, 0] * 230)) * 0.6), HUSKDK, smoothstep(0.2, 1, np.sin(P[:, 0] * 230 + 3)) * 0.6)
    for b, L, toe in (("legL", [(462, 690, 10), (466, 780, 18), (480, 850, 22), (494, 896, 22), (498, 930, 26)], (500, 1000, 40)), ("legR", [(552, 690, -8), (564, 770, -10), (580, 830, -12), (592, 868, -10), (598, 900, -4)], (606, 972, 10))):
        a, e = np.array(at(*L[-1])), np.array(at(*toe)); d = e - a; S = [tube(at.line(L), np.array([26, 22, 17, 13, 14]) * U, seg=14, per=5)]
        for x, y, g in ((-0.26, 0.05, 0.86), (-0.09, 0.16, 1.1), (0.09, 0.12, 1.0), (0.27, 0.0, 0.8)):
            q = np.linalg.norm(d); S.append(tube([a - d * 0.12, a + d * 0.45 * g + (RIGHT * x * 0.75 + TOWARD * y) * q, a + d * g + (RIGHT * x + TOWARD * y * 0.4) * q], np.array([8.5, 6, 1.6]) * U, seg=8, per=5))
        u_.skin_piece(k, "skin" + b, S, tone, b, 0.0048, surface="leaf"); share = lambda P, b=b: (lambda w: {b: w, "body": 1 - w})(np.ones(len(P)))
        c = np.array(at(*L[-2])); x = unit(*np.cross(d, TOWARD)); y = np.cross(unit(*d), x); w = np.linspace(0, 2 * math.pi, 25)
        for i in range(2):
            rope(k, f"ankle{b}{i}", [c - unit(*d) * 9 * i * U + (x * math.cos(t) + y * math.sin(t)) * 15 * U for t in w], 4.8 * U, TWINE, bone=b)


# ---- hood, mask, hair ----------------------------------------------------------------------------------------------------------------------
def add_hood(k, at):
    D = v_.Drape(at, [(86, 474, 506, 2, 12, 14), (98, 444, 530, 2, 40, 42), (128, 420, 547, 2, 58, 60), (170, 412, 549, 2, 62, 64), (210, 422, 541, 2, 58, 56), (234, 442, 534, 0, 52, 44), (250, 460, 532, -2, 38, 36), (262, 464, 534, -2, 34, 36)])
    fa, fb = u_.around([(88, -16), (100, -2), (126, 14), (165, 20), (205, 12), (232, -8), (246, -22), (262, -26)]), u_.around([(88, 336), (100, 318), (126, 296), (165, 283), (205, 290), (232, 310), (246, 326), (262, 333)])
    tone = lambda T, Y, s: mix(mix(flat(HOOD, len(T)), HOODLT, smoothstep(0.2, 1, np.sin(np.radians(T * 9) + Y * 0.02)) * 0.6), HUSKDK, np.maximum(s * 0.7, smoothstep(0.3, 1, np.sin(np.radians(T * 9) + 3 + Y * 0.02)) * 0.35))
    C = D.cloth((fa, fb), 88, u_.around([(-26, 252), (60, 256), (180, 262), (300, 256), (334, 252)]), relief=lambda T, Y: (3 * np.sin(np.radians(T * 9) + Y * 0.02) + 9 * np.exp(-((np.minimum(T - fa(Y), fb(Y) - T)) / 13) ** 2) * smoothstep(250, 215, Y), np.zeros_like(T)), tone=tone, nu=100, nv=30).lay(k, "hood", "head", thick=7, lining=HOODIN, step=(3, 3), surface="leaf")
    for g in (0.012, 0.988):                                                                                      # its rolled edge
        C.seam(k, f"hoodedge{g}", [(g, q) for q in np.linspace(0.02, 0.98, 14)], 5.0, HOODLT, "head", n=40, lift=-2, seg=6, surface="leaf")
    C.seam(k, "hoodband", [(u, 0.3 + 0.03 * math.sin(u * 9)) for u in np.linspace(0.02, 0.98, 20)], 2.6, HUSKDK, "head", n=60, lift=0.5, seg=5, surface="leaf")


def add_hair(k, at):
    share = lambda P: (lambda w: {"head": 1 - w, "body": w})(smoothstep(560, 780, at.back(P)[0]) * 0.35)
    def tone(j):
        return lambda t, g, a: mix(mix(flat(SILK, len(t)), SILKLT, smoothstep(0.2, 1.0, np.sin(a * 8 + j + 3 * t)) * 0.85), SILKDK, np.maximum(np.maximum(smoothstep(0.1, 0.7, g) * 0.85, smoothstep(0.5, 1.0, np.sin(a * 8 + j + 2.9 + 3 * t)) * 0.45), smoothstep(0.12, 0.0, t) * 0.5))
    BIG = [([(480, 120, -40), (520, 72, -56), (580, 78, -62), (640, 116, -58), (694, 150, -50), (740, 170, -44), (768, 172, -40)], (14, 40, 52, 48, 32, 16, 2)), ([(490, 140, -46), (546, 120, -66), (610, 150, -72), (668, 200, -66), (720, 246, -56), (770, 254, -48), (800, 226, -44)], (20, 52, 60, 56, 38, 18, 2)),
           ([(500, 180, -44), (552, 190, -64), (606, 226, -66), (654, 266, -60), (700, 290, -52), (756, 318, -46)], (20, 50, 54, 44, 24, 2)), ([(500, 210, -40), (550, 236, -58), (600, 276, -60), (646, 316, -54), (708, 340, -46)], (18, 38, 38, 24, 2)),
           ([(476, 150, -44), (446, 200, -56), (430, 230, -54), (410, 234, -48), (396, 264, -44)], (14, 32, 26, 13, 2)), ([(486, 200, -46), (474, 236, -58), (466, 262, -56), (452, 262, -50)], (12, 26, 18, 2))]
    for i, (P, w) in enumerate(BIG):
        v_.stream(k, at, f"hair{i}", P, w, [max(q * 0.46, 1.5) for q in w], tone(i), "head", share=share, flutes=13, amp=0.28, twist=0.8, n=28, seg=44, surface="fur", full=0.1)
    FINE = [([(470, 108, -30), (450, 78, -40), (436, 70, -42), (424, 92, -40)], 11), ([(480, 96, -34), (470, 60, -44), (490, 42, -46), (526, 32, -44)], 11), ([(520, 80, -50), (560, 52, -56), (586, 70, -54), (610, 56, -50)], 13), ([(580, 90, -64), (630, 76, -66), (664, 96, -62), (690, 82, -58), (722, 88, -56)], 14), ([(620, 110, -60), (680, 116, -58), (712, 108, -54), (738, 126, -50)], 13), ([(660, 160, -60), (716, 190, -54), (752, 192, -48), (778, 204, -44)], 12), ([(640, 240, -64), (700, 280, -56), (736, 284, -50), (754, 300, -46)], 13), ([(600, 270, -58), (640, 306, -50), (672, 316, -46), (690, 334, -42)], 12), ([(440, 190, -50), (412, 204, -48), (398, 212, -46), (384, 216, -44)], 9), ([(556, 108, -30), (612, 116, -36), (660, 146, -36), (720, 142, -34)], 14), ([(560, 170, -30), (616, 200, -40), (680, 220, -40), (740, 226, -36)], 15), ([(556, 220, -34), (606, 250, -44), (664, 262, -44), (700, 262, -40)], 12)]
    for i, (P, w) in enumerate(FINE):
        v_.stream(k, at, f"lock{i}", P, (w * 0.4, w, w * 0.6, 1.2), (w * 0.25, w * 0.55, w * 0.35, 1), tone(i + 7), "head", share=share, flutes=5, amp=0.15, twist=0.5, n=16, seg=12, surface="fur", full=0.1)


LONG = ((0.52, 0.18, 0.15, 0.2), (0.45, 0.3, 0.27, 0.34), (0.28, 0.4, 0.38, 0.46), (0.06, 0.445, 0.43, 0.48), (-0.16, 0.42, 0.44, 0.4), (-0.34, 0.34, 0.42, 0.24), (-0.49, 0.23, 0.38, 0.06), (-0.59, 0.11, 0.33, -0.06))
EYE, EYEN, EYEH = (0.185, -0.4, -0.03), (0.35, -1, 0.0), (0.085, 0.082)


def panusa(src, out):
    k = Kit(src, coat="leaf"); at = AT; H = m.Head(at(476, 172, 12), 3, -14, 104 * at.U); v_.visage(k, H, MASK, rows=LONG, nose=0, surface="leaf")
    k.add("neck", tube(at.line([(494, 212, -8), (504, 246, -6), (505, 280, -2)]), np.array([22, 20, 30]) * at.U, seg=16, per=5), HUSK, "body", surface="leaf"); v_.body(k, at, "yoke", ((503, 262, 0, 40, 27, 25), (502, 300, 0, 54, 35, 31), (498, 350, 0, 48, 34, 30), (494, 400, 0, 46, 31, 30)), HUSK, surface="leaf")
    tree = m.tree_of(k._fuse(0.0055, 3))
    for i, L in enumerate(([(0.03, 0.42), (0.0, 0.3), (0.05, 0.2), (0.02, 0.1)], [(0.26, 0.14), (0.28, 0.03), (0.24, -0.02)], [(0.2, -0.13), (0.21, -0.25), (0.17, -0.36)], [(-0.18, -0.13), (-0.2, -0.22)], [(0.05, -0.42), (0.03, -0.33), (0.07, -0.26)], [(-0.12, 0.4), (-0.14, 0.3)])):
        u_.stroke(k, f"crack{i}", H, tree, L, 0.008 * H.s, CRACK)
    add_hood(k, at); add_hair(k, at); add_bodice(k, at); add_arms(k, at); add_gown(k, at); add_legs(k, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; f = (np.linalg.norm(q * (1, 1, 0.9), axis=1) < 0.72) * (q[:, 1] < 0.2) * 1.0; M = mix(flat(MASK, len(P)), MASKDK, smoothstep(0.3, 1.0, np.sin(q[:, 0] * 34 + np.sin(q[:, 2] * 5))) * 0.45); M = mix(M, "#A08F6E", smoothstep(0.3, 0.44, np.abs(q[:, 0])) * 0.7 + smoothstep(0.3, 0.5, q[:, 2]) * 0.4)
        for s in (1, -1):
            M = mix(M, "#7D6545", smoothstep(1.25, 0.75, np.linalg.norm((q - (0.185 * s, 0, -0.03)) / (0.135, 9, 0.13), axis=1)) * 0.75)
        return np.where(f[:, None] > 0, M, C)
    u_.build(k, skin, voxel=0.0055, smooth=3, band=0.006, wband=0.024)
    def look(u, v):
        r = np.hypot(u, v); C = ramp(np.clip(1 - r, 0, 1), [(0, "#C9601A"), (0.4, "#FF9E22"), (0.8, "#FFD766"), (1, "#FFF2B8")]); C[np.hypot(u / 0.3, v / 0.3) < 1] = srgb("#5A2A0A"); C[np.hypot((u + 0.28) / 0.2, (v - 0.32) / 0.2) < 1] = (1, 1, 1); return C
    H.eyes(k, EYE, EYEN, np.array(EYEH) * H.s, look, srgb("#B8A684"), srgb(AMBER), line=0.24, lift=0.0032, rings=18, segs=48)
    k.export(out)


if __name__ == "__main__":
    panusa(*args())
