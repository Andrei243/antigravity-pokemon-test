# Pidgey sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pidgey.py -- <the export's Pidgey.glb> <out.glb>
# A small plump bird, traced from its drawing: a full cream breast whose fluff ends in a ragged hem over a deeper cream
# belly, a brown cap, back and folded wing with a torn lower edge over the wing's long cream feathers, a tuft of brown points
# on the crown between two pale plumes that sweep back over the eyes, a white eye cut flat by the plume with a black flash
# bent down behind it, an open pink beak, a fan of three brown tail feathers and strong pink feet.
# The line's frame is here: Pidgeotto and Pidgeot take its helpers (Side, puff, plume, beak, foot, flash, eyes).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

gr = sibling("glacirune"); Bird, ramp, vane = gr.Bird, gr.ramp, gr.vane
lock = sibling("lancerow").lock
cutout = sibling("totemsight").cutout
eyes_of = sibling("excavabbit").eyes_of
so = sibling("somnarna")
ease_wings = sibling("ocellwing").ease_wings

BROWN, BROWNDK, BROWNLT = "#A56C38", "#7E4E27", "#BC8248"
CREAM, CREAMDK, CREAMLT = "#E6D99C", "#CBB97C", "#EFE6B6"
BLACK, PINK, PINKDK, MOUTH, TONGUE = "#1E1816", "#D8A2AC", "#BC8490", "#8A4652", "#D98391"
FOOT, CLAW = "#CF9FA6", "#ECEAE8"


# ==== the line's helpers =====================================================================================================
class Side:
    """Places as the drawing's side view has them: (X, Y, x) in its pixels, the bird facing left, x metres off the midline."""

    def __init__(self, q, X0, Y0):
        self.q, self.X0, self.Y0 = q, X0, Y0

    def __call__(self, X, Y, x=0.0):
        return np.array([x, (X - self.X0) * self.q, (self.Y0 - Y) * self.q])

    def flat(self, P):
        return [((X - self.X0) * self.q, (self.Y0 - Y) * self.q) for X, Y in P]


def edge_of(uv, O):
    """How far each point lies from an outline."""
    O = np.array(O, float); d = np.full(len(uv), 9.0)
    for a, b in zip(O, np.roll(O, -1, axis=0)):
        e = b - a; t = np.clip(((uv - a) @ e) / (e @ e + 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(uv - a - t[:, None] * e, axis=1))
    return d


def puff(at, O, lift, h, r, thick=0.008, fine=0.014):
    """A cushioned plate of any outline on a surface at(u, v, lift): its edge thin, risen by h within r of it.
    Gives the shape and each point's (u, v) and distance from the edge."""
    V, F = cutout(lambda u, v, l: np.stack([u, v, np.broadcast_to(l, np.shape(u))], -1), O, 0.0, thick, fine)
    d = edge_of(V[:, :2], O); top = V[:, 2] > -thick / 2
    l = lift + V[:, 2] + h * np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1)) * top
    return outward((at(V[:, 0], V[:, 1], l), F)), V[:, :2], d


def plume(b, name, P, widths, stops, bone, face, thick=0.02, dark=0.12, mirror=False, n=18, tilt=0.0, surface="fur", keel=0.06):
    """A feather along a curve: widths at its points, colours along it, one half a tone under the other."""
    L = spline(P, n=n); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(widths)), widths)
    s, f, g, _ = vane(L, w, w, face, thick, tilt)
    b.add(name, s, None, bone, tint=ramp(f, stops) * (1 - dark * (g > 0.5) - keel * (g == 0))[:, None], fuse=False, mirror=mirror, surface=surface)


def beak(b, o, size=1.0, gape=24.0, tip=PINK, low=PINKDK, bone="head", tilt=0.0, root=PINKDK, shine="#E4B6BE", mouth=MOUTH, tongue=TONGUE, nose="#93606A"):
    """A short stout beak rooted at o: the upper half arched and hooked, the lower let down by gape degrees over a dark mouth."""
    o = np.array(o, float)
    def turn(p, a):
        a = math.radians(a); y, z = p[..., 1], p[..., 2]; return np.stack([p[..., 0], y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)], -1)
    put = lambda V: o + turn(np.asarray(V, float) * size, tilt)
    P = [(0, 0.024, 0.006), (0, -0.012, 0.008), (0, -0.044, 0.001), (0, -0.064, -0.014), (0, -0.069, -0.03)]
    V, F = tube(P, [0.034, 0.0315, 0.0225, 0.0115, 0.002], seg=18, per=6); V[:, 0] *= 0.98
    if gape:
        V[:, 2] = np.maximum(V[:, 2], np.interp(-V[:, 1], [-0.03, 0.0, 0.045, 0.058, 0.075], [-0.013, -0.012, -0.013, -0.02, -0.04]))
    b.add("beak", outward((put(V), F)), None, bone, tint=ramp((-V[:, 1] + 0.02) / 0.09, [(0, root), (0.35, tip), (0.8, shine), (1, tip)]), fuse=False, surface="shell")
    hinge = np.array([0, 0.012, -0.012]); down = lambda V: hinge + turn(np.asarray(V, float) - hinge, gape)
    V, F = tube([(0, 0.02, -0.02), (0, -0.016, -0.024), (0, -0.044, -0.022), (0, -0.056, -0.018)], [0.026, 0.024, 0.0165, 0.005], seg=16, per=5); V[:, 2] = np.minimum(V[:, 2], -0.0135)
    b.add("lowbeak", outward((put(down(V)), F)), low, bone, fuse=False, surface="shell")
    if gape:
        b.add("gullet", outward((put(ell((0, 0.004, -0.02), (0.0245, 0.024, 0.02), sub=3)[0]), ell((0, 0, 0), (1, 1, 1), sub=3)[1])), mouth, bone, fuse=False, surface="skin")
        V, F = ell((0, -0.016, -0.0125), (0.014, 0.03, 0.006), sub=3); b.add("tongue", outward((put(down(V)), F)), tongue, bone, fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"nostril{s}", outward((put(ell((0.019 * s, -0.026, 0.022), (0.004, 0.0065, 0.0035), sub=2)[0]), ell((0, 0, 0), (1, 1, 1), sub=2)[1])), nose, bone, fuse=False, surface="shell")


def foot(b, at, top, bone="leg{s}", r=0.0145, long=0.088, turn=10.0, colour=FOOT, claw=CLAW):
    """A shank from top down to a planted foot: three toes forward and one behind, knuckled, each with a hooked claw."""
    x, y = at; o = np.array([x, y, r * 1.35]); top = np.array(top, float)
    b.add("shank", outward(tube([top, (top + o) / 2 + (0, 0.006, 0), o + (0, 0.004, r * 0.6)], [r * 1.15, r * 1.02, r * 1.25], seg=14, per=5)), colour, bone, fuse=False, mirror=True, surface="scales")
    for i, (a, L) in enumerate(((-34, 0.94), (0, 1.08), (36, 0.94), (180, 0.6))):
        q = math.radians(a + turn); d = np.array([math.sin(q), -math.cos(q), 0]); L = long * L
        b.add(f"toe{i}", outward(tube([o + (0, 0, r * 0.4), o + d * L * 0.36 + (0, 0, r * 0.45), o + d * L * 0.7, o + d * L - (0, 0, r * 0.35)], [r * 1.15, r, r * 1.0, r * 0.8], seg=12, per=4)), colour, bone, fuse=False, mirror=True, surface="scales")
        e = o + d * L * 1.0
        b.add(f"claw{i}", outward(tube([e, e + d * r * 1.3 + (0, 0, r * 0.15), e + d * r * 2.4 - (0, 0, r * 0.95)], [r * 0.84, r * 0.6, 0.001], seg=9, per=4)), claw, bone, fuse=False, mirror=True, surface="shell")


def on_face(b, tree, place, normal, O, name, colour, bone="head", lift=0.0022, fine=0.01):
    """A flat mark on both sides of the head, its outline in metres (u outward) about a place as seen along a normal."""
    for s in (1, -1):
        f = so.Face(tree, place, normal, s); b.add(f"{name}{s}", cutout(f.at, O, lift, 0.006, fine), colour, bone, fuse=False, surface="fur")


# ==== Pidgey =================================================================================================================
M = Side(0.00139, 195, 432)
H, HR = np.array([0, -0.078, 0.424]), np.array([0.09, 0.098, 0.093])
DE = unit(0.76, -0.63, 0.1)

WING = [(168, 214), (184, 188), (212, 179), (248, 192), (282, 222), (301, 248), (309, 272), (304, 292), (293, 280), (288, 302), (276, 288), (266, 310), (254, 296), (241, 324), (231, 312), (217, 344), (205, 326), (190, 316), (176, 280), (167, 246)]
UNDER = [(196, 300), (225, 300), (262, 270), (292, 240), (307, 262), (322, 304), (334, 352), (331, 378), (318, 366), (309, 374), (296, 360), (284, 366), (270, 352), (256, 356), (240, 342), (222, 342)]


def side_at(u, v, l):
    """The folded wing's surface: bowed round the flank, drawn in toward the tail."""
    x = 0.121 - 1.15 * np.clip(u - 0.005, -1, 1) ** 2 - 2.6 * np.clip(v - 0.235, -1, 1) ** 2 + np.asarray(l)
    return np.stack([x, np.asarray(u, float), np.asarray(v, float)], -1)


def add_body(b):
    b.add("breast", ell((0, -0.072, 0.262), (0.12, 0.122, 0.14), rot=(-6, 0, 0)), CREAM, "body")
    b.add("belly", ell((0, 0.0, 0.195), (0.125, 0.15, 0.125), rot=(-14, 0, 0)), CREAM, "body")
    b.add("back", ell((0, 0.06, 0.245), (0.1, 0.13, 0.1), rot=(-34, 0, 0)), CREAM, "body")
    b.add("rump", ell((0, 0.135, 0.205), (0.062, 0.075, 0.056), rot=(-10, 0, 0)), CREAM, "body")
    b.add("neck", tube([(0, -0.045, 0.3), (0, -0.066, 0.36), H + (0, 0.004, 0)], [0.108, 0.094, 0.088]), CREAM, "head")
    b.add("head", ell(H, HR), CREAM, "head")
    b.add("thigh", ell((0.055, -0.01, 0.1), (0.047, 0.06, 0.04)), CREAM, "leg{s}", mirror=True)
    # the belly is a deeper cream than the breast that hangs over it
    b.paint(lambda P: 0.85 * smoothstep(0.215, 0.165, P[:, 2] - 0.5 * np.clip(P[:, 1] + 0.05, 0, 1)), CREAMDK)
    # brown behind a line down the side: the crown, the nape, the back to the tail
    line = lambda z: np.interp(z, [0.08, 0.14, 0.2, 0.27, 0.32, 0.37, 0.4, 0.446, 0.47, 0.52], [0.3, 0.19, 0.12, 0.0, -0.075, -0.092, -0.088, -0.082, -0.12, -0.25])
    b.paint(lambda P: inside(line(P[:, 2]) - P[:, 1], 0.0035), BROWN)
    b.paint(lambda P: inside(H[2] + 0.034 + 0.35 * np.abs(P[:, 0]) - P[:, 2], 0.0035), BROWN)
    b.paint(lambda P: 0.6 * np.exp(-((P[:, 2] - 0.33) / 0.04) ** 2) * smoothstep(-0.03, 0.03, P[:, 1]), BROWNDK, on=["neck", "back", "breast"])


def add_fluff(b, tree):
    """The breast's hem: broad points that hang over the belly."""
    for i, a in enumerate((-72, -50, -29, -9, 11, 31, 52, 73)):
        z = 0.232 + 0.012 * math.sin(i * 2.4) + 0.018 * abs(a) / 70; p, n = gr.cast(tree, a, z, -0.03)
        d = unit(*(np.array([0, 0, -1.0]) + n * n[2])); L = 0.074 * (1 + 0.14 * math.sin(1.7 * i + 0.6))
        plume(b, f"fluff{i}", [p - d * L * 0.55 - n * 0.026, p - n * 0.0045, p + d * L * 0.5 + n * 0.0065, p + d * L * 0.92 + n * 0.008], np.array([0.6, 1, 0.72, 0.03]) * 0.029, [(0, CREAM), (0.5, CREAM), (1, CREAMLT)], "body", tuple(n), thick=0.012, dark=0.05, keel=0.0, n=10)


def add_wings(b):
    U, W = M.flat(UNDER), M.flat(WING)
    s, uv, d = puff(side_at, U, 0.006, 0.014, 0.05, 0.012)
    b.add("under", s, None, "wing{s}", tint=ramp(uv[:, 1], [(0.08, CREAMLT), (0.16, CREAM), (0.2, CREAMDK)]), fuse=False, mirror=True)
    s, uv, d = puff(side_at, W, 0.017, 0.022, 0.06, 0.014)
    b.add("wing", s, None, "wing{s}", tint=ramp(uv[:, 1] + 0.35 * uv[:, 0], [(0.13, BROWNDK), (0.2, BROWN), (0.29, BROWN), (0.34, BROWNLT)]), fuse=False, mirror=True)


def add_head(b, tree):
    p = on_ell(H, HR, DE)[0]
    # the black flash: it leaves the eye's outer corner and bends down to a point
    q = 0.00118; fn = unit(0.93, -0.36, 0.06); flash = [((X - 124) * q, (107 - Y) * q * 1.22) for X, Y in ((134, 93), (163, 89), (178, 111), (190, 134), (165, 155), (139, 181), (147, 158), (153, 141), (140, 124), (130, 114))]
    on_face(b, tree, p, fn, flash, "flash", BLACK)
    beak(b, H + (0, -0.088, -0.006), size=1.04, gape=30)
    face = (0.55, -0.75, 0.35)
    # the pale plume over each eye, broad and forked behind
    for i, (P, w) in enumerate((([(0.016, -0.096, 0.028), (0.056, -0.074, 0.05), (0.088, -0.02, 0.066), (0.108, 0.04, 0.066), (0.124, 0.085, 0.05)], [0.005, 0.016, 0.02, 0.014, 0.0005]), ([(0.03, -0.085, 0.04), (0.068, -0.045, 0.072), (0.094, 0.01, 0.092), (0.114, 0.052, 0.112)], [0.004, 0.018, 0.017, 0.0005]))):
        plume(b, f"brow{i}", [H + np.array(p) for p in P], w, [(0, CREAMLT), (0.6, CREAM), (1, CREAMLT)], "head", (0.75, -0.35, 0.5), thick=0.022, mirror=True, dark=0.1, keel=0)
    # the crown's tuft
    b_ = [((0.0, -0.075, 0.062), (0.0, 0.0, 0.108), (0.012, 0.045, 0.168), 0.028), ((0.03, -0.055, 0.066), (0.044, 0.01, 0.1), (0.064, 0.066, 0.146), 0.026), ((-0.03, -0.055, 0.066), (-0.044, 0.005, 0.104), (-0.056, 0.05, 0.158), 0.026),
          ((0.012, -0.02, 0.074), (0.02, 0.05, 0.088), (0.034, 0.108, 0.114), 0.028), ((-0.014, -0.02, 0.074), (-0.024, 0.045, 0.086), (-0.036, 0.1, 0.102), 0.026), ((0.0, 0.03, 0.07), (0.004, 0.09, 0.066), (0.012, 0.145, 0.08), 0.03)]
    for i, (a, m, e, w) in enumerate(b_):
        plume(b, f"tuft{i}", [H + np.array(a), H + np.array(m), H + np.array(e)], [w * 0.7, w, w * 0.62, 0.0006], [(0, BROWN), (0.6, BROWNLT if i % 2 == 0 else BROWN), (1, BROWNDK)], "head", face, thick=0.028, dark=0.14)


def add_tail(b):
    d, side = unit(0.36, 0.92, 0), unit(0.92, -0.36, 0); o = np.array([0.0, 0.135, 0.215])
    for i, (a, up, L, w) in enumerate(((-0.1, 0.52, 0.17, 0.031), (0.1, -0.1, 0.17, 0.031), (0.0, 0.2, 0.19, 0.034))):
        e = unit(*(d + side * a + np.array([0, 0, up])))
        plume(b, f"tail{i}", [o, o + e * L * 0.5 + (0, 0, 0.004), o + e * L * 0.88, o + e * L], np.array([0.55, 0.85, 1.0, 0.94, 0.3]) * w, [(0, BROWNDK), (0.45, BROWN), (1, BROWNLT)], "tail", (0.72, -0.45, 0.5), thick=0.02, n=14, dark=0.16)


EYE = [(-1.0, 0.36), (-0.4, 0.56), (0.3, 0.68), (0.98, 0.74), (0.9, 0.2), (0.58, -0.56), (0.2, -0.88), (-0.3, -0.66), (-0.78, -0.1)]


def lay_eyes(b, place, normal, half, outline=EYE, pupil=(0.36, 0.62, (-0.16, -0.06)), head="head", brow=(0.2, 0.42), iris=None, ink=BLACK, rim=1.14):
    P, F, _ = b.k.surfaces[b.k.name]
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(b.back(P).tolist(), F); a, h, c = pupil
    eyes_of(b, tree, place, normal, half, outline, [(None, "#EEF0F2", None)] + ([(so.oval(iris[1], iris[2], c, n=24), iris[0], None)] if iris else []) + [(so.oval(a, h, c, n=18), "#17110F", None), (so.oval(a * 0.36, h * 0.32, (c[0] - a * 0.38, c[1] + h * 0.42), n=9), "#FFFFFF", None)], ink, brow=brow, line=0.3, fine=0.008, rim=rim, head=head)


def pidgey(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0062, 4)
    foot(b, (0.066, -0.03), (0.06, -0.012, 0.085))
    add_fluff(b, tree); add_head(b, tree); add_wings(b); add_tail(b)
    b.build(voxel=0.0062, smooth=4, band=0.005, wband=0.03)
    ease_wings(k, 0.6)
    lay_eyes(b, on_ell(H, HR, DE)[0], DE, (0.0335, 0.0235))
    k.export(out)


if __name__ == "__main__":
    pidgey(*args())
