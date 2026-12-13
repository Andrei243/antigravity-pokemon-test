# The female Ledian: the male's script (ledian.py, untouched) through the kit's variant(), with shorter antennae: the
# same thin black ones from the same roots, curving up and back the same way, 0.7 of his length (her picture's are
# about 0.7 of his). Nothing else differs.
#   blender --background --factory-startup --python sculpts/ledianf.py -- <the export's Ledian+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

BLACK = "#24212C"     # ledyba.py's black, which ledian.py takes (ledian.py builds as it is read)
HIS = np.array([(0.04, -0.07, 0.83), (0.07, -0.05, 0.895), (0.11, -0.0, 0.93), (0.15, 0.06, 0.935)])


def antennae(k):
    pts = HIS[0] + (HIS - HIS[0]) * 0.7
    k.add("antenna", tube([tuple(p) for p in pts], [0.018, 0.016, 0.015, 0.013]), BLACK, "head", fuse=False,
          mirror=True)


variant("ledian", None, *args(), skip=("antenna",), own=antennae)
