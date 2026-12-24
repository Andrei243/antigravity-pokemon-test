# Genesect with each of its four drives, built by the kit's variant() from genesect.py (no drive: an orange slot), which
# builds under its `if __name__ == "__main__":` (function=None: its src and out are this run's command line):
#   blender --background --factory-startup --python sculpts/genesectdouse.py -- <the export's Genesect-Douse.glb> <out.glb>
#
# From the pictures: Genesect is the same with each drive; only the drive in its slot on the back of the cannon's
# housing takes the drive's colour (the Douse Drive cyan blue, the Shock Drive a lemon yellow, the Burn Drive red, the
# Chill Drive a cold pale grey). The family's table is DRIVES; the Shock, Burn and Chill call drive() by name.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

g = sibling("genesect_first")

DRIVES = {
    "Douse": "#28A8E0",
    "Shock": "#E6DC3A",
    "Burn": "#DC1E26",
    "Chill": "#D2DAE4",
}


def drive(src, out, which):
    variant("genesect_first", None, src, out, recolor={g.DRIVE: DRIVES[which]})


if __name__ == "__main__":
    drive(*args(), "Douse")
