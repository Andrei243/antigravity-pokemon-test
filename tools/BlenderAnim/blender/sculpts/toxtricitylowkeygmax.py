# Toxtricity-Low-Key-Gmax sculpted on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/toxtricitylowkeygmax.py -- <the export's .glb> <out.glb>
#
# The games draw the Low Key Form's Gigantamax form exactly as the Amped Form's (its two pictures are the same
# design), so this is toxtricityampedgmax.py's build on this form's own export.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

amped = sibling("toxtricityampedgmax")

if __name__ == "__main__":
    amped.toxtricity_gmax(*args())
