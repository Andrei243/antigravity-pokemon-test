# The female Houndoom: the male's script (houndoom.py, untouched) through the kit's variant(), with shorter horns: his
# ram's horns up off the crown, back and down round the side of the head, ending where his turn under at the bottom
# of the curl (his last point, the tip turning forward, is not there), tapered to a point there. Their root, their
# thickness and their curve are his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/houndoomf.py -- <the export's Houndoom+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, tube, args

HORN = "#CFCFD2"                                                     # his horns' colour
HORNP = [(0.03, -0.21, 0.625), (0.055, -0.198, 0.665), (0.088, -0.165, 0.688), (0.115, -0.115, 0.68),
         (0.13, -0.078, 0.64), (0.133, -0.08, 0.592), (0.125, -0.11, 0.56)]     # his line without its last point


def horns(k):
    k.add("horn", tube(HORNP, [0.024, 0.023, 0.021, 0.018, 0.014, 0.009, 0.003]), HORN, "head", fuse=False,
          mirror=True, surface="shell")


variant("houndoom", None, *args(), skip=("horn",), own=horns)
