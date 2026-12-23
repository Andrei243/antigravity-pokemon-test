# Aurelias (No. 2380 of our own, grown from Latias) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aurelias.py -- <the export's Aurelias.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2380-Aurelias.jpg): Latias's jet grown into a long slender dragon of
# the dawn, coral above and cream from the chin down to the tail, her triangle become a shining star on the breast; horns
# swept back and tipped with gold, pale almond eyes under a gold brow; great wings raised, red at the arm and orange
# behind, their leading edge and the points of their feathers cased in gold and drawn out into points of light; small arms
# with a gold vane at the elbow, slight legs let down, a fin at each hip and a long tail that opens in two gold-edged lobes.
# She hovers: the body leans some fifty degrees from upright behind a lifted head, which is what the level skeleton allows
# of the drawing's rearing pose. The frame of the pair is here: aurelios.py takes Eon (the body along its spine, the pale
# underside, the star, the head and the eyes) and Pane (flat pieces traced from a drawing) through sibling("aurelias").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

gl = sibling("glacirune")
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
ramp = gl.ramp


# ==== the frame of the pair ==================================================================================================
class Pane:
    """
    A thin curved plane pieces are cut from by outlines traced on the drawing, in its pixels: o is the place in the model of
    the pixel px, ex and ez the ways its right and its up run, s metres a pixel, bow how far it curves back along ex.
    A piece laid thicker than the one under it shows on both faces of the plane.
    """
    def __init__(self, b, o, px, ex, ez, s, bow=0.0):
        self.b, self.o, self.px, self.s, self.bow = b, np.array(o, float), px, s, bow
        self.ex = unit(*ex); ez = np.array(ez, float); self.ez = unit(*(ez - self.ex * (ez @ self.ex))); self.n = np.cross(self.ex, self.ez)

    def at(self, u, v, l):
        u, v, l = (np.asarray(q, float)[:, None] for q in (u, v, l))
        return self.o + self.ex * u + self.ez * v + self.n * (l - self.bow * u * u)

    def place(self, x, y, l=0.0):
        return self.at([(x - self.px[0]) * self.s], [(self.px[1] - y) * self.s], [l])[0]

    def cut(self, name, outline, half, colour, bone, glow=None, mirror=True, smooth=0, tint=None, surface=None):
        P = np.array(outline, float)
        if smooth:
            P = spline(np.c_[P, np.zeros(len(P))], per=smooth, closed=True)[:, :2]
        P = np.c_[(P[:, 0] - self.px[0]) * self.s, (self.px[1] - P[:, 1]) * self.s]
        V, F = cutout(self.at, P, half, sunk=2 * half, fine=0.05)
        t = None
        if tint is not None:
            q = V - self.o; t = tint((q @ self.ex) / self.s + self.px[0], self.px[1] - (q @ self.ez) / self.s)
        self.b.add(name, (V, F), colour if t is None else None, bone, tint=t, fuse=False, mirror=mirror, glow=glow, surface=surface)


class Eon:
    """The body along its spine: points from the neck's top to the tail's tip with a radius each, and what is laid on it."""
    def __init__(self, b, spine, radii):
        self.b, self.P, self.R = b, np.array(spine, float), np.array(radii, float)
        self.line = spline(self.P, per=12); m = len(self.line)
        self.r = np.interp(np.linspace(0, len(radii) - 1, m), np.arange(len(radii)), radii)
        T = np.gradient(self.line, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        F = np.array([0, -1.0, -0.25]) - T * (T @ np.array([0, -1.0, -0.25]))[:, None]
        self.F = F / np.linalg.norm(F, axis=1, keepdims=True)                             # the way the underside looks

    def body(self, colour, parts):
        """parts: (name, first point, last point, bone); each is a stretch of the one tube."""
        for name, i, j, bone in parts:
            self.b.add(name, tube(self.P[i:j + 1], self.R[i:j + 1], seg=20), colour, bone)

    def under(self, colour, on, wide=0.55, edge=0.09, start=0.0, end=1.0):
        """The pale underside from the chin to the tail."""
        def mask(Q):
            i = ((Q[:, None] - self.line[None]) ** 2).sum(2).argmin(1); d = Q - self.line[i]; t = i / (len(self.line) - 1)
            c = (d * self.F[i]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6)
            return inside(wide - c, edge) * (t >= start) * (t <= end)
        self.b.paint(mask, colour, on=on)

    def star(self, tree, z, size, points, light, rim, glow, turn=0.0):
        """The star on the breast: a flat light laid on the skin, a line of a deeper tone round it. points: (degrees from up, reach)."""
        i = int(np.abs(self.line[:, 2] - z).argmin()); n = self.F[i]; c = self.line[i]; e = np.array([1.0, 0, 0]); u = np.cross(n, e); u = u if u[2] > 0 else -u
        def at(a, v, l):
            out = []
            for x, y, h in zip(a, v, l):
                o = c + e * x + u * y + n * 0.2; q = tree.ray_cast(Vector(o), Vector(-n)); out.append((np.array(q[0]) if q[0] is not None else o - n * 0.15) + n * h)
            return np.array(out)
        O = [(size * r * math.sin(math.radians(a)), size * r * math.cos(math.radians(a))) for a, r in points]
        grown = [(x * 1.17, y * 1.13) for x, y in O]
        self.b.add("starrim", cutout(at, grown, 0.0022, 0.006, 0.02), rim, "body", fuse=False)
        self.b.add("star", cutout(at, O, 0.0046, 0.006, 0.02), light, "body", fuse=False, glow=glow)


def horn(b, name, P, R, stops, mirror=True, axis=(1, 0, 0.2), f=0.8, bone="head", surface="shell"):
    """A horn whose colour runs from its root to its point."""
    V, F = lick(P, R, axis, f); L = spline(P, per=12); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
    b.add(name, (V, F), None, bone, tint=ramp(j / (len(L) - 1), stops), fuse=False, mirror=mirror, surface=surface)


def ease(ob, shares):
    """The level skeleton's wing and arm joints lie under this lifted body's: each limb follows its bone in a share and the
    body for the rest, the whole limb alike, so that none leaves its shoulder. shares: {the bones' first letters: share}."""
    body = ob.vertex_groups["body"]; G = {g.index: (g, q) for g in ob.vertex_groups for p, q in shares.items() if g.name.startswith(p)}
    for v in ob.data.vertices:
        w = {q.group: q.weight for q in v.groups}; mine = [i for i in w if i in G and w[i] > 0]
        if mine:
            body.add([v.index], w.get(body.index, 0.0) + sum(w[i] * (1 - G[i][1]) for i in mine), "REPLACE")
            for i in mine:
                G[i][0].add([v.index], w[i] * G[i][1], "REPLACE")


# ==== Aurelias ===============================================================================================================
CORAL, RED, ORANGE, CREAM = "#EA6E4C", "#CF4A3C", "#F08A52", "#F8D79C"
GOLD, GOLD2, LIGHT, INK = "#D9A93C", "#F4D573", "#FFEFB4", "#5A231C"
GLOW = (0.8, 0.62, 0.3)
SPINE = [(0, -0.142, 0.555), (0, -0.112, 0.505), (0, -0.088, 0.45), (0, -0.082, 0.395), (0, -0.07, 0.34), (0, -0.025, 0.275), (0, 0.055, 0.212), (0.004, 0.155, 0.16), (0.014, 0.25, 0.14), (0.036, 0.325, 0.144), (0.07, 0.385, 0.158), (0.1, 0.425, 0.18)]
RADII = [0.031, 0.031, 0.037, 0.054, 0.0625, 0.058, 0.047, 0.034, 0.025, 0.019, 0.012, 0.004]
H, HR = np.array([0, -0.178, 0.578]), np.array([0.049, 0.064, 0.046])


def head(b, colour):
    b.add("skull", ell(H, HR), colour, "head")
    b.add("snout", tube([H + (0, -0.03, -0.006), H + (0, -0.075, -0.016), H + (0, -0.1, -0.022)], [0.036, 0.0255, 0.0175]), colour, "head")
    b.add("jaw", tube([H + (0, 0.004, -0.024), H + (0, -0.05, -0.03), H + (0, -0.086, -0.032)], [0.029, 0.0215, 0.014]), colour, "head")


def limbs(b, colour, arm, leg, ra=(0.024, 0.0175, 0.0135, 0.013), rl=(0.032, 0.0245, 0.0145, 0.0145)):
    b.add("arm", tube(arm, ra), colour, "arm{s}", mirror=True)
    b.add("leg", tube(leg, rl), colour, "body", mirror=True)


def add_body(b, e):
    e.body(CORAL, (("neck", 0, 3, "head"), ("trunk", 2, 7, "body"), ("tail", 7, 11, "tail")))
    head(b, CORAL)
    # the pale jaw and throat, the pale underside
    e.under(CREAM, ["neck", "trunk", "tail"], end=0.8)
    b.paint(lambda P: inside(P[:, 2] - (H[2] - 0.026 + 0.28 * (P[:, 1] - H[1] + 0.03)), 0.0035) * inside(P[:, 1] - (H[1] + 0.03), 0.01), CREAM, on=["jaw", "snout", "skull", "neck"])


def add_head(b):
    X = lambda x, y, z: H + (x, y, z)
    horn(b, "horn", [X(0.021, 0.018, 0.028), X(0.031, 0.055, 0.052), X(0.043, 0.098, 0.064), X(0.054, 0.135, 0.092), X(0.057, 0.148, 0.132)], [0.017, 0.0195, 0.0165, 0.011, 0.001], [(0, CORAL), (0.35, RED), (0.62, "#C9503A"), (0.74, GOLD), (1, GOLD2)])
    horn(b, "sidehorn", [X(0.036, 0.016, 0.0), X(0.056, 0.055, 0.004), X(0.076, 0.094, 0.004), X(0.09, 0.118, 0.028)], [0.0145, 0.0165, 0.0125, 0.001], [(0, CORAL), (0.45, ORANGE), (0.66, GOLD), (1, GOLD2)])
    # the gold brow, from the bridge of the snout over the eye and out behind it
    horn(b, "brow", [X(0.013, -0.077, 0.006), X(0.03, -0.058, 0.0165), X(0.0445, -0.026, 0.028), X(0.051, 0.012, 0.034), X(0.052, 0.045, 0.045)], [0.004, 0.0072, 0.0078, 0.0062, 0.001], [(0, GOLD), (0.5, GOLD2), (1, GOLD)], f=0.75, surface="metal")
    b.add("nostril", ell(H + (0.0085, -0.1125, -0.0135), (0.0022, 0.0034, 0.0022), sub=2), "#93402E", "head", fuse=False, mirror=True)


WING = dict(
    base=[(372, 470), (450, 418), (510, 366), (560, 306), (620, 262), (700, 222), (790, 180), (870, 138), (905, 112), (885, 155), (835, 196), (882, 192), (850, 235), (788, 260), (822, 264), (765, 300), (700, 320), (650, 368), (612, 424), (655, 438), (600, 478), (525, 502), (475, 540), (448, 592), (428, 645), (404, 600), (384, 535)],
    red=[(392, 545), (392, 488), (452, 440), (520, 386), (570, 322), (630, 276), (710, 236), (800, 192), (850, 158), (790, 222), (722, 262), (668, 326), (600, 408), (532, 460), (474, 500), (442, 548), (422, 610)],
    edge=[(538, 338), (572, 284), (614, 243), (700, 208), (790, 162), (842, 132), (828, 170), (762, 204), (700, 234), (656, 254), (634, 280), (648, 302), (606, 300), (566, 326)],
    tip1=[(775, 210), (842, 158), (917, 104), (890, 160), (838, 193)],
    tip2=[(765, 262), (780, 238), (835, 213), (888, 188), (862, 228), (815, 252)],
    tip3=[(690, 306), (760, 274), (824, 262), (780, 297), (728, 316)],
    spur=[(476, 508), (536, 468), (582, 452), (658, 435), (622, 470), (560, 494)],
    ray1=[(868, 152), (915, 100), (980, 72), (948, 126), (888, 176)], ray2=[(858, 206), (890, 185), (926, 169), (897, 216), (858, 238)],
    ray3=[(788, 278), (822, 262), (857, 247), (832, 286), (793, 299)], ray4=[(618, 442), (655, 429), (699, 421), (667, 456), (624, 474)])


def add_wings(b):
    w = Pane(b, (0.036, 0.012, 0.392), (385, 450), (0.975, 0.17, 0.12), (0, 0.24, 0.97), 0.00083, bow=0.12)
    b.add("shoulder", tube([(0.03, -0.015, 0.375), w.place(450, 432), w.place(515, 375), w.place(560, 318)], [0.036, 0.0255, 0.0175, 0.011]), CORAL, "wing{s}", mirror=True)
    w.cut("wbase", WING["base"], 0.0065, ORANGE, "wing{s}")
    w.cut("wred", WING["red"], 0.0092, None, "wing{s}", smooth=3, tint=lambda x, y: ramp((x - 400) / 420, [(0, "#C8443A"), (0.55, "#D8543F"), (1, "#DF6040")]))
    gold = lambda x, y: ramp((x + 1.4 * (450 - y)) / 200 % 1.0, [(0, GOLD), (0.35, "#E9BE55"), (0.55, GOLD2), (0.8, "#DDAE43"), (1, GOLD)])
    for n in ("tip1", "tip2", "tip3", "spur"):
        w.cut("g" + n, WING[n], 0.0125, None, "wing{s}", tint=gold, surface="metal")
    w.cut("gedge", WING["edge"], 0.0165, None, "wing{s}", tint=gold, surface="metal")
    for i in range(1, 5):
        w.cut(f"ray{i}", WING[f"ray{i}"], 0.0055, LIGHT, "wing{s}", glow=GLOW)


def add_tail(b):
    t = Pane(b, (0.026, 0.3, 0.146), (600, 815), (0.7, 0.71, 0), (0, 0, 1), 0.00078)
    up = [(572, 800), (640, 782), (665, 754), (720, 705), (800, 650), (888, 628), (845, 680), (800, 745), (770, 786), (720, 815), (640, 822)]
    low = [(596, 830), (680, 815), (740, 818), (800, 845), (850, 882), (905, 893), (850, 912), (760, 912), (680, 884), (640, 862)]
    shade = lambda x, y: ramp((x - 600) / 300, [(0, "#DD5E44"), (0.6, RED), (1, "#E2704A")])
    t.cut("finup", up, 0.008, None, "tail", mirror=False, tint=shade)
    t.cut("finlow", low, 0.008, None, "tail", mirror=False, tint=shade)
    t.cut("edgeup", [(570, 800), (636, 778), (640, 762), (662, 750), (720, 698), (800, 644), (892, 625), (812, 670), (738, 724), (690, 768), (682, 790), (664, 780), (640, 796), (606, 808)], 0.0125, GOLD, "tail", mirror=False, surface="metal")
    t.cut("edgelow", [(594, 834), (640, 866), (662, 890), (690, 890), (760, 918), (850, 919), (910, 891), (850, 897), (765, 893), (700, 866), (672, 862), (640, 842)], 0.0125, GOLD, "tail", mirror=False, surface="metal")
    # a fin at each hip
    h = Pane(b, (0.036, 0.045, 0.235), (425, 640), (0.72, 0.69, 0), (0, 0, 1), 0.00088)
    h.cut("hipfin", [(420, 632), (500, 655), (560, 690), (610, 738), (555, 716), (500, 712), (455, 694), (425, 668)], 0.007, RED, "body")
    h.cut("hipedge", [(420, 624), (500, 648), (562, 684), (614, 742), (556, 700), (498, 669), (424, 646)], 0.0105, GOLD, "body", surface="metal")


ARM = [(0.05, -0.052, 0.362), (0.077, -0.032, 0.318), (0.086, -0.045, 0.272), (0.078, -0.078, 0.232)]
LEG = [(0.032, 0.035, 0.225), (0.05, 0.045, 0.178), (0.054, 0.07, 0.138), (0.052, 0.068, 0.092)]
STAR = [(0, 1.0), (14, 0.36), (45, 0.55), (70, 0.27), (90, 0.62), (112, 0.27), (135, 0.5), (163, 0.38), (180, 1.3), (197, 0.38), (225, 0.5), (248, 0.27), (270, 0.62), (290, 0.27), (315, 0.55), (346, 0.36)]


def add_limbs(b):
    limbs(b, CORAL, ARM, LEG)
    a, l = np.array(ARM[-1]), np.array(LEG[-1])
    for i, x in enumerate((-0.011, 0.0, 0.011)):
        b.add(f"claw{i}", lick([a + (x, -0.006, -0.004), a + (x * 1.3, -0.02, -0.018), a + (x * 1.4, -0.022, -0.034)], [0.0066, 0.0055, 0.001], (0, 1, 0), 0.9), GOLD2, "arm{s}", fuse=False, mirror=True, surface="shell")
        b.add(f"toe{i}", lick([l + (x, -0.004, -0.004), l + (x * 1.3, -0.016, -0.014), l + (x * 1.4, -0.02, -0.03)], [0.0072, 0.006, 0.001], (0, 1, 0), 0.9), "#E2914E", "body", fuse=False, mirror=True)
    v = Pane(b, np.array(ARM[2]) + (0.006, 0.002, 0.0), (372, 590), (0.6, 0.8, 0), (0, 0, 1), 0.00095)
    v.cut("vane", [(362, 612), (368, 574), (410, 545), (464, 516), (443, 562), (405, 594)], 0.0085, None, "arm{s}", tint=lambda x, y: ramp(((x - 360) + 1.6 * (y - 516)) / 60 % 1.0, [(0, GOLD), (0.4, GOLD2), (0.9, "#E3B64C"), (1, "#B9862C")]), surface="metal")


def look(u, v):
    """A pale eye with its own light, a faint ring of amber about it."""
    r = np.hypot(u, v)
    return ramp(np.clip(r, 0, 1), [(0, "#FFFFFF"), (0.6, "#FFFBE6"), (0.95, "#FFDF92"), (1, "#FFDF92")])


def aurelias(src, out):
    k = Kit(src, coat="fur"); b = gl.Bird(k)
    e = Eon(b, SPINE, RADII)
    add_body(b, e)
    tree = b.skin(0.0062)
    e.star(tree, 0.35, 0.074, STAR, "#FFF8D2", "#E3924A", GLOW)
    add_limbs(b); add_wings(b); add_head(b); add_tail(b)
    ease(b.build(voxel=0.0062, band=0.005, wband=0.04), dict(wing=0.42, arm=0.25))
    gl.eyes(b, H, HR, look, CORAL, INK, de=(0.72, -0.69, 0.12), half=(0.0265, 0.0205), glow=(1.0, 0.95, 0.8))
    k.export(out)


if __name__ == "__main__":
    aurelias(*args())
