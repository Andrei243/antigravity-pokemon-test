# Furfrou in its Star Trim, on furfrouheart.py's trim(): a crown swept back in spikes, a blue star on the brow and the tail, blue rolls at the ears' ends.
#   blender --background --factory-startup --python sculpts/furfroustar.py -- <the export's Furfrou-Star.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trim(*args(), "Star")
