# The female Combee: the male's script (combee.py, untouched) through the kit's variant(), with a red spot on the
# brow of her lowest face: a round coral-red spot (#EC4A4C, as her picture's) in the middle of the face over the two
# eyes, under the point where the two upper cells meet, of half size 0.015 by 0.013 (a little less than an eye's
# width). Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/combeef.py -- <the export's Combee+f.glb> <out.glb>
# own() lays the spot as a decal on the lowest face (combee.py's CELLS[2], its middle at z 0.156; the eyes' tops are
# at 0.182 and the spot's middle at 0.205).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

FRONT = -0.064            # combee.py's prisms' front
SPOT = "#EC4A4C"


def spot(k):
    k.decal((0.0, FRONT - 0.01, 0.205), (0, -1, 0), (0.015, 0.013), SPOT, eps=0.003, rings=10, segs=40)


variant("combee", None, *args(), own=spot)
