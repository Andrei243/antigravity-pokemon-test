# The female Venusaur: the male's script (venusaur.py, untouched) through the kit's variant(), with a seed in the
# middle of her flower: a round-tipped golden egg rising out of the ring of the crown, about half the crown's width
# and standing a little above its points (a bud, blunt at its top), a little brighter than the crown. Nothing
# else differs.
#   blender --background --factory-startup --python sculpts/venusaurf.py -- <the export's Venusaur+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, tube, args

TOP = (0, 0.08, 0.92)          # the trunk's top, where his crown and petals start (venusaur.py's TOP)
SEED = "#F6D446"               # her seed, from her picture: brighter than his crown's "#F2C63A"


def seed(k):
    x, y, z = TOP
    k.add("seed", tube([(x, y, z + 0.01), (x, y, z + 0.045), (x, y, z + 0.075), (x, y, z + 0.098), (x, y, z + 0.108)],
                       [0.044, 0.052, 0.044, 0.028, 0.012], seg=24, per=6),
          SEED, "flower", fuse=False, surface="shell")


variant("venusaur", "venusaur", *args(), own=seed)
