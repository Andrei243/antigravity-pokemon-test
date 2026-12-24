# The female Houndoom: the male's function (houndoom.py) through the kit's variant(), with smaller horns, seven tenths of his in
# their reach and thinner with it, curled as his are, as her own 3D picture has them. Nothing else differs. Her skeleton is
# the male's.
#   blender --background --factory-startup --python sculpts/houndoomf.py -- <the export's Houndoom+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

variant("houndoom", "houndoom", *args(), horn=0.7)
