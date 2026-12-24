# Necrozma-Dawn (Dawn Wings Necrozma): Lunala's wings (lunala.py, untouched) on Necrozma's black body, through the kit's
# variant():
#   blender --background --factory-startup --python sculpts/necrozmadawn.py -- <Necrozma-Dawn.glb export> <out.glb>
#
# The form's skeleton is Lunala's raised 0.042, so Lunala's build is run in its own space and every part, paint and
# patch lifted by that much (the kit's Kit, swapped for one that lifts, under variant()'s own). Lunala's body, head and
# the wings' bones and slits are left out; the facets are Necrozma's own helpers (sibling("necrozma_first")).
# From the pictures: Lunala's wings in pale moonlight blue, their great crescents and stars a light sky blue, two black
# prisms jutting from each wing's outer edge (one high, one low); the body Necrozma's black crystal: a broad faceted
# chest whose middle is Lunala's ribcage turned to a pink disc crossed by black lines, a spike from each shoulder, and
# two great black hands of prism held forward at its sides, each with a white triangle low on its front and black claws
# rising from its top; a black head with a peaked crown, Lunala's two red eyes in it, Lunala's crescent cupping it from
# below in light blue; thin black legs ending in points; Lunala's lower crescent in light blue with three black claws
# hanging under it. Masses ranked from the pictures: the wings, the hands, the chest, the head.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import sculptkit
from sculptkit import variant, args, sibling, hull, ell, tube, unit, on_ell, blade, outward

nz = sibling("necrozma_first")
lu = sibling("lunala_first")            # its colours and wing frame, as lunala.py writes them

LIFT = 0.042
BLACK, FACET, WHITE = nz.BLACK, nz.FACET, nz.WHITE
MOON, SKY = "#BFE1F7", "#8ECDF2"
PINK = "#F49AC4"

RECOLOR = {
    lu.VIOLET: BLACK,            # what is left of the violet (the ribcage's ground)
    lu.GLOW: PINK,               # the ribcage's glow
    lu.BONE: BLACK,              # its ribs: lines across the pink
    lu.GOLD: SKY,                # the crescents and stars
    lu.PALE: BLACK,              # the eyes' lid: the face is black
    lu.INK: nz.LINE,             # the shut eyes' line, light on the black face
}
SKIP = ("chest", "shoulders", "waist", "neck", "stem", "head", "membrane", "slit*", "thumb", "claw*", "headmoon")

H, HR, CH = lu.H, lu.HR, lu.CH


class Lifted(sculptkit.Kit):
    """A kit that raises everything it is handed by LIFT: Lunala's space onto the form's skeleton."""
    O = np.array([0.0, 0.0, LIFT])

    def add(self, name, shape, color, bone, **kw):
        V, F = shape
        super().add(name, (np.asarray(V, float) + self.O, F), color, bone, **kw)

    def paint(self, mask, color, on=None):
        super().paint(lambda P, m=mask: m(P - self.O), color, on=on)

    def decal(self, center, normal, half, color, **kw):
        super().decal(np.asarray(center, float) + self.O, normal, half, color, **kw)


GB = 1.33                         # the chest block and the hands, a third larger than first built
GH = 1.18                         # the head, a fifth larger
HB = HR * GH


def body(k):
    # the fused core: the chest (it takes Lunala's ribcage, turned pink) and the head with Lunala's eyes
    k.add("ntorso", ell(CH, (0.066, 0.05, 0.078)), BLACK, "body")
    k.add("nneck", tube([CH + (0, -0.004, 0.06), H + (0, 0.004, -0.07)], [0.03, 0.028]), BLACK, "head")
    k.add("nface", ell(H, HB), BLACK, "head")
    # the chest's facets round the ribcage: broad shoulders, the breast left open in front
    k.add("nchest", hull([(x * s * GB, y * 1.2, CH[2] + (z - CH[2]) * GB) for s in (1, -1) for x, y, z in
                          ((0.1, -0.02, 0.5), (0.088, 0.045, 0.495), (0.07, -0.03, 0.39), (0.06, 0.04, 0.38),
                           (0.035, 0.025, 0.33), (0.05, -0.02, 0.34))]
                         + [(0, 0.07, 0.45)]), BLACK, "body", fuse=False, surface="shell")
    k.add("nshoulderspike", nz.point_along((0.11, 0.01, 0.52), (0.45, 0.35, 0.82), 0.13, 0.05, 0.036), FACET,
          "body", fuse=False, mirror=True, surface="shell")
    # a thick faceted waist and hips in place of a tube
    k.add("nwaisthull", hull([(x * s, y, z) for s in (1, -1) for x, y, z in
                              ((0.06, -0.04, 0.36), (0.055, 0.045, 0.36), (0.04, -0.032, 0.29), (0.04, 0.034, 0.29))]
                             + [(0, -0.05, 0.33), (0, 0.055, 0.33)]), BLACK, "body", fuse=False, surface="shell")
    k.add("nhips", hull([(x * s, y, z) for s in (1, -1) for x, y, z in
                         ((0.065, -0.04, 0.3), (0.062, 0.042, 0.3), (0.05, -0.032, 0.22), (0.048, 0.034, 0.22),
                          (0.02, -0.02, 0.165), (0.02, 0.02, 0.165))]
                        + [(0, -0.05, 0.26), (0, 0.052, 0.26)]), FACET, "body", fuse=False, surface="shell")


def head(k):
    # a peaked crown, swept back, and blades at the head's sides, drawn about the head a fifth larger
    c = H + np.array([0, 0.01, 0.0])

    def at(x, y, z):
        return c + np.array([x, y, z]) * GH
    k.add("ncrown", hull([at(x * s, y, z) for s in (1, -1) for x, y, z in
                          ((0.05, -0.03, 0.04), (0.035, -0.055, 0.075), (0.05, 0.04, 0.04), (0.025, 0.02, 0.1))]
                         + [at(0, -0.065, 0.07), at(0, 0.05, 0.05)]), BLACK, "head", fuse=False, surface="shell")
    k.add("ncrest", nz.point_along(at(0, -0.01, 0.09), (0, 0.4, 1.0), 0.12 * GH, 0.044 * GH, 0.032 * GH), FACET,
          "head", fuse=False, surface="shell")
    k.add("ncrownspike", nz.point_along(at(0.03, 0.0, 0.07), (0.6, 0.4, 0.7), 0.08 * GH, 0.034 * GH, 0.026 * GH),
          BLACK, "head", fuse=False, mirror=True, surface="shell")
    k.add("njaw", hull([at(x * s, y, z) for s in (1, -1) for x, y, z in ((0.035, -0.04, -0.045), (0.03, 0.0, -0.05))]
                       + [at(0, -0.06, -0.05), at(0, -0.035, -0.1), at(0, 0.0, -0.08)]), BLACK, "head",
          fuse=False, surface="shell")
    # Lunala's crescent cupping the head from below, in light blue, round the larger head
    pts, rad = [], []
    for t in np.linspace(-1, 1, 21):
        a = math.radians(-90 + 130 * t)
        pts.append(H + (0.0, 0.02, 0.0) + np.array([(HB[0] + 0.014) * math.cos(a), 0, (HB[2] + 0.012) * math.sin(a)]))
        rad.append(0.005 + 0.014 * math.cos(math.pi / 2 * t) ** 0.8)
    k.add("nheadmoon", outward(blade(pts, rad, (0, 1, 0), 0.6)), SKY, "head", fuse=False, surface="shell")


def hands(k):
    """Necrozma's two great hands, held forward at the chest's sides, a white triangle low on each front."""
    c = np.array([0.185, -0.08, 0.4])

    def at(x, y, z):
        return c + np.array([x, y, z]) * GB
    pts = [at(x, y, z) for x, y, z in ((-0.06, -0.04, 0.07), (0.055, -0.05, 0.05), (0.065, 0.05, 0.06),
                                        (-0.05, 0.05, 0.08), (-0.055, -0.045, -0.06), (0.05, -0.05, -0.08),
                                        (0.04, 0.045, -0.08), (-0.045, 0.04, -0.06), (0.0, -0.07, 0.0),
                                        (0.0, 0.0, 0.11), (0.02, -0.02, -0.11))]
    k.add("nhand", hull(pts), BLACK, "arm{s}", fuse=False, mirror=True, surface="shell")
    # the arm from the shoulder to the hand
    k.add("narm", nz.box_along((0.09, -0.01, 0.48), at(-0.03, 0.02, 0.06), 0.036, 0.034, 0.034, 0.034), BLACK,
          "arm{s}", fuse=False, mirror=True, surface="shell")
    # the white triangle low on its front, a hair off the front faces
    f = at(0.0, -0.062, -0.04)
    k.add("nhandwhite", hull([f + np.array(p) * GB for p in ((-0.035, -0.006, -0.03), (0.04, -0.012, -0.035),
                                                              (0.0, -0.006, 0.03), (-0.035, 0.008, -0.03),
                                                              (0.04, 0.004, -0.035), (0.0, 0.008, 0.03))]),
          WHITE, "arm{s}", fuse=False, mirror=True, surface="shell")
    # black claws rising from its top, up and out
    for i, (dx, d) in enumerate(((-0.03, (-0.1, -0.2, 1.0)), (0.01, (0.35, -0.15, 1.0)), (0.045, (0.8, 0.0, 0.7)))):
        k.add(f"nclaw{i}", nz.point_along(at(dx, -0.01, 0.08), d, 0.1 * GB, 0.034 * GB, 0.028 * GB), FACET, "arm{s}",
              fuse=False, mirror=True, surface="shell")



def legs(k):
    # thin black legs out and down to points; three black claws under the lower crescent
    k.add("nthigh", nz.box_along((0.03, 0.0, 0.33), (0.07, -0.015, 0.2), 0.04, 0.036, 0.032, 0.03), BLACK, "leg{s}",
          fuse=False, mirror=True, surface="shell")
    k.add("nshin", nz.point_along((0.07, -0.015, 0.21), (0.35, -0.05, -1.0), 0.2, 0.034, 0.03), FACET, "leg{s}",
          fuse=False, mirror=True, surface="shell")
    for i, dx in enumerate((-0.022, 0.0, 0.022)):
        k.add(f"nlowclaw{i}", nz.point_along((dx, 0.0, 0.07), (dx * 4, -0.1, -1.0), 0.07, 0.022, 0.02), BLACK, "body",
              fuse=False, surface="shell")


def wings(k):
    # Lunala's membrane in moonlight blue, and two black prisms jutting from each wing's outer edge
    lu.plate(k, "nmembrane", lu.MEMBRANE, 0.026, MOON)
    n = np.cross(lu.W_EX, lu.W_EZ)
    for j, th in enumerate((38, -48)):
        a = np.array(lu.wp(*lu.arc(th, -0.05)))
        b = np.array(lu.wp(*lu.arc(th, 0.06)))
        k.add(f"nwingprism{j}", nz.box_along(a, b, 0.075, 0.06, 0.085, 0.066, up=n), BLACK, "wing{s}",
              fuse=False, mirror=True, surface="shell")
        k.add(f"nwingpoint{j}", nz.point_along(b, b - a, 0.08, 0.085, 0.066, up=n), FACET, "wing{s}",
              fuse=False, mirror=True, surface="shell")


def chest(k):
    # the ribcage as the pictures draw it: a pink disc quartered by black lines, larger than Lunala's
    cp, cb = sculptkit.srgb(PINK), sculptkit.srgb(BLACK)
    def look(u, v):
        c = np.tile(cp, (len(u), 1))
        c[(np.abs(u) < 0.12) | (np.abs(v + 0.05) < 0.12) | (np.hypot(u, v) > 0.82)] = cb
        return c
    p, nn = on_ell(CH, (0.066, 0.05, 0.078), (0, -1, 0.15))
    k.decal(p, nn, (0.052, 0.06), look, eps=0.004, rings=16, segs=64)


def own(k):
    chest(k)
    body(k)
    head(k)
    hands(k)
    legs(k)
    wings(k)


def necrozmadawn(src, out):
    plain = sculptkit.Kit
    sculptkit.Kit = Lifted              # variant() builds its kit on this one
    try:
        return variant("lunala_first", "lunala", src, out, recolor=RECOLOR, skip=SKIP, own=own)
    finally:
        sculptkit.Kit = plain


if __name__ == "__main__":
    necrozmadawn(*args())
