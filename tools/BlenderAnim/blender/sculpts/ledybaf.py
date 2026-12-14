# The female Ledyba: the male's script (ledyba.py, untouched) through the kit's variant(), with shorter antennae: the
# same thick black ones from the same roots, bending out the same way, 0.89 of his length and standing a little
# straighter. Her picture's are about 0.72 of his, but the antennae are her highest point and the game's board frames
# a model by its height: at 0.72 her round body filled 0.94 of the board's cell across (0.90 at most), so they are cut
# only as far as the board allows.
#   blender --background --factory-startup --python sculpts/ledybaf.py -- <the export's Ledyba+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

y = sibling("ledyba")


def antennae(k):
    # ledyba()'s call (his along (0.25, 0.15, 1), 0.12 long), shorter and a little straighter
    y.antenna(k, (0.045, -0.04, 0.445), (0.16, 0.1, 1), 0.12 * 0.89, 0.024, 0.009)


variant("ledyba", "ledyba", *args(), skip=("antenna",), own=antennae)
