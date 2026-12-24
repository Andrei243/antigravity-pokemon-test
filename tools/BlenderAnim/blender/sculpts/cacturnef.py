# The female Cacturne: the male's sculpt (cacturne.py) with three diamonds down the front, as her own 3D picture has them: a small
# one at the throat, one at the loins and between them one great one where he has two. Nothing else differs.
#   blender --background --factory-startup --python sculpts/cacturnef.py -- <the export's Cacturne+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

m = sibling("cacturne")

if __name__ == "__main__":
    m.cacturne(*args(), diamonds=m.HERS)
