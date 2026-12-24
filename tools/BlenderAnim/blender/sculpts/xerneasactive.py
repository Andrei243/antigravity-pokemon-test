# Xerneas's Active Mode, built by xerneas.py's own function with its active argument:
#   blender --background --factory-startup --python sculpts/xerneasactive.py -- <the export's Xerneas-Active.glb> <out.glb>
#
# From the pictures: the Neutral Mode's pale blue antlers turn a cream-gold, each tine lit in colours of its own; the
# light that edges the chest, the legs and the brow takes the same cream. Body, head and eyes unchanged.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("xerneas").xerneas(*args(), active=True)
