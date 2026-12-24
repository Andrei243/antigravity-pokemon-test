# Toxtricity-Low-Key sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/toxtricitylowkey.py -- <the export's .glb> <out.glb>
#
# The Amped Form (toxtricity.py) with changes, its body built by that script's own functions (sibling): the trunk,
# the arms with their wrist spikes, the legs with their banded thighs and shins, the spikes of the chest, hips and
# back, and the eye of Toxel's line. What the pictures change: every yellow is a sky blue (the throat and chest, the
# bands, the toes), the spikes a pinker lavender, the crest a pale icy blue swept back and out to both sides; and the
# head: held up, the chin raised, the blue running from the whole lower face down the throat, and in place of the horn
# swept back from the crown a tall horn standing straight up from it. The eye is heavier-lidded and bored, its iris
# dark. The joints (the same as the Amped Form's): body (0, 0, 0.55), head (0, -0.01, 0.66), armR/L (+-0.055, 0,
# 0.64), legR/L (+-0.05, 0, 0.43), tail (0, 0.04, 0.44).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, args, sibling

t = sibling("toxtricity_first")

PURPLE = t.PURPLE
BLUE, CREST, CREST_LIGHT, SPIKE, IRIS, MOUTH = "#84C6EA", "#B8E2F2", "#E4F4FA", "#C084D4", "#3C3046", "#3A2450"

# the head is the Amped head turned nose-up about the top of the neck
PIVOT = np.array([0.0, -0.09, 0.68])
TILT = math.radians(24)
LIFT = np.array([0.0, 0.0, 0.025])
R = np.array([[1, 0, 0], [0, math.cos(-TILT), -math.sin(-TILT)], [0, math.sin(-TILT), math.cos(-TILT)]])


def up(V):
    """Points of the Amped head's frame into the raised head's."""
    return (np.asarray(V, float) - PIVOT) @ R.T + PIVOT + LIFT


def down(P):
    """The raised head's points back into the Amped head's frame (for masks)."""
    return (np.asarray(P, float) - PIVOT - LIFT) @ R + PIVOT


def raised(shape):
    V, F = shape
    return up(V), F


def head(k):
    # the wedge, its back end blunt at the crown (no horn swept back)
    pts = [(0.0, -0.275, 0.666), (0.0, -0.19, 0.698), (0.0, -0.1, 0.738), (0.0, -0.01, 0.775), (0.0, 0.05, 0.785)]
    V, F = tube(pts, [0.024, 0.084, 0.106, 0.088, 0.05], seg=24)
    V[:, 0] *= np.interp(V[:, 1], [-0.2, -0.05, 0.15], [1.35, 1.2, 0.85])
    k.add("head", raised((V, F)), PURPLE, "head")
    k.add("cheek", raised(ell((0.062, -0.165, 0.724), (0.046, 0.064, 0.048), rot=(25, 0, 0))), PURPLE, "head",
          mirror=True)
    # the blue lower face: a broad jaw under the whole face, running back into the throat
    k.add("jaw", raised(ell((0.0, -0.17, 0.665), (0.08, 0.105, 0.05), rot=(-12, 0, 0))), BLUE, "head")
    k.add("throat", tube([up((0.0, -0.1, 0.65)), (0.0, -0.105, 0.64), (0.0, -0.085, 0.6)], [0.062, 0.064, 0.066]),
          PURPLE, "head")
    # the tall horn standing straight up from the crown, a little back
    base = up((0.0, -0.04, 0.79))
    k.add("horn", tube([base - (0, 0, 0.03), base + (0, 0.004, 0.06), base + (0, 0.012, 0.13), base + (0, 0.022, 0.19)],
                       [0.05, 0.04, 0.024, 0.006], seg=20), PURPLE, "head")


def throat_mark(P):
    """The blue of the lower face and the throat, below the mouth's line in the head's own frame."""
    Q = down(P)
    below = inside(Q[:, 2] - (0.686 + 0.22 * (Q[:, 1] + 0.15)), 0.003)
    front = inside(Q[:, 1] + 0.02, 0.004) * inside(np.abs(P[:, 0]) - 0.09, 0.004)
    return below * front * inside(0.6 - P[:, 2], 0.004)


def crest(k):
    """The crest swept back: a pale core over the nape and spikes fanning back and out to both sides, lower than
    the Amped crest's flame, as wide as the shoulders."""
    core = up((0.0, 0.04, 0.8))
    k.add("crestcore", ell(core, (0.085, 0.075, 0.068)), CREST, "head", fuse=False, surface="skin")
    # (angle from straight up in the frontal plane, degrees, + to +X; length; lean back in degrees)
    rays = [(-14, 0.2, 34), (14, 0.2, 34), (-30, 0.23, 30), (30, 0.23, 30), (-46, 0.24, 26),
            (46, 0.24, 26), (-62, 0.22, 24), (62, 0.22, 24), (-78, 0.17, 24), (78, 0.17, 24), (0, 0.16, 55),
            (-22, 0.17, 50), (22, 0.17, 50), (-40, 0.18, 44), (40, 0.18, 44), (-56, 0.16, 40), (56, 0.16, 40)]
    for i, (phi, length, lean) in enumerate(rays):
        p, b = math.radians(phi), math.radians(lean)
        d = np.array([math.sin(p), math.sin(b) * math.cos(p) + 0.25 * abs(math.sin(p)), math.cos(b) * math.cos(p)])
        d = d / np.linalg.norm(d) * length
        root = core + np.array([math.sin(p) * 0.05, 0.0, 0.0])
        col = CREST_LIGHT if i % 3 == 1 else CREST
        k.add(f"crest{i}", t.spike(root, root + d, 0.054, 0.03), col, "head", fuse=False, surface="skin")


EYE_AT = up((0.08, -0.172, 0.742))
EYE_N = unit(*(R @ unit(0.62, -0.75, 0.2)))
EYE_HALF = (0.04, 0.023)


def toxtricity_low_key(src, out):
    # the Amped functions, in this form's colours
    t.PURPLE, t.YELLOW, t.SPIKE = PURPLE, BLUE, SPIKE
    k = Kit(src, coat="scales")
    t.trunk(k)
    head(k)
    t.arms(k)
    t.legs(k)
    k.paint(t.chest_mark, BLUE, on=["chest", "waist", "pelvis", "neck", "back"])
    k.paint(throat_mark, BLUE, on=["head", "jaw", "throat", "neck", "cheek"])
    # the mouth: a dark line along the jaw's top, in the head's own frame
    k.paint(lambda P: inside(np.abs(down(P)[:, 2] - (0.686 + 0.22 * (down(P)[:, 1] + 0.15))) - 0.0035, 0.002)
            * inside(down(P)[:, 1] + 0.12, 0.003), MOUTH, on=["head", "jaw"])
    crest(k)
    t.spikes(k)
    k.build(voxel=0.0065, smooth=4, band=0.006)
    look = t.tx.sullen_eye(PURPLE, lid_edge=lambda u: -0.06 + 0.22 * u, iris=(-0.02, -0.2), iris_r=0.36,
                           pupil_r=0.2, iris_col=IRIS)
    k.eye_states(lambda state: t.tx.lay_eyes(k, state, EYE_AT, EYE_N, EYE_HALF, PURPLE, look))
    k.export(out)


if __name__ == "__main__":
    toxtricity_low_key(*args())
