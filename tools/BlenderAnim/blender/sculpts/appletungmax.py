# Appletun's Gigantamax form, which the games draw exactly as Flapple's (its two pictures are the same design): the
# same build on Appletun-Gmax's own export (its skeleton, its clips, its name) (sculptkit.py):
#   blender --background --factory-startup --python sculpts/appletungmax.py -- <Appletun-Gmax.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    src, out_path = args()
    sibling("flapplegmax").flapplegmax(src, out_path)
