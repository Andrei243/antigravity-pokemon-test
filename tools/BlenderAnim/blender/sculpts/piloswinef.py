# The female Piloswine: the male's script (piloswine.py, untouched) through the kit's variant(), with shorter tusks:
# his crescents drawn from the same root beside the snout to four fifths of their length (0.8), curving and hooking
# in the same way, as thick as his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/piloswinef.py -- <the export's Piloswine+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

TUSK = "#F1EEE7"                                       # his tusks' colour
LINE = np.array([(0.055, -0.24, 0.09), (0.1, -0.268, 0.095), (0.14, -0.285, 0.07), (0.152, -0.295, 0.035),
                 (0.135, -0.3, 0.012)])                # his tusk's line, root to tip
SHORT = 0.8                                            # hers against his


def tusks(k):
    k.add("tusk", tube(LINE[0] + (LINE - LINE[0]) * SHORT, [0.024, 0.026, 0.022, 0.014, 0.005]), TUSK, "head",
          fuse=False, mirror=True, surface="shell")


variant("piloswine", None, *args(), skip=("tusk",), own=tusks)
