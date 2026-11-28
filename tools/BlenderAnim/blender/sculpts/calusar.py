# Calusar sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calusar.py -- <the export's Calusar.glb> <out.glb>
#
# Grown from calusel.py (sibling("calusel")): the line's tan fur and cream, its long ears pink inside with a dark swirl
# and dark tips, its smirk over two buck teeth, its brown eyes cut by a brow, its white embroidered shirt and red sash
# and its little gold bells.
# From the picture (10191-Calusar.jpg) and its brief (CP-dex-4-folk-and-legends.md, 191): a tall athletic hare as a
# calus dancer, the masses largest first: a white embroidered shirt over a broad chest, two maroon embroidered sashes
# crossed over it in an X, a red sash knotted at the waist with its tasselled ends hanging on the +X side; white
# trousers; dark leather wraps round the shins hung with two rings of brass bells (the Sound type's instrument, the
# part a player sees first below) and a spur at each heel, bare tan hare feet below; a head under a black felt hat
# crowned with flowers (red, blue, yellow, white), ribbons of red, green and white streaming from it beside and behind
# the head; the ears up through the hat; a long carved wooden staff in the -X fist, hung with ribbons and tassels.
# The picture is a stance with fists held wide: here the rest pose, the fists forward at the waist and the staff
# upright beside the -X side, its top under the hat's brim. Embroidery simplified to bands of two reds.
# Skeleton: body (0, 0, 0.62), arms (+-0.13, 0, 0.7), head (0, 0, 0.78), ears (+-0.05, 0, 0.97), legs (+-0.07, 0, 0.46),
# tail (0, 0.11, 0.46). The export stands 1.284 tall to the ears' tips.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, srgb, unit, inside, polygon, lumpy, tri, args, lathe, ring_band, outward, hull,
                       sibling)

cl = sibling("calusel")
FUR, CREAM, SHIRT, STITCH, STITCH2, SASH, CORD = cl.FUR, cl.CREAM, cl.SHIRT, cl.STITCH, cl.STITCH2, cl.SASH, cl.CORD
CROSS = "#7E1C2C"           # the crossed sashes' maroon
FELT = "#2A2426"
WRAP = "#5A3A26"
STRAP = "#2E1E14"
STEEL = "#B8BCC2"
STAFF = "#8A5A32"
STAFFD = "#5A3820"
GREEN = "#3E8E46"
WHITE = "#F2F0EA"
FLOWERS = ("#D82830", "#3868C8", "#F0C83A", "#F4F2EC", "#D82830", "#3868C8", "#F0C83A")

# --- Calusar's frame ---------------------------------------------------------------------------------------------------
S = 1.15                     # the head's size against Calusel's head
HC = np.array([0.0, -0.012, 0.915])
HR = np.array([0.108, 0.097, 0.1])
MC = np.array([0.0, -0.092, 0.88])
MR = np.array([0.052, 0.039, 0.037])
EYE_D = (0.44, -0.86, 0.16)
EYE_HALF = (0.034, 0.036)
EAR_UP = [(0.045, 0.004, 1.03), (0.058, 0.008, 1.1), (0.074, 0.013, 1.19), (0.088, 0.018, 1.278)]
EAR_OUT = [(-0.045, 0.004, 1.03), (-0.072, 0.008, 1.09), (-0.13, 0.016, 1.165), (-0.19, 0.024, 1.222)]
EAR_R = [0.036, 0.058, 0.055, 0.03]
HAT_C = np.array([0.0, 0.004, 0.985])


def calusar(src, out):
    k = Kit(src, coat="fur")
    # The shirt: a broad chest, the waist, a tunic flared over the hips
    k.add("chest", ell((0, -0.006, 0.72), (0.142, 0.106, 0.1)), SHIRT, "body", surface="cloth")
    k.add("torso", ell((0, 0.0, 0.6), (0.124, 0.096, 0.14)), SHIRT, "body", surface="cloth")
    k.add("hem", ell((0, 0.0, 0.495), (0.14, 0.11, 0.06)), SHIRT, "body", surface="cloth")
    k.add("neck", ell((0, -0.01, 0.815), (0.065, 0.06, 0.05)), FUR, "head")
    k.add("tail", ell((0, 0.122, 0.49), (0.05, 0.045, 0.05), deform=lumpy(5, 3, 0.2)), CREAM, "tail")
    # Arms: puffed sleeves, the fists forward at the waist, the -X one round the staff
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        sh, el, wr = np.array((0.14, 0, 0.72)) * m, np.array((0.205, -0.04, 0.615)) * m, np.array((0.19, -0.115, 0.585)) * m
        k.add(f"shoulder{side}", ell(sh + np.array([0.012 * s, 0, 0]), (0.062, 0.058, 0.06)), SHIRT, f"arm{side}",
              surface="cloth")
        k.add(f"sleeve{side}", tube([sh, el, wr], [0.054, 0.05, 0.046]), SHIRT, f"arm{side}", surface="cloth")
        k.add(f"fist{side}", ell(wr + np.array([-0.008 * s, -0.04, 0.0]), (0.044, 0.046, 0.044), deform=lumpy(3, 2, 0.05)),
              FUR, f"arm{side}")
        k.add(f"cuff{side}", ring_band(wr - (wr - el) * 0.08, wr - el, 0.047, 0.03, thick=0.008), STITCH, f"arm{side}",
              fuse=False, surface="cloth")
    # Legs: white trousers, leather wraps round the shins, bare hare feet; two rings of bells and a spur at each heel
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        hip, knee, ank = np.array((0.072, 0.0, 0.48)) * m, np.array((0.09, -0.02, 0.3)) * m, np.array((0.092, 0.005, 0.085)) * m
        k.add(f"trouser{side}", tube([hip, (hip + knee) / 2 + np.array([0.008 * s, 0, 0]), knee], [0.082, 0.08, 0.068]),
              SHIRT, f"leg{side}", surface="cloth")
        k.add(f"shin{side}", tube([knee, (knee + ank) / 2, ank], [0.062, 0.058, 0.052]), WRAP, f"leg{side}",
              surface="leather")
        k.add(f"foot{side}", ell(np.array((0.095, -0.055, 0.034)) * m, (0.054, 0.108, 0.034)), FUR, f"leg{side}")
        k.add(f"toes{side}", ell(np.array((0.095, -0.13, 0.03)) * m, (0.046, 0.04, 0.028)), CREAM, f"leg{side}")
        # The wraps' straps, crossing bands of darker leather
        for j, z in enumerate((0.115, 0.175, 0.235)):
            c = knee + (ank - knee) * ((0.3 - z) / 0.215)
            k.add(f"strap{side}{j}", ring_band(c, knee - ank, 0.06, 0.018, thick=0.008), STRAP, f"leg{side}", fuse=False,
                  surface="leather")
        for row, z in enumerate((0.27, 0.135)):
            c = knee + (ank - knee) * ((0.3 - z) / 0.215)
            k.add(f"belt{side}{row}", ring_band(c, knee - ank, 0.062, 0.014, thick=0.008), STRAP, f"leg{side}", fuse=False,
                  surface="leather")
            for j, a in enumerate((-80, -40, 0, 40, 80)):
                ang = math.radians(a)
                dv = np.array([math.sin(ang) * s, -math.cos(ang), 0])
                cl.bell(k, f"bell{side}{row}{j}", c + dv * 0.077 - np.array([0, 0, 0.02]), (dv[0] * 0.35, dv[1] * 0.35, -1),
                        0.022, f"leg{side}")
        # The spur at the heel, a little steel star on a stem
        heel = np.array((0.094, 0.06, 0.09)) * m
        k.add(f"spurstem{side}", outward(tube([heel, heel + np.array([0.0, 0.04, 0.0])], [0.009, 0.008])), STEEL,
              f"leg{side}", fuse=False, surface="metal")
        star = []
        for i in range(10):
            a = 2 * math.pi * i / 10
            r = 0.026 if i % 2 == 0 else 0.011
            star.append((r * math.cos(a), r * math.sin(a)))
        from sculptkit import slab
        k.add(f"spur{side}",
              slab(star, heel + np.array([0, 0.052, 0]), (1, 0, 0), (0, 0, 1), 0.009), STEEL, f"leg{side}", fuse=False,
              surface="metal")
    # The head, the ears up through the hat
    cl.head(k, HC, HR, MC, MR, s=S)
    cl.ear(k, "earR", EAR_UP, EAR_R, "earR")
    cl.ear(k, "earL", EAR_OUT, EAR_R, "earL")
    # The hat: black felt, a flat crown and a brim, a band of flowers round its front
    k.add("hat", lathe(HAT_C, (0, 0, 1), [(0, -0.004), (0.155, -0.004), (0.16, 0.006), (0.152, 0.016), (0.108, 0.018),
                                          (0.104, 0.082), (0.094, 0.092), (0, 0.094)], seg=48), FELT, "head", fuse=False,
          surface="cloth")
    for i in range(7):
        a = math.radians(-90 + (i - 3) * 26)
        p = HAT_C + np.array([math.cos(a) * 0.112, math.sin(a) * 0.112, 0.042])
        o = unit(math.cos(a), math.sin(a), 0.15)
        a1, a2 = np.cross(o, (0, 0, 1)), None
        petals = []
        for q in range(10):
            t = 2 * math.pi * q / 10
            r = 0.026 if q % 2 == 0 else 0.016
            petals.append((r * math.cos(t), r * math.sin(t)))
        from sculptkit import slab
        k.add(f"flower{i}", slab(petals, p, np.cross((0, 0, 1), o), (0, 0, 1), 0.012), FLOWERS[i], "head", fuse=False,
              surface="leaf")
        k.add(f"heart{i}", outward(ell(p + o * 0.008, (0.009, 0.009, 0.009), sub=1)), "#F0C83A" if i % 3 else "#C08A20",
              "head", fuse=False, surface="leaf")
    # Ribbons of red, green and white streaming from the hat's sides, beside and behind the head
    for s in (1, -1):
        for i, col in enumerate((SASH, GREEN, WHITE)):
            p0 = HAT_C + np.array([0.13 * s, 0.03 + 0.03 * i, 0.0])
            path = [p0, p0 + np.array([0.035 * s, 0.03, -0.12]), p0 + np.array([0.06 * s + 0.012 * i * s, 0.06 + 0.02 * i, -0.24]),
                    p0 + np.array([0.075 * s + 0.02 * i * s, 0.09 + 0.02 * i, -0.33 + 0.03 * i])]
            k.add(f"ribbon{s}{i}", cl.ribbon(path, (s, 0.4, 0), 0.04, 0.012, taper=0.35, curl=0.9 * s), col, "head",
                  fuse=False, surface="cloth")
    # The waist's red sash knotted on the +X front, its ends hanging with tassels
    k.add("sash", ring_band((0, 0.0, 0.565), (0, 0, 1), 0.122, 0.045, thick=0.014), SASH, "body", fuse=False,
          surface="cloth")
    knot = np.array([0.085, -0.098, 0.565])
    k.add("knot", outward(ell(knot, (0.028, 0.02, 0.026), sub=2)), SASH, "body", fuse=False, surface="cloth")
    for i, (dx, dy) in enumerate(((0.025, 0.0), (0.06, 0.03))):
        path = [knot, knot + np.array([dx * 0.5, -0.01, -0.06]), knot + np.array([dx, dy - 0.005, -0.12])]
        k.add(f"sashend{i}", cl.ribbon(path, (0, -1, 0.2), 0.042, 0.012, taper=0.3), SASH, "body", fuse=False,
              surface="cloth")
        tp = path[-1] + np.array([0, 0, -0.012])
        k.add(f"tassel{i}", lathe(tp, (0, 0, -1), [(0, 0), (0.014, 0.004), (0.024, 0.045), (0, 0.05)], seg=14), SASH,
              "body", fuse=False, surface="cloth")
    # The staff in the -X fist, upright beside the body, carved bands, ribbons and tassels near its top
    g = np.array([-0.19, -0.155, 0.585]); d = unit(0.06, 0.0, 1.0)
    bot, top = g - d * (g[2] - 0.02) / d[2], g + d * (0.95 - g[2]) / d[2]
    k.add("staff", outward(tube([bot, g, top], [0.019, 0.02, 0.019])), STAFF, "armL", fuse=False, surface="leaf")
    for j, t in enumerate((0.12, 0.3, 0.62, 0.8, 0.88)):
        c = bot + (top - bot) * t
        k.add(f"band{j}", ring_band(c, d, 0.0215, 0.016, thick=0.006), STAFFD, "armL", fuse=False, surface="leaf")
    tie = bot + (top - bot) * 0.84
    for i, (col, dx) in enumerate(((SASH, -0.01), (GREEN, -0.03))):
        path = [tie, tie + np.array([dx, -0.01, -0.07]), tie + np.array([dx * 1.6, -0.005, -0.15])]
        k.add(f"staffribbon{i}", cl.ribbon(path, (0, -1, 0), 0.026, 0.01, taper=0.3), col, "armL", fuse=False,
              surface="cloth")
        tp = path[-1] + np.array([0, 0, -0.01])
        k.add(f"stafftassel{i}", lathe(tp, (0, 0, -1), [(0, 0), (0.01, 0.004), (0.018, 0.04), (0, 0.044)], seg=12),
              "#B8823A", "armL", fuse=False, surface="cloth")

    # Embroidery: the crossed maroon sashes (an X front and back), the collar's V, the hem's band
    def crossed(P):
        x, z = P[:, 0], P[:, 2]
        on = inside(z - 0.79, 0.004) * inside(0.585 - z, 0.004)
        b1 = inside(np.abs(x - (z - 0.69) * 0.95) - 0.024, 0.002)
        b2 = inside(np.abs(x + (z - 0.69) * 0.95) - 0.024, 0.002)
        return np.clip(b1 + b2, 0, 1) * on
    def crossed_mid(P):
        x, z = P[:, 0], P[:, 2]
        on = inside(z - 0.79, 0.004) * inside(0.585 - z, 0.004)
        l1 = inside(np.abs(x - (z - 0.69) * 0.95) - 0.006, 0.0015) * inside(np.abs(tri((z - 0.69) / 0.03)) - 0.6, 0.05)
        l2 = inside(np.abs(x + (z - 0.69) * 0.95) - 0.006, 0.0015) * inside(np.abs(tri((z - 0.69) / 0.03 + 0.5)) - 0.6, 0.05)
        return np.clip(l1 + l2, 0, 1) * on
    k.paint(crossed, CROSS, on=["chest", "torso"])
    k.paint(crossed_mid, STITCH2, on=["chest", "torso"])
    def collar(P):
        z, x = P[:, 2], P[:, 0]
        ring = inside(np.abs(z - 0.8) - 0.008, 0.002)
        vee = inside(np.abs(np.abs(x) - (z - 0.715) * 0.4) - 0.007, 0.002) * inside(0.715 - z, 0.003) * inside(z - 0.805, 0.003)
        return np.clip(ring + vee * inside(P[:, 1] + 0.03, 0.006), 0, 1)
    k.paint(collar, STITCH, on=["chest"])
    def hem(P):
        z = P[:, 2]
        return inside(np.abs(z - 0.468) - 0.011, 0.002) * inside(0.088 - np.hypot(P[:, 0], P[:, 1]), 0.004)
    def zig(P):
        th = np.arctan2(P[:, 1], P[:, 0])
        return inside(np.abs(P[:, 2] - (0.468 + 0.0055 * tri(th * 18 / (2 * math.pi)))) - 0.0032, 0.0015)
    k.paint(hem, STITCH, on=["hem", "torso"])
    k.paint(lambda P: zig(P) * inside(0.088 - np.hypot(P[:, 0], P[:, 1]), 0.004), STITCH2, on=["hem", "torso"])
    cl.face(k, MC, MR, s=S)
    k.build(voxel=0.0085, smooth=4, band=0.01, wband=0.06)
    cl.board(k.ob)
    k.eye_states(cl.eye_set(k, HC, HR, EYE_D, EYE_HALF, srgb(FUR), s=S, drop0=0.08))
    k.export(out)


if __name__ == "__main__":
    calusar(*args())
