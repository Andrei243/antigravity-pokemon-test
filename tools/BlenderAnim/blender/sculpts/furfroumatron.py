# Furfrou in its Matron Trim, on furfrouheart.py's trim(): a pink cap with a peak and white pom-poms, long white ears with pink ends, a pink ball of a tail.
#   blender --background --factory-startup --python sculpts/furfroumatron.py -- <the export's Furfrou-Matron.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("furfrouheart").trim(*args(), "Matron")
