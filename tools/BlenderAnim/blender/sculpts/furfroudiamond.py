# Furfrou in its Diamond Trim, on furfrouheart.py's trim(): a tall crown of puffs, an orange diamond on the brow and the tail, the hind quarters all orange fluff.
#   blender --background --factory-startup --python sculpts/furfroudiamond.py -- <the export's Furfrou-Diamond.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trim(*args(), "Diamond")
