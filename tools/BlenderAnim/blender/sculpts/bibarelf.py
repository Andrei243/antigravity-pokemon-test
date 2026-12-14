# The female Bibarel: the male's script (bibarel.py, untouched) through the kit's variant(), with a smaller cream
# mask: the round lobe about each eye (bibarel.py's decal of half sizes 0.088 by 0.077) is nine tenths of his on her
# (0.079 by 0.069), about the same middle, so a little more brown shows between and above the eyes. In the two
# pictures his mask also reaches out in a lobe beside the muzzle that hers lacks; his script has no such lobe, so the
# smaller mask is the difference she keeps. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/bibarelf.py -- <the export's Bibarel+f.glb> <out.glb>
# The lobes are decals, which variant() cannot leave out by name, so own() finds them in the kit's list of decals by
# their middle (bibarel.py's, and its mirror) and makes them smaller.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args

AT = np.array([0.075, -0.2, 0.815])       # bibarel.py's mask lobe
SHARE = 0.9


def mask(k):
    hit = [d for d in k.decals if np.abs(np.abs(d["c"]) - np.abs(AT)).max() < 1e-6]
    assert len(hit) == 2, "the two lobes of the mask were not where bibarel.py lays them"
    for d in hit:
        d["half"] = (d["half"][0] * SHARE, d["half"][1] * SHARE)


variant("bibarel", None, *args(), own=mask)
