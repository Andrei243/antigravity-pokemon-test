# Furfrou in the La-Reine Trim (sculptkit.py), built by furfroudandy.py's furfrou_trim, which says what the trim is:
#   blender --background --factory-startup --python sculpts/furfroulareine.py -- <the export's Furfrou-La-Reine.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    src, dst = args()
    sibling("furfroudandy").furfrou_trim(src, dst, "La-Reine")
