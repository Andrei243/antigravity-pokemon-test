# Zygarde's 10% Forme sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zygarde10.py -- <the export's Zygarde-10.glb> <out.glb>
#
# Another body than the 50% Forme's serpent: a lean black hound, its colours, its white hexagon eye and its green
# hexagons taken from zygarde.py (through sibling). From the references, the masses by size: (1) a deep-chested trunk
# drawn in at the waist, black; (2) the head carried forward and up on a thick neck, its jaws gaping: the upper jaw black
# edged green, the lower jaw green, white fangs; (3) four legs, the +X foreleg green from the elbow down (the pictures'
# raised green foreleg, set down in the rest pose); (4) two long ears laid back off the crown; (5) a comb of four dark
# spikes out of the back of the haunches; (6) a jagged green streamer out of the collar, trailing back over the back.
# A green collar round the base of the neck with a pink hexagon on the chest under it; green hexagons on the shoulders.
# Bones: body (0, 0.02, 0.3); head (0, -0.24, 0.44); legR/L (+-0.05, -0.12, 0.26); hindR/L (+-0.05, 0.14, 0.26);
# tail (0, 0.17, 0.32).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, ribbon, on_ell, srgb, inside, unit, eye_look, sibling, args

z_ = sibling("zygarde")
BLACK, BLACK2, GREEN, GREEN2, WHITE, HEX = z_.BLACK, z_.BLACK2, z_.GREEN, z_.GREEN2, z_.WHITE, z_.HEX
PINK, DGREEN = "#E87890", "#5E9A1E"

CHEST_C, CHEST_R = np.array([0.0, -0.1, 0.285]), np.array([0.07, 0.115, 0.135])
SKULL_C, SKULL_R = np.array([0.0, -0.265, 0.512]), np.array([0.053, 0.066, 0.052])
UJ_C, UJ_ROT = np.array([0.0, -0.332, 0.532]), -22
LJ_C, LJ_ROT = np.array([0.0, -0.318, 0.464]), 18
NECK_C, NECK_AX = np.array([0.0, -0.17, 0.385]), unit(0, -0.6, 0.8)


def spike(base, d, length, w, t):
    base = np.array(base, float); d = unit(*d)
    side = np.cross(d, (0, 0, 1.0)); side /= np.linalg.norm(side)
    face = np.cross(d, side)
    return hull([base + side * w, base - side * w, base + face * t, base - face * t,
                 base + d * length * 0.55 + side * w * 0.45, base + d * length * 0.55 - side * w * 0.45, base + d * length])


def trunk(k):
    k.add("chest", ell(CHEST_C, CHEST_R), BLACK, "body")
    k.add("back", tube([(0, -0.1, 0.32), (0, 0.0, 0.322), (0, 0.08, 0.318), (0, 0.15, 0.305)], [0.064, 0.058, 0.056, 0.064]), BLACK, "body")
    k.add("rump", ell((0, 0.14, 0.3), (0.064, 0.085, 0.082)), BLACK, "body")
    k.add("neck", tube([(0, -0.13, 0.34), (0, -0.2, 0.43), (0, -0.245, 0.49)], [0.062, 0.052, 0.044]), BLACK, "head")


def legs(k):
    k.add("shoulder", ell((0.044, -0.125, 0.245), (0.034, 0.055, 0.075)), BLACK, "leg{s}", mirror=True)
    k.add("leg", tube([(0.053, -0.125, 0.24), (0.056, -0.11, 0.145), (0.058, -0.145, 0.06), (0.058, -0.16, 0.03)],
                      [0.036, 0.027, 0.022, 0.021]), BLACK, "leg{s}", mirror=True)
    k.add("paw", ell((0.058, -0.178, 0.018), (0.026, 0.036, 0.018)), BLACK, "leg{s}", mirror=True)
    k.add("thigh", ell((0.046, 0.145, 0.255), (0.036, 0.07, 0.085)), BLACK, "hind{s}", mirror=True)
    k.add("hind", tube([(0.057, 0.145, 0.265), (0.06, 0.11, 0.17), (0.061, 0.19, 0.08), (0.061, 0.17, 0.03)],
                       [0.042, 0.031, 0.023, 0.021]), BLACK, "hind{s}", mirror=True)
    k.add("hpaw", ell((0.061, 0.155, 0.018), (0.026, 0.036, 0.018)), BLACK, "hind{s}", mirror=True)
    # the +X foreleg green from the elbow down, paw and all
    k.paint(lambda P: inside(P[:, 2] - 0.185, 0.003) * (P[:, 0] > 0.015) * (P[:, 1] < -0.05), GREEN,
            on=["legR", "pawR"])


def head(k):
    k.add("skull", ell(SKULL_C, SKULL_R), BLACK, "head")
    k.add("upperjaw", ell(UJ_C, (0.034, 0.064, 0.023), rot=(UJ_ROT, 0, 0)), BLACK, "head")
    k.add("lowerjaw", ell(LJ_C, (0.031, 0.058, 0.018), rot=(LJ_ROT, 0, 0)), GREEN, "head")
    k.add("throat", ell((0, -0.29, 0.49), (0.026, 0.035, 0.024)), DGREEN, "head")
    # the upper jaw's lower half green: its lip and the roof of the gape
    t = math.tan(math.radians(-UJ_ROT))
    k.paint(lambda P: inside(P[:, 2] - (UJ_C[2] - 0.004 + (-(P[:, 1] - UJ_C[1])) * t), 0.002), GREEN,
            on=["upperjaw"])
    # fangs: two down from the upper jaw's tip, two up from the lower
    for s in (1, -1):
        b = np.array([0.018 * s, -0.374, 0.532])
        k.add(f"fangU{'R' if s > 0 else 'L'}", spike(b, (0.05 * s, -0.2, -1), 0.028, 0.008, 0.008), WHITE, "head",
              fuse=False, surface="shell")
        b = np.array([0.017 * s, -0.356, 0.454])
        k.add(f"fangL{'R' if s > 0 else 'L'}", spike(b, (0.05 * s, -0.2, 1), 0.022, 0.007, 0.007), WHITE, "head",
              fuse=False, surface="shell")
    # long ears laid back off the crown, drooping at the tips, their broad faces up and out
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        P = [np.array(p) * m for p in ((0.03, -0.255, 0.552), (0.054, -0.212, 0.56), (0.074, -0.16, 0.548),
                                       (0.088, -0.125, 0.515))]
        k.add("ear" + ("R" if s > 0 else "L"), blade(P, [0.032, 0.031, 0.025, 0.014], (0.42 * s, 0.1, 0.9), 0.4),
              BLACK, "head", fuse=False, surface="scales")


def marks(k):
    # the green collar round the base of the neck
    def collar(P):
        q = P - NECK_C
        t = q @ NECK_AX
        r = np.linalg.norm(q - np.outer(t, NECK_AX), axis=1)
        return inside(np.abs(t) - 0.024, 0.002) * (r < 0.1)
    k.paint(collar, GREEN, on=["neck", "chest"])
    # the pink hexagon on the chest under the collar
    p, n = on_ell(CHEST_C, CHEST_R, (0.12, -1, 0.42))
    k.decal(p, n, (0.017, 0.017), PINK, outline=HEX, eps=0.003, rings=8, segs=48)
    # green hexagons on the shoulders and flanks
    for d, h in (((1, -0.55, -0.05), 0.026), ((1, 0.2, 0.25), 0.02)):
        p, n = on_ell(CHEST_C, CHEST_R, d)
        k.decal(p, n, (h, h), GREEN, outline=HEX, eps=0.003, rings=8, segs=48, mirror=True)


def spikes(k):
    """A comb of blunt, flat, square-ended tabs out of the back of the haunches, stacked one over another in a
    plane that stands upright and is turned out toward +X; a shorter comb on the -X haunch."""
    for s, sn, scale in ((1, "R", 1.0), (-1, "L", 0.7)):
        d = unit(0.35 * s, 1, 0)                      # back and out
        up = np.array((0, 0, 1.0))
        t = np.cross(up, d); t /= np.linalg.norm(t)     # the tabs' thickness
        for j, (z, ln) in enumerate(((0.335, 0.06), (0.3, 0.075), (0.265, 0.07), (0.23, 0.055))):
            b = np.array((0.05 * s, 0.185, z))
            ln *= scale
            h0, h1, th = 0.013, 0.011, 0.009
            pts = [b + up * a * h0 + t * c * th for a in (1, -1) for c in (1, -1)]
            e = b + d * ln + up * 0.004 * (1.5 - j)
            pts += [e + up * a * h1 + t * c * th * 0.85 for a in (1, -1) for c in (1, -1)]
            k.add(f"comb{sn}{j}", hull(pts), BLACK2, "tail", fuse=False, surface="scales")


def streamer(k):
    """The jagged green streamer out of the top of the collar, trailing back over the back toward +X."""
    pts = [(0.02, -0.14, 0.43), (0.045, -0.06, 0.45), (0.07, 0.02, 0.455), (0.09, 0.09, 0.465), (0.11, 0.16, 0.47)]
    w = [0.03, 0.034, 0.024, 0.036, 0.026, 0.034, 0.02, 0.028, 0.008]
    k.add("streamer", ribbon(pts, w, thick=0.012, face=(0.52, -0.85, 0.17)), GREEN, "body", fuse=False,
          surface="scales")


CW, CK = srgb(WHITE), srgb("#1A1614")
EYE_D = (0.62, -0.42, 0.62)


def eye_open(u, v):
    c = np.tile(CW, (len(u), 1))
    hx = np.max(np.abs(np.stack([u, 0.5 * u + 0.866 * v, 0.5 * u - 0.866 * v])), axis=0)
    c[hx < 0.4] = CK
    return c


def eyes(k, state):
    p, n = on_ell(SKULL_C, SKULL_R, EYE_D)
    look = eye_look(state, eye_open, srgb(BLACK), CW, line=0.18)
    k.decal(p, n, (0.019, 0.019), look, eps=0.004, rings=20, segs=56, outline=HEX, mirror=True)


def zygarde10(src, dst):
    k = Kit(src, coat="scales")
    trunk(k)
    legs(k)
    head(k)
    marks(k)
    spikes(k)
    streamer(k)
    k.build(voxel=0.0052, smooth=4, band=0.004, wband=0.04)
    k.eye_states(lambda state: eyes(k, state))
    k.export(dst)


if __name__ == "__main__":
    zygarde10(*args())
