# Ielele's Tale Form (plan 46 · CP12a, the Ielele's night dance): the Ielele's own sculpt (ielele.py, untouched, run
# through variant()) in the tale's violet night, with what the tale lights:
#   blender --background --factory-startup --python sculpts/ieleletale.py -- <the export's Ielele-Tale.glb> <out.glb>
#
# The brief (CP12a, "Decided here"): the Ielele holding a ring of light through their joined hands over violet grass,
# veils and hair of moonlit lilac. So: the gowns washing from moonlit white into violet at the hem, the hair lilac and
# moon-pale, their arms raised to hold a ring of violet light up over their heads, and the ring of the dance under
# them, a band of trodden grass glowing violet with blades standing round it. The faces, skin and eyes are the base's
# to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, torus, hull, outward, tube, ell, sibling

RECOLOR = {
    "#EEEEF8": "#F1EAFF",      # the gown's top, moonlit white
    "#DCD8F4": "#D9C6F7",
    "#C2CDF0": "#B99CEC",
    "#A6B8EA": "#9270DC",      # the hem's violet, and the ragged hem itself
    "#B4BAE6": "#A486E2",      # fold lines
    "#A9E3DD": "#D8C6FF",      # hair: teal gone moonlit lilac
    "#C7B8EE": "#B294EE",
    "#B8D6F0": "#ECE4FF",
}
LIGHT = "#A77BFF"              # the dance's light (saturated: pale glows wash to white)
GRASS, GRASS2 = "#7A52D6", "#9B74F0"

CHEST = 0.53
SKIN = "#C9CDEB"               # the base's skin (arms are laid in raw colours)
UP_R, UP_Z = 0.105, 0.83       # the hands raised over the heads, holding the ring up between them


def raised_arms(k):
    """The base's arms (left out) laid again raised: each fairy's hands reach up and in to her sisters'."""
    fair = [(p, f) for bone, p, f in sculpt.fairies()]
    meet = []
    for i in range(3):
        j = (i + 1) % 3
        m = (fair[i][0] + fair[j][0]) / 2
        m = m / np.linalg.norm(m) * UP_R
        meet.append(np.array([m[0], m[1], UP_Z]))
    for i, (p, f) in enumerate(fair):
        for j, m in ((i - 1, meet[i - 1]), ((i + 1) % 3, meet[i])):
            q = fair[j][0]
            to = q - p; to /= np.linalg.norm(to)
            sh = p + (0, 0, CHEST + 0.04) + to * 0.042
            out = np.array([p[0], p[1], 0.0]) / np.linalg.norm(p[:2])
            el = (sh + m) / 2 + out * 0.035 + (0, 0, -0.01)
            k.add(f"uparm{i}{j % 3}", tube([sh, el, m], [0.019, 0.017, 0.015]), SKIN, "body")
    for i, m in enumerate(meet):
        k.add(f"uphands{i}", ell(m, (0.022, 0.022, 0.02)), SKIN, "body")


def own(k):
    raised_arms(k)
    # the ring of light the raised hands hold up over the heads
    k.add("talering", torus((0, 0, UP_Z + 0.004), (0, 0, 1), UP_R, 0.016, seg=64, rseg=12), LIGHT, "body",
          fuse=False, glow=LIGHT, surface="cloth")
    # the ring of the dance under the hems: trodden grass glowing violet
    k.add("dancering", torus((0, 0, 0.09), (0, 0, 1), 0.3, 0.011, seg=96, rseg=8), GRASS, "body",
          fuse=False, glow=GRASS, surface="leaf")
    # blades of violet grass standing round it, leaning outward; joined into one piece a colour
    rs = np.random.RandomState(243)
    for col, name, off in ((GRASS, "blades", 0), (GRASS2, "blades2", 1)):
        V, F = [], []
        for j in range(20):
            a = 2 * math.pi * (j * 2 + off) / 40 + rs.rand() * 0.1
            r = 0.3 + (rs.rand() - 0.5) * 0.03
            c = np.array([math.cos(a), math.sin(a), 0.0])
            t = np.array([-math.sin(a), math.cos(a), 0.0])
            h = 0.05 + rs.rand() * 0.04
            base = c * r + (0, 0, 0.082)
            tip = base + c * 0.02 + (0, 0, h)
            pts = [base + t * 0.013, base - t * 0.013, base + c * 0.006, base - c * 0.006, tip]
            v, f = hull(pts)
            F += [[i + len(V) for i in face] for face in f]
            V += list(v)
        k.add(name, outward((np.array(V), F)), col, "body", fuse=False, glow=col, surface="leaf")


sculpt = sibling("ielele")     # for its ring of fairies (fairies()); variant() builds from its own import

if __name__ == "__main__":
    src, out = args()
    variant("ielele", "ielele", src, out, recolor=RECOLOR, own=own, skip=("arm*", "hands*"))
