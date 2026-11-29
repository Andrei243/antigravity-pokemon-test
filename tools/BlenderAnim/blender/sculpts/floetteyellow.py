# Floette's flower colours (plan 48): Floette in its Yellow, Orange, Blue and White Flowers, through the kit's
# variant() on floette.py (the Red Flower, function floette), which is not touched:
#   blender --background --factory-startup --python sculpts/floetteyellow.py -- <the export's Floette-Yellow.glb> <out.glb>
#
# The family's table is here; floetteorange.py, floetteblue.py and floettewhite.py call flower_form() with their own
# name. From the pictures only the flower it holds changes: its five cupped petals (flabébé.py's RED, which floette.py
# lays through fb.flower) and the darker hub under them (RED_BACK). The pale green sepal and leaf, the lime stem, the
# stamens' yellow balls, the sprite's white, teal and puffs are the same in every colour.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

BASE_PETAL, BASE_HUB = "#E2404C", "#B42C38"     # flabébé.py's RED and RED_BACK, as floette.py's flower takes them

# a form's petals and the hub under them, from its 3D picture (the main tone first)
FLOWERS = {
    "Yellow": ("#F6D670", "#E0B650"),
    "Orange": ("#F08A2A", "#D26A1C"),
    "Blue":   ("#1A5AC4", "#144494"),
    "White":  ("#F0ECDA", "#D4CEB8"),
}


def flower_form(src, out, which):
    petal, hub = FLOWERS[which]
    return variant("floette", "floette", src, out, recolor={BASE_PETAL: petal, BASE_HUB: hub})


if __name__ == "__main__":
    flower_form(*args(), "Yellow")
