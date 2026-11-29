# Cramorant-Gorging sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cramorantgorging.py -- <the export's Cramorant-Gorging.glb> <out.glb>
# Cramorant-Gulping's build (cramorantgulping.py: the base's body through cramorant.py, the head thrown back with the
# beak open) with another catch. From the references: the head thrown back further, the beak pointing back over the
# shoulders and up some 35 degrees, wide open round a Pikachu stuffed in it head first: its great round yellow head
# bulging out between the jaws at the bird's face, a black eye and a red cheek showing there, an ear tipped black
# standing up from it, its body along the beak with two brown stripes across its back, and its flat lightning bolt
# of a tail sticking out past the beak's tip, back and out toward +X so both boards see its face.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, slab, srgb, unit, args, blade, outward, sibling

YELLOW, INK, RED, BROWN = "#F8D23A", "#1E1E26", "#E2392E", "#8A5428"      # pikachu.py's colours

BALL_C, BALL_R = np.array([0.0, -0.132, -0.008]), 0.072         # the Pikachu's head, in the bird's head frame
BODY_C, BODY_R = np.array([0.0, -0.208, -0.008]), np.array([0.054, 0.066, 0.054])
UP = np.array([0.0, 0.0, 1.0])

BOLT = [(0.0, -0.012), (0.05, -0.012), (0.046, 0.016), (0.098, 0.008), (0.094, 0.044), (0.158, 0.034), (0.154, 0.092),
        (0.07, 0.068), (0.074, 0.038), (0.026, 0.046), (0.03, 0.013), (0.0, 0.013)]
ROOT = [(-0.01, -0.013), (0.05, -0.013), (0.047, 0.014), (-0.01, 0.014)]


def pikachu(k, head):
    """The catch, laid in the open beak (its fused head bulges between the jaws and carries the eye and stripes)."""
    ball = head.at(BALL_C)
    k.add("pikahead", ell(ball, (BALL_R, BALL_R, BALL_R * 0.95)), YELLOW, "head")
    V, F = ell((0, 0, 0), BODY_R)
    k.add("pikabody", (head.shape(V + BODY_C), F), YELLOW, "head")
    # the ears: up from the top of its head, tipped black
    tips = []
    for s, lean in ((1, 0.35), (-1, -0.55)):
        root = ball + UP * BALL_R * 0.7 + np.array([0.018 * s, 0.0, 0.0])
        d = unit(lean, 0.15, 1.0)
        tip = root + d * 0.094
        tips.append(tip)
        k.add("pikaear", blade([root, root + d * 0.04, tip], [0.025, 0.019, 0.006], np.cross(d, (0, 1.0, 0)), 0.6),
              YELLOW, "head")
    k.paint(lambda P: np.max([1 - np.clip((np.linalg.norm(P - t, axis=1) - 0.024) / 0.003, 0, 1) for t in tips], axis=0),
            INK, on=["pikaear"])
    # its eyes and cheeks, on the face of its head toward the bird's face (head frame +y)
    for s in (1, -1):
        d = head.dir(unit(0.84 * s, 0.4, -0.3))
        p = ball + d * BALL_R
        def eye(u, v):
            c = np.tile(srgb(INK), (len(u), 1))
            c[((u + 0.1) / 0.34) ** 2 + ((v - 0.36) / 0.3) ** 2 < 1] = (1, 1, 1)
            return c
        k.decal(p, d, (0.016, 0.02), eye, up=UP, eps=0.0022, rings=12, segs=40)
        d = head.dir(unit(0.9 * s, 0.15, 0.3))
        k.decal(ball + d * BALL_R, d, (0.019, 0.016), RED, up=UP, eps=0.0018, rings=10, segs=40)
    # two brown stripes across its back, near the tail
    for y in (-0.23, -0.258):
        c = head.at(BODY_C + np.array([0.0, y - BODY_C[1], 0.0]))
        k.decal(c + UP * 0.075, UP, (0.036, 0.009), BROWN, up=head.dir((0, -1, 0)), eps=0.002, rings=8, segs=36)
    # the bolt of a tail out past the beak's tip, back and out to +X, its face to the front board
    o = head.at(BODY_C + np.array([0.0, -BODY_R[1] + 0.012, 0.0]))
    d = unit(*(head.dir((0, -1, 0)) + np.array([0.35, 0.0, 0.3])))
    f = np.array([0.52, -0.85, 0.17]); f = f - d * (f @ d); f /= np.linalg.norm(f)
    ez = np.cross(f, d)
    k.add("pikatail", slab(BOLT, o, d, ez, 0.02), YELLOW, "head", fuse=False)
    k.add("pikatailroot", slab(ROOT, o, d, ez, 0.024), BROWN, "head", fuse=False)


if __name__ == "__main__":
    sibling("cramorantgulping").cramorant_prey(*args(), prey="pikachu")
