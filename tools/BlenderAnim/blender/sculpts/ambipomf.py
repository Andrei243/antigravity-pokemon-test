# The female Ambipom: the male's script (ambipom.py, untouched) through the kit's variant(), with longer hair on her
# head: in her picture the cowlick's two strands rise much higher and curl further out, some half as long again as his.
# Here the stem from the crown rises to 0.84 for his 0.8, and each strand takes his path from the stem's top half as
# long again (it rises to 0.94 for his 0.865 and its curled end stands out at 0.19 for his 0.125), the same
# thicknesses. Nothing else differs. Her skeleton is the male's. The great hands stay the highest part, so her board
# is his.
#   blender --background --factory-startup --python sculpts/ambipomf.py -- <the export's Ambipom+f.glb> <out.glb>
# His stem and strands are left out by name and hers added in own(), on ambipom.py's numbers drawn out.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, args

PURPLE = "#B286CF"        # ambipom.py's
LONG = 1.5
STRAND = [(0.0, 0.004, 0.795), (0.03, 0.007, 0.84), (0.072, 0.01, 0.865), (0.108, 0.01, 0.855), (0.125, 0.008, 0.825)]
ROOT = np.array([0.0, 0.004, 0.835])                    # her stem's top, for his (0, 0.004, 0.795)


def longer(k):
    k.add("stem", tube([(0, 0.0, 0.72), (0, 0.004, 0.84)], [0.024, 0.014]), PURPLE, "head")
    s = np.array(STRAND)
    pts = [tuple(ROOT + (p - s[0]) * LONG) for p in s]
    k.add("strand", tube(pts, [0.013, 0.012, 0.011, 0.01, 0.009]), PURPLE, "head", mirror=True)


variant("ambipom", None, *args(), skip=("stem", "strand"), own=longer)
