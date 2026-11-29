# Koraidon-Swimming-Build: the body koraidonlimitedbuild.py writes for all four builds, in its swimming pose, on this form's
# own export:  blender --background --factory-startup --python sculpts/koraidonswimmingbuild.py -- <Koraidon-Swimming-Build.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("koraidonlimitedbuild").koraidon_build(*args(), "swimming")
