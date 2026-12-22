# Fulguris (No. 2145 of our own, grown from Zapdos) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fulguris.py -- <the export's Fulguris.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2145-Fulguris.jpg): Zapdos turned into the storm it flies in: a broad
# raptor gone slate and near black, shaggy at the neck and breast, black points standing at its shoulders, and only the
# ends of its feathers still Zapdos's yellow, through orange, broken like lightning; a crown of storm cloud sits on its
# head, its brow the cloud's own edge, and streams away behind with fire flickering in it; blank yellow eyes, from each
# of which a bolt runs back into the cloud; a dark hooked beak out of a brown root, and Zapdos's orange feet.
# The frame, the wing, the feather, the leg, the beak and the eye are Glacirune's (glacirune.py), of the same set.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, slab, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g = sibling("glacirune")
ramp, vane, lock = g.ramp, g.vane, g.lock

SLATE, SLATE2, NAVY, NIGHT = "#4A5966", "#3A4653", "#293143", "#1B202E"
ORANGE, YELLOW, BOLT, SPARK = "#D9902A", "#FBE54A", "#FFF27A", "#FFC24E"
BEAK, CERE, LEG, CLAW, INK = "#383C4C", "#7A6450", "#DDA23C", "#3A3A42", "#12141C"
CLOUD, CLOUD2, CLOUD3 = "#8A93A0", "#626B78", "#B7BFCC"

H, HR = np.array([0, -0.1, 1.01]), np.array([0.094, 0.107, 0.088])

# a feather broken like a bolt: its two edges step in turn
JAG = ((0, 0.5, 0.5), (0.2, 0.86, 0.86), (0.46, 1, 1), (0.6, 1, 0.98), (0.615, 0.98, 0.52), (0.76, 0.92, 0.72), (0.775, 0.4, 0.7), (0.9, 0.42, 0.5), (0.91, 0.36, 0.2), (1, 0.02, 0.02))


def add_body(b):
    b.add("breast", ell((0, -0.03, 0.745), (0.136, 0.13, 0.15), rot=(-8, 0, 0)), NAVY, "body")
    b.add("trunk", ell((0, 0.03, 0.62), (0.126, 0.13, 0.16), rot=(-22, 0, 0)), NAVY, "body")
    b.add("rump", ell((0, 0.1, 0.545), (0.1, 0.095, 0.09)), NAVY, "tail")
    b.add("neck", tube([(0, -0.015, 0.8), (0, -0.035, 0.88), H + (0, 0.02, -0.01)], [0.122, 0.1, 0.088]), SLATE2, "head")
    b.add("head", ell(H, HR), SLATE, "head")
    b.add("cheek", ell(H + (0.04, -0.03, -0.032), (0.052, 0.064, 0.048)), SLATE, "head", mirror=True)
    # over the eyes the head is the cloud's already
    b.paint(lambda P: inside(H[2] + 0.004 + 0.42 * np.abs(P[:, 0]) + 0.25 * np.clip(P[:, 1] - H[1], 0, 1) - P[:, 2], 0.004), CLOUD2, on=["head"])


def add_coat(b, tree):
    # the mane: slate and ragged down to a point on the breast, navy under it
    front = lambda a, z, r, i: (NAVY, NIGHT, "#313A4D")[(i + r) % 3] if z < 0.74 or abs(a) > 75 else (SLATE2, SLATE, "#33404C")[(i + 2 * r) % 3]
    g.coat(b, tree, "thighs", [(0.5, 0.02, -75, 75, 6, 0.13, 0.082), (0.56, 0.02, -85, 85, 7, 0.14, 0.086)], lambda a, z, r, i: (NAVY, "#232A3A", "#323C50")[(i + r) % 3], "body", flick=0.1)
    g.coat(b, tree, "bib", [(0.64, 0.02, -60, 60, 6, 0.15, 0.08), (0.695, 0, -80, 80, 8, 0.15, 0.08), (0.755, 0, -85, 85, 8, 0.15, 0.08), (0.81, 0, -95, 95, 9, 0.145, 0.074)], front, "body", flick=0.17)
    g.coat(b, tree, "mane", [(0.86, -0.015, -115, 115, 9, 0.13, 0.066), (0.91, -0.03, -110, 110, 8, 0.11, 0.058)], front, "head", flick=0.2)
    g.coat(b, tree, "back", [(0.6, 0.06, 125, 235, 5, 0.16, 0.088), (0.68, 0.04, 115, 245, 6, 0.16, 0.088), (0.76, 0.0, 115, 245, 6, 0.15, 0.08)], lambda a, z, r, i: (NAVY, NIGHT, "#34405A")[(i + 2 * r) % 3], "body", flick=0.17)
    g.coat(b, tree, "nape", [(0.86, -0.02, 130, 230, 5, 0.13, 0.066), (0.92, -0.04, 130, 230, 4, 0.12, 0.06)], lambda a, z, r, i: (SLATE2, NAVY)[(i + r) % 2], "head", flick=0.24)
    # black points standing off the shoulders and round behind the neck
    for i, (x, y, z, d, L, w) in enumerate(((0.045, 0.09, 0.835, (0.35, 1, 0.75), 0.15, 0.062), (0.09, 0.065, 0.835, (0.75, 0.85, 0.85), 0.17, 0.064), (0.11, 0.035, 0.82, (0.95, 0.55, 0.75), 0.13, 0.056), (0.08, 0.09, 0.79, (0.6, 1, 0.3), 0.14, 0.06), (0.11, 0.06, 0.78, (1, 0.8, 0.35), 0.13, 0.056))):
        b.add(f"point{i}", lock((x, y, z), d, L, w, 0.03, up=(-0.3, 0.2, 1), flick=0.1), (NIGHT, "#232A3A")[i % 2], "body", fuse=False, mirror=True)


def zig(b, name, pts, n, width, colour, bone, mirror=False, thick=0.0075):
    """A bolt drawn along points in space, broad at its beginning and drawn to nothing at its end."""
    P = np.array(pts, float); m = len(P)
    w = width * np.interp(np.linspace(0, 1, m), [0, 0.15, 1], [0.35, 1, 0.12])
    shp = vane(P, w, w, n, thick)[0]
    b.add(name, shp, colour, bone, fuse=False, mirror=mirror, glow=colour)


def add_wings(b):
    w = g.Wing(b, (0.122, 0.005, 0.795), grow=1.0)
    w.arm(SLATE, radii=(0.075, 0.062, 0.05, 0.045, 0.042, 0.028))
    def long(f, u, s):
        f = f - (0.0, 0.09, -0.05, 0.05, -0.02)[w.count % 5] * np.clip(f * 2, 0, 1) * np.clip(4 - 4 * f, 0, 1)       # no two burn alike
        C = ramp(f, [(0, NIGHT), (0.46, "#232938"), (0.56, "#6A5230"), (0.65, ORANGE), (0.77, "#EDB836"), (0.87, YELLOW), (1, "#FFF48C")])
        return C * (1 - 0.2 * (u > 0.5) - 0.0 * s)[:, None]
    def mid(f, u, s):
        return ramp(f, [(0, NAVY), (0.6, "#2F384B"), (1, "#3D485C")]) * (1 - 0.22 * (u > 0.5))[:, None]
    def small(f, u, s):
        return ramp(f, [(0, SLATE2), (0.6, SLATE), (1, "#5E6E7B")]) * (1 - 0.18 * (u > 0.5))[:, None]
    w.quills(long, JAG, long=0.68, width=0.085, far=27, primaries=8, secondaries=6, thick=0.02)
    w.coverts((0.17, 0.3), 0.086, mid, 9, 0.0145, shape=g.ROUND)
    w.coverts((0.1, 0.17), 0.08, small, 8, 0.024, thick=0.022)
    # points standing off the wrist
    e, z, n = w.EX, w.EZ, w.n
    for i, (o, d, L, wd) in enumerate((((0.25, 0.195), e * 0.05 + z, 0.1, 0.05), ((0.268, 0.2), e * 0.55 + z, 0.14, 0.056), ((0.28, 0.19), e * 1.0 + z * 0.55, 0.15, 0.056), ((0.285, 0.17), e * 1.0 + z * 0.12, 0.135, 0.054), ((0.235, 0.185), -e * 0.4 + z, 0.085, 0.046), ((0.285, 0.15), e * 0.95 - z * 0.3, 0.12, 0.05))):
        b.add(f"wrist{i}", lock(w.at(*o), d, L, wd, 0.028, up=n, flick=-0.05), (SLATE, SLATE2, "#33404C")[i % 3], "wing{s}", fuse=False, mirror=True)
    for i, t in enumerate((0.22, 0.42, 0.62, 0.8)):
        for sg in (1, -1):
            q = w.at(*w.on(t)) + np.array([0, 0, 0.036]) + n * 0.044 * sg
            b.add(f"armtuft{i}{sg}", lock(q, e * -0.25 - z + n * 0.2 * sg, 0.11, 0.066, 0.024, up=n * sg), (SLATE, SLATE2)[i % 2], "wing{s}", fuse=False, mirror=True)
    # and light running down four of the long feathers, on both faces
    for i, (r, a, top, L) in enumerate((((0.27, 0.18), 8, 0.28, 0.34), ((0.29, 0.18), 18, 0.24, 0.41), ((0.3, 0.17), 25, 0.3, 0.32), ((0.13, 0.03), -1, 0.2, 0.23))):
        q = math.radians(a); d, s = np.array([math.sin(q), -math.cos(q)]), np.array([math.cos(q), math.sin(q)])
        path = [np.array(r) + d * (top + L * f) + s * x for f, x in ((0, 0.0), (0.22, 0.017), (0.3, -0.008), (0.55, 0.012), (0.63, -0.014), (1, 0.0))]
        for sg in (1, -1):
            zig(b, f"spark{i}{sg}", [w.at(*p, 0.0165 * sg + 0.004) for p in path], n, 0.0072, BOLT, "wing{s}", mirror=True)


def add_tail(b):
    """A fan of dark plumes down and back and to the right, each ending in a bolt, the longest a bolt outright."""
    face = (0.4, 0.8, 0.45)
    for i, (x, d, L, wd) in enumerate(((-0.045, (-0.25, 0.5, -1), 0.34, 0.072), (0.0, (0.08, 0.62, -1), 0.4, 0.078), (0.03, (0.4, 0.75, -1), 0.45, 0.08), (0.055, (0.75, 0.85, -0.9), 0.44, 0.076), (0.07, (1.0, 0.9, -0.62), 0.36, 0.07), (-0.06, (-0.6, 0.4, -1), 0.25, 0.066))):
        d = unit(*d); o = np.array([x, 0.135 - 0.006 * i, 0.555])
        t = np.array([q[0] for q in JAG]); s = unit(*np.cross(d, face))
        P = [o + d * L * f - np.array([0, 0, 0.06]) * L * f * f for f in t]
        shp, f, u, sd = vane(P, np.array([q[1] for q in JAG]) * wd / 2, np.array([q[2] for q in JAG]) * wd / 2, face, 0.02, tilt=6)
        C = ramp(f, [(0, NIGHT), (0.42, "#252C3B"), (0.58, "#7A6430"), (0.72, "#E0B438"), (0.85, YELLOW), (1, "#FFF48C")]) * (1 - 0.2 * (u > 0.5))[:, None]
        b.add(f"tail{i}", shp, None, "tail", tint=C, fuse=False)
        if i in (1, 2, 3):
            for sg in (1, -1):
                q = unit(*(np.array(face) - d * (np.array(face) @ d))) * 0.0125 * sg
                zig(b, f"tailspark{i}{sg}", [o + d * L * f - np.array([0, 0, 0.06]) * L * f * f + s * y + q for f, y in ((0.4, 0.0), (0.52, 0.014), (0.56, -0.008), (0.7, 0.01), (0.74, -0.01), (0.9, 0.0))], face, 0.0068, BOLT, "tail")
    # the bolt that trails furthest
    Z = [(0.03, 0.15, 0.5), (0.12, 0.23, 0.4), (0.19, 0.29, 0.31), (0.205, 0.29, 0.335), (0.285, 0.35, 0.235), (0.3, 0.355, 0.262), (0.37, 0.4, 0.176), (0.47, 0.45, 0.185)]
    t = np.linspace(0, 1, 8); w = np.array([0.02, 0.024, 0.025, 0.017, 0.022, 0.014, 0.017, 0.001])
    shp, f, u, s = vane(Z, w, w, (0.5, -0.8, 0.3), 0.018)
    b.add("tailbolt", shp, None, "tail", tint=ramp(f, [(0, NIGHT), (0.25, "#6A5A30"), (0.4, ORANGE), (0.6, YELLOW), (1, "#FFF48C")]), fuse=False)


PUFFS = [(0.0, -0.09, 0.062, 0.036), (-0.05, -0.078, 0.089, 0.04), (0.002, -0.09, 0.097, 0.044), (0.054, -0.076, 0.09, 0.042), (-0.085, -0.025, 0.09, 0.052), (0.09, -0.02, 0.092, 0.055), (-0.035, -0.04, 0.128, 0.062), (0.045, -0.035, 0.135, 0.064),
         (0.025, 0.045, 0.195, 0.088), (-0.065, 0.045, 0.15, 0.07), (0.11, 0.05, 0.142, 0.072), (0.0, 0.1, 0.1, 0.085), (0.1, 0.12, 0.078, 0.07), (-0.075, 0.1, 0.075, 0.064), (0.02, 0.115, 0.02, 0.066), (0.085, 0.055, 0.045, 0.052),
         (-0.085, 0.05, 0.04, 0.05), (0.165, 0.115, 0.1, 0.055), (0.115, 0.165, 0.03, 0.05)]
WISPS = [([(0.12, 0.1, 0.1), (0.21, 0.17, 0.115), (0.285, 0.21, 0.145), (0.345, 0.25, 0.115), (0.405, 0.285, 0.11), (0.455, 0.31, 0.16), (0.52, 0.34, 0.165)], [0.068, 0.054, 0.045, 0.028, 0.0185, 0.014, 0.003]),
         ([(0.1, 0.13, 0.04), (0.175, 0.19, 0.03), (0.235, 0.225, 0.045), (0.29, 0.255, 0.02), (0.335, 0.28, 0.055)], [0.052, 0.038, 0.025, 0.0165, 0.003]),
         ([(0.05, 0.13, -0.005), (0.105, 0.185, -0.04), (0.165, 0.22, -0.035), (0.215, 0.25, -0.065), (0.265, 0.27, -0.04)], [0.045, 0.032, 0.022, 0.015, 0.003])]


def add_cloud(b):
    """The crown: a dome of puffs whose front edge is the brow, streaming away behind in three wisps; its own fused mesh."""
    rs = np.random.RandomState(2145)
    for i, (x, y, z, r) in enumerate(PUFFS):
        b.add(f"puff{i}", ell(H + (x, y, z), (r, r, r * 0.95), sub=3), CLOUD, "head", surface="skin")
    for i, (P, R) in enumerate(WISPS):
        P = [H + np.array(p) for p in P]
        b.add(f"wisp{i}", tube(P, R, seg=14, per=6), CLOUD, "head", surface="skin")
        L = spline(P, n=7); Q = np.interp(np.linspace(0, 1, 7), np.linspace(0, 1, len(R)), R)
        for j in (1, 2, 3):
            b.add(f"swell{i}{j}", ell(L[j] + np.array([0, 0, 0.55 * Q[j] * (-1) ** (j + i)]), (Q[j] * 0.95,) * 3, sub=3), CLOUD, "head", surface="skin")
    # light on the tops of the puffs, storm in their folds
    c = H + (0.03, 0.03, 0.09)
    def lit(P):
        best = np.full(len(P), -1.0); near = np.full(len(P), 9.0)
        for x, y, z, r in PUFFS:
            q = P - (H + (x, y, z)); d = np.linalg.norm(q, axis=1)
            m = np.abs(d - r) < near
            near = np.where(m, np.abs(d - r), near); best = np.where(m, q[:, 2] / r, best)
        return best
    b.paint(lambda P: 0.85 * smoothstep(0.35, -0.35, lit(P)) + 0.0 * P[:, 0], CLOUD2)
    b.paint(lambda P: 0.75 * smoothstep(0.55, 0.95, lit(P)), CLOUD3)
    b.build(voxel=0.0088, smooth=2, name="cloud", band=0.006, wband=0.05)
    P, F, _ = b.k.surfaces["cloud"]; tree = BVHTree.FromPolygons(b.back(P).tolist(), F)
    skin = BVHTree.FromPolygons(b.back(b.k.surfaces[b.k.name][0]).tolist(), b.k.surfaces[b.k.name][1])
    def onto(p, o, lift=0.0055):
        """A place seen from o's way on whichever of cloud or head stands nearer."""
        o = unit(*o); hits = [h for h in (q.ray_cast(Vector(np.array(p) + o * 0.4), Vector(-o)) for q in (tree, skin)) if h[0] is not None]
        if not hits:
            return None
        return np.array(min(hits, key=lambda h: h[3])[0]) + o * lift
    def streak(name, pts, o, width, colour, s=1):
        L = [onto(H + np.array(p) * (s, 1, 1), np.array(o) * (s, 1, 1)) for p in pts]
        L = [p for p in L if p is not None]
        if len(L) > 2:
            zig(b, name, L, np.array(o) * (s, 1, 1), width, colour, "head", thick=0.009)
    # the bolt that runs from each eye back into the cloud, its fork, and flickers all over the crown
    for s in (1, -1):
        streak(f"eyebolt{s}", [(0.09, -0.05, 0.034), (0.09, -0.03, 0.026), (0.09, -0.012, 0.048), (0.09, 0.006, 0.042), (0.09, 0.03, 0.072), (0.09, 0.046, 0.066), (0.09, 0.075, 0.1), (0.09, 0.088, 0.096), (0.09, 0.11, 0.128)], (1, -0.25, 0.12), 0.0088, BOLT, s)
        streak(f"fork{s}", [(0.1, 0.046, 0.066), (0.1, 0.066, 0.058), (0.1, 0.082, 0.07), (0.1, 0.11, 0.062)], (1, -0.1, 0.05), 0.0062, SPARK, s)
        streak(f"flick{s}", [(0.07, -0.05, 0.16), (0.06, -0.05, 0.145), (0.072, -0.05, 0.138), (0.06, -0.05, 0.118)], (0.55, -1, 0.35), 0.0062, SPARK, s)
    for i, (P, o) in enumerate((([(0.1, 0, 0.21), (0.125, 0, 0.196), (0.112, 0, 0.18), (0.14, 0, 0.165)], (0.4, -1, 0.3)), ([(-0.02, 0, 0.2), (0.0, 0, 0.186), (-0.012, 0, 0.176), (0.012, 0, 0.158)], (0.2, 1, 0.3)), ([(-0.08, 0, 0.12), (-0.055, 0, 0.108), (-0.068, 0, 0.095), (-0.04, 0, 0.08)], (-0.2, 1, 0.1)),
                                ([(0.05, 0, 0.1), (0.075, 0, 0.09), (0.062, 0, 0.076), (0.09, 0, 0.062)], (0.1, 1, 0.1)), ([(0.2, 0, 0.13), (0.23, 0, 0.12), (0.22, 0, 0.108), (0.255, 0, 0.112)], (0.5, -1, 0.1)), ([(0.29, 0, 0.13), (0.315, 0, 0.14), (0.31, 0, 0.122), (0.34, 0, 0.12)], (0.5, -1, 0.1)),
                                ([(0.19, 0, 0.035), (0.21, 0, 0.022), (0.205, 0, 0.04), (0.235, 0, 0.034)], (0.5, -1, 0.1)))):
        streak(f"flicker{i}", P, o, 0.0062, SPARK)
    b.build(name="cloudlight")


def look(u, v):
    r = np.hypot((u + 0.05) / 0.95, (v + 0.1) / 0.85)
    return ramp(np.clip(r, 0, 1), [(0, "#FFFFE0"), (0.45, "#FFFA8C"), (1, "#F5E02C")])


def fulguris(src, out):
    k = Kit(src, coat="fur")
    b = g.Bird(k, 0.78, (0, 0.0, 0.006))
    add_body(b)
    g.legs(b, (NAVY, "#232A3A", "#323C50"), LEG, CLAW, hip=(0.078, 0.045, 0.515), knee=(0.088, 0.098, 0.345), foot=(0.105, 0.025, 0.232), r=0.029, toes=0.098, thigh=0.086)
    add_coat(b, b.skin(0.0085))
    add_wings(b)
    g.beak(b, H + (0, -0.004, -0.004), lambda t: ramp(t, [(0, CERE), (0.3, "#6E5C4E"), (0.38, BEAK), (0.7, "#4C5068"), (1, "#20222E")]), "#3C342F", size=1.14)
    g.brow(b, H, HR, CLOUD2, tip=0.0)
    add_tail(b)
    b.build(band=0.008, wband=0.05)
    add_cloud(b)
    g.eyes(b, H, HR, look, SLATE, INK, line="#11151E", de=(0.64, -0.75, 0.12), half=(0.041, 0.031), glow="#FFF45C")
    k.export(out)


if __name__ == "__main__":
    fulguris(*args())
