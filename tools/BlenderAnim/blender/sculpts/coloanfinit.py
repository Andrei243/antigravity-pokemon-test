# Coloanfinit sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py), grown from
# Coloanel's frame (sculpts/coloanel.py: the palette, the faceted beads, the head's rings and its face):
#   blender --background --factory-startup --python sculpts/coloanfinit.py -- <the export's Coloanfinit.glb> <out.glb>
#
# The design (Carpathia No. 10198, the Endless Column Pokémon; picture 10198-Coloanfinit.jpg): a tall column of
# stacked faceted rhomboid beads of golden-brown cast metal, in a gentle S (the lower beads to +X, the head a little
# back, the top to +X again), a cyan psychic glow in every gap between beads, the face (Coloanel's: glowing eyes under
# heavy brows, a muzzle wedge) on the largest bead two thirds of the way up, a flat slab of a bead just above it, and
# the topmost half-bead paler, tipped toward +X, fading into light. Stubby pyramid feet under the base.
#
# Each bead is a loose hull on its own bone, its foot at the bone's joint, so the column sways bead by bead.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, sibling, lathe, args

col = sibling("coloanel")
PALE = "#D8CCAE"            # the topmost half-bead, fading into light
GLOW = "#52D4E0"            # the psychic glow between the beads


def rings(z0, z1, w, seed):
    """A plain module's rings from its foot z0 to its top z1, half width w, each module turned its own way."""
    h = z1 - z0
    rs = np.random.RandomState(seed)
    r = lambda: float(rs.uniform(0, 60))
    return [(z0, 0.50 * w, 6, r()), (z0 + 0.26 * h, 0.90 * w, 8, r()), (z0 + 0.52 * h, w, 8, r()),
            (z0 + 0.78 * h, 0.88 * w, 7, r()), (z1, 0.52 * w, 6, r())]


# (bone, foot, top, half width, x of the middle, tilt toward +X in degrees, colour)
MODULES = [("body", 0.040, 0.238, 0.200, 0.000, 0.0, col.GOLD),
           ("bead1", 0.256, 0.430, 0.200, 0.016, -4.0, col.GOLD),
           ("bead2", 0.448, 0.636, 0.206, 0.032, 5.0, col.GOLD),
           ("bead3", 0.654, 0.828, 0.196, 0.030, -3.0, col.GOLD),
           # the head: Coloanel's rings at 1.05 (below)
           ("bead5", 1.200, 1.260, 0.200, -0.004, 6.0, col.GOLD),
           ("bead6", 1.278, 1.452, 0.182, 0.018, -4.0, col.GOLD),
           ("crown", 1.470, 1.630, 0.160, 0.060, 16.0, PALE)]
HEAD_FOOT, HEAD_S, HEAD_X = 0.846, 1.05, 0.0


def coloanfinit(src, out):
    k = Kit(src, coat="metal")
    gaps = []
    for i, (bone, z0, z1, w, x, tilt, colour) in enumerate(MODULES):
        R = rings(z0, z1, w, 11 + i)
        k.add("bead" + bone, col.bead(R, c=(x, 0.0), tilt=tilt, pivot=(x, 0.0, z0), jit=0.2, seed=i), colour, bone,
              fuse=False, surface="metal")
        gaps.append((bone, z0, x))
    # The head, the largest bead, carrying Coloanel's face grown
    hr = col.head_rings(HEAD_FOOT + 0.110 * HEAD_S, HEAD_S)
    k.add("headbead", col.bead(hr, c=(HEAD_X, 0.0), jit=0.2, seed=9), col.GOLD, "head", fuse=False, surface="metal")
    lay = col.face(k, hr, (HEAD_X, 0.0), "head", 0.050, s=HEAD_S)
    gaps.append(("head", HEAD_FOOT, HEAD_X))
    # The glow in each gap: a short drum wider than the beads' narrow ends, on the bead above it
    for bone, z0, x in gaps:
        if bone == "body":
            continue
        k.add("glow" + bone, lathe((x, 0.0, z0 - 0.024), (0, 0, 1), [(0, 0.004), (0.110, 0.004), (0.116, 0.013), (0.110, 0.022),
                                                                   (0, 0.022)]),
              GLOW, bone, fuse=False, glow=GLOW)
    # Four stubby feet under the base
    for fx, fy in ((0.085, -0.055), (0.085, 0.06)):
        k.add("foot%d" % int(fy > 0), col.foot(fx, fy, 0.032, 0.07), col.SHADE, "body", fuse=False, mirror=True,
              surface="metal")

    ob = k.build(voxel=0.0028, smooth=2)
    ob.data.polygons.foreach_set("use_smooth", [False] * len(ob.data.polygons))
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    coloanfinit(*args())
