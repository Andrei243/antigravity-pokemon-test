# Flabébé's flower colours (plan 48): Flabébé in its Yellow, Orange, Blue and White Flowers, through the kit's
# variant() on flabébé.py (the Red Flower, function flabebe), which is not touched:
#   blender --background --factory-startup --python sculpts/flabébéyellow.py -- <the export's Flabébé-Yellow.glb> <out.glb>
#
# The family's table is here; flabébéorange.py, flabébéblue.py and flabébéwhite.py call flower_form() with their
# own name. From the pictures only the flower changes: its five petals (the base's RED) and the darker hub under
# them (RED_BACK). The raised yellow heart, the stamens' balls, the stalk it hugs, the crown of puffs, the white
# sprite, its red blush, the stem and leaves are the same in every colour, so nothing else is swapped (the blush,
# BLUSH, is its own colour in the base and stays).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

BASE_PETAL, BASE_HUB = "#E2404C", "#B42C38"     # flabébé.py's RED and RED_BACK

# a form's petals and the hub under them, from its 3D picture (the main tone first)
FLOWERS = {
    "Yellow": ("#F7DC64", "#E6C04C"),
    "Orange": ("#F2922C", "#D8701E"),
    "Blue":   ("#1E5CC6", "#164496"),
    "White":  ("#F2F0E2", "#D6D2BE"),
}


def flower_form(src, out, which):
    petal, hub = FLOWERS[which]
    return variant("flabébé", "flabebe", src, out, recolor={BASE_PETAL: petal, BASE_HUB: hub})


if __name__ == "__main__":
    flower_form(*args(), "Yellow")
