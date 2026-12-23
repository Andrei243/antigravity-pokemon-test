# The female Aeonfin: the male's script (aeonfin.py, untouched) with smaller patches, as Relicanth's female has: the
# ammonite's coil on each flank and the pale bare patch it lies on are each SMALL of his about the same place, the slate of
# the skin showing round them. Both are let down on the skin again at her size, not shrunk in space. Nothing else differs.
#   blender --background --factory-startup --python sculpts/aeonfinf.py -- <the export's Aeonfin+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import sibling, args

ae = sibling("aeonfin")
SMALL = 0.54
his_coil, his_cutout = ae.coil, ae.cutout


def coil(b, name, at, c, R, s):
    ae.cutout = his_cutout
    his_coil(b, name, at, c, R * SMALL, s)
    ae.cutout = patch


def patch(at, O, *a):                                                      # add_hide cuts nothing but the flank's bare patch
    c = np.mean(O, axis=0)
    return his_cutout(at, [tuple(c + (np.array(q) - c) * SMALL) for q in O], *a)


if __name__ == "__main__":
    ae.coil, ae.cutout = coil, patch
    ae.aeonfin(*args())
