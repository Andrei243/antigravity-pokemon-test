# Terawattrel (No. 2941 of our own, grown from Kilowattrel) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/terawattrel.py -- <the export's Terawattrel.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2941-Terawattrel.jpg): Kilowattrel grown into a storm glider: a black
# frigatebird with a swept crest and a hooked beak, eyes that shine, a great yellow pouch at its throat with lightning in
# it; long wings whose hand feathers are forked like bolts, black at the arm and yellow at their torn ends, light running
# down them; hanging talons; and from its tail two long streamers, each forked into two that curl up in a yellow blade.
# The wing is traced in the pixels of the drawing enlarged twice (wx).
# To be imported: Plane (flat pieces traced in a picture's pixels onto a wing's bowed plane, with a colour a point).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, tri, sibling, args

g = sibling("glacirune"); Bird, ramp, legs = g.Bird, g.ramp, g.legs
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum"); eyes5, cast_on = ph.eyes5, ph.cast_on
swell = sibling("bossquawk").swell
ease = sibling("aurelias").ease

DARK, DARKLT, DARKDK = "#262D3B", "#38425A", "#181D28"
YELLOW, YELLOWDK, PALE, OLIVE, OLIVEDK = "#EED328", "#C9A71C", "#F6E65C", "#7C7128", "#3F3D2B"
BOLT = "#FFF58A"
BEAK, BEAKLT, SHANK, CLAW, INK = "#4A4856", "#77727E", "#57565C", "#23232A", "#0D1016"


# ==== the body ===============================================================================================================
HC, HR, NAPE, BIG = np.array([0, -0.128, 0.352]), np.array([0.0345, 0.042, 0.034]), np.array([0, -0.1, 0.325]), 1.34


def add_body(b):
    b.add("trunk", tube([(0, -0.085, 0.262), (0, -0.03, 0.222), (0, 0.045, 0.172), (0, 0.105, 0.148), (0, 0.135, 0.142)], [0.05, 0.057, 0.05, 0.036, 0.026], seg=20), DARK, "body")
    b.add("pouch", ell((0, -0.138, 0.217), (0.066, 0.068, 0.074), rot=(12, 0, 0)), YELLOW, "body")
    b.add("belly", ell((0, -0.034, 0.168), (0.042, 0.07, 0.038), rot=(-28, 0, 0)), YELLOW, "body")
    b.add("neck", tube([(0, -0.072, 0.262), (0, -0.084, 0.31), (0, -0.112, 0.345)], [0.047, 0.038, 0.034], seg=18), DARK, "head")
    b.add("throat", tube([(0, -0.118, 0.27), (0, -0.136, 0.33)], [0.037, 0.026], seg=16), YELLOW, "head")
    b.add("head", ell(HC, HR), DARK, "head")
    b.add("shoulder", ell((0.05, -0.028, 0.245), (0.036, 0.046, 0.034)), DARK, "wing{s}", mirror=True)
    # the black of the back meets the yellow of the front in ragged points
    def front(P):
        y = np.interp(P[:, 2], [0.09, 0.125, 0.16, 0.2, 0.25, 0.3, 0.345], [0.085, 0.06, 0.0, -0.062, -0.082, -0.108, -0.135]) - 0.13 * np.clip(np.abs(P[:, 0]) - 0.03, 0, 1) + 0.0075 * tri(P[:, 2] / 0.034)
        return inside(P[:, 1] - y, 0.0022) * inside(P[:, 2] - 0.338, 0.002)
    b.paint(lambda P: inside(P[:, 2] - 0.42, 0.01), DARK); b.paint(front, YELLOW)
    b.paint(lambda P: front(P) * 0.7 * smoothstep(0.2, 0.13, P[:, 2] + 0.35 * (P[:, 1] + 0.1)), YELLOWDK)
    b.paint(lambda P: (1 - front(P)) * 0.6 * smoothstep(0.24, 0.3, P[:, 2]) * smoothstep(-0.1, -0.04, P[:, 1]), DARKLT)


def add_bolts(b, tree):
    """Lightning in the pouch, on the side of the front camera and thinner on the other."""
    at = cast_on(tree, (0.5, -0.84, 0.05), o=(0, -0.132, 0.222)); n = 0
    def line(L, w, a=at):
        nonlocal n
        P = np.array(L, float) * 1.12; W = 1.25 * w * np.interp(np.linspace(0, 1, len(P)), [0, 0.35, 1], [0.4, 1, 0.15]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
        b.add(f"pouchbolt{n}", cutout(a, [tuple(p + q * h) for p, q, h in zip(P, N, W)] + [tuple(p - q * h) for p, q, h in list(zip(P, N, W))[::-1]], 0.0022, 0.005, 0.02), "#FFFBD0", "body", fuse=False, glow=BOLT); n += 1
    line([(0.034, 0.048), (0.026, 0.034), (0.012, 0.026), (0.016, 0.008), (-0.002, 0.0), (-0.01, -0.02), (-0.02, -0.032)], 0.0036)
    line([(0.012, 0.026), (0.03, 0.01), (0.026, -0.006), (0.036, -0.022)], 0.003); line([(-0.002, 0.0), (0.012, -0.014), (0.006, -0.032), (0.02, -0.05)], 0.0032)
    a2 = cast_on(tree, (-0.6, -0.8, 0.05), o=(0, -0.132, 0.222)); line([(-0.034, 0.04), (-0.022, 0.022), (-0.03, 0.004), (-0.014, -0.012), (-0.02, -0.034)], 0.0032, a2)


# ==== the head ===============================================================================================================
def add_head(b):
    P = [HC + p for p in ((0, -0.03, 0.0), (0, -0.052, 0.004), (0, -0.074, -0.004), (0, -0.0855, -0.022), (0, -0.083, -0.038))]
    V, F = tube(P, [0.0215, 0.0185, 0.0128, 0.0068, 0.001], seg=16, per=5); L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); n = V - L[j]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    C = ramp(j / (len(L) - 1), [(0, "#6A5D60"), (0.3, "#6A5D60"), (0.34, BEAK), (1, "#33323E")]); q = 0.6 * np.exp(-((n @ unit(0.55, -0.4, 0.7) - 0.97) / 0.08) ** 2)[:, None]
    b.add("beak", outward((V * (0.86, 1, 1), F)), None, "head", tint=C + (srgb(BEAKLT) - C) * q, fuse=False, surface="shell")
    V, F = tube([HC + p for p in ((0, -0.026, -0.0165), (0, -0.052, -0.0175), (0, -0.07, -0.0215))], [0.0145, 0.0105, 0.003], seg=12, per=4); b.add("lowbeak", outward((V * (0.86, 1, 1), F)), "#2F2E39", "head", fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(HC + (0.0115 * s, -0.054, 0.0115), (0.0022, 0.0035, 0.0022), sub=2), INK, "head", fuse=False)
    # the crest: broad blades swept back and up off the crown and the nape, the long ones edged with yellow
    for i, (r, d, L_, w, up, y) in enumerate((((0.0, -0.006, 0.03), (0.0, 0.72, 0.62), 0.07, 0.0125, 0.012, 2), ((0.012, 0.006, 0.03), (0.2, 0.85, 0.5), 0.105, 0.0145, 0.022, 0.55), ((-0.012, 0.004, 0.03), (-0.2, 0.75, 0.62), 0.088, 0.0135, 0.02, 0.6),
                                           ((0.022, 0.014, 0.016), (0.42, 0.9, 0.12), 0.098, 0.0135, 0.014, 0.62), ((-0.022, 0.014, 0.016), (-0.42, 0.9, 0.12), 0.098, 0.0135, 0.014, 0.62), ((0.0, 0.028, 0.012), (0.03, 1, 0.12), 0.092, 0.015, 0.012, 2),
                                           ((0.024, 0.016, -0.002), (0.42, 0.95, -0.3), 0.075, 0.012, 0.0, 2), ((-0.024, 0.016, -0.002), (-0.42, 0.95, -0.3), 0.075, 0.012, 0.0, 2), ((0.0, 0.026, -0.008), (0, 0.9, -0.45), 0.078, 0.0135, 0.0, 2))):
        d = unit(*d); t = np.linspace(0, 1, 14); P = HC + np.array(r) - d * 0.008 + d * (L_ * t)[:, None] + np.array([0, 0, 1.0]) * (up * t ** 2.4)[:, None]; N = np.tile(unit(d[0] * 0.8 + (0.35 if d[0] >= 0 else -0.35), -0.3, 0.8), (14, 1))
        h = w * np.interp(t, [0, 0.3, 0.7, 1], [0.8, 1, 0.62, 0.02]); shp, C = swell(P, N, h, h * 0.4 + 0.0004, [(0, DARK), (min(y, 0.9), DARKLT), (y + 0.02, "#A99A2C"), (y + 0.3, YELLOW)] if y < 1 else [(0, DARK), (0.6, DARKLT), (1, DARK)], tipcut=0.16 if y < 1 else 0, comb=0.12, m=7)
        b.add(f"crest{i}", shp, None, "head", tint=C, fuse=False, surface="fur")
    # the brow over each eye, black, with a flash of yellow before it
    for s in (1, -1):
        Q = np.array([HC + np.array(p) * (s, 1, 1) for p in ((0.0125, -0.0365, 0.0085), (0.0245, -0.0285, 0.0145), (0.0335, -0.012, 0.0205), (0.0355, 0.008, 0.0255))]); b.add(f"brow{s}", outward(tube(Q, [0.0035, 0.0062, 0.0062, 0.0015], seg=9, per=4)), DARKDK, "head", fuse=False)
        for j, (y, z, L_) in enumerate(((-0.004, -0.013, 0.036), (-0.008, -0.022, 0.034))):       # the cheek's yellow points
            t = np.linspace(0, 1, 9); d = unit(0.25 * s, 1, 0.12 - 0.35 * j); P = HC + np.array([0.029 * s, y, z]) + d * (L_ * t)[:, None]; h = 0.0072 * np.interp(t, [0, 0.35, 1], [0.7, 1, 0.03])
            b.add(f"cheek{s}{j}", swell(P, np.tile(unit(s, -0.2, 0), (9, 1)), h, h * 0.35, [(0, YELLOW), (1, YELLOW)], comb=0, m=5)[0], YELLOW, "head", fuse=False)
    return b.grow(NAPE, BIG)


# ==== the wings ==============================================================================================================
TRIM = 0.87
SH, TURN, SPAN = np.array([0.04, -0.0248, 0.2418]), math.radians(9), 0.000388
EX = unit(0.955, 0.295, 0); FACE = np.cross(EX, (0, 0, 1.0))          # toward the front


class Plane:
    """Flat pieces traced in a picture's pixels onto the wing's plane, bowed back toward its tip: at(u, v, lift) for cutout."""

    def __init__(self, b):
        self.b, self.n = b, 0

    @staticmethod
    def wx(P):
        P = np.array(P, float); a, z = (P[:, 0] + 200) * SPAN, (590 - P[:, 1]) * SPAN
        return [tuple(q) for q in np.stack([a * math.cos(TURN) - z * math.sin(TURN), a * math.sin(TURN) + z * math.cos(TURN)], 1)]

    @staticmethod
    def at(u, v, l):
        u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float))
        return SH + EX * u[..., None] + np.array([0, 0, 1.0]) * v[..., None] + FACE * (l - 0.32 * np.clip(u - 0.1, 0, 1) ** 2 + 0.02 * np.sin(np.clip(u / 0.2, 0, 1) * math.pi))[..., None]

    def put(self, name, P, off, thick, stops=None, along=None, colour=None, glow=None, fine=0.035, surface="fur"):
        """One piece, thick through and its middle off the plane by off; stops with along (root, tip) run a colour down it."""
        O = self.wx(P); V, F = cutout(self.at, O, off + thick / 2, thick, fine); C = None
        if stops:
            r, t = (np.array(q) for q in self.wx(along)); d = t - r; L = np.linalg.norm(d); d /= L; q = V - SH; uv = np.stack([q @ EX, q[:, 2]], 1) - r; s = uv @ d / L; w = uv @ np.array([-d[1], d[0]]) / L; C = ramp(s - 0.55 * w, stops) * (1 - 0.13 * (np.abs(w) < 0.02))[:, None]
        self.b.add(f"{name}{self.n}", (V, F), colour, "wing{s}", tint=C, fuse=False, mirror=True, glow=glow, surface=surface); self.n += 1


HAND = [[(120, 420), (590, 185), (795, 20), (690, 190), (632, 205), (648, 226), (566, 248), (592, 264), (410, 350), (150, 460)], [(300, 400), (652, 250), (590, 330), (500, 372), (320, 440)],
        [(120, 460), (460, 350), (875, 185), (760, 340), (700, 322), (704, 347), (640, 352), (612, 385), (622, 400), (470, 462), (150, 500)], [(120, 480), (500, 440), (765, 405), (640, 485), (585, 498), (540, 488), (525, 508), (360, 520), (130, 520)],
        [(100, 505), (400, 512), (615, 518), (520, 562), (430, 558), (452, 573), (300, 580), (110, 550)], [(90, 530), (370, 568), (553, 585), (450, 620), (330, 625), (100, 590)], [(70, 550), (330, 610), (465, 642), (360, 657), (250, 645), (60, 610)]]
SECOND = [[(50, 560), (270, 650), (387, 690), (280, 694), (170, 668), (40, 625)], [(20, 570), (210, 680), (338, 720), (230, 726), (130, 698), (10, 640)], [(-10, 580), (160, 710), (250, 760), (170, 760), (80, 716), (-25, 650)],
          [(-40, 590), (110, 740), (193, 785), (110, 784), (20, 726), (-60, 655)], [(-70, 590), (50, 755), (127, 808), (50, 802), (-30, 736), (-95, 655)], [(-100, 590), (0, 768), (72, 836), (0, 822), (-72, 744), (-130, 655)], [(-130, 590), (-50, 776), (10, 850), (-55, 826), (-116, 744), (-160, 650)], [(-160, 590), (-104, 770), (-60, 842), (-112, 816), (-158, 730), (-190, 640)]]
COVER = [[(20, 440), (250, 372), (440, 305), (370, 370), (230, 425), (40, 480)], [(10, 455), (280, 405), (445, 375), (380, 420), (240, 466), (20, 500)], [(0, 475), (240, 458), (415, 458), (330, 500), (190, 506), (0, 520)], [(-20, 490), (170, 500), (315, 525), (240, 548), (150, 546), (-10, 540)], [(-30, 500), (130, 535), (278, 562), (200, 582), (120, 578), (-30, 560)],
         [(-50, 505), (90, 560), (240, 610), (160, 622), (80, 606), (-40, 580)], [(-70, 510), (50, 590), (184, 660), (100, 660), (20, 630), (-70, 580)], [(-95, 515), (10, 620), (130, 692), (50, 690), (-30, 650), (-100, 590)], [(-120, 520), (-40, 640), (42, 722), (-30, 708), (-90, 660), (-130, 590)], [(-150, 525), (-90, 650), (-24, 734), (-86, 714), (-135, 660), (-165, 590)], [(-175, 535), (-140, 650), (-92, 734), (-142, 706), (-175, 650), (-195, 590)]]
SMALL = [[(-30, 440), (110, 385), (262, 372), (170, 425), (40, 470)], [(-40, 460), (110, 440), (250, 442), (150, 475), (20, 490)], [(-60, 480), (60, 490), (180, 505), (90, 524), (-20, 520)], [(-80, 490), (30, 530), (130, 566), (50, 574), (-50, 545)], [(-105, 500), (-20, 560), (70, 616), (0, 614), (-80, 570)], [(-130, 510), (-70, 590), (0, 656), (-60, 642), (-120, 590)], [(-165, 520), (-120, 600), (-66, 664), (-116, 644), (-160, 590)]]
FLASH = [([(415, 342), (470, 312), (512, 258), (568, 232), (618, 172), (690, 118)], 7.5), ([(300, 446), (360, 436), (470, 405), (490, 420), (532, 372), (600, 362), (650, 312), (760, 256)], 7.5), ([(330, 482), (400, 478), (470, 487), (532, 455), (596, 470), (680, 432)], 7), ([(280, 548), (370, 546), (412, 526), (520, 538)], 6), ([(190, 578), (256, 606), (322, 608), (430, 604)], 6), ([(180, 628), (240, 620), (290, 640), (390, 644)], 5),
         ([(150, 648), (215, 672), (250, 668), (320, 690)], 5), ([(110, 690), (170, 706), (190, 722), (270, 722)], 5), ([(20, 742), (62, 756), (80, 778), (110, 798)], 5)]


def add_wings(b):
    p = Plane(b); b.add("arm", tube([Plane.at(u, v, 0.0) for u, v in Plane.wx([(-200, 590), (-90, 560), (0, 505), (90, 440), (170, 372)])], [0.036, 0.03, 0.026, 0.022, 0.012]), DARK, "wing{s}", mirror=True)
    long = [(0, DARKDK), (0.36, OLIVEDK), (0.5, OLIVE), (0.585, "#8D7F2A"), (0.6, YELLOW), (0.85, PALE), (1, YELLOW)]
    for i, P in enumerate(HAND):
        t = P[2] if len(P) > 5 and i != 1 else P[1]; p.put("hand", P, 0.0016 * (i % 3) - 0.001 * (i == 1) * 4, 0.0095, long, (P[0], t))
    for i, P in enumerate(SECOND):
        p.put("second", P, 0.0016 * (i % 3) + 0.0004, 0.0085, [(0, DARKDK), (0.42, OLIVEDK), (0.62, OLIVE), (0.8, "#B3A02C"), (0.86, YELLOW), (1, PALE)], (P[0], P[2]))
    for i, P in enumerate(COVER):
        p.put("cover", P, 0.0012 * (i % 2), 0.0175, [(0, DARKDK), (0.5, DARK), (1, DARKLT)], (P[0], P[2]))
    for i, P in enumerate(SMALL):
        p.put("small", P, 0.0014 * (i % 2), 0.028, [(0, DARK), (0.6, DARKDK), (1, "#2E374A")], (P[0], P[2]))
    for P in ([(60, 430), (178, 330), (160, 400), (110, 450)], [(90, 420), (243, 316), (200, 390), (130, 440)]):       # two points at the wrist
        p.put("wrist", P, 0.0, 0.02, colour=DARKLT)
    for L, w in FLASH:
        P = np.array(L, float); W = w * np.interp(np.linspace(0, 1, len(P)), [0, 0.4, 1], [0.4, 1, 0.3]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
        p.put("flash", [tuple(a + n * h) for a, n, h in zip(P, N, W)] + [tuple(a - n * h) for a, n, h in list(zip(P, N, W))[::-1]], 0.0016, 0.0165, colour="#FFF9B0", glow=BOLT, surface="skin")


# ==== the tail ===============================================================================================================
def add_tail(b):
    """Two long streamers, each forked into two, black with a thread of light, that curl up in a yellow blade; short yellow-edged feathers over their roots."""
    up = unit(0.38, -0.35, 0.86)
    for i, (P, w) in enumerate((([(0.012, 0.115, 0.146), (0.03, 0.2, 0.108), (0.072, 0.31, 0.066), (0.135, 0.41, 0.062), (0.2, 0.485, 0.095), (0.232, 0.535, 0.158)], 0.0165), ([(0.012, 0.115, 0.14), (0.026, 0.2, 0.094), (0.054, 0.3, 0.066), (0.094, 0.4, 0.056), (0.14, 0.49, 0.07), (0.172, 0.555, 0.114)], 0.0165),
                                ([(-0.012, 0.115, 0.146), (-0.022, 0.2, 0.104), (-0.024, 0.31, 0.072), (-0.006, 0.41, 0.066), (0.024, 0.49, 0.084), (0.044, 0.545, 0.142)], 0.0165), ([(-0.012, 0.115, 0.14), (-0.034, 0.2, 0.092), (-0.064, 0.3, 0.068), (-0.082, 0.395, 0.06), (-0.078, 0.475, 0.078), (-0.066, 0.53, 0.108)], 0.0165))):
        n = 34; L = spline(P, n=n); t = np.linspace(0, 1, n); h = w * np.interp(t, [0, 0.12, 0.45, 0.66, 0.78, 0.9, 1], [0.55, 0.6, 0.62, 0.85, 1.35, 1.0, 0.02])
        N = np.tile(up, (n, 1)); shp, C = swell(L, N, h, np.interp(t, [0, 0.7, 1], [0.0075, 0.0068, 0.003]), [(0, DARKDK), (0.6, DARK), (0.76, DARK), (0.785, YELLOW), (0.92, PALE), (2, YELLOW)], tipcut=0.09, comb=0.0, m=7)
        b.add(f"stream{i}", shp, None, "tail", tint=C, fuse=False, surface="fur")
        for j, (a0, a1, amp) in enumerate(((0.14, 0.5, 0.0052), (0.44, 0.76, 0.0062))):
            q = np.linspace(a0, a1, 12); i0 = q * (n - 1); at = np.stack([np.interp(i0, np.arange(n), L[:, c]) for c in range(3)], 1); T = np.gradient(at, axis=0); S = np.cross(T, up); S /= np.linalg.norm(S, axis=1, keepdims=True); z = amp * np.array([-1, -0.2, 0.9, 0.1, -0.8, 0.3, 1.0, -0.3, -0.9, 0.2, 0.9, 0.3])[:, None]
            for f in (1, -1):
                b.add(f"thread{i}{j}{f}", outward(tube(at + S * z + up * f * (0.0052 if f > 0 else 0.0036), np.interp(np.linspace(0, 1, 12), [0, 0.3, 0.8, 1], [0.001, 0.0027, 0.0027, 0.001]), seg=6, per=1)), "#F3DE3E", "tail", fuse=False, surface="skin")
        for j, (a, s) in enumerate(((0.6, 1), (0.68, -1))):              # barbs where the blade begins
            k_ = int(a * (n - 1)); T = L[k_ + 1] - L[k_]; T /= np.linalg.norm(T); S = np.cross(T, up) * s; e = np.linspace(0, 1, 8); Q = L[k_] + S * h[k_] * 0.3 + (T * 0.92 + S * 0.42) * (0.042 * e)[:, None]; hh = 0.0062 * np.interp(e, [0, 0.4, 1], [0.8, 1, 0.03])
            b.add(f"barb{i}{j}", swell(Q, np.tile(up, (8, 1)), hh, hh * 0.4, [(0, DARK), (1, DARK)], comb=0, m=5)[0], DARK, "tail", fuse=False)
    for i, (x, L_, dn, c) in enumerate(((-0.95, 0.115, -0.62, 1), (0.95, 0.115, -0.62, 1), (-0.5, 0.15, -0.6, 1), (0.5, 0.15, -0.6, 1), (0.0, 0.17, -0.58, 1), (-0.7, 0.085, -0.5, 0), (0.7, 0.085, -0.5, 0), (-0.2, 0.1, -0.48, 0), (0.25, 0.1, -0.48, 0))):
        d = unit(x * 0.55, 1, dn); t = np.linspace(0, 1, 12); P = np.array([x * 0.02, 0.08, 0.158 + 0.006 * (c == 0)]) + d * (L_ * t)[:, None]; h = 0.0165 * np.interp(t, [0, 0.35, 0.75, 1], [0.7, 1, 0.72, 0.02])
        shp, C = swell(P, np.tile(unit(x * 0.35, 0.45, 0.85), (12, 1)), h, h * 0.3 + 0.0004, [(0, DARK), (0.35, DARK), (0.45, OLIVE), (0.55, YELLOW), (1, PALE)] if c else [(0, DARK), (0.7, DARKLT), (1, DARK)], tipcut=0.2 if c else 0, comb=0.12, m=7); b.add(f"rump{i}", shp, None, "tail", tint=C, fuse=False, surface="fur")


# ==== the talons =============================================================================================================
def add_legs(b):
    q = Bird(b.k, 0.40 * b.s, b.o); f = lambda *p: tuple(np.array(p) / 0.40)
    legs(q, (DARK, DARKLT), SHANK, CLAW, hip=f(0.034, 0.052, 0.142), knee=f(0.04, 0.062, 0.115), foot=f(0.043, 0.036, 0.09), r=0.0068 / 0.40, toes=0.036 / 0.40, thigh=0.0245 / 0.40, cuff=6)


ALMOND = [(-1.0, -0.42), (-0.5, 0.2), (0.1, 0.62), (0.7, 0.86), (1.0, 0.72), (0.98, 0.1), (0.6, -0.5), (0.0, -0.84), (-0.6, -0.8)]


def terawattrel(src, out):
    # the body is written at one size and set in a little smaller, so that the wings are the drawing's three body lengths
    k = Kit(src, coat="fur"); b = Bird(k); t = Bird(k, TRIM, (1 - TRIM) * np.array([0, -0.03, 0.2]))
    add_body(t); grown = add_head(t); tree = t.skin(0.0052)
    add_bolts(t, tree); add_wings(b); add_tail(b); add_legs(t)
    b.build(voxel=0.0048, smooth=3, band=0.004, wband=0.03)
    ease(k.ob, {"wing": 0.6, "tail": 0.6})
    n = unit(0.8, -0.58, 0.12); p = np.array(cast_on(tree, n, o=grown(HC + (0.03, -0.0225, 0.0045)))([0.0], [0.0], [0.0])[0])
    p = t.out(p); look = lambda u, v: ramp(np.hypot(u, v), [(0, "#FFFCD8"), (0.45, "#FFF27A"), (1, "#F2D22A")])
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.0178, 0.0128), ALMOND, look, DARK, "#F2DC3C", rim=INK, rimwide=1.36, glass=look, glow=BOLT, cut=(0.02, 0.5), lw=0.155)
    k.export(out)


if __name__ == "__main__":
    terawattrel(*args())
