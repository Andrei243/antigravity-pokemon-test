# Paienjenis sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/paienjenis.py -- <the export's Paienjenis.glb> <out.glb>
#
# Carpathia No. 10166, Paianjenel grown into the Lace Weaver (brief CP-dex-3b, "166. Paienjenis"), built by
# paianjenel.py's spider() with a frame of its own. From its picture: a great ovoid abdomen, dark velvety navy-black,
# raised at the back, with a pale cream lace pattern: a fleur down its midline, curling arcs down its flanks and a
# band of scallops round its rear; a small dark cephalothorax with a cream crescent behind its eight pale blue eyes;
# cream fangs and palps; long jointed legs, dark with cream knuckles and cream feet. The lace webs the picture strings
# behind it (and the brief's cave hall) are scenery and are left out: the lace is carried on the abdomen's pattern.
# The game has no sculptor for it: the generated insect's skeleton, as Paianjenel's; the wing bones are not used.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import srgb, inside, smoothstep, args, sibling
from mathutils import Euler

pj = sibling("paianjenel")

DARK, NAVY, LACE = "#252A3A", "#1C2130", "#DCD3BA"
TILT = 18                                        # the abdomen raised at its back, degrees

PAIENJENIS = dict(
    name="Paienjenis",
    coat="fur",
    ceph=((0.0, -0.15, 0.27), (0.1, 0.1, 0.08)),
    face=((0.0, -0.21, 0.28), (0.09, 0.068, 0.078)),
    abd=((0.0, 0.18, 0.39), (0.222, 0.305, 0.205), (TILT, 0, 0)),
    legs=[((0.06, -0.19, 0.255), (0.16, -0.32, 0.45), (0.23, -0.46, 0.18), (0.25, -0.55, 0.012), "leg{s}"),
          ((0.08, -0.145, 0.26), (0.205, -0.2, 0.43), (0.275, -0.27, 0.17), (0.29, -0.31, 0.012), "leg{s}"),
          ((0.085, -0.105, 0.26), (0.255, 0.0, 0.42), (0.295, 0.12, 0.17), (0.31, 0.17, 0.012), "hind{s}"),
          ((0.066, -0.07, 0.255), (0.245, 0.17, 0.45), (0.265, 0.38, 0.18), (0.275, 0.51, 0.012), "hind{s}")],
    leg_r=(0.019, 0.0165, 0.0135, 0.011),
    knuckle=0.021,
    colours=dict(body=DARK, abd=NAVY, leg=DARK, knuckle=LACE, tip="#CFC5AA", fang=LACE, spin=LACE),
    eye=dict(fill="#A9DCF5", glint="#FFFFFF", pupil="#4C8FC4", lid=DARK, ink="#A9DCF5", small="#8CC8EA",
             smallglint="#E4F4FD", half=(0.021, 0.021),
             at=(0.46, 0.18), smalls=((0.3, 0.95, 0.46), (0.95, 0.62, 0.42), (1.05, 0.08, 0.4))),
    voxel=0.006,
)


def local(P, F):
    """Points in the abdomen's own frame, each axis over its radius (x across, y back along it, z up)."""
    ac, ar, rot = F["abd"]
    m = np.array(Euler([math.radians(a) for a in rot]).to_matrix())
    return ((P - np.array(ac)) @ m) / np.array(ar)


def lace(k, F):
    ac, ar, _ = F["abd"]
    def fleur(P):
        q = local(P, F)
        y = q[:, 1]
        w = (0.05 + 0.24 * np.exp(-((y + 0.25) / 0.17) ** 2) + 0.15 * np.exp(-((y - 0.3) / 0.13) ** 2)
             + 0.08 * np.exp(-((y + 0.7) / 0.1) ** 2))
        top = inside(0.25 - q[:, 2], 0.03)
        return top * inside(np.abs(q[:, 0]) - w, 0.02) * inside(np.abs(y) - 0.82, 0.03)
    def hollow(P):
        # the fleur's dark heart, so that it reads as a lace motif and not a stripe
        q = local(P, F)
        y = q[:, 1]
        d = np.sqrt((q[:, 0] / 0.11) ** 2 + ((y + 0.25) / 0.1) ** 2)
        return inside(d - 1, 0.08) * inside(0.25 - q[:, 2], 0.03)
    def arcs(P):
        q = local(P, F)
        y = q[:, 1]
        ang = np.abs(np.arctan2(q[:, 0], q[:, 2]))
        m = np.zeros(len(P))
        for a0, y0, b, c in ((0.75, -0.35, 0.55, 1.3), (1.05, 0.05, 0.6, 1.1), (1.4, 0.45, 0.5, 1.2)):
            curve = a0 + b * (y - y0) + c * (y - y0) ** 2
            band = inside(np.abs(ang - curve) - 0.06, 0.02) * inside(np.abs(y - y0) - 0.42, 0.04)
            m = np.maximum(m, band)
        return m * inside(np.abs(y) - 0.85, 0.03)
    def scallops(P):
        # a band of scallops round the rear, the lace's edge, seen by the back camera
        q = local(P, F)
        y = q[:, 1]
        ang = np.arctan2(q[:, 0], q[:, 2])
        edge = 0.55 + 0.07 * np.abs(np.sin(ang * 6))
        return inside(np.abs(y - edge) - 0.045, 0.02) * (y > 0.3)
    k.paint(arcs, LACE, on=["abdomen"])
    k.paint(scallops, LACE, on=["abdomen"])
    k.paint(fleur, LACE, on=["abdomen"])
    k.paint(hollow, NAVY, on=["abdomen"])
    # a cream crescent on the cephalothorax behind the eyes
    cc, cr = F["ceph"]
    def crescent(P):
        x, y, z = P[:, 0] / cr[0], (P[:, 1] - cc[1]) / cr[1], (P[:, 2] - cc[2]) / cr[2]
        r = np.sqrt(x * x + (y - 0.35) ** 2)
        return inside(np.abs(r - 0.55) - 0.1, 0.04) * (y < 0.4) * inside(0.25 - z, 0.05)
    k.paint(crescent, LACE, on=["ceph"])


if __name__ == "__main__":
    pj.spider(*args(), PAIENJENIS, pattern=lace)
