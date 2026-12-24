# Eternatus (No. 890) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/eternatus.py -- <the export's Eternatus.glb> <out.glb>
# From its two pictures: a dragon of navy bone with a red light inside. A great wedge of a skull under slabs of armour,
# red between them, white slits of eyes, horns banded with red swept back from it; a neck and a tail that are a glowing
# cord run through open ribs, each with its spine; two arches of jointed blades for wings; hands that are frames with
# long needles for claws; and under the breast the open case of the core. Laid out in the picture's pixels (512) on
# latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted
NAVY, NAVYLT, NAVYDK, RED, REDLT, REDDK, PINK, HOT, INK = "#232C74", "#3A469C", "#171C50", "#E8364C", "#F47066", "#A81E3C", "#F48CC4", "#FFE4F0", "#14142A"
B = L_.Short(255, 458, 0.0017, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])
SPINE = [(78, 262), (104, 246), (132, 244), (160, 250), (186, 266), (210, 288), (234, 312), (262, 332), (290, 341), (316, 337), (342, 325), (368, 319), (398, 318)]


def blade(b, name, p, q, w, h, side, bone, colour=NAVY, mid=0.35, blunt=0.0):
    """A slab of bone from p to q, widest at mid: w across side, h the other way; blunt leaves its far end cut off."""
    p, q = np.array(p, float), np.array(q, float); d = unit(*(q - p)); s = np.array(side, float); s = unit(*(s - d * (s @ d))); f = np.cross(d, s); m = p + (q - p) * mid; P = [p + s * w * 0.45, p - s * w * 0.45, p + f * h * 0.45, p - f * h * 0.45, m + s * w, m - s * w, m + f * h, m - f * h]; P += [q] if not blunt else [q + s * w * blunt, q - s * w * blunt, q + f * h * blunt, q - f * h * blunt]
    b.add(name, hull(P, merge=1), colour, bone, fuse=False, surface="shell")


def eternatus(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone)
    bone = lambda t: "head" if t < 0.13 else "body" if t < 0.66 else "tail"
    # the cord of light through all of it
    S = np.array(C.spline([(*p, 0) for p in SPINE], per=16))[:, :2]; T = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; T = T / T[-1]; PT = lambda t: np.array([np.interp(t, T, S[:, 0]), np.interp(t, T, S[:, 1])])
    rad = lambda t: 7.5 if t < 0.6 else 7.5 - 5.0 * (t - 0.6) / 0.4
    for i, (a, e) in enumerate(((0, 0.14), (0.12, 0.67), (0.65, 1.0))):
        ts = np.linspace(a, e, 14); A(f"cord{i}", tube([at(*PT(t)) for t in ts], [rad(t) * Q for t in ts], seg=18, per=3), ("head", "body", "tail")[i])
    # the ribs: a collar of bone at each joint, open below, and a spine that leans back
    n = 25
    for i in range(n):
        t = 0.1 + 0.83 * i / (n - 1); p = PT(t); d = PT(min(1, t + 0.01)) - PT(t - 0.01); d = unit(d[0], d[1], 0)[:2]; up = np.array((d[1], -d[0])); up = -up if up[1] > 0 else up; z = 1.0 if t < 0.55 else max(0.22, 1.0 - 1.75 * (t - 0.55)); bn = bone(t); P = lambda o, a, dd=0.0: np.array(at(*(p + up * o * z + d * a * z), dd * z))
        b.add(f"collar{i}", hull([P(o, a, s * w) for s in (1, -1) for o, a, w in ((13, -5, 0.004), (13, 6, 0.004), (2, -5, 0.0215), (2, 5, 0.0215), (-5, -3, 0.017), (-5, 4, 0.017), (8, 5, 0.018))], merge=1), NAVY if i % 2 else NAVYLT, bn, fuse=False, surface="shell")
        blade(b, f"spine{i}", P(10, -1), P(34, 13), 7 * Q * z, 5 * Q * z, at(*(p + d)) - at(*p), bn, NAVY)
        if t < 0.72:
            for s in (1, -1):
                blade(b, f"rib{i}{s}", P(-1, 0, s * 0.017), P(-20, 5, s * 0.026), 5.5 * Q * z, 4 * Q * z, at(*(p + d)) - at(*p), bn, NAVYDK if i % 2 else NAVY); blade(b, f"ribb{i}{s}", P(-18, 4, s * 0.026), P(-32, -4, s * 0.012), 4.5 * Q * z, 3.4 * Q * z, at(*(p + d)) - at(*p), bn, NAVY)
    # the skull: a red wedge with slabs of armour over it, the same on both sides
    A("skull", tube([at(24, 268, 0), at(46, 252, 0), at(78, 232, 0), at(108, 218, 0)], [5 * Q, 18 * Q, 27 * Q, 23 * Q], seg=28, per=9), "head"); A("brow", tube([at(40, 254, 0), at(72, 214, 0), at(98, 190, 0)], [8 * Q, 18 * Q, 15 * Q], seg=24, per=8), "head"); A("jaw", tube([at(50, 268, 0), at(72, 276, 0), at(98, 262, 0)], [4 * Q, 7 * Q, 9 * Q], seg=18, per=7), "head", NAVY)
    H = lambda n, P, c=NAVY: b.add(n, hull([np.array(at(*p)) for p in P], merge=1), c, "head", fuse=False, surface="shell")
    for i, (r, tip, w) in enumerate((((26, 268), (22, 236), 10), ((32, 254), (37, 210), 12), ((46, 236), (52, 184), 14), ((60, 212), (74, 156), 15))):   # the crest down the middle
        blade(b, f"crest{i}", at(*r, 0), at(*tip, 0), w * Q, 0.75 * w * Q, E, "head", (NAVY, NAVYLT)[i % 2], mid=0.4)
    for s in (1, -1):
        for i, (r, tip, w, h, d0, d1) in enumerate((((30, 262), (66, 196), 10, 6, 0.018, 0.034), ((60, 226), (106, 178), 13, 7, 0.036, 0.052), ((74, 232), (120, 176), 12, 6, 0.045, 0.066), ((38, 270), (92, 250), 7, 6, 0.027, 0.048))):
            blade(b, f"plate{i}{s}", at(*r, s * d0), at(*tip, s * d1), w * Q, h * Q, UP, "head", (NAVY, NAVYLT, NAVY, NAVYDK)[i], mid=0.45)
        for i, (r, tip, w, h, d0, d1) in enumerate((((84, 216), (112, 150), 11, 5, 0.03, 0.045), ((94, 222), (150, 168), 13, 5, 0.04, 0.06), ((96, 234), (186, 192), 14, 5, 0.045, 0.075))):   # the red flames between
            blade(b, f"flame{i}{s}", at(*r, s * d0), at(*tip, s * d1), w * Q, h * Q, UP, "head", (RED, REDLT, RED)[i], mid=0.4)
        for j, (HN, r0) in enumerate((([(80, 190, 0.03), (96, 150, 0.04), (116, 122, 0.046), (150, 103, 0.05)], 9), ([(98, 206, 0.042), (128, 172, 0.06), (162, 138, 0.072), (208, 106, 0.078)], 9), ([(96, 244, 0.048), (150, 220, 0.07), (210, 184, 0.086), (274, 149, 0.092)], 12))):   # the horns, banded
            HP = np.array(C.spline([at(x, y, s * d) for x, y, d in HN], per=12)); m = len(HP) - 1; rr = lambda f: r0 * Q * (1 - 0.93 * f ** 1.3); b.add(f"horn{j}{s}", outward(tube([HP[int(m * f)] for f in np.linspace(0, 1, 8)], [rr(f) for f in np.linspace(0, 1, 8)], seg=8, per=3)), NAVY, "head", fuse=False, surface="shell")
            for q, f in enumerate((0.52, 0.66, 0.79)):
                i0 = int(m * f); b.add(f"band{j}{q}{s}", ring_band(HP[i0], unit(*(HP[i0 + 1] - HP[i0 - 1])), rr(f) + 0.0012, 5 * Q, 0.003), RED, "head", fuse=False, surface="shell")
        for i, (x, y) in enumerate(((56, 262), (68, 262), (80, 260), (62, 281), (76, 282))):
            blade(b, f"tooth{i}{s}", at(x, y, s * 0.013), at(x - 2, y + (9 if i < 3 else -9), s * 0.014), 4 * Q, 3 * Q, E, "head", NAVYDK)
    # the arches of blades: the far one short over the head, the near one long
    W1 = [(212, 292, -0.02), (182, 236, -0.05), (176, 176, -0.07), (194, 136, -0.08), (224, 104, -0.085), (250, 112, -0.085), (268, 120, -0.085), (282, 138, -0.085), (292, 166, -0.085)]; W2 = [(246, 298, 0.02), (300, 292, 0.045), (338, 252, 0.06), (386, 164, 0.07), (430, 104, 0.07), (470, 84, 0.07), (497, 72, 0.07), (490, 104, 0.07), (484, 124, 0.07), (474, 150, 0.07)]
    for n_, L, WD in (("w1", W1, (8, 13, 15, 14, 12, 10, 9, 8)), ("w2", W2, (8, 10, 20, 24, 19, 14, 9, 8, 7))):
        for i in range(len(L) - 1):
            p, q = np.array(at(*L[i])), np.array(at(*L[i + 1])); d = unit(*(q - p)); s = unit(*np.cross(d, N)); o = s * (3 * Q if i % 2 else -3 * Q); blade(b, f"{n_}{i}", p - d * 5 * Q + o, q + d * 7 * Q - o, WD[i] * Q, 0.62 * WD[i] * Q, s, "body", (NAVY, NAVYLT)[i % 2], mid=0.42, blunt=0.0 if i == len(L) - 2 else 0.3)
    for i, (r, tip) in enumerate((((296, 294), (314, 314)), ((310, 284), (334, 292)), ((322, 274), (340, 272)), ((200, 122), (190, 104)), ((226, 104), (224, 92)), ((180, 160), (164, 172)))):
        blade(b, f"barb{i}", at(*r, 0.05 if i < 3 else -0.082), at(*tip, 0.05 if i < 3 else -0.082), 8 * Q, 6 * Q, E, "body")
    # the hands: a strut, a bar, three needles
    for t, bn, ARM, BAR, ND, d in (("L", "armL", [(206, 298), (166, 296), (130, 304)], [(108, 304), (96, 350)], [((140, 306), (30, 306)), ((136, 326), (18, 339)), ((136, 344), (30, 366))], -0.045), ("R", "armR", [(236, 314), (262, 332), (272, 344)], [(262, 344), (268, 388)], [((276, 336), (170, 369)), ((288, 352), (180, 419)), ((298, 372), (202, 450))], 0.075)):
        for i, (p, q) in enumerate(zip(ARM, ARM[1:])):
            blade(b, f"arm{t}{i}", at(*p, d * (0.3 + 0.35 * i)), at(*q, d * (0.65 + 0.35 * i)), 7 * Q, 6 * Q, UP, bn, NAVYLT if i else NAVY, blunt=0.4)
        blade(b, "bar" + t, at(*BAR[0], d), at(*BAR[1], d), 5.5 * Q, 5 * Q, E, bn, NAVYLT, blunt=0.4)
        for i, (p, q) in enumerate(ND):
            blade(b, f"needle{t}{i}", at(*p, d), at(*q, d + 0.02 * (i - 1)), 6 * Q, 5.5 * Q, UP, bn, NAVY, mid=0.3)
    for t, d in (("L", -0.03), ("R", 0.03)):                       # the small hind legs under the tail
        blade(b, "thigh" + t, at(292, 340, d * 0.4), at(314, 364, d), 7 * Q, 6 * Q, E, "leg" + t, NAVY, blunt=0.4); blade(b, "shin" + t, at(312, 364, d), at(334, 346, d), 5 * Q, 4.5 * Q, UP, "leg" + t, NAVYLT, blunt=0.4)
        for i, tip in enumerate(((330, 376), (342, 370), (352, 342))):
            blade(b, f"hind{t}{i}", at(334, 346, d), at(*tip, d * 1.2), 4.5 * Q, 4 * Q, E, "leg" + t, NAVY)
    # the core: an open case of six sides, ring within ring down to the light
    O = np.array([(162, 322), (206, 306), (250, 322), (292, 356), (264, 382), (204, 372)], float); c = O.mean(0); PR = lambda f, d: [np.array(at(*(c + (p - c) * f), d)) for p in O]
    for i, (f, dd, cc) in enumerate(((1.0, 0.026, NAVY), (0.93, 0.031, RED), (0.78, 0.0345, PINK), (0.64, 0.038, RED), (0.5, 0.0415, PINK), (0.36, 0.045, HOT))):
        k.add(f"core{i}", hull(PR(f, dd - 0.006) + PR(f, -dd + 0.006) + PR(f * 0.95, dd) + PR(f * 0.95, -dd), merge=1), cc, "body", fuse=False, surface="shell", **({"glow": cc} if i in (4, 5) else {}))
    for i, (r, tip) in enumerate((((200, 340), (226, 330)), ((214, 352), (238, 340)), ((224, 336), (244, 352)))):
        for s in (1, -1):
            blade(b, f"spark{i}{s}", at(*r, s * 0.045), at(*tip, s * 0.054), 7 * Q, 5 * Q, UP, "body", (PINK, HOT, PINK)[i])
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.7 * np.exp(-((X(P)[:, 1] - 238 + 0.62 * (X(P)[:, 0] - 74)) / 9) ** 2), REDLT, on=["skull"]); b.paint(lambda P: smoothstep(262, 270, X(P)[:, 1]) * (X(P)[:, 0] > 44) * 0.8, NAVYDK, on=["skull"])
    ob = b.build(voxel=0.0052, smooth=3, band=0.004, wband=0.03); C.share(ob, "tail", "body", 0.6); C.share(ob, "head", "body", 0.5)
    EYE = [(-1.0, -0.6), (-0.3, 0.15), (0.5, 0.75), (1.0, 1.0), (0.75, 0.1), (0.2, -0.55), (-0.5, -0.9)]
    look = lambda u, v: np.tile(srgb("#FFF6F8"), (len(u), 1))
    L_.eyes(b, k, B, [(at(72, 238, 0), N * s - E * 0.12 + UP * 0.1) for s in (1, -1)], (0.027, 0.0165), EYE, look, RED, rimwide=1.1, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    eternatus(*args())
