# Aricorn, the orchard hedgehog (Carpathia No. 10020), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aricorn.py -- <the export's Aricorn.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10020-Aricorn.jpg) and its brief (CP-dex-1-plateau.md, "20. Aricorn: the
# orchard hedgehog"): Arichip grown to a small orchard: its coat in green leaf, with a few oak and maple leaves gone orange
# among it, and hung with a harvest, red apples, yellow plums and green pears; a grey muzzle, kindly brows, dark claws.
#
# All of it is arichip.py's hedgehog(), on a skeleton 1.6 times that one's.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

ARICORN = dict(K=1.6, leaves=("#3F7A34", "#4C8C3C", "#356C30", "#5A9A44"), few=("#DE8E2C", "#D2702A"), kinds=("plain", "plain", "plain", "oak"), pad="#234A22", seed=20, blush="#D29A7C", muzzle="#86868A", brows=True, claws="#453C3A", lift=0.24,
               fruit=[("apple", 657, 386, 0.031, 1), ("apple", 262, 402, 0.026, 1), ("plum", 445, 303, 0.0185, 1), ("plum", 540, 342, 0.0185, 1), ("pear", 730, 545, 0.0215, 1), ("plum", 610, 272, 0.015, 1), ("apple", 812, 600, 0.026, 1),
                      ("apple", 430, 360, 0.031, -1), ("pear", 330, 520, 0.0215, -1), ("plum", 560, 300, 0.0185, -1), ("plum", 520, 470, 0.0185, -1), ("apple", 640, 520, 0.028, -1), ("pear", 700, 400, 0.02, -1)])

if __name__ == "__main__":
    sibling("arichip").hedgehog(*args(), ARICORN)
