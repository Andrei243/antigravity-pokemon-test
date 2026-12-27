# The female Volcamel: the male's script (volcamel.py) with the larger humps his forebear's female has: her two lesser cones
# stand HUMPS as high over the hide as his, a little wider at the crater and the foot, so that her back is a ridge of three where his is one
# peak between two foothills. The middle one, the new one, is his, and nothing else differs.
#   blender --background --factory-startup --python sculpts/volcamelf.py -- <the export's Volcamel+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

HUMPS = 1.32

if __name__ == "__main__":
    sibling("volcamel").volcamel(*args(), humps=HUMPS)
