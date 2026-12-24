# Krabby (No. 98) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/krabby.py -- <the export's Krabby.glb> <out.glb>
# From its two pictures: a small crab with its fists up. Two hooked claws as big as its body held over it, dark inside;
# an orange dome with two little horns over a pale jaw like a bowl, a fang at each side of it, and round staring eyes;
# thin jointed legs. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash
ORANGE, ORANGELT, ORANGEDK, CREAM, CREAMLT, CREAMDK, DARK, WHITE, INK = "#E8743C", "#F6A070", "#B04E22", "#E8D4B8", "#F6EADA", "#BCA284", "#46434A", "#F8F8F6", "#17131A"
B = L_.Short(289, 548, 0.0019, 0.62); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def horn(b, name, L, R, d, bone, colour, shade, flat=0.75, surface="shell", light=None):
    """A piece of claw or leg along L, lit from above; shared with kingler.py."""
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=26, per=11), P, flat)); S = np.array(C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; m = (0.75 * smoothstep(0.1, -0.9, o @ unit(*(N * 0.5 + UP * 0.8))))[:, None]; c = srgb(colour) * (1 - m) + srgb(shade) * m
    if light:
        h = (0.7 * smoothstep(0.72, 0.98, o @ unit(*(N * 0.6 + UP * 0.6 - E * 0.4))))[:, None]; c = c * (1 - h) + srgb(light) * h
    b.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def seat(b):
    """How far forward along the view the fused body stands at a point of the picture (krabby, kingler: fangs)."""
    from mathutils import Vector
    t = b.skin(0.0068, 4)
    def d(x, y):
        o = at(x, y, 0.6); h = t.ray_cast(Vector(o), Vector(-N))[0]; return 0.0 if h is None else 0.6 - (Vector(o) - h).length
    return d


def krabby(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=ORANGE: b.add(n, s, c, bone)
    A("shell", ell(at(289, 446, 0.0), (104 * Q, 84 * Q, 48 * Q), sub=5)); A("jaw", ell(at(289, 476, 0.012), (100 * Q, 86 * Q, 41 * Q), sub=5), c=CREAM); A("lip", tube([at(196, 452, 0.05), at(240, 470, 0.15), at(289, 474, 0.17), at(338, 470, 0.15), at(382, 452, 0.05)], [12 * Q, 15 * Q, 16 * Q, 15 * Q, 12 * Q], seg=20, per=9), c=CREAM)
    on = seat(b)
    for i, x in enumerate((214, 364)):
        s = -1 if i == 0 else 1; d = on(x, 456) - 0.012; A(f"fang{i}", tube([at(x - s * 6, 464, d), at(x + s * 1, 450, d + 0.004), at(x + s * 5, 431, d + 0.002)], [17 * Q, 12 * Q, 3 * Q], seg=16, per=8), c=CREAM); horn(b, f"spike{i}", [(289 + s * 22, 420), (289 + s * 22, 396), (289 + s * 18, 364)], [14, 11, 5], 0.02, "body", ORANGE, ORANGEDK, 1.0, light=ORANGELT)
    M = lambda L, s: [(289 + s * (289 - x) if s > 0 else x, y) for x, y in L]
    for t, bn, s, d in (("L", "armL", -1, 0.03), ("R", "armR", 1, 0.0)):
        horn(b, "claw" + t, M([(176, 412), (138, 386), (126, 338), (150, 298), (196, 292), (236, 336)], s), [26, 35, 37, 32, 24, 1.5], d, bn, ORANGE, ORANGEDK, 0.85, light=ORANGELT); horn(b, "thumb" + t, M([(150, 396), (184, 404), (212, 392), (224, 364)], s), [27, 24, 17, 1.5], d, bn, ORANGE, ORANGEDK, 0.8, light=ORANGELT); horn(b, "palm" + t, M([(164, 384), (170, 350), (182, 324)], s), [24, 25, 16], d, bn, DARK, INK, 0.5)
        for i, (L, R, dd) in enumerate((([(214, 462), (172, 470), (134, 466)], [11, 9, 11], (0.02, 0.04, 0.05)), ([(134, 468), (134, 440), (146, 414)], [11, 9, 13], (0.05, 0.044, 0.036)))):
            horn(b, f"arm{t}{i}", M(L, s), R, [d + v for v in dd], bn, CREAM, CREAMDK, 1.0)
        for j, (K, R, dd) in enumerate((([(210, 482), (164, 462), (132, 478)], [12, 10, 11], (0.06, 0.11, 0.13)), ([(212, 484), (160, 474), (120, 484)], [12, 10, 10], (-0.05, -0.1, -0.12)))):
            e = K[2]; horn(b, f"thigh{t}{j}", M(K, s), R, dd, "leg" + t, CREAM, CREAMDK, 1.0); f = (100 - 8 * j, 532); horn(b, f"shin{t}{j}", M([e, ((e[0] + f[0]) / 2 - 3, (e[1] + f[1]) / 2), f], s), [12, 9, 9], [dd[2], dd[2] * 1.05, dd[2] * 1.08], "leg" + t, CREAM, CREAMDK, 1.0)
            for m, (x, y) in enumerate(((70, 545), (84, 547))):
                horn(b, f"toe{t}{j}{m}", M([f, ((f[0] + x) / 2, 537), (x, y)], s), [10, 8, 2], [dd[2] * 1.08, dd[2] * 1.1 + 0.01 * m, dd[2] * 1.1 + 0.016 * m], "leg" + t, CREAMLT, CREAMDK, 1.0)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; rim = lambda P: 437 + 22 * np.exp(-((X(P)[:, 0] - 289) / 46) ** 2) * (dep(P) > 0); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - rim(P)), ORANGE, on=["shell", "jaw", "lip"]); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - rim(P)), CREAM, on=["shell", "jaw", "lip"]); b.paint(lambda P: 0.55 * smoothstep(484, 520, X(P)[:, 1]), CREAMDK, on=["jaw", "shell"]); b.paint(lambda P: 0.5 * smoothstep(0.0, -0.13, dep(P)) * (X(P)[:, 1] < 446), ORANGEDK, on=["shell"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 0] - 232) / 20) ** 2 - ((X(P)[:, 1] - 408) / 6) ** 2), ORANGELT, on=["shell"])
    for s in (1, -1):
        b.paint(lambda P, s=s: smoothstep(1.6, 0.8, np.abs(np.hypot((X(P)[:, 0] - 289 - s * 66) / 42, (X(P)[:, 1] - 516) / 26) - 1) * 26) * (dep(P) > 0), CREAMDK, on=["jaw"])
    b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.03)
    EYE = [(-0.95, -0.55), (-1.0, 0.1), (-0.7, 0.75), (0.0, 1.0), (0.7, 0.75), (1.0, 0.1), (0.95, -0.55), (0.0, -0.7)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot(u + 0.12, v - 0.1) < 0.2] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(328, 424, 0.0), N * 0.95 + E * 0.18 + UP * 0.24), (at(250, 424, 0.0), N * 0.95 - E * 0.18 + UP * 0.24)], (0.0385, 0.036), EYE, look, ORANGE, rimwide=1.1, cut=(0.12, 0.5), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    krabby(*args())
