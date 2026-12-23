# The female Ratchisel: the male's script (ratchisel.py, untouched) through the kit's variant(), with shorter whiskers:
# the same three dark whiskers a side from the same root on the muzzle, as thick as his and SHORT of his length.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/ratchiself.py -- <the export's Ratchisel+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

ra = sibling("ratchisel")
SHORT = 0.6                    # her whiskers' length, of his


def whiskers(k):
    # his calls (ratchisel.py), her length; his head has been grown by the time these are laid, so they are grown here
    for i, d in enumerate(((1, -0.12, 0.3), (1, -0.05, 0.0), (1, 0.0, -0.32))):
        ra.r.whisker(k, (0.066, -0.455, 0.305 + 0.008 * (1 - i)), d, 0.1 * SHORT, 0.0062, ra.WHISKER, name=f"whisker{i}")
    for p in k.parts:
        if p["name"].startswith("whisker"):
            p["V"] = ra.PIVOT + (p["V"] - ra.PIVOT) * ra.BIG


if __name__ == "__main__":
    variant("ratchisel", "ratchisel", *args(), skip=("whisker*",), own=whiskers)
