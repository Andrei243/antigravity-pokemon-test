# Stimalaur (Carpathia No. 10182, Dragon/Water) sculpted on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/stimalaur.py -- <the export's Stimalaur.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10182-Stimalaur.jpg): Stimara grown great, the same long body
# on four short bent legs, the same S of a neck, silver plates and white jaw, deep teal with dark spots along the
# back; its fins grown longer and paler aqua (the mane, the spine's, the elbows' and the tail's broad fan); a crown of
# pale ice-blue horns in place of the grey buds; a long beard of mist in separate locks under the chin and jaw; two
# short barbels from the snout; pale still eyes. The mist and the long whiskers drawn trailing are left out or short.
# Grown from stimara.py's lake_dragon with great=True: one frame for the line.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("stimara").lake_dragon(*args(), great=True)
