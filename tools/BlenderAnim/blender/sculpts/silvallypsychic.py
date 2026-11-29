# Silvally carrying its Psychic Memory: silvallyfighting.py's memory(), where the family's table of colours is.
#   blender --background --factory-startup --python sculpts/silvallypsychic.py -- <export's Silvally-Psychic.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("silvallyfighting").memory(*args(), "psychic")
