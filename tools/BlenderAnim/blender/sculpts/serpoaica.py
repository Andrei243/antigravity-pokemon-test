# Serpoaica sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/serpoaica.py -- <the export's Serpoaica.glb> <out.glb>
# Carpathia No. 10171, the reed-bed water snake (CP-dex-3b-river-and-caves-more.md, 171), grown from Serpel (serpel.py:
# the same line laid through the chain of joints, its palette, its checks, its fins of water and its round eye). From
# its picture: the same olive snake grown long and heavy in broad open loops, the neck raised high in an S; the checks
# larger and blacker, the yellowish belly banded by broad scales; the head a broad arrow with its jaws open, two long
# white fangs, a dark forked tongue and short drips of green-yellow venom from the fangs; a fierce eye under a heavy
# brow; the fins of water grown: two tall many-pointed fins swept back from the head, a tall frill down the back of the
# neck and over the rear loop, a broad fan at the tail's end. The picture's splashes and flying droplets are drawn
# effects and are left out; the brief's "swims with its head raised" is the raised neck.
# The export has no sculptor in the game: a generated serpent on body and tail (-0.159, 0.196, 0.099), seg1
# (-0.219, -0.037, 0.095), seg2 (0, -0.171, 0.091), seg3 (0.219, -0.037, 0.087), seg4 (0.088, -0.18, 0.376) up the
# neck, head (0, -0.22, 0.524).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, unit, args, sibling

sp = sibling("serpel")
vi = sibling("viperin")
ek = sp.ek

CHECK = "#20240F"          # Serpel's checks grown blacker
BELLY = "#DCD77A"          # the belly grown yellower
SCUTE = "#A9A456"          # the seams between its broad scales
MAW = "#3E2832"
FANG = "#F2EEE2"
VENOM = "#A6DE48"

LINE = [(0.22, 0.38, 0.034), (0.11, 0.43, 0.036), (-0.02, 0.4, 0.04), (-0.12, 0.31, 0.048), (-0.17, 0.19, 0.056),
        (-0.235, 0.06, 0.06), (-0.215, -0.07, 0.061), (-0.12, -0.18, 0.061), (0.0, -0.22, 0.061), (0.13, -0.19, 0.061),
        (0.23, -0.1, 0.061), (0.255, 0.0, 0.062), (0.22, 0.09, 0.072), (0.16, 0.075, 0.15), (0.115, 0.005, 0.25),
        (0.095, -0.075, 0.35), (0.07, -0.15, 0.43), (0.03, -0.21, 0.49), (0.0, -0.245, 0.522)]
RADS = [0.016, 0.028, 0.038, 0.048, 0.055, 0.06, 0.061, 0.061, 0.061, 0.061, 0.061, 0.06, 0.058, 0.056, 0.053, 0.05,
        0.048, 0.047, 0.047]
BONES = ["tail", "tail", "tail", "tail", "body", "seg1", "seg1", "seg2", "seg2", "seg3", "seg3", "seg3", "seg3", "seg3",
         "seg3", "seg4", "seg4", "head"]
HC = np.array([0.0, -0.33, 0.55])          # the head's middle
HS = 1.5


def head(k):
    """Serpel's head grown into a broad arrow with its jaws open: the upper jaw and its brows, the lower jaw dropped,
    the maw carved between, the fangs, the tongue and the venom."""
    def hp(p):
        return HC + np.array(p, float) * HS
    def arrow(V):
        V = V.copy()
        t = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.38 * t
        V[:, 2] *= 1 - 0.15 * t
        return V
    k.add("skull", ell(hp((0, -0.008, 0.008)), np.array((0.056, 0.08, 0.03)) * HS, rot=(-6, 0, 0), deform=arrow),
          sp.OLIVE, "head")
    k.add("jaws", ell(hp((0, 0.03, -0.004)), np.array((0.06, 0.05, 0.036)) * HS), sp.OLIVE, "head")
    k.add("chin", ell(hp((0, -0.02, -0.036)), np.array((0.044, 0.066, 0.016)) * HS, rot=(-18, 0, 0), deform=arrow),
          BELLY, "head")
    for s, side in ((1, "R"), (-1, "L")):
        k.add(f"brow{side}", ell(hp((0.033 * s, -0.022, 0.027)), np.array((0.02, 0.028, 0.012)) * HS,
                                 rot=(0, 0, -16 * s)), sp.OLIVE, "head")
    k.add("maw", ell(hp((0, -0.045, -0.018)), np.array((0.038, 0.058, 0.014)) * HS, rot=(-8, 0, 0)), MAW, "head",
          carve=True)
    lip = hp((0, 0, -0.006))[2]
    k.paint(lambda P: inside(P[:, 2] - lip, 0.002) * inside(np.linalg.norm(P - HC, axis=1) - 0.11 * HS, 0.004)
            * (P[:, 1] < HC[1] + 0.045 * HS), BELLY, on=["skull", "jaws"])
    def crown(P):
        q = (P - HC) / HS
        m = np.zeros(len(P))
        for x, y in ((0.0, 0.03), (0.022, 0.004), (-0.022, 0.004), (0.0, -0.028), (0.03, 0.045), (-0.03, 0.045)):
            d = (np.abs(q[:, 0] - x) ** 4 + np.abs(q[:, 1] - y) ** 4) ** 0.25 - 0.0085
            m = np.maximum(m, inside(d, 0.0015))
        return m * (q[:, 2] > 0.02)
    k.paint(crown, CHECK, on=["skull", "jaws"])
    # the fangs from the upper jaw's front corners, a short lobe of venom at each tip, the tongue
    for s, side in ((1, "R"), (-1, "L")):
        a = hp((0.02 * s, -0.064, -0.008))
        b = hp((0.019 * s, -0.06, -0.034))
        k.add(f"fang{side}", blade([a, (a + b) / 2, b], [0.011, 0.008, 0.0035], (0, 1, 0), 0.8), FANG, "head",
              fuse=False, surface="shell")
        d0 = b + np.array((0, 0, -0.002))
        k.add(f"drip{side}", tube([d0, d0 + (0.0, -0.002, -0.02), d0 + (0.001 * s, -0.001, -0.032)],
                                  [0.0085, 0.009, 0.0095]), VENOM, "head", fuse=False)
    sp.forked_tongue(k, hp((0, -0.05, -0.022)), (0, -0.6, -1.0), 0.07, 0.009, sp.TONGUE)
    return hp


def serpoaica(src, out):
    k = Kit(src, coat="scales")
    line = ek.Line(LINE, RADS, rise=(0.11, 0.22))
    line.tubes(k, BONES, sp.OLIVE)
    k.add("nape", tube([LINE[-2], LINE[-1], HC + (0, 0.05, -0.005)], [0.047, 0.047, 0.046]), sp.OLIVE, "head")
    hp = head(k)

    n = len(LINE) - 1
    k.paint(ek.belly(line, 0.6, n - 0.6, width=0.42, edge=0.004), BELLY, on=["seg", "nape"])
    k.paint(vi.scutes(line, 4.0, n - 0.6, 0.042, width=0.45), SCUTE, on=["seg", "nape"])
    k.paint(sp.checks(line, 0.4, n - 0.3, 0.072, 0.03), CHECK, on=["seg", "nape"])

    sp.head_fins(k, hp((0.026, 0.028, 0.016)), 1.0, sp.FIN, points=5)
    bone_of = sp.bone_at(BONES)
    sp.frill(k, line, 12.6, 17.4, 0.24, 0.068, bone_of, sp.FIN, 0.015)
    sp.frill(k, line, 3.0, 5.6, 0.26, 0.056, bone_of, sp.FIN, 0.015, name="rear")
    sp.tail_fin(k, line, 0.15, 0.1, sp.FIN, "tail", 0.014)

    E = hp((0.04, -0.02, 0.012))
    lay = vi.lay_eyes(k, E, unit(0.8, -0.5, 0.34), (0.019 * HS, 0.019 * HS), sp.OLIVE, ink=sp.INK, iris=sp.IRIS,
                      slit=0.42, cut=vi.brow_cut(0.42, 0.3), fierce_slope=0.5)
    k.build(voxel=0.006, smooth=4, band=0.006, wband=0.05)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    serpoaica(*args())
