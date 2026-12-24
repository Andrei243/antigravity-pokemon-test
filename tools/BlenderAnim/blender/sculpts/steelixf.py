# The female Steelix: the male's own function (steelix.py) through the kit's variant(), with one point on the ridge of the lower
# jaw under each eye where he has two, as her 3D picture has it. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/steelixf.py -- <the export's Steelix+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("steelix", "steelix", *args(), points=1)
