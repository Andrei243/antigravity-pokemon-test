# Koraidon-Gliding-Build, on koraidonsprintingbuild.py's ride(): its plume open in two wings.
#   blender --background --factory-startup --python sculpts/koraidonglidingbuild.py -- <the export's Koraidon-Gliding-Build.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("koraidonsprintingbuild").ride(*args(), "gliding")
