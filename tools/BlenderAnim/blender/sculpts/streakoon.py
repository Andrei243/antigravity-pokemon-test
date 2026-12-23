# Streakoon (No. 2264 of our own, Normal/Ground) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/streakoon.py -- <the export's Streakoon.glb> <out.glb>
#
# From its own drawing: a heavy striped beast between a badger and a bear, its shoulders its highest mass, on thick dark legs; long
# straight bands of dark, tan and cream from neck to rump; a cream head with a dark crown and a dark mask swept back from each
# eye, a blunt brown snout; a great ringed brush of a tail; and forepaws half as wide again as its hind ones, each with four long
# digging claws (its own feature).
# The side view is written in its own pixels: px gives a place on the body from them, hx one on the head, which is drawn larger
# than the drawing's for the game's size. The tail is brought round to +X so that the long body fills its cell.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, smoothstep, outward, sibling, args
Bird, ramp = sibling("glacirune").Bird, sibling("glacirune").ramp
poly = sibling("voltcourser").poly
eyes5 = sibling("pharaurum").eyes5
cutout, side = sibling("totemsight").cutout, sibling("voltcourser").side

DARK, BROWN, TAN, CREAM, BELLY = "#3A2B20", "#614C38", "#99805E", "#CFC2A6", "#8F7F6B"
SNOUT, NOSE, CLAW, INK = "#8E7353", "#3B2C2A", "#565250", "#17120F"
S, HEAD = 0.00165, 1.2
NECK = np.array([-0.235, 0.30])


def px(X, Y):
    """A place (y, z) on the body from the side view's pixels."""
    return np.array([(X - 690) * S, (525 - Y) * S])


def hx(X, Y):
    return NECK + (px(X, Y) - NECK) * HEAD


def add_body(b):
    """The trunk's masses: a hump of shoulders, a slack back, a broad rump; legs as thick as the neck."""
    p = lambda x, X, Y: (x, *px(X, Y)); G = dict(seg=24, per=6)
    V, F = tube([p(0, 545, 352), p(0, 585, 352), p(0, 640, 362), p(0, 700, 362), p(0, 755, 356), p(0, 792, 366)], np.array([60, 69, 65, 66, 69, 56]) * S, **G)
    b.add("trunk", (V * (1.08, 1, 1), F), BROWN, "body")
    b.add("hump", ell(p(0, 592, 335), (0.088, 0.1, 0.082)), BROWN, "body")
    V, F = tube([p(0, 580, 345), p(0, 540, 350), p(0, 500, 345)], [0.106, 0.098, 0.084], **G); b.add("neck", (V * (1.02, 1, 1), F), CREAM, "head")
    b.add("breast", ell(p(0, 552, 388), (0.088, 0.075, 0.062), rot=(28, 0, 0)), BELLY, "body")
    b.add("foremass", ell(p(0.092, 592, 382), (0.056, 0.082, 0.112), rot=(-6, 0, 0)), BROWN, "leg{s}", mirror=True)
    b.add("fore", tube([p(0.108, 598, 415), p(0.118, 600, 452), p(0.124, 582, 490)], [0.062, 0.057, 0.047], seg=20), DARK, "leg{s}", mirror=True)
    b.add("hindmass", ell(p(0.078, 775, 388), (0.06, 0.082, 0.1), rot=(-14, 0, 0)), BROWN, "hind{s}", mirror=True)
    b.add("hind", tube([p(0.092, 768, 420), p(0.1, 792, 452), p(0.104, 808, 478), p(0.104, 800, 504)], [0.056, 0.043, 0.032, 0.03], seg=20), DARK, "hind{s}", mirror=True)


def paw(b, tag, bone, at, r, claw, thick, toes=4):
    """A broad digging paw: round toes in an arc, each with a long claw that curves forward and down."""
    at = np.array(at, float); rx, ry, rz = r
    b.add(tag, ell(at + (0, 0, rz * 0.96), (rx * 0.94, ry * 0.9, rz)), DARK, bone, mirror=True)
    for i in range(toes):
        q = (i - (toes - 1) / 2) / (toes / 2); t = at + np.array([q * rx, -ry * (0.8 - 0.3 * q * q), rz * 0.72])
        b.add(f"{tag}toe{i}", ell(t, (rx * 0.32, ry * 0.42, rz * 0.68), sub=3), DARK, bone, mirror=True)
        d = unit(q * 0.42, -1, 0); c = t + d * ry * 0.22 + (0, 0, rz * 0.16)
        P = [c - d * claw * 0.12, c + d * claw * 0.3 + (0, 0, claw * 0.09), c + d * claw * 0.68 - (0, 0, claw * 0.02), np.array([*(c + d * claw * 0.97)[:2], 0.002])]
        V, F = outward(tube(P, [thick, thick * 0.94, thick * 0.66, 0.0014], seg=9, per=4)); h = np.clip(np.linalg.norm(V - P[0], axis=1) / claw, 0, 1)
        b.add(f"{tag}claw{i}", (V, F), None, bone, tint=ramp(h, [(0, "#3E3A38"), (0.35, CLAW), (0.8, "#77726D"), (1, "#8D8780")]), fuse=False, mirror=True, surface="shell")


def band(*P):
    """A band's edges from (X, upper Y, lower Y) at stations along the side view."""
    P = np.array(P, float); X = np.arange(P[0, 0], P[-1, 0] + 1, 6.0); u, l = (spline(np.stack([P[:, 0], P[:, i], P[:, 0] * 0], 1), per=10) for i in (1, 2))
    return [(x, y) for x, y in zip(X, np.interp(X, u[:, 0], u[:, 1]))] + [(x, y) for x, y in zip(X[::-1], np.interp(X[::-1], l[:, 0], l[:, 1]))]


BANDS = ((TAN, band((535, 293, 303), (580, 284, 304), (610, 282, 306), (650, 289, 304), (700, 288, 303), (750, 288, 300), (790, 300, 316), (812, 320, 336))),
         (DARK, band((535, 303, 304), (565, 299, 309), (600, 294, 308), (645, 302, 315), (700, 301, 313), (750, 300, 314), (790, 313, 332), (822, 352, 372))),
         (CREAM, band((566, 309, 320), (600, 307, 319), (645, 315, 326), (700, 313, 325), (750, 313, 325), (790, 331, 344), (823, 371, 384))),
         (DARK, band((505, 312, 330), (560, 320, 340), (600, 319, 335), (645, 326, 344), (700, 325, 343), (750, 325, 341), (790, 344, 358), (824, 382, 394))),
         (TAN, band((560, 340, 342), (600, 334, 343), (645, 344, 356), (700, 343, 354), (750, 341, 349), (790, 356, 362), (822, 390, 394))),
         (CREAM, band((735, 345, 349), (760, 342, 353), (790, 352, 367), (822, 388, 398))))


def paints(b):
    T = ["trunk", "hump", "hindmass", "foremass", "neck"]
    b.paint(poly([(622, 362), (662, 372), (702, 370), (742, 363), (736, 390), (730, 412), (690, 412), (655, 416), (640, 400)], px), TAN, on=["trunk"])
    b.paint(poly([(620, 416), (655, 414), (690, 410), (740, 408), (760, 460), (600, 460)], px, 0.006), BELLY, on=["trunk"])
    b.paint(poly([(520, 440), (560, 424), (600, 420), (640, 430), (660, 440), (660, 560), (440, 560)], px, 0.012), DARK, on=["fore"])
    b.paint(poly([(720, 430), (750, 446), (780, 456), (805, 444), (830, 420), (850, 560), (700, 560)], px, 0.012), DARK, on=["hind"])
    # The shoulder's brown comes over the neck's cream in points; the breast below it is dun
    b.paint(poly([(534, 330), (546, 345), (541, 352), (549, 362), (543, 372), (548, 384), (546, 420), (640, 470), (700, 280), (540, 280)], px), BROWN, on=["neck"])
    for c, P in BANDS:
        b.paint(poly(P, px, 0.0036), c, on=T)
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.021 - 0.012 * smoothstep(0.0, -0.2, P[:, 1]), 0.004) * smoothstep(0.27, 0.29, P[:, 2]) * inside(-0.27 - P[:, 1]) * inside(P[:, 1] - 0.19, 0.01), DARK, on=T)


TAIL = [(0.0, 0.165, 0.235), (0.012, 0.225, 0.2), (0.045, 0.285, 0.158), (0.098, 0.332, 0.125), (0.158, 0.352, 0.112), (0.215, 0.35, 0.118), (0.258, 0.338, 0.132), (0.284, 0.326, 0.146)]


def add_tail(b):
    """The great brush, ringed: a fused core with its rings crisp, points of fur along its lower edge and at its end."""
    R = [0.052, 0.058, 0.066, 0.075, 0.078, 0.064, 0.034, 0.005]
    b.add("tail", tube(TAIL, R, seg=24, per=7), TAN, "tail")
    L = spline(TAIL, n=120)
    def along(P):
        o = np.empty(len(P))
        for i in range(0, len(P), 4000):
            o[i:i + 4000] = ((P[i:i + 4000, None] - L[None]) ** 2).sum(2).argmin(1)
        return o / 119
    def rings(P):
        t = along(P) + 0.004 * np.sin(np.arctan2(P[:, 2] - 0.13, P[:, 0] - 0.07) * 7); m = np.zeros(len(t))
        for a, z in ((0.2, 0.32), (0.43, 0.55), (0.67, 1.1)):
            m = np.maximum(m, inside(a - t, 0.008) * inside(t - z, 0.008))
        return m * smoothstep(0.18, 0.2, P[:, 1])
    b.paint(rings, DARK, on=["tail"])


def add_head(b):
    h = lambda x, X, Y: np.array([x * HEAD, *hx(X, Y)]); r = lambda *a: tuple(np.array(a) * HEAD)
    b.add("skull", ell(h(0, 482, 332), r(0.072, 0.07, 0.06)), CREAM, "head")
    b.add("cheek", ell(h(0.045, 490, 350), r(0.036, 0.05, 0.04)), CREAM, "head", mirror=True)
    V, F = tube([h(0, 470, 345), h(0, 446, 354), h(0, 431, 356)], np.array([0.045, 0.037, 0.03]) * HEAD, seg=20); b.add("snout", (V * (1.12, 1, 1), F), SNOUT, "head")
    b.add("jaw", tube([h(0, 490, 371), h(0, 455, 377), h(0, 440, 376)], np.array([0.031, 0.024, 0.019]) * HEAD, seg=18), CREAM, "head")
    b.add("browf", tube([h(0.014, 456, 333), h(0.036, 459, 321), h(0.056, 474, 313)], np.array([0.01, 0.0125, 0.009]) * HEAD, seg=12), CREAM, "head", mirror=True)
    b.add("nose", ell(h(0, 424, 348), r(0.024, 0.0135, 0.0165), sub=3), NOSE, "head", fuse=False, surface="skin")
    ON = ["skull", "cheek", "snout", "browf", "neck"]
    b.paint(poly([(452, 330), (463, 340), (468, 356), (458, 370), (440, 373), (410, 375), (410, 340)], hx), SNOUT, on=ON)
    b.paint(poly([(455, 380), (490, 366), (540, 372), (590, 400), (560, 440), (400, 440), (430, 382)], hx, 0.008), BELLY, on=["neck", "jaw"])
    # The crown: a dark band from the brow's middle, broadening over the skull into the back's
    b.paint(lambda P: inside(np.abs(P[:, 0]) - (0.026 + 0.034 * smoothstep(hx(462, 0)[0], hx(505, 0)[0], P[:, 1]) - 0.026 * smoothstep(-0.26, -0.2, P[:, 1])), 0.0035) * smoothstep(hx(0, 335)[1], hx(0, 331)[1], P[:, 2]) * inside(hx(436, 0)[0] - P[:, 1]) * inside(P[:, 1] + 0.17), DARK, on=ON)
    for s in (1, -1):                                       # round cupped ears
        c, n, up = h(0.066 * s, 499, 309), unit(0.55 * s, -0.8, 0.1), np.array([0, 0, 1.0]); x = unit(*np.cross(up, n)); u = np.cross(n, x); q = np.linspace(0, 2 * math.pi, 40, endpoint=False)
        for nm, R0, d, t, col in (("ear", 0.0265, 0.0, 0.012, TAN), ("earin", 0.0165, 0.0078, 0.004, "#4B352D")):
            ring = [(0.0, d + t * 0.5), (0.7, d + t * 0.62), (0.93, d + t), (1.0, d + t * 0.3), (0.95, d - t * 0.7), (0.6, d - t * 1.5), (0.0, d - t * 1.7)]
            V, F = [c + n * ring[0][1] * HEAD], []
            for rr, dd in ring[1:-1]:
                V += [c + (x * math.cos(a) + u * math.sin(a) * 1.06) * R0 * rr * HEAD + n * dd * HEAD for a in q]
            V.append(c + n * ring[-1][1] * HEAD); m, k = 40, len(ring) - 2
            F = [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)] + [[1 + i * m + j, 1 + i * m + m + j, 1 + i * m + m + (j + 1) % m, 1 + i * m + (j + 1) % m] for i in range(k - 1) for j in range(m)] + [[len(V) - 1, 1 + (k - 1) * m + (j + 1) % m, 1 + (k - 1) * m + j] for j in range(m)]
            b.add(nm + ("R" if s > 0 else "L"), outward((np.array(V), F)), col, "head", fuse=False)      # their own joints lie far below them


MASK = [(437, 347), (447, 338), (452, 328), (462, 322), (472, 324), (483, 332), (494, 337), (491, 342), (499, 347), (494, 351), (499, 363), (488, 356), (478, 351), (462, 350), (450, 345)]


def add_marks(b, tree):
    """The mask back from each eye, the mouth's line."""
    at = side(tree, unit(-0.72, 0.69, 0)); n = unit(-0.72, 0.69, 0)
    b.paint(poly(MASK, hx, 0.003), DARK, on=["skull", "cheek", "snout", "browf"])
    sd = side(tree)
    b.add("lip", cutout(sd, [tuple(hx(*q)) for q in ((431, 371), (440, 372.5), (450, 372.5), (460, 370.5), (468, 367), (476, 362), (477, 363.5), (469, 369), (461, 373), (450, 375.5), (440, 375.5), (431, 374))], 0.0022, 0.006, 0.012), INK, "head", fuse=False, mirror=True)


ALMOND = [(-1.1, -0.42), (-0.75, 0.2), (-0.2, 0.66), (0.4, 0.84), (0.95, 0.56), (1.08, 0.02), (0.75, -0.6), (0.1, -0.9), (-0.62, -0.82)]


def look(u, v):
    """A small stern eye: pale, a brown iris under the lid, a glint."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = np.tile(srgb("#E4DDCB"), (len(u), 1)); r = np.hypot((u + 0.12) / 0.62, (v - 0.02) / 0.84)
    c[r < 1] = srgb("#6A4425"); c[r < 0.62] = srgb(INK); c[np.hypot(u - 0.08, v - 0.32) < 0.2] = srgb("#FFFFFF")
    return c


def streakoon(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    paw(b, "paw", "leg{s}", (0.13, px(566, 0)[0], 0), (0.062, 0.062, 0.034), 0.082, 0.0125)
    paw(b, "hpaw", "hind{s}", (0.106, px(792, 0)[0], 0), (0.042, 0.05, 0.026), 0.036, 0.0075)
    add_head(b); add_tail(b); tree = b.skin(0.0052, 4); paints(b); add_marks(b, tree)
    def weigh(P, W, bi):
        # Haunch and shoulder stay with the trunk; the leg takes over below them
        w = smoothstep(0.2, 0.1, P[:, 2])
        for g in ("legL", "legR", "hindL", "hindR"):
            W[:, bi["body"]] += W[:, bi[g]] * (1 - w); W[:, bi[g]] *= w
        return W
    k.weigh = weigh
    b.build(voxel=0.0052, smooth=4, band=0.005, wband=0.04)
    n = unit(0.62, -0.77, 0.12); y, z = hx(459, 334)
    eyes5(b, k.name, [((0.054 * s, y, z), n * (s, 1, 1)) for s in (1, -1)], (0.0215, 0.0165), ALMOND, look, DARK, CREAM, rim=INK, rimwide=1.2, cut=(0.3, 0.5))
    k.export(out)


if __name__ == "__main__":
    streakoon(*args())
