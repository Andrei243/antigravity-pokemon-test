# Castform-Rainy sculpted on the skeleton and clips of the game's own export of it, by castformsunny.py's
# castform_weather(), which holds the face the three weathers share and each one's own mass (sculptkit.py):
#   blender --background --factory-startup --python sculpts/castformrainy.py -- <the export's Castform-Rainy.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

sibling("castformsunny").castform_weather(*args(), "rainy")
