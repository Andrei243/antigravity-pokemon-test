# The female Jellicrown: the male's script (jellicrown.py, untouched) in Jellicent's female's colours: every violet, blue
# and teal of his glass, sleeves, tentacles and cape a pink of the same depth, the ruff white, the crown the palest pink
# with ruby gems. Where he has his moustache she has the forebear's full red lips, and the foam is let down in front of
# them so that they show; the ruff and its fall are his otherwise, and so is every shape.
#   blender --background --factory-startup --python sculpts/jellicrownf.py -- <the export's Jellicrown+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import tube, outward, sibling, args

je = sibling("jellicrown")
RED, REDLT = "#C4182E", "#E0485C"
PINK = {                                                                    # his colour: hers
    # the glass of the head and body
    "#3F4DA6": "#E88CB6", "#5B80D0": "#F2AAC8", "#6446A6": "#D272B0", "#2B3478": "#B85292", "#4A78C4": "#F0A6C4", "#9DB0EE": "#F8D4E2", "#8CA4E8": "#F8D0E0", "#5FCFC8": "#FADCE8", "#6E86D8": "#F4B8D2",
    # the foam, white
    "#8FBCE6": "#CCC6D2", "#C0E2F6": "#DAD8E0", "#5C88C2": "#A294AE",
    # the crown and its gems
    "#86C6DC": "#EDB2CC", "#B8EEEC": "#F6D0E0", "#6C80C4": "#D680B2", "#5C94B4": "#D48CB2", "#B8FFEE": "#E8305C", "#8CF5DC": "#F05078",
    # sleeves, cuffs and hem
    "#6A2F8C": "#C04C8C", "#43205F": "#8C3266", "#3F9E9E": "#F2B0CC", "#27686F": "#C878A4", "#7FD6CC": "#F8D4E2", "#4C7FA8": "#D67CAE", "#7C48A4": "#D2649C", "#4A74A8": "#D67CAE",
    # the tentacles and their lace
    "#8C86D2": "#F0B4D0", "#39418F": "#CA609E", "#2E3680": "#AE4A88", "#3F6BA6": "#DA7CB0", "#62B4BC": "#EEA8C8", "#9CE0D8": "#F8D0E2", "#2A2F72": "#A6427C", "#4A3F98": "#C05698", "#6A62C0": "#DA7EB4", "#8E9CE0": "#F0B2D2",
    "#5B58B0": "#D67CB2", "#6FA0C8": "#F2B8D2", "#5FBDB4": "#F6C6DA", "#94E2D4": "#F8D8E6", "#3C4C98": "#C664A2", "#4A86AC": "#E698C0", "#52B8AC": "#F2B4CE",
    # the cape
    "#3F4AA2": "#CE6CA6", "#5058B4": "#DA78B0", "#7452B2": "#C4589E", "#5A7CC0": "#E690BC", "#4FA8B6": "#F0ACCA", "#74CEC4": "#F6C4DA", "#9CE2DC": "#F8D6E4", "#8FF2E4": "#FBE4EE",
    # a shut eye's lid and the eyes' rim
    "#4668BA": "#E48AB4", "#1B1F52": "#5A1638"}
hers = lambda c: PINK.get(c, c) if isinstance(c, str) else c
stops = lambda S: [(t, hers(c)) for t, c in S]
his_srgb, his_ramp, his_frill, his_lay, his_places, his_beard = je.srgb, je.ramp, je.frill, je.lay_eyes, je.foam_places, je.add_beard


class Pink(je.Bird):
    """His kit, that takes every colour of his as hers and lights her gems and flecks red and rose."""

    def add(self, name, shape, colour, bone, tint=None, **kw):
        if name.startswith(("tache", "wisp")):
            return
        if name.startswith("gem"):
            kw["glow"] = (0.5, 0.05, 0.14)
        if name.startswith("fleck"):
            kw["glow"] = (0.8, 0.5, 0.62)
        super().add(name, shape, hers(colour), bone, tint=tint, **kw)

    def paint(self, mask, colour, on=None):
        super().paint(mask, hers(colour), on=on)


def foam_places():
    """His foam, let down before her mouth."""
    B = []
    for (x, y, z), r in his_places():
        if y < 0 and abs(x) < 0.115 and z > 0.7:                            # the small puffs over the ruff's edge, in front
            continue
        if y < -0.06 and z > 0.672:                                         # the ruff's own front row
            z -= 0.016 * max(0.0, 1 - (abs(x) / 0.12) ** 2)
        B.append(((x, y, z), r))
    return B


def add_lips(b, tree):
    """Full lips on her face between the eyes and the foam: a bow above, a fuller curve below, a glint on it."""
    def at(x, z, l):
        h = tree.ray_cast(Vector((x, -0.4, z)), Vector((0, 1, 0)))[0]; return np.array([x, h[1] - l, z])
    Z = 0.7335
    up = [(-0.040, 0.003), (-0.024, 0.0095), (-0.010, 0.0125), (0.0, 0.0085), (0.010, 0.0125), (0.024, 0.0095), (0.040, 0.003)]; low = [(-0.036, 0.0), (-0.020, -0.0085), (0.0, -0.0120), (0.020, -0.0085), (0.036, 0.0)]
    for nm, P, R, c in (("lipup", up, [0.0022, 0.0075, 0.0088, 0.0078, 0.0088, 0.0075, 0.0022], RED), ("liplow", low, [0.0022, 0.0088, 0.0108, 0.0088, 0.0022], RED), ("lipglint", [(-0.017, -0.0068), (-0.007, -0.0092), (0.003, -0.0096)], [0.001, 0.0026, 0.001], REDLT)):
        L = [at(x, Z + z, 0.0125 if nm == "lipglint" else 0.004) for x, z in P]
        b.k.add(nm, outward(tube(L, R, seg=10, per=4)), c, "head", fuse=False, surface="skin")


def add_beard(b):
    his_beard(b); add_lips(b, FACE[0])


FACE = []
his_gloss = je.add_gloss


def add_gloss(b, tree):
    FACE.append(tree); his_gloss(b, tree)


if __name__ == "__main__":
    je.Bird, je.foam_places, je.add_beard, je.add_gloss = Pink, foam_places, add_beard, add_gloss
    je.srgb, je.ramp = lambda c: his_srgb(hers(c)), lambda t, S: his_ramp(t, stops(S))
    je.frill = lambda b, nm, at, n, S, rim, *a, **kw: his_frill(b, nm, at, n, stops(S), hers(rim), *a, **kw)
    je.lay_eyes = lambda k, state, E, half, O, look, lid, rim, **kw: his_lay(k, state, E, half, O, look, hers(lid), hers(rim), **kw)
    je.jellicrown(*args())
