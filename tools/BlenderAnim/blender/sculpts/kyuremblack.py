# Kyurem-Black, built by Kyurem-White's script (kyuremwhite.py, kyurem_fused) on its own export:
#   blender --background --factory-startup --python sculpts/kyuremblack.py -- <the export's Kyurem-Black.glb> <out.glb>
# The fusion with Zekrom: Zekrom's frame recoloured, its dark wing on the left, Kyurem's ice wing on the right, Kyurem's
# head with a dark jaw and Zekrom's crest, a long dark segmented tail; what it is is written in kyuremwhite.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("kyuremwhite").kyurem_fused(*args(), fusion="black")
