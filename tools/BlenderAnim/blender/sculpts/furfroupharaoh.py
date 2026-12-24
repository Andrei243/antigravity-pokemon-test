# Furfrou in its Pharaoh Trim, on furfrouheart.py's trim(): a tall striped headdress with a blue curl, long ears barred in blue.
#   blender --background --factory-startup --python sculpts/furfroupharaoh.py -- <the export's Furfrou-Pharaoh.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trim(*args(), "Pharaoh")
