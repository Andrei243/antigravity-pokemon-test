# The female Xatu: the male's script (xatu.py) with one stripe fewer on her back, two where he has three, as her picture has
# it. Nothing else differs.
#   blender --background --factory-startup --python sculpts/xatuf.py -- <the export's Xatu+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("xatu", "xatu", *args(), bars=2)
