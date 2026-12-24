# Zarude's Dada form: Zarude (zarude.py) built whole by its own function through the kit's variant(), with the
# form's own cloth laid on it, on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/zarudedada.py -- <Zarude-Dada.glb> <out.glb>
#
# What the two pictures change from Zarude: nothing of the body, the face or the stance; a cape of pink-violet cloth
# round its shoulders, under the black ruff, draped over the shoulders and falling down the back to the waist, its hem
# torn in points, tied in a knot on the +X front of the chest with two short ends hanging from the knot. The cape
# covers the shoulders' green thorns (left out). Reference ratios (3D picture): the cape's drop 0.2 of the height,
# its width at the hem 1.3 of the chest's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, sheet, ribbon, outward, tri, args, variant, sibling

z = sibling("zarude_first")

CAPE, CAPE_D = "#CB72CF", "#A2509F"


def cape(k):
    def at(u, v):
        a = np.radians(-100 + 225 * u)                     # from the -X side round the back to the +X front
        drop = 1.0 - 0.22 * np.abs(tri(a / 0.32))         # the torn hem, in points
        t = v * drop
        zz = 0.6 - 0.18 * t
        cy = -0.035 + 0.075 * t
        rx = 0.118 + 0.07 * t
        ry = 0.098 + 0.045 * t
        return np.stack([rx * np.sin(a), cy + ry * np.cos(a), zz], axis=-1)
    k.add("cape", outward(sheet(at, 56, 10, 0.014)), CAPE, "body", fuse=False, surface="cloth")
    # the knot on the +X front of the chest and its two hanging ends
    KN = np.array((0.1, -0.112, 0.585))
    k.add("knot", outward(ell(KN, (0.03, 0.024, 0.027), sub=3)), CAPE_D, "body", fuse=False, surface="cloth")
    for i, (end, w) in enumerate((((0.13, -0.15, 0.49), 0.042), ((0.085, -0.17, 0.5), 0.036))):
        pts = [KN + (0, -0.005, -0.01), (KN + np.array(end)) / 2 + (0.005, -0.012, 0), np.array(end)]
        k.add(f"capeend{i}", ribbon(pts, [w, w, 0.0], thick=0.012, face=(0.52, -0.85, 0.17)), CAPE, "body",
              fuse=False, surface="cloth")


def dada(src, out):
    return variant("zarude_first", "zarude", src, out, skip=("thorn*",), own=cape)


if __name__ == "__main__":
    dada(*args())
