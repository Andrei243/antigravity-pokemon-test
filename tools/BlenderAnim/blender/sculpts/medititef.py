# The female Meditite: the male's script (meditite.py, untouched) through the kit's variant(), with the round knobs at
# the sides of her head set lower, beside her eyes rather than beside the top of the face: the same knobs, the same size,
# their middles 0.065 lower and 0.013 further in (0.155, 0.02, 0.455 for his 0.168, 0.02, 0.52), where the head is
# narrower, so they keep to its side. His curls on their outer faces are decals, which variant() cannot leave out, so
# own() finds the two in the kit's list of decals by their middles and moves them down and in with the knobs.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/medititef.py -- <the export's Meditite+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, ell, unit, args

WHITE = "#E6E7EE"                                    # as the male writes it
KN = np.array([0.168, 0.02, 0.52])                   # his knob's middle
HERS = np.array([0.155, 0.02, 0.455])


def knobs(k):
    k.add("knob", ell(HERS, (0.06, 0.066, 0.066)), WHITE, "head", mirror=True)
    curl = KN + 0.06 * unit(1, -0.5, 0)              # where he lays the curl, at +X; its copy is at -X
    moved = 0
    for d in k.decals:
        m = np.array([-1.0, 1, 1]) if d["mx"] else np.ones(3)
        if np.abs(d["c"] - curl * m).max() < 1e-6:
            d["c"] = d["c"] + (HERS - KN) * m
            moved += 1
    assert moved == 2, "his curls were not where meditite.py lays them"


variant("meditite", None, *args(), skip=("knob",), own=knobs)
