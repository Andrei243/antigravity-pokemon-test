# Lopunny (No. 428) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lopunny.py -- <the export's Lopunny.glb> <out.glb>
# From its two pictures: a rabbit that is mostly ears. They stand up off the crown, fold over and come down in a brown
# point at each side, and out of them hang two great falls of cream wool, narrow at the top and a third of a height wide
# where they end in puffs, down to its shins. A round head with tall dark eyes, a pink nose and a smile, and two cream
# feathers of brow as long as the head is wide; its paws held up before its chest in a muff of cream wool, brown claws
# over the edge; a furred brown body, haunches, a ball of a tail, and cream shins that run down to the points of its toes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, inside, smoothstep, unit, srgb, spline, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
eyes5 = sibling("pharaurum").eyes5; eased = sibling("mephitarch").eased; ease = sibling("aurelias").ease

BROWN, BROWNDK, BROWNLT = "#985D47", "#74432F", "#AC6F57"
CREAM, CREAMDK, CREAMLT = "#E3CF9A", "#C4A96E", "#EDDFB2"
PINK, INK = "#E08FA8", "#1C1214"

HC = np.array([0, -0.03, 0.845])


def add_body(b):
    A = lambda n, s, c=BROWN, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("trunk", tube([(0, 0.03, 0.45), (0, 0.02, 0.54), (0, 0.0, 0.62), (0, -0.004, 0.68)], [0.095, 0.074, 0.074, 0.052], seg=22))
    A("hip", ell((0, 0.035, 0.44), (0.118, 0.105, 0.092)))
    A("neck", tube([(0, 0.0, 0.68), (0, -0.015, 0.78)], [0.045, 0.045]), bone="head")
    A("tail", ell((0.03, 0.155, 0.535), (0.062, 0.062, 0.06)), bone="tail")
    for s, tag, y in ((1, "R", 0.012), (-1, "L", -0.03)):
        P = lambda *q: [(x * s, yy + y, z) for x, yy, z in q]
        A("haunch" + tag, ell(P((0.088, 0.008, 0.395))[0], (0.078, 0.1, 0.125), rot=(-12, 0, 0)), bone="leg" + tag)
        A("knee" + tag, tube(P((0.09, -0.015, 0.36), (0.094, -0.04, 0.27), (0.09, -0.03, 0.21)), [0.074, 0.058, 0.044]), bone="leg" + tag)
        A("shin" + tag, tube(P((0.09, -0.025, 0.225), (0.083, 0.012, 0.15), (0.075, 0.01, 0.09), (0.07, -0.028, 0.034), (0.068, -0.055, 0.018)), [0.042, 0.034, 0.031, 0.026, 0.017]), CREAM, "leg" + tag)
        for i, (d, L, w) in enumerate((((0.32, 0.8, 0.75), 0.105, 0.026), ((0.6, 0.85, 0.15), 0.085, 0.022))):
            d = unit(d[0] * s, d[1], d[2]); p = np.array(P((0.09, 0.0, 0.212 - 0.02 * i))[0]); A(f"spur{tag}{i}", tube([p, p + d * L * 0.6, p + d * L], [w, w * 1.05, w * 0.5]), CREAM, "leg" + tag)
    edge = lambda P: 0.236 + 0.007 * np.sin(P[:, 0] * 160) + 0.35 * np.clip(P[:, 1] - 0.02, 0, 0.05)
    b.paint(lambda P: inside(P[:, 2] - edge(P), 0.003), CREAM, on=["knee", "haunch", "shin"])
    b.paint(lambda P: 1 - inside(P[:, 2] - edge(P), 0.003), BROWN, on=["knee", "haunch", "shin"])


def add_head(b):
    A = lambda n, s, c=BROWN, **kw: b.add(n, s, c, "head", **kw)
    A("skull", ell(HC, (0.132, 0.125, 0.118)))
    A("cheek", ell(HC + (0.052, -0.042, -0.042), (0.075, 0.08, 0.066)), mirror=True)
    A("muzzle", ell(HC + (0, -0.098, -0.045), (0.05, 0.043, 0.038)))
    A("nose", ell(HC + (0, -0.143, -0.034), (0.0125, 0.008, 0.0085), sub=3), PINK, fuse=False)
    for s, tag in ((1, "R"), (-1, "L")):
        # the ear: up off the crown, over, and down before the wool to a point
        L = [(0.042, 0.0, 0.92), (0.05, 0.004, 1.04), (0.066, 0.008, 1.15), (0.108, 0.01, 1.205), (0.17, 0.0, 1.15), (0.232, -0.022, 1.02), (0.285, -0.045, 0.89), (0.33, -0.062, 0.745)]
        P = np.array([(x * s, y, z) for x, y, z in L]); q = spline(P, n=34); t = np.linspace(0, 1, 34); R = np.interp(t, [0, 0.14, 0.28, 0.4, 0.55, 0.7, 0.86, 1], [0.05, 0.05, 0.052, 0.054, 0.07, 0.083, 0.066, 0.004])
        n = np.array([unit(0.12 * s, -0.92, 0.35)] * 34); V, F = outward(blade(q, R, (0.14 * s, -0.94, 0.3), 0.52)); j = ((V[:, None] - q[None]) ** 2).sum(2).argmin(1)
        b.add("ear" + tag, (V, F), None, "ear" + tag, tint=ramp(t[j], [(0, BROWN), (0.35, BROWNLT), (0.7, BROWN), (1, BROWNDK)]), fuse=False, surface="fur")
        V, F = ell((0, 0, 0), (0.027, 0.0125, 0.1), sub=4); V[:, 0] += 0.012 * s * (V[:, 2] / 0.1) ** 2; A("inner" + tag, (V + (0.056 * s, -0.021, 1.075), F), PINK, fuse=False, surface="skin")
        A("earroot" + tag, ell((0.044 * s, -0.004, 0.935), (0.05, 0.045, 0.05)))
        # the brows: long feathers of cream
        d = unit(0.7, -0.12, 0.72) if s > 0 else unit(-0.4, -0.16, 0.9); p = HC + np.array([0.042 * s, -0.112, 0.052]); L = 0.38
        A("brow" + tag, blade([p - d * 0.02, p + d * L * 0.2, p + d * L * 0.5, p + d * L * 0.8, p + d * L], [0.018, 0.04, 0.045, 0.03, 0.003], (0.3 * s, -0.9, 0.3), 0.62), CREAM, fuse=False, surface="fur")
        if s > 0:
            A("browlet", blade([p + d * 0.06 + (0.02, 0.012, -0.015), p + d * 0.12 + (0.05, 0.014, -0.03), p + d * 0.17 + (0.085, 0.014, -0.036)], [0.018, 0.022, 0.003], (0.3, -0.9, 0.3), 0.7), CREAM, fuse=False, surface="fur")


def add_mouth(b):
    tree = b.skin(0.0095, 3)
    for s in (1, -1):
        L = []
        for x, z in ((0.0, -0.0765), (0.02, -0.0775), (0.042, -0.073), (0.062, -0.062), (0.075, -0.044)):
            d = unit(x * s * 6, -1, 0); h = tree.ray_cast(Vector(HC + (0, -0.05, z) + d * 0.3), Vector(-d)); L.append(np.array(h[0]) + d * 0.0008)
        b.add(f"mouth{s}", outward(tube(L, [0.003, 0.0038, 0.0038, 0.0034, 0.0008], seg=6, per=4)), "#4A2420", "head", fuse=False)


def folds(C, depth=0.012):
    """Where two puffs meet: the two nearest are nearly as near."""
    C = np.array(C)
    def m(P):
        d = np.sort(np.linalg.norm(P[:, None] - C[None, :, :3], axis=2) - C[None, :, 3], axis=1); return 0.6 * inside(d[:, 1] - d[:, 0] - 0.003, depth) * inside(d[:, 1] - 0.012, 0.02)
    return m


def add_arms(b):
    """The paws together before the chest in their muff."""
    M = []
    for s, tag in ((1, "R"), (-1, "L")):
        b.add("arm" + tag, tube([(0.062 * s, -0.006, 0.655), (0.105 * s, -0.045, 0.575), (0.082 * s, -0.115, 0.565), (0.055 * s, -0.15, 0.6)], [0.036, 0.034, 0.034, 0.036]), BROWN, "arm" + tag)
        for x, y, z, r in ((0.052, -0.17, 0.605, 0.062), (0.102, -0.145, 0.6, 0.053), (0.036, -0.176, 0.565, 0.05), (0.082, -0.16, 0.562, 0.052), (0.122, -0.125, 0.572, 0.04), (0.092, -0.15, 0.638, 0.043), (0.035, -0.155, 0.64, 0.045)):
            M.append((x * s, y, z, r)); b.add(f"muff{tag}{len(M)}", ell((x * s, y, z), (r, r, r)), CREAM, "arm" + tag)
        for i, x in enumerate((0.034, 0.06, 0.086)):
            p = np.array([x * s, -0.192 + 0.25 * abs(x - 0.05), 0.65]); b.add(f"claw{tag}{i}", outward(tube([p - (0, -0.01, 0.02), p + (0, -0.012, 0.014), p + (0, -0.018, 0.04), p + (0, -0.017, 0.056)], [0.0125, 0.0125, 0.0095, 0.0015], seg=10, per=4)), BROWNDK if i == 1 else BROWN, "arm" + tag, fuse=False, surface="fur")
    b.paint(folds(M), CREAMDK, on=["muff"])


def add_wool(b):
    """The falls of the ears: a cone of wool that ends in puffs."""
    for s, tag in ((1, "R"), (-1, "L")):
        def flat(shape, k=0.62):
            V, F = shape; V = V.copy(); V[:, 1] = 0.035 + (V[:, 1] - 0.035) * k; return V, F
        b.add("cone" + tag, flat(tube([(0.185 * s, 0.035, 1.05), (0.235 * s, 0.035, 0.9), (0.29 * s, 0.035, 0.7), (0.335 * s, 0.035, 0.5), (0.345 * s, 0.035, 0.36)], [0.04, 0.08, 0.118, 0.145, 0.14], seg=26)), CREAM, "ear" + tag)
        M = []
        for x, y, z, r in ((0.215, 0.0, 0.43, 0.068), (0.225, 0.02, 0.33, 0.074), (0.275, -0.01, 0.262, 0.076), (0.36, -0.012, 0.25, 0.08), (0.44, 0.012, 0.3, 0.076), (0.478, 0.02, 0.4, 0.07), (0.468, 0.03, 0.5, 0.058), (0.31, 0.085, 0.29, 0.078), (0.4, 0.085, 0.31, 0.078)):
            M.append((x * s, y, z, r)); b.add(f"puff{tag}{len(M)}", ell((x * s, y, z), (r, r * 0.92, r)), CREAM, "ear" + tag)
        b.paint(lambda P, m=folds(M, 0.016), s=s: m(P) * (P[:, 0] * s > 0) * 0.75, CREAMDK, on=["puff" + tag])
    b.paint(lambda P: 0.55 * inside(P[:, 2] - 0.25, 0.09), CREAMDK)
    b.paint(lambda P: 0.5 * inside(np.abs(np.abs(P[:, 0]) - 0.24 - 0.22 * (0.9 - P[:, 2])) - 0.004, 0.02) * inside(0.52 - P[:, 2], 0.06) * inside(P[:, 1] - 0.03, 0.01), CREAMDK)


EYE = [tuple(p[:2]) for p in spline(np.array([(-0.92, -0.1, 0), (-0.72, 0.62, 0), (-0.1, 0.98, 0), (0.6, 0.8, 0), (1.0, 0.25, 0), (0.92, -0.45, 0), (0.4, -0.95, 0), (-0.3, -0.92, 0), (-0.8, -0.6, 0)], float), per=4, closed=True)]


def look(u, v):
    c = np.tile(srgb("#E694AE"), (len(u), 1)); d = np.hypot((u + 0.1) / 0.74, (v + 0.02) / 0.86)
    c[d < 1] = srgb("#17101A"); c[np.hypot((u + 0.05) / 0.26, (v - 0.36) / 0.24) < 1] = 1.0
    return c


def lopunny(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    add_body(b); add_head(b); add_mouth(b)
    ob = b.build(voxel=0.0092, smooth=4, band=0.005, wband=0.028)
    p, n = HC + (0.074, -0.1, -0.004), unit(0.66, -1, 0.02)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.0275, 0.0415), EYE, look, BROWN, INK, rim=INK, rimwide=1.14, cut=(0.14, 0.4), shut=0.95, lw=0.15)
    add_arms(b); arms = b.build(voxel=0.0092, smooth=4, band=0.006, wband=0.028, name="arms"); ease(arms, {"arm": 0.45})
    add_wool(b); wool = b.build(voxel=0.0125, smooth=5, band=0.008, wband=0.03, name="wool")
    for o in (ob, wool):
        for t in "LR":
            eased(o, "ear" + t, "head", 0.45)
    k.export(out)


if __name__ == "__main__":
    lopunny(*args())
