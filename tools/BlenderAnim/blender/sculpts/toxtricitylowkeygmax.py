# Gigantamax Toxtricity in its Low Key Form: the pictures of the two forms are one design, so this is toxtricityampedgmax.py's
# build on this form's own export.
#   blender --background --factory-startup --python sculpts/toxtricitylowkeygmax.py -- <the export's Toxtricity-Low-Key-Gmax.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("toxtricityampedgmax").toxtricityampedgmax(*args())
