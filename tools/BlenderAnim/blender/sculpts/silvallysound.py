# Silvally carrying its Sound Memory: silvallyfighting.py's memory(), where the family's table of colours is.
#   blender --background --factory-startup --python sculpts/silvallysound.py -- <export's Silvally-Sound.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("silvallyfighting").memory(*args(), "sound")
