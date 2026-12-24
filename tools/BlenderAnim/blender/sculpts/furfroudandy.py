# Furfrou in the Dandy Trim, and the dog every one of this script's four trims is built on (sculptkit.py):
#   blender --background --factory-startup --python sculpts/furfroudandy.py -- <the export's Furfrou-Dandy.glb> <out.glb>
# furfroulareine.py, furfroukabuki.py and furfroupharaoh.py call furfrou_trim(src, out, trim) through sibling.
#
# A trim is the natural coat clipped: the same poodle (furfrou.py's skull, dark face and snout, blue nose, red eye under
# its blue lid, its trunk, legs, paws and claws, all taken from that script), its white fur cut smooth all over, the
# long locks hanging in front of the shoulders, a short tail stub, and the trim's colour on the head, the locks, the
# lower legs and the tail:
#   Dandy     a white top hat with a green band and a broad brim, a green curl of forelock under its front, a green
#             necktie down the chest, the locks ending in flared green cuffs, the waist clipped bare to the dark skin,
#             green boots with a white point at the front, and the tail a green tube flaring at its top on a dark stub.
#   La-Reine  a great round white bouffant with one fat cyan curl at its front, the locks banded in dark brown and cyan
#             below, ending in cyan ringlets, cyan cuffs at the paws, the tail a cyan egg on a cyan knot.
#   Kabuki    a red bob cut straight over the brow with a red topknot, a great white pompadour swept back over it, a
#             white cravat at the throat, the locks white with red chevrons edged dark, red boots ringed dark twice,
#             the tail a fan of four red slats.
#   Pharaoh   a tall white headdress leaning back, banded blue, two blue balls on a stalk at its front, a blue bib, the
#             locks white with three dark spots and blue below, the legs banded blue, the tail a blue ball on a knot.
#
# The pictures overrule the old sculptor here: no puffs or tori on the legs but boots and cuffs to the paw, the hat a
# true top hat wider than the head, the locks long and the trims' own colours everywhere they show.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, hull, outward, lathe, ribbon, ring_band, srgb, inside, unit, sibling, args)

fr = sibling("furfrou_first")                     # the natural coat: its frame, face, nose and eyes
WHITE, FACE, PAW, CLAW = fr.WHITE, fr.FACE, fr.PAW, fr.CLAW
H, M = fr.H, fr.M
LEG_X, FORE_Y, HIND_Y, LEG_TOP = fr.LEG_X, fr.FORE_Y, fr.HIND_Y, fr.LEG_TOP

TRIMS = {
    "Dandy": dict(colour="#86D02C", dark="#5C9A1C", lock_end=0.24, cuff_top=0.125, tail_stub=FACE),
    "La-Reine": dict(colour="#6EC6EC", dark="#5A4440", lock_end=0.215, cuff_top=0.09, tail_stub="#6EC6EC"),
    "Kabuki": dict(colour="#E8502E", dark="#3E3034", lock_end=0.2, cuff_top=0.13, tail_stub="#E8502E"),
    "Pharaoh": dict(colour="#2E7CD4", dark="#5E4640", lock_end=0.225, cuff_top=0.09, tail_stub="#2E7CD4"),
}
LEGS = ["foreleg", "hindleg", "forecuff", "hindcuff"]


# --- the clipped dog ------------------------------------------------------------------------------------------------
def add_legs(k, t):
    for bone, y, nm, top in (("leg{s}", FORE_Y, "fore", (0.05, 0.058, 0.095)), ("hind{s}", HIND_Y, "hind", (0.058, 0.07, 0.1))):
        k.add(f"{nm}top", ell((LEG_X - 0.004, y + 0.004, LEG_TOP), top), WHITE, bone, mirror=True)
        k.add(f"{nm}leg", tube([(LEG_X, y, LEG_TOP), (LEG_X, y - 0.003, 0.15), (LEG_X, y - 0.006, 0.05)],
                               [0.042, 0.035, 0.033]), WHITE, bone, mirror=True)
        # a smooth boot or cuff down to the paw, a little fuller than the leg
        k.add(f"{nm}cuff", tube([(LEG_X, y - 0.004, t["cuff_top"]), (LEG_X, y - 0.006, 0.035)], [0.037, 0.041]),
              WHITE, bone, mirror=True)
        k.add(f"{nm}paw", ell((LEG_X, y - 0.018, 0.02), (0.035, 0.045, 0.022)), PAW, bone, mirror=True)
        for j, dx in enumerate((-0.016, 0.0, 0.016)):
            c = np.array((LEG_X + dx, y - 0.059, 0.012))
            k.add(f"{nm}claw{j}", hull([c + (-0.007, 0.012, -0.008), c + (0.007, 0.012, -0.008), c + (-0.006, 0.012, 0.007),
                                        c + (0.006, 0.012, 0.007), c + (0, -0.008, -0.004)]), CLAW, bone, fuse=False,
                  mirror=True, surface="shell")


def add_head(k):
    """furfrou.py's head without its mop: the skull, the dark face and snout, a smooth clipped cap of white over it."""
    k.add("skull", ell(H, (0.066, 0.07, 0.066)), WHITE, "head")
    k.add("crown", ell(M + (0, 0.01, -0.02), (0.088, 0.094, 0.075)), WHITE, "head")
    k.add("face", ell(H + (0, -0.03, -0.004), (0.05, 0.048, 0.046)), FACE, "head")
    k.add("snout", tube([(0, -0.23, 0.53), (0, -0.28, 0.512), (0, -0.315, 0.497)], [0.04, 0.032, 0.026]), FACE, "head")
    k.add("jaw", ell((0, -0.26, 0.49), (0.03, 0.04, 0.02)), FACE, "head")


def add_locks(k, t):
    """The long locks hanging from the cap in front of the shoulders, clipped smooth, down to the trim's length."""
    e = t["lock_end"]
    pts = [(0.07, -0.19, 0.56), (0.1, -0.2, 0.47), (0.11, -0.2, 0.38), (0.109, -0.196, 0.3), (0.104, -0.19, e + 0.02)]
    k.add("lock", blade(pts, [0.05, 0.064, 0.068, 0.066, 0.046], LOCK_FLAT, 0.42), WHITE, "ear{s}", mirror=True)


LOCK_FLAT = unit(1, -0.5, 0)            # the locks' thin way: their broad faces look to the front camera


def lock_q(P):
    """Height along a lock's stripes: they slope down toward the front."""
    return P[:, 2] - 0.5 * (P[:, 1] + 0.195)


def add_tail_stub(k, t):
    k.add("tailstub", tube([(0, 0.14, 0.35), (0.012, 0.18, 0.4), (0.026, 0.2, 0.44)], [0.026, 0.021, 0.019]),
          t["tail_stub"], "tail")


def leg_y(P):
    return np.where(P[:, 1] < 0.01, FORE_Y, HIND_Y) - 0.006


# --- the four trims -------------------------------------------------------------------------------------------------
def dandy(k, t):
    G = t["colour"]
    # the top hat, tipped a little back: a broad brim curling up at its edge, a crown flaring to its top
    d = unit(0, 0.12, 1)
    c = np.array((0, -0.165, 0.588))
    k.add("hat", lathe(c, d, [(0, -0.006), (0.165, -0.006), (0.176, 0.0), (0.178, 0.012), (0.165, 0.008), (0.1, 0.014),
                              (0.092, 0.03), (0.088, 0.12), (0.096, 0.19), (0.1, 0.2), (0.092, 0.208), (0, 0.208)], seg=48),
          WHITE, "head", fuse=False, surface="fur")
    k.add("hatband", ring_band(c + d * 0.036, d, 0.093, 0.034, thick=0.008), G, "head", fuse=False, surface="cloth")
    # the green curl of forelock under the brim's front
    k.add("forelock", outward(tube([(0, -0.24, 0.585), (0, -0.29, 0.582), (0, -0.316, 0.562), (0, -0.308, 0.538),
                                    (0, -0.29, 0.54)], [0.022, 0.024, 0.021, 0.017, 0.013])), G, "head", fuse=False,
          surface="hair")
    # the necktie down the chest under a small knot
    k.add("tieknot", ell((0, -0.2, 0.425), (0.024, 0.016, 0.02)), G, "body", fuse=False, surface="cloth")
    k.add("tie", ribbon([(0, -0.207, 0.418), (0, -0.192, 0.37), (0.006, -0.183, 0.315), (0.01, -0.178, 0.27)],
                        [0.03, 0.044, 0.05, 0.0], thick=0.012, face=(0, -1, 0.15)), G, "body", fuse=False, surface="cloth")
    # the locks end in flared green cuffs
    k.add("lockcuff", blade([(0.108, -0.196, 0.29), (0.107, -0.194, 0.265), (0.105, -0.191, 0.245)], [0.06, 0.068, 0.075],
                            LOCK_FLAT, 0.38), WHITE, "ear{s}", mirror=True)
    k.paint(lambda P: inside(P[:, 2] - 0.272, 0.004), G, on=["lock"])
    # the waist clipped bare to the dark skin
    k.paint(lambda P: inside(P[:, 1] - 0.088, 0.0035) * inside(0.035 - P[:, 1], 0.0035) * (P[:, 2] > 0.2), FACE)
    # green boots with a white point at the front
    def boot(P):
        dx = np.abs(np.abs(P[:, 0]) - LEG_X)
        front = P[:, 1] - leg_y(P) < -0.018
        notch = front * (P[:, 2] > 0.068 + 2.4 * dx)
        return inside(P[:, 2] - t["cuff_top"], 0.004) * (1 - notch)
    k.paint(boot, G, on=LEGS)
    # the tail: a green tube flaring to its top on the dark stub
    td = unit(0.3, 0.35, 1)
    k.add("tailtube", lathe((0.024, 0.198, 0.432), td, [(0, 0), (0.034, 0), (0.037, 0.02), (0.04, 0.11), (0.05, 0.155),
                                                         (0.052, 0.165), (0.046, 0.17), (0, 0.17)], seg=36),
          G, "tail", fuse=False, surface="fur")


def la_reine(k, t):
    C, D = t["colour"], t["dark"]
    # the great round bouffant over the head, fused, and its one fat cyan curl at the front
    k.add("bouffant", ell((0, -0.14, 0.662), (0.128, 0.134, 0.118)), WHITE, "head")
    k.add("curl", outward(tube([(0.025, -0.22, 0.74), (0.045, -0.295, 0.76), (0.06, -0.345, 0.72), (0.058, -0.33, 0.67),
                                (0.046, -0.3, 0.665)], [0.032, 0.038, 0.035, 0.03, 0.022])), C, "head", fuse=False,
          surface="hair")
    # the locks end in ringlets, banded dark, cyan from the middle down
    k.add("lockring", ell((0.108, -0.192, 0.25), (0.05, 0.05, 0.045)), WHITE, "ear{s}", mirror=True)
    k.add("lockringb", ell((0.1, -0.2, 0.208), (0.04, 0.04, 0.032)), WHITE, "ear{s}", mirror=True)
    k.paint(lambda P: inside(lock_q(P) - 0.39, 0.004), C, on=["lock"])
    for q in (0.505, 0.445, 0.355, 0.29):
        k.paint(lambda P, q=q: inside(np.abs(lock_q(P) - q) - 0.012, 0.003), D, on=["lock"])
    k.paint(lambda P: inside(P[:, 2] - t["cuff_top"], 0.004), C, on=LEGS)
    # the tail: a cyan egg on a cyan knot
    k.add("tailknot", ell((0.03, 0.208, 0.452), (0.03, 0.03, 0.026)), C, "tail")
    k.add("tailpom", ell((0.048, 0.226, 0.55), (0.062, 0.062, 0.08), rot=(12, -12, 0)), C, "tail")


def kabuki(k, t):
    R, D = t["colour"], t["dark"]
    # the red bob round the head, cut straight over the brow, and the white pompadour swept back over it
    k.add("bob", ell((0, -0.17, 0.575), (0.09, 0.085, 0.07)), WHITE, "head")
    k.paint(lambda P: (P[:, 2] > 0.48) * 1.0, R, on=["bob", "crown", "skull"])
    # the locks' tops are the bob's sides, falling red beside the face
    k.paint(lambda P: inside(0.475 - P[:, 2], 0.004), R, on=["lock"])
    k.add("pomp", ell((0, -0.06, 0.695), (0.122, 0.175, 0.066), rot=(12, 0, 0)), WHITE, "head")
    k.add("pompback", ell((0, 0.035, 0.718), (0.126, 0.1, 0.058)), WHITE, "head")
    k.add("pompfront", ell((0, -0.2, 0.665), (0.085, 0.06, 0.045)), WHITE, "head")
    for j, (x, d, ln) in enumerate(((0.0, (0, -0.5, 1), 0.075), (0.026, (0.45, -0.4, 1), 0.06),
                                    (-0.026, (-0.45, -0.4, 1), 0.06))):
        k.add(f"topknot{j}", fr.spike((x, -0.255, 0.64), d, ln, 0.022, 0.026), R, "head", fuse=False, surface="hair")
    # the white cravat at the throat, in two layers of drapes
    CRAVAT = "#F2F0EA"
    for j, (x, z0, ln) in enumerate(((0.0, 0.445, 0.09), (0.03, 0.44, 0.075), (-0.03, 0.44, 0.075), (0.015, 0.4, 0.07),
                                     (-0.015, 0.4, 0.07))):
        y0 = -0.212 if z0 > 0.42 else -0.205
        k.add(f"cravat{j}", ribbon([(x, y0, z0), (x * 1.25, y0 + 0.004, z0 - ln * 0.5), (x * 1.4, y0 + 0.01, z0 - ln)],
                                   [0.034, 0.04, 0.012], thick=0.012, face=(x * 6, -1, 0.1)), CRAVAT, "head", fuse=False,
              surface="cloth")
    # the locks white with red chevrons, each edged dark below
    chev = lambda P: P[:, 2] - 1.1 * (P[:, 1] + 0.195)          # steeper than the other trims' stripes
    for q in (0.41, 0.33, 0.25):
        k.paint(lambda P, q=q: inside(np.abs(chev(P) - q) - 0.022, 0.003), R, on=["lock"])
        k.paint(lambda P, q=q: inside(np.abs(chev(P) - (q - 0.03)) - 0.008, 0.003), D, on=["lock"])
    # the dark skin of the throat behind the cravat
    k.paint(lambda P: (P[:, 1] < -0.165) * inside(0.4 - P[:, 2], 0.004), FACE, on=["neck"])
    # red boots ringed dark twice
    k.paint(lambda P: inside(P[:, 2] - t["cuff_top"], 0.004), R, on=LEGS)
    for z in (0.06, 0.098):
        k.paint(lambda P, z=z: inside(np.abs(P[:, 2] - z) - 0.005, 0.0025), D, on=LEGS)
    # the tail: a fan of four red slats, its plane turned toward +X
    b = unit(0.5, 0.86, 0)
    n = np.cross(b, (0, 0, 1.0)); n /= np.linalg.norm(n)
    base = np.array((0.02, 0.19, 0.43))
    for j, (a, ln) in enumerate(((22, 0.13), (42, 0.16), (62, 0.165), (82, 0.15))):
        d = b * math.cos(math.radians(a)) + np.array((0, 0, 1.0)) * math.sin(math.radians(a))
        s = np.cross(n, d); s /= np.linalg.norm(s)
        p0, p1 = base + d * 0.01, base + d * ln
        w0, w1, th = 0.012, 0.024, 0.014
        k.add(f"slat{j}", hull([p0 + s * w0 + n * th, p0 - s * w0 + n * th, p0 + s * w0 - n * th, p0 - s * w0 - n * th,
                                p1 + s * w1 + n * th, p1 - s * w1 + n * th, p1 + s * w1 - n * th, p1 - s * w1 - n * th]),
              R, "tail", fuse=False, surface="fur")


def pharaoh(k, t):
    B, D = t["colour"], t["dark"]
    # the tall headdress leaning back, tapering to its top, fused, with two blue bands
    lean = math.radians(16)
    ax = np.array((0, math.sin(lean), math.cos(lean)))
    hc = np.array((0, -0.135, 0.675))

    def taper(V):
        f = 1.06 - 0.26 * (V[:, 2] + 1) / 2
        V = V.copy(); V[:, 0] *= f; V[:, 1] *= f
        return np.sign(V) * np.abs(V) ** 0.65
    k.add("headdress", ell(hc, (0.092, 0.108, 0.122), rot=(16, 0, 0), deform=taper), WHITE, "head")
    for q in (0.04, 0.085):
        k.paint(lambda P, q=q: inside(np.abs((P - hc) @ ax - q) - 0.013, 0.003), B, on=["headdress"])
    # the two blue balls on a stalk at its front
    k.add("ball", ell((0.034, -0.258, 0.71), (0.04, 0.038, 0.04)), B, "head", fuse=False, surface="skin")
    k.add("ballsmall", ell((0.03, -0.288, 0.615), (0.026, 0.025, 0.026)), B, "head", fuse=False, surface="skin")
    k.add("stalk", outward(tube([(0.034, -0.235, 0.7), (0.036, -0.28, 0.665), (0.03, -0.288, 0.625)], [0.012, 0.012, 0.011])), B,
          "head", fuse=False, surface="skin")
    # a blue bib down the chest between the locks
    k.paint(lambda P: (P[:, 1] < -0.125) * inside(P[:, 2] - 0.47, 0.004) * inside(0.27 - P[:, 2], 0.004), B,
            on=["chest", "neck"])
    # the locks: three dark spots, blue below
    k.paint(lambda P: inside(lock_q(P) - 0.3, 0.004), B, on=["lock"])
    for q in (0.47, 0.41, 0.35):
        k.paint(lambda P, q=q: inside(np.hypot((P[:, 1] + 0.205) / 0.038, (lock_q(P) - q) / 0.017) - 1, 0.08), D,
                on=["lock"])
    # the legs: a blue band and a blue cuff
    k.paint(lambda P: inside(P[:, 2] - 0.075, 0.004) + inside(np.abs(P[:, 2] - 0.14) - 0.02, 0.004), B, on=LEGS)
    # the tail: a blue ball on a knot
    k.add("tailknot", ell((0.03, 0.208, 0.452), (0.028, 0.028, 0.024)), B, "tail")
    k.add("tailball", ell((0.046, 0.224, 0.54), (0.056, 0.056, 0.07), rot=(12, -12, 0)), B, "tail")


TRIM_PARTS = {"Dandy": dandy, "La-Reine": la_reine, "Kabuki": kabuki, "Pharaoh": pharaoh}


def furfrou_trim(src, out, trim):
    t = TRIMS[trim]
    k = Kit(src, coat="fur")
    fr.k = k                        # furfrou.py's own functions lay their parts on this kit
    fr.add_body()
    add_legs(k, t)
    add_head(k)
    add_locks(k, t)
    add_tail_stub(k, t)
    TRIM_PARTS[trim](k, t)
    fr.add_nose()
    k.build(voxel=0.007, smooth=4, band=0.005, wband=0.06)
    k.eye_states(fr.eyes)
    k.export(out)


if __name__ == "__main__":
    src, dst = args()
    furfrou_trim(src, dst, "Dandy")
