# Florges's flower colours (plan 48): Florges in its Yellow, Orange, Blue and White Flowers, through the kit's
# variant() on florges.py (the Red Flower, function florges), which is not touched:
#   blender --background --factory-startup --python sculpts/florgesyellow.py -- <the export's Florges-Yellow.glb> <out.glb>
#
# The family's table is here; florgesorange.py, florgesblue.py and florgeswhite.py call flower_form() with their own
# name. From the pictures the whole wreath takes the flower's colours, and nothing else does (the teal body, leaves
# and strands, the black collar, the white face and arms, the green lids are the same in every colour): the wreath's
# flowers (WREATH) and the mass behind them (WREATH_BACK), the small five-petalled flowers on its front (SMALL_YELLOW
# in the red form) and the four-petalled ones (SMALL_PINK), the strands and clusters of buds at its sides (LILAC) and
# the last bud of each strand (LILAC_PALE). Every one of them is a colour of its own in florges.py, so a recolour
# reaches them alone.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

# florges.py's colours, in the order of each row below
BASE = ("#E24858", "#CE3E4E", "#F6D65A", "#F7BCD0", "#C48ACC", "#E2B2E2")

# a form's wreath, wreath behind, five-petalled flowers, four-petalled flowers, buds, last buds: from its 3D picture
FLOWERS = {
    "Yellow": ("#F2D35C", "#DCB846", "#B2D43A", "#F2AE78", "#F4EED4", "#F2AE62"),
    "Orange": ("#EE8A28", "#D26E18", "#8C3C9E", "#F6F2E4", "#F4B496", "#F6E8D4"),
    "Blue":   ("#1E5CC6", "#164A9E", "#F2A04A", "#A6DCF0", "#36C0DA", "#C0EAF2"),
    "White":  ("#F2EED8", "#DAD4BC", "#3AB2E6", "#F4B2C6", "#F6F2E6", "#F4B2C6"),
}


def flower_form(src, out, which):
    return variant("florges", "florges", src, out, recolor=dict(zip(BASE, FLOWERS[which])))


if __name__ == "__main__":
    flower_form(*args(), "Yellow")
