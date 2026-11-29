# Darmanitan-Zen sculpted on the skeleton and clips of the game's own export of it (sculptkit.py), kin of
# darmanitan.py (imported as sibling("darmanitan")): its round black-rimmed eye, Darumaka's curls for brows, its way of
# placing marks on the ball (darumaka.py's on_ball, round_about, poly_mask, ovals, round_eyes).
#   blender --background --factory-startup --python sculpts/darmanitanzen.py -- <the export's .glb> <out.glb>
#
# The design, from the references: a daruma of stone, one teal-blue egg a little wider low than high, no legs. Across
# the upper face a paler blue mask whose lower edge is a zigzag pointing down at the middle; round white eyes with a
# bold dark rim and no pupil (a dark crescent inside), under two orange curls whose ends sweep out level; a dark zigzag
# line of a mouth under the mask; three tall pale ovals across the lower front. Pale blue-lilac limbs with dark
# grooves across them: the arms long flat paddles held against the sides of the egg from the shoulders down past its
# middle, and two small feet sticking out low at the front. Bones: body (0, 0, 0.28); head (0, -0.06, 0.44);
# armR (0.17, 0.02, 0.44).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, boxy, tri, outward, args, sibling

dm = sibling("darmanitan")
d = dm.d
BLUE, MASK, LIMB, GROOVE, CURL, LINE = "#5AA3C0", "#A8D3E6", "#A9C6E6", "#6B84A8", "#F2A055", "#33506A"

C = np.array([0.0, 0.0, 0.272])            # the egg's middle
R = np.array([0.215, 0.2, 0.272])


def egg(V):
    """A little wider low than high."""
    V = V.copy()
    s = 1 - 0.07 * V[:, 2]
    V[:, 0] *= s; V[:, 1] *= s
    return V


def arms(k):
    """Long flat paddles held against the egg's sides, grooved across."""
    PC = np.array([0.222, 0.015, 0.3])
    k.add("arm", ell(PC, (0.05, 0.09, 0.15), deform=boxy(2.6)), LIMB, "arm{s}", mirror=True, surface="shell")
    # the grooves: crisp dark lines painted across the paddle's outer face
    zs = PC[2] - 0.09 + 0.06 * np.arange(4)
    k.paint(lambda P: inside(np.abs(P[:, 2][:, None] - zs[None]).min(axis=1) - 0.0035, 0.0012)
            * inside(PC[0] + 0.022 - np.abs(P[:, 0]), 0.002) * inside(np.abs(P[:, 1] - PC[1]) - 0.07, 0.003),
            GROOVE)


def feet(k):
    """Two small pale feet sticking out low at the front, grooved."""
    FC = np.array([0.098, -0.152, 0.045])
    k.add("foot", ell(FC, (0.05, 0.06, 0.043), deform=boxy(2.4)), LIMB, "body", mirror=True, surface="shell")
    xs = FC[0] - 0.024 + 0.024 * np.arange(3)
    k.paint(lambda P: inside(np.abs(np.abs(P[:, 0])[:, None] - xs[None]).min(axis=1) - 0.0035, 0.0012)
            * inside(P[:, 1] - (FC[1] - 0.035), 0.002) * inside(P[:, 2] - 0.075, 0.003), GROOVE)


def curls(k):
    """Darumaka's curls, orange here, their ends swept out into points."""
    d.YELLOW = CURL                      # darumaka.py's brow() reads its colour from the module as it runs
    for side, nm in ((1, "R"), (-1, "L")):
        d.brow(k, f"curl{nm}", (side * 0.08, -0.094, 0.49), 0.026, 0.021, side)
        tip = [(side * 0.098, -0.1, 0.486), (side * 0.138, -0.09, 0.484), (side * 0.176, -0.068, 0.474)]
        k.add(f"curltip{nm}", outward(tube(tip, [0.017, 0.011, 0.003], seg=16, per=4)), CURL, "head", fuse=False,
              surface="fur")


def face(k):
    """The pale mask across the upper face, its lower edge a zigzag; a dark zigzag mouth under it; the ovals."""
    MASK_PTS = [(-0.22, 0.47), (-0.1, 0.5), (0.0, 0.51), (0.1, 0.5), (0.22, 0.47), (0.21, 0.385),
                (0.15, 0.405), (0.1, 0.37), (0.05, 0.39), (0.0, 0.345), (-0.05, 0.39), (-0.1, 0.37),
                (-0.15, 0.405), (-0.21, 0.385)]
    k.paint(lambda P: d.poly_mask(*d.round_about(P, C, R[0]), MASK_PTS) * (P[:, 1] < C[1] - 0.05), MASK,
            on=["egg"])

    def mouth(P):
        x, z = d.round_about(P, C, R[0])
        line = 0.305 + 0.026 * tri(x / 0.09 + 0.5)
        return inside(np.abs(z - line) - 0.0045, 0.0015) * inside(np.abs(x) - 0.16, 0.003) * (P[:, 1] < C[1] - 0.1)
    k.paint(mouth, LINE, on=["egg"])
    d.ovals(k, C, R, (-0.42, 0.0, 0.42), 0.18, (0.022, 0.044), MASK)


def eye_open(u, v):
    """Darmanitan's bold dark rim on white, but no pupil (both pictures): a dark crescent in its lower inner side."""
    r = np.hypot(u, v)
    rim = 1 - inside(r - 0.76, 0.016)
    a = np.arctan2(v, -u)                      # 0 toward the nose, below nought downward
    arc = inside(np.abs(r - 0.42) - 0.075, 0.02) * inside(np.abs(a + 0.75) - 0.95, 0.06)
    ink = np.maximum(rim, arc)
    return srgb(d.WHITE)[None] * (1 - ink[:, None]) + srgb(d.INK)[None] * ink[:, None]


def darmanitan_zen(src, out):
    k = Kit(src, coat="shell")
    k.add("egg", ell(C, R, deform=egg), BLUE, "body")
    k.add("eggtop", ell(C + (0, -0.006, 0.07), R * (0.9, 0.9, 0.7)), BLUE, "head")
    arms(k)
    feet(k)
    curls(k)
    face(k)
    k.build(voxel=0.006, smooth=3, band=0.005)
    k.eye_states(lambda s: d.round_eyes(k, C, R, 0.4, 0.428, (0.036, 0.038), s, lid=MASK, look=eye_open))
    k.export(out)


if __name__ == "__main__":
    darmanitan_zen(*args())
