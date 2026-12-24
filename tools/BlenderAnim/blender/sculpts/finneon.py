# Finneon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/finneon.py -- <the export's Finneon.glb> <out.glb>
#
# From the references: a plump little fish, blunt at the nose and drawn up to its tail, midnight blue above and pale sky
# below with a pink stripe between them that runs from the nose up to the tail's root; a tall pink eye on the stripe with
# a dark arrow behind it; two rounded fins on its back like a rabbit's ears; and a tail like a butterfly's two wings, each
# a great lobe with a notch at its tip and a small one under it, each lobe with a round pink eye.
# It is written straight ahead and turned as it is added (Swim): yawed a little, its rear toward +X and its nose down, so
# that both of the game's cameras see its flank and the broad side of a wing. Its tail's wings are traced in the 3D
# picture's own pixels. lumineon.py, mantyke.py and mantine.py are made with the helpers here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout, Fin = sibling("totemsight").cutout, sibling("lumifathom").Fin
eyes_of, so, build_worn = sibling("excavabbit").eyes_of, sibling("somnarna"), sibling("scimitail").build_worn

NAVY, NAVY2, SKY, SKY2, SKY3, PINK, PINK2, INK = "#06283F", "#0B4064", "#9BDDF6", "#BDF2FE", "#80C6E4", "#FF5AA9", "#FF7CC2", "#0C1420"


# ==== a swimmer's frame ========================================================================================================
class Swim(Bird):
    """A kit whose measures are a swimmer's own, straight ahead and level: all that is added is turned about a place
    (yaw: its nose toward -X; pitch: its nose down; roll: its +X side up, degrees) and a mirrored part is made before the turn."""

    def __init__(self, k, about=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0):
        super().__init__(k); y, p, r = (math.radians(a) for a in (-yaw, pitch, roll)); self.c = np.array(about, float)
        Z = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
        X = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
        Y = np.array([[math.cos(r), 0, -math.sin(r)], [0, 1, 0], [math.sin(r), 0, math.cos(r)]]); self.R = Z @ X @ Y

    def out(self, V):
        return (np.asarray(V, float) - self.c) @ self.R.T + self.c

    def back(self, P):
        return (np.asarray(P, float) - self.c) @ self.R + self.c

    def add(self, name, shape, colour, bone, tint=None, mirror=False, **kw):
        V, F = shape
        for s, tag in ((1, "R"), (-1, "L")) if mirror else ((1, ""),):
            super().add(name + tag, (np.asarray(V, float) * (s, 1, 1), F if s > 0 else [list(f)[::-1] for f in F]), colour, bone.replace("{s}", tag or "R"), tint=tint, **kw)


def loft(rows, seg=28, n=40, power=2.0):
    """A body through sections (y, the middle's height, half its height, half its width), closed and rounded at both ends."""
    L = spline([(r[0], r[1], 0) for r in rows], n=n)[:, :2]; t = np.linspace(0, 1, len(rows)); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(rows)[:, :2], axis=0).T))]); u = np.linspace(0, d[-1], n)
    h, w = (spline([(a, r[i], 0) for a, r in zip(d, rows)], n=400) for i in (2, 3)); h, w = (np.maximum(np.interp(u, q[:, 0], q[:, 1]), 1e-3) for q in (h, w))
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); c, s = (np.sign(q) * np.abs(q) ** (2 / power) for q in (np.cos(a), np.sin(a)))
    V = [np.stack([w[i] * c, np.full(seg, L[i, 0]), L[i, 1] + h[i] * s], 1) for i in range(n)]
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    return outward((np.vstack(V), F))


def pad(root, tip, wide, thick, face, most=0.6, bend=(0, 0, 0), sub=26, seg=18):
    """A fleshy rounded fin from root to tip, wide across and thick through (half sizes), widest at a share of its length;
    face the way its broad side looks. Returns the shape and how far along each point is."""
    root, tip, bend = np.array(root, float), np.array(tip, float), np.array(bend, float); t = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, sub)); d = unit(*(tip - root)); f = unit(*face); f = unit(*(f - d * (f @ d))); s = np.cross(d, f)
    q = t ** (math.log(0.5) / math.log(most)); r = np.maximum(np.sin(np.pi * q) ** 0.62, 0.01); r = np.where(q < 0.5, 0.3 + 0.7 * r, r); r[0] = 0.02; a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = np.vstack([root + (tip - root) * t[i] + bend * math.sin(math.pi * t[i]) + r[i] * (wide * np.cos(a)[:, None] * s + thick * np.sin(a)[:, None] * f) for i in range(sub)])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(sub - 1) for j in range(seg)] + [list(range(seg))[::-1], [(sub - 1) * seg + j for j in range(seg)]]
    return outward((V, F)), np.repeat(t, seg)


class Vane(Fin):
    """Lumifathom's Fin, which takes shapes in a picture's pixels, for a fin of flesh: its middle lighter than its edge, its
    marks thicker plates that show on both its faces."""

    def shape(self, outline, thick, colour, per=5, fine=11.0, edge=None, smooth=True, shift=0.0, bulge=0.0):
        """An outline as a plate: colour one colour, (at its edge, within) over edge pixels, or a function of the pixels; bulge: how much thicker its middle is."""
        q = spline([(x, y, 0.0) for x, y in outline], per=per, closed=True)[:, :2] if smooth else np.array(outline, float)
        V, F = cutout(self.at, [tuple(p) for p in q], thick / 2, thick, fine); d = V - self.o; P = np.stack([d @ self.ex / self.s + self.p0[0], self.p0[1] - d @ self.up / self.s], 1)
        n = len(q); a, e = q, np.roll(q, -1, 0) - q; w = np.clip(((P[:, None] - a[None]) * e[None]).sum(2) / np.maximum((e * e).sum(1), 1e-9), 0, 1); away = np.sqrt(((P[:, None] - a[None] - w[..., None] * e[None]) ** 2).sum(2)).min(1)
        if bulge:
            top = (V - self.at(P[:, 0], P[:, 1], np.zeros(len(P)))) @ self.n > 0; V = V + self.n * ((np.where(top, 1, -1) * bulge * smoothstep(0, 28, away))[:, None])
        if shift:
            V = V + self.n * shift
        if callable(colour):                                                                        # worked out from each point's pixels
            tint = colour(P)
        elif isinstance(colour, str):
            tint = np.tile(srgb(colour), (len(V), 1))
        else:
            h = smoothstep(0, edge or 22, away)[:, None]; tint = srgb(colour[0]) * (1 - h) + srgb(colour[1]) * h
        self._add("p", (V, F), tint)


def round_px(c, a, b, turn=0.0, n=30):
    """An oval in pixels, turned (degrees, against the clock)."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); w = math.radians(turn); x, y = a * np.cos(t), b * np.sin(t)
    return [(c[0] + p * math.cos(w) + q * math.sin(w), c[1] - p * math.sin(w) + q * math.cos(w)) for p, q in zip(x, y)]


def smile(b, name, tree, pts, w, colour, bone="head"):
    """A drawn line on the skin, thickest at its middle: pts are (x, z) seen from the front."""
    f = so.Face(tree, (0, 0, 0), (0, -1, 0)); b.add(name, cutout(f.at, so.stroke(pts, w), 0.0022, 0.006, 0.006), colour, bone, fuse=False, surface="skin")


# ==== the fish =================================================================================================================
C = np.array([0, 0, 0.165])
ROWS = [(-0.152, -0.0145, 0.01, 0.012), (-0.146, -0.014, 0.031, 0.037), (-0.125, -0.0095, 0.0505, 0.055), (-0.08, -0.002, 0.0715, 0.069), (-0.015, 0.004, 0.083, 0.0745), (0.045, 0.0105, 0.078, 0.067), (0.1, 0.0235, 0.059, 0.049), (0.145, 0.039, 0.0365, 0.03), (0.18, 0.0505, 0.0195, 0.018), (0.2, 0.056, 0.012, 0.012)]
LINE = ([-0.16, -0.1, -0.04, 0.02, 0.08, 0.13, 0.17, 0.21], [-0.0135, -0.0165, -0.016, -0.0095, 0.007, 0.0285, 0.05, 0.072])

UPPER = [(306, 268), (316, 246), (334, 216), (356, 184), (382, 156), (408, 133), (430, 119), (442, 117), (443, 128), (437, 145), (427, 158), (442, 168), (450, 186), (453, 208), (448, 236), (436, 262), (416, 286), (390, 303), (362, 314), (338, 310), (318, 296)]
LOWER = [(309, 282), (324, 292), (342, 308), (356, 318), (364, 336), (361, 356), (350, 370), (335, 371), (322, 361), (313, 342), (310, 318)]


def tail_wings(b, root, lower=1.0):
    """Two butterfly's wings opened from the tail's root, 18 degrees either side of straight back (with the body's yaw both cameras see one broad and more than half of the other); lower: the small lobes' size."""
    q = math.radians(18); f = Vane(b, "wing", "tailFin", root, (306, 282), (math.sin(q), math.cos(q), 0), (0.1, 0, 1), 0.00093, cup=0.55)
    f.shape(UPPER, 0.0085, (SKY, SKY2), bulge=0.0022); f.shape(round_px((391, 240), 33, 62, turn=-27), 0.0165, (PINK, PINK2), edge=40, smooth=False)
    o = np.array([309.0, 284.0]); S = lambda P: [tuple(o + (np.array(p) - o) * lower) for p in P]
    f.shape(S(LOWER), 0.0085, (SKY, SKY2), bulge=0.0018, shift=0.0005); f.shape(S(round_px((338, 339), 16, 21.5, turn=6)), 0.0155, PINK, smooth=False)


def finneon(src, out, lower=1.0):
    k = Kit(src, coat="scales"); b = Swim(k, C, yaw=22, pitch=11); level = Swim(k, C, yaw=22)
    b.add("fish", (lambda s: (s[0] + (0, 0, C[2]), s[1]))(loft(ROWS)), SKY, "body")
    over = lambda P: P[:, 2] - C[2] - np.interp(P[:, 1], *LINE)
    slope = lambda P: 1 / np.sqrt(1 + np.interp(P[:, 1], [-0.05, 0.05, 0.12, 0.2], [0, 0.2, 0.45, 0.55]) ** 2)
    b.paint(lambda P: 0.7 * inside(P[:, 2] - C[2] + 0.045, 0.03), SKY3)
    b.paint(lambda P: 0.75 * smoothstep(-0.05, -0.012, P[:, 2] - C[2]), SKY2)
    b.paint(lambda P: inside(0.0095 - over(P) * slope(P), 0.0036), NAVY)
    b.paint(lambda P: 0.75 * inside(0.0095 - over(P) * slope(P), 0.0036) * inside(np.hypot((P[:, 1] + 0.05) / 0.06, (P[:, 2] - C[2] - 0.052) / 0.03) - 0.6, 0.4), NAVY2)
    b.paint(lambda P: inside(np.abs(over(P) * slope(P)) - 0.0095, 0.0036) * inside(P[:, 1] - 0.196, 0.004), PINK)
    tree = b.skin(0.0042, 4)
    smile(b, "mouth", tree, [(-0.021, 0.1375), (-0.01, 0.1335), (0.002, 0.1328), (0.014, 0.1345), (0.025, 0.1395)], 0.0042, INK)
    # the dark arrow behind each eye
    for s in (1, -1):
        f = so.Face(tree, (0.066, -0.066, 0.15), (1, -0.12, 0), s)
        b.add(f"dart{s}", cutout(f.at, [(0.004, 0.0105), (0.0385, 0.0025), (0.004, -0.0085)], 0.0022, 0.006, 0.008), NAVY, "head", fuse=False, surface="skin")
    # the fins of its back, one leaning to each side and turned broad to the front camera
    for i, (a, e, w, t) in enumerate((((-0.004, -0.032, 0.237), (-0.03, -0.012, 0.355), 0.031, 0.017), ((0.004, -0.018, 0.232), (0.052, 0.052, 0.312), 0.028, 0.016))):
        shape, u = pad(a, e, w, t, (0.35, -0.94, 0.1) if i else (0.55, -0.83, 0.0), most=0.55, bend=(-0.004, -0.008, 0.002) if not i else (0, 0, 0.008)); V = shape[0]
        b.add(f"ear{i}", shape, None, "dorsal", tint=ramp(u, [(0, NAVY), (0.35, NAVY), (0.6, NAVY2), (0.85, NAVY), (1, NAVY)]), fuse=False, surface="skin")
    shape, u = pad((0.058, -0.034, 0.128), (0.098, 0.03, 0.102), 0.0235, 0.0065, (0.7, -0.25, 0.65), most=0.62)
    b.add("pec", shape, None, "fin{s}", tint=ramp(u, [(0, SKY), (0.6, SKY2), (1, SKY)]), fuse=False, mirror=True, surface="skin")
    tail_wings(level, level.back(b.out(np.array([0.004, 0.192, C[2] + 0.052]))), lower)
    def weigh(P, W, bi):
        y = b.back(P)[:, 1]; W[:] = 0; h, t = smoothstep(-0.01, -0.07, y), smoothstep(0.06, 0.17, y)
        W[:, bi["head"]], W[:, bi["tail"]], W[:, bi["body"]] = h, t, 1 - h - t
        return W
    k.weigh = weigh; build_worn(b, ("dart", "mouth"), voxel=0.0042, smooth=4, band=0.004)
    eyes_of(b, tree, (0.0585, -0.094, 0.1525), (0.86, -0.5, 0.06), (0.0215, 0.0275), so.oval(1, 1), [(None, lambda u, v: ramp((v + 1) / 2, [(0, "#FF86CC"), (0.6, PINK), (1, "#F24C9C")]), None), (so.oval(0.5, 0.56, (0.02, -0.08)), INK, None), (so.oval(0.36, 0.38, (-0.2, 0.42)), "#FFFFFF", None)], "#5A1E44", brow=(0.35, 0.45), line=0.22, fine=0.011, rim=1.12, shut=INK)
    k.export(out)


if __name__ == "__main__":
    finneon(*args())
