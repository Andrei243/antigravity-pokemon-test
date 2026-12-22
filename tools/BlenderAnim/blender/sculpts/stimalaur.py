# Stimalaur (Carpathia No. 10182, Dragon/Water) sculpted on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/stimalaur.py -- <the export's Stimalaur.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10182-Stimalaur.jpg): Stimara grown great, on the same line from
# snout to tail; its horns branched into a crown of pale ice, brows and frill of the same; two whiskers as long as its neck;
# a beard of mist hung in waving locks; dark flecks down its back; its fins paler and greater, the tail's a veil that curls
# over; a still, slitted eye. The wisps drawn drifting off it are left out.
# Grown from stimara.py's lake_dragon with great=True (great_parts, ANTLER, add_fan there): one frame for the line.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("stimara").lake_dragon(*args(), great=True)
