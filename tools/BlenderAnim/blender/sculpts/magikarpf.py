# The female Magikarp: the male's script (magikarp.py, untouched) through the kit's variant(), with white barbels
# where his are yellow (her picture's are off-white, #FEFCEF against his #FDF975, the white of the fins). The yellow
# is also the crown's and the belly fins', so the barbels are left out and laid again, the same tube, in white.
#   blender --background --factory-startup --python sculpts/magikarpf.py -- <the export's Magikarp+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, tube, args

WHITE = "#F2EFEA"     # his fins' white (magikarp.py builds as it is read, so his numbers are written here)


def barbels(k):
    k.add("barbel", tube([(0.05, -0.255, 0.52), (0.085, -0.275, 0.46), (0.1, -0.275, 0.37), (0.095, -0.255, 0.28),
                          (0.08, -0.265, 0.21), (0.065, -0.29, 0.175)], [0.014, 0.013, 0.012, 0.011, 0.01, 0.009]),
          WHITE, "head", fuse=False, mirror=True)


variant("magikarp", None, *args(), skip=("barbel",), own=barbels)
