# Gastrodon (the East Sea's, green and blue) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gastrodoneast.py -- <the export's Gastrodon-East.glb> <out.glb>
# The West Sea's function (gastrodon.py) with form="East": the same reared slug, yellow lines and three eyes, green over blue; its
# ears are broad leaves swept out and back to a point, it has no feelers and no knobs, and three yellow frills run down its back
# with small blue spots between them, as its own 3D picture has it.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("gastrodon").gastrodon(*args(), form="East")
