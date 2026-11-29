# Calyrex's Shadow Rider sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calyrexshadow.py -- <the export's Calyrex-Shadow.glb> <out.glb>
#
# A rider, as calyrexice.py's (whose riding(), cape, legs and reins it calls): the form's skeleton is Spectrier's to
# the digit, so the horse IS spectrier.py's model built by its own function, and Calyrex sits on its back, built by
# calyrex.py's own function through the seat. Neither script is touched.
#
# From the two pictures, largest mass first (shares of the form's height; the pictures', then this build's):
#   1. Spectrier whole, its long wavy purple mane and lilac tail (the pictures stride it; the skeleton stands it);
#   2. Calyrex's bulb over the horse's back, the same clear teal as the Ice Rider's, 0.34 of the height across
#      against the trunk's 0.7 (0.37 here); the king leans forward over the horse's neck, its face just behind the
#      mane (leaned 15 degrees here, the bulb over the withers);
#   3. the cape of feathers fanning back from its waist, pale with deep blue tips, as the Ice Rider's;
#   4. the reins, dark blue, from the horse's mouth over the mane to the king's hands;
#   5. its thin pale legs astride down the horse's black flanks.
# Kept of the base to the digit: the face, the eyes and their five states, the cap, sepals, collar, body and arms.
# Left out: the base's skirt (the cape is it) and its legs; the purple smoke the pictures trail off the hooves (a
# drawn effect).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

ci = sibling("calyrexice")


def own_shadow(seat, host, T):
    ci.cape(seat, T)
    ci.legs_astride(seat, T, [None, (0.078, 0.03, 0.605), (0.12, 0.0, 0.52), (0.126, -0.01, 0.42),
                              (0.116, -0.015, 0.35)])
    ci.reins(seat, T, (0.04, -0.49, 0.585), [(0.078, -0.42, 0.62), (0.13, -0.3, 0.645), (0.128, -0.18, 0.655),
                                              (0.085, -0.07, 0.7)])


def calyrexshadow(src, out):
    ci.riding("spectrier", "spectrier", src, out, 0.68, (0.0, 0.05, 0.67), 10.0, own_shadow,
              recolor={"#215E4C": ci.BULB_RIDING})


if __name__ == "__main__":
    calyrexshadow(*args())
