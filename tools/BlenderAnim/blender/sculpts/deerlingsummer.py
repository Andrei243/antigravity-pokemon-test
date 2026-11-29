# Deerling's seasons (Summer, Autumn, Winter) as its Spring Form (deerling.py, untouched) through the kit's variant():
#   blender --background --factory-startup --python sculpts/deerlingsummer.py -- <Deerling-Summer.glb export> <out.glb>
# The family's table is here; deerlingautumn.py and deerlingwinter.py call seasons() with their own name.
# From the pictures: every season is the spring's fawn with its pink (the hood, the saddle, the ears' outsides, the
# tail) in the season's own tone and the bud behind the crown's flower a darker shade of it; the cream face, belly and
# legs, the yellow flower, ear linings, spots and hem's rim, the dark hooves and the eyes are the same in all four.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

PINK, BUD = "#E99AB2", "#B784BC"         # the base's coat and bud, as deerling.py writes them

SEASONS = {
    #          the coat    the bud
    "Summer": ("#48A02E", "#367F22"),
    "Autumn": ("#EE8E24", "#C8641C"),
    "Winter": ("#9A6C58", "#7A5244"),
}


def seasons(src, out, which):
    coat, bud = SEASONS[which]
    return variant("deerling", "deerling", src, out, recolor={PINK: coat, BUD: bud})


if __name__ == "__main__":
    seasons(*args(), "Summer")
