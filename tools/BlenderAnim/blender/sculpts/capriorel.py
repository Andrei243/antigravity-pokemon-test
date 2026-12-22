# Capriorel, the roe fawn (Carpathia No. 10094), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/capriorel.py -- <the export's Capriorel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10094-Capriorel.jpg) and its brief (CP-dex-2b-mountains-more.md,
# 94): a roe fawn that has just heard something: all four long legs splayed and ready to bolt, a small round head on a
# tall neck turned to look, and ears larger than its face, pink within and dark at the rim; russet all over, breast and
# belly too, with butter-yellow spots over the back; a seedling of two leaves on its crown, a tuft of leaves behind
# its tail, and leaves caught at its hocks and pasterns. The ferns round it are ground and are left out.
#
# The deer's frame is cerbel.py's; caprioara.py takes this one's body through sibling("capriorel").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, smoothstep, unit, sibling, args

c = sibling("cerbel")
m = c.m
mix = c.mix

COAT, BACK, SHADE, BUFF, SPOT = "#B25E3E", "#A3553A", "#8A4530", "#DDB088", "#EED3A4"
NOSE, INK, HOOF, PINK, RIM = "#40302C", "#2A1A18", "#4C3830", "#CE9484", "#6A3426"
LEAF, LEAFL, LEAFD = "#6FA048", "#92BC60", "#4C7A38"
HT = 0.425

ROWS = ((-0.156, 0.337, 0.036, 0.062, 0.055), (-0.138, 0.345, 0.05, 0.082, 0.07), (-0.095, 0.342, 0.06, 0.09, 0.07), (-0.02, 0.345, 0.061, 0.078, 0.062), (0.05, 0.352, 0.059, 0.068, 0.067),
        (0.115, 0.356, 0.06, 0.068, 0.072), (0.155, 0.35, 0.05, 0.062, 0.062), (0.178, 0.342, 0.03, 0.04, 0.04))


def lining(u, v):
    return PINK


class Roe:
    """The roe's body, which its doe has too: joints for each leg, the head's carriage and the colours are the caller's."""
    head = m.Head((-0.012, -0.186, 0.562), 13, 30, 0.19)
    eye, nrm, half = (0.27, -0.345, 0.045), (0.84, -0.5, 0.1), (0.0215, 0.0235)
    legs = {"foreR": ((0.042, -0.115, 0.32), (0.05, -0.128, 0.156), (0.058, -0.136, 0.052), (0.06, -0.147, 0)), "foreL": ((-0.042, -0.122, 0.32), (-0.05, -0.172, 0.166), (-0.06, -0.216, 0.056), (-0.063, -0.232, 0)),
            "hindR": ((0.04, 0.125, 0.35), (0.05, 0.095, 0.262), (0.056, 0.192, 0.206), (0.066, 0.214, 0.057), (0.069, 0.204, 0)),
            "hindL": ((-0.04, 0.115, 0.35), (-0.05, 0.062, 0.262), (-0.056, 0.13, 0.196), (-0.064, 0.106, 0.056), (-0.066, 0.092, 0))}
    neck = (((0, -0.075, 0.325), 0.05, 0.062, 0.052), ((0, -0.112, 0.37), 0.053, 0.07, 0.062), ((-0.001, -0.142, 0.435), 0.0425, 0.053, 0.048), ((-0.003, -0.16, 0.49), 0.0355, 0.041, 0.039), ((-0.008, -0.178, 0.55), 0.034, 0.037, 0.04))

    def __init__(self, fine=1.0, fat=1.0):
        self.fine, self.fat = fine, fat

    def body(self, k, rows=ROWS, coat=COAT, h=HT):
        k.add("trunk", c.loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in rows], (0, 0, 1), sq=2.1, seg=26), coat, "body")
        k.add("neck", c.loft(self.neck, (0, 1, 0.4)), coat, "head")
        g = h / HT; t = self.fat
        k.add("breast", ell((0, -0.12 * g, 0.312 * g), (0.054 * g * t, 0.056 * g, 0.076 * g)), coat, "body")
        for s, b in ((1, "R"), (-1, "L")):
            k.add(f"blade{b}", ell((s * 0.036 * g, -0.122 * g, 0.326 * g), (0.028 * g * t, 0.044 * g, 0.078 * g), rot=(-14, s * 4, 0)), coat, f"leg{b}")
            k.add(f"haunch{b}", ell((s * 0.034 * g, 0.12 * g, 0.322 * g), (0.034 * g * t, 0.064 * g, 0.084 * g), rot=(14, s * 4, 0)), coat, f"hind{b}")
        for n, j in self.legs.items():
            bone = ("leg" if n[0] == "f" else "hind") + n[-1]
            c.leg(k, n, j, c.FORE if n[0] == "f" else c.HIND, h, coat, bone, fat=self.fat, fine=self.fine, low=0.028 * g)

    def feet(self, k, h=HT, hoof=HOOF, r=0.0185):
        g = h / HT
        for n, j in self.legs.items():
            bone = ("leg" if n[0] == "f" else "hind") + n[-1]
            c.foot(k, "hoof" + n, j[-1], r * g, 0.031 * g, hoof, bone)
            k.add("claw" + n, ell(np.array(j[-2]) + np.array((0, 0.0135, -0.018)) * g, np.array((0.011, 0.006, 0.0095)) * g, sub=2), hoof, bone, fuse=False, surface="shell")

    def ears(self, k, length, width, rise, lining, coat=COAT, rim=RIM, root=(0.2, -0.02, 0.2), foot=0.017, back=0.0):
        H = self.head
        for s, b in ((1, "R"), (-1, "L")):
            r = H.at(root[0] * s, root[1], root[2]); to = unit(*(c.abreast(H) * s * math.cos(rise) + (0, back, math.sin(rise)))) * length
            k.add(f"earfoot{b}", ell(r - to * 0.03, (foot, foot, foot)), coat, "head")
            c.ear(k, b, r, to, width, H.way(0.12 * s, -1, 0.06) + (0.35, 0, 0), ((coat, rim), lining), f"ear{b}")

    def skin(self, P, C):
        """Russet, a shade darker over the back and down the legs; buff only round the mouth."""
        z = P[:, 2]
        C = np.tile(srgb(COAT), (len(P), 1))
        C = mix(C, BACK, smoothstep(0.38, 0.42, z) * smoothstep(-0.12, -0.05, P[:, 1]) * 0.8)
        C = mix(C, SHADE, smoothstep(0.27, 0.16, z) * 0.55)
        q = c.drawn(self.head, P); f = (q[:, 1] < 0.1) & (np.abs(q[:, 0]) < 0.45) & (q[:, 2] > -0.45) & (z > 0.45)
        return mix(C, BUFF, f * smoothstep(-0.47, -0.56, q[:, 1]) * smoothstep(0.0, -0.05, q[:, 2]))


def tuft(b, base, dirs, length, width, light=LEAFL, dark=LEAF, face=(0.52, -0.85, 0.3)):
    """Leaves in a fan from one point."""
    for i, d in enumerate(dirs):
        b.leaf(np.array(base, float), d, length * (1 - 0.13 * (i % 3)), width, light, dark, face=face, curl=0.1)
    return b


def seedling(k, H, at=(0, -0.13, 0.285), high=0.05, big=0.062):
    """Two leaves on a stalk, the way a seed opens."""
    b = c.Bunch(); o = H.at(*at); X = np.array([0.853, 0.522, 0]); f = (0.52, -0.85, 0.35)
    b.stalk([o - (0, 0, 0.012), o + (0.002, 0, high * 0.5), o + (0.0, 0, high)], [0.007, 0.0055, 0.0055], LEAF)
    t = o + (0, 0, high - 0.002)
    b.leaf(t, X + (0, 0, 0.62), big, big * 0.5, LEAFL, LEAF, face=f, curl=0.14); b.leaf(t, X * -1 + (0, 0, 0.5), big * 0.94, big * 0.5, LEAF, LEAFL, face=f, curl=0.14)
    b.put(k, "seedling", "head")


SPOTS = [(-0.105, 30, 0.0075, 1.5), (-0.07, 18, 0.0055, 1.2), (-0.06, 48, 0.0095, 1.35), (-0.035, 28, 0.008, 1.25), (-0.022, 62, 0.007, 1.3), (-0.005, 14, 0.0075, 1.2), (0.008, 42, 0.0085, 1.25), (0.03, 22, 0.0085, 1.15), (0.035, 64, 0.0085, 1.3),
         (0.055, 42, 0.0065, 1.1), (0.07, 17, 0.0095, 1.15), (0.085, 56, 0.0115, 1.05), (0.1, 32, 0.008, 1.1), (0.125, 20, 0.0075, 1.0), (0.13, 48, 0.0095, 1.2), (0.125, 78, 0.008, 1.2), (0.105, 90, 0.0065, 1.2)]


def capriorel(src, out):
    k = Kit(src, coat="fur"); r = Roe(); H = r.head
    r.body(k); r.feet(k)
    c.deer_head(k, H, c.FAWN, COAT, NOSE)
    tree = m.tree_of(k._fuse(0.0062, 4))
    c.ring(k, H, (0.27, -0.355, 0.035), r.nrm, (0.031, 0.032), BUFF)
    c.mouth(k, H, tree, INK)
    r.ears(k, 0.168, 0.092, math.radians(52), lining)
    seedling(k, H)
    # the tail held up, its tuft of leaves behind it
    k.add("tail", c.tress([(0, 0.168, 0.382), (0.006, 0.2, 0.398), (0.016, 0.218, 0.43), (0.022, 0.214, 0.462)], [0.014, 0.0175, 0.015, 0.003], None, 1.0, seg=12)[0], COAT, "tail", fuse=False)
    b = c.Bunch()
    for f in ((0.52, -0.85, 0.3), (-0.52, 0.85, 0.3)):
        s = 1 if f[1] < 0 else -1
        tuft(b, (0.012, 0.212, 0.408), [(0.75, 0.5, 0.85), (0.95, 0.55, 0.35), (0.9, 0.6, -0.15), (0.35, 0.5, 1.0), (0.2, 0.9, -0.1), (-0.35, 0.8, 0.3)][::s], 0.066, 0.026, face=f)
    b.put(k, "tailleaves", "tail")
    for n, z, turn in (("hindR", 0.205, 0), ("hindR", 0.062, 1), ("foreR", 0.058, 1), ("foreL", 0.062, 1), ("hindL", 0.062, 1)):
        b = c.Bunch(); bone = ("leg" if n[0] == "f" else "hind") + n[-1]; J = np.array(r.legs[n]); p = J[2 if n[0] == "h" and not turn else -2]
        p = np.array([p[0] + 0.004, p[1] + (0.022 if not turn else 0.012), z]); s = 1 if n[-1] == "R" else -1
        for f in ((0.52, -0.85, 0.3), (-0.52, 0.85, 0.3)):
            tuft(b, p, [(0.35 * s, 0.35, 1.0), (0.7 * s + 0.25, 0.8, 0.65), (0.3 * s + 0.3, 1.0, 0.15)], 0.058, 0.022, face=f)
        b.put(k, f"sprig{n}{turn}", bone)
    S = SPOTS + [(y + 0.007, -a - 3, q, g) for y, a, q, g in SPOTS]
    c.spots(k, tree, S, 0.345, SPOT)
    m.build(k, skin=r.skin, voxel=0.0056, smooth=4, band=0.007, wband=0.032)
    c.eyes(k, H, r.eye, r.nrm, r.half, c.soft_eye(), COAT, INK)
    k.export(out)


if __name__ == "__main__":
    capriorel(*args())
