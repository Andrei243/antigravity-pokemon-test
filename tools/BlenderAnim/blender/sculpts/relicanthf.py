# The female Relicanth: the male's script (relicanth.py, untouched) through the kit's variant(), with a smaller chin:
# under her jutting lip the plate hangs down a good deal less than his. His chin is a round piece under the lip
# reaching to z 0.09; hers is as broad and as long but shallow (0.034 for his 0.05), higher (its middle at z 0.152 for
# his 0.14) and 0.01 further back, so it ends at 0.118, about a third as far below the lip. The pictures show nothing
# else between the two: the tan blotches, which the brief would have smaller on her, are the same in both, so they
# are his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/relicanthf.py -- <the export's Relicanth+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, ell, args

TAN = "#C6AF92"                                      # as the male writes it


def chin(k):
    k.add("chin", ell((0.0, -0.215, 0.152), (0.075, 0.06, 0.034)), TAN, "body")


variant("relicanth", None, *args(), skip=("chin",), own=chin)
