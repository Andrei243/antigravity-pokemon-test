# The female Blaziken: the male's sculpt (blaziken.py) with the hair of her own 3D picture: the mane ends at the elbow, not at the
# talons, and the two horns are as much shorter. Nothing else differs.
#   blender --background --factory-startup --python sculpts/blazikenf.py -- <the export's Blaziken+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

m = sibling("blaziken")

if __name__ == "__main__":
    m.blaziken(*args(), hair=0.66)
