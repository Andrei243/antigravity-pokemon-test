# Koraidon-Gliding-Build: the body koraidonlimitedbuild.py writes for all four builds, in its gliding pose, on this form's
# own export:  blender --background --factory-startup --python sculpts/koraidonglidingbuild.py -- <Koraidon-Gliding-Build.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("koraidonlimitedbuild").koraidon_build(*args(), "gliding")
