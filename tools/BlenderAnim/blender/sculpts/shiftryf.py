# The female Shiftry: the male's sculpt (shiftry.py) with the smaller fans of her own 3D picture, about three quarters of his.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/shiftryf.py -- <the export's Shiftry+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

m = sibling("shiftry")

if __name__ == "__main__":
    m.shiftry(*args(), fan=0.72)
