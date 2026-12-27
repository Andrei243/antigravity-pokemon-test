# The female Mimicedar: the male's script (mimicedar.py) by its own function, asked for a smaller crown on her head: SMALL
# of his each way about the same foot, its leaves as many fewer. The crowns on her boughs are his, and nothing else differs.
#   blender --background --factory-startup --python sculpts/mimicedarf.py -- <the export's Mimicedar+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

SMALL = 0.64


if __name__ == "__main__":
    sibling("mimicedar").mimicedar(*args(), crown_=SMALL)
