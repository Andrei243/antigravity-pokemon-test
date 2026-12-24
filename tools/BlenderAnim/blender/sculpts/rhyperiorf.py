# The female Rhyperior: the male's script (rhyperior.py) with a smaller upper horn: in her picture the pale horn over the
# drill is about three quarters as long as his and a little narrower at its foot. Nothing else differs.
#   blender --background --factory-startup --python sculpts/rhyperiorf.py -- <the export's Rhyperior+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("rhyperior", "rhyperior", *args(), horn=(0.75, 0.86))
