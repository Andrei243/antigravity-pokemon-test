# Necrozma-Dusk (Dusk Mane Necrozma): Solgaleo (solgaleo.py, untouched) worn by Necrozma, through the kit's variant():
#   blender --background --factory-startup --python sculpts/necrozmadusk.py -- <Necrozma-Dusk.glb export> <out.glb>
#
# The form's skeleton is Solgaleo's to the digit, so the body is Solgaleo's own build, recoloured and armoured; the
# armour's facets are Necrozma's own helpers (sibling("necrozma_first"): point_along, box_along, hexring, its rainbow eye).
# From the pictures: Solgaleo's lion in a pale cream glowing gold, its mane's slashes and leg bands yellow, under black
# prisms of Necrozma: a black helm over the upper face (the visor's place) and the muzzle, Solgaleo's slanting eyes in it
# turned cyan, Necrozma's rainbow triangle on the brow; two long black spikes rising from the crown, one nearly upright
# at the front and one swept back over the mane; Necrozma's two hand-prisms laid along the back, one a side, from over
# the shoulders to past the rump, rising behind to a point, each with a pale panel near its end, a block of them hanging
# over each shoulder; black guards on the forelegs with a spike at the knee, black paws, gold claws; black blades
# hanging under the jaw from the mane's front. The thin pale tail hangs behind and curls (the gold-rimmed oval is not in
# the pictures).
# Masses ranked from the pictures: the back's prisms with the shoulder blocks, the mane, the head with its spikes, the
# legs. The export stands 0.79 tall as Solgaleo's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (variant, args, sibling, hull, tube, ell, srgb, inside, unit, polygon, on_ell)

nz = sibling("necrozma_first")
sg = sibling("solgaleo_first")        # its colours and frame, as solgaleo.py writes them

CREAM, CREAMSHADE = "#FBF1D2", "#EFDDA6"
YELLOW = "#F6C42C"
BLACK, FACET = nz.BLACK, nz.FACET
CYAN, CYANINK = "#8EEFF8", "#0C3A4E"
PANEL = "#F4ECD2"

H, HR = sg.H, sg.HR

RECOLOR = {
    sg.WHITE: CREAM, sg.SHADE: CREAMSHADE,
    sg.ORANGE: YELLOW,                      # the mane's slashes and the legs' bands
    sg.DARK: BLACK,                         # the paws and the flanks' patches go to the armour's black
    sg.BLUE: BLACK, sg.BLUELIGHT: BLACK,    # the visor is the helm's front, the eyes' lid black
    sg.EYEW: CYAN, sg.EYEINK: CYANINK,
    sg.MOUTH: BLACK, sg.MOUTHIN: BLACK,     # the muzzle is under the helm
}
SKIP = ("tail", "tailrim", "tailtip", "ray*")      # the gold rays: the pictures have cream ones (rays below)


def helm(k):
    # the helm: the upper face and the muzzle black, the chin left pale
    def mask(P):
        return inside((H[2] - 0.058) - P[:, 2], 0.004) * inside(P[:, 1] - (H[1] + 0.05), 0.004)
    k.paint(mask, BLACK, on=["head", "muzzle"])
    # the crown over the head's top and back, faceted as Necrozma's
    c = H + np.array([0, 0.02, 0.0])
    k.add("dcrown", hull([c + (x * s, y, z) for s in (1, -1) for x, y, z in
                          ((0.07, -0.03, 0.06), (0.05, -0.07, 0.085), (0.075, 0.06, 0.05), (0.04, 0.02, 0.125),
                           (0.03, -0.05, 0.11))]
                         + [c + (0, -0.085, 0.1), c + (0, 0.08, 0.07), c + (0, 0.0, 0.15)]), BLACK, "head",
          fuse=False, surface="shell")
    # the two long spikes, solid: one nearly upright at the front, one swept back over the mane
    k.add("dhorn", nz.point_along(c + (0.018, -0.045, 0.12), (0.06, 0.32, 1.0), 0.27, 0.05, 0.036), BLACK, "head",
          fuse=False, surface="shell")
    k.add("dhorn2", nz.point_along(c + (-0.02, 0.03, 0.125), (-0.12, 0.85, 0.62), 0.33, 0.05, 0.036), FACET, "head",
          fuse=False, surface="shell")
    # short blades fanning from the crown's sides, and two down the cheeks
    k.add("dside", nz.point_along(c + (0.065, 0.0, 0.07), (0.85, 0.45, 0.35), 0.1, 0.04, 0.03), FACET, "head",
          fuse=False, mirror=True, surface="shell")
    k.add("dcheek", nz.point_along(H + (0.082, -0.03, -0.01), (0.45, -0.25, -0.86), 0.09, 0.036, 0.028), BLACK,
          "head", fuse=False, mirror=True, surface="shell")
    # black blades hanging under the jaw from the mane's front
    for i, (x, dx) in enumerate(((0.0, 0.0), (0.07, 0.25))):
        k.add(f"dbeard{i}", nz.point_along((x, -0.31, 0.47), (dx, -0.35, -0.94), 0.13, 0.045, 0.034), BLACK,
              "body", fuse=False, mirror=x > 0, surface="shell")


def brow(k):
    # Necrozma's rainbow triangle on the brow, over the black, in every state
    p, n = on_ell(H, HR, (0, -1, 0.85))
    k.decal(p, n, (0.034, 0.03), nz.open_eye, outline=polygon(nz.TRI), eps=0.005, rings=20, segs=56)


def back(k):
    """Necrozma's two hand-prisms laid along the back, rising behind to a point, a pale panel near each end."""
    for s in (1, -1):
        def P(x, y, z):
            return (x * s, y, z)
        # a broad faceted saddle over its half of the back, hanging down the flank, its top rising behind
        pts = []
        for y, top in ((-0.2, 0.625), (0.05, 0.64), (0.27, 0.68)):
            pts += [P(0.008, y, top), P(0.1, y, top - 0.008), P(0.158, y, top - 0.06), P(0.168, y, 0.47),
                    P(0.13, y, 0.45)]
        k.add("dprism" + ("R" if s > 0 else "L"), hull(pts + [P(0.09, -0.25, 0.58)]), BLACK, "body", fuse=False,
              surface="shell")
        # its end: a point rising behind the rump
        end = [P(0.012, 0.25, 0.672), P(0.1, 0.25, 0.664), P(0.15, 0.25, 0.6), P(0.1, 0.25, 0.56), P(0.03, 0.25, 0.6)]
        k.add("dprismend" + ("R" if s > 0 else "L"), hull(end + [P(0.07, 0.52, 0.74)]), FACET, "body",
              fuse=False, surface="shell")
        # the pale panel on the saddle's top near its end
        k.add("dpanel" + ("R" if s > 0 else "L"),
              hull([P(x, y, z + dz) for x in (0.035, 0.09) for y, z in ((0.1, 0.649), (0.23, 0.669))
                    for dz in (0.0, 0.007)]),
              PANEL, "body", fuse=False, surface="shell")
        # the block hanging over the shoulder and the upper foreleg, standing out beside the mane's lower half and
        # in front of it, so the front camera sees it
        k.add("dshoulder" + ("R" if s > 0 else "L"),
              hull([P(x, y, z) for x, y, z in ((0.13, -0.33, 0.56), (0.25, -0.3, 0.48), (0.26, -0.1, 0.48),
                                                  (0.14, -0.06, 0.58), (0.22, -0.3, 0.28), (0.2, -0.1, 0.3),
                                                  (0.13, -0.34, 0.36), (0.275, -0.2, 0.38), (0.12, -0.12, 0.36))]),
              BLACK, "leg" + ("R" if s > 0 else "L"), fuse=False, surface="shell")
    # the flanks' black patches of Solgaleo are not in the pictures: the trunk cream again
    k.paint(lambda P: np.ones(len(P)), CREAM, on=["middle", "chest", "rump"])


def legs(k):
    """Black guards down the forelegs' fronts with a spike at the knee."""
    for s in (1, -1):
        sd = "R" if s > 0 else "L"
        x, y = sg.LEG_X * s, sg.FORE_Y
        # from the paw to above the knee, round the leg's front and sides
        k.add("dguard" + sd, nz.box_along((x, y - 0.035, 0.36), (x + 0.004 * s, y - 0.045, 0.06), 0.115, 0.09, 0.1,
                                          0.08, up=(0, -1, 0.1)), BLACK, "leg" + sd, fuse=False, surface="shell")
        k.add("dknee" + sd, nz.point_along((x, y - 0.075, 0.3), (0.2 * s, -1, 0.35), 0.08, 0.055, 0.04), FACET,
              "leg" + sd, fuse=False, surface="shell")
        # a black cuff over each hind paw's top
        hx, hy = sg.LEG_X * s, sg.HIND_Y
        k.add("dhindguard" + sd, nz.box_along((hx, hy - 0.035, 0.15), (hx, hy - 0.045, 0.07), 0.07, 0.045, 0.075,
                                              0.045, up=(0, -1, 0.1)), BLACK, "hind" + sd, fuse=False, surface="shell")


def tail(k):
    # the thin pale tail hanging behind the rump, swept out to +X, curling up at its end
    pts = [(0, 0.27, 0.47), (0.02, 0.36, 0.43), (0.05, 0.42, 0.33), (0.07, 0.44, 0.22), (0.085, 0.43, 0.15),
           (0.095, 0.4, 0.13)]
    k.add("dtail", tube(pts, [0.022, 0.019, 0.018, 0.018, 0.018, 0.02]), CREAM, "tail")
    k.add("dtailtuft", ell((0.098, 0.385, 0.135), (0.03, 0.028, 0.026)), CREAM, "tail")


def rays(k):
    """Solgaleo's eight rays round the face (their places as solgaleo.py lays them), cream as the mane, each with a
    thin yellow line down its front."""
    c = H + (0, -0.03, 0.01)
    n = np.array([0, -1.0, 0])
    for i in range(8):
        a = math.radians(i * 45)
        d = np.array([math.cos(a), 0, math.sin(a)])
        L = 0.3 if i % 2 == 1 else 0.24
        side = np.array([-d[2], 0, d[0]])
        root = c + d * 0.075
        tip = c + d * L + (0, 0.12, 0)
        mid = root + (tip - root) * 0.3
        k.add(f"dray{i}", hull([root + side * 0.02 + n * 0.012, root - side * 0.02 + n * 0.012,
                                root + side * 0.02 - n * 0.012, root - side * 0.02 - n * 0.012,
                                mid + side * 0.046 + n * 0.014, mid - side * 0.046 + n * 0.014,
                                mid + side * 0.046 - n * 0.01, mid - side * 0.046 - n * 0.01, tip]),
              CREAM, "head", fuse=False, surface="fur")
        k.add(f"drayline{i}", hull([root + side * 0.006 + n * 0.016, root - side * 0.006 + n * 0.016,
                                     mid + side * 0.008 + n * 0.019, mid - side * 0.008 + n * 0.019,
                                     root + n * 0.009, mid + n * 0.011, tip + n * 0.002]),
              YELLOW, "head", fuse=False, surface="fur")


def own(k):
    rays(k)
    helm(k)
    brow(k)
    back(k)
    legs(k)
    tail(k)


def necrozmadusk(src, out):
    return variant("solgaleo_first", "solgaleo", src, out, recolor=RECOLOR, skip=SKIP, own=own)


if __name__ == "__main__":
    necrozmadusk(*args())
