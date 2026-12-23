# The female Luxray: the male's script (luxray.py) through the kit's variant(), with a shorter mane: in her 3D picture the
# great spikes on the crown and behind the ears end about three quarters as far from their roots as his (her tallest ends
# 415 - 33 pixels up where his ends 415), and nothing else differs. luxray.py takes that share as mane.
#   blender --background --factory-startup --python sculpts/luxrayf.py -- <the export's Luxray+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

variant("luxray", "luxray", *args(), mane=0.77)
