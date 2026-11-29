# Squawkabilly's Blue, Yellow and White Plumages, built by the kit's variant() from squawkabilly.py (the Green Plumage):
#   blender --background --factory-startup --python sculpts/squawkabillyblueplumage.py -- <the export's Squawkabilly-Blue-Plumage.glb> <out.glb>
#
# From the pictures: the same parrot, its green (and the darker green of the folded wing's coverts) taken by the
# plumage's colour: a strong sky blue, a warm yellow, or for the White Plumage a pale grey (the bib, the flight
# feathers and the white under the tail stay white). The pompadour, beak, eyes and feet are the green bird's.
# The family's table is PLUMAGES; the Yellow and the White call plumage() with their own names.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

q = sibling("squawkabilly")

PLUMAGES = {
    "Blue": {q.GREEN: "#2E8CD2", q.DEEP: "#2270B2"},
    "Yellow": {q.GREEN: "#F0CE2E", q.DEEP: "#D6AE1E"},
    "White": {q.GREEN: "#C9CDD6", q.DEEP: "#AEB3BF"},
}


def plumage(src, out, which):
    variant("squawkabilly", "squawkabilly", src, out, recolor=PLUMAGES[which])


if __name__ == "__main__":
    plumage(*args(), "Blue")
