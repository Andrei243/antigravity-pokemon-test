# Pikachu-Phd sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pikachuphd.py -- <the export's Pikachu-Phd.glb> <out.glb>
#
# The design, from the drawing (the form has no 3D picture): the costumed Pikachu of pikachucosplay.py (its body, face and
# black heart of a tail) as a professor. Largest first: a white lab coat over the body and the arms, its skirts hanging
# open at the front and swept back toward +X; a green sweater in its opening with a brown V at the neck over a white
# collar; black trousers and shoes; a black mortarboard on the crown with a red cord and a Poke Ball on it hanging at
# +X; brown hair cut in a straight fringe over the brow, two brown braids hanging beside the cheeks, tied in green; round
# black glasses whose lenses are white with a black spiral (the eyes are the lenses, in every state); a small frown.
# Left out: what is in the coat's pocket and the paw raised to the cheek (the arms are the rest pose's).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import sibling, args, hull, torus, tube, cord, sheet, outward, ell, lathe, inside, srgb, unit, tri

p = sibling("pikachucosplay")

COAT, SWEATER, TRIM, HAIR, HAIR_DARK = "#F4F4F6", "#6EAE58", "#7A5434", "#8A5A38", "#6A4228"
CAP, BLACK, BALL_RED, BOW = "#26242C", "#26242C", "#E03A36", "#6CC05A"
CW, CK = srgb("#FFFFFF"), srgb("#1E1E26")


def lens(u, v):
    """A white lens with a black spiral of two turns."""
    r = np.sqrt(u * u + v * v)
    th = np.arctan2(v, u) / (2 * math.pi)
    c = np.tile(CW, (len(u), 1))
    c[(np.mod(r * 2.1 - th, 1.0) < 0.42) & (r > 0.08)] = CK
    return c


def clothes(k):
    z = lambda P: P[:, 2]
    x = lambda P: np.abs(P[:, 0])
    # The coat over the body and the sleeves, the trousers and shoes under it
    k.paint(lambda P: inside(0.13 - z(P), 0.003), COAT, on=["body", "chest", "arm"])
    k.paint(lambda P: inside(z(P) - 0.13, 0.003), BLACK, on=["body", "thigh", "foot", "tailroot"])
    # The green sweater in the coat's opening, a white collar in its V, a brown edge to the V
    vee = lambda P: inside(0.236 + 1.5 * x(P) - z(P), 0.0025)
    front = lambda P: inside(P[:, 1] + 0.02, 0.003)
    k.paint(lambda P: inside(x(P) - 0.068, 0.0025) * front(P) * inside(0.14 - z(P), 0.003) * inside(z(P) - 0.33, 0.003),
            SWEATER, on=["body", "chest"])
    k.paint(lambda P: inside(x(P) - 0.068, 0.0025) * front(P) * vee(P), COAT, on=["body", "chest"])
    for side in (1, -1):
        a, _ = p.body_at(0, 0.238)
        b, _ = p.body_at(34 * side, 0.3)
        k.paint(p.stroke([a, b], 0.0065), TRIM, on=["body", "chest"])
    # The coat's skirts: open at the front, hanging to the ankles, swept back toward +X
    def skirts(u, v):
        th = np.radians(42 + 276 * u)            # round the back from the front's +X side to its -X side
        r = 0.125 + 0.05 * v
        zz = 0.172 - 0.1 * v
        return np.stack([r * np.sin(th) + 0.035 * v ** 1.5, 0.006 - 0.92 * r * np.cos(th) + 0.03 * v ** 1.5, zz], axis=-1)
    k.add("coatskirt", outward(sheet(skirts, 60, 9, 0.01)), COAT, "body", fuse=False, surface="cloth")
    # Hair: a fringe cut straight over the brow, the crown brown under the cap
    E = p.on_head(p.DE)
    k.paint(lambda P: inside(E[2] + 0.034 + 0.004 * tri(P[:, 0] * 30) - 0.1 * np.clip((P[:, 1] + 0.02) / 0.1, 0, 1) - z(P), 0.0022), HAIR, on=["head"])
    # Two braids hanging beside the cheeks, tied in green
    for side in (1, -1):
        pts = [(0.112 * side, 0.03, 0.44), (0.152 * side, 0.026, 0.37), (0.158 * side, 0.01, 0.3), (0.15 * side, 0.0, 0.24)]
        for i, sh in enumerate(cord(pts, 0.017, strands=3, turns=3.5)):
            k.add(f"braid{'RL'[side < 0]}{i}", sh, HAIR if i != 1 else HAIR_DARK, "head", fuse=False, surface="hair")
        end = np.array(pts[-1])
        for s2 in (1, -1):
            k.add(f"tie{'RL'[side < 0]}", ell(end + np.array([0.016 * s2, -0.006, 0.0]), (0.017, 0.01, 0.012),
                                              (0, 25 * s2, 0)), BOW, "head", fuse=False, surface="cloth")
    # The glasses: a black rim round each lens, the bridge over the nose and the arms back to the ears
    pt, n, up, side = p.face_frame(p.DE)
    R = 0.036
    k.add("rim", torus(pt + n * 0.004, n, R, 0.0075), BLACK, "head", fuse=False, mirror=True, surface="plastic")
    inner = pt + n * 0.004 - side * R
    k.add("bridge", tube([inner, np.array([0, inner[1] - 0.008, inner[2] + 0.004]), inner * np.array([-1, 1, 1])],
                         [0.0065] * 3), BLACK, "head", fuse=False, surface="plastic")
    outer = pt + n * 0.004 + side * R
    k.add("temple", tube([outer, p.onto_head(outer + np.array([0.02, 0.06, 0.0]) ) + np.array([0.004, 0, 0]),
                          p.onto_head(np.array([0.135, 0.03, outer[2]])) + np.array([0.004, 0, 0])], [0.0065] * 3),
          BLACK, "head", fuse=False, mirror=True, surface="plastic")
    # The mortarboard: a skull cap, a square board over it, a red cord to a Poke Ball at +X
    k.add("skullcap", ell((0, -0.004, 0.482), (0.108, 0.102, 0.042)), CAP, "head", fuse=False, surface="cloth")
    t = math.radians(15)
    a, b = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])
    tilt = np.array([0, -0.12, 1.0]); tilt /= np.linalg.norm(tilt)
    c = np.array([0, -0.004, 0.528])
    corners = [c + a * sa * 0.082 + b * sb * 0.082 + tilt * st * 0.011 for sa in (1, -1) for sb in (1, -1) for st in (1, -1)]
    k.add("board", hull(corners), CAP, "head", fuse=False, surface="cloth")
    top = c + tilt * 0.012
    tip = c + a * 0.082 + b * 0.082 * 0.0 + np.array([0.0, 0.0, 0.004])
    ballc = np.array([0.142, -0.035, 0.462])
    k.add("tassel", tube([top, (top + tip) / 2 + np.array([0, 0, 0.006]), tip, ballc + np.array([0, 0, 0.02])],
                         [0.0075] * 4), BALL_RED, "head", fuse=False, surface="cloth")
    rb = 0.02
    k.add("ballred", lathe(ballc, (0, 0, 1), [(0, rb)] + [(rb * math.sin(q), rb * math.cos(q))
                                                           for q in np.linspace(0.25, math.pi / 2, 7)] + [(0, 0)]),
          BALL_RED, "head", fuse=False, surface="plastic")
    k.add("ballwhite", lathe(ballc, (0, 0, 1), [(0, -0.0005)] + [(rb * math.cos(q), -0.0005 - rb * math.sin(q))
                                                                 for q in np.linspace(0, math.pi / 2 - 0.25, 7)] + [(0, -rb)]),
          "#F4F4F4", "head", fuse=False, surface="plastic")
    k.add("ballband", torus(ballc, (0, 0, 1), rb * 0.97, 0.0035), BLACK, "head", fuse=False, surface="plastic")


def dress(P):
    P.mouth = "frown"
    P.stripes = False             # the coat covers the back
    P.eye = lens
    P.eye_half = (0.033, 0.033)
    P.lid = CW
    P.clothes = clothes


if __name__ == "__main__":
    src, out = args()
    p.pikachu(src, out, dress)
