# The female Pachirisu: the male's script (pachirisu.py) through the kit's variant(), with a shorter blue flash on her head:
# in her 3D picture its point comes down the brow about half as far toward the eyes. pachirisu.py takes the height of that
# point, in degrees over the brow, as flash (his 30). Nothing else differs.
#   blender --background --factory-startup --python sculpts/pachirisuf.py -- <the export's Pachirisu+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

variant("pachirisu", "pachirisu", *args(), flash=48.0)
