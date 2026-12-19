# Strigoion's Tale Form (plan 46 · CP12a, the strigoi rising at night): Strigoion's own sculpt (strigoion.py,
# untouched, run through variant()) in its night cloak:
#   blender --background --factory-startup --python sculpts/strigoiontale.py -- <the export's Strigoion-Tale.glb> <out.glb>
#
# The brief (CP12a): a great cape spread like a bat's wings, lined in blood red, with a high collar behind its head.
# So: its grey homespun gone a near-black violet, its robe a dark wine and its sleeves a dusk violet, and from each
# shoulder a cape of four tattered fronds spread out and down, each with a shorter red lining over its inner face,
# and a high pointed collar standing up behind the hood on each side. The face and eyes are the base's to the digit
# (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, unit, outward

t = sibling("taleform")
sg = sibling("strigoion")
sa = sibling("strigoias")
lu = sibling("lupling")

CAPE, LINING = "#221A28", "#80203E"
RECOLOR = {
    sg.CLOAK: CAPE,
    sg.CLOAK_DARK: "#16111C",
    sg.ROBE: "#6E2846",
    sg.SLEEVE: "#684C82",
    sg.MIST: "#2E2434",
    sg.MIST_LIGHT: "#5A4A66",
}


def own(k):
    for side in (1, -1):
        sh = np.array((0.1 * side, 0.05, 0.64))
        for j, (x, z, w) in enumerate(((0.36, 0.84, 0.07), (0.42, 0.66, 0.08), (0.38, 0.48, 0.075),
                                       (0.28, 0.34, 0.065))):
            tip = np.array((x * side, 0.11, z))
            out = unit(0.1 * side, 1, 0.05)
            k.add(f"tcape{'RL'[side < 0]}{j}", sa.tatter(sh, tip, w, 0.012, out, f=0.3), CAPE, "head", fuse=False,
                  surface="cloth")
            mid = sh + (tip - sh) * 0.78 + np.array((0, -0.012, 0))
            k.add(f"tlining{'RL'[side < 0]}{j}", sa.tatter(sh + (0, -0.012, 0), mid, w * 0.62, 0.01, out, f=0.3),
                  LINING, "head", fuse=False, surface="cloth")
        # the high collar behind the hood
        base = np.array((0.07 * side, 0.06, 0.66))
        k.add(f"tcollar{'RL'[side < 0]}", lu.spike(base, (0.45 * side, 0.25, 1), 0.2, 0.075, 0.016), CAPE, "head",
              fuse=False, surface="cloth")


if __name__ == "__main__":
    src, out = args()
    variant("strigoion", "strigoion", src, out, recolor=RECOLOR, own=own)
