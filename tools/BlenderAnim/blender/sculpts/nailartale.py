# Nailar's Tale Form (plan 46 · CP12b, the lament of Miorița, played on the shepherd's pipes): Nailar's own sculpt
# (nailar.py, untouched, run through variant()) as the lament is played:
#   blender --background --factory-startup --python sculpts/nailartale.py -- <the export's Nailar-Tale.glb> <out.glb>
#
# The brief (CP12b): a second row of pipes over the wings, notes of light. So: on each wing, behind the first row and
# standing higher, a second row of seven pale gold pipes bound by a band of their own, and over the wings' tips notes
# of light floating up, as if the pipes were sounding. The face and eyes are the base's to the digit (its KIT: eyes.*
# lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, hull, unit

t = sibling("taleform")
nl = sibling("nailar")         # its wing's line (WO, WD) and the reed (naiet's)

PIPES2 = ["#F6E6B0", "#EAD28C"]
BAND2 = "#2F5A22"
LIGHT = "#FFE48A"


def own(k):
    WO, WD = nl.WO, nl.WD
    m = 7
    s0, s1 = 0.14, 0.44
    back = np.array((0, 0.05, 0))
    tops = []
    for i in range(m):
        f = i / (m - 1)
        p = WO + WD * (s0 + (s1 - s0) * f) + back
        top = p[2] + 0.3 + 0.18 * f
        bottom = p[2] + 0.03 - 0.08 * f
        nl.reed(k, f"tpipe{i}", (p[0] - 0.02 * f, p[1], bottom), (p[0] + 0.02 * f, p[1], top), 0.022, PIPES2[i % 2],
                "wing{s}", nodes=(0.35, 0.75), mirror=True)
        tops.append(np.array((p[0] + 0.02 * f, p[1], top)))
    # their band across their lower part
    a, b = WO + WD * (s0 - 0.04) + back, WO + WD * (s1 + 0.03) + back
    za, zb = a[2] + 0.085, b[2] + 0.06
    across = unit(-WD[1], WD[0], 0)
    pts = []
    for q, z in ((a, za), (b, zb)):
        for dz in (-0.024, 0.024):
            for dy in (-0.03, 0.03):
                pts.append(np.array([q[0], q[1], z + dz]) + across * dy)
    k.add("tband", hull(pts), BAND2, "wing{s}", fuse=False, surface="leaf", mirror=True)
    # notes of light rising from the longest pipes, one a little higher and further out than the last
    notes = []
    for j, (i, up, out, h) in enumerate(((6, 0.08, 0.05, 0.085), (4, 0.15, 0.1, 0.075), (6, 0.24, 0.15, 0.07))):
        c = tops[i] + np.array((out, -0.02, up))
        notes.append(t.note(c, h, face=(0.25, -1, 0), flag=j != 1))
    k.add("tnotes", t.joined(notes), LIGHT, "wing{s}", fuse=False, glow=LIGHT, surface="shell", mirror=True)


if __name__ == "__main__":
    src, out = args()
    variant("nailar", "nailar", src, out, recolor={}, own=own)
