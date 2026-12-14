# The female Donphan: the male's script (donphan.py, untouched) through the kit's variant(), with short tusks: out of
# the face beside the trunk at his root, forward and out the way his start, but ending as a short stub, a little
# under half of what shows of his, as her picture has them. Nothing else differs.
#   blender --background --factory-startup --python sculpts/donphanf.py -- <the export's Donphan+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, tube, args

TUSK = "#F4F2EC"                                       # his tusks' colour


def tusks(k):
    # his line begins (0.075, -0.3, 0.3), (0.12, -0.39, 0.3): hers follows it and turns up a little sooner
    k.add("tusk", tube([(0.075, -0.3, 0.3), (0.108, -0.365, 0.3), (0.133, -0.41, 0.318)], [0.034, 0.027, 0.007]),
          TUSK, "head", fuse=False, mirror=True, surface="shell")


variant("donphan", "donphan", *args(), skip=("tusk",), own=tusks)
