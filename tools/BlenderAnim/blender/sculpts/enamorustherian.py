# Enamorus in its Therian Forme, sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/enamorustherian.py -- <Enamorus-Therian.glb> <out.glb>
#
# Another body than the Incarnate genie (enamorus.py is the example for its palette, its red hearts edged black, its
# white heart of hair and its sly yellow eyes; tornadus.py for the solid points). From the references: a pink beast
# like a long-necked tortoise on four stout pink legs splayed out, its feet deep pink with claws; a skirt of white
# cloud all round its middle like a shell's rim, trailing a wisp behind; on its back its thick mauve tail coiled like
# a shell, red hearts edged black along it, its end rising at the back in a round club with a heart; a long neck
# stretched forward and up to a long narrow head with a pointed snout tipped white, a row of small red points over the
# crown, a sly half-shut yellow eye; three red dots on the neck under it; the white heart of two loops standing over the
# head; red comma marks on the upper legs.
# The joints: body (0, 0.02, 0.32), tail (0, 0.21, 0.32), head (0, -0.16, 0.37), legs (+-0.11, -0.12, 0.26),
# hind legs (+-0.11, 0.14, 0.26).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, srgb, inside, smoothstep, unit, eye_look, polygon, on_ell, args, sibling)

T = sibling("tornadus")
E = sibling("enamorus")

PINK, DEEP, MAUVE, RED = "#F28BB8", "#E62A6E", "#A65E70", "#E0203E"
WHITE, SHADE, BELLY = "#F6F6F8", "#C8CCD6", "#58B86A"
EYEYEL, INK, LIDLINE = "#F4C430", "#1A1216", "#9A3A62"

H = np.array([0.0, -0.35, 0.47])           # the head's middle
HR = np.array([0.058, 0.078, 0.053])
CLOUD = np.array([0.0, 0.03, 0.275])          # the skirt's middle
COIL = np.array([0.0, 0.05, 0.36])          # the coil's middle


def body(k):
    k.add("barrel", ell((0, 0.02, 0.255), (0.15, 0.21, 0.095)), PINK, "body")
    k.paint(lambda P: inside(P[:, 2] - 0.2, 0.004) * (np.abs(P[:, 0]) < 0.12) * (np.abs(P[:, 1] - 0.02) < 0.16), BELLY,
            on=["barrel"])
    k.add("neck", tube([(0, -0.15, 0.28), (0, -0.23, 0.33), (0, -0.29, 0.4), (0, -0.33, 0.455)],
                       [0.072, 0.062, 0.054, 0.05]), PINK, "head")
    # three red dots on the neck under the head
    k.paint(T.blob_mask([((0.05, -0.29, 0.39), 0.011), ((0.056, -0.265, 0.37), 0.01), ((0.045, -0.275, 0.355), 0.009),
                         ((-0.05, -0.29, 0.39), 0.011), ((-0.056, -0.265, 0.37), 0.01), ((-0.045, -0.275, 0.355), 0.009)]),
            RED, on=["neck"])


def legs(k):
    for bone, y0, y1 in (("leg{s}", -0.12, -0.2), ("hind{s}", 0.14, 0.21)):
        pts = [(0.11, y0, 0.25), (0.195, (y0 + y1) / 2, 0.175), (0.205, y1, 0.07)]
        k.add(f"limb{bone[0]}", tube(pts, [0.076, 0.068, 0.06]), PINK, bone, mirror=True)
        foot = np.array((0.205, y1 + (-0.02 if y1 < 0 else 0.02), 0.04))
        k.add(f"foot{bone[0]}", ell(foot, (0.062, 0.066, 0.038)), DEEP, bone, mirror=True)
        fwd = unit(0.6, -0.8 if y1 < 0 else 0.3, 0.0)
        for j, a in enumerate((-35, 0, 35)):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            d = np.array((fwd[0] * c - fwd[1] * s_, fwd[0] * s_ + fwd[1] * c, -0.25))
            b = foot + unit(*d) * 0.04
            k.add(f"claw{bone[0]}{j}", T.spike(b, b + unit(*d) * 0.045, 0.016, n=6, flat=0.8), DEEP, bone,
                  fuse=False, mirror=True, surface="shell")
        # the deep pink climbs the shin a little, its edge ragged
        k.paint(lambda P: inside(P[:, 2] - (0.085 + 0.012 * np.sin(P[:, 1] * 120)), 0.003), DEEP, on=["limb"])
    # red commas on the upper legs, facing out
    k.paint(T.blob_mask([((0.24, -0.16, 0.18), 0.026), ((-0.24, -0.16, 0.18), 0.026), ((0.24, 0.175, 0.18), 0.024),
                         ((-0.24, 0.175, 0.18), 0.024)]), RED, on=["limb"])


def skirt(k):
    """The skirt of white cloud round the middle, grey underneath, and a wisp trailing behind toward +X."""
    n = 16
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 0.058 + 0.01 * math.sin(3 * a)
        c = CLOUD + (0.17 * math.sin(a), 0.235 * math.cos(a), 0.01 * math.sin(5 * a))
        k.add(f"cloud{i}_", ell(c, (r * 1.15, r * 1.15, r * 0.85)), WHITE, "body")
    for i, (c, r) in enumerate((((0.07, 0.29, 0.31), 0.045), ((0.12, 0.33, 0.3), 0.035), ((0.16, 0.36, 0.3), 0.026))):
        k.add(f"cloudwisp{i}_", ell(c, (r, r, r * 0.8)), WHITE, "tail")
    k.paint(lambda P: smoothstep(CLOUD[2] - 0.005, CLOUD[2] - 0.05, P[:, 2]) * 0.75, SHADE, on=["cloud"])


def coil(k):
    """The thick mauve tail coiled on the back twice round in a dome, its end rising at the back in a club."""
    pts = []
    for t in np.linspace(0, 1, 25):
        a = math.pi + 2 * math.pi * 2.0 * t
        r = 0.155 - 0.12 * t
        pts.append(COIL + (r * math.sin(a), -r * math.cos(a), 0.13 * t))
    pts = [COIL + (0, 0.19, -0.07)] + pts
    rise = [COIL + (0.0, 0.1, 0.18), COIL + (0.0, 0.15, 0.23)]
    rad = [0.048] + list(np.linspace(0.058, 0.05, 25)) + [0.046, 0.045]
    k.add("coil", tube(pts + rise, rad, per=8), MAUVE, "tail")
    k.add("club", ell(COIL + (0.0, 0.17, 0.26), (0.058, 0.058, 0.06)), MAUVE, "tail")
    k.add("coilfill", ell(COIL + (0.0, 0.0, 0.06), (0.07, 0.07, 0.06)), MAUVE, "tail")
    for i in (1, 4, 7, 10, 13, 16, 19):
        p = pts[i + 1]
        o = p - COIL; o[2] = 0; o /= np.linalg.norm(o)
        o = unit(*(o + np.array([0, 0, 0.7])))
        E.heart(k, f"coilheart{i}", p + o * 0.052, o, 0.022, "tail")
    E.heart(k, "clubheart", COIL + (0.03, 0.12, 0.275), unit(0.5, -0.8, 0.25), 0.026, "tail")


def head(k):
    k.add("head", ell(H, HR), PINK, "head")
    k.add("snout", tube([H + (0, -0.03, -0.005), H + (0, -0.09, -0.012), H + (0, -0.125, -0.016)],
                        [0.036, 0.028, 0.022]), PINK, "head")
    k.paint(lambda P: inside(P[:, 1] - (H[1] - 0.122), 0.003), WHITE, on=["snout"])
    k.add("brow", tube([H + (0.02, -0.035, 0.03), H + (0.038, -0.01, 0.034)], [0.011, 0.01]), PINK, "head",
          mirror=True)
    # the row of small red points over the crown
    for i, (y, h) in enumerate(((-0.03, 0.022), (-0.008, 0.026), (0.016, 0.026), (0.038, 0.022))):
        for s in ((0,) if i % 2 == 0 else (0.016, -0.016)):
            b = H + (s, y, HR[2] * 0.92)
            k.add(f"point{i}{'R' if s > 0 else 'L' if s < 0 else ''}", T.spike(b, b + (s * 0.5, 0.008, h), 0.011, n=5),
                  RED, "head", fuse=False, surface="shell")
    # the white heart of two loops standing over the head
    for s, sd in ((1, "R"), (-1, "L")):
        P = [H + np.array(p) * [1.45 * s, 1, 1.45] for p in ((0.0, 0.03, 0.045), (0.01, 0.04, 0.1), (0.04, 0.04, 0.15),
                                                   (0.085, 0.04, 0.17), (0.11, 0.04, 0.13), (0.085, 0.04, 0.1),
                                                   (0.05, 0.04, 0.11))]
        k.add(f"loop{sd}", tube(P, [0.015, 0.014, 0.014, 0.014, 0.014, 0.013, 0.012]), WHITE, "head", fuse=False,
              surface="fur")


CPK, CY, CK, CL = srgb(PINK), srgb(EYEYEL), srgb(INK), srgb(LIDLINE)


def eye(u, v):
    """Sly: a yellow almond with its upper half under a heavy lid, a dark round pupil looking forward."""
    c = np.tile(CPK, (len(u), 1))
    r = (u / 0.98) ** 2 + (v / 0.8) ** 2
    lid = 0.18 - 0.2 * u
    c[(r < 1) & (v < lid)] = CY
    c[(r < 1) & (v < lid) & (((u + 0.25) / 0.26) ** 2 + ((v + 0.2) / 0.36) ** 2 < 1)] = CK
    c[(r < 1.05) & (np.abs(v - lid) < 0.13)] = CK
    c[(r < 1) & (r > 0.8) & (v < lid)] = CK
    return c


def eyes(k):
    p, nrm = on_ell(H, HR, unit(0.75, -0.45, 0.4))
    def lay(state):
        ink = CK if state in ("Open", "Fierce") else CL
        k.decal(p, nrm, (0.026, 0.022), eye_look(state, eye, CPK, ink, line=0.17), eps=0.004, rings=20, segs=56,
                mirror=True)
    return lay


if __name__ == "__main__":
    src, out = args()
    k = Kit(src, coat="fur")
    body(k)
    legs(k)
    skirt(k)
    coil(k)
    head(k)
    k.build(voxel=0.0062, band=0.005)
    k.eye_states(eyes(k))
    k.export(out)
