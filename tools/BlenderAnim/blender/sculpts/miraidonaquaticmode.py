# Miraidon-Aquatic-Mode, on miraidondrivemode.py's ride(): its rings of light laid flat on the water.
#   blender --background --factory-startup --python sculpts/miraidonaquaticmode.py -- <the export's Miraidon-Aquatic-Mode.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("miraidondrivemode").ride(*args(), "aquatic")
