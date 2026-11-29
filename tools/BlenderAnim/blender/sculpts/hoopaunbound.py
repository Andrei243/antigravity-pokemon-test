# Hoopa Unbound sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hoopaunbound.py -- <the export's Hoopa-Unbound.glb> <out.glb>
#
# Another body: a towering djinn, kin to hoopa.py by its palette, its gold rings and bands, its horns with their rings
# and its eyes cut straight on top and sloping to the nose (hoopa.py's cut, through sibling). From the references, the
# masses by size: (1) the trunk, a body of great magenta puffs round a pale blue chest, a black hollow ringed in gold in
# its middle and two small ones on the +X side, a dark horn out of each upper puff, a gold belt and a fringe of magenta
# rags under it; (2) the head under a towering magenta mane of spikes swept up and back, a pale blue face pushed
# forward into a muzzle, a wide grin with a band of white teeth, narrow yellow eyes with orange irises, a dark horn
# curving out on each side with a gold ring; (3) six hands floating free round it, pale blue forearms with gold cuffs
# and dark claws turned in toward the body, the +X middle one and the -X lower one each holding a great gold ring;
# (4) grey-blue legs striped magenta with gold anklets and gold toe points; (5) a grey-blue tail curving back to +X.
# Bones: body (0, 0, 0.556); head (0, -0.02, 0.693); armR/L (+-0.1, 0, 0.646) (the middle hands);
# hand0R/L (+-0.28, 0.04, 0.756) (the upper hands); hand1R/L (+-0.26, -0.02, 0.456) (the lower hands).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, ring_band, torus, on_ell, srgb, inside, unit, eye_look, polygon, lumpy,
                       sibling, args)

h_ = sibling("hoopa")
GOLD, HORN, INKH, SCLERA = h_.GOLD, h_.HORN, h_.INKH, h_.SCLERA
PINK, PINKD, ICE, GREY = "#C42A72", "#8E1C52", "#BCCAEA", "#8E9ABA"
IRIS, MOUTH, TEETH, VOID = "#E85A24", "#3A1424", "#F6F4F0", "#121016"

BODY_C, BODY_R = np.array([0.0, 0.0, 0.56]), np.array([0.12, 0.095, 0.12])
HEAD_C, HEAD_R = np.array([0.0, -0.045, 0.745]), np.array([0.058, 0.056, 0.055])
MUZ_C, MUZ_R = np.array([0.0, -0.092, 0.72]), np.array([0.044, 0.04, 0.03])


def spike(base, d, length, w, t):
    base = np.array(base, float); d = unit(*d)
    side = np.cross(d, (0, 0, 1.0))
    if np.linalg.norm(side) < 1e-3:
        side = np.array([1.0, 0, 0])
    side /= np.linalg.norm(side)
    face = np.cross(d, side)
    return hull([base + side * w, base - side * w, base + face * t, base - face * t,
                 base + d * length * 0.5 + side * w * 0.55, base + d * length * 0.5 - side * w * 0.55, base + d * length])


def trunk(k):
    k.add("body", ell(BODY_C, BODY_R), PINK, "body")
    k.add("puff", ell((0.115, 0.01, 0.615), (0.082, 0.08, 0.088)), PINK, "body", mirror=True)
    k.add("lowpuff", ell((0.1, 0.0, 0.505), (0.072, 0.07, 0.07)), PINK, "body", mirror=True)
    k.add("neck", ell((0.0, -0.025, 0.665), (0.055, 0.05, 0.05)), ICE, "head")
    k.add("waist", ell((0.0, 0.01, 0.44), (0.082, 0.068, 0.05)), GREY, "body")
    # the pale blue chest framed by the puffs, from the neck down to the hollow
    k.paint(lambda P: inside(np.abs(P[:, 0]) - (0.045 + 0.9 * np.clip(P[:, 2] - 0.56, 0, 0.1)), 0.004)
            * inside(0.545 - P[:, 2], 0.004) * (P[:, 1] < -0.02), ICE, on=["body", "puff", "neck"])
    # the black hollow in the middle, ringed in gold; two small ones on the +X puffs
    for c, rr, d, r in ((BODY_C, BODY_R, (0, -1, -0.12), 0.05),
                        ((0.115, 0.01, 0.615), (0.082, 0.08, 0.088), (0.75, -0.6, 0.05), 0.022),
                        ((0.1, 0.0, 0.505), (0.072, 0.07, 0.07), (0.6, -0.8, -0.1), 0.018)):
        p, n = on_ell(c, rr, d)
        k.decal(p, n, (r, r), VOID, eps=0.004, rings=10, segs=48)
        k.add(f"rim{r}", torus(p + n * 0.004, n, r + 0.004, 0.006 + r * 0.06), GOLD, "body", fuse=False,
              surface="metal")
    # a dark horn out of each upper puff
    for s, sn in ((1, "R"), (-1, "L")):
        k.add("puffhorn" + sn, spike((0.17 * s, 0.02, 0.665), (0.7 * s, 0.2, 0.55), 0.06, 0.02, 0.018), HORN, "body",
              fuse=False, surface="shell")
    # the gold belt, and the fringe of rags under it
    k.add("belt", ring_band((0.0, 0.01, 0.448), (0, 0, 1), 0.083, 0.022, thick=0.008), GOLD, "body", fuse=False,
          surface="metal")
    for i in range(9):
        a = math.radians(-160 + 140 * i / 8)
        d = np.array((math.cos(a), math.sin(a), 0))
        b = np.array((0.0, 0.01, 0.438)) + d * np.array((0.08, 0.066, 0))
        k.add(f"rag{i}", spike(b, d * 0.35 + np.array((0, 0, -1)), 0.05 + 0.012 * (i % 2), 0.016, 0.006), PINK,
              "body", fuse=False, surface="cloth")


def legs(k):
    for s, sn in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        P = [np.array(p) * m for p in ((0.055, 0.01, 0.43), (0.085, -0.02, 0.29), (0.088, 0.02, 0.165),
                                       (0.092, -0.03, 0.125))]
        k.add("thigh" + sn, ell(np.array((0.06, 0.005, 0.38)) * m, (0.052, 0.052, 0.07)), GREY, "body")
        k.add("leg" + sn, tube(P, [0.05, 0.04, 0.034, 0.03], seg=18), GREY, "body")
        # a magenta stripe down its outer side
        k.paint(lambda Q, s=s: inside(0.02 - (s * Q[:, 0] - 0.06 - 0.25 * (0.43 - Q[:, 2])), 0.003)
                * inside(Q[:, 2] - 0.42, 0.003) * inside(0.17 - Q[:, 2], 0.003), PINK, on=["leg" + sn, "thigh" + sn])
        k.add("anklet" + sn, ring_band(np.array((0.088, 0.01, 0.175)) * m, (0, 0, 1), 0.036, 0.02, thick=0.008), GOLD,
              "body", fuse=False, surface="metal")
        k.add("toe" + sn, spike(np.array((0.092, -0.045, 0.125)) * m, (0.25 * s, -1, 0.1), 0.05, 0.022, 0.018), GOLD,
              "body", fuse=False, surface="metal")


def tail(k):
    T = [(0.0, 0.07, 0.43), (0.07, 0.16, 0.37), (0.16, 0.22, 0.37), (0.25, 0.26, 0.42), (0.31, 0.28, 0.47)]
    k.add("tail", tube(T, [0.045, 0.036, 0.028, 0.019, 0.01], seg=16), GREY, "body")
    k.paint(lambda P: inside(np.linalg.norm(P - np.array(T[-1]), axis=1) - 0.06, 0.004), PINK, on=["tail"])
    k.add("tailfin", spike((0.3, 0.275, 0.47), (0.7, 0.35, 0.45), 0.06, 0.02, 0.008), PINK, "body", fuse=False,
          surface="cloth")


def head(k):
    k.add("head", ell(HEAD_C, HEAD_R), ICE, "head")
    k.add("muzzle", ell(MUZ_C, MUZ_R), ICE, "head")
    k.add("mane", ell((0.0, 0.0, 0.79), (0.07, 0.06, 0.06), deform=lumpy(5, 3, 0.12)), PINK, "head")
    # the mane over the crown and the back of the head
    k.paint(lambda P: inside((P[:, 1] + 0.02) * -1.4 + (0.77 - P[:, 2]), 0.004), PINK, on=["head"])
    # the towering mane: magenta spikes raying up and back
    for j, (ax, el, ln) in enumerate(((0, 80, 0.17), (14, 70, 0.15), (-14, 70, 0.15), (30, 55, 0.12),
                                      (-30, 55, 0.12), (48, 38, 0.1), (-48, 38, 0.1), (0, 45, 0.13))):
        a, e = math.radians(ax), math.radians(el)
        d = unit(math.sin(a) * math.cos(e), 0.55 * math.cos(e) + 0.25, math.sin(e))
        b = np.array((0.0, 0.0, 0.8)) + d * 0.04
        k.add(f"lock{j}", spike(b, d, ln, 0.034, 0.022), PINK if j % 2 == 0 else PINKD, "head", fuse=False,
              surface="hair")
    # the horns: dark, curving out and up, each with its gold ring
    for s, sn in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        pts = np.array([(0.05, -0.02, 0.77), (0.1, -0.01, 0.795), (0.135, 0.0, 0.84), (0.145, 0.005, 0.88)]) * m
        k.add("horn" + sn, tube(pts, [0.02, 0.016, 0.01, 0.005], seg=16), HORN, "head")
        k.add("hornring" + sn, torus(np.array((0.105, -0.01, 0.8)) * m, unit(0.75 * s, 0, 0.6), 0.023, 0.006), GOLD,
              "head", fuse=False, surface="metal")
    # the grin: a wide dark mouth under the muzzle with a band of white teeth along its top
    mp, mn = on_ell(MUZ_C, MUZ_R, (0, -1, -0.45))
    k.decal(mp, mn, (0.042, 0.022), MOUTH, eps=0.003, rings=10, segs=56,
            outline=lambda th: min(1.0, 0.6 / math.sin(th)) if math.sin(th) > 1e-6 else 1.0)
    saw = [(-1, 1), (1, 1), (1, -0.2)] + [(1 - 0.25 * i, -0.2 - 0.8 * (i % 2)) for i in range(1, 8)] + [(-1, -0.2)]
    k.decal(mp + np.array((0, -0.002, 0.008)), mn, (0.031, 0.0065), TEETH, eps=0.0045, rings=6, segs=72,
            outline=polygon(saw))


CS, CI, CK, CL = srgb(SCLERA), srgb(IRIS), srgb(INKH), srgb(ICE)
EYE_D = (0.42, -0.86, 0.2)


def eye_open(u, v):
    c = np.tile(CS, (len(u), 1))
    c[((u + 0.06) / 0.6) ** 2 + ((v + 0.05) / 0.66) ** 2 < 1] = CI
    c[((u + 0.06) / 0.17) ** 2 + ((v + 0.05) / 0.44) ** 2 < 1] = CK
    c[v > h_.EA + h_.EB * u - 0.22] = CK          # the dark lid along the cut top
    return c


def eyes(k, state):
    p, n = on_ell(HEAD_C, HEAD_R, EYE_D)
    look = eye_look(state, eye_open, CL, CK, line=0.16)
    k.decal(p, n, (0.02, 0.016), look, eps=0.004, rings=20, segs=56, outline=h_.cut, mirror=True)


def hands(k):
    """Six hands floating free: forearms with gold cuffs at their outer ends, claws turned in toward the body."""
    for s, sn in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        for j, (bone, o, h) in enumerate((("hand0", (0.31, 0.04, 0.8), (0.215, 0.0, 0.79)),
                                          ("arm", (0.34, -0.02, 0.625), (0.245, -0.06, 0.6)),
                                          ("hand1", (0.31, -0.03, 0.44), (0.215, -0.07, 0.455)))):
            o, h = np.array(o) * m, np.array(h) * m
            b = bone + sn
            k.add(f"fore{sn}{j}", tube([o, h], [0.036, 0.03], seg=18), ICE, b)
            k.add(f"hand{sn}{j}", ell(h + (h - o) * 0.15, (0.044, 0.04, 0.036)), ICE, b)
            ax = unit(*(h - o))
            k.add(f"cuff{sn}{j}", ring_band(o + ax * 0.03, ax, 0.038, 0.024, thick=0.009), GOLD, b, fuse=False,
                  surface="metal")
            tip = h + ax * 0.04
            for c, dz in enumerate((-0.02, 0.0, 0.02)):
                d = unit(*(ax * 0.7 + np.array((0, -0.25, -0.55)) + np.array((0, dz * 8, 0))))
                k.add(f"claw{sn}{j}{c}", spike(tip + np.array((0, dz, -0.012)), d, 0.05, 0.014, 0.012), INKH, b,
                      fuse=False, surface="shell")
    # the great rings: held by the +X middle hand and the -X lower hand, faces to the front
    for bone, c, n in (("armR", (0.27, -0.085, 0.535), (0.35, -0.94, 0)), ("hand1L", (-0.22, -0.11, 0.39), (-0.35, -0.94, 0))):
        k.add("bigring" + bone, torus(c, unit(*n), 0.065, 0.009, seg=64), GOLD, bone, fuse=False, surface="metal")


def hoopaunbound(src, dst):
    k = Kit(src, coat="fur")
    trunk(k)
    legs(k)
    tail(k)
    head(k)
    hands(k)
    k.build(voxel=0.0058, smooth=4, band=0.004, wband=0.04)
    k.eye_states(lambda state: eyes(k, state))
    k.export(dst)


if __name__ == "__main__":
    hoopaunbound(*args())
