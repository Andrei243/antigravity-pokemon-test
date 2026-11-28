# Tramvaior sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py), grown from
# Tramvaiel's frame (sculpts/tramvaiel.py, tram(..., grown=True)):
#   blender --background --factory-startup --python sculpts/tramvaior.py -- <the export's Tramvaior.glb> <out.glb>
#
# The design (Carpathia No. 10200, the City Line Pokemon; picture 10200-Tramvaior.jpg): Tramvaiel grown into an old
# articulated city tram. The front car keeps the line's face (the same window eyes, now with amber irises and dark
# brows whose inner ends sit low, a hard-working look; the same lamp of a nose and smile) and adds two glowing
# headlamps, a grille, a steel fender with its plate under the bumper; its windows and door glow yellow. Behind it a
# ribbed dark bellows on the tail bone and a second car with five glowing windows a side, its own smaller
# pantograph, rear window and tail lamps. The picture's sparks are dropped.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("tramvaiel").tram(*args(), grown=True)
