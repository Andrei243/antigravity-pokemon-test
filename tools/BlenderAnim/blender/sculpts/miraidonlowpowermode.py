# Miraidon-Low-Power-Mode, on miraidondrivemode.py's ride(): standing on its four legs, the light folded into its breast.
#   blender --background --factory-startup --python sculpts/miraidonlowpowermode.py -- <the export's Miraidon-Low-Power-Mode.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("miraidondrivemode").ride(*args(), "low")
