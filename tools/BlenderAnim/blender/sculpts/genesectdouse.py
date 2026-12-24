# Genesect with each of its four drives, built by genesect.py's own function (no drive: an orange slot), handed the drive's
# three tones, shaded, plain and lit:
#   blender --background --factory-startup --python sculpts/genesectdouse.py -- <the export's Genesect-Douse.glb> <out.glb>
#
# From the pictures: Genesect is the same with each drive; only the drive in its slot on the back of the cannon's
# housing takes the drive's colour (the Douse Drive cyan blue, the Shock Drive a lemon yellow, the Burn Drive red, the
# Chill Drive a cold pale grey). The family's table is DRIVES; the Shock, Burn and Chill call drive() by name.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

DRIVES = {
    "Douse": "#28A8E0",
    "Shock": "#E6DC3A",
    "Burn": "#DC1E26",
    "Chill": "#D2DAE4",
}


def drive(src, out, which):
    tone = [int(DRIVES[which][i:i + 2], 16) for i in (1, 3, 5)]
    mix = lambda f, to: "#" + "".join(f"{int(c + (to - c) * f):02X}" for c in tone)
    sibling("genesect").genesect(src, out, drive=(mix(0.32, 0), DRIVES[which], mix(0.42, 255)))


if __name__ == "__main__":
    drive(*args(), "Douse")
