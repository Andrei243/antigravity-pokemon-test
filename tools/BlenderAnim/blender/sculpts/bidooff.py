# The female Bidoof: the male's script (bidoof.py, untouched) through the kit's variant(), with one tuft fewer on her
# tail. His tail is a clover of three lobes on the back of the rump (bidoof.py's tail0 on top, tail1 and tail2 below
# it on either side). In the two pictures, seen from the front over the head, his tail shows a lobe low on the right
# of the picture that hers lacks; on the model that is the lower lobe at +x (her left, the right of a front view),
# tail1, which she leaves out, keeping the top lobe and tail2. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/bidooff.py -- <the export's Bidoof+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

variant("bidoof", None, *args(), skip=("tail1",))
