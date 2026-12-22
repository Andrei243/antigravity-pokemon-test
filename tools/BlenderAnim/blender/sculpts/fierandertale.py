# Fierander's Tale Form (plan 46 · CP12a, the smith of the hearth's tale): Fierander's own sculpt (fierander.py on
# furnander.py's hearth, untouched, run whole through variant()) at the forge's heat:
#   blender --background --factory-startup --python sculpts/fierandertale.py -- <the export's Fierander-Tale.glb> <out.glb>
#
# The brief (CP12a): its cracks white-hot and its iron red-hot and glowing. So: the orange cracks turned white-hot,
# their gold hearts near white, the vents' fire and the hammer's face pale with heat, and every plate, band and rivet
# of iron red-hot. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the
# species' skeleton unchanged.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

RECOLOR = {
    "#E8661A": "#FFC85A",      # the cracks' rim, white-hot
    "#F8BC2A": "#FFF5D6",      # their heart
    "#F07A22": "#FFE7A6",      # the vents' fire and the hammer's face
    "#FF8A2A": "#FFF0BE",      # and their light
    "#80848C": "#B0452C",      # the iron red-hot
    "#5E6168": "#80301F",
    "#AEB2BA": "#F07C40",      # the rivets brightest
}

if __name__ == "__main__":
    src, out = args()
    variant("fierander", None, src, out, recolor=RECOLOR)
