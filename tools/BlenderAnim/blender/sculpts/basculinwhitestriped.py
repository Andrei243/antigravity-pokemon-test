# Basculin-White-Striped, a member of basculinbluestriped's family (its tables and function are in basculinbluestriped.py):
#   blender --background --factory-startup --python sculpts/basculinwhitestriped.py -- <the export's Basculin-White-Striped.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("basculinbluestriped").basculin_form(*args(), "White-Striped")
