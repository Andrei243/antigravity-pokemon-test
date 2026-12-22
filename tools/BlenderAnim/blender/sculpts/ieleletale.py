# Ielele's Tale Form (plan 46 · CP12a, the Ielele's night dance): the Ielele's own sculpt (ielele.py, untouched, run
# through variant()) in the tale's violet night, with what the tale lights:
#   blender --background --factory-startup --python sculpts/ieleletale.py -- <the export's Ielele-Tale.glb> <out.glb>
#
# The brief (CP12a, "Decided here"): the Ielele holding a ring of light through their joined hands over violet grass,
# veils and hair of moonlit lilac. So: the gowns wash from moonlit white into violet at the hem, veils and hair go
# moonlit lilac, a ring of violet light runs through their three pairs of joined hands, and under their feet lies the
# ring of the dance, a band of trodden grass glowing violet with blades standing round it. The faces, skin and lashes
# are the base's to the digit. The form's export has the species' skeleton unchanged. The other colours go in through the
# base's own palette, and the ring is drawn through the base's own HANDS, so both follow it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, torus, hull, outward, tube, spline, sibling

ie = sibling("ielele")
t = sibling("taleform")

NIGHT = dict(ie.PALE, gown="#E9E0FA", fold="#8E6FD8", hem="#A67FE8", sheen="#C7B4FA", veil="#C9B6F2", hair=("#E4DAFF", "#CDB9FB", "#AE8FF0", "#8A63DC"), hairlt="#F6F1FF", hairdk="#7450C8")
LIGHT, HEART = "#A77BFF", "#E2D2FF"      # the dance's light (saturated: pale glows wash to white)
GRASS, GRASS2 = "#7A52D6", "#9B74F0"
R, FLOOR = 0.235, 0.086


def own(k):
    # the ring of light through the joined hands: the circle on which all three pairs of hands lie
    A, B, C = (ie.at(*ie.HANDS[h]) for h in ("near", "left", "right"))
    a, b = A - C, B - C; n = np.cross(a, b)
    c = C + np.cross((a @ a) * b - (b @ b) * a, n) / (2 * (n @ n)); r = np.linalg.norm(A - c); n = n / np.linalg.norm(n); n = n * np.sign(n[2])
    k.add("talering", torus(c, n, r, 0.0125, seg=60, rseg=10), LIGHT, "body", fuse=False, glow=LIGHT, surface="cloth")
    k.add("talebeads", t.joined([torus(ie.at(*q), n, 0.0145, 0.0095, seg=16, rseg=8) for q in ie.HANDS.values()]), HEART, "body", fuse=False, glow=HEART, surface="cloth")
    # the ring of the dance under their feet: trodden grass glowing violet
    k.add("dancering", torus((0, 0, FLOOR), (0, 0, 1), R, 0.0085, seg=72, rseg=6), GRASS, "body", fuse=False, glow=GRASS, surface="leaf")
    # blades of violet grass standing round it, leaning the way they dance; joined into one piece a colour
    rs = np.random.RandomState(243)
    for col, name, off in ((GRASS, "blades", 0), (GRASS2, "blades2", 1)):
        S = []
        for j in range(34):
            a = 2 * math.pi * (j * 2 + off) / 68 + rs.rand() * 0.1; o = np.array([math.cos(a), math.sin(a), 0.0]); s = np.array([-math.sin(a), math.cos(a), 0.0])
            h = 0.04 + rs.rand() * 0.05; p = o * (R + (rs.rand() - 0.5) * 0.045) + (0, 0, FLOOR - 0.002)
            S.append(tube([p, p + s * 0.006 + o * 0.004 + (0, 0, h * 0.5), p + s * 0.03 + o * 0.012 + (0, 0, h)], [0.0085, 0.0068, 0.001], seg=4, per=2))
        k.add(name, outward(t.joined(S)), col, "body", fuse=False, glow=col, surface="leaf")


if __name__ == "__main__":
    src, out = args()
    variant("ielele", "ielele", src, out, own=own, pal=NIGHT)
