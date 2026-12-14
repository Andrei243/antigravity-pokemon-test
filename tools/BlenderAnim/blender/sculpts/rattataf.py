# The female Rattata: the male's script (rattata.py, untouched) through the kit's variant(), with shorter whiskers:
# the same cream whisker a side from the same root on the muzzle, a little over half as long. Nothing else differs.
#   blender --background --factory-startup --python sculpts/rattataf.py -- <the export's Rattata+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

r = sibling("rattata")
SHORT = 0.55                   # her whiskers' length, of his


def whiskers(k):
    # his call (rattata.py), her length
    r.whisker(k, (0.045, -0.3, 0.215), (1, 0.15, 0.3), 0.085 * SHORT, 0.007, r.CREAM)


variant("rattata", "rattata", *args(), skip=("whisker",), own=whiskers)
