# Shiftry sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/shiftry.py -- <the export's Shiftry.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View): an old goblin of the
# wood, crouched. Head and back are one great heap of white hair that hangs in points over its mouth, bristles behind and
# sweeps off to one side along the ground; out of it stand a long wooden nose, two pricked ears and one mean gold eye.
# Under it a body turned out of brown wood: an acorn of a belly, bulging thighs on spindle shanks, clogs on a single
# tooth, a ball for a shoulder; and for hands two fans of three great leaves, one raised behind, one spread at you.
# Its female (shiftryf.py) has the smaller fans of her own picture: shiftry(src, out, fan).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, slab, outward, args, sibling

sc = sibling("sceptile"); hy, lx, lock, so, ball, limb, blob, cutout, Z, plume = sc.hy, sc.lx, sc.lock, sc.so, sc.ball, sc.limb, sc.blob, sc.cutout, sc.Z, sc.plume
um = hy.um
BROWN, BROWNDK, BROWNLT, WHITE, WHITEDK, LEAF, LEAFDK, GOLD, INK = "#A56C46", "#7B4C2F", "#BC825A", "#D3D9DE", "#A7AFB8", "#17A03D", "#0B7A2C", "#EFD23C", "#14110E"
q = 0.0019
V = hy.View(q, 205, 493)


def add_wood(b):
    b.add("belly", hy.turned(V, [(288, 0), (296, 34), (318, 47), (340, 47), (354, 47), (372, 56), (388, 57), (402, 44), (411, 20), (414, 0)], lambda y: 192 + 0 * y, deep=0.86, d=0.035), BROWN, "body")
    # thighs like bulbs, shanks like spindles, and the clogs
    for t, L in (("L", [(134, 332, -0.045, 32), (128, 352, -0.05, 37), (131, 378, -0.055, 30), (137, 402, -0.06, 13), (136, 424, -0.06, 11)]), ("R", [(250, 338, 0.085, 34), (250, 362, 0.095, 42), (254, 388, 0.1, 32), (264, 414, 0.1, 13.5), (265, 440, 0.1, 13)])):
        limb(b, V, "leg" + t, "leg" + t, L, BROWN, seg=26)
    for t, X, Y, d, w in (("L", 130, 436, -0.06, 45), ("R", 264, 456, 0.105, 33)):
        c = V(X, Y, d); f = V.way(-0.62, 0, 0.78); s = np.cross(Z, f); deep = 0.085
        def box(name, O, z0, z1, wide, out):
            b.add(name, slab([(a * out, h) for a, h in ((-1, z0 + 0.012), (-0.93, z1 - 0.006), (-0.8, z1), (0.8, z1), (0.95, z1 - 0.012), (1.05, (z0 + z1) / 2), (0.98, z0 + 0.008), (0.8, z0), (-0.85, z0))], np.array([*(c + f * O)[:2], 0]), f, Z, wide), BROWN, "leg" + t)
        z = c[2]; box("clog" + t, 0.012, z - 0.026, z + 0.026, 0.092, 0.078); box("tooth" + t, 0.0, 0.0, z - 0.012, 0.086, 0.034)
    # the arms: a ball in the hair with two seams turned in it, and a thin stick of a forearm
    limb(b, V, "armR", "armR", [(278, 298, 0.16, 11), (292, 303, 0.185, 8), (306, 313, 0.205, 6)], BROWN); limb(b, V, "armL", "armL", [(150, 268, -0.03, 12), (132, 250, -0.05, 8), (122, 238, -0.06, 6)], BROWN)
    b.paint(lambda P: 0.75 * smoothstep(V(0, 372)[2], V(0, 412)[2], P[:, 2]), BROWNDK, on=["belly"]); b.paint(lambda P: 0.7 * smoothstep(0.075, 0.035, P[:, 2]), BROWNDK, on=["clog", "tooth"])
    b.paint(lambda P: 0.65 * np.exp(-(((np.stack(V.pic(P), 1) - (242, 348)) / (20, 20)) ** 2).sum(1)) * (P @ V.N > 0.1), BROWNLT, on=["legR"]); b.paint(lambda P: 0.55 * smoothstep(V(0, 330)[2], V(0, 300)[2], P[:, 2]), BROWNDK, on=["belly", "legL"])


def add_ball(b):
    c = V(261, 292, 0.13); r = 34 * q; b.add("shoulder", ell(c, (r, r, r)), BROWN, "armR"); ax = V.way(0.93, -0.28, 0.25)
    for t in (-0.28, 0.3):
        b.paint(lambda P, t=t: 0.95 * inside(np.abs((P - c) @ ax / r - t) - 0.028, 0.028), BROWNDK, on=["shoulder"])
    b.build(voxel=0.0068, smooth=3, name="shoulder", surface="shell")


def add_hair(b):
    blob(b, V, "heap", "head", 216, 242, 0.0, (89, 78, 0.158), WHITE); blob(b, V, "brow", "head", 176, 236, 0.045, (56, 56, 0.125), WHITE)
    blob(b, V, "back", "body", 268, 288, -0.05, (74, 96, 0.125), WHITE); limb(b, V, "train", "body", [(262, 330, -0.09, 74), (296, 380, -0.125, 72), (340, 408, -0.165, 56), (392, 418, -0.2, 38), (436, 416, -0.215, 20), (476, 413, -0.22, 1)], WHITE, seg=26)
    T = lambda n, bone, L, f=0.6: plume(b, V, n, bone, L, WHITE, f=f, seg=14)
    for i, (p, e, w, d) in enumerate((((186, 178), (220, 154), 12, 0.03), ((232, 186), (269, 163), 13, -0.02), ((262, 198), (308, 181), 15, -0.05), ((282, 214), (322, 204), 14, -0.06), ((292, 232), (347, 227), 15, -0.07), ((302, 248), (351, 248), 14, -0.075), ((306, 262), (356, 272), 15, -0.08), ((312, 280), (351, 299), 15, -0.085), ((196, 184), (240, 158), 12, -0.07), ((240, 200), (290, 174), 14, -0.1), ((276, 224), (330, 212), 15, -0.12), ((292, 256), (346, 262), 15, -0.13))):
        m = ((p[0] + e[0]) / 2, (p[1] + e[1]) / 2 - 2); e = (p[0] + (e[0] - p[0]) * 1.22, p[1] + (e[1] - p[1]) * 1.22); w *= 1.45; T(f"bristle{i}", "head" if i < 3 or i in (8, 9) else "body", [(*p, d, w), (*m, d, w * 0.95), (*e, d, 0.7)])
    for i, (p, e, w, d) in enumerate((((398, 408), (459, 389), 15, -0.2), ((404, 430), (466, 438), 14, -0.215), ((380, 442), (440, 452), 12, -0.2))):
        m = ((p[0] + e[0]) / 2, (p[1] + e[1]) / 2 + 2); e = (p[0] + (e[0] - p[0]) * 1.18, p[1] + (e[1] - p[1]) * 1.18); T(f"end{i}", "body", [(*p, d, w * 1.3), (*m, d, w * 1.1), (*e, d, 0.7)])
    for i, (X, Y0, Y1, w, d) in enumerate(((133, 282, 326, 10, 0.1), (149, 286, 316, 10, 0.135), (167, 284, 324, 12, 0.155), (192, 284, 332, 13, 0.165), (214, 288, 340, 14, 0.165), (232, 292, 330, 12, 0.15))):       # what hangs over the mouth
        T(f"fringe{i}", "head", [(X, Y0, d, w), (X - 1, (Y0 + Y1) / 2, d + 0.012, w * 0.85), (X - 2, Y1, d + 0.008, 0.7)])
    # behind, the hair falls in long locks, each from under the one above it
    rough = b.skin(0.012, 3); o = -V.N
    for i, (X, Y, u, v) in enumerate(((182, 196, -16, 50), (226, 188, 4, 54), (270, 212, 18, 54), (158, 236, -14, 46), (204, 238, 0, 56), (250, 252, 12, 58), (296, 262, 22, 54), (226, 296, 10, 60), (276, 314, 30, 56), (316, 350, 48, 42), (250, 356, 40, 50), (300, 400, 56, 26), (358, 392, 56, 20))):
        L = []
        for t, w, k in ((0.0, 15, -0.012), (0.45, 16, 0.006), (1.0, 0.8, 0.024)):
            X1, Y1 = X + u * t * 1.15, Y + v * t * 1.1; c = V(X1, Y1, 0.0); h = rough.ray_cast(Vector(c + o * 0.6), Vector(-o))[0]
            if h is not None:
                dd = float(np.array(h) @ V.N) - k; L.append((X1, Y1 + 0.17 * dd / q, dd, w))
        if len(L) == 3:
            T(f"fall{i}", "head" if Y < 215 else "body", L, 0.5)
    b.paint(lambda P: 0.75 * smoothstep(V(0, 395)[2], V(0, 462)[2], P[:, 2]), WHITEDK, on=["train", "back", "end"]); b.paint(lambda P: 0.5 * smoothstep(255, 330, V.pic(P)[0]) * (P[:, 2] > V(0, 330)[2]), WHITEDK, on=["back", "heap", "bristle"])
    b.k.weigh = sibling("ponyta").shared(lambda P: smoothstep(V(0, 250)[2], V(0, 330)[2], P[:, 2]), "head", "body", 0.6)
    tree = b.skin(0.0085, 3); sibling("ponyta").crumbs(b.build(voxel=0.0085, smooth=3, name="hair", surface="fur", wband=0.06), 30); return tree


def add_face(b):
    N0, N1 = V(146, 288, 0.13), V(88, 325, 0.3); d = N1 - N0
    b.add("nose", outward(tube([N0, N0 + d * 0.25, N0 + d * 0.62, N1], np.array([13, 12.5, 8.5, 2.4]) * q, seg=22, per=6)), BROWN, "head", fuse=False, surface="shell")
    for t, L, n in (("R", [(210, 238, 0.135, 11), (218, 210, 0.135, 19), (232, 178, 0.12, 17.5), (252, 139, 0.1, 0.8)], V.way(-0.35, 0, 0.94)), ("L", [(142, 222, 0.0, 13), (142, 196, 0.0, 16), (145, 170, 0.0, 12), (149, 142, 0.0, 0.8)], V.way(-0.5, 0, 0.86))):
        plume(b, V, "ear" + t, "head", L, BROWN, face=n, f=0.42, fuse=False, seg=18, surface="shell")
        A = np.array(L, float); I = A * (1, 1, 1, 0.46); I[:, 2] += 0.0165 if t == "R" else 0.013; I[0, :2] = A[0, :2] * 0.75 + A[1, :2] * 0.25; I[3, :2] = A[3, :2] * 0.55 + A[2, :2] * 0.45; plume(b, V, "slit" + t, "head", [tuple(p) for p in I], INK, face=n, f=0.3, fuse=False, seg=14, surface="skin")


def add_fan(b, t, hub, tips, colour, rib, fan):
    """A hand of three leaves, each a pointed blade with a wooden rib let into its middle."""
    h = np.array(hub, float)
    for i, (X, Y, d, w) in enumerate(tips):
        e = h + (np.array([X, Y, d]) - h) * fan; O, T = V(*h), V(*e); a = unit(*(T - O)); L = np.linalg.norm(T - O); n = unit(*(V.N - a * (V.N @ a))); w = w * q * (0.35 + 0.65 * fan)
        P = [(0.0, 0.0), (0.42, 0.12), (0.86, 0.32), (1.0, 0.52), (0.72, 0.78), (0.3, 0.94), (0.0, 1.0)]
        R = [(0.055 * k, v) for k, v in ((0.0, 0.17), (1.0, 0.24), (1.15, 0.4), (0.7, 0.58), (0.0, 0.67))]; rb = [(u * w * 3.2, v * L) for u, v in R] + [(-u * w * 3.2, v * L) for u, v in R[::-1][1:-1]]
        um.vane(b, f"leaf{t}{i}", O + n * 0.004 * i, a, n, [(-u * w, v * L) for u, v in P], [(u * w, v * L) for u, v in P], um.fields(colour, (rb, rib), edge=0.0022), "arm" + t, high=0.0085, low=0.0075, bend=lambda v, L=L: 0.05 * np.sin(np.clip(v / L, 0, 1) * math.pi) * 0.35, n=41, m=31, surface="leaf")


EYE = [(-1.15, -0.72), (-0.45, -0.1), (0.3, 0.45), (1.12, 1.05), (1.0, 0.0), (0.72, -0.78), (-0.2, -0.85)]


def shiftry(src, out, fan=1.0):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_wood(b); add_face(b); b.build(voxel=0.0074, smooth=3, band=0.005, wband=0.04); tree = add_hair(b); add_ball(b)
    add_fan(b, "L", (127, 240, -0.06), [(33, 156, -0.05, 24), (107, 86, -0.07, 30), (201, 122, -0.09, 22)], LEAFDK, BROWNDK, fan)
    add_fan(b, "R", (302, 309, 0.215), [(478, 348, 0.12, 20), (448, 434, 0.17, 33), (286, 434, 0.27, 28)], LEAF, BROWNLT, fan); b.build(name="fans")
    E = []
    for a, Y in ((-5.0, 258), (-92.0, 258)):       # the near eye beside the nose, the far one round the side
        d = V.N * math.cos(math.radians(a)) + V.E * math.sin(math.radians(a)); o = V(182, Y, 0.0) * (1, 1, 0) + V.N * 0.03 + Z * V(170, Y, 0.17)[2]; h = tree.ray_cast(Vector(o + d * 0.4), Vector(-d)); E.append((np.array(h[0]), unit(*(d + Z * 0.06))))
    hy.gaze(b, tree, E, (0.0435, 0.0285), EYE, [(None, INK, None), ([(-1.2, -0.85), (-0.45, -0.1), (0.2, 0.42), (0.52, 0.62), (0.4, -0.2), (0.3, -0.9)], GOLD, None), (so.oval(0.11, 0.42, (-0.2, -0.36)), INK, None)], INK, brow=(-0.05, 0.55), rim=1.1, line=0.36, fine=0.013, base=0.007)
    k.export(out)


if __name__ == "__main__":
    shiftry(*args())
