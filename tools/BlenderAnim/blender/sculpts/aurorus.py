# Aurorus (No. 699) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aurorus.py -- <the export's Aurorus.glb> <out.glb>
# From its two pictures: a long-necked beast of the ice age, walking. A small proud head masked in white, and from the
# crown of it down the neck two sails like curtains of the northern light, yellow within and lilac at their waving edge;
# a pale throat and belly with a stepped border, a row of diamonds along the side, stout legs with white nails, and a
# long tail that lifts and curls. Laid out in the picture's pixels on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted
BLUE, BLUELT, BLUEDK, PALE, PALEDK, WHITE, YELLOW, LILAC, LILACDK, GEM, GEMLT, INK = "#5F8FD0", "#86AEE4", "#3F68A4", "#B9DCE6", "#8FB6C8", "#F3F5F8", "#F4E98C", "#CFC8EA", "#A9A0D0", "#58CFE6", "#BFF0F8", "#1A2340"
B = L_.Short(262, 545, 0.0014, 0.93); Q = B.q; at = B.at


def sail(k, name, O, root, wave, d, lean, thick=0.007):
    """A curtain from the neck: rays from a root line out to a waving edge, folded, yellow to lilac on both faces.
    O: the edge's places; root: the neck's; d the depth at the root; lean how far the edge stands toward the viewer."""
    n, m = 90, 16; E_ = np.array(C.spline([(*p, 0) for p in O], per=20))[:, :2]; R = np.array(C.spline([(*p, 0) for p in root], per=20))[:, :2]
    pick = lambda L, t: np.stack([np.interp(t, np.linspace(0, 1, len(L)), L[:, i]) for i in (0, 1)], -1); T = np.linspace(0, 1, n); e, r = pick(E_, T), pick(R, T); V, K, F = [], [], []; fold = np.sin(T * math.pi * 2 * wave)
    for side in (1, -1):
        for j in range(m):
            t = j / (m - 1); p = r + (e - r) * t; dd = d + lean * t + 0.016 * t * fold + side * thick * (0.5 - 0.42 * t)
            V += [at(x, y, q) for (x, y), q in zip(p, dd)]; c = srgb(YELLOW) + (srgb(LILAC) - srgb(YELLOW)) * smoothstep(0.56, 0.7, t + 0.05 * fold)[:, None]; c = c * (1 - 0.13 * np.clip(-fold * side, 0, 1) * t)[:, None]; K += list(c)
    q = lambda s, j, i: s * n * m + j * n + i
    for s in (0, 1):
        for j in range(m - 1):
            for i in range(n - 1):
                f = [q(s, j, i), q(s, j, i + 1), q(s, j + 1, i + 1), q(s, j + 1, i)]; F.append(f if s == 0 else f[::-1])
    for i in range(n - 1):
        F += [[q(0, 0, i + 1), q(0, 0, i), q(1, 0, i), q(1, 0, i + 1)], [q(0, m - 1, i), q(0, m - 1, i + 1), q(1, m - 1, i + 1), q(1, m - 1, i)]]
    for j in range(m - 1):
        F += [[q(0, j, 0), q(0, j + 1, 0), q(1, j + 1, 0), q(1, j, 0)], [q(0, j + 1, n - 1), q(0, j, n - 1), q(1, j, n - 1), q(1, j + 1, n - 1)]]
    k.bird.add(name, outward((np.array(V), F)), None, "sail", tint=np.clip(np.array(K), 0, 1), fuse=False, surface="skin")


def aurorus(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone)
    A("trunk", tube([at(136, 368, 0.0), at(190, 386, 0.0), at(262, 388, 0.0), at(330, 392, -0.01)], [66 * Q, 72 * Q, 74 * Q, 56 * Q], seg=36, per=8)); A("neck", tube([at(130, 372, 0.0), at(98, 300, 0.0), at(98, 224, 0.0), at(110, 152, 0.0)], [58 * Q, 37 * Q, 25 * Q, 22 * Q], seg=30, per=8))
    # legs like pillars, the far fore leg stepping
    for n, L, R, d in (("legR", [(204, 396), (196, 450), (174, 496), (158, 526)], [46, 36, 27, 27], [0.06, 0.08, 0.085, 0.085]), ("legL", [(140, 404), (120, 440), (98, 470), (96, 498)], [36, 29, 23, 21], [-0.05, -0.06, -0.06, -0.055]), ("hindR", [(318, 408), (344, 452), (348, 496), (346, 526)], [50, 38, 27, 26], [0.045, 0.07, 0.075, 0.075]), ("hindL", [(262, 420), (264, 460), (264, 502)], [38, 29, 23], [-0.055, -0.07, -0.07])):
        P = [at(x, y, e) for (x, y), e in zip(L, d)]; A(n, tube(P, [r * Q for r in R], seg=26, per=8), n); x, y = L[-1]
        for i, (dx, dd) in enumerate(((-20, 0.006), (-9, 0.026), (7, 0.027))):
            k.add(f"nail{n}{i}", ell(at(x + dx * R[-1] / 26, y + 11, d[-1] + dd * R[-1] / 26), (8.5 * Q, 8.5 * Q, 9 * Q), sub=3), WHITE, n, fuse=False, surface="shell")
    # the tail, rising to a curl
    TL = [(338, 384, -0.01), (396, 380, -0.03), (450, 346, -0.05), (492, 290, -0.06), (506, 252, -0.062), (488, 230, -0.06), (462, 228, -0.056), (446, 246, -0.052), (454, 266, -0.05), (468, 262, -0.05)]; A("tail", tube([at(*p) for p in TL], [r * Q for r in (52, 36, 26, 18, 14.5, 12.5, 11, 10, 9.5, 8)], seg=22, per=9), "tail")
    # the head: small, a white mask with points at the cheek
    A("skull", ell(at(108, 126, 0.0), (34 * Q, 33 * Q, 27 * Q), rot=(0, -6, 0), sub=5), "head"); A("muzzle", tube([at(98, 134, 0.004), at(72, 142, 0.01), at(62, 146, 0.012)], [23 * Q, 17 * Q, 11 * Q], seg=22, per=8), "head")
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.55 * smoothstep(0.02, -0.12, P @ B.N), BLUEDK); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 1] - 332) / 20) ** 2) * (X(P)[:, 0] > 170), BLUELT, on=["trunk"])
    step = lambda y: np.interp(y, [170, 200, 214, 236, 252, 290, 306, 356, 372, 400, 470], [98, 104, 92, 90, 104, 92, 78, 84, 100, 112, 132]); b.paint(lambda P: smoothstep(1.5, -1.5, X(P)[:, 0] - np.where(P @ B.N > -0.012, step(X(P)[:, 1]), step(X(P)[:, 1]) - 12)) * smoothstep(168, 174, X(P)[:, 1]), PALE, on=["neck", "trunk"])
    b.paint(lambda P: smoothstep(-2, 2, X(P)[:, 1] - np.interp(X(P)[:, 0], [120, 180, 250, 300, 340], [424, 432, 414, 438, 440])), PALE, on=["trunk"])
    b.paint(lambda P: smoothstep(1.5, -1.5, X(P)[:, 1] - np.interp(X(P)[:, 0], [54, 84, 104, 122, 136], [130, 124, 134, 142, 112])) * smoothstep(100, 105, X(P)[:, 1] + 0.12 * (X(P)[:, 0] - 80)), WHITE, on=["skull", "muzzle"])
    tree = b.skin(0.0066, 4)
    for i, (x, y, r, bone) in enumerate(((110, 250, 7, "body"), (111, 322, 11, "body"), (180, 368, 12, "body"), (250, 368, 13, "body"), (316, 378, 10.5, "body"), (370, 400, 9.5, "tail"), (412, 390, 9, "tail"), (448, 374, 7.5, "tail"))):
        for s in (1, -1):
            h = tree.ray_cast(Vector(np.array(at(x, y, 0)) + B.N * 0.6 * s), Vector(-B.N * s))[0]
            if h is None:
                continue
            p = np.array(h); e = unit(*B.E); V, F = hull([p + e * r * Q, p - e * r * Q, p + (0, 0, r * 1.05 * Q), p - (0, 0, r * 1.05 * Q), p + B.N * s * 0.0085, p - B.N * s * 0.01], merge=3); c = np.array([srgb(GEMLT) if v[2] > p[2] + 0.001 else srgb(GEM) for v in V]); b.add(f"gem{i}{s}", (V, F), None, bone, tint=c, fuse=False, surface="metal")
    # the two sails
    ROOT = [(116, 104), (126, 150), (122, 210), (128, 262), (142, 306)]; EDGE = [(150, 40), (214, 28), (246, 34), (252, 58), (298, 74), (306, 98), (294, 128), (318, 152), (318, 178), (294, 204), (280, 238), (246, 262), (212, 276), (186, 300), (160, 314)]
    sail(k, "sailR", EDGE, ROOT, 5.5, 0.016, 0.055); sail(k, "sailL", [(108, 74), (86, 20), (62, 48), (46, 84), (58, 112), (40, 142), (42, 172), (56, 194), (48, 224), (56, 250), (66, 276)], [(104, 104), (96, 110), (92, 150), (90, 190), (86, 230), (84, 270)], 4.5, -0.02, -0.075)
    k.add("jewel", hull([at(82, 116, 0.022), at(74, 112, 0.024), at(72, 122, 0.028), at(80, 126, 0.03), at(77, 118, 0.036)], merge=3), GEM, "head", fuse=False, surface="metal")
    ob = b.build(voxel=0.0064, smooth=4, band=0.004, wband=0.045)
    for t in ("legR", "legL", "hindR", "hindL"):
        C.share(ob, t, "body", 0.85)
    C.share(ob, "tail", "body", 0.6); C.share(ob, "sail", "body", 0.35); EYE = [(-1.0, -0.3), (-0.6, 0.4), (0.1, 0.85), (0.8, 0.85), (1.0, 0.1), (0.55, -0.8), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F6F8FA"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.56, (v + 0.02) / 0.8); c[q < 1] = srgb("#2B84C8"); c[q < 0.62] = srgb("#5CB4E8"); c[np.hypot((u + 0.02) / 0.16, (v + 0.02) / 0.5) < 1] = srgb(INK); c[np.hypot((u + 0.2) / 0.12, (v - 0.36) / 0.18) < 1] = 1.0; return c
    L_.eyes(b, k, B, [(at(98, 130, 0.0), B.N * s - unit(*B.E) * 0.3 + np.array([0, 0, 0.05])) for s in (1, -1)], (0.0225, 0.0195), EYE, look, WHITE, rimwide=1.09, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    aurorus(*args())
