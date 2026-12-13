# The female Cacturne: the male's script (cacturne.py, untouched) through the kit's variant(), with three dark diamonds
# down her front where he has four: the top one and the bottom one are his, and his second and third give way to one
# big diamond between them, about twice their size (half sizes 0.041 by 0.049 for their 0.021 by 0.025, its middle at
# z 0.3325). His diamonds are decals, which variant() cannot leave out by name, so own() takes the two out of the kit's
# list of decals by their middles before laying hers with Cacnea's own diamond(). Nothing else differs.
#   blender --background --factory-startup --python sculpts/cacturnef.py -- <the export's Cacturne+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, args

cac = sibling("cacnea")                  # only its parts; its build is under __main__
GONE = (0.365, 0.3)                      # the heights of his two middle diamonds, at (0, -0.1, z)


def diamonds(k):
    before = len(k.decals)
    k.decals[:] = [d for d in k.decals
                   if not (abs(d["c"][0]) < 1e-6 and abs(d["c"][1] + 0.1) < 1e-6
                           and any(abs(d["c"][2] - z) < 1e-6 for z in GONE))]
    assert before - len(k.decals) == len(GONE), "his middle diamonds were not where cacturne.py lays them"
    cac.diamond(k, (0, -0.1, 0.3325), (0, -1, 0.08), (0.041, 0.049), colour=cac.DARK)


variant("cacturne", None, *args(), own=diamonds)
