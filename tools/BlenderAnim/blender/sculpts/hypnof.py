# The female Hypno: the male's script (hypno.py, untouched) through the kit's variant(), with a bigger, fuller ruff:
# the same white collar of fur round the neck, reaching further down over the chest and a little wider, its lumps
# deeper. Nothing else differs.
#   blender --background --factory-startup --python sculpts/hypnof.py -- <the export's Hypno+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, ell, lumpy, args

RUFF = "#F5F3EC"


def ruff(k):
    # his ruff (hypno.py) at (0, -0.012, 0.665), radii (0.205, 0.175, 0.088), lumpy(11, 2, 0.15): hers hangs lower
    k.add("ruff", ell((0, -0.014, 0.648), (0.218, 0.186, 0.112), deform=lumpy(11, 2, 0.2)), RUFF, "body")


variant("hypno", "hypno", *args(), skip=("ruff",), own=ruff)
