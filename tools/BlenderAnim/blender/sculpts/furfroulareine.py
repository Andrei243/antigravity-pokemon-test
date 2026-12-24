# Furfrou in its La-Reine Trim, on furfrouheart.py's trim(): a great smooth ball of white hair with a blue roll at the front, ears like ringlets striped in blue.
#   blender --background --factory-startup --python sculpts/furfroulareine.py -- <the export's Furfrou-La-Reine.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trim(*args(), "La-Reine")
