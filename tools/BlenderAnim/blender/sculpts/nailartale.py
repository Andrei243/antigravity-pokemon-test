# Nailar's Tale Form (plan 46 · CP12b, the lament of Miorița, played on the shepherd's pipes): Nailar's own sculpt
# (nailar.py, untouched, run through variant()) as the lament is played:
#   blender --background --factory-startup --python sculpts/nailartale.py -- <the export's Nailar-Tale.glb> <out.glb>
#
# The brief (CP12b): a second row of pipes over the wings, notes of light. So: on each wing, behind the first row and
# standing higher, a second row of seven pale gold pipes, graded as the first are and bound by a band of their own, and over
# their mouths notes of light rising, as if they were sounding. The face and eyes are the base's to the digit (its KIT:
# eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling

t = sibling("taleform")
nl = sibling("nailar")         # its reeds, its places on the wing and its band

PIPES2 = (("#EFDDA2", "#FBF1CC", "#C2A763"), ("#E3CC88", "#F5E7B4", "#B59A58"))
#       mouth (out, py)  foot (out, py)  half its thickness, as nailar.py's PIPES
ROW2 = (((132, 330), (152, 470), 12.5), ((158, 292), (182, 480), 13.5), ((186, 248), (216, 494), 14.5), ((214, 202), (252, 508), 15.5), ((246, 186), (292, 522), 16.5), ((282, 190), (334, 540), 17.5), ((318, 208), (380, 566), 18.5))
BAND2 = ((112, 372), (160, 362), (210, 340), (262, 316), (306, 304), (352, 318))
BEHIND = 48                                                             # how far behind the first row it stands
LIGHT = "#FFE48A"


def own(k):
    p = nl.Picture(k, nl.U, nl.X0, nl.GROUND, nl.YAW)
    for i, ((a, y0), (b, y1), r) in enumerate(ROW2):
        nl.reed(p.d.add, f"tpipe{i}", nl.wing_at(p, a, y0, -BEHIND), nl.wing_at(p, b, y1, -BEHIND), r * p.u, PIPES2[i % 2], "wing{s}", nodes=(0.5,), mirror=True, surface="wood")
    q = nl.SimpleNamespace(d=p.d, g=p.g, u=p.u, behind=BEHIND)
    nl.band(q, "tband", BAND2, 16, 18, ("#3A5F22", "#A9C267", "#27421A"), wing=lambda p_, o, py, off=0.0: nl.wing_at(p_, o, py, off - BEHIND))
    notes = []
    for j, (o, py, h, off) in enumerate(((190, 172, 0.085, 0), (258, 112, 0.1, 14), (322, 132, 0.09, -6))):          # one a little higher and further out than the last
        notes.append(t.note(nl.wing_at(p, o, py, off - BEHIND * 0.5), h, face=(0.25, -1, 0), flag=j != 0))
    p.d.add("tnotes", t.joined(notes), LIGHT, "wing{s}", mirror=True, fuse=False, glow=LIGHT, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("nailar", "nailar", src, out, own=own)
