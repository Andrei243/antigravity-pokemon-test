# Swiftarrow (No. 2277 of our own, Normal/Flying) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/swiftarrow.py -- <the export's Swiftarrow.glb> <out.glb>
#
# From its own drawing: a proud perched bird, chest out and back sloping, midnight blue over a pale belly; a red throat and a red
# breast that runs down to a point like an arrowhead, two dark barbs either side of it; a red spike of a crest swept back in two
# points; long folded wings of three layers of feathers; and two streamers of a tail, each fletched at its end as an arrow is,
# white, red and blue (its own feature).
# The side view is written in its own pixels (px; hx for the head, drawn larger than the drawing's). The drawing perches it with
# its tail hanging below its feet: here it stands on level ground, so the streamers run back level and out toward +X, one over
# the other, their fletching broad to both of the game's cameras.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, srgb, inside, unit, spline, smoothstep, outward, sibling, args
_gr = sibling("glacirune"); Bird, ramp, vane = _gr.Bird, _gr.ramp, _gr.vane
poly = sibling("voltcourser").poly
eyes5 = sibling("pharaurum").eyes5
cutout = sibling("totemsight").cutout

NAVY, NAVY2, NAVY3, BLUE = "#33386A", "#292D58", "#3E447C", "#5066A6"
RED, RED2, WHITE, SHADE = "#B3243F", "#8C1B36", "#BCC4D0", "#98A1B2"
BEAK, BEAK2, LEG, CLAW, INK = "#6C6A72", "#4C4A54", "#6A6067", "#38343C", "#14162A"
S, HEAD = 0.0015, 1.26
NECK = np.array([-0.105, 0.455])


def px(X, Y):
    """A place (y, z) from the side view's pixels, the bird's front at -Y."""
    return np.array([-(X - 795) * S - 0.005, (456 - Y) * S])


def hx(X, Y):
    return NECK + (px(X, Y) - NECK) * HEAD


def add_body(b):
    P = [(880, 212, 41), (877, 246, 53), (864, 288, 65), (836, 330, 71), (790, 362, 61), (738, 384, 40), (690, 394, 24)]
    V, F = tube([(0, *px(x, y)) for x, y, _ in P], [r * S for *_, r in P], seg=30, per=7); b.add("trunk", (V * (1.12, 1, 1), F), NAVY, "body")
    V, F = tube([(0, *px(878, 235)), (0, *hx(866, 192)), (0, *hx(866, 165))], np.array([56, 49, 46]) * S, seg=26, per=7); b.add("neck", (V * (1.05, 1, 1), F), NAVY, "head")
    b.add("skull", ell((0, *hx(872, 152)), np.array([43, 48, 36]) * S * HEAD), NAVY, "head")
    b.add("face", ell((0, *hx(900, 160)), np.array([30, 28, 25]) * S * HEAD), RED, "head")
    A = ["trunk", "neck", "skull", "face"]
    # The pale belly, seen from the side; then the red: throat, breast, brow
    b.paint(poly([(960, 262), (895, 262), (888, 300), (872, 335), (842, 366), (800, 392), (750, 404), (690, 408), (690, 470), (960, 470)], px), WHITE, on=["trunk"])
    b.paint(poly([(780, 404), (840, 388), (880, 356), (960, 330), (960, 470), (690, 470), (690, 412)], px, 0.02), "#A9B2C1", on=["trunk"])
    w = lambda P: np.interp(-P[:, 2], [-px(0, y)[1] for y in (205, 232, 262, 300, 335, 372)], [0.052, 0.07, 0.078, 0.061, 0.034, -0.004])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - w(P), 0.0035) * inside(P[:, 1] - px(862, 0)[0]) * inside(P[:, 2] - px(0, 222)[1]), RED, on=["trunk", "neck"])
    b.paint(poly([(990, 159), (912, 157), (892, 163), (877, 178), (876, 196), (884, 214), (893, 236), (900, 250), (990, 250)], hx), RED, on=A)
    f = lambda P: inside(np.abs(P[:, 0]) - (0.0265 - 0.012 * smoothstep(hx(905, 0)[0], hx(868, 0)[0], P[:, 1])), 0.0035)
    b.paint(lambda P: f(P) * poly([(866, 90), (870, 124), (902, 132), (918, 150), (925, 170), (990, 170), (990, 90)], hx)(P), RED, on=A)
    # Two barbs of the blue that run down into the breast
    def barb(P):
        t = np.clip((px(0, 214)[1] - P[:, 2]) / (px(0, 214)[1] - px(0, 292)[1]), -0.2, 1.2); mid = 0.071 - 0.055 * t
        return inside(np.abs(np.abs(P[:, 0]) - mid) - 0.0125 * np.clip(1 - t, 0, 1) ** 0.8, 0.003) * inside(t - 1) * inside(-t) * inside(P[:, 1] - px(872, 0)[0])
    b.paint(barb, NAVY2, on=["trunk", "neck"])


def wing_at(u, v, l):
    """A place on the folded wing from the side view's pixels (hundreds): its bulge over the flank, l out of it."""
    X, Y, l = (np.ravel(np.asarray(q, float)) for q in (u, v, l)); X, Y = X * 100, Y * 100
    a, z = np.array([868.0, 262.0]), np.array([600.0, 462.0]); d = (z - a) / np.linalg.norm(z - a); n = np.array([-d[1], d[0]]); L = np.linalg.norm(z - a)
    t = ((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / L; c = ((X - a[0]) * n[0] + (Y - a[1]) * n[1]) / 62
    x = np.interp(t, [-0.15, 0, 0.25, 0.5, 0.75, 1.0, 1.2], [0.066, 0.092, 0.111, 0.104, 0.083, 0.062, 0.05]) - 0.024 * np.clip(np.abs(c), 0, 1.5) ** 2.2
    y, zz = -(X - 795) * S - 0.005, (456 - Y) * S
    return np.stack([x + l, y - l * 0.1, zz + l * 0.15], -1)


def plume(b, name, line, wide, lift, stops, thick=0.0085, tilt=0.0, shape=None):
    """A folded feather lying on the wing: line in pixels from root to tip, wide its widest half width in pixels."""
    L = spline([(x, y, 0) for x, y in line], n=16)[:, :2]; t = np.linspace(0, 1, 16)
    W = wide * S * np.interp(t, *(shape or ([0, 0.15, 0.5, 0.78, 0.93, 1], [0.55, 0.9, 1, 0.82, 0.4, 0.03])))
    P = wing_at(L[:, 0] / 100, L[:, 1] / 100, lift * (1 - 0.3 * t)); s, f, g, _ = vane(P, W, W, (1.0, -0.12, 0.2), thick, tilt)
    C = ramp(f, stops) * (1 - 0.2 * (np.abs(g) > 0.5))[:, None]
    b.add(name, s, None, "wing{s}", tint=np.clip(C, 0, 1), fuse=False, mirror=True, surface="fur")


def add_wings(b):
    O = [(884, 232), (893, 262), (886, 300), (862, 340), (820, 372), (770, 398), (715, 418), (690, 408), (716, 368), (742, 332), (768, 296), (792, 262), (822, 238), (856, 226)]
    H = spline([(x, y, 0) for x, y in O], per=3, closed=True)[:, :2] / 100
    b.add("wing", cutout(wing_at, [tuple(p) for p in H], 0.012, 0.034, 0.2), NAVY, "wing{s}", fuse=False, mirror=True, surface="fur")
    n = [(0, NAVY2), (0.5, NAVY), (1, NAVY3)]
    # The long flight feathers, the lowest the longest; the blue panel over them; two rows of coverts
    for i, (l, w) in enumerate((([(740, 352), (700, 384), (668, 402)], 14), ([(765, 360), (700, 398), (644, 424)], 14), ([(790, 368), (712, 408), (622, 444)], 14), ([(826, 368), (740, 410), (596, 456)], 15))):
        plume(b, f"flight{i}", l, w, 0.011 + 0.0035 * i, n)
    for i, (l, w) in enumerate((([(782, 296), (742, 336), (704, 378)], 15), ([(800, 318), (756, 358), (706, 392)], 14), ([(830, 338), (780, 374), (724, 402)], 14), ([(854, 336), (815, 368), (768, 394)], 13))):
        plume(b, f"second{i}", l, w, 0.0235 + 0.0028 * i, [(0, NAVY2), (0.35, BLUE if i == 0 else NAVY), (1, BLUE if i == 0 else NAVY3)])
    for i, (l, w) in enumerate((([(815, 262), (792, 290), (764, 312)], 15), ([(836, 270), (806, 302), (776, 328)], 15), ([(856, 282), (828, 314), (798, 340)], 15), ([(872, 292), (850, 324), (822, 352)], 14))):
        plume(b, f"covert{i}", l, w, 0.0275 + 0.0024 * i, [(0, NAVY), (0.5, NAVY), (1, "#474E8A")], shape=([0, 0.2, 0.6, 0.85, 1], [0.7, 1, 1, 0.7, 0.05]))


# A fletching: plates in the plane of the shaft (a along it from its root, c across it), the outline of one side
FLETCH = ((WHITE, [(0.0, 0.0), (0.012, 0.013), (0.052, 0.05), (0.078, 0.06), (0.074, 0.044), (0.106, 0.058), (0.1, 0.034), (0.1, 0.0)], 0.0135),
          (RED, [(0.062, 0.0), (0.082, 0.026), (0.118, 0.05), (0.168, 0.064), (0.156, 0.044), (0.15, 0.0)], 0.017),
          (NAVY, [(0.112, 0.0), (0.132, 0.024), (0.168, 0.041), (0.232, 0.05), (0.206, 0.028), (0.236, 0.022), (0.262, 0.0)], 0.0205))
STREAMERS = (("up", [(0.012, 0.135, 0.098), (0.05, 0.225, 0.076), (0.115, 0.315, 0.098), (0.17, 0.375, 0.143)], 1.0), ("low", [(-0.012, 0.14, 0.09), (0.0, 0.235, 0.058), (0.036, 0.345, 0.048), (0.078, 0.425, 0.062)], 1.0))


def add_tail(b):
    # A short wedge of blue between the streamers, its red and white marks
    for i, (x, dx, c) in enumerate(((0.0, 0.0, NAVY2), (0.02, 0.05, NAVY), (-0.02, -0.02, NAVY))):
        P = spline([(x * 0.4, 0.1, 0.11), (x + dx * 0.5, 0.185, 0.09), (x + dx, 0.26, 0.083)], n=14); t = np.linspace(0, 1, 14); W = np.interp(t, [0, 0.4, 0.8, 1], [0.02, 0.024, 0.017, 0.001])
        s, f, *_ = vane(P, W, W, (0.2, 0.1, 1), 0.015); b.add(f"wedge{i}", s, None, "tail", tint=ramp(f, [(0, c), (0.42, c), (0.44, RED), (0.7, RED), (0.72, WHITE), (1, WHITE)]), fuse=False, surface="fur")
    for nm, P, big in STREAMERS:
        e = np.array(P[-1]) - np.array(P[-2]); T = unit(*e); up = unit(*(np.array([0, 0, 1.0]) - T * T[2])); o = np.array(P[-1])
        L = spline([*P, tuple(o + T * 0.2)], n=26); t = np.linspace(0, 1, 26)
        V, F = tube(L, np.interp(t, [0, 0.2, 0.55, 0.9, 1], [0.021, 0.0165, 0.0125, 0.0115, 0.004]), seg=12, per=1); b.add(nm + "shaft", outward((V, F)), NAVY, "tail", fuse=False, surface="fur")
        for i, (c, O, th) in enumerate(FLETCH):
            for g in (1, -1):
                # Each half leans a little off the plane, as an arrow's vanes do, so that it takes its own light
                d = unit(*(up * g + np.cross(T, up) * 0.16)); b.add(f"{nm}vane{i}{'a' if g > 0 else 'b'}", slab([(a * big, q * big) for a, q in O], o - T * 0.03, T, d, th), c, "tail", fuse=False, surface="fur")


def add_head(b):
    h = lambda x, X, Y: np.array([x, *hx(X, Y)])
    V, F = tube([h(0, 908, 156), h(0, 930, 157), h(0, 950, 163), h(0, 963, 170)], np.array([21, 15.5, 8, 1]) * S * HEAD, seg=16, per=5); V = V * (1.05, 1, 1); q = np.clip((V[:, 1] - V[:, 1].max()) / np.ptp(V[:, 1]) + 1, 0, 1)
    b.add("beak", outward((V, F)), None, "head", tint=ramp(1 - q, [(0, BEAK), (0.7, BEAK), (1, BEAK2)]), fuse=False, surface="shell")
    V, F = tube([h(0, 908, 169), h(0, 928, 170.5), h(0, 948, 172)], np.array([14, 9.5, 1]) * S * HEAD, seg=14, per=5); b.add("lowbeak", outward((V, F)), BEAK2, "head", fuse=False, surface="shell")
    # The crest: a broad red spike over the nape and two shorter ones that lie along the head's sides
    for nm, L, w, f in (("crest", [(0, 850, 136), (0, 815, 141), (0.004, 775, 149), (0.01, 738, 153)], (17, 17, 9.5, 0.6), (0, 0.2, 1)), ("crestlow", [(0, 846, 152), (0, 812, 160), (0, 784, 166)], (13, 10, 0.6), (0, 0.2, 1))):
        P = spline([h(*q) for q in L], n=16); W = np.interp(np.linspace(0, 1, 16), np.linspace(0, 1, len(w)), w) * S * HEAD
        s, t, g, _ = vane(P, W, W, f, 0.034); b.add(nm, s, None, "head", tint=ramp(t, [(0, RED), (0.6, RED), (1, RED2)]), fuse=False, surface="fur")
    P = spline([h(0.058, 884, 154), h(0.0665, 858, 152), h(0.06, 822, 154), h(0.056, 796, 157)], n=16); W = np.interp(np.linspace(0, 1, 16), [0, 0.35, 0.7, 1], [0.8, 8.5, 9, 0.6]) * S * HEAD
    s, *_ = vane(P, W, W, (1, 0.1, 0.25), 0.02); b.add("crestside", s, RED, "head", fuse=False, mirror=True, surface="fur")


def add_legs(b):
    b.add("thigh", ell((0.042, *px(778, 398)), (0.033, 0.04, 0.036)), WHITE, "leg{s}", mirror=True)
    for i, (dx, dy) in enumerate(((0, -0.02), (0.016, 0.004), (-0.012, 0.006), (0.004, 0.022))):
        p = np.array([0.045 + dx, px(776, 0)[0] + dy, 0.067]); b.add(f"cuff{i}", outward(tube([p, p + (dx * 0.2, dy * 0.15, -0.016), p + (dx * 0.3, dy * 0.2, -0.031)], [0.0145, 0.011, 0.001], seg=8, per=3)), WHITE if i else SHADE, "leg{s}", fuse=False, mirror=True)
    a = np.array([0.046, px(776, 0)[0], 0.062]); f = np.array([0.052, px(786, 0)[0], 0.016])
    b.add("shank", outward(tube([a, (a + f) / 2 + (0, 0.004, 0), f], [0.0125, 0.0115, 0.013], seg=12, per=4)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, (g, L) in enumerate(((-30, 0.066), (4, 0.076), (36, 0.066), (184, 0.045))):
        q = math.radians(g); d = np.array([math.sin(q), -math.cos(q), 0]); p = f + (0, 0, -0.003)
        b.add(f"toe{i}", outward(tube([p, p + d * L * 0.45 + (0, 0, 0.003), p + d * L * 0.85], [0.0125, 0.0112, 0.0098], seg=10, per=4)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
        e = p + d * L * 0.9; b.add(f"claw{i}", outward(tube([e, e + d * 0.015 + (0, 0, 0.001), e + d * 0.026 - (0, 0, 0.0115)], [0.0086, 0.0064, 0.001], seg=8, per=3)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


ALMOND = [(-1.12, -0.5), (-0.72, 0.06), (-0.1, 0.5), (0.5, 0.84), (1.02, 0.98), (1.06, 0.3), (0.74, -0.5), (0.1, -0.92), (-0.62, -0.88)]


def look(u, v):
    """A cool level eye: white, a slate iris under the brow, a dark pupil and a glint."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = np.tile(srgb("#DDE3EC"), (len(u), 1)); r = np.hypot((u + 0.1) / 0.6, (v + 0.02) / 0.82)
    c[r < 1] = srgb("#5E6678"); c[r < 0.55] = srgb(INK); c[np.hypot(u - 0.12, v - 0.3) < 0.19] = srgb("#FFFFFF")
    return c


def swiftarrow(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_wings(b); add_tail(b); add_head(b); add_legs(b)
    b.build(voxel=0.0052, smooth=4, band=0.005, wband=0.04)
    n = unit(0.72, -0.68, 0.1); y, z = hx(901, 149)
    eyes5(b, k.name, [((0.049 * s, y, z), n * (s, 1, 1)) for s in (1, -1)], (0.0245, 0.0185), ALMOND, look, NAVY, "#C6CEDC", rim=INK, rimwide=1.22, cut=(0.28, 0.5))
    k.export(out)


if __name__ == "__main__":
    swiftarrow(*args())
