# Zygarde's 10% Forme with Power Construct, on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zygarde10powerconstruct.py -- <the export's Zygarde-10-Power-Construct.glb> <out.glb>
#
# A twin: its two pictures are Zygarde-10's own drawing and model, and its skeleton the same bones at the same joints,
# so it is zygarde10.py's build run on its own export.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("zygarde10").zygarde10(*args())
