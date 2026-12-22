# Acviltor, the golden eagle (Carpathia No. 10064), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py), on Acvilet's frame (acvilet.py, through sibling("acvilet")):
#   blender --background --factory-startup --python sculpts/acviltor.py -- <the export's Acviltor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10064-Acviltor.jpg) and its brief (CP-dex-2, "64. Acviltor: the
# golden eagle"): Acvilet grown into a fighter: a deep dark-brown chest thrown forward, the head low between the
# shoulders and turned to look past one of them, a mane of long golden feathers that streams back off the crown over the
# nape, a dark face with a burning orange eye under a hard brow, a great hooked beak and a white bib that ends in points;
# wings lifted high at the wrist with a cape of long golden feathers falling from it, dark and tawny rows along the arm,
# and long parted fingers whose ends are bronze blades; white shaggy trousers over thick yellow feet with dark talons.
#
# acviltortale.py hangs the legion's armour on what is named here: HEAD, SKULL, CHEST and WAIST.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, outward, args, sibling

av = sibling("acvilet")
m, Fur, Dress, look, plume, Wing, coat, hood, leg, beak, mix = av.m, av.Fur, av.Dress, av.look, av.plume, av.Wing, av.coat, av.hood, av.leg, av.beak, av.mix
FINGER, ROUND, LEAF, UP = av.FINGER, av.ROUND, av.LEAF, av.UP

GOLD, GOLD2, GOLDDK, GOLDLT = "#E8B64A", "#DBA440", "#B27E34", "#F4CB66"
BROWN, BROWN2, BROWNLT, FACE = "#4A3A2B", "#382C21", "#5C4936", "#43352A"
TAWNY, TAWNYDK, BRONZE, BRONZELT, BRONZEDK = "#B07A36", "#7C5427", "#A9703C", "#C98E58", "#7C4E2A"
WHITE, WHITEDK = "#F2EEE2", "#C6B8A6"
BEAK, BEAKLOW, FOOT, SCUTE, CLAW = "#EFC03A", "#C38F28", "#E9BA36", "#CF9C2C", "#4A3A2C"
IRIS, INK = "#F0802A", "#140E0A"

HEAD, SKULL = m.Head((0, -0.165, 0.865), 6, 18, 1.24), np.array([0.128, 0.142, 0.122])
CHEST = ((0, -0.095, 0.655), (0.178, 0.15, 0.172), (24, 0, 0))                    # its middle, its half sizes and its lean
WAIST = ((0, 0.03, 0.5), (0.148, 0.165, 0.165), (-22, 0, 0))
U = 0.0016


def trunk(k):
    k.add("chest", ell(CHEST[0], CHEST[1], rot=CHEST[2]), BROWN, "body")
    k.add("body", ell(WAIST[0], WAIST[1], rot=WAIST[2]), BROWN, "body")
    k.add("rump", ell((0, 0.15, 0.4), (0.09, 0.11, 0.08), rot=(-20, 0, 0)), BROWN, "tail")
    k.add("neck", tube([(0, -0.06, 0.73), (0, -0.115, 0.81), (0, -0.15, 0.87)], [0.145, 0.142, 0.135]), BROWN, "head")
    for s, b, y in ((1, "R", 0.0), (-1, "L", -0.06)):
        k.add(f"thigh{b}", ell((0.12 * s, y, 0.36), (0.098, 0.115, 0.138), rot=(10, s * 7, 0)), BROWN, f"leg{b}")
        k.add(f"shank{b}", ell((0.13 * s, y - 0.005, 0.25), (0.074, 0.078, 0.078)), WHITE, f"leg{b}")


def head(k):
    H = HEAD
    k.add("skull", H.put(ell((0, 0.004, 0.0), SKULL)), GOLD, "head")
    k.add("face", H.put(ell((0, -0.045, -0.03), (0.108, 0.105, 0.09))), FACE, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"brow{b}", H.put(tube([(0.018 * s, -0.146, 0.016), (0.052 * s, -0.132, 0.041), (0.09 * s, -0.094, 0.054), (0.116 * s, -0.04, 0.05)], [0.0155, 0.0205, 0.0185, 0.007])), GOLD2, "head")
    k.add("muzzle", H.put(ell((0, -0.125, -0.022), (0.048, 0.036, 0.043))), FACE, "head")
    beak(H, k, "beaklow", [(0, -0.115, -0.054), (0, -0.165, -0.066), (0, -0.2, -0.075)], [0.035, 0.0265, 0.009], [(0, BEAKLOW), (1, "#D3A02E")], wide=0.95)
    beak(H, k, "beak", [(0, -0.115, -0.014), (0, -0.165, -0.004), (0, -0.212, -0.022), (0, -0.238, -0.066), (0, -0.23, -0.114)], [0.05, 0.049, 0.039, 0.021, 0.0015], [(0, "#DDA82E"), (0.35, "#F6D05A"), (0.72, BEAK), (1, "#B98524")], wide=0.74)
    for s in (1, -1):
        k.add(f"gape{s}", outward(H.put(tube([(0.034 * s, -0.198, -0.056), (0.046 * s, -0.158, -0.052), (0.062 * s, -0.12, -0.038)], [0.004, 0.0095, 0.004], seg=10, per=4))), "#E2B234", "head", fuse=False, surface="shell")
        k.add(f"nostril{s}", H.put(ell((0.033 * s, -0.168, 0.012), (0.0045, 0.01, 0.0055), rot=(22, 0, 0), sub=2)), "#6A4418", "head", fuse=False, surface="shell")
    return H


def skin(P, C):
    x, y, z = P.T; q = (P - HEAD.o) @ HEAD.M / HEAD.s; th = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); up = q[:, 2]
    hd = (z > 0.76) & (np.linalg.norm(q * (1, 0.9, 1), axis=1) < 0.2)
    # gold over the crown and back; the dark face runs from the brow round under the cheek in points
    face = inside(up - np.interp(th, [0, 0.4, 0.9, 1.3], [0.03, 0.05, 0.04, -0.02]), 0.004) * inside(th - (1.16 + 0.16 * tri(up * 22)), 0.04)
    D = mix(C, GOLD, hd * (1 - face)); D = mix(D, FACE, hd * face)
    D = mix(D, GOLD2, (y > -0.1) * smoothstep(0.7, 0.74, z) * (~hd))
    D = mix(D, BROWN2, smoothstep(0.52, 0.42, z) * smoothstep(0.08, 0.04, np.abs(x)) * 0.8)
    t = np.hypot(np.abs(x) - 0.125, y + 0.03 - 0.03 * np.sign(x))                                                     # the trousers, all the way round
    D = mix(D, WHITE, inside(z - 0.405 - 0.014 * tri(np.arctan2(y, np.abs(x) - 0.12) * 2.2), 0.005) * inside(t - 0.135, 0.01) * (np.abs(x) > 0.03) * (y > -0.2))
    return mix(D, WHITE, (y < -0.08) * inside(np.abs(x) - np.interp(z, [0.6, 0.66, 0.74, 0.8], [0.0, 0.07, 0.125, 0.13]), 0.004) * inside(up + 0.076, 0.003) * inside(-(z - 0.6), 0.01))


def feathers(F, H):
    w = dict(ridge=0.1, flick=0.1, wild=0.4, sharp=0.95, sway=0.06)
    coat(F, "breast", [(0.43, 0.44, 0.0, -100, 100, 9, 0.06, 0.055, BROWN2, "body"), (0.51, 0.52, 0.0, -108, 108, 9, 0.062, 0.058, BROWN, "body"), (0.59, 0.6, 0.0, -108, 108, 9, 0.062, 0.058, BROWNLT, "body"), (0.67, 0.68, -0.02, 46, 108, 3, 0.06, 0.055, BROWN, "body"), (0.68, 0.67, -0.02, -108, -46, 3, 0.06, 0.055, BROWN, "body")], **w)
    coat(F, "back", [(0.42, 0.42, 0.04, 104, 256, 8, 0.075, 0.06, BROWN2, "body"), (0.51, 0.51, 0.04, 100, 260, 8, 0.075, 0.06, BROWN, "body"), (0.6, 0.6, 0.02, 98, 262, 8, 0.075, 0.06, BROWNLT, "body")], **w)
    # the golden cape: long feathers over the shoulders and down the nape
    c = dict(ridge=0.12, flick=0.14, wild=0.45, sharp=1.0, sway=0.1)
    coat(F, "cape", [(0.675, 0.7, 0.0, 88, 272, 11, 0.11, 0.05, "#C48E38", "body"), (0.735, 0.75, -0.02, 84, 276, 11, 0.115, 0.05, GOLD2, "body"), (0.79, 0.79, -0.05, 82, 278, 9, 0.115, 0.05, GOLD, "head")], **c)
    # the white bib, in long torn points
    coat(F, "bib", [(0.655, 0.76, -0.04, -34, 34, 4, 0.075, 0.06, WHITE, "body"), (0.7, 0.78, -0.05, -46, 46, 5, 0.065, 0.055, "#E9E3D4", "head"), (0.745, 0.8, -0.06, -56, 56, 6, 0.055, 0.05, WHITE, "head")], **w)
    for s, b, y in ((1, "R", 0.0), (-1, "L", -0.06)):
        for r, (z, R, n, L, root, c_) in enumerate(((0.218, 0.078, 9, 0.066, 0.034, WHITEDK), (0.268, 0.09, 9, 0.066, 0.04, WHITE), (0.322, 0.102, 9, 0.066, 0.04, WHITE), (0.378, 0.106, 8, 0.066, 0.04, WHITE), (0.435, 0.1, 7, 0.062, 0.04, BROWN), (0.48, 0.085, 7, 0.06, 0.04, BROWNLT))):
            line = [np.array([0.12 * s + s * math.cos(q) * R, y + math.sin(q) * R * 1.12, z]) for q in np.radians(np.linspace(-128, 124, 15))]
            F.tier(f"trouser{b}{r}", line, (0.1 * s, 0, -1), n, L, root, c_, f"leg{b}", **w)
        # the cheek: dark points running back under the gold
        line = [H.at(s * 0.112 * math.sqrt(max(0.05, 1 - (z / 0.15) ** 2)), 0.0, z) for z in np.linspace(0.02, -0.1, 7)]
        F.tier(f"cheekfall{b}", line, H.way(0.25 * s, 1, -0.5), 5, 0.062, 0.02, FACE, "head", ridge=0.16, flick=0.16, wild=0.3)
    F.tier("beard", [H.at(0.1 * math.sin(q), -0.03 - 0.09 * math.cos(q), -0.098 + 0.012 * abs(math.sin(q))) for q in np.radians(np.linspace(-90, 90, 11))], (0, 0.15, -1), 7, 0.026, 0.012, FACE, "head", **w)
    hood(F, H, "mane", ((0.118, -165, 165, 12, 0.09, 0.05, 0.2, 0.9, GOLDDK), (0.098, -146, 146, 12, 0.13, 0.04, 0.34, 0.4, GOLD2), (0.06, -136, 136, 12, 0.145, 0.036, 0.42, 0.2, GOLD), (0.016, -118, 118, 11, 0.14, 0.034, 0.42, 0.08, GOLD2),
                        (-0.032, -96, 96, 10, 0.12, 0.034, 0.4, 0.0, GOLD), (-0.076, -72, 72, 8, 0.095, 0.032, 0.36, 0.0, GOLD2), (-0.112, -40, 40, 5, 0.065, 0.028, 0.26, 0.0, GOLD)), SKULL * 1.02, ridge=0.12, flick=0.2, wild=0.45, sharp=1.0, sway=0.1)


def wings(d):
    w = Wing(d, (0.145, 0.0, 0.7), U * 0.97, sweep=20, lift=0, cup=0.25, stretch=0.74)
    Q = [look([(0, BROWN2), (0.5, c), (0.7, c), (0.76, BRONZEDK), (0.84, BRONZE), (0.95, BRONZELT), (1, "#DDA973")], heart=[(0, BROWN2), (0.7, BROWNLT), (0.78, BRONZE), (1, "#E6B684")]) for c in (BROWN, "#3F3226")]
    S2 = [look([(0, BROWN2), (0.6, c), (1, BROWNLT)]) for c in (BROWN, "#3F3226")]
    # the long fingers of the hand, then the arm's own, shorter and round
    w.row("finger", 8, [(118, 128, -97, 300, 50), (170, 138, -84, 372, 54), (225, 126, -72, 400, 54), (268, 98, -60, 372, 50), (292, 78, -47, 300, 42)], Q, FINGER, step=0.0016, bow=0.07, thick=0.02, tilt=9)
    w.row("second", 9, [(18, 0, -100, 175, 58), (62, 50, -98, 205, 60), (108, 118, -96, 262, 60)], S2, ROUND, off=0.0075, faces=(1, -1), step=0.0018, thick=0.014, bow=0.03)
    T = [look([(0, TAWNYDK), (0.5, TAWNY), (1, "#C98F45")]), look([(0, "#6C4822"), (0.5, "#9C6A30"), (1, TAWNY)])]
    w.row("tawny", 9, [(12, 6, -102, 105, 46), (64, 62, -98, 128, 50), (120, 134, -90, 170, 52)], T, ROUND, off=0.0175, faces=(1, -1), step=0.0016, thick=0.012)
    w.row("dark", 8, [(12, 14, -100, 66, 44), (66, 76, -94, 80, 48), (126, 148, -84, 104, 50)], [S2[1], S2[0]], ROUND, off=0.025, faces=(1, -1), step=0.0016, thick=0.012)
    # the golden cape that falls from the wrist over the fingers' roots
    G = [look([(0, GOLD2), (0.6, GOLD), (1, GOLDLT)], heart=[(0, GOLD), (1, "#FBE08E")]), look([(0, GOLDDK), (0.6, GOLD2), (1, GOLD)])]
    w.row("gold", 8, [(136, 158, -96, 128, 48), (180, 158, -78, 172, 52), (228, 138, -62, 172, 50), (268, 108, -46, 146, 42)], G, LEAF, off=0.033, faces=(1, -1), step=0.0018, thick=0.016, bow=0.05)
    w.row("goldtop", 7, [(112, 162, -84, 64, 44), (168, 170, -64, 88, 48), (232, 146, -44, 94, 42)], G[::-1], LEAF, off=0.043, faces=(1, -1), step=0.0018, thick=0.014, bow=0.04)
    w.row("goldarm", 7, [(14, 20, -88, 34, 38), (60, 84, -76, 36, 38), (108, 156, -66, 44, 40)], G, ROUND, off=0.036, faces=(1, -1), step=0.0018, thick=0.01)
    w.arm("arm", [(-22, -16), (22, 20), (62, 74), (96, 136), (134, 168), (190, 164), (250, 126)], [48, 40, 29, 25, 24, 19, 8], GOLD)
    for i, (a, z, q, L) in enumerate(((104, 160, 58, 56), (128, 172, 38, 66), (164, 172, 18, 66), (204, 158, -2, 62))):
        w.feather(f"tuft{i}", (a, z - 6), q, L, 34, G[i % 2], LEAF, off=0.004 * (i % 2), bow=0.1, thick=0.018)


def tail(d):
    Q = [look([(0, BROWN2), (0.55, c), (0.64, c), (0.7, TAWNY), (0.86, GOLD2), (1, GOLD)]) for c in (BROWN, "#3F3226")]
    for i, (x, dx, dz, L) in enumerate(((-0.05, -0.16, -0.4, 0.29), (-0.03, 0.08, -0.34, 0.315), (-0.01, 0.3, -0.27, 0.33), (0.012, 0.52, -0.19, 0.335), (0.034, 0.76, -0.1, 0.325), (0.05, 1.02, 0.0, 0.29))):
        e = unit(dx, 0.85, dz); o = np.array([x, 0.17, 0.41])
        plume(d, f"tail{i}", "tail", [o, o + e * L * 0.5 + UP * 0.012, o + e * L], 0.045, Q[i % 2], (0.45, -0.55, 0.7), FINGER, 0.022, tilt=6)
    for i, (x, dx, dz, L) in enumerate(((-0.045, -0.1, -0.4, 0.16), (-0.012, 0.18, -0.3, 0.18), (0.02, 0.5, -0.18, 0.18), (0.05, 0.85, -0.05, 0.16))):
        e = unit(dx, 0.85, dz); o = np.array([x, 0.16, 0.435])
        plume(d, f"tailcover{i}", "tail", [o, o + e * L * 0.5 + UP * 0.012, o + e * L], 0.042, look([(0, BROWN2), (1, BROWNLT)]), (0.3, 0.1, 1), ROUND, 0.022)


CUT = [(-1.0, -0.5), (-0.5, -0.1), (0.0, 0.22), (0.5, 0.5), (0.95, 0.66), (1.02, 0.12), (0.86, -0.44), (0.5, -0.82), (0.0, -0.96), (-0.5, -0.9), (-0.86, -0.74)]


def acviltor(src, out):
    k = Kit(src, coat="fur"); d = Dress(k, 0.0)
    trunk(k); H = head(k)
    F = Fur(k, 0.0098, 4, seed=64)
    feathers(F, H)
    wings(d); tail(d)
    leg(d, "shin", "R", (0.13, -0.004, 0.27), (0.136, 0.016, 0.17), (0.142, -0.012, 0.036), [0.046, 0.043, 0.041, 0.044], FOOT, CLAW, L=0.142, r=0.031, claw=0.084, turn=5, scutes=3, scute=SCUTE)
    leg(d, "shin", "L", (-0.13, -0.064, 0.27), (-0.136, -0.05, 0.17), (-0.142, -0.085, 0.036), [0.046, 0.043, 0.041, 0.044], FOOT, CLAW, L=0.142, r=0.031, claw=0.084, turn=-7, scutes=3, scute=SCUTE)
    m.build(k, skin, voxel=0.0108, smooth=4, band=0.01, wband=0.05)
    E = av.eye_places(k, H, (0.066, -0.118, 0.006), (0.56, -0.825, 0.03))
    eye = av.round_eye([(0, "#FFC44C"), (0.5, IRIS), (1, "#C24A16")], INK, INK, at=(-0.2, -0.16), size=0.34, glint=((-0.38, 0.0, 0.15), (0.34, -0.5, 0.09)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (0.038, 0.031), CUT, eye, FACE, INK if s in ("Open", "Fierce") else GOLD, rimwide=1.2, shut=1.0, line=0.18, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    acviltor(*args())
