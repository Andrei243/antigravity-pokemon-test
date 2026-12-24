# Furfrou in its Dandy Trim, on furfrouheart.py's trim(): a white top hat with a green band, a green tie and cuffs, a green spool of a tail.
#   blender --background --factory-startup --python sculpts/furfroudandy.py -- <the export's Furfrou-Dandy.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trim(*args(), "Dandy")
