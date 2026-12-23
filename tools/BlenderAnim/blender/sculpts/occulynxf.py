# The female Occulynx: the cat of the drawing, white marked navy (occulynx.py's own shapes in its other coat; the male is
# navy marked white). Nothing else differs.
#   blender --background --factory-startup --python sculpts/occulynxf.py -- <the export's Occulynx+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args


if __name__ == "__main__":
    sibling("occulynx").occulynx(*args(), look="female")
