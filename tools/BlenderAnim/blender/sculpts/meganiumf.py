# The female Meganium: the male's sculpt (meganium.py) with the short feelers of her own 3D picture, which rise from the brow,
# lean apart and end in their buds over the crown, where his run back over the whole head in a wave. Nothing else differs.
#   blender --background --factory-startup --python sculpts/meganiumf.py -- <the export's Meganium+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

m = sibling("meganium")

if __name__ == "__main__":
    m.meganium(*args(), line=m.SHORT)
