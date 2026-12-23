# The female Trufflord: the male's script (trufflord.py, untouched) in Oinkologne's female's browns: a brown hide with a
# paler face, the wig's curls a warmer brown, the girdle's bristle a dark one, a pinker snout; three long lashes at each
# eye's outer corner, and a fan of pink tufts at the end of her tail, whose curl
# is opened to half a turn for it, as the forebear's female has. All other shapes are his.
#   blender --background --factory-startup --python sculpts/trufflordf.py -- <the export's Trufflord+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import inside, unit, tube, outward, sibling, args

tr = sibling("trufflord")
tr.HIDE, tr.HIDED, tr.HIDEL = "#77503C", "#593A2C", "#86604A"
FACE, PINK, TUFT, TUFTD = "#C09478", "#D08A80", "#EE8FA0", "#D46A80"
CURLS = tr.CURL = ("#5E3E30", "#8E6650", "#AA8470")
tr.BAND = ("#2C1A15", "#432B23", "#5E4032")
tr.PINK, tr.PINKD = PINK, "#A25E56"
his_paints, his_curl, his_eyes, his_states = tr.paints, tr.curl, tr.add_eyes, tr.states
his_tail = tr.lechonk.curl_tail


def paints(b):
    """Her paler face, from the brow and the cheeks to the snout, under his mud and pink."""
    b.paint(lambda P: inside(P[:, 1] + 0.205 + 0.55 * np.maximum(np.abs(P[:, 0]) - 0.075, 0), 0.010) * inside(0.196 - P[:, 2], 0.012), FACE, on=["head", "jowl", "bridge"])
    his_paints(b)


def curl(b, name, p, n, up, r, th, turns=0.95, tones=None, hand=1):
    his_curl(b, name, p, n, up, r, th, turns=turns, tones=tones or CURLS, hand=hand)


def curl_tail(k, *a, **kw):
    """His tail, its curl opened to half a turn, so that the fan of pink tufts at its end hangs clear behind her."""
    kw["turns"] = 0.52; end = np.array(his_tail(k, *a, **kw)); x, z = unit(0.62, 0.78, 0), np.array([0, 0, 1.0]); y = unit(*np.cross(z, x))
    for i, (u, w, v, l, r, c) in enumerate(((0.80, -0.70, 0.0, 0.074, 0.0205, TUFT), (1.0, -0.12, 0.30, 0.063, 0.0185, TUFTD), (0.35, -1.0, -0.25, 0.065, 0.0185, TUFTD), (0.75, -0.55, 0.62, 0.060, 0.0175, TUFT), (0.75, -0.55, -0.62, 0.060, 0.0175, TUFT))):
        d = unit(*(x * u + z * w + y * v)); k.add(f"tuft{i}", outward(tube([end - d * 0.008, end + d * l * 0.32, end + d * l * 0.68 + z * 0.004, end + d * l + z * 0.014], [r * 0.6, r, r * 0.78, 0.0015], seg=12, per=5)), c, "tail", fuse=False, surface="fur")
    return end


def add_eyes(b, tree):
    """His eyes, and three lashes that sweep up and out from the outer corner while they are open."""
    a, h = 0.0250, 0.0225; E = [tr.so.Face(tree, tr.EYE, tr.EYEN, s) for s in (1, -1)]
    LASH = ([(0.55, 0.60), (0.95, 1.05), (1.20, 1.62)], [(0.85, 0.52), (1.38, 0.86), (1.80, 1.34)], [(1.00, 0.28), (1.58, 0.46), (2.05, 0.78)])
    def states(b_, lay):
        def hers(state):
            lay(state)
            drop = {"Open": 0.0, "Fierce": -0.22, "Smile": -0.55}.get(state, -0.75)
            for f, sd in zip(E, "RL"):
                for i, L in enumerate(LASH):
                    q = 1.0 if state in ("Open", "Fierce") else 0.62       # on a shut eye they lie lower and flatter
                    b.add(f"lash{i}{sd}", tr.cutout(f.at, tr.so.stroke([(u * a, (v * q + drop) * h) for u, v in L], 0.0078), 0.0080, 0.006, 0.009), tr.INK, "head", fuse=False, surface="skin")
        his_states(b_, hers)
    tr.states = states; his_eyes(b, tree); tr.states = his_states


if __name__ == "__main__":
    tr.paints, tr.curl, tr.add_eyes, tr.lechonk.curl_tail = paints, curl, add_eyes, curl_tail
    tr.trufflord(*args())
