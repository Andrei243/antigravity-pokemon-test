# Torterra sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/torterra.py -- <the export's Torterra.glb> <out.glb>
# Grotle grown (grotle.py's helpers), held to the games' own 3D picture in its pixels: a wide low beast whose belly hangs near
# the ground between four thick rounded legs with broad white nails; a high green shell, bare earth behind, girdled by a broad
# pale band that stands off it and slopes from high over the head to low over the tail, a pale plate on its brow; a mountain of
# white peaks down one side, and on the other a tree with a root that runs forward and a great crumpled crown; a heavy green
# head low in front with a dark hooked beak, red eyes in dark sockets and a long white horn at each cheek; a saw of a tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, smoothstep, unit, boxy, outward, sibling, args

g = sibling("grotle"); Bird, ramp, cutout, so, solid = g.Bird, g.ramp, g.cutout, g.so, g.solid
M = g.Photo(38, 10, 0.0042, 225, 477)
GREEN, GREENDK, GREENLT, SEAM = "#15A94A", "#0B7C36", "#2FC465", "#0A5A2A"
EARTH, EARTHDK, EARTHLT, WOOD, WOODDK = "#C98C50", "#9A683A", "#DDA264", "#B07A46", "#8A5C34"
PALE, PALEDK, PALELT = "#CFD6DD", "#A4ADB6", "#E4E9EE"
BEAK, SOCKET = "#4C5254", "#3C4448"

#        y      half   base   crown
SHELL = [(-0.74, 0.05, 0.79, 0.825), (-0.71, 0.23, 0.78, 0.87), (-0.62, 0.4, 0.755, 0.925), (-0.47, 0.51, 0.7, 0.965), (-0.26, 0.575, 0.625, 0.98), (-0.02, 0.595, 0.54, 0.955), (0.2, 0.575, 0.46, 0.88),
         (0.4, 0.505, 0.43, 0.77), (0.55, 0.39, 0.4, 0.65), (0.66, 0.22, 0.385, 0.525), (0.7, 0.05, 0.38, 0.45)]
TAB = g.rows(SHELL, 6)


def band_z(y):
    """The girdle's middle: down from the brow, and level again over the tail."""
    y = np.asarray(y, float); return 0.548 - 0.355 * np.minimum(y, 0.2) - 0.19 * np.maximum(y - 0.2, 0)


def shell_at(i, a, lift=0.0):
    y, w, z0, z1 = (np.interp(i, np.arange(len(TAB)), TAB[:, c]) for c in range(4)); q = np.radians(a); e = 2 / 2.2
    return np.stack([(w + lift) * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** e, y, z0 + (z1 - z0 + lift) * np.abs(np.sin(q)) ** e], -1)


def over(x, y, lift=0.0):
    """The shell's skin over a place seen from above."""
    x, y = np.asarray(x, float), np.asarray(y, float); i = np.interp(y, TAB[:, 0], np.arange(len(TAB))); w = np.interp(y, TAB[:, 0], TAB[:, 1]); s = np.clip(x / w, -0.985, 0.985)
    return shell_at(i, np.degrees(np.arccos(np.sign(s) * np.abs(s) ** 1.1)), np.asarray(lift, float))


def add_shell(b):
    n = len(TAB); A = np.linspace(0, 180, 37); R = []
    for i in range(n):
        top = shell_at(np.full(37, i), A); lo = top[[36, 0]]; R.append(np.vstack([top, [lo[0] + (lo[1] - lo[0]) * f for f in np.linspace(0, 1, 7)[1:-1]]]))
    shp = solid(np.array(R)); up = np.concatenate([np.tile(np.concatenate([np.sin(np.radians(A)), np.zeros(5)]), n), [0.5, 0.5]])
    b.add("shell", shp, None, "body", tint=ramp(up, [(0, GREENDK), (0.35, GREEN), (1, GREENLT)]), fuse=False, surface="shell")
    # bare earth behind, its edge ragged as grass leaves it
    rs = np.random.RandomState(4); E = []
    for i, x in enumerate(np.linspace(0.56, -0.5, 23)):
        E.append((x, 0.1 + 0.3 * abs(x - 0.12) ** 1.3 + (0.045 if i % 2 else -0.045) + rs.uniform(-0.03, 0.03)))
    O = E + [(-0.44, 0.47), (-0.3, 0.6), (-0.12, 0.675), (0.12, 0.675), (0.3, 0.6), (0.44, 0.47)]
    P, F = cutout(over, O, 0.008, 0.014, 0.075); b.add("earth", (P, F), None, "body", tint=ramp(P[:, 2], [(0.4, EARTHDK), (0.6, EARTH), (0.9, EARTHLT)]), fuse=False, surface="shell")
    # the band: a broad pale girdle standing upright off the shell, thick, high in front
    m = 73; a = np.linspace(0, 2 * math.pi, m)[:-1]; S = []
    for out, dz in ((0.028, -0.066), (0.058, -0.052), (0.066, 0.05), (0.05, 0.066), (0.006, 0.07), (0.0, -0.066)):
        x, y = (0.6 + out) * np.sin(a), -0.02 - (0.745 + out) * np.cos(a); S.append(np.stack([x, y, band_z(y) + dz], 1))
    S = np.array(S).transpose(1, 0, 2); k = len(S); V = S.reshape(-1, 3); F = [[i * 6 + j, i * 6 + (j + 1) % 6, ((i + 1) % k) * 6 + (j + 1) % 6, ((i + 1) % k) * 6 + j] for i in range(k) for j in range(6)]
    b.add("band", outward((V, F)), None, "body", tint=np.tile(np.array([srgb(c) for c in (PALEDK, PALEDK, PALE, PALELT, PALELT, PALEDK)]), (k, 1)), fuse=False, surface="shell")
    # the plate on its brow
    P, F = cutout(over, [(0.3, -0.665), (0.165, -0.41), (0.0, -0.385), (-0.165, -0.41), (-0.3, -0.665), (0.0, -0.715)], 0.03, 0.05, 0.12); b.add("plate", (P, F), "#BEC6CE", "body", fuse=False, surface="shell")
    for j, (y0, y1) in enumerate(((-0.2, -0.3), (0.16, 0.06))):
        x = np.linspace(-0.52, 0.52, 25); L = over(x, y1 + (y0 - y1) * np.abs(x / 0.52) ** 1.5); L = L[L[:, 2] > band_z(L[:, 1]) + 0.03]
        b.add(f"seam{j}", outward(tube(L, 0.0085 * np.ones(len(L)), seg=8, per=1)), SEAM, "body", fuse=False, surface="shell")


def peak(b, name, x, y, r, h, lean, seed):
    """A peak of white rock: ridged faces from a broad foot to one point."""
    rs = np.random.RandomState(seed); o = over(x, y) - (0, 0, 0.05); m = 9; R = []
    tip = o + np.array([lean[0], lean[1], h + 0.05])
    for f, w in ((0, 1.12), (0.3, 0.72), (0.62, 0.36), (0.9, 0.1)):
        q = np.arange(m) * 2 * math.pi / m; k = w * r * np.where(np.arange(m) % 2, 0.84, 1.08) * (1 + 0.08 * np.sin(q * 2 + seed))
        R.append(o + (tip - o) * f + np.stack([k * np.cos(q), k * 0.95 * np.sin(q), np.zeros(m)], 1))
    V = np.vstack([*R, tip[None], o[None]]); F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(3) for j in range(m)] + [[3 * m + j, 3 * m + (j + 1) % m, 4 * m] for j in range(m)] + [[(j + 1) % m, j, 4 * m + 1] for j in range(m)]
    V, F = outward((V, F)); W, G = [], []                                    # each face its own points: flat stone
    for f in F:
        G.append(list(range(len(W), len(W) + len(f)))); W += [V[i] for i in f]
    W = np.array(W); C = np.zeros((len(W), 3))
    for f in G:
        v = np.cross(W[f[1]] - W[f[0]], W[f[2]] - W[f[0]]); v = v / (np.linalg.norm(v) + 1e-12); C[f] = ramp(v @ unit(0.55, -0.45, 0.7), [(-0.3, "#98A2AC"), (0.3, "#BAC3CC"), (0.8, "#D3DAE1")])
    b.add(name, (W, G), None, "body", tint=C, fuse=False, surface="shell")


def add_tree(b):
    T = [(0.17, 0.4, 0.62), (0.165, 0.37, 0.82), (0.17, 0.33, 0.98), (0.13, 0.29, 1.12), (0.08, 0.26, 1.24)]
    b.add("trunk", tube(T, [0.17, 0.105, 0.088, 0.062, 0.045]), WOOD, "body", surface="shell")
    b.add("bough", tube([(0.17, 0.33, 0.96), (0.27, 0.38, 1.02), (0.38, 0.45, 1.07)], [0.07, 0.05, 0.035]), WOOD, "body", surface="shell")
    for i, (P, r) in enumerate((([(0.15, 0.32, 0.93), (0.13, 0.17, 0.955), (0.17, -0.02, 0.968), (0.2, -0.2, 0.978), (0.17, -0.3, 0.98)], (0.062, 0.05, 0.04, 0.03, 0.006)), ([(0.2, 0.38, 0.84), (0.33, 0.33, 0.76), (0.43, 0.26, 0.69)], (0.06, 0.036, 0.005)),
                              ([(0.2, 0.44, 0.75), (0.26, 0.53, 0.6), (0.29, 0.585, 0.5)], (0.066, 0.038, 0.005)), ([(0.12, 0.41, 0.8), (-0.02, 0.42, 0.79), (-0.14, 0.38, 0.79)], (0.06, 0.036, 0.005)))):
        b.add(f"rootT{i}", tube(P, r), WOOD, "body", surface="shell")
    b.paint(lambda P: 0.75 * inside(np.abs(np.sin(np.arctan2(P[:, 1] - 0.36, P[:, 0] - 0.16) * 3.5 + 3 * P[:, 2])) - 0.2, 0.12) * (P[:, 2] > 0.7), WOODDK)
    b.build(voxel=0.0165, smooth=2, band=0.02, wband=0.05, name="tree")


def add_crown(b):
    """The crown: four masses of leaf, each a ball crumpled into folds with a notched outline, dark in the folds and lit above."""
    rs = np.random.RandomState(9)
    for j, (c, r) in enumerate((((0.1, 0.27, 1.36), (0.5, 0.41, 0.235)), ((-0.2, 0.2, 1.31), (0.27, 0.27, 0.17)), ((0.24, 0.33, 1.5), (0.28, 0.25, 0.15)), ((0.46, 0.53, 1.12), (0.28, 0.27, 0.19)))):
        D, F = ell((0, 0, 0), (1, 1, 1), sub=4); c, r = np.array(c), np.array(r); S = D * r / 0.3; k = np.zeros(len(D))
        for f, w in ((4.0, 0.045), (8.5, 0.055), (17.0, 0.04)):                 # folds within folds, sharp along their crests
            for q in range(3):
                g_ = unit(*rs.normal(size=3)); h = unit(*rs.normal(size=3)); k += w * (0.62 - np.abs(np.sin(f * (S @ g_) + 1.7 * np.sin(f * 0.6 * (S @ h)) + 5 * rs.rand()))) * 0.8
        k += rs.uniform(-0.022, 0.022, len(D)); V = c + D * r + D * k[:, None] * (0.3 + 0.7 * r) * 0.95
        q = 0.42 * D[:, 2] + 2.6 * k + 0.1 * (D @ unit(0.5, -0.8, 0)) + 0.1
        b.add(f"crown{j}", outward((V, F)), None, "canopy", tint=ramp(q, [(-0.6, "#07562A"), (-0.15, "#0C7F38"), (0.25, GREEN), (0.75, GREENLT)]), fuse=False, surface="leaf")


def add_body(b):
    b.add("trunk", ell((0, -0.06, 0.4), (0.52, 0.64, 0.28), deform=boxy(2.3)), EARTH, "body")
    b.add("chest", ell((0, -0.5, 0.44), (0.36, 0.3, 0.25)), EARTH, "body")
    b.add("tail", tube([(0, 0.42, 0.28), (0.03, 0.7, 0.19), (0.13, 0.93, 0.185), (0.3, 1.13, 0.275)], [0.2, 0.13, 0.078, 0.012]), EARTH, "body")
    b.add("neck", tube([(0, -0.5, 0.5), (0, -0.76, 0.52)], [0.24, 0.2]), GREEN, "head")
    b.add("head", ell((0, -0.83, 0.565), (0.235, 0.225, 0.205), deform=boxy(2.25)), GREEN, "head")
    b.add("jowl", ell((0, -0.86, 0.46), (0.2, 0.19, 0.12)), GREEN, "head")
    # green over the flanks and down the tail, its lower edge a slow saw
    z = lambda P: 0.32 - 0.05 * smoothstep(-0.3, 0.2, P[:, 1]) + 0.25 * smoothstep(-0.36, -0.56, P[:, 1]) - 0.085 * smoothstep(0.4, 0.7, P[:, 1]) + 0.05 * smoothstep(0.8, 1.1, P[:, 1]) + 0.012 * np.sin(P[:, 1] * 17)
    b.paint(lambda P: inside(z(P) - P[:, 2], 0.009) * (P[:, 1] > -0.7), GREENDK)
    b.paint(lambda P: 0.5 * inside(z(P) + 0.05 - P[:, 2], 0.03) * (P[:, 1] > -0.7), GREEN)
    b.paint(lambda P: 0.6 * smoothstep(0.24, 0.1, P[:, 2]) * (P[:, 1] > -0.6), EARTHDK, on=["trunk", "chest", "tail"])


def add_legs(b):
    """Thick round-topped legs of their own, each with three broad nails wrapped on its foot."""
    for nm, bone, (hx, hy), (fx, fy) in (("leg", "leg{s}", (0.43, -0.34), (0.45, -0.385)), ("hind", "hind{s}", (0.42, 0.36), (0.44, 0.36))):
        P = [(hx - 0.03, hy + 0.03, 0.38), (hx, hy, 0.28), (fx, fy, 0.16), (fx, fy - 0.004, 0.05), (fx, fy - 0.004, 0.012)]; r = [0.125, 0.158, 0.165, 0.17, 0.158]
        V, F = tube(P, r, seg=28, per=6); V[:, 2] = np.maximum(V[:, 2], 0.0)
        b.add(nm, outward((V, F)), None, bone, tint=ramp(V[:, 2], [(0, EARTHDK), (0.14, EARTH), (0.4, EARTHLT)]), fuse=False, mirror=True)
        def foot(u, v, l, f=np.array([fx, fy - 0.004])):
            q = np.asarray(u) / 0.17; v = np.asarray(v); R = np.interp(v, [0, 0.012, 0.05, 0.16, 0.28], [0.156, 0.165, 0.17, 0.166, 0.158]) + np.asarray(l); return np.stack([f[0] + R * np.sin(q), f[1] - R * np.cos(q), v], -1)
        for i, (a, w, h) in enumerate(((-48, 0.052, 0.115), (6, 0.075, 0.15), (62, 0.052, 0.115))):
            c = math.radians(a) * 0.17; O = [(c - w, 0.002), (c - w * 0.86, h * 0.55), (c, h), (c + w * 0.86, h * 0.55), (c + w, 0.002)]
            V, F = cutout(foot, O, 0.013, 0.03, 0.06); b.add(f"{nm}nail{i}", (V, F), None, bone, tint=ramp(V[:, 2], [(0, PALE), (0.1, "#E9EDEE")]), fuse=False, mirror=True, surface="shell")


def add_head(b, t):
    def hook(V):
        V = boxy(2.8)(V); q = np.clip(-V[:, 1], 0, 1); V[:, 0] *= 1 - 0.45 * q; V[:, 2] = V[:, 2] * (1 - 0.15 * q) - 0.42 * q ** 2; return V
    b.add("beak", outward(ell((0, -1.0, 0.53), (0.142, 0.13, 0.13), deform=hook)), BEAK, "head", fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", ell((0.085 * s, -1.058, 0.53), (0.012, 0.012, 0.02), sub=2), "#1E2224", "head", fuse=False)
    M.mark(b, t, "cheek", [(97, 386), (114, 378), (134, 386), (146, 388), (142, 396), (132, 399), (122, 403), (112, 410), (94, 409)], EARTH, "head", lift=0.005, thick=0.01, fine=0.03)
    M.mark(b, t, "socket", [(112, 377), (124, 376), (146, 364), (149, 366), (148, 378), (141, 388), (130, 392), (118, 387)], SOCKET, "head", lift=0.009, thick=0.012, fine=0.03)
    M.line(b, t, "capseam", [(90, 332), (100, 332), (116, 338), (130, 352), (137, 366)], 0.0075, SEAM, "head", n=14)
    M.line(b, t, "neckseam", [(168, 336), (174, 346), (177, 358)], 0.0075, SEAM, "head", n=8)
    # the horn at each cheek: a long blade of kite section
    o, e = np.array([0.2, -0.75, 0.535]), np.array([0.6, -0.61, 0.555]); d = unit(*(e - o)); f = unit(*np.cross(d, (0, 0, 1.0))); z = np.cross(f, d)
    P = [o - d * 0.04, e, o + d * 0.09 + z * 0.085, o + d * 0.09 - z * 0.08, o + d * 0.085 + f * 0.05, o + d * 0.085 - f * 0.05]
    b.add("horn", hull(P), PALE, "head", fuse=False, mirror=True, surface="shell")


EYE = [(-0.95, -0.35), (-0.4, 0.05), (0.3, 0.55), (0.98, 0.95), (1.0, 0.2), (0.72, -0.55), (0.1, -0.92), (-0.55, -0.82)]


def torterra(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); t = b.skin(0.0165, 4)
    add_head(b, t); grown = b.grow((0, -0.64, 0.5), 1.13, keep=("neck",)); eye, look = M.hit(t, 129, 377); eye = grown(eye)
    add_shell(b); add_legs(b); add_crown(b)
    for i, (x, y, r, h, l) in enumerate(((-0.3, -0.27, 0.095, 0.2, (-0.05, -0.05)), (-0.33, 0.1, 0.185, 0.42, (0.0, -0.03)), (-0.27, 0.41, 0.13, 0.27, (-0.03, 0.05)), (-0.02, 0.56, 0.08, 0.15, (0, 0.08)))):
        peak(b, f"peak{i}", x, y, r, h, l, i + 2)
    b.build(voxel=0.0165, smooth=4, band=0.01, wband=0.07)
    add_tree(b)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); p = np.array(tree.find_nearest(tuple(eye))[0]); n = unit(*(look * 0.6 + M.d * 0.6))
    g.eyes_of(b, tree, p, n, (0.083, 0.069), EYE, [(None, "#F1F1F0", None), (so.oval(0.42, 0.52, (0.0, -0.16), n=22), "#D8202C", None), (so.oval(0.15, 0.2, (0.0, -0.16), n=12), "#FBEDEC", None)],
              "#15201C", brow=(0.0, 0.5), line=0.3, fine=0.03, rim=1.1, base=0.009, shut="#C6CDD2")
    g.ease_head(0.75)
    k.export(out)


if __name__ == "__main__":
    torterra(*args())
