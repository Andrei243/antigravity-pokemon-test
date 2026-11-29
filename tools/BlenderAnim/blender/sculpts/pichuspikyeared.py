# Pichu-Spiky-Eared as Pichu's own script with the form's one change laid on its kit just before it is meshed
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pichuspikyeared.py -- <the export's Pichu-Spiky-Eared.glb> <out.glb>
#
# The design, from its drawing (the form has no 3D picture): Pichu as it is, the same body, face and ears, with the
# black tip of its left ear (the model's -X, where earL is; the viewer's right in the drawing) broken into a tuft of
# three black spikes, the middle one the tallest. The drawing's open mouth and raised paw are its action, not the
# form: Pichu's own face and stance are kept to the digit (its KIT: eyes.* lines are the base's).
# pichu.py builds as it is read, so the spikes go in by wrapping Kit.build (its first call is the body's).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, slab, sibling

INK = "#1E2330"                            # the ear's own black (pichu.py)

# The ear's frame, as pichu.py lays its ears (EO the root, A along the ear, B across toward its outer edge), taken to
# the left ear at -X as the kit mirrors it
ET = math.radians(42)
A = np.array([math.sin(ET), 0.03, math.cos(ET)]); A /= np.linalg.norm(A)
B0 = np.array([math.cos(ET), 0, -math.sin(ET)])
N0 = np.array([0, -1.0, 0])
PH = math.radians(10)
B = math.cos(PH) * B0 - math.sin(PH) * N0
B -= A * np.dot(B, A); B /= np.linalg.norm(B)
EO = np.array([0.086, 0.012, 0.46])
M = np.array([-1.0, 1, 1])

# The tuft, in the ear's own (along, across) coordinates: it starts inside the black tip (the ear ends at some 0.29 to
# 0.31 along), past the yellow root's jagged edge, and breaks out into three spikes, the inner one short, the middle
# one tallest, the outer one rising from the ear's sharp outer corner, the tips turned some 20 degrees up from the ear's own line, as the drawing stands them
TUFT = [(0.235, -0.088), (0.27, -0.094), (0.336, -0.1), (0.306, -0.046), (0.378, -0.036), (0.318, 0.03),
        (0.364, 0.052), (0.298, 0.098), (0.235, 0.098)]


def spiky(k):
    # a plate a little thicker than the ear (0.012), so its faces stand just proud of the ear's where they overlap
    k.add("eartuft", slab(TUFT, EO * M, A * M, B * M, 0.016), INK, "earL", fuse=False)


_build, _laid = Kit.build, []
def build(self, *a, **kw):
    if not _laid:               # the first build is the body's; the eyes' five states build after it
        _laid.append(True)
        spiky(self)
    return _build(self, *a, **kw)
Kit.build = build

sibling("pichu")                # builds Pichu as it is read, with this script's own arguments
