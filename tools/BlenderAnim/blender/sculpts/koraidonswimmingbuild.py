# Koraidon-Swimming-Build, on koraidonsprintingbuild.py's ride(): its tyres laid flat for floats.
#   blender --background --factory-startup --python sculpts/koraidonswimmingbuild.py -- <the export's Koraidon-Swimming-Build.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("koraidonsprintingbuild").ride(*args(), "swimming")
