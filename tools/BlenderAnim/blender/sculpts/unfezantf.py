# The female Unfezant: the male's script (unfezant.py, untouched) built by his own function through the kit's
# variant(): the brown hen of her picture. She has neither his red mask nor his two long red wattles: the wattles
# ("wattle", each side) are left out, and his rose red (the mask over his forehead and round his eyes, and the lids it
# makes) is her head's own dark grey, so her eyes keep his half-lidded cut in grey, as in her picture. Where he is
# green (the belly, the thighs and the spots up the breast) she is a warm brown. On top of her head stands a small
# dark tuft of feathers curling back, her own. Her body, wings, tail fan, bill and legs are his.
#   blender --background --factory-startup --python sculpts/unfezantf.py -- <the export's Unfezant+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args, tube

RED, GREEN, DARK = "#DC4A68", "#3E9C64", "#575962"      # his, as he writes them
BROWN = "#9A6232"            # hers: her picture's lit brown, held to his script's share of his picture's light


def own(k):
    # his head: middle (0, -0.088, 0.556), half widths (0.058, 0.068, 0.058); the tuft from its crown, up and back
    path = [(0, -0.094, 0.6), (0, -0.092, 0.632), (0, -0.078, 0.655), (0, -0.06, 0.662)]
    k.add("tuft", tube(path, [0.017, 0.012, 0.008, 0.003], seg=14, per=6), DARK, "head", fuse=False, surface="fur")


variant("unfezant", "unfezant", *args(), recolor={RED: DARK, GREEN: BROWN}, skip=("wattle",), own=own)
