# Silvally carrying its Poison Memory: silvallyfighting.py's memory(), where the family's table of colours is.
#   blender --background --factory-startup --python sculpts/silvallypoison.py -- <export's Silvally-Poison.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("silvallyfighting").memory(*args(), "poison")
