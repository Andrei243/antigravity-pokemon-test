# Porumbor sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/porumbor.py -- <the export's Porumbor.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10216-Porumbor.jpg) and brief (CP-dex-4b-towns-more.md,
# "216. Porumbor: a boulevard pigeon"): Porumbel grown into a big proud pigeon, built by porumbel.py's own functions on
# its frame times 2.05 (the skeleton's own factor): the body larger and heavier, the head a little smaller against it;
# the iridescent ruff spreads down over a puffed chest like a general's coat, green with violet scalloped rows and a
# violet fringe, hung with three medals (a gold leaf, a gold disc, a violet ribbon with a gold bar); gold epaulettes
# of fanned feathers on both shoulders; thick white brows slanting down over the same orange eyes (a stern look);
# a grey curl of a crest at the back of the crown, leaning to +X; slate wings with the two dark bars, longer; a long
# dark tail swept to +X; the same pink feet. The picture stands it on nothing (the brief's statue's head is scenery
# and is dropped); it stands level on its feet, its chin a little up.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, srgb, inside, unit, tri, args, sibling

p = sibling("porumbel")
g = p.g
K = 2.05
GOLD, GOLD_DK, WHITEB, SLATE, TAILC = "#E2B640", "#A8822A", "#EEF0F4", "#8C94A8", "#5A6174"


def edit(F):
    c, r, rot = F.BODY
    F.BODY = (c + np.array([0, 0.01, 0]) * K, r * np.array([1.08, 1.14, 1.06]), rot)
    F.BREAST = (F.BREAST[0] + np.array([0, -0.008, 0.008]) * K, F.BREAST[1] * np.array([1.04, 1.12, 1.04]))
    pts, radii, f = F.WING
    F.WING = ([pts[0], pts[1], pts[2] + np.array([0, 0.01, -0.005]) * K, np.array([0.056, 0.205, 0.09]) * K],
              radii, f)
    F.BARS = [(0.04 * K, 0.062 * K), (0.095 * K, 0.118 * K)]
    F.RUFF = (0.205 * K, 0.112 * K, 0.258 * K, 0.244 * K)
    F.EYE = (0.019 * K, 0.019 * K)
    F.RUFFW = 0.1 * K
    F.CHEST = (np.array([0, -0.098, 0.178]) * K, np.array([0.084, 0.064, 0.075]) * K)


def chest_surface(F, x, z):
    """A point on the puffed breast's front, and its outward normal."""
    c, r = F.CHEST
    q = 1 - (x / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2
    y = c[1] - r[1] * math.sqrt(max(q, 0.02))
    P = np.array([x, y, z])
    n = (P - c) / np.array(r) ** 2
    return P, n / np.linalg.norm(n)


def extra(k, F):
    k.add("chest", ell(*F.CHEST), p.GREY, "body")
    # the coat's scalloped rows: violet edges of feathers across the green chest
    for j, row in enumerate((0.212, 0.184, 0.156)):
        zr = row * K
        ph = 0.5 * math.pi * j
        k.paint(lambda P, zr=zr, ph=ph: inside(np.abs(P[:, 2] - zr + 0.013 * K * np.abs(np.cos(
                    P[:, 0] * math.pi / (0.036 * K) + ph + 0.4 * np.sin(P[:, 0] * 41 / K)))) - 0.0045 * K, 0.002)
                * inside(P[:, 1] + 0.04 * K, 0.004)
                * (P[:, 2] > p.ruff_lower(F, P) + 0.012 * K),
                p.VIOLET)
    # three medals hung on the chest
    for x, z, kind in ((-0.042, 0.168, "disc"), (0.0, 0.14, "leaf"), (0.042, 0.162, "bar")):
        P, n = chest_surface(F, x * K, z * K)
        up = np.array([0, 0, 1.0]); up = up - n * (up @ n); up /= np.linalg.norm(up)
        ex = np.cross(up, n)
        top = P + n * 0.006 * K + up * 0.022 * K
        k.add("ribbon", slab([(-0.009 * K, 0), (0.009 * K, 0), (0.009 * K, -0.022 * K), (-0.009 * K, -0.022 * K)],
                             top, ex, up, 0.006 * K), p.VIOLET, "body", fuse=False, surface="cloth")
        at = P + n * 0.008 * K - up * 0.008 * K
        if kind == "disc":
            k.add("medal", lathe(at, n, [(0, -0.003 * K), (0.014 * K, -0.003 * K), (0.015 * K, 0.0),
                                         (0.013 * K, 0.004 * K), (0, 0.005 * K)], seg=28), GOLD, "body", fuse=False,
                  surface="metal")
        elif kind == "leaf":
            k.add("medal", slab([(0, 0.006 * K), (0.012 * K, -0.004 * K), (0.008 * K, -0.016 * K), (0, -0.024 * K),
                                 (-0.008 * K, -0.016 * K), (-0.012 * K, -0.004 * K)], at, ex, up, 0.008 * K),
                  GOLD, "body", fuse=False, surface="metal")
        else:
            k.add("medal", slab([(-0.013 * K, 0.003 * K), (0.013 * K, 0.003 * K), (0.013 * K, -0.005 * K),
                                 (-0.013 * K, -0.005 * K)], at, ex, up, 0.008 * K), GOLD, "body", fuse=False,
                  surface="metal")
    # gold epaulettes: a boss and a fan of short gold feathers on each shoulder
    for s, side in ((1, "R"), (-1, "L")):
        sh = np.array([s * 0.088, -0.022, 0.212]) * K
        n = unit(s * 0.75, -0.25, 0.6)
        k.add(f"epaulette{side}", lathe(sh, n, [(0, -0.004 * K), (0.02 * K, -0.004 * K), (0.022 * K, 0.002 * K),
                                                 (0.014 * K, 0.008 * K), (0, 0.009 * K)], seg=28), GOLD,
              f"wing{side}", fuse=False, surface="metal")
        for j in range(5):
            a = math.radians(-70 + 35 * j)
            d = unit(s * (0.8 + 0.2 * math.cos(a)), -0.55 * math.sin(a), -0.35 + 0.15 * math.cos(a))
            base = sh + d * 0.01 * K
            k.add(f"fringe{side}", g.spike(base, base + d * 0.034 * K, 0.017 * K, 0.008 * K), GOLD_DK if j % 2 else GOLD,
                  f"wing{side}", fuse=False, surface="metal")
    # the white brows, slanting down toward the bill
    E = p.eye_centre(F)
    for s in (1, -1):
        e = E * np.array([s, 1, 1])
        outer = e + np.array([s * 0.004, 0.022, 0.026]) * K
        inner = e + np.array([-s * 0.012, -0.012, 0.014]) * K
        k.add("brow", g.spike(outer, inner, 0.02 * K, 0.011 * K, side=(0, 0, 1), at=0.45), WHITEB, "head",
              fuse=False, surface="fur")
    # the curl of a crest at the back of the crown, leaning to +X
    H, HR = F.H, F.HR
    b = H + np.array([0.0, 0.45 * HR[1], 0.86 * HR[2]])
    lean = 0.35
    pts = [b, b + np.array([0.004, 0.014, 0.02]) * K, b + np.array([0.01, 0.022, 0.036]) * K,
           b + np.array([0.012, 0.012, 0.046]) * K, b + np.array([0.011, 0.002, 0.04]) * K]
    pts = [q + np.array([lean * (q[2] - b[2]), 0, 0]) for q in pts]
    k.add("crest", tube(pts, [0.011 * K, 0.01 * K, 0.0088 * K, 0.0075 * K, 0.0065 * K]), p.HEADC, "head",
          fuse=False, surface="fur")


def porumbor(src, out):
    cut = (lambda u, v: v > 0.42 + 0.32 * u, WHITEB)
    p.porumbel(src, out, extra=extra, K=K, head=0.88, frame_edit=edit, brow=cut,
               feathers=[(14, 0.135 * K, 0.034 * K, TAILC), (38, 0.118 * K, 0.03 * K, TAILC),
                         (-10, 0.118 * K, 0.03 * K, TAILC), (26, 0.128 * K, 0.032 * K, p.WINGC)])


if __name__ == "__main__":
    porumbor(*args())
