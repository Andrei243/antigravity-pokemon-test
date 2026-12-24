# Miraidon-Glide-Mode, on miraidondrivemode.py's ride(): its feelers open into two fans of light.
#   blender --background --factory-startup --python sculpts/miraidonglidemode.py -- <the export's Miraidon-Glide-Mode.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("miraidondrivemode").ride(*args(), "glide")
