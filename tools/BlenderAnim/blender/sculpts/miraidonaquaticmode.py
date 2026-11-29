# Miraidon's Aquatic Mode: the body of miraidonlowpowermode.py in this mode's pose, on this mode's own export.
#   blender --background --factory-startup --python sculpts/miraidonaquaticmode.py -- <Miraidon-Aquatic-Mode.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("miraidonlowpowermode").miraidon_mode(*args(), "aquatic")
