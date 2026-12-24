# Ogerpon in the Cornerstone Mask, on ogerponwellspringmask.py's masked() (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ogerponcornerstonemask.py -- <Ogerpon-Cornerstone-Mask.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("ogerponwellspringmask").masked(*args(), "Cornerstone")
