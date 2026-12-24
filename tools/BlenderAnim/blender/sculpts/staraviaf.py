# The female Staravia: the male's function (staravia.py) through the kit's variant(), with a smaller pale oval on her brow, three
# quarters as wide as his and a seventh lower, its lower edge kept at his, as her own 3D picture has it. Nothing else differs. Her
# skeleton is the male's.
#   blender --background --factory-startup --python sculpts/staraviaf.py -- <the export's Staravia+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

variant("staravia", "staravia", *args(), spot=0.74)
