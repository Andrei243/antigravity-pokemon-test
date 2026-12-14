# The female Starly: the male's script (starly.py, untouched) through the kit's variant(), with a smaller white
# forehead: each white lobe over the cheeks is drawn in over its upper half, its top at 0.88 of his and still round, so the
# white stops lower under the crest and the dark comes further down between the two lobes, as her picture has it.
# Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/starlyf.py -- <the export's Starly+f.glb> <out.glb>
# The lobes are decals, which variant() cannot leave out by name, so own() finds them in the kit's list of decals by
# their middle (starly.py's LOBE, on the head's ellipsoid, and its mirror) and draws their outline in.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, on_ell, args

H, HR = np.array([0, -0.05, 0.505]), (0.215, 0.2, 0.185)      # starly.py's head
LOBE, _ = on_ell(H, HR, (0.6, -0.8, -0.14))                  # starly.py's lobe middle
LOW = 0.12                                                   # her lobes' tops come in by this share of his


def forehead(k):
    hit = [d for d in k.decals if np.abs(np.abs(d["c"]) - np.abs(LOBE)).max() < 1e-6]
    assert len(hit) == 2, "the two white lobes were not where starly.py lays them"
    for d in hit:
        old = d["outline"]
        d["outline"] = lambda th, old=old: old(th) * (1 - LOW * max(math.sin(th), 0) ** 2)


variant("starly", None, *args(), own=forehead)
