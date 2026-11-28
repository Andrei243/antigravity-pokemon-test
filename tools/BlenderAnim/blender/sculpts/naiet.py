# Naiet (Carpathia No. 10195) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/naiet.py -- <the export's Naiet.glb> <out.glb>
# Written to be grown from: nailar.py imports its helpers and palette (sibling("naiet")): the hollow reed with its
# nodes and its dark bore, the leaf band, the leaf, the reed spirit's eye, the board check.
#
# The design, from the project's picture (docs/art/reference/gemini/carpathia/10195-Naiet.jpg): a bundle of some
# eleven hollow reeds of different lengths, the tallest at the back in the middle, the front row shorter; each reed a
# pale golden, tan or green-gold tube with joints and an open top; a band of green leaf wrapped round the bundle's
# middle, a leaf's edge running across it on the slant and its ends tied off in two leaves on one side (+X); a small
# face on the band (two dark round eyes, peach blush, a little round whistling mouth); the reeds go on under the band
# to a ragged bottom; two little leaf feet under it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, slab, lathe, ring_band, srgb, inside, unit, eye_look, args

# The picture's colours, sampled
REEDS = ["#D8AA6C", "#C9BC6E", "#CE994D", "#D3B565", "#DDC891", "#CFAA51", "#D9C185", "#C2B866"]
NODE, BORE, CORE = "#8E8A3E", "#6E5A2C", "#7C6A36"
LEAF, LEAFDARK, VEIN, STEM = "#76AA3A", "#4F8A2C", "#5E9530", "#6D9A34"
INK, GLINT, BLUSH, MOUTH = "#3C2116", "#FFFFFF", "#E7A877", "#3C2116"


# --- the line's helpers ----------------------------------------------------------------------------------------------
def hit(shape, o, d):
    """Where a ray from o along d first meets a part's own mesh: a place on a part before the body is fused."""
    V, F = shape
    h = BVHTree.FromPolygons(V.tolist(), F).ray_cast(Vector(o), Vector(unit(*d)))
    return np.array(h[0])


def drum(n=4):
    """A deform of the unit sphere into a rounded drum: a superellipse of revolution (n 2 round, more a cylinder)."""
    def f(V):
        rxy = np.hypot(V[:, 0], V[:, 1])
        return V / ((rxy ** n + np.abs(V[:, 2]) ** n) ** (1 / n))[:, None]
    return f


def reed(k, name, foot, top, r, color, bone, nodes=(0.33, 0.66), bore=0.7, mirror=False):
    """A hollow reed: a loose tube turned from foot to top with ridges at its joints, open at the top over a dark
    floor, a darker ring at each joint."""
    foot, top = np.array(foot, float), np.array(top, float)
    d = top - foot
    L = float(np.linalg.norm(d)); d /= L
    ri = r * bore
    depth = min(0.6 * L, max(r * 1.6, 0.02))
    prof = [(0.0, 0.0), (r * 0.92, 0.0), (r, r * 0.3)]
    for t in nodes:
        z = t * L
        prof += [(r, z - r * 0.32), (r * 1.08, z - r * 0.1), (r * 1.08, z + r * 0.1), (r, z + r * 0.32)]
    prof += [(r, L - r * 0.12), (r * 0.94, L), (ri, L), (ri, L - depth), (0.0, L - depth)]
    k.add(name, lathe(foot, d, prof, seg=28), color, bone, fuse=False, surface="leaf", mirror=mirror)
    k.add(name + "floor", lathe(foot, d, [(0.0, L - depth * 0.55), (ri * 1.01, L - depth * 0.55),
                                          (ri * 1.01, L - depth * 0.55 + r * 0.12), (0.0, L - depth * 0.55 + r * 0.12)],
                                seg=24), BORE, bone, fuse=False, surface="leaf", mirror=mirror)
    for i, t in enumerate(nodes):
        k.add(f"{name}node{i}", ring_band(foot + d * t * L, d, r * 1.085, r * 0.16, thick=r * 0.08, nu=37), NODE, bone,
              fuse=False, surface="leaf", mirror=mirror)


def leaf_outline(L, W, n=9, tip=1.0):
    """A leaf's outline along a from its stalk (0) to its tip (L), W at its widest: (a, b) pairs."""
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((L * t, W * math.sin(math.pi * t) ** 0.8 * (1 - 0.25 * t)))
    for i in range(n - 1, 0, -1):
        t = i / n
        pts.append((L * t, -W * math.sin(math.pi * t) ** 0.8 * (1 - 0.25 * t)))
    return pts


def leaf_plate(k, name, base, d, across, L, W, thick, color, bone, mirror=False):
    """A flat leaf with hard edges from base along d, its face square to across x d, with a darker midrib."""
    d = unit(*d)
    k.add(name, slab(leaf_outline(L, W), base, d, across, thick), color, bone, fuse=False, surface="leaf",
          mirror=mirror)
    n = np.cross(d, unit(*across))
    for sgn in (1, -1):
        k.add(f"{name}rib{'ab'[sgn < 0]}", slab([(L * 0.08, -W * 0.08), (L * 0.85, -W * 0.03), (L * 0.85, W * 0.03),
                                                 (L * 0.08, W * 0.08)], np.array(base) + n * sgn * thick * 0.55, d,
                                                across, thick * 0.3), LEAFDARK, bone, fuse=False, surface="leaf",
              mirror=mirror)


def reed_eye(ink=INK, glint=GLINT):
    """A round dark eye with one big glint up and out and a small one down and in (u outward, v up)."""
    K, G = srgb(ink), srgb(glint)
    def look(u, v):
        c = np.tile(K, (len(u), 1))
        c[((u - 0.25) / 0.34) ** 2 + ((v - 0.32) / 0.34) ** 2 < 1] = G
        c[((u + 0.3) / 0.14) ** 2 + ((v + 0.34) / 0.14) ** 2 < 1] = G
        return c
    return look


def board(ob):
    """The game's board: a square of 1.3 x max(height, 0.85 x max(width, length)); four corners show 0.853 w + 0.522 l,
    and the true span is the width seen along the camera's right, turned 31.5 degrees."""
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    s = 0.853 * w + 0.522 * l
    span = max(np.ptp(V @ np.array([0.853, 0.522, 0])), np.ptp(V @ np.array([0.853, -0.522, 0])))
    print(f"BOARD: height {h:.3f} width {w:.3f} length {l:.3f}; corners {s:.3f} of square {sq:.3f} = {s / sq:.2f};"
          f" true span {span:.3f} = {span / sq:.2f}")


# --- Naiet -----------------------------------------------------------------------------------------------------------
BAND = np.array([0.0, -0.004, 0.29])        # the band's middle (the body's bone at 0, 0, 0.3)
BANDR = np.array([0.176, 0.156, 0.098])
FACE = unit(0.26, -1, 0.02)                 # the face looks this way, turned a little toward +X
# The reeds: (x, y, top, radius, colour); the bottoms ragged about z 0.05
REEDSET = [(-0.011, 0.05, 0.676, 0.036, 1), (-0.088, 0.04, 0.605, 0.033, 0), (0.06, 0.045, 0.617, 0.032, 2),
           (-0.128, -0.002, 0.538, 0.03, 4), (0.112, 0.0, 0.555, 0.031, 3), (-0.03, -0.062, 0.52, 0.031, 5),
           (0.026, -0.085, 0.47, 0.027, 6), (0.075, -0.058, 0.528, 0.029, 7), (-0.082, -0.06, 0.505, 0.028, 2),
           (0.03, 0.098, 0.58, 0.029, 4), (-0.06, 0.095, 0.56, 0.028, 3), (0.105, 0.072, 0.5, 0.027, 0)]


def naiet(src, out):
    k = Kit(src, coat="leaf")

    # The reeds, from a ragged bottom to tops of stepped heights; a dark core of pith among them under the band
    for i, (x, y, top, r, c) in enumerate(REEDSET):
        bottom = 0.05 + 0.012 * ((i * 5) % 3)
        reed(k, f"reed{i}", (x, y, bottom), (x * 1.04, y * 1.04, top), r, REEDS[c], "body",
             nodes=(0.24, 0.62) if i % 2 else (0.3, 0.7))
    k.add("core", ell((0, 0.01, 0.25), (0.11, 0.09, 0.19), deform=drum(3)), CORE, "body")

    # The band of leaf round the middle: the one fused part that carries the face
    BANDSHAPE = ell(BAND, BANDR, deform=drum(5))
    k.add("band", BANDSHAPE, LEAF, "body")
    # The leaf's edge running across the band on the slant, behind the face, and its overlap darker
    def edge(P):
        a = np.arctan2(P[:, 0] - BAND[0], -(P[:, 1] - BAND[1]))          # 0 at the front, + toward +X
        line = (P[:, 2] - BAND[2]) - 0.04 * np.sin(a - 0.6) - 0.03
        return inside(np.abs(line) - 0.0035, 0.0015) * inside(np.abs(P[:, 2] - BAND[2]) - BANDR[2] * 0.95) \
            * ((a > 0.55) | (a < -1.1))
    k.paint(edge, LEAFDARK, on=["band"])
    def veins(P):
        a = np.arctan2(P[:, 0] - BAND[0], -(P[:, 1] - BAND[1]))
        z = P[:, 2] - BAND[2]
        acc = np.zeros(len(P))
        for a0, z0 in ((-1.6, 0.03), (2.4, -0.02), (1.6, 0.03), (-2.6, -0.025)):
            line = z - z0 - 0.35 * (a - a0) * 0.12
            acc = np.maximum(acc, inside(np.abs(line) - 0.0022, 0.0012) * inside(np.abs(a - a0) - 0.45))
        return acc * inside(np.abs(z) - BANDR[2] * 0.85)
    k.paint(veins, VEIN, on=["band"])

    # The ends tied off on the +X side: a knot and two leaves, one up and out, one down and out
    KNOT = BAND + np.array([BANDR[0] + 0.004, 0.012, 0.02])
    k.add("knot", ell(KNOT, (0.024, 0.022, 0.022)), LEAF, "body")
    leaf_plate(k, "tieup", KNOT + (0.012, 0, 0.004), (0.75, -0.25, 0.62), (0, 0, 1), 0.085, 0.03, 0.012, LEAF, "body")
    leaf_plate(k, "tiedown", KNOT + (0.012, 0.004, -0.006), (0.8, 0.15, -0.55), (0, 0, 1), 0.072, 0.026, 0.012,
               LEAF, "body")

    # Two little leaf feet under the bundle, pointing forward and a little out
    for s, nm in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add("stem" + nm, tube([np.array(p) * m for p in [(0.052, 0.0, 0.085), (0.056, -0.008, 0.03)]],
                                [0.022, 0.02]), STEM, "leg" + nm)
        k.add("foot" + nm, ell(np.array((0.06, -0.035, 0.022)) * m, (0.03, 0.05, 0.02), rot=(0, 0, 12 * s)),
              LEAF, "leg" + nm)
    # A midrib down each foot's top
    k.paint(lambda P: inside(np.abs(np.abs(P[:, 0]) - 0.06 + 0.21 * (P[:, 1] + 0.035)) - 0.0025, 0.0012)
            * (P[:, 2] > 0.03) * (P[:, 1] < -0.01), LEAFDARK, on=["foot"])

    # The face: peach blush (in every state), a little round whistling mouth, then the eyes
    for s in (1, -1):
        d = unit(FACE[0] + 0.6 * s, FACE[1], -0.12)
        C = hit(BANDSHAPE, BAND + d * 0.4 + (0, 0, -0.0), -d)
        k.decal(C, d, (0.018, 0.011), BLUSH, eps=0.003, rings=8, segs=40)
    dm = unit(FACE[0], FACE[1], -0.2)
    MC = hit(BANDSHAPE, BAND + dm * 0.4, -dm)
    def mouth(u, v):
        c = np.tile(srgb(LEAF), (len(u), 1))
        r = np.hypot(u, v)
        c[r > 0.45] = srgb(MOUTH)
        c[r <= 0.45] = srgb("#2A150E")
        return c
    k.decal(MC, dm, (0.0085, 0.01), mouth, eps=0.003, rings=8, segs=40)

    k.build(voxel=0.0055, band=0.005, wband=0.04)
    board(k.ob)

    look = reed_eye()
    eyes = []
    for s in (1, -1):
        d = unit(FACE[0] + 0.36 * s, FACE[1], 0.05)
        eyes.append((s, hit(BANDSHAPE, BAND + d * 0.4 + (0, 0, 0.005), -d), d))
    def lay(state):
        for s, C, d in eyes:
            f = eye_look(state, look, srgb(LEAF), srgb(INK), line=0.2)
            fn = (lambda u, v, f=f: f(u, v)) if s > 0 else (lambda u, v, f=f: f(-u, v))
            k.decal(C, d, (0.019, 0.021), fn, eps=0.0035, rings=20, segs=56)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    naiet(*args())
