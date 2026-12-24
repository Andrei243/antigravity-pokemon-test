# The female Weavile: the male's own function (weavile.py) with her shorter ear feathers: the red feather out of each cheek
# reaches about seven tenths as far as his and is as much less deep. The fan, the crown and everything else are his.
#   blender --background --factory-startup --python sculpts/weavilef.py -- <the export's Weavile+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

W = sibling("weavile")

if __name__ == "__main__":
    W.weavile(*args(), plume=lambda t: W.ears(t, 0.7))
