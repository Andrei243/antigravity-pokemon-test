# The female Unfezant, grown from the male's script (unfezant.py): the brown hen of her picture. She has neither his mask nor his
# wattles: her face is pale down to a point on the throat, a small dark tuft stands on her crown, and where he is green she
# is a warm brown.
#   blender --background --factory-startup --python sculpts/unfezantf.py -- <the export's Unfezant+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

m = sibling("unfezant")


if __name__ == "__main__":
    m.unfezant(*args(), hen=True)
