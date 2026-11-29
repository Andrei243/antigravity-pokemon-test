# Furfrou in its Diamond Trim (sculptkit.py), built by furfrouheart.py's trimmed(), which says what the trim is:
#   blender --background --factory-startup --python sculpts/furfroudiamond.py -- <the export's Furfrou-Diamond.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trimmed(*args(), "Diamond")
