# The female Floatzel: the male's script (floatzel.py) with one pale stripe across her back where he has two: his lower one
# is left out. This is from the hint, not a picture: both pictures show Floatzel from the front, where the back does not
# show, and the two look the same there. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/floatzelf.py -- <the export's Floatzel+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("floatzel", "floatzel", *args(), stripes=1)
