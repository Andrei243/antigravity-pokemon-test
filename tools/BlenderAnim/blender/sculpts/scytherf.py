# The female Scyther: the male's script (scyther.py, untouched) through the kit's variant(), with a bigger abdomen:
# its top where his is, but about 1.22 times as long, hanging lower behind, and a little fuller (1.06 across), as her
# picture has it. His upper ring falls where hers is and stays; his lower ring is painted over and laid again lower
# on her longer abdomen. Nothing else differs.
#   blender --background --factory-startup --python sculpts/scytherf.py -- <the export's Scyther+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, ell, inside, args

# His numbers (scyther.py builds as it is read, so they are written here): the colours, the abdomen and its rings
GREEN, DEEP = "#6CC24E", "#3E8A32"
AB_C, AB_R, AB_TILT = np.array([0.0, 0.02, 0.37]), (0.068, 0.068, 0.088), 22
RINGS, RING_W = (0.035, -0.02), 0.0035          # his rings, along the abdomen's axis from AB_C
a = math.radians(AB_TILT)
AX = np.array([0.0, -math.sin(a), math.cos(a)])  # the abdomen's axis, up toward the thorax

LONG, WIDE = 1.22, 1.06
HALF = AB_R[2] * LONG                             # her half length; her top end is his
C = AB_C - AX * (HALF - AB_R[2])                  # so her middle is lower along the axis
LOW = RINGS[1] - 0.025                            # her lower ring, 0.025 further down than his (picture)


def ring(P, at, width):
    t = (P - AB_C) @ AX
    r = np.linalg.norm((P - AB_C) - np.outer(t, AX), axis=1)
    return inside(np.abs(t - at) - width, 0.002) * inside(r - 0.085, 0.004)


def abdomen(k):
    k.add("abdomen", ell(C, (AB_R[0] * WIDE, AB_R[1] * WIDE, HALF), rot=(AB_TILT, 0, 0)), GREEN, "body")
    k.paint(lambda P: ring(P, RINGS[1], RING_W + 0.003), GREEN, on=["abdomen"])   # his lower ring away
    k.paint(lambda P: ring(P, LOW, RING_W), DEEP, on=["abdomen"])                  # hers, lower


variant("scyther", None, *args(), skip=("abdomen",), own=abdomen)
