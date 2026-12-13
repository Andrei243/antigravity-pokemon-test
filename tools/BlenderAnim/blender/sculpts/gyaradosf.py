# The female Gyarados: the male's script (gyarados.py, untouched) through the kit's variant(), with white barbels
# where his are blue (her picture's are a pale grey-white, #EFEFEF at their core). The blue is the whole body's, so
# the barbels are left out and laid again, the same tube grown about the head's joint as his, in white.
#   blender --background --factory-startup --python sculpts/gyaradosf.py -- <the export's Gyarados+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

# His numbers (gyarados.py builds as it is read): the head's joint and how much the head is grown about it
J, HS = np.array([0.0, -0.1, 0.86]), 1.18
WHITE = "#E6EAEC"


def hs(shape):
    V, F = shape
    return J + (V - J) * HS, F


def barbels(k):
    k.add("barbel", hs(tube([(0.07, -0.33, 0.87), (0.11, -0.36, 0.82), (0.14, -0.365, 0.73), (0.14, -0.34, 0.65),
                             (0.125, -0.315, 0.615), (0.11, -0.325, 0.64)], [0.012, 0.011, 0.011, 0.01, 0.009, 0.008])),
          WHITE, "head", fuse=False, mirror=True)


variant("gyarados", None, *args(), skip=("barbel",), own=barbels)
