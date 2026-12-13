# The female Aipom: the male's script (aipom.py, untouched) through the kit's variant(), with a taller cowlick. The
# hint says hers is shorter, but her picture has it taller: its middle spike stands about 1.8 times as high over the
# crown as his and the two beside it about 1.5 times. Built a little under that (1.7 and 1.4), on the same roots and
# widths. Nothing else differs.
#   blender --background --factory-startup --python sculpts/aipomf.py -- <the export's Aipom+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, blade, args

PURPLE = "#B286CF"    # his (aipom.py builds as it is read, so his numbers are written here)
CROWN = 0.63          # the head's top (its centre 0.5 + its radius 0.13)
HIS = [(0.0, 0.73, 0.0, 0.03), (0.03, 0.69, 0.03, 0.022), (-0.03, 0.69, -0.03, 0.022)]   # x, top, lean, radius
TALLER = (1.7, 1.4, 1.4)


def cowlick(k):
    for i, ((x, top, lean, r), f) in enumerate(zip(HIS, TALLER)):
        top = CROWN + (top - CROWN) * f
        k.add(f"tuft{i}", blade([(x * 0.6, 0.0, 0.6), (x * 0.9 + lean * 0.4, 0.01, top - 0.06), (x + lean, 0.02, top)],
                                [r, r * 0.55, 0.003], (0, 1, 0), 0.55), PURPLE, "head")


variant("aipom", None, *args(), skip=("tuft*",), own=cowlick)
