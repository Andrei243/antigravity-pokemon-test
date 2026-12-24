# Furfrou in its Kabuki Trim, on furfrouheart.py's trim(): a red wig over a white mane, long striped ears, a fan of a tail.
#   blender --background --factory-startup --python sculpts/furfroukabuki.py -- <the export's Furfrou-Kabuki.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trim(*args(), "Kabuki")
