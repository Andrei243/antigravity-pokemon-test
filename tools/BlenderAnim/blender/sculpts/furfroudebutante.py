# Furfrou in its Debutante Trim, on furfrouheart.py's trim(): a wide pale sun hat with a yellow bow, two long white ringlets, a yellow bib and socks.
#   blender --background --factory-startup --python sculpts/furfroudebutante.py -- <the export's Furfrou-Debutante.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trim(*args(), "Debutante")
