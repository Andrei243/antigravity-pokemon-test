# The female Gyarados: her male's own function (gyarados.py) with her white barbels where his are blue (her picture's are
# a pale grey-white); nothing else differs.
#   blender --background --factory-startup --python sculpts/gyaradosf.py -- <the export's Gyarados+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("gyarados").gyarados(*args(), barbel="#D6DBDE")
