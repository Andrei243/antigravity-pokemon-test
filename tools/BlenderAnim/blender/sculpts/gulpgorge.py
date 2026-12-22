# Gulpgorge (No. 2317, Poison, from Swalot at level 130 holding a Black Sludge) sculpted on the skeleton and clips of
# the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gulpgorge.py -- <the export's Gulpgorge.glb> <out.glb>
#
# The design (plan 03 · D14, Hoenn's batch: "larger, heavier and a deeper purple, its black diamonds grown into bands
# round its body, full lips and long drooping whiskers"), grown from swalot.py and gulpin.py (the bell of a body and
# its wavy hem, the puckered lips with the dark crease, the three-lump hands, the pink dot eyes, the yellow whiskers):
# a broader, heavier bell sagging at its foot, deep purple; Swalot's diamonds run together into two black bands of
# linked diamonds round the whole body, one at the waist and one low over the hem; the lips grown full and pouting;
# the whiskers grown long, hanging down the front nearly to the ground, curling out at their ends.
# Skeleton: body (0, 0, 0.231), head (0, 0, 0.441), arms (+-0.134, -0.112, 0.315).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, tri, unit, eye_look, args, sibling

sw = sibling("swalot")
g = sw.g
PURPLE, MARK, WHISKER = "#7E62B8", g.MARK, "#F4D070"
PINK, PINK_RIM, LINE, LIP = "#F27894", "#B04462", "#3A2A5A", "#8E70C6"

BODY, BODYR = np.array([0.0, 0.0, 0.265]), np.array([0.235, 0.21, 0.265])


def surface(d, lift=0.0):
    p, n = g.on(BODY, BODYR, d)
    return p + n * lift


def gulpgorge(src, out):
    k = Kit(src, coat="fur")
    k.add("body", ell(BODY, BODYR, deform=sw.bell), PURPLE, "body")
    for i in range(14):
        t = 2 * math.pi * (i + 0.5) / 14
        k.add(f"hem{i}", ell((0.26 * math.sin(t), 0.235 * math.cos(t), 0.032), (0.065, 0.06, 0.035)), PURPLE, "body")

    # the full lips, pouting, a dark crease between them
    k.add("lipU", ell((0.0, -0.198, 0.45), (0.082, 0.062, 0.046)), LIP, "head")
    k.add("lipD", ell((0.0, -0.192, 0.383), (0.074, 0.06, 0.044)), LIP, "head")
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.416) - 0.004, 0.002) * inside(np.abs(P[:, 0]) - 0.05, 0.003)
            * (P[:, 1] < -0.225), LINE, on=["lip"])

    g.hand(k, BODY, BODYR, (0.75, -0.62, 0.12), 0.046, PURPLE, "arm{s}")

    # the diamonds run together into two bands of linked diamonds round the body
    def bands(P):
        th = np.arctan2(P[:, 0], -P[:, 1]) / (2 * math.pi)
        m = np.zeros(len(P))
        for zc, n, w in ((0.235, 6, 0.06), (0.12, 7, 0.045)):
            half = 0.006 + w * (1 - np.abs(tri(th * n)))
            m = np.maximum(m, inside(np.abs(P[:, 2] - zc) - half, 0.003))
        return m
    k.paint(bands, MARK, on=["body"])

    # the long whiskers: from beside the lips, hanging down the front nearly to the ground, curling out at their ends
    for s in (1, -1):
        pts = [surface((0.36 * s, -0.94, 0.55), 0.018), surface((0.42 * s, -0.9, 0.3), 0.02),
               surface((0.46 * s, -0.88, 0.02), 0.022), surface((0.5 * s, -0.86, -0.3), 0.026),
               surface((0.58 * s, -0.82, -0.45), 0.034) + np.array([0, -0.01, 0]),
               surface((0.68 * s, -0.72, -0.38), 0.04) + np.array([0, -0.02, 0.02]),
               surface((0.72 * s, -0.68, -0.25), 0.035) + np.array([0, -0.02, 0])]
        k.add(f"whisker{'R' if s > 0 else 'L'}", tube(pts, [0.018, 0.019, 0.019, 0.018, 0.017, 0.016, 0.013]), WHISKER, "head",
              fuse=False)

    k.build(voxel=0.006, smooth=4, band=0.006)

    CP, CR, CL, CI = srgb(PINK), srgb(PINK_RIM), srgb(PURPLE), srgb(LINE)

    def dot(u, v):
        c = np.tile(CP, (len(u), 1))
        c[u * u + v * v > 0.74 ** 2] = CR
        c[((u + 0.25) / 0.22) ** 2 + ((v - 0.3) / 0.2) ** 2 < 1] = np.array([1.0, 0.8, 0.85])
        return c

    def eyes(state):
        for s in (1, -1):
            p, n = g.on(BODY, BODYR, (0.42 * s, -0.6, 0.68))
            look = eye_look(state, dot, CL, CI, line=0.2)
            lk = look if s > 0 else (lambda f: (lambda a, b: f(-a, b)))(look)
            k.decal(p, n, (0.025, 0.025), lk, eps=0.004, rings=20, segs=56)

    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    gulpgorge(*args())
