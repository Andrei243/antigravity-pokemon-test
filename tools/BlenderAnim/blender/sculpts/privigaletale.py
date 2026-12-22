# Privigale's Tale Form (plan 46 · CP12a, the nightingale singing at the Ielele's night dance): Privigale's own
# sculpt (privigale.py, untouched, run through variant()) by moonlight:
#   blender --background --factory-startup --python sculpts/privigaletale.py -- <the export's Privigale-Tale.glb> <out.glb>
#
# The brief (CP12a): violet, with glowing moonlight feathers. So: its russet gone violet and plum, its dark bands a
# night indigo, and its silver feathers (the train's, the wings' tips, the ruff's tufts) a pale lilac moonlight that
# glows. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export is the base's
# skeleton set 0.118 higher (the game's sculpt of the form hovers), so the whole body is raised with it (lift).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, srgb

t = sibling("taleform")
pv = sibling("privigale")

MOON, MOONBAND = "#C8BEF2", "#9C8ED8"
RECOLOR = {
    pv.BROWN: "#6A5084",
    pv.RUF: "#8856BA",
    pv.DARK: "#362A56",
    pv.SILVER: MOON,
    pv.SILVERBAND: MOONBAND,
    pv.RUFF: "#E4DEFA",
}


def own(k):
    t.lift(k, 0.118)
    moon = srgb(MOON)
    for p in k.parts:
        c = np.asarray(p["color"], float)
        if not p["fuse"] and c.ndim == 1 and np.abs(c[:3] - moon).max() < 2e-3:
            p["glow"] = MOON


if __name__ == "__main__":
    src, out = args()
    variant("privigale", "privigale", src, out, recolor=RECOLOR, own=own)
