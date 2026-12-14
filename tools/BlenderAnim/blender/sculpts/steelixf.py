# The female Steelix: the male's script (steelix.py, untouched) through the kit's variant(), with one tooth fewer on
# each side: the last of his six square teeth round the mouth, the one furthest back, is not there; the five in front
# are his. That is the hint's difference: the two pictures show it on a ridge of the lower jaw his script does not
# model (his jaw has two points along its top edge, hers one), so it is made here on the teeth his script has.
#   blender --background --factory-startup --python sculpts/steelixf.py -- <the export's Steelix+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

variant("steelix", None, *args(), skip=("tooth5R", "tooth5L"))
