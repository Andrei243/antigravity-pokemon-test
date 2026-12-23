# Lumifathom (No. 2457 of our own, grown from Lumineon) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lumifathom.py -- <the export's Lumifathom.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2457-Lumifathom.jpg): Lumineon gone down into the deep: a round
# headed indigo fish with great blue eyes, a long lure bowed out from its brow to a drop of pink light, the pink spots
# of its tail now a row down each side, ringed in cyan; its butterfly's fins grown and doubled (a great pair, a lesser
# pair behind it, two pairs below and a tail in two streamers), each drawn with drops of light: a cyan and teal line
# round a pink eye.
# For others: Fin (a cupped plane that takes shapes in a drawing's own pixels), Fin.line (a stroke of light through
# it, its colour running along it), Fin.drop (a drop-shaped loop round an eye), ease (a share of a bone's swing).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, eye_look, sibling, args

g = sibling("glacirune"); Bird, ramp, steady = g.Bird, g.ramp, g.steady
cutout = sibling("totemsight").cutout; build_worn = sibling("scimitail").build_worn

INDIGO, INDIGO2, DEEP, SEA = "#2B3276", "#363F8C", "#1A2050", "#173F62"
CYAN, TEAL, PINK, PINK2, MAGENTA, INK, PALE = "#2FD6F6", "#26B0A6", "#FD8CF2", "#FFC0FA", "#B24CC4", "#0E1233", "#D4F6FF"
LIGHT = (0.1, 0.5, 0.6)                                   # what tells the game a piece gives its own light; its colours are its own


class Fin:
    """
    A fin's plane, cupped a little: root is where the drawing's pixel px0 lies, ex the way its pixels run to the right,
    up the way they run upward, size a pixel's length, turn degrees it is swung up about its root.
    """

    def __init__(self, b, name, bone, root, px0, ex, up, size, turn=0.0, cup=0.0, mirror=True):
        self.b, self.name, self.bone, self.o, self.p0, self.s, self.cup, self.mirror, self.n_ = b, name, bone, np.array(root, float), np.array(px0, float), size, cup, mirror, 0
        ex, up = unit(*ex), np.array(up, float); up = unit(*(up - ex * (up @ ex))); q = math.radians(turn)
        self.ex, self.up = ex * math.cos(q) + up * math.sin(q), up * math.cos(q) - ex * math.sin(q); self.n = np.cross(self.ex, self.up)

    def at(self, u, v, lift):
        a, z = (np.ravel(u) - self.p0[0]) * self.s, (self.p0[1] - np.ravel(v)) * self.s; h = np.ravel(lift) + self.cup * (a * a + z * z)
        return self.o + a[:, None] * self.ex + z[:, None] * self.up + h[:, None] * self.n

    def _add(self, tag, shape, tint, glow=None):
        self.b.add(f"{self.name}{tag}{self.n_}", shape, None, self.bone, tint=tint, fuse=False, mirror=self.mirror, glow=glow, surface="skin"); self.n_ += 1

    def plate(self, outline, thick=0.008, edge=26.0, fine=34.0, tones=(INDIGO, SEA)):
        """The fin itself, indigo along its edge and at its root, the deep's green within."""
        q = spline([(x, y, 0.0) for x, y in outline], per=4, closed=True)[:, :2]
        V, F = cutout(self.at, q, thick / 2, thick, fine); d = V - self.o; a, z = d @ self.ex / self.s + self.p0[0], self.p0[1] - d @ self.up / self.s
        away = np.sqrt(((np.stack([a, z], 1)[:, None] - q[None]) ** 2).sum(2)).min(1); near = np.hypot(a - self.p0[0], z - self.p0[1])
        t = (smoothstep(edge * 0.25, edge, away) * smoothstep(20, 110, near))[:, None]
        self._add("plate", (V, F), srgb(tones[0]) * (1 - t) + srgb(tones[1]) * t)

    def line(self, pts, wide, stops, closed=False, thick=0.0135, per=6):
        """A stroke of light, thicker than the fin so that both its faces show it."""
        L = spline([(x, y, 0.0) for x, y in pts], per=per, closed=closed)[:, :2]; m = len(L)
        T = (np.roll(L, -1, 0) - np.roll(L, 1, 0)) if closed else np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        N = np.stack([-T[:, 1], T[:, 0]], 1); w = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(wide)), wide)[:, None] / 2; h = thick / 2
        V = np.stack([self.at(*(L + N * w).T, np.full(m, h)), self.at(*(L - N * w).T, np.full(m, h)), self.at(*(L - N * w).T, np.full(m, -h)), self.at(*(L + N * w).T, np.full(m, -h))], 1).reshape(-1, 3)
        F = [[i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % m) * 4 + (j + 1) % 4, ((i + 1) % m) * 4 + j] for i in range(m if closed else m - 1) for j in range(4)]
        if not closed:
            F += [[3, 2, 1, 0], [m * 4 - 4 + j for j in range(4)]]
        c = stops(L) if callable(stops) else ramp(np.linspace(0, 1, m), stops)
        self._add("line", outward((V, F)), np.repeat(c, 4, axis=0), LIGHT)

    def eye(self, c, r, turn=0.0, thick=0.0165, tones=(PINK, PINK2)):
        """A round of pink light, paler at its middle."""
        q = math.radians(turn); O = [(c[0] + r[0] * math.cos(h) * math.cos(q) + r[1] * math.sin(h) * math.sin(q), c[1] - r[0] * math.cos(h) * math.sin(q) + r[1] * math.sin(h) * math.cos(q)) for h in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
        n = len(O); X = np.array([c] + O); V = np.vstack([self.at(X[:, 0], X[:, 1], np.full(n + 1, thick / 2)), self.at(X[:, 0], X[:, 1], np.full(n + 1, -thick / 2))])
        F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[n + 1, n + 2 + (i + 1) % n, n + 2 + i] for i in range(n)] + [[1 + i, n + 2 + i, n + 2 + (i + 1) % n, 1 + (i + 1) % n] for i in range(n)]
        C = np.vstack([srgb(tones[1]), np.tile(srgb(tones[0]), (n, 1))]); self._add("eye", outward((V, F)), np.vstack([C, C]), LIGHT)

    def drop(self, p0, c, r, wide=10.0, eye=0.5, squash=0.8):
        """A loop of light from a point p0, swelling to a round of radius r about c, and the pink eye in it."""
        p0, c = np.array(p0, float), np.array(c, float); d = c - p0; L = np.linalg.norm(d); d /= L; e = np.array([-d[1], d[0]])
        O = [p0] + [p0 + d * L * t + e * r * w for t, w in ((0.3, 0.2), (0.62, 0.62))] + [c + d * r * math.cos(h) + e * r * math.sin(h) for h in np.radians([95, 55, 15, -25, -65, -100])] + [p0 + d * L * t - e * r * w for t, w in ((0.6, 0.55), (0.28, 0.16))]
        tone = lambda P: ramp(np.clip((P - p0) @ d / (L + r), 0, 1), [(0, MAGENTA), (0.22, "#6F7FD8"), (0.45, TEAL), (0.68, CYAN), (1, CYAN)])
        self.line(O, [wide], tone, closed=True, per=5)
        if eye:
            self.eye(c, (r * eye, r * eye * squash), turn=-math.degrees(math.atan2(d[1], d[0])))


GREAT = [(440, 452), (505, 392), (570, 308), (655, 215), (760, 146), (855, 113), (925, 113), (934, 128), (890, 142), (850, 165), (828, 200), (822, 236), (796, 258), (776, 280), (772, 322), (745, 350), (720, 362), (712, 396), (686, 428), (652, 440), (638, 464), (598, 481), (540, 484), (480, 472)]
HIND = [(632, 482), (690, 452), (730, 425), (790, 404), (855, 402), (864, 411), (825, 416), (798, 432), (792, 458), (764, 474), (752, 496), (785, 512), (806, 540), (806, 552), (775, 540), (735, 540), (700, 530), (660, 505)]
LOWER = [(436, 556), (500, 582), (555, 600), (590, 628), (594, 662), (584, 690), (604, 715), (610, 750), (662, 800), (655, 810), (600, 792), (545, 752), (500, 700), (468, 635)]
PELVIC = [(598, 562), (640, 580), (680, 618), (715, 668), (732, 716), (722, 742), (724, 790), (728, 830), (742, 866), (772, 882), (782, 914), (760, 912), (722, 880), (690, 830), (668, 760), (648, 690), (625, 625)]
TAIL = [(758, 612), (800, 600), (858, 603), (918, 634), (958, 690), (974, 750), (966, 806), (954, 806), (944, 774), (948, 738), (928, 712), (900, 714), (882, 738), (858, 748), (849, 788), (860, 832), (892, 864), (940, 874), (988, 876), (978, 892), (930, 908), (878, 898), (828, 858), (790, 792), (766, 720), (752, 660)]


def add_fins(b):
    glint = [(0, CYAN), (1, CYAN)]; root = [(0, MAGENTA), (0.5, MAGENTA), (1, "#7C70D8")]; sea = [(0, "#3C6FC8"), (0.4, TEAL), (1, CYAN)]
    f = Fin(b, "great", "fin{s}", (0.03, 0.0, 0.322), (455, 452), (0.78, 0.62, 0), (0.1, -0.05, 1), 0.00076, turn=12, cup=-0.35)
    f.plate(GREAT)
    f.drop((596, 322), (747, 216), 43, wide=11, eye=0.52); f.drop((560, 404), (720, 327), 34, eye=0.52); f.drop((548, 440), (652, 408), 25, eye=0.54)
    f.line([(520, 470), (570, 456), (610, 458), (622, 466), (604, 474), (560, 470)], [6], sea, closed=True)
    f.line([(518, 420), (560, 380), (600, 330)], [3, 13, 3], root); f.line([(505, 442), (560, 420), (610, 398)], [3, 12, 3], root)
    f.line([(775, 163), (800, 152), (820, 150)], [3, 13, 3], glint); f.line([(784, 246), (794, 236), (798, 228)], [4, 12, 3], glint); f.line([(690, 388), (704, 385), (712, 380)], [4, 11, 3], glint)
    for x, y, r in ((856, 130, 6.5), (884, 126, 5.5), (910, 124, 4.5)):
        f.eye((x, y), (r, r), tones=(CYAN, PALE))
    h = Fin(b, "hind", "body", (0.024, 0.118, 0.296), (640, 486), (0.82, 0.57, 0), (0.12, -0.05, 1), 0.0007, turn=10, cup=-0.4)
    h.plate(HIND, edge=18); h.drop((690, 482), (766, 436), 20, wide=8, eye=0.55); h.drop((690, 500), (738, 486), 14, wide=7, eye=0); h.drop((700, 512), (748, 522), 11, wide=6, eye=0.6)
    h.line([(652, 488), (690, 470)], [3, 9, 3], root)
    p = Fin(b, "lower", "fin2{s}", (0.034, -0.02, 0.236), (450, 566), (0.72, 0.69, 0), (0.25, 0.0, 1), 0.00066, turn=10, cup=0.35)
    p.plate(LOWER, edge=20); p.drop((484, 592), (558, 660), 25, eye=0.54); p.drop((500, 650), (572, 726), 27, eye=0.56)
    p.line([(470, 585), (520, 602), (560, 625)], [3, 9, 3], root); p.line([(608, 762), (622, 775), (636, 786)], [3, 9, 3], glint)
    q = Fin(b, "pelvic", "body", (0.022, 0.1, 0.236), (612, 570), (0.76, 0.65, 0), (0.18, 0.0, 1), 0.00067, turn=24, cup=0.3)
    q.plate(PELVIC, edge=16); q.drop((640, 600), (704, 744), 21, wide=8.5, eye=0.7, squash=0.6); q.line([(636, 590), (680, 640), (710, 690)], [3, 8, 3], sea); q.eye((752, 886), (17, 10), turn=-38)
    q.line([(676, 720), (690, 780), (712, 830)], [3, 8, 3], root)
    t = Fin(b, "tail", "tailFin", (0.012, 0.238, 0.226), (775, 625), (0.6, 0.8, 0), (0, 0, 1), 0.00066, turn=22, cup=0.15, mirror=False)
    t.plate(TAIL, thick=0.0095); t.drop((800, 626), (874, 694), 25, eye=0.62, squash=0.7); t.drop((784, 652), (834, 750), 28, eye=0.62, squash=0.68)
    t.line([(810, 614), (860, 622), (900, 650), (936, 700)], [3, 9, 8, 3], [(0, MAGENTA), (0.5, "#7C70D8"), (1, MAGENTA)]); t.line([(776, 690), (800, 770), (850, 838)], [3, 9, 3], [(0, TEAL), (0.6, MAGENTA), (1, MAGENTA)])
    for c, r, a in (((957, 768), (21, 10), 85), ((926, 885), (25, 10.5), 5)):
        t.eye(c, (r[0] * 1.5, r[1] * 1.45), turn=a, thick=0.0145, tones=(CYAN, CYAN)); t.eye(c, (r[0] * 0.85, r[1] * 0.85), turn=a, thick=0.0175)


HC, HR = np.array([0, -0.108, 0.28]), np.array([0.0665, 0.077, 0.062])
SPINE = [(0, -0.09, 0.28), (0, 0.0, 0.284), (0, 0.09, 0.277), (0, 0.17, 0.257), (0.004, 0.225, 0.234), (0.012, 0.262, 0.212)]
GIRTH = [0.058, 0.0635, 0.053, 0.036, 0.024, 0.016]


def add_body(k):
    V, F = tube(SPINE, GIRTH, seg=24); k.add("body", (V * (0.92, 1, 1), F), INDIGO, "body")
    k.add("tail", tube(SPINE[3:], [r * 1.02 for r in GIRTH[3:]], seg=20), INDIGO, "tail")
    k.add("head", ell(HC, HR), INDIGO, "head")
    k.add("snout", ell(HC + (0, -0.05, -0.012), (0.046, 0.043, 0.034)), INDIGO, "head")
    k.add("jaw", ell(HC + (0, -0.042, -0.03), (0.046, 0.044, 0.022)), INDIGO, "head")
    k.add("brow", tube([HC + (0, 0.01, 0.045), HC + (0, -0.022, 0.07), LURE[0]], [0.032, 0.02, 0.0125]), INDIGO, "head")
    k.add("cheek", ell(HC + (0.034, -0.012, -0.012), (0.036, 0.05, 0.042)), INDIGO, "head", mirror=True)


LURE = [HC + np.array(p) for p in ((0, -0.05, 0.088), (0.0, -0.105, 0.122), (0.0, -0.165, 0.112), (0.0, -0.198, 0.062), (0.0, -0.203, 0.02), (0.0, -0.2, -0.012))]
BULB = LURE[-1] + np.array([0, 0.002, -0.036])


def add_lure(b):
    L = spline([HC + np.array((0, -0.028, 0.07))] + LURE, n=40); t = np.linspace(0, 1, 40); R = np.interp(t, [0, 0.12, 0.45, 0.75, 0.9, 1], [0.014, 0.0115, 0.0082, 0.0078, 0.0095, 0.015])
    V, F = outward(tube(L, R, seg=12, per=1)); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
    b.add("rod", (V, F), None, "head", tint=ramp(t[j], [(0, INDIGO), (0.6, INDIGO2), (0.74, "#2C6CC0"), (0.88, CYAN), (1, "#5CE8FA")]), fuse=False, surface="skin")
    # the drop: cyan where it hangs and round its foot, pink light within, two glints
    drop = lambda V: V * np.stack([1 - 0.32 * np.clip(V[:, 2], 0, 1) ** 1.2] * 2 + [np.ones(len(V))], 1)
    V, F = ell(BULB, (0.034, 0.034, 0.044), deform=drop, sub=4); z = (V[:, 2] - BULB[2]) / 0.044
    b.add("bulb", (V, F), None, "head", tint=ramp((z + 1) / 2, [(0, CYAN), (0.8, CYAN), (1, "#5CE8FA")]), fuse=False, glow=LIGHT, surface="skin")
    for i, a in enumerate((31.5, -149)):                                                    # a round of pink bulging toward each of the game's cameras, the cyan left as its rim
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); e = np.cross(d, (0, 0, 1.0))
        V, F = ell((0, 0, 0), (0.0255, 0.0165, 0.0335), sub=3); V = V[:, :1] * e + V[:, 1:2] * d + V[:, 2:] * (0, 0, 1.0) + BULB + d * 0.0225 - (0, 0, 0.003); z = np.clip((V[:, 2] - BULB[2]) / 0.066 + 0.5, 0, 1)
        b.add(f"core{i}", outward((V, F)), None, "head", tint=ramp(z, [(0, "#EE78E4"), (0.5, PINK), (1, "#FFB4F8")]), fuse=False, glow=LIGHT, surface="skin")
        b.k.add(f"glint{i}", ell(BULB + d * 0.0345 - e * 0.0085 * np.sign(a) + (0, 0, 0.0135), (0.0055, 0.0055, 0.0085), sub=2), "#FFF4FF", "head", fuse=False, glow=LIGHT)


# along its side, in the drawing's pixels: place, radius, how it is ringed (2 a ring stood off it, 1 a rim, 0 plain)
ROW = ((445, 508, 9, 0), (489, 510, 15, 2), (531, 505, 8, 0), (566, 511, 13, 1), (605, 518, 12.5, 1), (643, 531, 10.5, 1), (676, 549, 9.5, 1), (704, 567, 7.5, 0), (728, 585, 6, 0), (748, 603, 5, 0), (462, 488, 5, 0), (512, 487, 5, 0), (510, 532, 5, 0), (588, 495, 4.5, 0), (584, 535, 4.5, 0))


def add_marks(b, tree):
    k = b.k; S = 0.00078
    def side(s):
        def at(u, v, l):
            out = []
            for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                q = tree.ray_cast(Vector((0.3 * s, x, y)), Vector((-s, 0, 0))); out.append(np.array(q[0]) + np.array(q[1]) * h if q[0] is not None else np.array([0.01 * s, x, y]))
            return np.array(out)
        return at
    n = 0
    for s in (1, -1):
        def disc(y, z, r, colour, lift, glow=LIGHT):
            nonlocal n
            O = [(y + r * math.cos(h), z + r * math.sin(h)) for h in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
            k.add(f"spot{n}", cutout(side(s), O, lift, 0.0075, 0.013), colour, "body", fuse=False, glow=glow, surface="skin"); n += 1
        for x, y, r, kind in ROW:
            Y, Z, r = (x - 470) * S, 0.281 + (510 - y) * S * 0.72, r * S * 1.12
            if kind == 2:
                disc(Y, Z, r * 1.75, CYAN, 0.0018); disc(Y, Z, r * 1.32, INDIGO, 0.0027, None); disc(Y, Z, r, PINK, 0.0036)
            elif kind == 1:
                disc(Y, Z, r * 1.5, CYAN, 0.0018); disc(Y, Z, r * 0.95, PINK, 0.003)
            else:
                disc(Y, Z, r, PINK, 0.002)
        # flecks along the back and over the gill
        for Y, Z, r in ((-0.118, 0.332, 0.0045), (-0.09, 0.333, 0.0045), (-0.02, 0.334, 0.0045), (-0.052, 0.33, 0.0036), (0.115, 0.307, 0.0045), (0.145, 0.296, 0.004), (0.172, 0.283, 0.0034), (-0.055, 0.313, 0.0034)):
            disc(Y, Z, r, "#6FE2F8", 0.0018)
    # the gill's edge and the mouth
    for s in (1, -1):
        G = [side(s)([y], [z], [0.0008])[0] for y, z in ((-0.045, 0.322), (-0.03, 0.29), (-0.036, 0.255), (-0.062, 0.23))]
        k.add(f"gill{s}", tube(G, [0.0015, 0.0034, 0.0034, 0.0015], seg=6, per=5), DEEP, "head", fuse=False)
        M = []
        for a, z in ((0, 0.2645), (22, 0.2665), (46, 0.263), (70, 0.2545), (88, 0.246)):
            r = math.radians(a); o = np.array([math.sin(r) * s, -math.cos(r), 0]); q = tree.ray_cast(Vector(np.array([0, -0.135, z]) + o * 0.2), Vector(-o)); M.append(np.array(q[0]) + o * 0.0004)
        k.add(f"mouth{s}", tube(M, [0.0034, 0.0036, 0.0038, 0.0034, 0.0016], seg=8, per=5), INK, "head", fuse=False)


def look(u, v):
    r = np.hypot(u, v); t = np.clip(0.5 - 0.62 * v, 0, 1)
    c = ramp(t, [(0, "#1B2E78"), (0.4, "#2B62B4"), (0.75, "#4FB4E4"), (1, "#A6ECFA")])
    c[np.hypot(u + 0.04, v - 0.08) < 0.44] = srgb("#0E1440")
    c[np.hypot((u + 0.24) / 0.27, (v - 0.36) / 0.27) < 1] = (1, 1, 1)
    c[np.hypot((u - 0.3) / 0.14, (v + 0.34) / 0.14) < 1] = srgb(PALE)
    return c


def brow_cut(th, at=0.2, slope=0.5):
    """A round eye's outline cut straight by a brow that falls toward the nose: the Fierce eye, rim and all."""
    d = math.sin(th) - slope * math.cos(th)
    return min(1.0, at / d) if d > 1e-6 else 1.0


def ease(ob, share):
    """Loose or fused, whatever hangs on the bones named follows each in its share and the body for the rest."""
    body = ob.vertex_groups["body"]; G = {q.index: s for q in ob.vertex_groups for p, s in share.items() if q.name.startswith(p)}
    for v in ob.data.vertices:
        w = {q.group: q.weight for q in v.groups}; mine = [i for i in w if i in G and w[i] > 0]
        if mine:
            body.add([v.index], w.get(body.index, 0.0) + sum(w[i] * (1 - G[i]) for i in mine), "REPLACE")
            for i in mine:
                ob.vertex_groups[i].add([v.index], w[i] * G[i], "REPLACE")


def lumifathom(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k)
    k.paint(lambda P: 0.6 * smoothstep(0.255, 0.225, P[:, 2] + 0.18 * np.clip(P[:, 1], 0, 1)), INDIGO2)
    k.paint(lambda P: 0.55 * smoothstep(0.31, 0.345, P[:, 2]), DEEP)
    tree = b.skin(0.0042, 4)
    add_marks(b, tree); add_fins(b); add_lure(b)
    ob = build_worn(b, ["spot"], stiff=("spot",), voxel=0.0042, smooth=4, band=0.006, wband=0.035)
    ease(ob, SHARE)
    n = unit(0.72, -0.68, 0.16); p = HC + np.array([0.047, -0.044, 0.016])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0012), n * (s, 1, 1)) for s in (1, -1)]
    def eyes(state):
        shown = state in ("Open", "Fierce"); f = eye_look("Open" if shown else state, look, srgb(INDIGO), srgb(INK if shown else "#6FD4F0"), line=0.17)
        for s, (q, m) in zip((1, -1), E):
            o = (lambda th, s=s: brow_cut(th if s > 0 else math.pi - th)) if state == "Fierce" else None
            if shown:
                k.decal(q, m, (0.0262, 0.0262), INK, eps=0.0018, rings=6, segs=64, outline=o)
            k.decal(q, m, (0.022, 0.022), f if s > 0 else (lambda u, v, f=f: f(-u, v)), eps=0.003, rings=36, segs=96, surface="shell" if shown else None, outline=o)
    k.eye_states(eyes)
    k.export(out)


SHARE = {"fin": 0.6}


if __name__ == "__main__":
    lumifathom(*args())
