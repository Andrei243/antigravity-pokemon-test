# Tentacool sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tentacool.py -- <the export's Tentacool.glb> <out.glb>
# Held to the games' own 3D picture in its pixels (grotle.py's Photo): a great smooth bell of bright blue with a glossy red
# jewel the size of a fist on each side of its crown and a small one on the brow; its front comes down in a beak between two
# arches like a moustache, a heavy half-shut white eye over each; behind the arches a cape flares out all round the back, dark
# teal inside; two grey-brown tentacles come out from under the arches, one curling up and one trailing down, each thick at
# its end like a paddle.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, on_ell, spline, outward, sibling, args

g = sibling("grotle"); pr = sibling("prinplup"); Bird, ramp, so = g.Bird, g.ramp, g.so
BLUE, BLUEDK, BLUELT, TEAL, TEALDK = "#27B4EC", "#1586BC", "#55D6FA", "#155D7E", "#0D3D55"
RED, REDDK, REDLT, GREY, GREYDK, GREYLT = "#DC1238", "#A30A28", "#FBB0C2", "#80746D", "#5E544F", "#988C84"
WHITE, INK = "#F0F3F6", "#14222C"

M = g.Photo(50, 9, 0.0017, 258, 440)
C, CR = np.array([0, 0.0, 0.565]), np.array([0.166, 0.17, 0.168])
BELL = [(0.4, 0.0, 0.06, 0.06), (0.41, 0.0, 0.118, 0.118), (0.445, 0.0, 0.148, 0.15), (0.5, 0.0, 0.158, 0.162), (0.565, 0.0, 0.166, 0.17), (0.63, 0.0, 0.154, 0.158), (0.69, 0.0, 0.111, 0.114), (0.722, 0.0, 0.06, 0.062), (0.733, 0.0, 0.02, 0.02)]


def hem(a):
    """The front's lower edge, by degrees round from the middle: a beak, an arch over each side, a cheek."""
    return np.interp(np.abs(a), [0, 7, 14, 24, 36, 48, 58, 68], [0.338, 0.353, 0.388, 0.422, 0.436, 0.424, 0.4, 0.396])


def add_body(b):
    b.add("bell", pr.barrel(BELL, seg=48), BLUE, "body")
    # the front, a thick curtain fused to the bell, standing off it toward its edge
    def front(u, v):
        a = -70 + 140 * u; z = hem(a) + (0.505 - hem(a)) * v; r = 0.158 + 0.026 * (1 - v) ** 0.8 + 0.022 * np.exp(-(a / 13) ** 2) * (1 - v) ** 0.7; q = np.radians(a); return np.stack([r * np.sin(q), -r * 1.02 * np.cos(q), z], -1)
    b.add("front", outward(sheet(front, 61, 12, 0.03)), BLUE, "body")
    for i, s in enumerate((1, -1)):                                                # the brows, heavy over the eyes
        P = [on_ell(C - (0, 0, 0.02), CR, (s * math.sin(math.radians(a)), -math.cos(math.radians(a)), h))[0] for a, h in ((14, -0.4), (28, -0.26), (46, -0.24), (62, -0.36))]; b.add(f"brow{i}", tube(P, [0.014, 0.022, 0.024, 0.016]), BLUE, "body")
    b.paint(lambda P: 0.6 * smoothstep(0.1, -0.06, P[:, 1] + 0.1) * smoothstep(0.5, 0.66, P[:, 2]), BLUELT)
    b.paint(lambda P: 0.45 * smoothstep(-0.02, 0.15, P[:, 1]), BLUEDK)
    b.paint(lambda P: 0.6 * smoothstep(0.03, 0.0, P[:, 2] - hem(np.degrees(np.arctan2(P[:, 0], -P[:, 1])))) * (P[:, 1] < 0), BLUEDK)
    b.paint(lambda P: inside(P[:, 2] - 0.424, 0.006) * inside(np.hypot(P[:, 0], P[:, 1]) - 0.138, 0.004), TEAL)


def add_cape(b):
    """The cape round the back, from cheek to cheek: blue without, dark within, its rim rolling in slow waves."""
    A = [58, 72, 90, 115, 150, 180]
    def at(u, v):
        a = 58 + 244 * u; k = np.where(a > 180, 360 - a, a); q = np.radians(a); rim = np.interp(k, A, [0.178, 0.24, 0.275, 0.28, 0.262, 0.255]) + 0.008 * np.sin(q * 7); low = np.interp(k, A, [0.394, 0.38, 0.35, 0.29, 0.235, 0.22]) + 0.01 * np.cos(q * 7)
        r = 0.143 + (rim - 0.143) * (0.25 * v + 0.75 * v ** 1.7); z = 0.475 + (low - 0.475) * (1.25 * v - 0.25 * v ** 3); return np.stack([r * np.sin(q), -r * np.cos(q), z], -1)
    V, F = sheet(at, 97, 18, 0.016); n = len(V) // 2; up = 0
    c = np.array([0, 0, 0.42]); first = np.linalg.norm((V[:n] - c)[:, :2], axis=1).mean() + V[:n, 2].mean() > np.linalg.norm((V[n:] - c)[:, :2], axis=1).mean() + V[n:, 2].mean()
    v = np.tile(np.tile(np.linspace(0, 1, 18), 97), 2); outer, inner = ramp(v, [(0, BLUEDK), (0.35, BLUE), (0.9, BLUELT), (1, BLUELT)]), ramp(v, [(0, TEALDK), (0.8, TEAL), (0.93, TEAL), (1, BLUEDK)])
    T = np.where((np.arange(2 * n) < n)[:, None] == first, outer, inner); b.add("cape", outward((V, F)), None, "body", tint=T, fuse=False, surface="skin")


def jewel(b, name, d, r, high, shine):
    """A glossy red stone set in the bell: a low dome with a pale light on it."""
    p, n = on_ell(C, CR, d); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); V, F = ell((0, 0, 0), (1, 1, 1), sub=4)
    h = np.hypot(V[:, 0] - shine[0], (V[:, 1] - shine[1]) * 0.75); col = ramp(V[:, 1] * 0.6 + 0.4 * V[:, 0], [(-0.8, REDDK), (0.0, RED), (0.8, "#EE2A4C")]); m = (inside(h - 0.26, 0.05) * (V[:, 2] > 0))[:, None]
    b.add(name, outward((p - n * 0.012 + V[:, :1] * r * x + V[:, 1:2] * r * 1.08 * y + V[:, 2:] * high * n, F)), None, "body", tint=col * (1 - m) + srgb(REDLT) * m, fuse=False, surface="shell")


def add_tentacles(b):
    for s, P, r in (("R", [(0.075, -0.075, 0.425), (0.12, -0.105, 0.345), (0.195, -0.11, 0.302), (0.27, -0.1, 0.325), (0.312, -0.09, 0.4), (0.305, -0.085, 0.475), (0.275, -0.085, 0.522)], [0.0145, 0.0145, 0.016, 0.02, 0.028, 0.03, 0.022]),
                    ("L", [(-0.075, -0.075, 0.425), (-0.095, -0.115, 0.335), (-0.145, -0.125, 0.275), (-0.2, -0.125, 0.245), (-0.245, -0.12, 0.195), (-0.263, -0.115, 0.135), (-0.262, -0.115, 0.09)], [0.0145, 0.0145, 0.016, 0.02, 0.028, 0.03, 0.022])):
        V, F = tube(P, r, seg=16, per=7); b.add("tentacle" + s, outward((V, F)), None, "tentacle" + s, tint=ramp(np.repeat(np.linspace(0, 1, len(V) // 16), 16).tolist() + [0.5] * (len(V) - 16 * (len(V) // 16)), [(0, GREYDK), (0.5, GREY), (1, GREYLT)]), fuse=False)


EYE = [(-1.0, -0.2), (-0.6, 0.16), (0.1, 0.22), (1.0, 0.42), (0.82, -0.08), (0.4, -0.55), (-0.1, -0.85), (-0.6, -0.72)]


def tentacool(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); add_cape(b); add_tentacles(b)
    jewel(b, "jewelR", (0.8, -0.08, 0.6), 0.094, 0.043, (-0.34, 0.38)); jewel(b, "jewelL", (-0.8, -0.08, 0.6), 0.094, 0.043, (-0.34, 0.38)); jewel(b, "jewelM", (0, -1, 0.3), 0.043, 0.024, (-0.3, 0.36))
    b.build(voxel=0.0072, smooth=4, band=0.006, wband=0.03)
    P, F, W = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); d = unit(0.61, -0.79, 0); h = tree.ray_cast(tuple(np.array([0, 0, 0.471]) + d * 0.5), tuple(-d))
    g.eyes_of(b, tree, h[0], unit(*(np.array(h[1]) * 0.4 + d * 0.7)), (0.056, 0.032), EYE, [(None, WHITE, None), (so.oval(0.17, 0.4, (-0.34, -0.12), n=16), INK, None)], INK, brow=(0.05, 0.42), line=0.34, fine=0.012, rim=1.13, base=0.006, head="body")
    k.export(out)


if __name__ == "__main__":
    tentacool(*args())
