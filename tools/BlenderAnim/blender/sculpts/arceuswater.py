# Arceus holding its Water plate: arceusfighting.py's plate(), where the family's table of colours is.
#   blender --background --factory-startup --python sculpts/arceuswater.py -- <export's Arceus-Water.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("arceusfighting").plate(*args(), "water")
