# Arceus holding the Fist Plate, and the family's table: every plate is Arceus (arceus.py, the Normal look, untouched)
# through the kit's variant(), a plate changing colours only. The white body, head, crest, tail, ears and the shapes of
# every part are the base's; the gold (the wheel's hoop and spokes, the hooves, the shins, the face's stripe and the
# nose tip) takes the plate's colour, the prongs its shade, the grey underside (belly, throat, lower face, under the
# crest and the tail, inside the lower legs) the plate's dark tone where the picture changes it, the four gems and the
# eye's ring its second colour and the eye's middle its own. Each other plate is a script of two lines that calls
# plate() through sibling.
#   blender --background --factory-startup --python sculpts/arceusfighting.py -- <export's Arceus-Fighting.glb> <out.glb>
#
# The colours were read off each form's 3D picture (form_Arceus-<Type>_3d.png, the same pose and frame as the base's
# 493_Arceus_3d.png) through masks taken from the base's picture: the median of the brighter half of the gold for the
# plate, of its darker third for the shade, of the grey underside, the gems, the eye's ring and its red middle. The
# base's own constants stand to the base's samples as the underside x1.22, the eye's ring as the gem x0.86 and the
# middle x1.08, and every row is put through the same. Where a picture keeps a colour of the base's (Fighting's grey
# underside, Electric's gold, Psychic's green gems and eyes) the row says None and the base's colour stays.
# Two rows were moved apart after a look at the game's size: Electric's olive underside is the picture's as sampled
# (lightened, it was nearly its own gold plate), and Ground's is taken browner and darker, off Electric's.
# Dark's plate is its picture's darker third (the brighter half was the plate's highlights, a mid grey).
# Sound is this project's own type with no picture: the game's own sculptor's teal (under 64, 168, 152; gem 132, 216,
# 200), laid out as the other rows are: a bright teal plate, a dark teal underside, a pale teal gem and eye.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

# The base's colours that a plate takes (as arceus.py writes them)
GOLD = "#E2BC48"        # the hoop, spokes, hooves, shins, the face's stripe and the nose tip
GOLD2 = "#CFA638"       # the prongs
GREY = "#6E727C"        # the underside
GEM = "#4CE07A"         # the wheel's four gems (they glow)
EYE_GREEN = "#3EC070"   # the eye's ring
EYE_RED = "#D0303A"     # the eye's middle

# plate: (plate, shade, under, gem, eye's ring, eye's middle); None keeps the base's colour
PLATES = {
    "fighting": ("#DF522A", "#BF3F1F", None, "#F2B549", "#D09C3F", None),
    "flying": ("#A7B7ED", "#8695CE", None, "#E9EBEE", "#C8CACD", "#0299C8"),
    "poison": ("#D538A3", "#B62A88", None, "#F0A9C5", "#CE91A9", None),
    "ground": ("#DE8B1C", "#BE7217", "#8A6322", "#CDCFD0", "#B0B2B3", None),
    "rock": ("#B6AB48", "#9D9037", None, "#EEEAA8", "#CDC990", "#9E7250"),
    "bug": ("#728E47", "#5C7735", None, "#EFADC2", "#CE95A7", "#6D7F16"),
    "ghost": ("#8F54BA", "#7640A0", "#632B90", "#E95E7C", "#C8516B", "#E29702"),
    "steel": ("#C7CFD3", "#A6AFB5", None, "#F1EB67", "#CFCA59", "#6294A6"),
    "fire": ("#FF7844", "#E55F33", "#963853", "#F4B648", "#D29D3E", None),
    "water": ("#1C80D3", "#1669B6", "#0051A5", "#49B2EB", "#3F99CA", None),
    "grass": ("#73CC58", "#5BAF45", "#519B29", "#EFDC5E", "#CEBD51", None),
    "electric": (None, None, "#968022", "#F8955D", "#D58050", None),
    "psychic": ("#EF4F6D", "#CF3C56", None, None, None, None),
    "ice": ("#75CEEF", "#5CAED1", "#00A0E0", "#EAEDEF", "#C9CCCE", None),
    "dragon": ("#9443AA", "#78318E", "#227B54", None, None, None),
    "dark": ("#455253", "#354041", "#867071", "#F7634D", "#D45542", "#6A6D6C"),
    "fairy": ("#FAC0D6", "#DD99B0", "#D1658C", "#FA5FC1", "#D752A6", "#8B86B8"),
    "sound": ("#34B8A2", "#279880", "#2A6E64", "#84D8C8", "#72BAAC", None),
}


def plate(src, out, which):
    """Arceus holding the plate `which` (a key of PLATES), built on this run's src and out."""
    row = PLATES[which]
    recolor = {old: new for old, new in zip((GOLD, GOLD2, GREY, GEM, EYE_GREEN, EYE_RED), row) if new is not None}
    variant("arceus", None, src, out, recolor=recolor)


if __name__ == "__main__":
    plate(*args(), "fighting")
