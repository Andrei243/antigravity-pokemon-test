# Pikachu-Belle sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pikachubelle.py -- <the export's Pikachu-Belle.glb> <out.glb>
#
# The design, from the drawing (the form has no 3D picture): the costumed Pikachu of pikachucosplay.py (its body, face and
# black heart of a tail) as a belle. Largest first: a tall white hood rising to a rounded point over the head, open at
# the front round the face, lined in blue and edged in gold, the ears out through its sides; a blue gown in a bell to
# the ground, a cream panel down its front with gold buttons, a scalloped white hem and gold tassels at the hips; blue
# sleeves with white cuffs; a big white bow at the chest with a blue jewel; eyelashes and a closed w of a smile. Left
# out: the white plume she holds behind her (a held thing).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import sibling, args, hull, ring_band, lathe, loop, tube, sheet, outward, ell, inside, unit

p = sibling("pikachucosplay")

WHITE, BLUE, BLUE_DARK, CREAM, GOLD, JEWEL = "#F4F4F8", "#2F56B8", "#22408E", "#F4E6B4", "#D8B45A", "#4068E0"

HOOD_Z0, HOOD_Z1, HOOD_C = 0.25, 0.71, np.array([0.0, 0.016])


def hood_open(v):
    """Half the opening round the face in degrees, at v up the hood: wide to just over the head, closed above."""
    return 80 * np.clip((0.64 - v) / 0.22, 0, 1)


def hood_at(scale):
    def at(u, v):
        v = 0.985 * v
        a = hood_open(v)
        th = np.radians(-90 + a + u * (360 - 2 * a))
        r = scale * 0.172 * np.clip(1 - v ** 2.2, 0, 1) ** 0.7 + 0.002
        z = HOOD_Z0 + (HOOD_Z1 - HOOD_Z0) * v
        return np.stack([HOOD_C[0] + r * np.cos(th), HOOD_C[1] + 0.95 * r * np.sin(th), z], axis=-1)
    return at


GOWN = [(0, 0.012), (0.19, 0.012), (0.206, 0.03), (0.188, 0.07), (0.157, 0.12), (0.132, 0.17), (0.118, 0.2), (0, 0.215)]


def gown_r(z):
    prof = GOWN[2:-1]
    return float(np.interp(z, [b for _, b in prof], [a for a, _ in prof]))


def clothes(k):
    z = lambda P: P[:, 2]
    # The gown: a bell to the ground, fused over the legs
    k.add("gown", lathe((0, 0.004, 0), (0, 0, 1), GOWN, seg=48), BLUE, "body", surface="cloth")
    k.paint(lambda P: inside(np.abs(P[:, 0]) - (0.042 + (0.2 - z(P)) * 0.3), 0.0025) * inside(P[:, 1] + 0.03, 0.003)
            * inside(z(P) - 0.2, 0.003), CREAM, on=["gown"])
    hem = [(0.208 * math.cos(t), 0.004 + 0.208 * math.sin(t), 0.026) for t in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
    k.add("hem", loop(hem, [0.013, 0.02] * 18, seg=10), WHITE, "body", fuse=False, surface="cloth")
    for zz in (0.17, 0.125, 0.08):
        r = gown_r(zz)
        k.add("button", ell((0, 0.004 - r - 0.002, zz), (0.012, 0.006, 0.012)), GOLD, "body", fuse=False, surface="metal")
    for side in (1, -1):
        t = math.radians(62 * side)
        r = gown_r(0.16) + 0.004
        k.add("tassel", ell((r * math.sin(t), 0.004 - r * math.cos(t), 0.15), (0.016, 0.016, 0.028)), GOLD, "body",
              fuse=False, surface="metal")
    # The bodice and the sleeves blue, white cuffs, the paws bare
    k.paint(lambda P: inside(0.17 - z(P), 0.003), BLUE, on=["body", "chest", "arm"])
    A = np.array(p.ARM)
    ax = (A[2] - A[1]) / np.linalg.norm(A[2] - A[1])
    k.add("cuff", ring_band(A[2] - ax * 0.004, ax, 0.032, 0.03, thick=0.01), WHITE, "arm{s}", fuse=False, mirror=True,
          surface="cloth")
    # The white bow at the chest, a blue jewel in its knot
    c, n = p.body_at(0, 0.27)
    for side in (1, -1):
        k.add("bowloop", ell(c + np.array([0.05 * side, -0.01, 0.004]), (0.054, 0.018, 0.034), (0, 14 * side, 0)),
              WHITE, "body", fuse=False, surface="cloth")
        k.add("bowtail", ell(c + np.array([0.024 * side, -0.014, -0.036]), (0.016, 0.01, 0.034), (0, -20 * side, 0)),
              WHITE, "body", fuse=False, surface="cloth")
    g = c + np.array([0, -0.026, 0.004])
    k.add("jewel", hull([g + np.array(q) * 0.016 for q in ((1, 0, 0), (-1, 0, 0), (0, 0, 1.1), (0, 0, -1.1),
                                                          (0, -0.7, 0), (0, 0.6, 0))]), JEWEL, "body", fuse=False,
          surface="shell")
    # The hood: white outside, blue within, gold round its opening
    k.add("hood", outward(sheet(hood_at(1.0), 49, 30, 0.009)), WHITE, "head", fuse=False, surface="cloth")
    k.add("lining", outward(sheet(hood_at(0.935), 37, 22, 0.006)), BLUE_DARK, "head", fuse=False, surface="cloth")
    edge = hood_at(1.0)
    vs = np.linspace(0, 0.64 / 0.985, 14)
    right = [edge(np.array([0.0]), np.array([v]))[0] for v in vs]
    left = [edge(np.array([1.0]), np.array([v]))[0] for v in vs[::-1][1:]]
    k.add("trim", tube(right + left, [0.009] * (len(right) + len(left))), GOLD, "head", fuse=False, surface="metal")
    k.add("hoodtop", ell((0, HOOD_C[1], HOOD_Z0 + (HOOD_Z1 - HOOD_Z0) * 0.985 - 0.012), (0.024, 0.023, 0.018)), WHITE, "head",
          fuse=False, surface="cloth")
    p.lash(k)


def dress(P):
    P.mouth = "cat"
    P.stripes = False             # the gown and the hood cover the back
    P.ear_axis = unit(0.95, 0.14, -0.06)
    P.clothes = clothes


if __name__ == "__main__":
    src, out = args()
    p.pikachu(src, out, dress)
