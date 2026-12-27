# Lelenui (No. 2786 of our own, from Tapu Lele) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lelenui.py -- <the export's Lelenui.glb> <out.glb>
#
# From its drawing: Tapu Lele risen out of its bud. The bud stands open behind it as a round rosy shell, and its halves
# have grown into two tall plates like a butterfly's wings at either side, rose and wine under gold, two ringed eyes and
# a lilac tear on each, and the bud bears the same on its back. Between them hovers a slender pale fairy: curling pink
# antlers with golden roots, finned ears, petals of hair over its crown and nape, a flame on its brow, long eyes of
# white light; the ring of four great feathers springs from two golden curls at its throat (the new feature); a skirt of
# glowing pink scales in rows; below it a lilac tail drawn to a curled point.
# The skeleton: body (0, 0, 0.368), head (0, -0.023, 0.472), armR (0.034, -0.023, 0.449). The export hovers, 0.081 to 0.755.
#
# plume (a broad feather with torn barbs and marks on both faces) and Plate (a bowed shield whose ornaments are traced in the
# drawing's own pixels) serve bulunui.py and fininui.py too.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, loop, polygon, srgb, inside, unit, spline, smoothstep, on_ell, outward, sibling, args
gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
Limb = sibling("anomalorex").Limb
_ph = sibling("pharaurum")
cast_on, clip = _ph.cast_on, _ph.clip
so, states, steady = sibling("somnarna"), sibling("raitenko").states, sibling("tripluma").steady

SKIN, SKIN2, LILAC, ROSE = "#E3BAD4", "#CDA0C6", "#A985CC", "#D48AAE"
GOLD, WINE, MID, RIM, DEEP = "#DDAA3E", "#8A2653", "#B34C6C", "#DBA7B6", "#5A1C3C"
HORN = [(0, "#EBC678"), (0.2, "#E8B08E"), (0.42, "#DC86BE"), (1, "#C868B4")]


def ring(c, r, n=30):
    return [(c[0] + r[0] * math.cos(q), c[1] + r[1] * math.sin(q)) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def brush(P, w, n=16):
    """A drawn line as an outline, w its width, or its width at each of its points."""
    L = spline([(x, y, 0) for x, y in P], n=n)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    w = np.atleast_1d(np.array(w, float)); w = np.interp(np.linspace(0, 1, n), [0, 0.2, 0.75, 1], [0.35, 1, 1, 0.16]) * w[0] if len(w) == 1 else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)
    N = np.stack([-T[:, 1], T[:, 0]], 1) * (w / 2)[:, None]
    return [tuple(q) for q in L + N] + [tuple(q) for q in (L - N)[::-1]]


def smooth(P, per=4):
    return [tuple(q) for q in spline([(x, y, 0) for x, y in P], per=per, closed=True)[:, :2]]


def plume(b, name, o, d, face, L, W, tint, marks=(), up=(), dn=(), bone="body", thick=0.013, bow=0.05, curl=0.0, shaft="#C79A72", mirror=True, wide=((0, 0.1), (0.08, 0.3), (0.3, 0.74), (0.55, 1.0), (0.76, 0.96), (0.9, 0.62), (0.97, 0.28), (1, 0.03)), surface="leaf", fine=0.03):
    """
    A broad feather from o along d, its flat turned to face: tint(t, s) its colour for places t along it (0 to 1) and s across
    (-1 to 1), up and dn where its edges are torn, marks (outline in t and s, colour, glow or None) that show on both faces,
    each a little thicker than the last. bow bends its tip back from face, curl sideways, in shares of its length.
    """
    o, d = np.array(o, float), unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); e = np.cross(n, d); e = e * np.sign(e[2] + 1e-6)
    tw, ww = zip(*wide); w = lambda t: np.interp(t, tw, ww)
    def order(cuts):
        """Along the edge from root to tip, each tear walked out along its barb and back into its cut."""
        out_ = []; Q = sorted(cuts); base = [t for t in np.linspace(0, 1, 30)]
        for t in base:
            for q in [q for q in Q if q - 0.045 <= t]:
                out_ += [(q - 0.045, w(q - 0.045)), (q + 0.05, w(q) * 1.04), (q - 0.005, w(q) * 0.62), (q + 0.056, w(q + 0.056) * 0.86)]; Q.remove(q)
            if not any(q - 0.045 <= t <= q + 0.056 for q in cuts):
                out_.append((t, w(t)))
        return out_
    O = order(up) + [(t, -s) for t, s in order(dn)[::-1]][1:-1]
    def at(t, s, l):
        t, s, l = (np.asarray(q, float) for q in (t, s, l)); t, s, l = t / L, s / W, np.broadcast_to(l, np.shape(t))
        return o + np.multiply.outer(L * t, d) + np.multiply.outer(W * s + curl * L * t ** 2, e) + np.multiply.outer(l - bow * L * t ** 2 - 0.16 * W * s ** 2, n)
    def lay(nm, P, h, colour, glow=None, fine=0.03):
        V, F = cutout(at, [(t * L, s * W) for t, s in P], h, 2 * h, fine)
        if callable(colour):
            q = V - o; t = np.clip((q @ d) / L, 0, 1); s = ((q @ e) - curl * L * t ** 2) / W
            b.add(nm, (V, F), None, bone, tint=np.clip(colour(t, s), 0, 1), fuse=False, mirror=mirror, surface=surface, glow=glow)
        else:
            b.add(nm, (V, F), colour, bone, fuse=False, mirror=mirror, surface=surface, glow=glow)
    lay(name, O, thick / 2, tint, fine=fine)
    lay(name + "shaft", [(-0.02, 0.09), (0.3, 0.065), (0.8, 0.01), (0.8, -0.01), (0.3, -0.065), (-0.02, -0.09)], thick * 0.86, shaft)
    for i, (P, c, g) in enumerate(marks):
        lay(f"{name}mark{i}", P, thick * (0.62 + 0.09 * min(i, 3)), c, g)


class Plate:
    """
    A tall bowed shield beside the body, given for the +X side and mirrored: c its middle, N the way its outer face looks, px
    the pixel of the drawing that lies there, s and sx metres a pixel up and across (across runs toward the body and the
    front), R the half sizes over which it bows and bulge how far.
    """

    def __init__(self, b, c, N, px, s, sx, R, bulge, lean=0.0, bone="body"):
        self.b, self.c, self.N, self.px, self.s, self.sx, self.R, self.bulge, self.bone = b, np.array(c, float), unit(*N), px, s, sx, R, bulge, bone
        z = unit(lean, 0, 1); T = np.cross(z, self.N); self.T = -unit(*T); self.Z = np.cross(self.N, T / np.linalg.norm(T))
        self.T = self.T if self.T[0] < 0 else -self.T

    def at(self, u, v, l):
        u, v, l = (np.asarray(q, float) for q in (u, v, l)); h = self.bulge * (1 - np.clip((u / self.R[0]) ** 2 + (v / self.R[1]) ** 2, 0, 2.2)) + l
        return self.c + np.multiply.outer(u, self.T) + np.multiply.outer(v, self.Z) + np.multiply.outer(h, self.N)

    def cut(self, name, P, lift, colour, sunk=0.007, fine=0.034, glow=None, tint=None, surface="shell"):
        Q = [((x - self.px[0]) * self.sx, (self.px[1] - y) * self.s) for x, y in P]; V, F = cutout(self.at, Q, lift, sunk, fine)
        t = None
        if tint is not None:
            q = V - self.c; t = np.clip(tint((q @ self.T) / self.sx + self.px[0], self.px[1] - (q @ self.Z) / self.s), 0, 1)
        self.b.add(name, (V, F), None if t is not None else colour, self.bone, tint=t, fuse=False, mirror=True, glow=glow, surface=surface)


def scroll_at(c, x, y, r0, r1, turns, R, n=26, hand=1, start=0.0):
    """Points of a flat scroll in the plane of x and y about c, from its outer end r1 in to r0."""
    q = np.linspace(0, 2 * math.pi * turns, n); r = r1 + (r0 - r1) * np.linspace(0, 1, n)
    return [np.array(c) + a * (math.cos(hand * w + start) * np.array(x, float) + math.sin(hand * w + start) * np.array(y, float)) for w, a in zip(q, r)]


WINGPX = [(85, 40), (45, 90), (25, 200), (35, 350), (62, 440), (45, 530), (70, 640), (110, 730), (165, 790), (205, 860), (232, 945), (268, 975), (290, 1040), (330, 1120), (400, 1220), (480, 1300), (560, 1370), (592, 1388), (585, 1320), (545, 1220), (540, 1100), (560, 980), (585, 870), (590, 780), (575, 660), (540, 530), (500, 430), (430, 320), (320, 240), (230, 180), (150, 80), (115, 48)]


def lit_eyes(b, p, n, half, outline, look, line, rim=None, rimwide=1.2, glow=None, cut=(0.35, 0.45), thick=0.26, lift=0.0, bone="head", fine=0.4, reach=0.0022):
    """
    A pair of eyes in the five states on the built body: p the +X eye's middle, n the way it looks, outline in shares of half
    with u outward, look(u, v) the open eye, glow a lit lens of the same colours over it, cut the fierce brow's height and
    slope. A shut eye is one clean stroke of line laid on the bare skin.
    """
    k = b.k; P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); n = unit(*n); m = np.array([-1, 1, 1.0]); E = [(s, steady(k, np.array(p) * (s, 1, 1), n * (s, 1, 1), reach=reach), n * (s, 1, 1)) for s in (1, -1)]
    def lay(state):
        for s, q, d in E:
            f = so.Face(tree, q * (s, 1, 1), n, s); side = "RL"[s < 0]; at = lambda u, v, l, g=f.at: g(u, v, np.asarray(l) + lift)
            if state in ("Open", "Fierce"):
                O = clip(outline, *cut) if state == "Fierce" else outline; R = [(u * rimwide, v * rimwide) for u, v in outline]; R = clip(R, cut[0] + 0.16, cut[1]) if state == "Fierce" else R
                if rim:
                    k.decal(q, d, half, rim, eps=0.003 + lift, rings=6, segs=72, outline=polygon([(s * u, v) for u, v in R][::s]))
                k.decal(q, d, half, look if s > 0 else (lambda u, v: look(-u, v)), eps=0.005 + lift, rings=20, segs=72, outline=polygon([(s * u, v) for u, v in O][::s]))
                if glow:
                    V, G = cutout(at, [(u * half[0] * 0.93, v * half[1] * 0.93) for u, v in O], 0.0085, 0.004, half[0] * fine); e = V - q
                    b.add("lens" + side, (V, G), None, bone, tint=look((e @ f.x) / half[0], (e @ f.y) / half[1]), fuse=False, glow=glow, surface="skin")
            else:
                a, h = half[0] * 0.95, half[1]; w = h * thick * 2
                L = {"Shut": [[(-a, 0.05 * h), (-a * 0.5, -0.36 * h), (0, -0.5 * h), (a * 0.5, -0.36 * h), (a, 0.05 * h)]], "Smile": [[(-a, -0.35 * h), (-a * 0.5, 0.12 * h), (0, 0.28 * h), (a * 0.5, 0.12 * h), (a, -0.35 * h)]], "Squeeze": [[(a * 0.95, 0.72 * h), (0, 0.34 * h), (-a * 0.85, 0)], [(a * 0.95, -0.72 * h), (0, -0.34 * h), (-a * 0.85, 0)]]}[state]
                for i, l in enumerate(L):
                    b.add(f"lid{side}{i}", cutout(at, brush(l, w, 13), 0.0032 + 0.0006 * i, 0.005, half[0] * fine), line, bone, fuse=False, surface="skin")
    states(b, lay)


def add_plates(b):
    p = Plate(b, (0.238, 0.03, 0.452), (0.8, -0.6, 0.0), (300, 714), 0.00042, 0.00041, (0.14, 0.35), 0.048, lean=0.05)
    p.cut("plate", WINGPX, 0.0, RIM, sunk=0.017)
    c = np.array([310, 714.0]); p.cut("lining", [tuple(c + (np.array(q) - c) * (0.9, 0.94)) for q in WINGPX], -0.015, None, sunk=0.006, tint=lambda x, y: ramp((y - 40) / 1350, [(0, "#93345A"), (0.5, "#6E2046"), (1, "#8C2A50")]))
    w, m, g = (0.0035, "wine"), 0.0065, 0.0098
    rose = lambda x, y: ramp((y - 60) / 1300, [(0, "#C2647A"), (0.5, MID), (1, "#A53E64")])
    wine = lambda x, y: ramp((y - 60) / 1300, [(0, "#98305C"), (0.6, WINE), (1, "#7A1E48")])
    p.cut("wineA", smooth([(90, 110), (60, 160), (45, 260), (50, 370), (75, 420), (140, 450), (210, 480), (262, 520), (300, 540), (320, 480), (318, 400), (310, 320), (280, 240), (230, 190), (160, 140), (120, 108)], 2), 0.0035, None, tint=wine)
    p.cut("centre", smooth([(240, 500), (300, 560), (350, 640), (380, 700), (450, 740), (530, 800), (550, 850), (480, 820), (400, 790), (340, 800), (290, 850), (270, 960), (235, 940), (250, 850), (275, 760), (262, 650)], 2), 0.004, None, tint=lambda x, y: rose(x, y) * 1.12)
    p.cut("wineE", smooth([(420, 790), (340, 830), (295, 900), (285, 1010), (320, 1090), (400, 1200), (480, 1290), (540, 1345), (552, 1320), (525, 1200), (530, 1080), (555, 960), (550, 880), (490, 820)], 2), 0.005, None, tint=wine)
    for i, P in enumerate(([(100, 190), (82, 290), (98, 390), (150, 436), (210, 460), (247, 490), (260, 440), (266, 380), (252, 305), (215, 255), (165, 225), (135, 160)], [(400, 372), (365, 440), (342, 540), (350, 640), (375, 685), (430, 640), (480, 570), (497, 490), (472, 420), (440, 380)], [(66, 512), (60, 560), (90, 640), (150, 680), (230, 700), (262, 690), (248, 630), (200, 600), (130, 565)], [(545, 640), (485, 680), (452, 725), (470, 770), (540, 830), (560, 800), (558, 720)], [(440, 1130), (470, 1200), (470, 1280), (512, 1312), (524, 1290), (515, 1210), (480, 1160)])):
        p.cut(f"rose{i}", smooth(P, 3), m, None, tint=rose)
    for i, (P, w_) in enumerate((([(262, 235), (296, 290), (310, 370), (292, 450), (302, 530), (328, 590)], 32), ([(338, 300), (376, 335), (352, 420), (326, 500)], 44), ([(44, 340), (80, 428), (160, 474), (225, 530), (258, 600)], 40), ([(58, 565), (90, 652), (150, 694), (225, 706), (272, 730)], 26), ([(380, 700), (398, 645), (450, 602), (500, 545)], 28), ([(280, 1030), (288, 910), (335, 826), (420, 788), (492, 812), (566, 905)], 28), ([(346, 930), (368, 1020), (440, 1082), (500, 1120), (532, 1190)], 25))):
        p.cut(f"gold{i}", brush(P, w_, 13), g, GOLD, fine=0.03, surface="metal")
    for i, (q, r, s_) in enumerate((((182, 342), (92, 104), 0.62), ((415, 900), (84, 94), 0.6), ((392, 1175), (40, 49), 0.56))):
        if i == 0:
            p.cut("iris", ring(q, r), 0.0085, None, tint=wine)
        elif i == 1:
            p.cut("iris1", ring(q, r), 0.0085, None, tint=rose)
        r = np.array(r) * (0.66 if i < 2 else 0.9)
        p.cut(f"ring{i}", ring(q, r), 0.0118, GOLD, surface="metal"); p.cut(f"pupil{i}", ring(q, r * s_, 20), 0.0142, "#741A42")
    p.cut("dot0", ring((482, 1046), (17, 23), 14), 0.0098, GOLD, surface="metal"); p.cut("dot1", ring((424, 1026), (11, 11), 12), 0.0098, GOLD, surface="metal")
    p.cut("tear", smooth([(262, 505), (254, 640), (283, 750), (320, 790), (353, 772), (364, 728), (348, 675), (308, 595)], 3), 0.0135, "#E3C2D6"); p.cut("tearin", smooth([(286, 590), (274, 660), (290, 728), (318, 760), (342, 742), (340, 700), (318, 648)], 3), 0.0165, None, tint=lambda x, y: ramp((y - 590) / 170, [(0, "#D9C4F0"), (1, "#9E7CCB")]))


def add_shell(b):
    """The bud it rose from, open to the front behind it: rosy without, wine within, and on its back the plates' own pattern: a
    wing of two lobes to each side of a lilac tear."""
    C, R = np.array([0, 0.066, 0.462]), np.array([0.163, 0.086, 0.208])
    a = lambda u, v, l: C + np.stack([np.sin(v) * np.cos(u) * (R[0] + l), np.cos(v) * (R[1] + l), np.sin(v) * np.sin(u) * (R[2] + l)], -1)
    n, m = 40, 10; U, W = np.meshgrid(np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(0.0, math.pi / 2, m)[1:], indexing="ij")
    def dome(l0, flip):
        V = a(U, W, l0).reshape(-1, 3); c = a(np.array(0.0), np.array(0.0), l0); q = m - 1
        F = [[i * q + j, ((i + 1) % n) * q + j, ((i + 1) % n) * q + j + 1, i * q + j + 1] for i in range(n) for j in range(q - 1)] + [[n * q, ((i + 1) % n) * q, i * q] for i in range(n)]
        return np.vstack([V, [c]]), F
    (V0, F0), (V1, F1) = dome(0.0, 0), dome(-0.016, 1); N = len(V0); q = m - 1
    F = F0 + [[i + N for i in f[::-1]] for f in F1] + [[i * q + q - 1, ((i + 1) % n) * q + q - 1, N + ((i + 1) % n) * q + q - 1, N + i * q + q - 1] for i in range(n)]
    V = np.vstack([V0, V1]); t = np.r_[np.zeros(N), np.ones(N)]; z = (V[:, 2] - C[2]) / R[2]
    C_ = ramp(z, [(-1, "#B8708E"), (0.2, "#D593AC"), (1, "#E6AFC0")]) * (1 - t)[:, None] + ramp(np.hypot((V[:, 0]) / R[0], z), [(0, "#4C1836"), (0.6, DEEP), (0.93, "#7E2C54"), (0.96, "#D593AC"), (1, "#E0A6B8")]) * t[:, None]
    b.add("bud", outward((V, F)), None, "body", tint=C_, fuse=False, surface="shell")
    lip = [C + np.array([math.cos(q) * (R[0] - 0.006), -0.001, math.sin(q) * (R[2] - 0.006)]) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    b.add("lip", loop(lip, 0.0125, seg=10, per=1), "#DFA5B8", "body", fuse=False, surface="shell")
    at = lambda u, v, l: np.stack([u, C[1] + R[1] * np.sqrt(np.clip(1 - (np.asarray(u) / R[0]) ** 2 - (np.asarray(v) / R[2]) ** 2, 0.02, 1)) + l, C[2] + v], -1)
    m = lambda P: [(u * R[0], v * R[2]) for u, v in P]; z = lambda V: (V[:, 2] - C[2]) / R[2]
    def inlay(nm, P, l, col, tint=None, mirror=True, surface="shell", fine=0.05):
        V, F = cutout(at, P, l, 0.008, fine); b.add(nm, (V, F), col, "body", tint=None if tint is None else ramp(z(V), tint), fuse=False, mirror=mirror, surface=surface)
    wine, rose = [(-0.8, "#7A1E48"), (0, WINE), (0.8, "#98305C")], [(-0.8, "#A53E64"), (0, MID), (0.8, "#C2647A")]
    inlay("fieldA", m(smooth([(0.075, 0.76), (0.3, 0.8), (0.58, 0.63), (0.79, 0.34), (0.83, 0.1), (0.66, 0.07), (0.42, 0.09), (0.22, 0.24), (0.1, 0.5)], 2)), 0.004, None, wine)
    inlay("fieldB", m(smooth([(0.16, -0.24), (0.38, -0.1), (0.62, -0.08), (0.83, -0.08), (0.78, -0.36), (0.56, -0.64), (0.3, -0.81), (0.09, -0.82), (0.07, -0.56)], 2)), 0.004, None, wine)
    inlay("roseA", m(smooth([(0.13, 0.7), (0.3, 0.72), (0.5, 0.6), (0.62, 0.42), (0.55, 0.22), (0.36, 0.2), (0.22, 0.36)], 2)), 0.007, None, rose)
    inlay("roseB", m(smooth([(0.2, -0.36), (0.4, -0.2), (0.58, -0.28), (0.6, -0.46), (0.42, -0.64), (0.22, -0.7), (0.13, -0.56)], 2)), 0.007, None, rose)
    for i, ((x, y), r) in enumerate((((0.385, 0.45), 0.034), ((0.36, -0.44), 0.029))):
        q = (x * R[0], y * R[2]); inlay(f"backring{i}", ring(q, (r, r), 20), 0.0105, GOLD, surface="metal"); inlay(f"backpupil{i}", ring(q, (r * 0.6, r * 0.6), 14), 0.0135, "#741A42")
    for i, (P, w) in enumerate((([(0.09, 0.58), (0.15, 0.32), (0.32, 0.13), (0.58, 0.12), (0.72, 0.28), (0.74, 0.42)], 0.0125), ([(0.1, -0.44), (0.2, -0.25), (0.4, -0.13), (0.6, -0.16), (0.72, -0.32)], 0.012), ([(0.13, -0.77), (0.36, -0.73), (0.56, -0.56), (0.67, -0.42)], 0.0095))):
        inlay(f"backgold{i}", brush(m(P), w, 11), 0.0105, GOLD, surface="metal", fine=0.045)
    inlay("backtear", m(smooth([(0, 0.36), (0.06, 0.2), (0.115, 0.03), (0.125, -0.1), (0.07, -0.21), (0, -0.24), (-0.07, -0.21), (-0.125, -0.1), (-0.115, 0.03), (-0.06, 0.2)], 2)), 0.0085, "#E3C2D6", mirror=False)
    inlay("backtearin", m(smooth([(0, 0.2), (0.05, 0.05), (0.078, -0.07), (0.045, -0.155), (0, -0.175), (-0.045, -0.155), (-0.078, -0.07), (-0.05, 0.05)], 2)), 0.0115, None, [(-0.18, "#9E7CCB"), (0.2, "#D9C4F0")], mirror=False)


def skirt(z):
    """Half its width and half its depth at a height."""
    return np.interp(z, [0.235, 0.27, 0.31, 0.35, 0.39, 0.43, 0.46], [0.13, 0.124, 0.11, 0.094, 0.077, 0.056, 0.044]), np.interp(z, [0.235, 0.31, 0.39, 0.46], [0.09, 0.082, 0.062, 0.037])


def add_skirt(b):
    """Scales of light in five rows, each lapping the row beneath, parted in front below a long middle one."""
    def scale(nm, a0, top, low, wide, lift, swing):
        R = 0.1; at0 = lambda u, v: None
        def at(u, v, l):
            z = top + np.asarray(v); a = a0 + np.asarray(u) / R; rx, ry = skirt(z); f = np.clip((top - z) / (top - low), 0, 1); h = l + lift + swing * f ** 2
            return np.stack([np.sin(a) * (rx + h), -np.cos(a) * (ry + h) + 0.004, z], -1)
        H = top - low; w = wide / 2; O = [(-w * 0.8, 0), (-w, -0.35 * H), (-w * 0.94, -0.62 * H), (-w * 0.66, -0.86 * H), (-w * 0.2, -0.985 * H), (0, -H), (w * 0.2, -0.985 * H), (w * 0.66, -0.86 * H), (w * 0.94, -0.62 * H), (w, -0.35 * H), (w * 0.8, 0)]
        V, F = cutout(at, O, 0.0, 0.0065, 0.0235); z = V[:, 2]; a = np.arctan2(V[:, 0] / skirt(z)[0], -(V[:, 1] - 0.004) / skirt(z)[1]); u = ((a - a0 + math.pi) % (2 * math.pi) - math.pi) * R / w; v = (top - z) / H
        d = np.maximum(np.hypot(np.abs(u), np.clip((v - 0.4) / 0.6, 0, 1)), 0); e = smoothstep(0.56, 0.78, d)
        C = ramp(np.clip(v, 0, 1), [(0, "#CC4AA6"), (0.4, "#E868BE"), (1, "#F48CD2")]) * (1 - e)[:, None] + srgb("#FFDDF5") * e[:, None]
        b.add(nm, (V, F), None, "body", tint=C, fuse=False, glow=(0.95, 0.4, 0.75), surface="skin")
    for r, (top, low, n, gap, lift) in enumerate(((0.33, 0.236, 13, 0.62, 0.002), (0.37, 0.281, 12, 0.5, 0.006), (0.405, 0.324, 11, 0.0, 0.010), (0.436, 0.366, 10, 0.0, 0.0135), (0.462, 0.407, 9, 0.0, 0.016))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / n
            if gap and abs((a + math.pi) % (2 * math.pi) - math.pi) < gap or r > 2 and math.cos(a) < -0.6:      # parted in front; the bud hides the uppermost behind
                continue
            scale(f"scale{r}_{i}", a, top, low, 2 * math.pi * 0.1 / n * 1.24, lift, 0.012)
    scale("front", 0.0, 0.38, 0.283, 0.075, 0.0125, 0.012)


def add_body(b):
    T = [(0, 0.0, 0.592), (0, -0.002, 0.556), (0, -0.006, 0.525), (0, 0.0, 0.478), (0, 0.004, 0.43), (0, 0.004, 0.36), (0, 0.004, 0.29), (0.002, 0.004, 0.22), (0.006, 0.014, 0.16), (0.012, 0.034, 0.108), (0.012, 0.062, 0.086)]
    W = [0.0185, 0.021, 0.041, 0.0325, 0.05, 0.078, 0.082, 0.055, 0.03, 0.0185, 0.008]; D = [0.0185, 0.021, 0.031, 0.028, 0.04, 0.056, 0.06, 0.044, 0.028, 0.018, 0.008]
    L = Limb(T, D, W, (0, -1, 0)); b.add("trunk", L.solid(0, 1, 60, 36), SKIN, "body")
    b.paint(lambda P: smoothstep(0.30, 0.255, P[:, 2]) * smoothstep(0.016, 0.026, np.abs(P[:, 0]) + 0.35 * np.clip(0.2 - P[:, 2], 0, 1) + 0.6 * np.clip(P[:, 1], 0, 1)), LILAC, on=["trunk"])
    b.paint(lambda P: smoothstep(0.155, 0.135, P[:, 2]), "#DDB2D0", on=["trunk"])
    face = L.plane if hasattr(L, "plane") else None
    at = lambda s: (lambda u, v, l: L.at(s * np.degrees(np.asarray(u) / 0.05), np.interp(np.asarray(v), ZS, TS), l))
    tt = np.linspace(0, 1, 200); zz = L.at(np.zeros(200), tt, 0.0)[:, 2]; o = np.argsort(zz); ZS, TS = zz[o], tt[o]
    for s, side in ((1, "R"), (-1, "L")):
        # The rose swirls on the tail, the leaves at the waist and the breast
        b.add(f"swirl{side}", cutout(at(s), brush([(0.014, 0.285), (0.024, 0.255), (0.02, 0.225), (0.012, 0.19), (0.006, 0.155)], 0.013), 0.003, 0.006, 0.014), ROSE, "body", fuse=False, surface="skin")
        b.add(f"curl{side}", cutout(at(s), brush([(0.03, 0.205), (0.046, 0.215), (0.052, 0.236), (0.042, 0.25), (0.033, 0.24), (0.04, 0.231)], 0.0085), 0.0032, 0.006, 0.014), "#E6B0C8", "body", fuse=False, surface="skin")
        b.add(f"leafw{side}", cutout(at(s), smooth([(0.052, 0.476), (0.054, 0.45), (0.036, 0.432), (0.014, 0.408), (0.026, 0.446)], 3), 0.004, 0.007, 0.014), ROSE, "body", fuse=False, surface="skin")
        b.add(f"leafb{side}", cutout(at(s), smooth([(0.03, 0.532), (0.036, 0.522), (0.018, 0.506), (0.002, 0.478), (0.008, 0.508)], 3), 0.0035, 0.006, 0.014), ROSE, "body", fuse=False, surface="skin")
        # The golden curl the feathers spring from
        q = scroll_at((0.026 * s, -0.047, 0.545), (0, 0, 1), (s, 0, 0), 0.003, 0.0165, 1.5, 0, start=0.6)
        q = [np.array([0.05 * s, -0.035, 0.575])] + q; V, F = tube(q, [0.008] + list(np.linspace(0.0088, 0.0062, len(q) - 1)), seg=9, per=2)
        b.add(f"clasp{side}", outward((V, F)), GOLD, "body", fuse=False, surface="metal")
    # The arms, thin and open, with long fingers
    S, E, H = np.array([0.036, 0.0, 0.54]), np.array([0.082, -0.012, 0.482]), np.array([0.13, -0.048, 0.418])
    b.add("arm", tube([S, S * 0.5 + E * 0.5 + (0.004, 0, 0.002), E, E * 0.5 + H * 0.5 + (0.003, 0, -0.003), H], [0.0165, 0.0145, 0.013, 0.0125, 0.0105], seg=14), SKIN, "arm{s}", mirror=True)
    d = unit(0.55, -0.35, -0.8)
    b.add("hand", ell(H + d * 0.008, (0.0125, 0.0115, 0.016), rot=(0, -30, 0)), SKIN, "arm{s}", mirror=True)
    for i, g in enumerate((-0.35, 0.05, 0.42)):
        e = unit(*(d + np.array([g, -0.1, g * 0.6]))); p = H + d * 0.014
        b.add(f"finger{i}", outward(tube([p, p + e * 0.018, p + e * 0.036 + (0.002, 0, -0.002)], [0.0062, 0.0056, 0.0025], seg=8, per=3)), SKIN2, "arm{s}", fuse=False, mirror=True, surface="skin")


HC = np.array([0, -0.022, 0.648])


def add_head(b):
    b.add("skull", ell(HC + (0, 0.004, 0.012), (0.052, 0.05, 0.051)), SKIN, "head")
    b.add("jaw", ell(HC + (0, -0.014, -0.022), (0.036, 0.036, 0.042)), SKIN, "head")
    b.add("chin", ell(HC + (0, -0.026, -0.05), (0.016, 0.018, 0.016)), SKIN, "head")
    b.add("nose", tube([HC + (0, -0.048, 0.002), HC + (0, -0.056, -0.024)], [0.004, 0.0062], seg=10), SKIN, "head")
    # The ears: two fins a side, pointing out and back
    for i, (d, L_, w) in enumerate((((0.86, 0.35, 0.42), 0.062, 0.02), ((0.8, 0.5, -0.05), 0.04, 0.014))):
        d = unit(*d); p = HC + (0.04, 0.008, 0.002 - 0.016 * i); f = unit(0.3, -0.9, 0.2)
        V, F = tube([p, p + d * L_ * 0.4, p + d * L_ * 0.75 + (0, 0, 0.004), p + d * L_ + (0, 0, 0.012)], [w * 0.8, w, w * 0.55, 0.001], seg=12, per=4); n = f - d * (f @ d); n /= np.linalg.norm(n)
        V = V - np.outer((V - p) @ n * 0.62, n); b.add(f"ear{i}", outward((V, F)), None, "head", tint=ramp(np.clip((V - p) @ d / L_, 0, 1), [(0, SKIN), (1, "#B87DBB")]), fuse=False, mirror=True, surface="skin")
    # The antlers: a tall one that rolls over inward, a small curl before it, a low one at the temple
    X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    def antler(nm, stem, c, r1, r0, turns, R, start, hand):
        P = [np.array(q, float) for q in stem] + scroll_at(c, X, Z, r0, r1, turns, 0, n=15, hand=hand, start=start)
        V, F = tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 0.8, 1], [R, R * 0.92, R * 0.72, R * 0.55]), seg=9, per=2); Q = spline(P, n=90); t = ((V[:, None] - Q[None]) ** 2).sum(2).argmin(1) / 89
        b.add(nm, outward((V, F)), None, "head", tint=ramp(t, HORN), fuse=False, mirror=True, surface="skin")
    antler("tall", [(0.016, -0.05, 0.69), (0.033, -0.032, 0.715), (0.069, -0.018, 0.735), (0.087, -0.012, 0.759)], (0.063, -0.008, 0.768), 0.0245, 0.007, 1.35, 0.0098, 0.1, 1)
    antler("mid", [(0.014, -0.054, 0.688), (0.023, -0.052, 0.708), (0.022, -0.052, 0.722)], (0.034, -0.052, 0.728), 0.0125, 0.005, 1.1, 0.0068, math.pi, -1)
    antler("low", [(0.03, -0.044, 0.672), (0.058, -0.036, 0.676), (0.078, -0.03, 0.69)], (0.068, -0.03, 0.704), 0.0145, 0.005, 1.2, 0.0072, -0.5, 1)


def add_crest(b):
    """Its hair: broad petals combed back from between the antlers over the crown and the nape, the outer ones' tips lifted clear."""
    c, R = HC + (0, 0.004, 0.012), np.array([0.052, 0.05, 0.051])
    for i, (side, f0, f1, w, lift) in enumerate(((62, 12, 88, 0.0165, 0.34), (38, 4, 104, 0.0185, 0.24), (17, -2, 112, 0.0185, 0.17), (0, -6, 96, 0.019, 0.26))):
        for s in (1, -1) if side else (1,):
            t = np.linspace(0, 1, 5); q = np.radians(f0 + (f1 - f0) * t); a = np.radians(side * (0.55 + 0.45 * smoothstep(0, 0.5, t))) * s
            d = np.stack([np.sin(a), np.sin(q) * np.cos(a), np.cos(q) * np.cos(a)], 1); P = c + d * R * (np.array([0.97, 1.03, 1.07, 1.12, 1 + lift]) + 0.02 * (side < 20) + 0.03 * (side == 0))[:, None]
            V, F = tube(P, [w * 0.5, w, w * 1.02, w * 0.7, 0.0012], seg=8, per=3); L = spline(P, n=40); k_ = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); n = L[k_] - c; n /= np.linalg.norm(n, axis=1, keepdims=True)
            V = V - ((V - L[k_]) * n).sum(1)[:, None] * n * 0.5; b.add(f"crest{i}{s}", outward((V, F)), None, "head", tint=ramp(k_ / 39, [(0, "#A9709F"), (1, "#8F5C94")]), fuse=False, surface="skin")          # a mauve of its own: the shiny one's hair is dark where its antlers are pink


def feather_tint(t, s):
    C = ramp(t, [(0, "#A899D8"), (0.2, "#C5B8E6"), (0.42, "#DDD0EC"), (0.66, "#EAB0DA"), (0.84, "#D79BDA"), (1, "#A986D2")])
    return C * (1 + 0.07 * np.sin(26 * t + 7 * np.abs(s)))[:, None] * (1 - 0.08 * np.abs(s))[:, None]


EYEDROP = [(0.975, 0.0), (0.9, 0.36), (0.8, 0.42), (0.735, 0.2), (0.73, -0.12), (0.79, -0.36), (0.88, -0.32)]
FMARKS = [(smooth(EYEDROP, 3), "#F06CC0", None), (smooth([(0.855 + (t - 0.855) * 0.82, s * 0.8) for t, s in EYEDROP], 3), "#FBE6F6", None), (ring((0.835, 0.02), (0.058, 0.2), 18), "#A98BDC", None), (ring((0.795, 0.03), (0.024, 0.09), 14), "#FFFFFF", (1, 1, 1)),
          (brush([(0.3, 0.2), (0.4, 0.5), (0.5, 0.42), (0.6, 0.66)], [0.03, 0.07, 0.05, 0.01]), "#F3F0FF", None), (brush([(0.36, -0.2), (0.46, -0.36), (0.56, -0.62), (0.7, -0.52)], [0.02, 0.06, 0.05, 0.01]), "#F587CB", None)]


def lelenui(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_plates(b); add_shell(b); add_skirt(b); add_body(b); add_head(b); add_crest(b)
    # The ring of four feathers
    plume(b, "upper", (0.034, -0.05, 0.556), (0.86, 0.06, 0.52), (0.42, -0.9, 0.1), 0.292, 0.053, feather_tint, FMARKS, up=(0.34, 0.68), dn=(0.42, 0.72), bow=0.06, curl=0.03)
    plume(b, "lower", (0.034, -0.056, 0.546), (0.97, -0.08, -0.12), (0.36, -0.9, 0.2), 0.268, 0.049, feather_tint, FMARKS, up=(0.36, 0.66), dn=(0.3, 0.7), bow=0.03, curl=-0.03)
    # The flame on its brow, its brows and its small closed mouth, laid on the head as it will be
    G = 1.2; g = b.grow((0, -0.01, 0.602), G); big = lambda P: [(u * G, v * G) for u, v in P]      # a small head is lost at the game's size
    tree = b.skin(0.0054, 4); at = cast_on(tree, (0, -1, 0.5), o=g(HC + (0, -0.03, 0.036)))
    b.add("flame", cutout(at, smooth(big([(0, -0.028), (-0.0095, -0.008), (-0.008, 0.008), (0.001, 0.028), (-0.002, 0.012), (0.004, 0.002), (0.0095, 0.012), (0.009, -0.006)]), 3), 0.0028, 0.005, 0.01), "#CC5E9C", "head", fuse=False, surface="skin")
    at = cast_on(tree, (0, -1, 0.0), o=g(HC + (0, -0.03, 0.0)))
    b.add("mouth", cutout(at, smooth(big([(-0.0125, -0.0375), (-0.004, -0.0355), (0, -0.0365), (0.004, -0.0355), (0.0125, -0.0375), (0, -0.0415)]), 3), 0.0026, 0.004, 0.008), "#A04A84", "head", fuse=False, surface="skin")
    for s, side in ((1, "R"), (-1, "L")):
        at = cast_on(tree, (0.35 * s, -0.9, 0.25), o=g(HC + (0.023 * s, -0.036, 0.0255)))
        b.add(f"brow{side}", cutout(at, brush(big([(-0.013 * s, -0.0045), (0.0, 0.0025), (0.015 * s, 0.003)]), 0.009, 9), 0.0028, 0.005, 0.01), "#B8559A", "head", fuse=False, surface="skin")
    b.build(voxel=0.0054, smooth=4, band=0.004, wband=0.035)

    def look(u, v):
        r = (u / 0.62) ** 2 + (v / 0.8) ** 2; return ramp(np.clip(r, 0, 1.6), [(0, "#FFFFFF"), (0.7, "#FFF0FA"), (1.1, "#F9B4E2"), (1.6, "#EE84CC")])
    O = [(-1, -0.42), (-0.55, 0.32), (0.05, 0.78), (0.6, 0.86), (1.05, 0.72), (0.86, 0.1), (0.45, -0.52), (-0.1, -0.72), (-0.6, -0.66)]
    lit_eyes(b, g(HC + (0.0262, -0.04, -0.001)), (0.42, -0.9, 0.05), (0.0268, 0.0185), smooth(O, 3), look, "#9C3478", rim="#9C3478", glow=(1, 0.75, 0.92), cut=(0.3, 0.4))
    k.export(out)


if __name__ == "__main__":
    lelenui(*args())
