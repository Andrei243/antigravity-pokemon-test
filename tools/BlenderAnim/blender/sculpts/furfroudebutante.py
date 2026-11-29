# Furfrou in its Debutante Trim (sculptkit.py), built by furfrouheart.py's trimmed(), which says what the trim is:
#   blender --background --factory-startup --python sculpts/furfroudebutante.py -- <the export's Furfrou-Debutante.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trimmed(*args(), "Debutante")
