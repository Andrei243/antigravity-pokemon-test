# Koraidon-Limited-Build, on koraidonsprintingbuild.py's ride(): standing on four legs, the front tyre folded at its throat and the plume in a small coil.
#   blender --background --factory-startup --python sculpts/koraidonlimitedbuild.py -- <the export's Koraidon-Limited-Build.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("koraidonsprintingbuild").ride(*args(), "limited")
