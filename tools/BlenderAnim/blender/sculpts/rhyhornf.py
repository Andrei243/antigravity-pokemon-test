# The female Rhyhorn: the male's script (rhyhorn.py, untouched) through the kit's variant(), with a smaller horn on
# the nose: about two thirds as long and a little thinner, on the same root. Nothing else differs.
#   blender --background --factory-startup --python sculpts/rhyhornf.py -- <the export's Rhyhorn+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

HORN = "#C2CAD6"                                                     # the horn's colour, as the male writes it
HB, HT = np.array([0, -0.43, 0.22]), np.array([0, -0.48, 0.35])      # his horn's root and tip
TIP = HB + (HT - HB) * 0.66                                          # hers ends two thirds of the way up


def horn(k):
    k.add("horn", tube([HB - (HT - HB) * 0.15, HB + (TIP - HB) * 0.45, TIP], [0.055, 0.033, 0.005], seg=20, per=6),
          HORN, "head", fuse=False, surface="shell")


variant("rhyhorn", None, *args(), skip=("horn",), own=horn)
