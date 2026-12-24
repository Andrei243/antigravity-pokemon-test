# Silvally carrying its Fighting Memory, and the family's table: every memory is Silvally (silvally.py, the Normal
# type, untouched) through the kit's variant(), with the memory's colour on the crest's five feathers, the tail's fin,
# the disc on each side of the head and the eye's iris. The trunk, legs, white mane, red mask, blue spine and the
# rest are the base's. Each other memory is a script of a few lines that calls memory() through sibling.
#   blender --background --factory-startup --python sculpts/silvallyfighting.py -- <export's Silvally-Fighting.glb> <out.glb>
#
# The colours are read from each form's 3D picture (the pixels that differ from the base's picture in the crest, the
# fin, the disc and the eye, their median): the main tone for the feathers, fin and disc, the eye's own for the iris.
# Ice's 3D picture is the Normal one: its colour is read from its art and deepened as Water's art is to its 3D picture.
# Dark's picture is black: a near black here, so the crest keeps its shape. Sound is this project's own type, with
# no picture: the game's own sculptor's teal.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

# The base's colours that a memory takes (as silvally.py writes them)
FEATHER = "#F2F4F7"     # the crest's five feathers
MEMBRANE = "#E6EAF0"    # the tail's fin
DISC = "#9A9FA9"        # the disc on each side of the head (its slot stays dark)
IRIS = "#E0303C"        # the eye's iris (the mask round the eye stays red)

# memory: (main tone: feathers, fin and disc; the iris)
MEMORIES = {
    "fighting": ("#FF812E", "#F79939"),
    "flying": ("#0076D0", "#048CE8"),
    "poison": ("#835DCA", "#9B72E3"),
    "ground": ("#B46C1C", "#CB8126"),
    "rock": ("#B8AB9D", "#CCC0B7"),
    "bug": ("#A3D662", "#B9E976"),
    "ghost": ("#C085A5", "#DB9EBC"),
    "steel": ("#8E9FBE", "#A7B5D7"),
    "fire": ("#D02A2A", "#E73636"),
    "water": ("#4BB8E9", "#5DD1EB"),
    "grass": ("#009F4F", "#01B560"),
    "electric": ("#EFEA38", "#F7F746"),
    "psychic": ("#E75FC1", "#EF72D7"),
    "ice": ("#AEE0F2", "#C4ECF8"),
    "dragon": ("#3599B9", "#42B1CF"),
    "dark": ("#1C1C20", "#34343A"),
    "fairy": ("#F9C4CE", "#F2A7B8"),
    "sound": ("#40A898", "#40A898"),
}


def memory(src, out, which):
    """Silvally carrying the memory `which` (a key of MEMORIES), built on this run's src and out."""
    main, iris = MEMORIES[which]
    variant("silvally_first", None, src, out, recolor={FEATHER: main, MEMBRANE: main, DISC: main, IRIS: iris})


if __name__ == "__main__":
    memory(*args(), "fighting")
