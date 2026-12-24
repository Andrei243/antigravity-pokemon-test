# Smeargle-Carpathia (plan 46 · Nos. 251, 11235), the monastery painter, built by Smeargle's own script (sculptkit.py):
#   blender --background --factory-startup --python sculpts/smearglecarpathia.py -- <the export's Smeargle-Carpathia.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/11235-Carpathian-Smeargle.jpg) and its brief (CP-dex-5-forms.md,
# "251. Carpathian Smeargle: the monastery painter"): Smeargle's own upright dog-like body, beret, long tail and pose,
# cream; its browns (ears, eye rings, collar, arm stripes, ankle bands) ochre; the brush's paint a deep blue; a painter's
# smock as the picture draws it, a pale linen shirt whose collar, cuffs and hem band are the ochre, with a fresco on the
# chest and the back (a large blue cloud and two gold stars each, as they read at the game's size); a small golden
# ring of a painted halo hovering nearly level just over the beret's point. The base's functions are called one by one
# with its colour globals set (no paw print: the fresco is there).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, lathe, ring_band, srgb, inside, unit, args, sibling

CREAM, CAP = "#F0E3C6", "#EADCBE"
OCHRE, OCHRE_DEEP = "#D8963A", "#B87428"
BLUE, GOLD = "#1F3C9C", "#DB9E1E"
SHIRT = "#FBF4E4"

m = sibling("smeargle_first")
m.CREAM, m.CAP, m.BROWN, m.GREEN = CREAM, CAP, OCHRE, BLUE
m.CB, m.CC = srgb(OCHRE), srgb(CREAM)


def add_smock(k):
    """
    The smock: a linen shirt a shade paler than the coat over the trunk, the ochre its collar (the base's band), its
    hem band and its sleeves' cuffs, as the picture has it.
    """
    def shirt(P):
        z = P[:, 2]
        return inside(0.222 - z, 0.003) * inside(z - 0.43, 0.003)
    def hem(P):
        z = P[:, 2]
        return inside(0.222 - z, 0.003) * inside(z - 0.262, 0.003)
    def hemline(P):
        z = P[:, 2]
        return inside(0.222 - z, 0.003) * inside(z - 0.231, 0.003)
    k.paint(shirt, SHIRT, on=["body", "thigh"])
    k.paint(hem, OCHRE, on=["body", "thigh"])
    k.paint(hemline, OCHRE_DEEP, on=["body", "thigh"])
    # short sleeves: the shirt over the upper arm to an ochre cuff
    for s, side, elbow in ((1, "R", (0.14, -0.03, 0.37)), (-1, "L", (-0.12, -0.03, 0.355))):
        sh, el = np.array([0.072 * s, 0.0, 0.41]), np.array(elbow)
        k.paint(lambda P, sh=sh: inside(np.linalg.norm(P - sh, axis=1) - 0.04, 0.003), SHIRT, on=["arm" + side])
        d = unit(*(el - sh))
        k.add("cuff" + side, ring_band(sh + (el - sh) * 0.5, d, 0.033, 0.02, thick=0.009), OCHRE, "arm" + side,
              fuse=False, surface="cloth")


def star_outline(points=5, inner=0.45):
    def r(th):
        a = (th - math.pi / 2) % (2 * math.pi / points) / (2 * math.pi / points)
        t = abs(a - 0.5) * 2                     # 1 at a point, 0 between two
        return inner + (1 - inner) * t ** 1.6
    return r


def add_fresco(k):
    """The fresco on the shirt, large enough for the game: a blue cloud and two gold stars on the back and the chest."""
    CBL, CO = srgb(BLUE), srgb(SHIRT)

    def cloud(u, v):
        c = np.tile(CO, (len(u), 1))
        lobes = ((np.hypot(u + 0.45, v + 0.15) < 0.42) | (np.hypot(u - 0.05, v - 0.2) < 0.55)
                 | (np.hypot(u - 0.5, v + 0.1) < 0.42) | ((np.abs(u) < 0.85) & (v > -0.55) & (v < -0.1)))
        c[lobes] = CBL
        return c
    for side, (x, z), half in ((1, (0.0, 0.335), (0.062, 0.04)), (-1, (-0.012, 0.322), (0.06, 0.038))):
        p, n = on_back(x, z, side)
        k.decal(p, n, half, cloud, eps=0.003, rings=18, segs=64)
    for side, (x, z), rr in ((1, (-0.042, 0.398), 0.026), (1, (0.044, 0.395), 0.025),
                             (-1, (0.038, 0.39), 0.026), (-1, (-0.04, 0.392), 0.024)):
        p, n = on_back(x, z, side)
        k.decal(p, n, (rr, rr), GOLD, eps=0.004, outline=star_outline(), rings=10, segs=80)


def on_back(x, z, side=1):
    """The point of the trunk's back (Smeargle's pear-shaped body) with that x and z, and its normal there."""
    c, r = np.array([0, 0.005, 0.31]), np.array([0.088, 0.078, 0.115])
    zn = (z - c[2]) / r[2]
    s = 1 - 0.14 * max(zn, 0) + 0.08 * max(-zn, 0)
    rx, ry = r[0] * s, r[1] * s
    q = max(0.0, 1 - zn * zn - (x / rx) ** 2)
    p = np.array([x, c[1] + side * ry * math.sqrt(q), z])
    n = np.array([x / rx ** 2, (p[1] - c[1]) / ry ** 2, zn / r[2]])
    return p, n / np.linalg.norm(n)


def add_halo(k):
    """
    A small thin golden ring hovering nearly level just over the beret's point, tipped 25 degrees toward the front
    three-quarter camera (+X, -Y) so its opening shows as an ellipse; it raises the height by under 5 per cent.
    """
    c = np.array([0.0, 0.05, 0.785])
    t = math.radians(25)
    d = unit(0.52 * math.sin(t), -0.85 * math.sin(t), math.cos(t))
    k.add("halo", lathe(c, d, [(0.053, -0.005), (0.068, -0.005), (0.068, 0.005), (0.053, 0.005), (0.053, -0.005)],
                        seg=64),
          GOLD, "head", fuse=False, glow=GOLD, surface="metal")


if __name__ == "__main__":
    src, out = args()
    k = Kit(src, coat="fur")
    m.add_body(k)
    m.add_legs(k)
    m.add_arms(k)
    m.add_head(k)
    m.add_tail(k)
    m.add_cap(k)
    m.add_face(k)
    add_smock(k)
    add_fresco(k)
    add_halo(k)
    k.build(voxel=0.0055, band=0.005)
    k.eye_states(lambda s: m.lay_eyes(k, s))
    k.export(out)
