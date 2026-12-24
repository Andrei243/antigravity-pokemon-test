# Pyroar-Female sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pyroarfemale.py -- <the export's Pyroar-Female.glb> <out.glb>
#
# The base with changes: pyroar.py (the male) builds on a kit of its own module, so its body, legs, dark back, face,
# nose, mouth and eyes are its own functions run here on this form's kit (sibling), the eyes to the digit. From her
# one picture (the 3D model): no mane. In its place one long lock of red striped gold up its middle, rising from a
# point between the brows, arching high over the crown and streaming back above her back in a broad band that turns
# its face to the side as it goes and ends in a point past her rump, out to her right. With no mane to hide it the
# head is whole: a round tan skull behind the male's narrow face, round ears dark inside, tufts of tan fur fanning out
# over the cheeks, a thick tan neck down to a chest that ends in a point of fur; her tail is the male's, hanging low
# and curling up at its tan tip.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, sheet, spline, inside, unit, args, sibling

p = sibling("pyroar_first")
TAN, DARK, RED, GOLD, BROW = p.TAN, p.DARK, p.RED, p.GOLD, p.BROW
EARIN = "#6E5546"
F, FR = p.F, p.FR

# --- the lock: its middle line, its width at each point, and how far it turns its face to the side ----------------------
LOCK = [(0.0, -0.352, 0.56), (0.0, -0.335, 0.63), (0.0, -0.282, 0.7), (0.0, -0.19, 0.728), (0.02, -0.07, 0.69),
        (0.05, 0.05, 0.59), (0.09, 0.17, 0.545), (0.13, 0.28, 0.535), (0.165, 0.37, 0.565)]
LOCK_W = [0.026, 0.085, 0.125, 0.14, 0.14, 0.13, 0.11, 0.075, 0.014]
LOCK_TWIST = [0, 0, 0, 0, 10, 30, 50, 62, 66]
LOCK_THICK = 0.045
STATIONS = 80


def lock_frame():
    """Stations along the lock: points, width directions (level across its line, then turned) and widths."""
    P = spline(LOCK, n=STATIONS)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    t = np.linspace(0, len(LOCK) - 1, STATIONS)
    W = np.interp(t, np.arange(len(LOCK)), LOCK_W)
    tw = np.radians(np.interp(t, np.arange(len(LOCK)), LOCK_TWIST))
    A0 = np.stack([T[:, 1], -T[:, 0], np.zeros(STATIONS)], 1)
    A0 /= np.linalg.norm(A0, axis=1, keepdims=True)
    B0 = np.cross(T, A0)
    A = A0 * np.cos(tw)[:, None] + B0 * np.sin(tw)[:, None]
    return P, A, W


def add_lock(k):
    P, A, W = lock_frame()
    def at(u, v):
        i = np.clip((u * (STATIONS - 1)).round().astype(int), 0, STATIONS - 1)
        return P[i] + A[i] * ((v - 0.5) * np.maximum(W[i], 0.008))[..., None]
    k.add("lock", sheet(at, STATIONS, 9, LOCK_THICK), RED, "head")

    # the gold stripe up its middle, narrowing to the point
    def stripe(Q):
        out = np.zeros(len(Q))
        for a in range(0, len(Q), 4000):
            q = Q[a:a + 4000]
            j = ((q[:, None, :] - P[None]) ** 2).sum(2).argmin(1)
            off = np.abs(((q - P[j]) * A[j]).sum(1))
            out[a:a + 4000] = inside(off - 0.17 * W[j], 0.0025) * (j < STATIONS - 3)
        return out
    k.paint(stripe, GOLD, on=["lock"])


def add_head(k):
    """The whole head the mane hid: a round skull behind the face, round ears, cheek tufts, a thick neck."""
    k.add("skull", ell(F + (0, 0.03, 0.012), (0.07, 0.068, 0.07)), TAN, "head")
    k.add("throat", tube([(0, -0.13, 0.37), (0, -0.2, 0.43), (0, -0.265, 0.49)], [0.08, 0.074, 0.062]), TAN, "head")
    k.add("ear", ell(F + (0.056, 0.022, 0.07), (0.028, 0.015, 0.029), rot=(0, -28, 0)), TAN, "head", mirror=True)
    k.paint(lambda Q: inside(np.hypot((np.abs(Q[:, 0]) - 0.059) / 0.018, (Q[:, 2] - F[2] - 0.072) / 0.019) - 1, 0.002)
            * (Q[:, 1] < F[1] + 0.015), EARIN, on=["ear"])
    for i, (z, ln, dz) in enumerate(((0.515, 0.045, -0.3), (0.488, 0.04, -0.75))):
        base = np.array((0.05, F[1] + 0.012, z))
        d = unit(1, 0.25, dz)
        k.add(f"cheek{i}", blade([base, base + d * ln * 0.5, base + d * ln], [0.026, 0.017, 0.004], (0, 1, 0), 0.5),
              TAN, "head", mirror=True)
    # her chest tan up to the throat (the male's dark there lay under his bib)
    k.paint(lambda Q: inside(Q[:, 1] + 0.15, 0.006) * inside(np.abs(Q[:, 0]) - 0.075, 0.006), TAN, on=["chest"])
    # the point of fur on the chest
    k.add("chesttuft", blade([(0, -0.2, 0.35), (0, -0.215, 0.3), (0, -0.205, 0.255)], [0.04, 0.026, 0.004],
                             (0, 1, 0), 0.5), TAN, "body")


def pyroar_female(src, out):
    k = p.k = Kit(src, coat="fur")
    p.TAIL = [(0.0, 0.2, 0.36), (0.015, 0.27, 0.34), (0.04, 0.33, 0.28), (0.07, 0.37, 0.2), (0.095, 0.4, 0.15),
              (0.12, 0.44, 0.155)]
    p.add_body()
    p.add_legs()
    p.add_back()
    p.add_tail()
    p.add_face()
    add_head(k)
    p.add_face_marks()
    add_lock(k)
    p.add_nose()
    p.add_mouth()
    k.build(voxel=0.0072, smooth=4, band=0.006, wband=0.06)
    k.eye_states(p.eyes)
    k.export(out)


if __name__ == "__main__":
    pyroar_female(*args())
