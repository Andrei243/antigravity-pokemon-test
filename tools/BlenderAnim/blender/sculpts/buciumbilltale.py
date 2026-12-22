# Buciumbill's Tale Form (plan 46 · CP12a, the alphorn's call): Buciumbill's own sculpt (buciumbill.py, untouched, run through
# variant() with colours of its own) with the tale's light:
#   blender --background --factory-startup --python sculpts/buciumbilltale.py -- <the export's Buciumbill-Tale.glb> <out.glb>
#
# The brief (CP12a): its horn in a ring of light, its mantle and crest violet. So: the slate mantle, wings and tail turned
# violet, the curls of the crest violet and lilac with deep violet among them, the long flight feathers a violet darker still,
# and a ring of light standing round the horn's bell with a thinner one before it, as the call goes out. The face and eyes are
# the base's to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args, torus

PAL = dict(slate="#8A6CC6", slatelt="#AC92DE", slatedk="#66499F", curl="#9273CE", curllt="#BCA4EA", curldk="#684AA2", dark="#4F3480", darklt="#7455AE", quill="#553A92", quilllt="#7A5CB8", quilldk="#38246A")
LIGHT = "#B48CFF"


def own(k):
    b = k.bell
    k.add("talering", torus(b["at"] - b["way"] * 0.02, b["way"], b["size"] * 1.38, 0.0125, seg=64, rseg=12), LIGHT, "head", fuse=False, glow=LIGHT)
    k.add("talering2", torus(b["at"] + b["way"] * 0.05, b["way"], b["size"] * 1.02, 0.007, seg=56, rseg=10), LIGHT, "head", fuse=False, glow=LIGHT)


if __name__ == "__main__":
    src, out = args()
    variant("buciumbill", "buciumbill", src, out, own=own, pal=PAL)
