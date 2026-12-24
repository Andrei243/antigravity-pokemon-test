# The female Lumineon: her male's own function (lumineon.py) with her longer side fins. In the two pictures the wings, the
# belly's fins and the tail are the same; the pale paddle that hangs from each flank behind the ring is a short one on him
# and reaches down past the belly on her.
#   blender --background --factory-startup --python sculpts/lumineonf.py -- <the export's Lumineon+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("lumineon").lumineon(*args(), paddle=1.55)
