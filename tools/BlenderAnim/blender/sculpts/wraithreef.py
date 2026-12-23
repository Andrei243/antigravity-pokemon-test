# Wraithreef (No. 2864 of our own, grown from Cursola) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/wraithreef.py -- <the export's Wraithreef.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2864-Wraithreef.jpg) and its three views: Cursola's cloud of dead coral
# grown into a crown of bleached antlers wider than it is tall, on a stem of twisted weed whose foot has shattered into
# floating shards; grey weed hangs in rags and swags from every bough; and in the fork of the antlers, what a player must see
# first, its core parted into three glowing spheres of pale violet, a wailing face in each. The spheres are half as large
# again as the drawing's, so that their faces are seen at the game's size.
# `rag` (a torn hanging cloth), `swag` (one slung between two places, dripping), `Boughs` (branches traced in a drawing's
# pixels, fused, their undersides shaded by the branch's own line) and `shard` are of use to others.
# Joints: body (0, 0, 0.429), a single bone: everything is on it. It hovers: its lowest shard is the export's lowest point.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, hull, sheet, srgb, unit, axes, inside, smoothstep, outward, spline, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
ex, so = sibling("excavabbit"), sibling("somnarna")
cutout = sibling("totemsight").cutout
states = sibling("raitenko").states
lick = sibling("kirinine").lick
brush = sibling("lelenui").brush

BONE, BONEL, BONED, MARK = "#C3C1C5", "#D5D4D8", "#978FAA", "#6D6680"
WEED, WEEDL, WEEDD = "#687067", "#929A8F", "#414844"
ROCK, ROCKL, ROCKD = "#373A40", "#565A62", "#202226"
ORB, ORBL, ORBD, GHOST, HOLLOW = "#C3B6F0", "#E9E4FC", "#8F7FD0", "#F3F1FD", "#4F4585"
GLOW = (0.46, 0.38, 0.75)
S, CX, FOOT = 0.76 / 885, 505, 960                                  # metres a pixel of the drawing, its middle and its lowest point


def at_px(x, y, d=0.0):
    """A place of the drawing: across, up, and d back from the plane it is drawn on, which leans away as it rises."""
    z = 0.101 + (FOOT - y) * S; return np.array([(x - CX) * S, 0.012 + d + 0.13 * max(z - 0.5, 0), z])


# ==== the antlers ==============================================================================================================
LEFT = [  # in pixels of the left half enlarged twice (from 40, 50): points, radii, how far back
    ([(860, 1000), (830, 870), (750, 790), (690, 740), (560, 705), (470, 680), (370, 610), (300, 500), (260, 400), (255, 300), (270, 210), (330, 130), (398, 62)], [40, 36, 38, 40, 40, 37, 34, 30, 25, 21, 19, 15, 4], 0.0),
    ([(262, 230), (255, 175), (262, 145)], [15, 11, 4], 0), ([(275, 400), (310, 330), (355, 295)], [16, 13, 4], -0.02), ([(290, 470), (225, 435), (195, 408)], [17, 14, 5], -0.012),
    ([(450, 690), (340, 660), (240, 610), (150, 550), (90, 470), (38, 348)], [31, 26, 23, 19, 14, 4], -0.02), ([(130, 545), (90, 530), (60, 522)], [14, 11, 4], -0.02), ([(105, 495), (120, 465), (125, 440)], [13, 10, 4], -0.02),
    ([(860, 780), (790, 670), (720, 610), (600, 580), (490, 545), (430, 480), (395, 410), (420, 320), (505, 245)], [28, 27, 24, 21, 21, 19, 16, 12, 4], 0.045), ([(405, 475), (365, 450), (335, 425)], [15, 11, 4], 0.045), ([(440, 470), (475, 410), (483, 372)], [16, 12, 4], 0.045), ([(590, 575), (578, 540), (572, 508)], [16, 11, 4], 0.045),
    ([(460, 670), (440, 600), (440, 540), (437, 478)], [22, 18, 14, 4], -0.018), ([(438, 560), (410, 520), (390, 500)], [14, 11, 4], -0.018),
    ([(550, 690), (525, 650), (510, 618)], [15, 11, 4], -0.02), ([(650, 700), (620, 665), (600, 642)], [15, 11, 4], -0.02), ([(740, 760), (700, 670), (684, 608)], [19, 15, 4], -0.03),
    ([(560, 720), (420, 730), (330, 750), (250, 728)], [24, 19, 15, 4], 0.03), ([(700, 750), (600, 770), (480, 820), (320, 815)], [26, 22, 18, 4], -0.045), ([(630, 765), (600, 795), (580, 815)], [14, 10, 4], -0.045),
    ([(820, 900), (720, 875), (670, 890), (635, 840)], [21, 16, 13, 4], -0.02), ([(770, 840), (690, 830), (635, 805)], [17, 13, 4], 0.02),
    ([(900, 960), (880, 800), (830, 640), (785, 520), (740, 430), (675, 370), (660, 318)], [30, 28, 25, 22, 19, 14, 4], 0.075), ([(755, 440), (780, 340), (820, 270), (865, 230)], [18, 15, 12, 4], 0.075), ([(800, 325), (835, 322), (858, 312)], [11, 9, 4], 0.075), ([(740, 410), (712, 340), (752, 285)], [15, 12, 4], 0.075),
    ([(800, 560), (690, 545), (630, 490), (590, 478)], [18, 14, 11, 4], 0.08), ([(645, 505), (638, 480), (635, 455)], [11, 9, 4], 0.08), ([(790, 520), (805, 485), (815, 460)], [13, 10, 4], 0.075)]
RIGHT = [  # and of the right half (from 500, 50)
    ([(10, 990), (60, 880), (170, 790), (260, 710), (420, 660), (560, 620), (680, 580), (735, 500), (750, 390), (745, 280), (700, 180), (650, 100), (570, 45)], [42, 42, 42, 40, 38, 36, 33, 30, 27, 23, 19, 15, 5], 0.0),
    ([(765, 340), (790, 240), (772, 152)], [17, 14, 4], 0.01), ([(730, 350), (690, 295), (645, 275)], [16, 12, 4], -0.018),
    ([(690, 595), (790, 530), (870, 470), (910, 400), (933, 315)], [25, 23, 19, 14, 4], -0.02), ([(850, 480), (848, 440), (848, 398)], [13, 10, 4], -0.02),
    ([(120, 820), (200, 690), (290, 590), (400, 510), (480, 440), (525, 370), (530, 290), (480, 190), (403, 110)], [32, 31, 29, 27, 24, 21, 18, 14, 4], 0.045), ([(530, 320), (550, 230), (525, 182)], [15, 12, 4], 0.045), ([(440, 475), (440, 370), (415, 272)], [18, 14, 4], 0.035), ([(438, 390), (420, 365), (405, 350)], [10, 8, 4], 0.035), ([(490, 450), (590, 390), (628, 310)], [18, 14, 4], 0.05),
    ([(340, 575), (420, 555), (478, 550)], [15, 12, 4], 0.03), ([(320, 575), (330, 520), (335, 470)], [16, 11, 4], 0.05),
    ([(530, 630), (580, 530), (615, 410)], [18, 14, 4], 0.02), ([(552, 600), (550, 540), (550, 480)], [13, 10, 4], 0.01), ([(585, 560), (640, 530), (645, 478)], [13, 10, 4], 0.02), ([(270, 720), (310, 640), (330, 560)], [22, 16, 4], -0.03),
    ([(410, 680), (520, 710), (640, 755), (730, 702)], [26, 22, 18, 4], -0.045), ([(420, 700), (445, 730), (458, 750)], [14, 10, 4], -0.045), ([(230, 760), (340, 780), (430, 800), (505, 768)], [22, 19, 15, 4], 0.03), ([(130, 850), (220, 860), (280, 870), (315, 822)], [22, 17, 13, 4], -0.03),
    ([(30, 960), (80, 780), (130, 620), (180, 540), (230, 470), (225, 380), (178, 300)], [29, 27, 25, 22, 18, 14, 4], 0.075), ([(185, 510), (165, 430), (92, 402)], [15, 12, 4], 0.08), ([(150, 580), (150, 510), (112, 452)], [15, 12, 4], 0.07), ([(195, 560), (240, 510), (285, 470), (310, 405)], [17, 14, 11, 4], 0.075), ([(285, 475), (275, 440), (268, 408)], [10, 8, 4], 0.075)]
FOOTCORAL = [  # what is left of the reef about its foot, in pixels enlarged twice (from 330, 490)
    ([(165, 520), (125, 420), (80, 360), (50, 288)], [24, 20, 16, 5], -0.03), ([(98, 385), (70, 382), (42, 388)], [13, 11, 5], -0.03), ([(110, 385), (122, 350), (126, 325)], [13, 10, 5], -0.03), ([(145, 480), (105, 465), (66, 440)], [16, 12, 5], -0.03),
    ([(345, 665), (300, 560), (245, 450), (205, 345)], [16, 22, 19, 5], -0.075), ([(248, 440), (262, 395), (266, 355)], [14, 11, 5], -0.075), ([(280, 530), (230, 480), (188, 438)], [17, 13, 5], -0.075),
    ([(385, 510), (425, 430), (470, 335), (525, 260), (548, 170)], [30, 38, 20, 15, 5], -0.07), ([(465, 345), (435, 300), (410, 282)], [14, 11, 5], -0.07), ([(520, 270), (555, 250), (580, 232)], [13, 10, 5], -0.07), ([(420, 420), (385, 380), (362, 362)], [19, 13, 5], -0.07), ([(440, 420), (490, 385), (515, 368)], [18, 13, 5], -0.07),
    ([(500, 425), (590, 415), (640, 392), (668, 378)], [22, 20, 14, 5], -0.02), ([(585, 425), (630, 470), (676, 482)], [17, 13, 5], -0.02), ([(240, 610), (190, 590), (190, 560)], [14, 14, 6], 0.02), ([(130, 560), (150, 610), (190, 640)], [8, 14, 6], 0.0)]
FOOTDARK = [([(175, 345), (188, 300), (150, 272)], [17, 14, 6], 0.04), ([(560, 400), (590, 340), (600, 285)], [18, 14, 6], 0.04), ([(575, 370), (610, 355), (628, 330)], [13, 11, 6], 0.04), ([(470, 260), (480, 215), (512, 180)], [16, 13, 6], 0.05), ([(470, 230), (460, 200), (455, 175)], [12, 10, 6], 0.05)]


class Boughs:
    """Branches traced in pixels: tubes to be fused, and the shade of their undersides worked out from their own lines."""

    def __init__(self, b):
        self.b, self.L, self.R, self.n, self.rs = b, [], [], 0, np.random.RandomState(12)

    def grow(self, rows, x0, y0, colour, fat=1.36, least=0.0082):
        for P, r, d in rows:
            Q = np.array([at_px(x0 + x / 2, y0 + y / 2, d) for x, y in P]); r = np.array(r) * S / 2 * fat; r = np.maximum(r, np.where(np.arange(len(r)) == len(r) - 1, 0.0042, least))
            m = (len(Q) - 1) * 3 + 1; L = spline(Q, n=m); R = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(r)), r); w = self.rs.uniform(-1, 1, (m, 4)); w[[0, -1]] = 0
            L = L + w[:, :3] * R[:, None] * 0.16; R = R * (1 + 0.13 * w[:, 3])                          # knuckled like coral
            self.b.add(f"bough{self.n}", tube(L, R, seg=12, per=3), colour, "body"); self.n += 1; F = spline(L, n=m * 4); self.L.append(F); self.R.append(np.interp(np.linspace(0, 1, m * 4), np.linspace(0, 1, m), R))

    def shade(self, on=("bough",)):
        L, R = np.vstack(self.L), np.concatenate(self.R); kd = KDTree(len(L))
        for i, p in enumerate(L.tolist()):
            kd.insert(p, i)
        kd.balance(); memo = {}
        def under(P):
            if "u" not in memo or len(memo["u"]) != len(P):
                j = np.array([kd.find(p)[1] for p in P.tolist()]); o = P - L[j]; memo["u"] = (o[:, 2] - 0.35 * o[:, 1]) / np.maximum(np.linalg.norm(o, axis=1), 1e-6)
            return memo["u"]
        self.b.paint(lambda P: 0.7 * smoothstep(0.1, -0.95, under(P)), BONED, on=list(on)); self.b.paint(lambda P: 0.8 * smoothstep(0.4, 0.95, under(P)), BONEL, on=list(on))


# ==== the weed =================================================================================================================
def cloth_tones(N, fold, wet):
    q = np.abs(N @ unit(0.35, -0.75, 0.5)) * 0.5 + 0.4 * fold + 0.15; return ramp(q, [(-0.3, WEEDD), (0.12, "#525A54"), (0.45, WEED), (0.95, WEEDL)]) * (1 - 0.25 * wet)[:, None]


def rag(b, name, P, w, seed, d=0.0, tongues=3, tear=0.33, nv=30, over=0.02):
    """A torn cloth hung over a bough: P its middle line from the bough down (pixels), w its breadth at the top and the
    bottom; its end torn into tongues of uneven length, its sides nicked, folds running down it."""
    rs = np.random.RandomState(seed); L = spline([at_px(x, y, d) for x, y in P], n=nv); L = np.vstack([L[0] + np.array([0, over, -0.03]), L[0] + np.array([0, over * 0.7, 0.004]), L[0] + np.array([0, 0.0, 0.0085]), L[1:] - np.array([0, over * 0.35, 0])]); m = len(L); v = np.linspace(0, 1, m)
    side = unit(1, 0.28, 0); W = np.interp(v, [0, 0.12, 0.4, 0.8, 1], [w[0] * 0.8, w[0], (w[0] + w[1]) / 2, w[1], w[1] * 0.8]) * S; nu = tongues * 8 + 1; u = np.linspace(-1, 1, nu); k = np.arange(nu) / 8.0; f = np.abs(k - np.floor(k) - 0.5) * 2; which = np.minimum(k.astype(int), tongues - 1)
    long = np.array([1.0 - 0.3 * rs.rand() for _ in range(tongues)]); long[rs.randint(tongues)] = 1.0; reach = long[which] - tear * (0.55 + 0.45 * rs.rand(tongues))[which] * f ** 1.3
    nick = 1 - 0.3 * np.clip(np.sin(v * 23 + seed) - 0.55, 0, 1) - 0.25 * np.clip(np.sin(v * 41 + 2 * seed) - 0.6, 0, 1); ph = rs.uniform(0, 6)
    G = np.zeros((nu, m, 3)); fold = np.zeros((nu, m))
    for i in range(nu):
        t = v * reach[i]; C = np.stack([np.interp(t, v, L[:, a]) for a in range(3)], 1); edge = np.where(np.abs(u[i]) > 0.8, nick, 1.0); fold[i] = np.sin(u[i] * 3.4 + ph + 1.6 * v); wave = 0.006 * np.sin(6 * v + ph + u[i])
        G[i] = C + side * (u[i] * np.interp(t, v, W) / 2 * edge * (1 - 0.35 * smoothstep(0.75, 1.0, v) * 0))[:, None] + np.array([0, 1.0, 0]) * (0.0062 * fold[i] * smoothstep(0.02, 0.3, v) + wave)[:, None]
        c = tongues_mid = (which[i] + 0.5) * 2 / tongues - 1; G[i] += side * ((c - u[i]) * smoothstep(0.68, 1.0, v) * 0.6 * W / 2)[:, None]                          # each tongue draws to a point
    V, F = sheet(lambda a, c: G, nu, m, 0.0085); N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); wet = np.tile(v, nu); q = cloth_tones(N.reshape(-1, 3), fold.ravel(), wet)
    b.add(name, outward((V, F)), None, "body", tint=np.clip(np.vstack([q, q * 0.92]), 0, 1), fuse=False, surface="leaf")


def swag(b, name, P, w, seed, d=0.0, drips=4, n=57):
    """Weed slung between two places, its lower edge torn into drips."""
    rs = np.random.RandomState(seed); L = spline([at_px(x, y, d + e) for x, y, e in P], n=n); t = np.linspace(0, 1, n); s = np.sin(math.pi * t) ** 0.6; k = t * drips * 1.0 + 0.2; f = 1 - np.abs(k - np.floor(k) - 0.5) * 2; h = 0.35 + 0.65 * rs.rand(drips + 2)[k.astype(int)]
    D = w * S * (0.42 + 0.35 * s) + w * S * 1.15 * h * f ** 2.6 * s; nv = 6; v = np.linspace(0, 1, nv); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); dn = np.array([0, 0, -1.0]) - T * (T @ np.array([0, 0, -1.0]))[:, None] * 0.75; dn /= np.linalg.norm(dn, axis=1, keepdims=True)
    G = L[:, None] + dn[:, None] * (D[:, None] * v[None])[..., None] + np.array([0, 1.0, 0]) * (0.007 * np.sin(v * 5 + 6 * t[:, None]))[..., None]; V, F = sheet(lambda a, c: G, n, nv, 0.0085); N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    q = cloth_tones(N.reshape(-1, 3), np.sin(v * 5 + 6 * t[:, None]).ravel(), np.tile(v, n)); b.add(name, outward((V, F)), None, "body", tint=np.clip(np.vstack([q, q * 0.92]), 0, 1), fuse=False, surface="leaf")


def add_weed(b):
    for i, (P, w, sd, d, k) in enumerate((([(250, 447), (240, 560), (232, 690), (247, 806)], (66, 52), 3, -0.06, 3), ([(284, 450), (290, 560), (300, 712)], (40, 40), 8, -0.05, 2), ([(118, 316), (116, 430), (143, 596)], (36, 34), 5, -0.035, 2), ([(136, 322), (166, 430), (190, 556)], (28, 30), 6, -0.03, 2),
                                          ([(190, 412), (206, 480), (222, 545)], (34, 36), 14, 0.055, 2), ([(806, 408), (796, 540), (806, 686)], (62, 52), 21, -0.06, 3), ([(836, 408), (838, 500), (830, 600)], (38, 34), 23, -0.05, 2), ([(912, 291), (918, 420), (905, 553)], (40, 32), 25, -0.035, 2), ([(888, 300), (893, 380), (893, 425)], (22, 22), 27, -0.02, 1), ([(786, 350), (792, 410), (792, 470)], (28, 26), 29, 0.055, 2))):
        rag(b, f"rag{i}", P, w, sd, d, k)
    swag(b, "swag0", [(284, 456, -0.055), (320, 530, -0.05), (380, 572, -0.03), (440, 566, 0.0), (482, 540, 0.02)], 40, 4); swag(b, "swag1", [(296, 450, -0.05), (345, 512, 0.0), (400, 534, 0.03), (446, 520, 0.03)], 34, 7, drips=3)
    swag(b, "swag2", [(570, 500, 0.02), (620, 528, 0.04), (690, 526, 0.04), (745, 470, 0.045), (780, 350, 0.055)], 38, 9, drips=4); swag(b, "swag3", [(562, 510, 0.0), (612, 560, -0.02), (690, 578, -0.04), (752, 520, -0.055), (800, 420, -0.055)], 44, 11)
    # the stem: weed wound tight round what is left of the reef
    for i in range(6):
        q0 = 2 * math.pi * i / 6; t = np.linspace(0, 1, 12); a = q0 + 2.5 * t + 0.25 * math.sin(i * 2.1) * t; r = np.interp(t, [0, 0.35, 0.7, 1], [0.04, 0.032, 0.043, 0.056]); c = np.stack([np.interp(t, [0, 1], [0.008, 0.0]), np.full(12, 0.012), np.interp(t, [0, 1], [0.5, 0.293])], 1)
        P = c + np.stack([np.cos(a) * r, np.sin(a) * r * 0.95, 0 * t], 1); w = np.interp(t, [0, 0.15, 0.6, 0.85, 1], [0.014, 0.025, 0.0275, 0.024, 0.004]); V, F = outward(tube(P, w, seg=12, per=3)); C = ex.lit(V, F, (WEEDD, WEED, WEEDL)); g = 0.5 + 0.5 * np.sin(np.arctan2(V[:, 1] - 0.012, V[:, 0]) * 5 + V[:, 2] * 60)
        b.add(f"wind{i}", (V, F), None, "body", tint=np.clip(C * (0.86 + 0.14 * g)[:, None], 0, 1), fuse=False, surface="leaf")


def shard(b, name, p, d, L, w, tones, seed, thick=0.55, bone="body"):
    """A splinter of the reef: a rough flat-faced piece, long along d."""
    rs = np.random.RandomState(seed); d = unit(*d); x = unit(*np.cross(d, unit(0.3, -0.9, 0.1))); y = np.cross(d, x); P = []
    for t, r in ((-1, 0.12), (-0.62, 0.75), (-0.1, 1.0), (0.4, 0.8), (0.8, 0.42), (1, 0.05)):
        for q in np.arange(4) * math.pi / 2 + rs.uniform(-0.45, 0.45, 4):
            P.append(np.array(p, float) + d * L / 2 * (t + rs.uniform(-0.08, 0.08)) + (x * math.cos(q) + y * math.sin(q) * thick) * w / 2 * r * rs.uniform(0.75, 1.15))
    V, F = hull(np.array(P)); C = np.zeros_like(V)
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); C[f] = ramp(float(unit(*n) @ unit(0.25, -0.55, 0.8)), [(-0.7, tones[0]), (0.05, tones[1]), (0.8, tones[2])])
    b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="shell")


def add_foot(b):
    z3 = lambda x, y, d=0.0: at_px(330 + x / 2, 490 + y / 2, d); DK, WH = (ROCKD, ROCK, ROCKL), (BONED, BONE, BONEL); k = S / 2
    for i, (x, y, d, dx, dz, L, w) in enumerate(((185, 500, -0.02, 0.25, -1, 230, 120), (265, 580, -0.03, 0.4, -1, 170, 120), (345, 580, -0.045, 0.45, -1, 150, 70), (330, 420, 0.0, 0.1, -1, 190, 140), (410, 520, -0.03, -0.1, -1, 130, 95), (500, 430, 0.01, 0.35, -1, 220, 130), (585, 520, -0.015, 0.35, -1, 240, 85), (250, 440, 0.05, 0.1, -1, 220, 140), (420, 460, 0.055, 0.05, -1, 230, 150), (540, 470, 0.05, 0.3, -1, 190, 110), (330, 560, 0.05, -0.1, -1, 170, 100))):
        shard(b, f"rock{i}", z3(x, y, d), (dx, 0.0, dz), L * k, w * k * 1.1, DK, 40 + i, 0.8)
    for i, (x, y, d, dx, dz, L, w, t) in enumerate(((190, 730, 0.0, 0.5, -1, 160, 62, WH), (295, 745, -0.04, 0.62, -1, 230, 78, DK), (490, 630, -0.05, -0.42, -1, 220, 78, WH), (622, 700, 0.0, -0.4, -1, 140, 56, WH), (440, 590, 0.0, 0.2, -1, 66, 44, DK), (546, 690, 0.02, -0.2, -1, 62, 40, DK), (395, 760, 0.05, 0.3, -1, 170, 66, WH), (520, 790, 0.045, -0.25, -1, 140, 56, DK), (368, 868, 0.0, 0.3, -1, 58, 40, DK), (462, 905, -0.02, 0.4, -1, 76, 36, WH))):
        shard(b, f"chip{i}", z3(x, y, d), (dx, 0.1, dz), L * k, w * k * 1.15, t, 70 + i, 0.6)
    for i, (P, r) in enumerate(((((340, 560), (330, 680), (400, 760), (420, 850)), 0.0145), (((500, 520), (520, 640), (478, 740), (500, 850)), 0.013))):       # the ghost's own light, running out between the shards
        Q = [z3(x, y, 0.012) for x, y in P]; V, F = lick(Q, [r, r * 1.05, r * 0.7, 0.0015], (0.4, -0.9, 0), 0.6); b.add(f"wisp{i}", (V, F), None, "body", tint=ramp(np.clip((Q[0][2] - V[:, 2]) / (Q[0][2] - Q[-1][2]), 0, 1), [(0, ORBL), (0.5, ORB), (1, ORBD)]), fuse=False, glow=GLOW)


# ==== the three spheres ===========================================================================================================
R = 0.061
ORBS = [((-0.06, -0.08, 0.57), (0.12, -1, 0.06), -9), ((0.066, -0.076, 0.598), (0.62, -1, 0.05), 12), ((0.0, -0.022, 0.674), (0.36, -1, 0.02), -7)]


def add_orbs(b):
    for i, (c, n, _) in enumerate(ORBS):
        b.add(f"orb{i}", ell(c, (R, R, R)), ORB, "body", surface="skin")
        V, F = outward(ell(c, (R + 0.0045,) * 3)); o = (V - np.array(c)) / (R + 0.0045); f = o @ unit(*n); w = 0.5 + 0.5 * np.sin(o[:, 0] * 7 + 3 * np.sin(o[:, 2] * 5 + i) + 2 * o[:, 1])
        C = ramp(f + 0.06 * w, [(-1, ORBD), (-0.25, "#9E8FDA"), (0.3, "#B4A6EA"), (0.62, ORB), (0.86, ORBL), (1.0, GHOST)]); g = o @ unit(-0.1, -0.62, 0.78); C = C + (srgb("#FFFFFF") - C) * (0.95 * smoothstep(0.945, 0.965, g))[:, None]
        b.add(f"glass{i}", (V, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, glow=GLOW, surface="skin")
    b.add("cradle", ell((0, -0.02, 0.57), (0.05, 0.04, 0.05)), BONED, "body", surface="shell")


def tilted(f, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return lambda u, v, l, a=f.at: a(np.asarray(u) * c - np.asarray(v) * s, np.asarray(u) * s + np.asarray(v) * c, np.asarray(l) + 0.0052)


def add_faces(b, tree):
    """The wailing mouth of each, and the dark that drifts in its glass; the eyes are laid in their five states."""
    F_ = []
    for i, (c, n, roll) in enumerate(ORBS):
        n = unit(*n); f = so.Face(tree, np.array(c) + n * R, n); f.at = tilted(f, roll); F_.append(f); o = lambda x, y, r, h, m=14: [(x + r * math.cos(q), y + h * math.sin(q)) for q in np.linspace(0, 2 * math.pi, m, endpoint=False)]
        M = [(-0.0065, -0.0135), (0.0, -0.0115), (0.0065, -0.0135), (0.0108, -0.0225), (0.0098, -0.033), (0.0, -0.039), (-0.0098, -0.033), (-0.0108, -0.0225)]
        b.add(f"wail{i}", cutout(f.at, [tuple(q) for q in spline([(*q, 0) for q in M], per=3, closed=True)[:, :2]], 0.0032, 0.005, 0.012), HOLLOW, "body", fuse=False, glow=(0.08, 0.06, 0.46))
        for j, (P, w) in enumerate((([(-0.034, 0.004), (-0.036, -0.01), (-0.027, -0.027), (-0.019, -0.035)], 0.0052), ([(0.034, 0.012), (0.037, -0.004), (0.031, -0.02), (0.021, -0.03)], 0.0048))):
            b.add(f"drift{i}_{j}", cutout(f.at, brush(P, w, 14), 0.0026, 0.004, 0.014), "#A497DE", "body", fuse=False, glow=GLOW)
    return F_


def wraithreef(src, dst):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_orbs(b); tree = b.skin(0.006, 3); F_ = add_faces(b, tree)
    b.build(voxel=0.006, smooth=3, band=0.004, wband=0.05)
    E = [(0.0, 1.0), (0.6, 0.82), (0.92, 0.2), (0.85, -0.5), (0.35, -1.0), (-0.35, -0.95), (-0.85, -0.45), (-0.9, 0.25), (-0.55, 0.85)]; h = (0.0156, 0.0178)
    def lay(state):
        for i, f in enumerate(F_):
            for s, nm in ((1, "R"), (-1, "L")):
                g = so.Face.__new__(so.Face); g.n, g.p, g.x, g.y = f.n, f.p + f.x * 0.0198 * s + f.y * 0.0075, f.x * s, f.y; g.at = lambda u, v, l, s=s, f=f: f.at(np.asarray(u) * s + 0.0198 * s, np.asarray(v) + 0.0075, l)
                O = [(u * h[0], (v - 0.3 * u) * h[1]) for u, v in spline([(*q, 0) for q in E], per=3, closed=True)[:, :2]]
                so.eye(b, g, f"eye{i}{nm}", state, [(O, HOLLOW, (0.08, 0.06, 0.46), 0.0034)], h, HOLLOW, brow=(0.25, 0.55), bone="body", line=0.3, fine=0.012)
    states(b, lay)
    # the antlers, a mesh of their own
    g = Boughs(b); g.grow(LEFT, 40, 50, BONE); g.grow(RIGHT, 500, 50, BONE); g.grow(FOOTCORAL, 330, 490, BONE, fat=1.2, least=0.0082)
    for P, r, d in (([(512, 580), (508, 530), (528, 492), (548, 470)], [20, 16, 11, 4], -0.075), ([(508, 530), (490, 505), (484, 482)], [13, 10, 4], -0.075), ([(505, 600), (505, 540), (508, 480)], [40, 38, 30], 0.02)):          # what cradles the spheres
        g.grow([([(x * 2, y * 2) for x, y in P], r, d)], 0, 0, BONE)
    n = g.n; g.grow(FOOTDARK, 330, 490, ROCK, fat=1.2, least=0.0082)
    for p in k.parts:
        if p["name"].startswith("bough") and int(p["name"][5:]) >= n:
            p["name"] = "dark" + p["name"]
    g.shade(); add_weed(b); add_foot(b)
    b.build(name="reef", voxel=0.0066, smooth=2, band=0.004, wband=0.05)
    k.export(dst)


if __name__ == "__main__":
    wraithreef(*args())
