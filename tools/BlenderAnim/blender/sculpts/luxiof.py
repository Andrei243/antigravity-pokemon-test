# The female Luxio: the male's script (luxio.py) through the kit's variant(), with a shorter mane: in her 3D picture the
# lock on the crown ends about three quarters as far from its root as his, and the mane's side locks nine tenths as far;
# nothing else differs. luxio.py takes the two shares as crown and short.
#   blender --background --factory-startup --python sculpts/luxiof.py -- <the export's Luxio+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

variant("luxio", "luxio", *args(), short=0.87, crown=0.73)
