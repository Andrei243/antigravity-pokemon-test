# The female Tangrowth: the male's script (tangrowth.py, untouched) through the kit's variant(), with a wider band of
# red at her finger tips: in her picture the red of each of the three stubby fingers of a hand runs about half as far again
# back up the vine as his. His fingers ("finger", three a hand) are loose red tubes over the vines' ends, so hers are
# his drawn out backward along their own length to 1.45 times it (in the game 1.8 read as a red forearm, louder than her picture), their far
# ends where his are, and a sixth fatter so the vines and the core between them don't show through the red;
# everything else is his.
#   blender --background --factory-startup --python sculpts/tangrowthf.py -- <the export's Tangrowth+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args

LONGER, FATTER = 1.45, 1.08


def own(k):
    parts = {p["name"]: p for p in k.parts}
    for p in k.parts:
        if not p["name"].startswith("finger"):
            continue
        V = p["V"]
        side = p["name"][len("finger"):-1]
        arm = parts.get(f"arm{side}2") or parts[f"arm{side}{p['name'][-1]}"]
        root = arm["V"].mean(0)                          # somewhere back along the arm
        c = V.mean(0)
        _, _, vt = np.linalg.svd(V - c, full_matrices=False)
        ax = vt[0]
        a = (V - c) @ ax
        if np.linalg.norm(c + ax * a.max() - root) < np.linalg.norm(c + ax * a.min() - root):
            ax, a = -ax, -a                              # ax points out to the tip
        tip = a.max()
        d = a - tip                                      # nought at the tip, less toward the arm
        perp = (V - c) - np.outer(a, ax)
        p["V"] = c + np.outer(tip + d * LONGER, ax) + perp * FATTER


variant("tangrowth", None, *args(), own=own)
