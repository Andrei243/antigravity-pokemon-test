# Basculin's Blue-Striped and White-Striped Forms, built by the kit's variant() from basculin.py (the Red-Striped Form,
# which builds as it is read: function=None, so its src and out are this run's command line):
#   blender --background --factory-startup --python sculpts/basculinbluestriped.py -- <the export's Basculin-Blue-Striped.glb> <out.glb>
#
# From the pictures. Blue-Striped: the Red-Striped fish with its stripe and its iris blue, the body the same green.
# White-Striped (Hisui): a darker green, the stripe a pale icy white, the iris a pale cyan; the dark cap runs on down
# the forehead to the upper lip as a broad band edged in the pale stripe, and the mouth hangs open, pink inside, a row
# of white teeth along each jaw.
# The family's tables are FORMS below; basculinwhitestriped.py calls basculin_form() with its own name.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, ell, hull, inside, args

b = sibling("basculin")

MOUTH, TOOTH = "#C85A62", "#F6F4EE"
WS_CAP, WS_STRIPE = "#344048", "#CDEFEE"


def white_open_mouth(k):
    """The White-Striped Form's own: the cap's band down the forehead and the open mouth with its teeth."""
    # The band of the cap down the forehead to the upper lip, the pale stripe along its edges
    def band(P, w):
        front = inside(P[:, 1] + 0.06, 0.003) * inside(np.abs(P[:, 0]) - w, 0.0025) * inside(0.232 - P[:, 2], 0.003)
        return front
    k.paint(lambda P: band(P, 0.042 + b.STRIPE), WS_STRIPE)
    k.paint(lambda P: band(P, 0.042), WS_CAP)
    # The open mouth: a hollow between the upper lip and the jutting lower jaw, pink inside
    MC, MR = np.array([0.0, -0.2, 0.205]), np.array([0.066, 0.07, 0.03])
    k.add("mouth", ell(MC, MR, sub=4), MOUTH, "head", carve=True)
    k.paint(lambda P: inside(np.linalg.norm((P - MC) / (MR * 1.05), axis=1) - 1, 0.02), MOUTH)
    # Teeth along each jaw: upper ones hanging from the lip (the dome's front at the hollow's top), lower ones up
    # from the jutting jaw's front
    dz = (0.236 - b.DOME_C[2]) / b.DOME_R[2]
    for i, x in enumerate((-0.042, -0.014, 0.014, 0.042)):
        lip = b.DOME_C[1] - b.DOME_R[1] * np.sqrt(1 - (x / b.DOME_R[0]) ** 2 - dz * dz)
        y = lip + 0.01
        up = [(x - 0.01, y, 0.244), (x + 0.01, y, 0.244), (x, y + 0.012, 0.244), (x, y - 0.006, 0.244), (x, y - 0.002, 0.214)]
        y = -0.226 + 0.02 * (x / 0.05) ** 2
        lo = [(x - 0.01, y, 0.17), (x + 0.01, y, 0.17), (x, y + 0.012, 0.17), (x, y - 0.006, 0.17), (x, y - 0.002, 0.2)]
        k.add(f"toothU{i}", hull(up), TOOTH, "head", fuse=False, surface="shell")
        k.add(f"toothL{i}", hull(lo), TOOTH, "head", fuse=False, surface="shell")


# Each form: the colours as basculin.py writes them, swapped; and its own parts
FORMS = {
    "Blue-Striped": dict(recolor={b.RED: "#2C7EE2", b.IRIS: "#2460CC"}),
    "White-Striped": dict(recolor={b.GREEN: "#4E8C34", b.CAP: WS_CAP, b.RED: WS_STRIPE, b.IRIS: "#A6DCE6"},
                          own=white_open_mouth),
}


def basculin_form(src, out, which):
    f = FORMS[which]
    variant("basculin", None, src, out, recolor=f.get("recolor"), skip=f.get("skip", ()), own=f.get("own"))


if __name__ == "__main__":
    basculin_form(*args(), "Blue-Striped")
