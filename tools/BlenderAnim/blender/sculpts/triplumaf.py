# The female Tripluma: the male's script (tripluma.py, untouched) through the kit's variant(), with rosier necks. His
# three long necks and the faces that are one skin with them are buff; hers are a clear step rosier, and so is the shade
# down the back of each. Nothing else differs.
#   blender --background --factory-startup --python sculpts/triplumaf.py -- <the export's Tripluma+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

his = sibling("tripluma")
PALE, PALEDK = "#F0B49E", "#CC8A74"


if __name__ == "__main__":
    variant("tripluma", "tripluma", *args(), recolor={his.SKIN: PALE, his.SKINDK: PALEDK})
