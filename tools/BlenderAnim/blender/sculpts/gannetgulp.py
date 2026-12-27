# Gannetgulp (No. 2845 of our own, grown from Cramorant) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gannetgulp.py -- <the export's Gannetgulp.glb> <out.glb>
#
# From its drawing: Cramorant grown into a gannet: a heavy dark blue bird on short webbed feet, its head and neck white, buff at the nape,
# peaked behind in a small torn crest; a long slate bill stuck half open on a fish that never went down, its tail hanging out; under
# it the yellow pouch, twice Cramorant's, as broad as the breast it lies on (the new feature: the pouch with a tail out of it); folded wings,
# each one smooth shape that ends in three ordered feathers, with its long black flight feathers laid in pairs under them; and Cramorant's
# blank stare, a small white eye with nothing in it. Its shiny has a tan bill, an orange fish and the same slate legs, so the bill's blue,
# the fish's green and the legs' grey are kept apart from one another and from the feathers.
# Cramorant's joints an eighth larger. px gives a place from the side view's pixels, enlarged three times.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, slab, srgb, inside, tri, unit, spline, smoothstep, outward, sibling, args
_gl = sibling("glacirune")
Bird, ramp, vane = _gl.Bird, _gl.ramp, _gl.vane
cutout = sibling("totemsight").cutout
le = sibling("lelenui")
brush, ring, lit_eyes = le.brush, le.ring, le.lit_eyes
side = sibling("voltcourser").side
lick = sibling("kirinine").lick
_mh = sibling("majesthound")
traced, pillow = _mh.traced, _mh.pillow

BLUE, BLUEDK, BREAST, WHITE, WHITEDK, BUFF = "#2D486F", "#20334F", "#46638A", "#D1D4DC", "#A9AEC0", "#DBCBA6"
BILL, BILLDK, MAW, FISH, FISHDK, POUCH, POUCHDK = "#6C8CA4", "#587490", "#6A3E42", "#549083", "#44766E", "#DDBB55", "#AE8237"
LEG, LEGDK, BLACK, INK = "#3F5459", "#354648", "#26282A", "#14161A"
K = 0.000385


def px(X, Y, x=0.0):
    return np.array([x, (X - 690) * K, (1775 - Y) * K])


def squash(shape, sx, sy=1.0, about=(0, 0, 0)):
    c = np.array(about, float); return c + (np.asarray(shape[0]) - c) * (sx, sy, 1), shape[1]


def add_body(b):
    b.add("trunk", squash(tube([px(620, 760), px(655, 890), px(712, 1055), px(800, 1215), px(870, 1330)], [0.054, 0.09, 0.112, 0.1, 0.066], seg=28), 1.12), BLUE, "body"); b.add("belly", ell(px(620, 1190), (0.103, 0.092, 0.088)), BLUE, "body")
    b.add("neck", tube([px(628, 760), px(595, 640), px(572, 500), px(575, 340)], [0.056, 0.044, 0.041, 0.05], seg=22), WHITE, "head")
    # The breast's paler front, the white of the head and neck to a torn edge on the shoulders
    def white(P):
        X = P[:, 1] / K + 690; Y = 1775 - P[:, 2] / K; line = np.interp(X, [420, 470, 535, 600, 700, 760], [790, 745, 672, 640, 655, 690]); a = np.arctan2(P[:, 0], -(P[:, 1] + 0.03)); return inside(Y - line - 26 * tri(a * 1.55 + 0.2) - 8 * tri(a * 3.7), 6)
    b.paint(lambda P: inside(np.hypot(P[:, 0] / 0.088, (P[:, 2] - 0.245) / 0.125) - 1, 0.03) * smoothstep(-0.05, -0.065, P[:, 1] + 0.12 * (0.2 - P[:, 2])), BREAST, on=["trunk", "belly"])
    b.paint(lambda P: 0.7 * smoothstep(0.17, 0.125, P[:, 2]), BLUEDK, on=["trunk", "belly", "thigh"]); b.paint(lambda P: white(P) * (P[:, 2] > 0.33), WHITE); b.paint(lambda P: (1 - white(P)) * (P[:, 2] > 0.33) * (P[:, 2] < 0.5), BLUE)
    # Thighs in ragged trousers, short shanks, great webbed feet turned a little out
    b.add("thigh", tube([px(790, 1290, 0.05), px(772, 1400, 0.058), px(764, 1430, 0.06)], [0.062, 0.05, 0.037], seg=20), BLUE, "leg{s}", mirror=True); L = [px(764, 1450, 0.06), px(758, 1600, 0.0615), px(772, 1712, 0.0625)]
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2; o = np.array([math.sin(a), -math.cos(a), 0]); p = px(764, 1500, 0.06) + o * 0.031; b.add(f"rag{i}", lick([p + (0, 0, 0.022), p + (0, 0, 0.004), p - (0, 0, 0.02)], [0.0135, 0.0145, 0.001], o, 0.6), BLUEDK if i % 2 else BLUE, "leg{s}", fuse=False, mirror=True)
    b.add("shank", outward(tube(L, [0.0195, 0.0185, 0.0205], seg=14, per=4)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales"); b.add("heel", ell(px(772, 1722, 0.0625), (0.022, 0.026, 0.02), sub=3), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
    y = math.radians(14); f, e = np.array([math.sin(y), -math.cos(y), 0]), np.array([math.cos(y), math.sin(y), 0]); o = px(772, 1775, 0.0625); at = lambda a, l, z: o + e * a + f * l + (0, 0, z)
    b.add("web", slab([(-0.012, -0.01), (0.012, -0.01), (0.03, 0.045), (0.062, 0.108), (0.04, 0.1), (0.022, 0.108), (0.0, 0.132), (-0.02, 0.108), (-0.036, 0.1), (-0.055, 0.108), (-0.028, 0.045)], o + (0, 0, 0.0075), e, f, 0.012), "#465B60", "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, (a, l) in enumerate(((-0.056, 0.106), (0.001, 0.132), (0.063, 0.106))):
        d = unit(a, l, 0)[:2]; b.add(f"toe{i}", outward(tube([at(0, 0, 0.02), at(a * 0.5, l * 0.5, 0.0145), at(a, l, 0.0105)], [0.016, 0.0115, 0.0092], seg=10, per=4)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales"); b.add(f"claw{i}", lick([at(a, l, 0.012), at(a + d[0] * 0.013, l + d[1] * 0.013, 0.012), at(a + d[0] * 0.027, l + d[1] * 0.027, 0.0025)], [0.0085, 0.0075, 0.001], (1, 0, 0), 0.9), LEGDK, "leg{s}", fuse=False, mirror=True, surface="shell")


# The folded wing from the side, in the side view's pixels a hundredth each: a long smooth shape let down behind to three pointed feathers
WING = [(4.3, 9.3), (4.75, 8.15), (5.9, 7.65), (7.6, 7.95), (9.0, 8.9), (10.05, 10.2), (10.9, 11.3), (11.6, 12.4, 1), (10.7, 12.15), (9.65, 11.55, 1), (10.4, 12.45), (10.85, 13.35, 1), (9.85, 12.95), (8.7, 12.25, 1), (9.2, 13.0), (9.55, 13.9, 1), (8.15, 13.4), (6.6, 12.5), (5.3, 11.4), (4.5, 10.35)]


def wing_at(u, v, h):
    """A place of the wing, h off its own plane: that plane lies along the flank and stands a little out from the rump behind."""
    u, v, h = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(h, float)); y, z = (u * 100 - 690) * K, (1775 - v * 100) * K
    return np.stack([0.081 + 0.026 * smoothstep(0.0, 0.16, y) + h, y, z], -1)


def add_wings(b):
    tint = lambda u, v, h: ramp((v - 7.8) / 5.2 + 0.06 * (u - 7), [(0, "#33507C"), (0.4, "#2E4970"), (1.0, "#243D5E")]); got = {}
    class Catch:
        add = staticmethod(lambda name, shape, *a, **kw: got.update(shape=shape, tint=kw["tint"]))
    pillow(Catch, "wing", traced(WING, 5), wing_at, 0.062, "", tint, fine=0.16, back=0.4); V, F = got["shape"]; b.add("wing", (V, F), None, "wing{s}", tint=got["tint"], fuse=False, mirror=True); at = side(BVHTree.FromPolygons(np.asarray(V).tolist(), [list(f) for f in F]))
    # From between the feathers' ends a line runs up the wing, thinner as it goes: they lie one over the other
    for i, P in enumerate(([(980, 1170), (900, 1105), (815, 1010), (765, 925)], [(885, 1240), (805, 1175), (720, 1085), (665, 1000)])):
        b.add(f"fold{i}", cutout(at, brush([((X - 690) * K, (1775 - Y) * K) for X, Y in P], np.array([17, 13, 8.5, 2]) * K, 14), 0.0035, 0.006, 0.01), BLUEDK, "wing{s}", fuse=False, mirror=True)
    # The black flight feathers come out from under it two and two, broad where they leave it and drawn to a point: a pair let down past the
    # tail, a pair that rises over it, the shorter of each laid along the longer
    for i, (P, w) in enumerate((([(0.09, 0.01, 0.21), (0.103, 0.1, 0.194), (0.112, 0.19, 0.176), (0.114, 0.285, 0.158)], 0.027), ([(0.08, 0.02, 0.222), (0.092, 0.1, 0.212), (0.099, 0.17, 0.199), (0.1, 0.235, 0.186)], 0.021),
                                ([(0.086, 0.02, 0.216), (0.095, 0.1, 0.224), (0.097, 0.19, 0.262), (0.09, 0.275, 0.322)], 0.026), ([(0.076, 0.03, 0.238), (0.084, 0.1, 0.25), (0.084, 0.165, 0.28), (0.078, 0.215, 0.313)], 0.02))):
        t = np.linspace(0, 1, 18); h = w * np.interp(t, [0, 0.4, 0.62, 0.82, 1], [0.8, 1.0, 0.86, 0.5, 0.01]); (V, F), a, c, sd = vane(spline(P, n=18), h, h, (1, 0, 0.1), 0.016)
        b.add(f"tip{i}", (V, F), None, "wing{s}", tint=srgb(BLACK)[None] * (0.95 + 0.18 * (np.abs(c) < 0.5))[:, None], fuse=False, mirror=True)


def add_tail(b):
    for i, (a, L, c) in enumerate(((-0.34, 0.16, BLUE), (0.34, 0.16, BLUE), (-0.13, 0.195, "#33507C"), (0.13, 0.195, "#33507C"))):
        d = unit(math.sin(a), math.cos(a), -0.68); p = np.array([a * 0.07, 0.092, 0.17]); V, F = lick([p, p + d * L * 0.4, p + d * L * 0.75, p + d * L], [0.026, 0.0295, 0.0225, 0.001], unit(0, 0.6, 1), 0.42); b.add(f"tail{i}", (V, F), None, "tail", tint=ramp((V - p) @ d / L, [(0, BLUEDK), (0.5, c), (1, c)]), fuse=False)


G, HN = 1.08, px(575, 400)                                                         # the head a little larger than drawn, about the top of its neck


def hx(X, Y, x=0.0):
    return HN + (px(X, Y, x) - HN) * G


def add_head(b):
    b.add("skull", ell(hx(550, 245), np.array([0.064, 0.074, 0.062]) * G, rot=(-10, 0, 0)), WHITE, "head"); b.add("brow", ell(hx(440, 260), np.array([0.05, 0.048, 0.042]) * G), WHITE, "head"); b.add("nape", ell(hx(640, 270), np.array([0.05, 0.04, 0.062]) * G), WHITE, "head")
    # The crown rises behind into a peak, a second small point under it
    b.add("peak", tube([hx(540, 190), hx(620, 130), hx(680, 78), hx(738, 18)], np.array([0.052, 0.036, 0.0175, 0.002]) * G, seg=18), WHITE, "head")
    for i, (X, Y, U, V, x, w) in enumerate(((676, 140, 744, 52, 0.0, 0.0165),)):
        p, q = hx(X, Y, x), hx(U, V, x * 1.5); b.add(f"crest{i}", lick([p - (q - p) * 0.3, p, p + (q - p) * 0.55, q], np.array([w, w * 1.15, w * 0.75, 0.001]) * G, (1, 0, 0), 0.8), BUFF, "head", fuse=False)
    b.paint(lambda P: 0.85 * smoothstep(0.0, 0.06, (P[:, 1] - hx(560, 200)[1]) + 0.25 * (P[:, 2] - hx(560, 200)[2])) * smoothstep(0.49, 0.54, P[:, 2]), BUFF, on=["skull", "nape", "peak", "neck"]); b.paint(lambda P: 0.6 * smoothstep(0.03, -0.01, P[:, 1] + 0.05) * smoothstep(0.5, 0.45, P[:, 2]), WHITEDK, on=["neck"])
    b.paint(lambda P: 0.6 * smoothstep(0.5, 0.44, P[:, 2]) * smoothstep(-0.04, -0.005, P[:, 1]), WHITEDK, on=["neck"])
    s = dict(fuse=False, surface="shell")
    # The bill: a deep slate wedge hooked at its point, its root spread over the cheeks to the corners of the gape
    P = [hx(400, 275), hx(330, 288), hx(240, 322), hx(150, 362), hx(80, 398), hx(34, 432), hx(14, 470)]; V, F = tube(P, np.array([0.02, 0.0285, 0.0255, 0.0195, 0.0145, 0.0095, 0.001]) * G, seg=20, per=5); V = V * (1.2, 1, 1); t = np.clip((V[:, 1] - P[-1][1]) / (P[0][1] - P[-1][1]), 0, 1); up = V[:, 2] - np.interp(V[:, 1], [p[1] for p in P[::-1]], [p[2] for p in P[::-1]])
    b.add("bill", outward((V, F)), None, "head", tint=ramp(up / 0.024, [(-1, BILLDK), (-0.2, BILL), (0.6, "#7999B0"), (1, "#8AAAC0")]) * (0.9 + 0.1 * t)[:, None], **s)
    b.add("cheekbill", outward(tube([hx(300, 300, 0.02), hx(370, 297, 0.036), hx(440, 303, 0.0475), hx(486, 316, 0.054)], np.array([0.014, 0.0145, 0.0105, 0.004]) * G, seg=12, per=4)), BILL, "head", mirror=True, **s)
    R = [hx(484, 322, 0.0535), hx(420, 358, 0.0495), hx(340, 402, 0.042), hx(230, 446, 0.031), hx(150, 482, 0.018), hx(98, 505, 0.004)]; b.add("lowbill", outward(tube(R, np.array([0.005, 0.0115, 0.0145, 0.0125, 0.0105, 0.006]) * G, seg=12, per=4)), "#5F7F9C", "head", mirror=True, **s)
    C = np.array(spline(R, per=4)); n = len(C); M = C * (-1, 1, 1); V = np.vstack([C + (0, 0, 0.004), M + (0, 0, 0.004), C - (0, 0, 0.006), M - (0, 0, 0.006)]); F = []
    for i in range(n - 1):
        F += [[i, i + 1, n + i + 1, n + i], [2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1], [i, 2 * n + i, 2 * n + i + 1, i + 1], [n + i, n + i + 1, 3 * n + i + 1, 3 * n + i]]
    F += [[0, n, 3 * n, 2 * n], [n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1]]; b.add("mouth", outward((V, F)), MAW, "head", fuse=False)
    b.add("throat", ell(hx(400, 330), np.array([0.044, 0.034, 0.02]) * G, sub=3), "#4A2A30", "head", fuse=False)


def add_fish(b):
    """What it could not swallow: the back of a fish between the halves of the bill, its tail hung out on the side the camera sees."""
    P = [hx(370, 350, 0.0), hx(280, 372, 0.004), hx(190, 402, 0.01), hx(125, 444, 0.018), hx(92, 505, 0.026), hx(80, 556, 0.03)]; V, F = tube(P, np.array([0.012, 0.026, 0.0275, 0.0215, 0.0125, 0.0085]) * G, seg=16, per=5); V = V + 0; z = V[:, 2] - np.interp(V[:, 1], [p[1] for p in P[::-1]], [p[2] for p in P[::-1]])
    b.add("fish", outward((V, F)), None, "head", tint=ramp(z / 0.024, [(-1, "#94C8B8"), (-0.2, FISH), (0.6, FISHDK)]), fuse=False, surface="scales"); o, x, y = P[-1] + (0, 0, 0.006), unit(0.853, 0.522, 0), np.array([0, 0, 1.0])
    T = [(0.0, 0.012), (0.014, 0.0), (0.026, -0.03), (0.026, -0.062), (0.017, -0.088), (0.006, -0.058), (-0.004, -0.036), (-0.028, -0.044), (-0.056, -0.05), (-0.074, -0.06), (-0.058, -0.03), (-0.034, -0.01), (-0.013, 0.004)]
    b.add("fluke", slab([(u * G, v * G) for u, v in T], o, x, y, 0.0125), FISH, "head", fuse=False, surface="scales"); b.add("flukeline", slab([(u * G, v * G) for u, v in [(0.002, -0.004), (0.012, -0.014), (0.019, -0.036), (0.018, -0.07), (0.009, -0.046), (0.0, -0.022), (-0.03, -0.03), (-0.058, -0.05), (-0.034, -0.02), (-0.01, -0.006)]], o, x, y, 0.0155), "#78B3A4", "head", fuse=False, surface="scales")


def add_pouch(b):
    """The pouch, a mesh of its own: hung from the whole of the lower bill and lying on the breast, broad and heavy at its foot."""
    b.add("bag", squash(tube([hx(420, 385), hx(365, 470), px(328, 620), px(275, 780), px(250, 880)], [0.034, 0.05, 0.056, 0.07, 0.0775], seg=30), 1.0), POUCH, "head"); b.add("bagfoot", ell(px(256, 868), (0.106, 0.073, 0.082)), POUCH, "head"); b.add("bagmid", ell(px(300, 740), (0.083, 0.064, 0.085)), POUCH, "head"); b.add("bagcheek", tube([hx(460, 350, 0.03), hx(440, 440, 0.034), px(400, 600, 0.036)], [0.024, 0.032, 0.03], seg=16), POUCH, "head", mirror=True); b.add("bagfront", ell(hx(270, 462), (0.026, 0.034, 0.02)), POUCH, "head")
    b.paint(lambda P: 0.8 * smoothstep(0.345, 0.275, P[:, 2] + 0.25 * np.clip(-P[:, 1] - 0.16, -0.1, 0.1)), POUCHDK); b.paint(lambda P: 0.5 * smoothstep(-0.105, -0.075, P[:, 1]) * smoothstep(0.52, 0.48, P[:, 2]), POUCHDK)
    b.paint(lambda P: 0.75 * inside(np.hypot((P[:, 0] + 0.03) / 0.018, (P[:, 2] - 0.405) / 0.034) - 1, 0.35) * smoothstep(-0.15, -0.18, P[:, 1]), "#F3E3A4")
    for s in (1, -1):                                                              # folds where it is gathered under the bill
        for X0, X1, X2 in ((300, 292, 262), (430, 405, 395)):
            L = np.array([hx(X0, 470), px(X1, 590), px(X2, 690)]); b.paint(lambda P, L=L, s=s: 0.7 * inside(np.abs(P[:, 1] - np.interp(P[:, 2], L[::-1, 2], L[::-1, 1])) - 0.0035 * smoothstep(L[2, 2], L[2, 2] + 0.05, P[:, 2]), 0.003) * smoothstep(L[2, 2], L[2, 2] + 0.02, P[:, 2]) * smoothstep(L[0, 2], L[0, 2] - 0.02, P[:, 2]) * (P[:, 0] * s > 0.02), "#9C7430")
    def weigh(P, W, bone):
        """Slung from the head above, resting on the breast below."""
        h = np.interp(P[:, 2], [0.3, 0.42, 0.53], [0.3, 0.5, 1.0]); W[:] = 0; W[:, bone["head"]] = h; W[:, bone["body"]] = 1 - h; return W
    b.k.weigh = weigh; b.build(voxel=0.008, smooth=10, band=0.02, wband=0.05, name="pouch")


def look(u, v):
    """Nothing in it."""
    c = np.tile(srgb("#FFFFFF"), (len(np.asarray(u)), 1)); return c


def gannetgulp(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_head(b); tree = b.skin(0.0075, 4)
    at = side(tree); b.add("nostril", cutout(lambda u, v, l: np.stack([0.0275 * G + np.asarray(l), np.asarray(u), np.asarray(v)], -1), [tuple(hx(X, Y)[1:]) for X, Y in ((268, 300), (284, 284), (304, 278), (300, 288), (284, 296))], 0.004, 0.012, 0.01), INK, "head", fuse=False, mirror=True)
    add_wings(b); add_tail(b); add_fish(b)
    b.build(voxel=0.0075, smooth=4, band=0.005, wband=0.05)
    q = hx(440, 216); p = np.array(tree.ray_cast((0.3, float(q[1]), float(q[2])), (-1, 0, 0))[0]); E = ring((0, 0), (1, 1), 28)
    lit_eyes(b, p, unit(0.84, -0.54, 0.08), (0.0145, 0.0145), E, look, INK, rim=INK, rimwide=1.24, cut=(0.2, 0.45), thick=0.24)
    add_pouch(b)
    k.export(out)


if __name__ == "__main__":
    gannetgulp(*args())
