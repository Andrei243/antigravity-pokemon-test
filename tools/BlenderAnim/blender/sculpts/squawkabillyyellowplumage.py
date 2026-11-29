# Squawkabilly-Yellow-Plumage, a member of squawkabillyblueplumage's family (its tables and function are in squawkabillyblueplumage.py):
#   blender --background --factory-startup --python sculpts/squawkabillyyellowplumage.py -- <the export's Squawkabilly-Yellow-Plumage.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("squawkabillyblueplumage").plumage(*args(), "Yellow")
