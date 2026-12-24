# Primarina sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/primarina.py -- <the export's Primarina.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View; solgaleo.py's flat and
# line): a diva of a sea lion, upright on two long white flippers with her chin raised to the last row. A pointed white
# face with a pink pearl of a nose, a star at the temple and pale fins for ears; sea green hair gathered in three great
# swells by strings of pearls, its ends curling in the air; a pale shawl and a ruffled skirt, and from it a deep blue
# mermaid's tail with rose thorns that sweeps behind her and round to two white flukes in a frill.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

so_ = sibling("solgaleo"); hy, lx, lock, so, ball, limb, Z, Head, pane, laid, Flank, flat, line, oval = so_.hy, so_.lx, so_.lock, so_.so, so_.ball, so_.limb, so_.Z, so_.Head, so_.pane, so_.laid, so_.Flank, so_.flat, so_.line, so_.oval
cloth = sibling("gardevoir").cloth
WHITE, SHADE, SEA, SEALT, SEADK, PALE, PALEDK, BLUE, BLUEDK, PINK, PINKDK, IRIS, INK = "#F4F4F7", "#C6CAD6", "#66D6E2", "#8DEAF0", "#3FB2C6", "#C3DEF8", "#A2C0EA", "#1E72E0", "#1450AE", "#F39AAE", "#D8748C", "#1F6FD0", "#22283C"
q = 0.00106
V = hy.View(q, 236, 500)
K = lambda X: 0.42 * (np.asarray(X, float) - 236)                          # in pixels: she stands swung a little, her hair toward you
H = Head(V, V(224, 184, (K(224) + 4) * q), 66)
FACE = Flank(V, H)
O = unit(*(V.N + 0.17 * Z))


def at(X, Y, d=0.0):
    return V(X, Y, (float(K(X)) + d) * q)


def on(o=0.0, slope=None):
    return lambda X, Y, l: flat(V, X, Y, (K(X) + (slope(X, Y) if slope else o)) * q + np.asarray(l))


def swell(b, name, bone, L, colour, seg=22, per=8, **kw):
    b.add(name, tube([at(*p[:3]) for p in L], np.array([p[3] for p in L]) * q, seg=seg, per=per), colour, bone, **kw)


def lick(b, name, bone, L, colour, f=0.6, **kw):
    lock(b, name, spline([at(*p[:3]) for p in L], per=3), spline([(i, p[3], 0) for i, p in enumerate(L)], per=3)[:, 1].clip(0.6) * q, V.N, colour, bone, f=f, **{"seg": 12, **kw})


def pearls(b, name, c, axis, R, r, n, start=0.0):
    a = unit(*axis); x = unit(*np.cross(a, V.N)); y = np.cross(a, x)
    for i in range(n):
        t = start + 2 * math.pi * i / n; s = r * (1.0 if i % 2 == 0 else 0.82); b.add(f"{name}{i}", ell(c + (x * math.cos(t) + y * math.sin(t)) * R * q, (s * q,) * 3, sub=3), WHITE, "head", fuse=False, surface="shell")


def add_body(b):
    swell(b, "neck", "head", [(226, 196, 2, 13), (229, 214, 0, 9), (230, 232, 0, 9), (231, 252, 0, 11)], WHITE); swell(b, "chest", "body", [(231, 246, 0, 11), (232, 272, 0, 15), (224, 302, 0, 26), (204, 328, 0, 34), (182, 334, 0, 32)], WHITE)
    swell(b, "tail0", "tail", [(168, 326, 0, 36), (145, 325, 0, 43.5), (106, 332, 2, 38), (74, 352, 8, 29), (62, 378, 18, 23.5), (76, 403, 32, 18), (102, 420, 44, 12), (128, 428, 52, 11)], BLUE, seg=26)
    swell(b, "armR", "legR", [(231, 250, 10, 9), (227, 286, 16, 9.5), (229, 326, 22, 12), (240, 358, 30, 16.5), (262, 384, 36, 20), (282, 394, 38, 15), (296, 397, 38, 6)], WHITE); swell(b, "armL", "legL", [(243, 256, -8, 9), (256, 284, -14, 9), (272, 318, -20, 12), (300, 350, -26, 17.5), (330, 371, -28, 16.5), (356, 381, -28, 10), (374, 384, -28, 3.5)], WHITE)
    b.paint(lambda P: 0.7 * smoothstep(340, 368, V.pic(P)[1]), SHADE, on=["chest"]); b.paint(lambda P: 0.55 * smoothstep(5 * q, -14 * q, P @ V.N - K(V.pic(P)[0]) * q), SHADE, on=["chest", "neck", "arm"])
    b.paint(lambda P: 0.75 * smoothstep(340, 385, V.pic(P)[1]) * (V.pic(P)[0] > 78), BLUEDK, on=["tail"]); b.paint(lambda P: 0.55 * smoothstep(10 * q, -35 * q, P @ V.N - K(V.pic(P)[0]) * q), BLUEDK, on=["tail"])


def add_head(b):
    h = lambda *r: tuple(v * q for v in r)
    b.add("skull", H.ball(0, 0, 0, h(25, 28, 26.5)), WHITE, "head"); b.add("snout", H.tube([(0, 6 * q, -1 * q, 22 * q), (0, 30 * q, -3 * q, 15.5 * q), (0, 54 * q, 3 * q, 7.5 * q), (0, 70 * q, 6 * q, 3.4 * q)], seg=22), WHITE, "head")
    b.add("nose", outward(H.ball(0, 75 * q, 7.5 * q, h(6.8, 6.8, 6.8))), PINK, "head", fuse=False, surface="shell")
    for i, (u, f, z, r) in enumerate(((10, 21, 22, 9.5), (-10, 21, 22, 9.5), (16, 8, 25, 9), (-16, 8, 25, 9), (0, 27, 20, 7), (19, -4, 25, 7.5), (-19, -4, 25, 7.5))):
        b.add(f"pearl{i}", outward(H.ball(u * q, f * q, z * q, h(r, r, r))), WHITE, "head", fuse=False, surface="shell")
    c = np.array(at(233, 177, 36)); b.add("star", lx.star(c, V.N * 0.96 + V.E * 0.28, Z, 21 * q, 9.5 * q, 6 * q, points=5, turn=math.pi / 2 - 0.12, puff=0.5), PINK, "head", fuse=False, surface="shell")
    A, C = [(214, 160), (228, 138), (246, 122), (262, 110)], [(214, 160), (236, 190), (262, 181), (275, 164), (267, 152), (279, 140), (273, 128), (264, 122), (262, 110)]
    look = lambda X, Y: srgb(PALE) + (srgb(PALEDK) - srgb(PALE)) * smoothstep(265, 215, np.asarray(X))[:, None]
    f = on(slope=lambda X, Y: 24 + 0.28 * (np.asarray(X, float) - 214)); pane(b, "finR", "head", f, A, C, 3.4 * q, 3.4 * q, look, n=34, m=13, surface="skin"); g = on(slope=lambda X, Y: 12 + 0.1 * (np.asarray(X, float) - 214)); pane(b, "finL", "head", lambda X, Y, l: FACE.turn(g(X, Y, l)), A, C, 3.4 * q, 3.4 * q, look, n=34, m=13, surface="skin")


def add_hair(b):
    swell(b, "hair0", "head", [(228, 196, -4, 12), (244, 186, -4, 27), (268, 180, -4, 46), (290, 180, -4, 48), (310, 186, -4, 36), (326, 196, -4, 18), (336, 202, -4, 12)], SEA, seg=28); swell(b, "hair1", "head", [(332, 201, -4, 12), (350, 210, -4, 19), (366, 220, -4, 28), (374, 232, -4, 27), (370, 250, -4, 16)], SEA); swell(b, "hair1b", "head", [(370, 226, -4, 26), (368, 202, -4, 19), (366, 184, -4, 12.5), (366, 170, -4, 11)], SEA)
    swell(b, "hair2", "head", [(366, 172, -4, 11), (365, 152, -4, 23), (362, 134, -4, 30), (364, 122, -4, 25)], SEA); swell(b, "hair3", "head", [(372, 128, -4, 23), (390, 140, -4, 17), (404, 156, -4, 12), (424, 167, -4, 9.5), (446, 164, -4, 9.5), (464, 151, -4, 7), (476, 137, -4, 1)], SEA)
    for i, L in enumerate(([(452, 162, -4, 8), (452, 146, -4, 5), (440, 134, -4, 4), (427, 141, -4, 0.7)], [(462, 153, -4, 7), (463, 136, -4, 5), (446, 121, -4, 0.7)], [(344, 120, 0, 13), (358, 104, 0, 7), (381, 98, 0, 0.7)], [(362, 112, 0, 11), (386, 106, 0, 6), (409, 119, 0, 0.7)], [(374, 244, -4, 15), (366, 264, -4, 9), (356, 277, -4, 5), (340, 284, -4, 0.7)], [(362, 236, 2, 14), (352, 260, 2, 7.5), (334, 272, 2, 5.5), (312, 255, 2, 0.7)], [(378, 118, -10, 13), (392, 118, -12, 8), (402, 128, -12, 0.7)])):
        lick(b, f"curl{i}", "head", L, SEA, 0.75, fuse=False, surface="fur")
    b.paint(lambda P: 0.75 * np.maximum(np.exp(-(((np.stack(V.pic(P), 1) - (278, 158)) / (22, 16)) ** 2).sum(1)), np.exp(-(((np.stack(V.pic(P), 1) - (356, 130)) / (13, 13)) ** 2).sum(1))) * (P @ V.N > K(V.pic(P)[0]) * q), SEALT, on=["hair"]); b.paint(lambda P: 0.65 * np.maximum(smoothstep(200, 236, V.pic(P)[1]) * (V.pic(P)[0] < 330), smoothstep(0, -45 * q, P @ V.N - K(V.pic(P)[0]) * q)), SEADK, on=["hair"])
    pearls(b, "string0_", np.array(at(331, 201, -4)), V.E * 0.92 + Z * -0.35 + V.N * 0.3, 18, 11, 8, 0.4); pearls(b, "string1_", np.array(at(366, 173, -4)), Z, 15.5, 9.5, 7, 0.2)


def add_frills(b):
    """The skirt where the white ends and the blue begins, and the shawl at the throat."""
    C = np.array(at(182, 328)); a = unit(*(np.array(at(120, 322)) - C)); x = unit(*np.cross(Z, a)); y = np.cross(a, x)
    def skirt(u, v):
        t = 2 * math.pi * u + math.pi; w = 0.5 + 0.5 * np.cos(7 * t + 0.6); r = (38 + 21 * v ** 0.8 + 5 * w * v ** 2) * q; h = (-10 + (44 + 10 * w) * v) * q; return C + a * h[..., None] + (x * np.cos(t)[..., None] + y * np.sin(t)[..., None]) * r[..., None]
    tone = lambda u, v: srgb(PALE) + (srgb(PALEDK) - srgb(PALE)) * ((0.5 - 0.5 * np.cos(14 * math.pi * u + 0.6)) * v * 0.9)[:, None]
    cloth(b, "skirt", skirt, 113, 9, 4.2 * q, tone, lambda u, v: np.tile(srgb(PALEDK), (len(u), 1)), "body", centre=(C[0], C[1]), surface="skin")
    T = np.array(at(231, 236))
    def shawl(u, v):
        t = 2 * math.pi * u - math.pi / 2; w = 0.5 + 0.5 * np.cos(4 * t + 2.2); low = 26 + 18 * w + 26 * np.exp(-((((t - 1.2) + math.pi) % (2 * math.pi) - math.pi) / 0.42) ** 2); r = (9 + (17 + 13 * w) * v ** 0.75) * q; return T + (V.E * np.cos(t)[..., None] + V.N * np.sin(t)[..., None]) * r[..., None] + Z * ((9 * (1 - v) ** 2 - low * v ** 1.4 + 7 * w * v) * q)[..., None]
    cloth(b, "shawl", shawl, 97, 11, 3.8 * q, lambda u, v: srgb(PALE) + (srgb("#E4F1FD") - srgb(PALE)) * (1 - v)[:, None], lambda u, v: np.tile(srgb(PALEDK), (len(u), 1)), "body", centre=(T[0], T[1]), surface="skin")


def add_flukes(b):
    f = lambda o, k: on(slope=lambda X, Y: o + k * (np.asarray(X, float) - 130) + 0.12 * (np.asarray(Y, float) - 430)); flatc = lambda c: lambda X, Y: np.tile(srgb(c), (len(X), 1)); white = lambda X, Y: srgb(WHITE) + (srgb(SHADE) - srgb(WHITE)) * smoothstep(185, 135, np.asarray(X))[:, None] * 0.8
    pane(b, "fluke0", "tail", f(66, 0.1), [(138, 436), (158, 412), (190, 401), (224, 397), (247, 409)], [(138, 436), (175, 440), (206, 443), (232, 432), (247, 409)], 9 * q, 7 * q, white, n=34, m=15, surface="skin"); pane(b, "fluke1", "tail", f(74, 0.05), [(142, 420), (135, 452), (146, 486), (170, 503)], [(142, 420), (180, 434), (195, 456), (191, 482), (170, 503)], 10 * q, 7 * q, white, n=34, m=15, surface="skin")
    pane(b, "web", "tail", f(58, 0.05), [(128, 470), (128, 432), (138, 406), (152, 402)], [(128, 470), (150, 468), (196, 440), (152, 402)], 5 * q, 5 * q, flatc(BLUEDK), n=24, m=11, surface="skin")
    pane(b, "frill", "tail", f(48, 0.05), [(106, 482), (116, 448), (120, 410), (130, 382), (152, 380), (172, 387), (194, 376), (213, 377)], [(106, 482), (124, 490), (146, 482), (176, 470), (204, 464), (228, 442), (222, 420), (206, 402), (213, 377)], 4 * q, 4 * q, lambda X, Y: srgb(PALE) + (srgb(PALEDK) - srgb(PALE)) * (0.5 + 0.5 * np.sin(np.asarray(X) * 0.12 + np.asarray(Y) * 0.05))[:, None], n=44, m=17, surface="skin")
    for i, (L, c) in enumerate((([(124, 292, 4, 9), (113, 282, 2, 7), (99, 266, 0, 0.7)], PINK), ([(113, 313, 41, 1), (96, 315, 42, 7), (73, 310, 38, 0.7)], PINK), ([(125, 351, 38, 1), (110, 358, 37, 6.5), (91, 374, 32, 0.7)], PINK), ([(158, 288, -10, 8), (163, 278, -14, 6), (169, 271, -18, 0.7)], PINKDK), ([(78, 328, -26, 7), (66, 322, -34, 6), (52, 312, -40, 0.7)], PINKDK), ([(120, 318, -42, 8), (108, 312, -52, 6), (92, 304, -58, 0.7)], PINKDK))):
        lick(b, f"thorn{i}", "tail", L, c, 0.5, fuse=False, surface="shell")


def add_lines(b, tree):
    p = lambda X, Y, l: flat(V, X, Y, (K(X) + 45) * q)
    laid(b, "smile", "head", tree, p, O, [(line((180, 198), (187, 201), (193, 196), w=1.7), "#6A7088")], lift=1.2 * q, fine=5)
    laid(b, "web", "under", tree, p, O, [(line((250, 383), (268, 393), (279, 407), w=2.0), "#9AA0AE"), (line((268, 376), (282, 390), (289, 404), w=2.0), "#9AA0AE")], lift=1.2 * q, fine=5); laid(b, "webl", "under", tree, p, O, [(line((326, 366), (346, 371), (366, 384), w=1.8), "#9AA0AE"), (line((318, 374), (340, 380), (360, 388), w=1.8), "#9AA0AE")], lift=1.2 * q, fine=5)


def primarina(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); add_head(b); face = b.skin(0.004); add_body(b); tree = b.skin(0.0046, 3); add_lines(b, tree); add_frills(b); add_flukes(b); b.build(voxel=0.0046, smooth=3, band=0.0026, wband=0.03)
    h = face.ray_cast(Vector(V(203, 181, 0.02) + 0.2 * O), Vector(-O)); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.3)); m = FACE.turn(p[None])[0]; nm = n - 2 * (n @ H.S) * H.S
    E = [(-1.0, -0.35), (-0.6, 0.3), (0.0, 0.7), (0.6, 0.85), (1.05, 0.95), (0.9, 0.1), (0.5, -0.7), (-0.2, -0.85), (-0.7, -0.7)]
    hy.gaze(b, face, [(p, n), (m, nm)], (12.5 * q, 9 * q), E, [(None, "#FFFFFF", None), (so.oval(0.62, 0.85, (0.08, 0.0)), IRIS, None), (so.oval(0.3, 0.42, (0.06, -0.02)), "#123A80", None), (so.oval(0.26, 0.22, (0.14, -0.42)), "#8FE0F6", None), (so.oval(0.15, 0.2, (-0.12, 0.34)), "#FFFFFF", None)], INK, brow=(0.3, 0.3), rim=1.13, line=0.32, fine=0.006, base=0.0016)
    add_hair(b); b.build(voxel=0.004, smooth=2, name="hair", surface="fur", band=0.003, wband=0.03); k.export(out)


if __name__ == "__main__":
    primarina(*args())
