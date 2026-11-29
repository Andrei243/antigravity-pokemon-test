# Pikachu-Pop-Star sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pikachupopstar.py -- <the export's Pikachu-Pop-Star.glb> <out.glb>
#
# The design, from the drawing (the form has no 3D picture): the costumed Pikachu of pikachucosplay.py (its body, face and
# black heart of a tail) as a pop idol. Largest first: a frilled skirt standing out from the waist in three layers
# (pink, a deeper pink, a white petticoat longest), waved at the hem; a big pink bow on the left of the head with a
# purple and a cream ribbon hanging from its knot; a pink bow at the throat over a white bib with two cream buttons;
# pink shoes; fluffy white cuffs at the wrists; eyelashes and the base's open mouth. Left out: the sparkles drawn on
# the skirt and the bow.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import sibling, args, loop, sheet, outward, ell, ribbon, inside, unit

p = sibling("pikachucosplay")

PINK, DEEP, WHITE, PURPLE, CREAM, SHOE = "#F06EAA", "#C8467E", "#F6F4F8", "#7A4AA8", "#F6E8C4", "#E8508E"


def layer(z0, z1, r0, r1, wave, n=9):
    """A layer of the skirt: a cone of cloth from the waist out to a waved hem, its seam behind."""
    def at(u, v):
        th = math.pi + 2 * math.pi * u
        r = r0 + (r1 - r0) * v + wave * v * np.sin(n * th)
        return np.stack([r * np.sin(th), 0.004 - 0.93 * r * np.cos(th), z0 + (z1 - z0) * v], axis=-1)
    return outward(sheet(at, 109, 8, 0.008))


def clothes(k):
    z = lambda P: P[:, 2]
    # The skirt, longest underneath
    k.add("petticoat", layer(0.156, 0.068, 0.118, 0.205, 0.012), WHITE, "body", fuse=False, surface="cloth")
    k.add("skirt2", layer(0.161, 0.084, 0.12, 0.195, 0.014), DEEP, "body", fuse=False, surface="cloth")
    k.add("skirt", layer(0.168, 0.1, 0.122, 0.18, 0.012), PINK, "body", fuse=False, surface="cloth")
    # Pink shoes
    k.paint(lambda P: inside(z(P) - 0.05, 0.003), SHOE, on=["foot"])
    # A white bib down the chest with two cream buttons, and a pink bow at the throat
    c, n = p.body_at(0, 0.235)
    k.decal(c, n, (0.038, 0.05), WHITE, eps=0.003, rings=10, segs=48)
    for zz in (0.232, 0.205):
        b, nb = p.body_at(0, zz, lift=0.004)
        k.add("button", ell(b, (0.011, 0.006, 0.011)), CREAM, "body", fuse=False, surface="plastic")
    c, n = p.body_at(0, 0.272)
    for side in (1, -1):
        k.add("bowloop", ell(c + np.array([0.034 * side, -0.01, 0.003]), (0.034, 0.013, 0.023), (0, 16 * side, 0)),
              PINK, "body", fuse=False, surface="cloth")
    k.add("bowknot", ell(c + np.array([0, -0.017, 0.003]), (0.013, 0.009, 0.013)), DEEP, "body", fuse=False, surface="cloth")
    # Fluffy white cuffs
    A = np.array(p.ARM)
    ax = (A[2] - A[1]) / np.linalg.norm(A[2] - A[1])
    a = np.cross(ax, (0, 0, 1.0)); a /= np.linalg.norm(a)
    b = np.cross(ax, a)
    w = A[2] - ax * 0.002
    ring = [w + 0.031 * (math.cos(t) * a + math.sin(t) * b) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    k.add("cuff", loop(ring, [0.011, 0.015] * 8, seg=10), WHITE, "arm{s}", fuse=False, mirror=True, surface="fur")
    # The big bow on the left of the head: two pink loops, a deep pink knot, a purple and a cream ribbon hanging
    K = p.on_head((-0.42, -0.12, 0.9), 0.008)
    along = unit(1, 0, 0.42)
    for s, size in ((-1, 1.1), (1, 0.9)):
        k.add("hairloop", ell(K + along * 0.072 * s * size + np.array([0, -0.004, 0.006]), (0.074 * size, 0.026, 0.05 * size),
                              (0, -23, 0)), PINK, "head", fuse=False, surface="cloth")
    k.add("hairknot", ell(K + np.array([0, -0.01, 0]), (0.024, 0.02, 0.024)), DEEP, "head", fuse=False, surface="cloth")
    for i, col in enumerate((PURPLE, CREAM)):
        dx = -0.012 - 0.022 * i
        pts = [K + np.array([dx * 0.4, -0.012, -0.004]), K + np.array([dx - 0.02, -0.03, -0.03]),
               K + np.array([dx - 0.035, -0.035, -0.065])]
        k.add("hairribbon", ribbon(pts, [0.02, 0.022, 0.024], thick=0.009, face=(0.52, -0.85, 0.17)), col, "head",
              fuse=False, surface="cloth")
    p.lash(k)


def dress(P):
    P.clothes = clothes


if __name__ == "__main__":
    src, out = args()
    p.pikachu(src, out, dress)
