# The female Mesmeryx: the male's script (mesmeryx.py, untouched) through the kit's variant(), with a fuller ruff: every
# lock and mass of his white mane and collar is there, spread WIDE to the sides and behind, a little higher over the
# crown and lower over the breast. In front it stays where his is, clear of the face. Nothing else differs.
#   blender --background --factory-startup --python sculpts/mesmeryxf.py -- <the export's Mesmeryx+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, args

sibling("mesmeryx")
WIDE, BEHIND, OVER, UNDER, AHEAD = 1.32, 1.3, 1.07, 1.22, 1.1
MID = np.array([0, 0.0, 0.86])                      # the place it is spread about: the middle of the ruff, behind the jaw
RUFF = ("mane", "collar", "bib", "crownlock", "wing", "fall", "nape")


def fuller(k):
    n = 0
    for p in k.parts:
        if p["name"].startswith(RUFF):
            q = p["V"] - MID
            p["V"] = MID + q * np.stack([np.full(len(q), WIDE), np.where(q[:, 1] > 0, BEHIND, AHEAD), np.where(q[:, 2] > 0, OVER, UNDER)], 1)
            n += 1
    assert n == 63, f"the ruff is {n} parts, not the 63 mesmeryx.py lays"


if __name__ == "__main__":
    variant("mesmeryx", "mesmeryx", *args(), own=fuller)
