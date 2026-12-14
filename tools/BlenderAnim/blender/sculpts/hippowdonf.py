# The female Hippowdon: the male's script (hippowdon.py, untouched) through the kit's variant(), his colours turned
# about as her picture has them: where his hide is sand yellow hers is a pale blue grey. The dark grey of the back,
# the mouth, the teeth, the holes, the nails and the eyes are his, and so are the shapes.
#   blender --background --factory-startup --python sculpts/hippowdonf.py -- <the export's Hippowdon+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

YELLOW = "#D6B24E"            # his hide, as he writes it
HIDE = "#8A9CAD"              # hers: her picture's lit blue grey, held to his script's share of his picture's light

variant("hippowdon", None, *args(), recolor={YELLOW: HIDE})
