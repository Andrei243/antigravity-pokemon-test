# Deoxys-Defense: the forme built by deoxysattack.py's forme() on its own export (the design is told there).
#   blender --background --factory-startup --python sculpts/deoxysdefense.py -- <the export's Deoxys-Defense.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("deoxysattack").forme(*args(), "defense")
