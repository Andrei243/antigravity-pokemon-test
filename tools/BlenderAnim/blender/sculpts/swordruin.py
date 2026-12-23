# Swordruin (No. 3002 of our own, grown from Chien-Pao) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/swordruin.py -- <the export's Swordruin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/3002-Swordruin.jpg) and the side view of its three-view sheet, whose
# pixels every place here is written in: the white leopard of ruin grown into a great maned cat the colour of slate, rimed
# with frost. Its two sword fangs are ice now, and two more blades, broken and hung with icicles, stand out of its shoulders
# through a cape of frosted fur: those a player must see first. Its eyes are lit in masks of ice, the seal burns on its brow.
# For others: `icy` (a blade of ice from its outline in pixels, thin at its edge and rimed there), `Coat` (combed locks that
# lie on a skin by the sheet's pixels), `mark` (a line of any widths cast on a skin).
# Joints: body (0, 0, 0.445), head (0, -0.229, 0.572), tail (0, 0.27, 0.456), leg (0.099, -0.177, 0.36), hind (0.099, 0.198, 0.36).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
Limb, ramp, Bird, cutout, so, ex, tone, tress, build_worn = ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone, ho.tress, ho.build_worn
co = sibling("cobaltarch"); sheetblade, distance, loft = co.sheetblade, co.distance, co.loft
beast_paw = sibling("raitenko").beast_paw
brush = sibling("lelenui").brush
noise = sibling("borealosaur").noise
ease = sibling("aurelias").ease

COAT, SHADE, LIGHT = "#30394C", "#232B3B", "#3F4B62"
SOCK, PAW, MUZZLE = "#465A71", "#50667F", "#687F95"
DARKFUR = [(0, "#262E3F"), (0.55, "#30394C"), (0.88, "#40506A"), (1, "#6C8CA3")]
RIMED = [(0, "#283144"), (0.5, "#354258"), (0.8, "#55708A"), (1, "#94B8C8")]
FROST = [(0, "#344158"), (0.4, "#465B73"), (0.75, "#6C8DA3"), (1, "#ADD0DC")]
ICE = [(0, "#C4E4EC"), (0.16, "#A6CEDC"), (0.45, "#7CA6BA"), (1, "#5A8299")]
CLAW, NOSE, INK, MASK = "#A9D0DE", "#1D2432", "#141A26", "#5C87A0"
SEAL, SEALG = "#FF4A55", "#FF3C48"
Q = 0.00174


class Side:
    """The sheet's side view as places."""
    q = Q

    def __call__(self, X, Y, x=0.0):
        return np.array([x * Q, (664 - X) * Q, (648 - Y) * Q])


class Head:
    """The same for the head, made larger about the nape."""
    q = Q * 1.3
    NX, NY = 868, 306

    def __call__(self, X, Y, x=0.0):
        return S(self.NX, self.NY) + np.array([x, self.NX - X, self.NY - Y]) * self.q


S, H = Side(), Head()
TRUNK = Limb(S, [(520, 398, 46, 0, 42), (552, 398, 68, 0, 60), (615, 406, 76, 0, 65), (680, 405, 89, 0, 70), (742, 386, 98, 0, 78), (792, 374, 110, 0, 82), (832, 366, 96, 0, 68)], ref=(0, 0, 1))
NECK = Limb(S, [(770, 318, 88, 0, 66), (822, 304, 80, 0, 62), (872, 312, 58, 0, 52)], ref=(0, 0, 1))
FORE = Limb(S, [(772, 390, 66, 50, 46), (768, 455, 53, 62, 41), (772, 512, 41, 68, 35), (785, 560, 30, 72, 28), (797, 602, 26, 74, 26), (801, 622, 27, 74, 28)])
HIND = Limb(S, [(556, 398, 66, 46, 46), (556, 448, 58, 60, 42), (542, 494, 43, 67, 35), (518, 540, 28, 70, 26), (517, 584, 23, 71, 23), (526, 620, 24, 71, 25)])
SKULL = Limb(H, [(852, 312, 42, 0, 44), (876, 308, 45, 0, 54), (902, 311, 39, 0, 51), (922, 318, 33, 0, 43), (942, 332, 24, 0, 31), (957, 339, 18, 0, 24)], ref=(0, 0, 1))


def add_body(b):
    b.add("trunk", TRUNK.shape(30), COAT, "body"); b.add("neck", NECK.shape(26), COAT, "head")
    b.add("fore", FORE.shape(22), COAT, "leg{s}", mirror=True); b.add("hind", HIND.shape(22), COAT, "hind{s}", mirror=True)
    b.paint(lambda P: 0.7 * inside(P[:, 2] - 0.36 - 0.03 * np.sin(11 * P[:, 1]), 0.04), SHADE, on=["trunk"])
    b.paint(lambda P: 0.5 * smoothstep(0.5, 0.6, P[:, 2]), LIGHT, on=["trunk"])
    b.paint(lambda P: 0.85 * smoothstep(0.25, 0.06, P[:, 2] + 0.012 * np.sin(70 * P[:, 1]) * np.sin(60 * P[:, 0])), SOCK, on=["fore", "hind"])
    beast_paw(b, "fpaw", "leg{s}", PAW, CLAW, S(812, 648, 73) * (1, 1, 0), (0.063, 0.07, 0.04), claws=1.35)
    beast_paw(b, "hpaw", "hind{s}", PAW, CLAW, S(546, 648, 72) * (1, 1, 0), (0.056, 0.064, 0.036), claws=1.25)
    L = [S(*p) for p in TAIL]; b.add("tail", tube(L, [r * Q for r in (24, 21, 20, 21, 22, 20, 14)], seg=16), COAT, "tail")
    e = L[-1]; b.paint(lambda P: 0.9 * smoothstep(0.19, 0.03, np.linalg.norm(P - e, axis=1)), "#6C8DA3", on=["tail"])


TAIL = [(526, 372, 0), (503, 440, 4), (484, 505, 16), (450, 540, 34), (420, 520, 50), (412, 472, 60), (426, 436, 66)]


def add_skull(b):
    b.add("skull", SKULL.shape(28), COAT, "head")
    b.add("bridge", ell(H(934, 313), (0.03, 0.056, 0.022), rot=(-32, 0, 0)), COAT, "head")
    b.add("pad", ell(H(946, 346, 14), (0.043, 0.047, 0.036), rot=(0, 0, 10)), MUZZLE, "head", mirror=True)
    b.add("ridge", ell(H(917, 287, 21), (0.034, 0.03, 0.013), rot=(-24, 24, -14)), COAT, "head", mirror=True)
    b.add("chin", ell(H(928, 388), (0.036, 0.042, 0.019), rot=(10, 0, 0)), MUZZLE, "head")
    b.add("gap", ell(H(926, 370), (0.034, 0.042, 0.022)), INK, "head")
    b.add("cheek", ell(H(886, 332, 36), (0.036, 0.055, 0.056)), COAT, "head", mirror=True)
    for s in (1, -1):                                                    # an ear: broad at its root, cupped, its point rounded
        r, t = H(874, 276, 35 * s), H(858, 238, 58 * s); d = unit(*(t - r)); f = unit(0.55 * s, -0.8, 0.2); f = unit(*(f - d * (f @ d))); x = np.cross(d, f)
        g = lambda k: r + (t - r) * k
        b.add(f"ear{s}", loft([(g(-0.2), x, f, 0.032, 0.02), (g(0.3), x, f, 0.031, 0.016), (g(0.7), x, f, 0.02, 0.011), (g(1.0), x, f, 0.006, 0.006)], seg=14), COAT, "head")
        V, F = hull([g(k) + x * w * q + f * h for k, w, h in ((0.0, 0.018, 0.017), (0.35, 0.019, 0.0165), (0.72, 0.0095, 0.0125), (0.92, 0.002, 0.008)) for q in (1, -1)] + [g(0.3) - f * 0.004])
        b.add(f"earin{s}", (V, F), "#151B28", "head", fuse=False, surface="skin")


# ==== the face ================================================================================================================
EYE_AT, EYE_N = (23, 925, 306), unit(0.5, -0.85, 0.14)


def mark(b, name, at, line, w, colour, bone, lift=0.0035, n=12, glow=None, surface="fur", mirror=False):
    b.add(name, cutout(at, brush(line, w, n), lift, 0.0065, 0.03), colour, bone, fuse=False, glow=glow, surface=surface, mirror=mirror)


def add_face(b, tree):
    V, F = hull([H(X, Y, x * s) for X, Y, x in ((950, 325, 10), (962, 323, 15), (972, 331, 12), (976, 338, 4), (971, 348, 3), (955, 336, 12)) for s in (1, -1)], 4.0)
    b.add("nose", (V, F), None, "head", tint=tone(V, F, (NOSE, "#35425A", "#0E121B")), fuse=False, surface="skin")
    for s in (1, -1):
        L = [np.array(tree.find_nearest(Vector(H(X, Y, x * s)))[0]) for X, Y, x in ((974, 346, 0.5), (972, 360, 2), (960, 371, 14), (942, 374, 28), (922, 368, 38))]
        b.add(f"lip{s}", outward(tube(spline(L, n=14), np.interp(np.linspace(0, 1, 14), [0, 0.6, 1], [0.0032, 0.0046, 0.003]), seg=6, per=1)), INK, "head", fuse=False)
        for i, (X, x, l) in enumerate(((963, 4, 14), (961, 11, 17), (954, 18.5, 14))):          # the row of teeth between the fangs
            p, w = H(X, 358, x * s), 0.0062; b.add(f"tooth{s}{i}", hull([p + (w, 0, 0), p + (-w, 0, 0), p + (0, -0.006, 0), p + (0, 0.006, 0), p - (0, -0.003, l * H.q)]), "#D5E4EA", "head", fuse=False, surface="shell")
            q = H(X - 5, 385, x * 0.95 * s); b.add(f"under{s}{i}", hull([q + (w, 0, 0), q + (-w, 0, 0), q + (0, -0.005, 0), q + (0, 0.005, 0), q + (0, -0.002, l * 0.62 * H.q)]), "#B7CBD4", "head", fuse=False, surface="shell")
    # the masks of ice the eyes look out of: a brow and a fin of it, swept out to three points
    for s in (1, -1):
        f = so.Face(tree, H(EYE_AT[1], EYE_AT[2], EYE_AT[0]), EYE_N, s)
        O = np.array([(-0.036, -0.02), (-0.03, 0.006), (-0.012, 0.022), (0.012, 0.034), (0.03, 0.05), (0.036, 0.028), (0.058, 0.026), (0.051, 0.006), (0.066, -0.008), (0.048, -0.018), (0.046, -0.038), (0.026, -0.027), (0.0, -0.03), (-0.018, -0.026)])
        P, F = cutout(f.at, O, 0.0036, 0.008, 0.012); d = P - f.p; r = np.hypot(d @ f.x / 0.055, d @ f.y / 0.042)
        b.add(f"mask{s}", (P, F), None, "head", tint=ramp(r + 0.12 * noise(P, 0.4, 3), [(0.3, "#8FC0D2"), (0.62, MASK), (0.95, "#3B546B")]), fuse=False, surface="shell")
    # the seal on its brow
    q = 0.00132; f = so.Face(tree, H(910, 284), unit(0, -0.7, 0.71), 1); at = f.at
    for i, (L, w) in enumerate((([(828, 368), (845, 371), (851, 386), (866, 398), (877, 424)], 8.5), ([(892, 364), (888, 386), (873, 398)], 8.5), ([(846, 364), (862, 354), (882, 360)], 7.5), ([(847, 326), (861, 341), (863, 355)], 7), ([(824, 346), (841, 357)], 7), ([(890, 343), (878, 353)], 6.5), ([(850, 396), (861, 409)], 6), ([(899, 384), (893, 401)], 6))):
        mark(b, f"seal{i}", at, [((x - 866) * q, (376 - y) * q) for x, y in L], w * q * 0.86, SEAL, "head", 0.004 + 0.0003 * i, glow=SEALG, surface="skin")
    ring = [(0.0085 * math.cos(t), 0.0085 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    b.add("sealring", cutout(at, ring, 0.0035, 0.006, 0.02), SEAL, "head", fuse=False, glow=SEALG, surface="skin"); b.add("sealeye", cutout(at, [(x * 0.42, y * 0.42) for x, y in ring], 0.0052, 0.004, 0.02), "#2A2030", "head", fuse=False, surface="skin")


# ==== the ice =================================================================================================================
def icy(b, name, at_px, normal, outline, thick, bone, edge=0.0022, px=11.0, fine=24.0, stops=ICE, seed=0, dark=0.22):
    """A blade of ice from its outline in pixels: at_px(X, Y) its middle plane, normal its side; pale and thin along its
    broken edge, clouded within."""
    O = np.array(outline, float); at = sheetblade(at_px, normal, O, thick, edge, px)
    V, F = cutout(at, O, 1.0, 2.0, fine); m = len(V) // 2
    o, ex_, ey = at_px(0, 0), at_px(1, 0) - at_px(0, 0), at_px(0, 1) - at_px(0, 0); A = np.stack([ex_, ey], 1); uv = np.linalg.lstsq(A, (V - o).T, rcond=None)[0].T
    g = distance(uv, O); C = ramp(np.clip(g / (px * 1.5), 0, 1) ** 0.9 + 0.16 * noise(V, 0.35, seed), stops) * (1 - dark * np.clip(noise(V, 0.55, seed + 3), 0, 1))[:, None]
    n = V @ unit(*normal) - (np.array([at_px(*q) for q in uv]) @ unit(*normal)); C *= np.where(np.abs(n) < thick * 0.4, 1.06, 1.0)[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="shell")


GREAT = [(604, 122), (634, 158), (664, 192), (700, 222), (738, 249), (764, 264), (779, 272), (774, 244), (794, 268), (805, 292), (811, 276), (825, 308), (838, 344), (847, 388), (828, 366), (812, 346), (794, 332), (770, 322), (744, 314), (718, 302), (711, 282), (697, 276), (684, 261), (668, 246), (660, 266), (652, 242), (640, 220), (634, 238), (629, 214), (620, 200), (618, 210), (611, 176)]
FANG = [(909, 352), (913, 342), (926, 342), (931, 352), (931, 390), (926, 420), (929, 432), (918, 458), (914, 474), (909, 470), (896, 500), (902, 458), (907, 430), (905, 408), (909, 398)]


def add_ice(b):
    for s, a in ((1, 60), (-1, 60)):             # swept well out to the sides, or the far one is a pole to both of the game's cameras
        a = math.radians(a); back = np.array([math.sin(a) * s, math.cos(a), 0]); o = S(828, 368, 88 * s); up = unit(0.1 * s, 0, 1); n = unit(*np.cross(back, up)) * s
        icy(b, f"great{s}", lambda X, Y, o=o, back=back, up=up: o + (828 - X) * Q * 0.82 * back + (368 - Y) * Q * up, n, GREAT, 0.0165, "body", seed=5 + s)
        c, w = math.cos(math.radians(38)), math.sin(math.radians(38)); fr = np.array([w * s, -c, 0]); p0 = H(922, 348, 25 * s)       # a fang, its broad side half ahead
        icy(b, f"fang{s}", lambda X, Y, p0=p0, fr=fr, s=s: p0 + (X - 920) * H.q * 0.96 * np.array([-0.72 * s, -0.69, 0]) + np.array([0.02 * s, 0, 1.0]) * (350 - Y) * H.q * 0.97, unit(0.69 * s, -0.72, 0), FANG, 0.0125, "head", px=7.0, fine=16.0, seed=9 + s)


# ==== the fur =================================================================================================================
class Coat:
    """Broad combed locks laid on both flanks by the sheet's pixels: each lies on the skin and lifts at its end alone."""

    def __init__(self, b, skin, place, seed=1):
        self.b, self.skin, self.S, self.rs, self.n = b, skin, place, np.random.RandomState(seed), 0

    def side(self, X, Y, s, reach=0.45):
        p = self.S(X, Y); h = self.skin.ray_cast(Vector((reach * s, p[1], p[2])), Vector((-s, 0, 0))); return np.array(h[0]) if h[0] is not None else np.array(self.skin.find_nearest(Vector(self.S(X, Y, 40 * s)))[0])

    def fall(self, name, p, d, L, w, stops, bone, flick=0.02, thick=0.17, ridges=3):
        P, N = [], None
        for i in range(6):
            t = i / 5; h = self.skin.find_nearest(Vector(p)); m = np.array(h[1]) if N is None else unit(*(np.array(h[1]) * 0.45 + N * 0.55)); N = m; d = unit(*(d - m * (d @ m)))
            P.append(np.array(h[0]) + m * (w * 0.05 * min(t * 4, 1) - 0.012 * (1 - t) ** 3 + flick * 1.25 * max(t - 0.4, 0) ** 1.5 / 0.46)); p = np.array(h[0]) + d * L / 5
        face = np.array(self.skin.find_nearest(Vector(P[2]))[1]); k = self.n; self.n += 1; h = thick / 2
        tress(self.b, f"{name}{k}", P, [w * 0.34, w * 0.5, w * 0.47, w * 0.34, w * 0.17, 0], [w * h, w * h * 1.1, w * h * 1.1, w * h * 0.9, w * h * 0.55, 0], bone, stops=stops, ridges=ridges, face=face, n=11, m=12, seed=1.7 * k, deep=0.12)

    def lay(self, name, X, Y, dx, dy, L, w, bone, stops=DARKFUR, flick=0.02, both=True, out=0.12):
        r = self.rs
        for s in ((1, -1) if both else (1,)):
            self.fall(name, self.side(X + r.uniform(-4, 4), Y + r.uniform(-4, 4), s), np.array([out * s, -dx, -dy]), L * r.uniform(0.9, 1.14), w, stops, bone.format(s="R" if s > 0 else "L"), flick)

    def ridge(self, name, X, x, d, L, w, bone, stops=DARKFUR, flick=0.04, top=0.95, thick=0.3):
        p = self.S(X, 0, x); h = self.skin.ray_cast(Vector((p[0], p[1], top)), Vector((0, 0, -1)))
        self.fall(name, np.array(h[0]), np.array(d, float), L, w, stops, bone, flick, thick)


def add_fur(b, skin):
    c = Coat(b, skin, S, 3002)
    # rump and haunch
    for X, Y, L, w in ((548, 395, 0.13, 0.055), (580, 350, 0.13, 0.058), (540, 350, 0.12, 0.052), (530, 420, 0.13, 0.05), (526, 380, 0.12, 0.05), (600, 330, 0.12, 0.055)):
        c.lay("rump", X, Y, -0.75, 0.65, L, w * 0.8, "body", RIMED, flick=0.034)
    # the mane: down the withers, then forward to the nape, the last laid first; its ends rimed
    for X, Y, L, w in ((700, 340, 0.17, 0.07), (722, 300, 0.18, 0.072), (736, 380, 0.16, 0.066), (768, 285, 0.19, 0.074), (806, 262, 0.18, 0.074), (846, 266, 0.16, 0.068)):
        c.lay("mane", X, Y, -0.86, 0.46, L, w, "body" if X < 790 else "head", RIMED if X in (736, 768, 846) else DARKFUR, flick=0.034)
    for X, x, L in ((690, 0, 0.15), (715, 22, 0.16), (715, -22, 0.16), (745, 0, 0.18), (772, 26, 0.18), (772, -26, 0.18), (800, 0, 0.18), (824, 26, 0.17), (824, -26, 0.17), (846, 0, 0.16), (866, 20, 0.13), (866, -20, 0.13)):
        c.ridge("ridge", X, x, (x * 0.012, 1, 0.12), L, 0.066, "body" if X < 790 else "head", RIMED if x else DARKFUR, flick=0.05)
    # breast and throat, hanging
    for X, Y, L, w in ((846, 330, 0.19, 0.07), (836, 385, 0.18, 0.07), (812, 420, 0.15, 0.062), (858, 350, 0.18, 0.066)):
        c.lay("breast", X, Y, -0.12, 0.99, L, w * 0.85, "head" if Y < 360 else "body", RIMED, flick=0.02, out=-0.1)
    for X, x, z, L in ((862, 0, 352, 0.22), (860, 24, 372, 0.2), (860, -24, 372, 0.2), (850, 10, 410, 0.17), (850, -12, 410, 0.17)):
        p = S(X, z, x); h = skin.ray_cast(Vector((p[0], -0.8, p[2])), Vector((0, 1, 0))); c.fall("breast", np.array(h[0]), np.array([x * 0.004, 0, -1.0]), L, 0.068, RIMED, "body", 0.03, 0.2)
    # behind the elbows and the hocks
    for X, Y, L in ((722, 440, 0.1), (734, 478, 0.1), (742, 515, 0.09)):
        c.lay("elbow", X + 14, Y, -0.8, 0.6, L, 0.042, "leg{s}", FROST, flick=0.024)
    # the cape of frost the blades stand out of
    for X, Y, dx, dy, L, w in ((716, 372, -0.8, 0.6, 0.12, 0.062), (742, 396, -0.5, 0.86, 0.14, 0.066), (776, 408, -0.2, 0.98, 0.15, 0.068), (812, 402, 0.02, 1, 0.13, 0.062), (736, 344, -0.75, 0.66, 0.14, 0.068), (770, 356, -0.4, 0.92, 0.15, 0.072), (806, 356, -0.1, 1, 0.14, 0.068), (756, 322, -0.7, 0.7, 0.13, 0.066), (790, 328, -0.35, 0.94, 0.13, 0.066)):
        for i in (-1, 1):
            c.lay("cape", X + 9 * i, Y + 5 * i, dx - 0.12 * i, dy, L * (1.12 + 0.1 * i), w * 0.68, "body", FROST, flick=0.03, out=0.2)
    # the brush of its tail
    P = spline([S(*p) for p in TAIL], n=40); T = np.gradient(P, axis=0); rs = np.random.RandomState(7)
    for i, (j, a) in enumerate(((3, 20), (5, 140), (8, 250), (11, 60), (13, 180), (16, 300), (18, 100), (20, 220), (23, 0), (24, 130), (26, 260), (28, 60), (30, 180), (31, 300), (33, 20), (34, 140), (35, 250), (22, 310), (27, 340), (29, 100), (32, 210))):
        d = unit(*T[j]); e1 = unit(*np.cross(d, (1, 0, 0.2))); e2 = np.cross(d, e1); o = e1 * math.cos(math.radians(a)) + e2 * math.sin(math.radians(a)); k = min(j + 12, 39); late = j > 21
        w = 0.036; q = P[j] + o * 0.024; e = P[k] + o * (0.046 + 0.008 * late) + (unit(*T[-1]) * 0.035 * max(j - 28, 0) / 7)
        m = P[(j + k) // 2] + o * 0.043
        tress(b, f"tail{i}", [q, m, e], [w * 0.4, w * 0.5, 0], [w * 0.2, w * 0.2, 0], "tail", stops=FROST if late else RIMED if j > 12 else DARKFUR, ridges=3, face=o, n=12, m=12, seed=i, deep=0.13)
    t = unit(0.12, 0.35, 0.93); tress(b, "tailtip", [P[32], P[-1], P[-1] + (0.004, 0.0, 0.07) - np.array([0, 0.05, 0]), P[-1] + np.array([0.01, -0.09, 0.115])], [0.03, 0.034, 0.024, 0], [0.02, 0.022, 0.016, 0], "tail", stops=[(0, "#5B7A92"), (0.5, "#86ACBF"), (1, "#B4D6E1")], ridges=4, face=(0.8, -0.5, 0.2), n=16, m=14)


def add_ruff(b, tree):
    """The rimed fur of cheeks and chin."""
    for s in (1, -1):
        for i, (X, Y, x, X2, Y2, x2, w) in enumerate(((884, 300, 50, 858, 318, 74, 13), (884, 318, 51, 856, 346, 78, 15), (888, 334, 50, 864, 376, 74, 15), (894, 350, 46, 878, 398, 64, 14), (904, 362, 38, 896, 402, 48, 11))):
            a, e = H(X, Y, (x - 8) * s), H(X2, Y2, x2 * s); m = (a + e) / 2 + np.array([0.012 * s, -0.004, 0]); r = w * H.q
            tress(b, f"ruff{s}{i}", [a, m, e], [r * 0.7, r, 0], [r * 0.36, r * 0.4, 0], "head", stops=FROST, ridges=3, face=(0.75 * s, -0.65, 0.1), n=11, m=12, seed=i, deep=0.13)
    for i, (x, L, w) in enumerate(((0, 40, 10), (11, 31, 9), (-11, 31, 9))):
        p = H(938, 384, x); r = w * H.q; tress(b, f"goat{i}", [p, p + np.array([0, -0.002, -L * 0.5 * H.q]), p + np.array([x * 0.0006, 0.006, -L * H.q])], [r, r * 0.95, 0], [r * 0.6, r * 0.5, 0], "head", stops=[(0, MUZZLE), (0.5, "#6D8AA0"), (1, "#A8CAD7")], ridges=2, face=(0, -1, 0), n=9, m=10, seed=i)


def add_crown(b, tree):
    """The mane carried over the skull: from between the ears back, and down behind the cheeks."""
    c = Coat(b, tree, H, 77)
    for X, Y, dx, dy, L, w in ((862, 322, -0.75, 0.66, 0.15, 0.054), (858, 300, -0.85, 0.5, 0.15, 0.054), (866, 344, -0.6, 0.8, 0.14, 0.05), (872, 262, -0.95, 0.3, 0.15, 0.05)):
        c.lay("crown", X, Y, dx, dy, L, w, "head", RIMED, flick=0.034, out=0.35)
    for X, x, L in ((868, 14, 0.14), (868, -14, 0.14), (878, 24, 0.12), (878, -24, 0.12), (884, 0, 0.14), (890, 12, 0.11), (890, -12, 0.11)):
        c.ridge("crown", X, x, (x * 0.014, 1, 0.1), L, 0.05, "head", RIMED if x else DARKFUR, flick=0.05)


def add_streaks(b, skin):
    """Frost scored down its legs."""
    for s, q in ((1, "R"), (-1, "L")):
        for g, leg, bone in (("f", FORE, "leg"), ("h", HIND, "hind")):
            at = leg.at(skin, 0.05, s)
            for i, L in enumerate(([(35, 52), (62, 58), (95, 62)], [(15, 62), (45, 69), (80, 71), (112, 76)], [(38, 77), (66, 81), (92, 83)], [(-20, 58), (-2, 66), (8, 74)], [(120, 58), (138, 66)])):
                if g == "h" and i in (3, 4):
                    continue
                V, F = cutout(at, brush(L, [0.5, 3.0, 2.4, 0.4], 9), 0.0028, 0.006, 22.0); b.add(f"streak{g}{q}{i}", (V, F), "#7FA2B6", bone + q, fuse=False, surface="fur")


def swordruin(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); skin = b.skin(0.008); add_skull(b); tree = b.skin(0.0075)
    add_streaks(b, skin); add_face(b, tree); add_ice(b); add_fur(b, skin); add_ruff(b, tree); add_crown(b, tree)
    def weigh(P, W, bi):                                                  # the neck follows the head more and more on its way up
        h, o = bi["head"], bi["body"]; t = smoothstep(S(800, 0)[1], S(872, 0)[1], P[:, 1]); low = np.maximum(smoothstep(0.44, 0.52, P[:, 2]), smoothstep(S(872, 0)[1], S(896, 0)[1], P[:, 1])); m = W[:, h] * (1 - t * low); W[:, h] -= m; W[:, o] += m; return W
    k.weigh = weigh
    build_worn(b, ["mane", "ridge", "breast", "rump", "elbow", "streak"], voxel=0.0085, smooth=4, band=0.006, wband=0.05)
    ease(k.ob, {"tail": 0.7})
    look = lambda u, v: ramp(np.hypot(u * 0.9 - 0.05, v), [(0, "#FFFFFF"), (0.45, "#E2FEFF"), (0.8, "#7CECF8"), (1, "#45C9E2")])
    x, X, Y = EYE_AT; almond = [(-1.0, -0.4), (-0.5, 0.12), (0.1, 0.55), (0.65, 0.74), (1.0, 0.6), (0.86, 0.0), (0.4, -0.55), (-0.2, -0.75), (-0.7, -0.68)]
    ex.eyes_of(b, tree, H(X, Y, x), EYE_N, (0.0305, 0.02), almond, [(None, look, (0.5, 0.95, 1.0))], "#10161F", brow=(0.16, 0.5), line=0.3, rim=1.26, shut="#0F151E", base=0.0035)
    k.export(out)


if __name__ == "__main__":
    swordruin(*args())
