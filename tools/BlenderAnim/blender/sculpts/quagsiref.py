# The female Quagsire: the male's script (quagsire.py, untouched) through the kit's variant(), with a smaller fin
# down her back: the same ridge on the same line, about three quarters as deep and a little thinner. Nothing else
# differs. Her picture and his show the front only, where the fin is hidden: this difference is from this game's own
# note of her (a smaller, thinner fin), not from a picture.
#   blender --background --factory-startup --python sculpts/quagsiref.py -- <the export's Quagsire+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, blade, args

VIOLET = "#7C6CC6"                                                                # the fin's colour, as he writes it
FIN = [(0, 0.11, 0.70), (0, 0.13, 0.58), (0, 0.15, 0.45), (0, 0.17, 0.32), (0, 0.16, 0.2)]     # his fin's line
DEPTHS = [0.012, 0.022, 0.026, 0.024, 0.012]                                      # and how deep it stands along it


def fin(k):
    k.add("fin", blade(FIN, [d * 0.74 for d in DEPTHS], (1, 0, 0), 0.5), VIOLET, "body")


variant("quagsire", None, *args(), skip=("fin",), own=fin)
