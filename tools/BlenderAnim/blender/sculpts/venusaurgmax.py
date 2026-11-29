# Gigantamax Venusaur sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/venusaurgmax.py -- <the export's Venusaur-Gmax.glb> <out.glb>
#
# The design, from the two pictures: Venusaur's own squat teal body, head, open mouth and scowling red eyes, under a
# flower grown into a great dome over all of it. Largest first: the dome, half again as wide as it is tall, eight
# broad petals with creases between them, dusky rose on top, a hanging band of pink round its rim, scalloped into
# rounded lobes and rolled at its lower edge, high enough at the front for the face to peer out under it; a crown of
# red-orange points at its top with the wisps of red cloud about it; two long olive vines, one laid over the dome from
# a broad paddle at its front to the ground on its +X side, one rising beside the -X rim with a curled, knobbed tip;
# dark green fern fronds hanging under the rim.
#
# Grown from venusaur.py (sibling): its body, legs, claws, head, ears, patches, mouth and eyes, as they are.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, sheet, outward, unit, args, sibling, max_clouds, MAX_RED)

v = sibling("venusaur")
b, iv = v.b, v.iv

TEAL = "#58A8AC"
CAP, BAND, ROLL = "#8E3A48", "#EC7E98", "#F49CB0"
CROWN, HEART = "#C9502F", "#8C2C34"
VINE, PADDLE = "#5E8A3A", "#8E9C46"
FERN = "#3A945A"

CX, CY = 0.0, -0.02                     # the dome's middle
RX, RY = 0.76, 0.74                     # its radii at the rim
ZT = 0.95                               # its top
LOBES = 8
DIAG = math.radians(31.5)               # the board's diagonal: a crease between lobes lies along it


def rim_radius(th):
    return 1.0 / np.sqrt((np.cos(th) / RX) ** 2 + (np.sin(th) / RY) ** 2)


def shoulder(th):
    """The rim's height and the band's depth: higher and shallower at the front, where the face looks out."""
    f = np.clip(-np.sin(th), 0, 1) ** 2
    return 0.64 + 0.12 * f, 0.24 - 0.09 * f


def petal(k, i):
    a0 = DIAG + 2 * math.pi * (i + 0.5) / LOBES
    hw = math.pi / LOBES * 1.07

    def frame(u, vv):
        th = a0 + (vv - 0.5) * 2 * hw
        s = np.clip(1 - (2 * vv - 1) ** 2, 0, 1)
        lobe = 0.92 + 0.08 * np.sqrt(s)                      # rounded lobes, a hollow at each crease
        return th, s, lobe

    def cap(u, vv):
        th, s, lobe = frame(u, vv)
        uu = 0.02 + 0.98 * u
        r = rim_radius(th) * lobe * uu
        zs, _ = shoulder(th)
        z = zs + (ZT - zs) * np.clip(1 - uu ** 2, 0, 1) ** 0.55 + 0.03 * s * np.sin(np.pi * uu) - 0.012 * (1 - s)
        return np.stack([CX + r * np.cos(th), CY + r * np.sin(th), z], axis=-1)

    def band(u, vv):
        th, s, lobe = frame(u, vv)
        zs, dep = shoulder(th)
        r = rim_radius(th) * lobe * (0.995 + 0.09 * u ** 1.5)          # flaring out to its rolled edge
        z = zs + 0.02 - u * (dep * (0.62 + 0.38 * np.sqrt(s)) + 0.02)
        return np.stack([CX + r * np.cos(th), CY + r * np.sin(th), z], axis=-1)

    k.add(f"cap{i}", outward(sheet(cap, 26, 14, 0.032)), CAP, "flower", fuse=False, surface="leaf")
    k.add(f"band{i}", outward(sheet(band, 8, 14, 0.03)), BAND, "flower", fuse=False, surface="leaf")
    vv = np.linspace(0.03, 0.97, 12)
    edge = band(np.ones_like(vv), vv)
    th, _, _ = frame(None, vv)
    inward = -np.stack([np.cos(th), np.sin(th), np.zeros_like(th)], axis=-1) * 0.006
    k.add(f"roll{i}", outward(tube(edge + inward, [0.026] * len(vv), seg=10, per=3)), ROLL, "flower", fuse=False,
          surface="leaf")


def crown(k):
    top = np.array([CX, CY, ZT])
    k.add("heart", ell(top + (0, 0, 0.01), (0.13, 0.13, 0.05)), HEART, "flower", fuse=False, surface="leaf")
    n = 10
    for i in range(n):
        a = 2 * math.pi * (i + 0.3) / n
        o = np.array([math.cos(a), math.sin(a), 0.0])
        t = np.cross((0, 0, 1.0), o)
        c = top + o * 0.1
        tall = 0.15 + 0.022 * ((i * 5) % 3)
        pts = [c - t * 0.042, c + t * 0.042, c - o * 0.03, c + o * 0.03 - (0, 0, 0.015),
               c + o * 0.05 + np.array([0, 0, tall])]
        k.add(f"crown{i}", hull(pts), CROWN, "flower", fuse=False, surface="leaf")


def vines(k):
    # Over the dome: a broad paddle lying on its front, the vine arching across its top and down its +X side
    # (the part over the dome on the flower's bone; the part trailing down to the ground on the tail's, as the
    # game's own sculptor hangs its trailing vine, so the tail's clip swings it)
    path = [(-0.22, -0.3, 0.97), (-0.08, -0.1, 1.0), (0.16, 0.04, 1.01), (0.42, 0.07, 0.98), (0.66, 0.05, 0.88),
            (0.82, 0.0, 0.66)]
    k.add("vineover", tube(path, [0.048, 0.047, 0.046, 0.045, 0.044, 0.042]), VINE, "flower", fuse=False,
          surface="leaf")
    path = [(0.8, 0.01, 0.72), (0.82, 0.0, 0.66), (0.845, -0.04, 0.38), (0.85, -0.08, 0.14), (0.87, -0.13, 0.06)]
    k.add("vinetrail", tube(path, [0.042, 0.042, 0.04, 0.038, 0.036]), VINE, "tail", fuse=False, surface="leaf")
    d = unit(-0.55, -0.83, -0.1)
    k.add("paddle", ell((-0.28, -0.38, 0.97), (0.1, 0.17, 0.03), rot=(-8, 0, math.degrees(math.atan2(d[0], -d[1])))),
          PADDLE, "flower", fuse=False, surface="leaf")
    # At -X: out from under the rim, up beside it, curled over at its knobbed tip
    path = [(-0.3, -0.1, 0.5), (-0.56, 0.1, 0.3), (-0.78, 0.32, 0.26), (-0.83, 0.38, 0.44), (-0.83, 0.39, 0.66),
            (-0.8, 0.39, 0.82), (-0.73, 0.37, 0.87), (-0.7, 0.36, 0.8)]
    k.add("vinecurl", tube(path, [0.046, 0.045, 0.044, 0.043, 0.042, 0.041, 0.04, 0.038]), VINE, "vine",
          fuse=False, surface="leaf")
    k.add("knob", ell((-0.7, 0.36, 0.77), (0.055, 0.05, 0.065)), PADDLE, "vine", fuse=False, surface="leaf")


def ferns(k):
    # A skirt of them all round under the rim, so no daylight shows between the rim and the body
    for name, a, mir in (("fernf", 58, True), ("ferns", 92, True), ("fernr", 126, True), ("fernb", 158, True),
                         ("fernm", 180, False)):
        r = math.radians(a)
        o = (math.sin(r), -math.cos(r))
        iv.fern(k, name, (0.4 * o[0], CY + 0.4 * o[1], 0.6), (o[0], o[1], -1.0), (0.2 * o[0], 0.2 * o[1], 1),
                0.44, 0.15, "flower", col=FERN, rib=iv.RIB, droop=0.35, teeth=8, cut=0.5, mirror=mir)


def venusaurgmax(src, out):
    k = Kit(src, coat="scales")
    BC, BR = (0, 0.05, 0.37), (0.36, 0.42, 0.23)
    b.body(k, BC, BR, TEAL, chest=((0, -0.22, 0.38), (0.32, 0.2, 0.19)))
    b.legs(k, v.LEGS, TEAL, v.CLAW)
    b.underside(k, ((0, 0.05, 0.25), (0.34, 0.42, 0.18)), ((0, 0.28, 0.29), (0.34, 0.24, 0.22)), TEAL)
    b.head(k, v.H, v.HR, v.JAW, TEAL)
    ear0, ear1 = (0.17, -0.39, 0.55), (0.25, -0.41, 0.67)
    b.ears(k, ear0, ear1, 0.068, TEAL)
    b.ear_lining(k, ear0, ear1, 0.068, v.LINING)

    for i in range(LOBES):
        petal(k, i)
    crown(k)
    vines(k)
    ferns(k)
    for i, s in enumerate(max_clouds((CX, CY, ZT + 0.1), 0.24, 0.055, n=3, arc=270, turn=35)):
        k.add(f"maxcloud{i}", s, MAX_RED, "flower", fuse=False, glow=MAX_RED)

    for d, h in (((0.85, 0.0, 0.35), (0.06, 0.05)), ((0.7, 0.62, 0.3), (0.05, 0.045)), ((0.8, -0.45, 0.3),
                                                                                         (0.04, 0.035))):
        b.patch(k, b.on_ell(BC, BR, d), d, h, v.SPOT, b.PATCH, mirror=True)
    b.patch(k, (0.42, -0.2, 0.28), (1, -0.2, 0.2), (0.04, 0.048), v.SPOT, b.PATCH2, mirror=True, depth=0.05)
    b.patch(k, (0.42, 0.28, 0.29), (1, 0.1, 0.2), (0.04, 0.046), v.SPOT, b.PATCH, mirror=True, depth=0.05)
    b.mouth(k, v.H, 0.24, 0.37, 0.2, 0.1, (b.PINK, b.MOUTH, v.INK, b.WHITE), fangs=[(0.15, 0.02, 0.042)], rise=0.03,
            line_w=0.006)

    k.build(voxel=0.011, band=0.012)
    centre = b.on_ell(v.H, v.HR, v.EYE_D)
    cols = dict(iris=b.RED, pupil=b.PUPIL, light=b.WHITE)
    k.eye_states(lambda state: b.lay_eyes(k, state, centre, v.EYE_D, v.EYE_HALF, b.eye_colours(b.WHITE, v.INK, v.EYE),
                                          TEAL, v.INK, v.EYE, cols))
    k.export(out)


if __name__ == "__main__":
    venusaurgmax(*args())
