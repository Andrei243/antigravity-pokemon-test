# Samurott (No. 503) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/samurott.py -- <the export's Samurott.glb> <out.glb>
# From its two pictures: a great sea lion of a samurai. A helmet of three shell bands with two spikes and the long
# barbed horn before them; a dark narrow face, its mouth open, and white whiskers that sweep back past the shoulder;
# a deep chest with a grey plate, forelegs braced wide with banded shell armour, a lower rump, a tail of two broad flukes
# with a shell between them. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, smoothstep, unit, outward, srgb, args, sibling

H = sibling("hydreigon"); Z, L_, U, C, D, g, painted = H.Z, H.L_, H.U, H.C, H.D, H.g, H.painted
BLUE, BLUELT, NAVY, PLATE, SHELL, SHELLDK, WHITE, WHITEDK, CLAW, NOSE, MOUTH, INK = "#2E6AB4", "#4C88CE", "#1E4688", "#9DB4BE", "#E6D094", "#B99C5C", "#F1F3F6", "#C4CDD8", "#33363D", "#E88A66", "#A03A40", "#15171E"
B = U.Board(278, 520, 0.00125, 0.0); Q = B.q; at = B.at
Z.B, Z.Q, Z.at = B, Q, at; H.B, H.Q, H.at = B, Q, at; squash = H.squash


def lock(k, name, L, R, d, bone, colour=WHITE, flat=0.5):
    P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; k.add(name, outward(squash(tube(P, [r * Q for r in R], seg=18, per=7), P, flat)), colour, bone, fuse=False, surface="fur")


def spike(k, name, p, q, r, d, bone, e=None, colour=SHELL):
    a, z = np.array(at(*p, d)), np.array(at(*q, d if e is None else e)); k.add(name, outward(tube([a, a + (z - a) * 0.5, z], [r * Q, r * 0.55 * Q, r * 0.05 * Q], seg=18, per=6)), colour, bone, fuse=False, surface="shell")


def bands(k, name, P, R, n, bone, face):
    """Shell armour on a limb: n overlapping cuffs along P, each flaring at its lower edge, open behind."""
    S = np.array(C.spline(P, per=12)); m = len(S); rr = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(R)), R)
    for i in range(n):
        i0, i1 = int(i / n * (m - 1)), int(min(1, (i + 1.18) / n) * (m - 1)); V, F, seg = [], [], 18; rows = 6
        for side in (0, 1):
            for j in range(rows):
                t = j / (rows - 1); c = S[int(round(i0 + (i1 - i0) * t))]; ax = unit(*(S[min(m - 1, i0 + 3)] - S[max(0, i0 - 3)])); f = unit(*(np.array(face) - ax * (np.array(face) @ ax))); s = np.cross(ax, f); rad = (rr[int(round(i0 + (i1 - i0) * t))] + (0.004 + 0.009 * t)) - 0.009 * side
                V += [c + (f * math.cos(a) + s * math.sin(a)) * rad for a in np.linspace(-1.75, 1.75, seg)]
        N_ = rows * seg; q = lambda a, j, u: a * N_ + j * seg + u
        for j in range(rows - 1):
            for u in range(seg - 1):
                F += [[q(0, j, u), q(0, j, u + 1), q(0, j + 1, u + 1), q(0, j + 1, u)], [q(1, j, u + 1), q(1, j, u), q(1, j + 1, u), q(1, j + 1, u + 1)]]
            F += [[q(0, j, 0), q(0, j + 1, 0), q(1, j + 1, 0), q(1, j, 0)], [q(0, j + 1, seg - 1), q(0, j, seg - 1), q(1, j, seg - 1), q(1, j + 1, seg - 1)]]
        for u in range(seg - 1):
            F += [[q(0, 0, u + 1), q(0, 0, u), q(1, 0, u), q(1, 0, u + 1)], [q(0, rows - 1, u), q(0, rows - 1, u + 1), q(1, rows - 1, u + 1), q(1, rows - 1, u)]]
        k.add(f"{name}{i}", outward((np.array(V), F)), SHELL if i % 2 == 0 else "#DCC484", bone, fuse=False, surface="shell")


def samurott(src, out):
    k = Kit(src, coat="skin"); b = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone)
    A("chest", tube([at(228, 224, 0.02), at(238, 292, 0.03), at(250, 344, 0.03)], [58 * Q, 80 * Q, 68 * Q], seg=36, per=8)); A("trunk", tube([at(246, 310, 0.02), at(318, 312, -0.03), at(376, 306, -0.09)], [72 * Q, 70 * Q, 62 * Q], seg=34, per=8)); A("neck", tube([at(224, 230, 0.02), at(206, 194, 0.03), at(192, 170, 0.04)], [50 * Q, 40 * Q, 38 * Q], seg=26, per=8))
    # the forelegs braced wide, the hind leg out behind, the claws
    LEGS = (("legR", [(300, 306), (326, 366), (354, 430), (382, 478)], (0.085, 0.13, 0.15, 0.165), [54, 40, 28, 24]), ("legL", [(196, 316), (158, 364), (118, 404), (86, 432)], (0.02, 0.035, 0.05, 0.06), [50, 34, 22, 18]), ("hindR", [(388, 304), (430, 352), (454, 396), (474, 422)], (-0.05, -0.02, 0.0, 0.01), [58, 38, 25, 20]))
    for n, L, d, R in LEGS:
        P = [at(x, y, e) for (x, y), e in zip(L, d)]; A(n, tube(P, [r * Q for r in R], seg=26, per=8), n); e = np.array(P[-1]); v = unit(*(e - np.array(P[-2])))
        A(n + "paw", ell(e + v * 0.004, (R[-1] * 1.25 * Q, R[-1] * 1.25 * Q, R[-1] * 0.92 * Q)), n)
        for i, a in enumerate((-0.75, 0.0, 0.75)):
            f = unit(*(B.N * math.cos(a * 1.1) * (0.9 if n != "legL" else 0.5) + np.array([v[0], v[1], 0]) * (1.0 if n == "legL" else 0.45) + B.E * math.sin(a * 1.1))); c = e + f * R[-1] * 1.0 * Q - (0, 0, 7 * Q); k.add(f"claw{n}{i}", outward(tube([c, c + f * 0.016 - (0, 0, 0.004), c + f * 0.034 - (0, 0, 0.013)], [9.5 * Q, 7.5 * Q, 1.5 * Q], seg=14, per=5)), CLAW, n, fuse=False, surface="shell")
    A("hindL", tube([at(330, 330, -0.17), at(326, 380, -0.19), at(322, 420, -0.19)], [46 * Q, 30 * Q, 22 * Q], seg=22, per=8), "hindL")
    e = np.array(at(322, 424, -0.19))
    for i, a in enumerate((-0.6, 0.1, 0.8)):
        f = unit(*(B.E * math.sin(a) - B.N * math.cos(a) * 0.2 - B.E * 0.4 + B.N * 0.5)); c = e + f * 20 * Q - (0, 0, 9 * Q); k.add(f"clawhL{i}", outward(tube([c, c + f * 0.016 - (0, 0, 0.003), c + f * 0.03 - (0, 0, 0.008)], [8.5 * Q, 6.5 * Q, 1.5 * Q], seg=14, per=5)), CLAW, "hindL", fuse=False, surface="shell")
    # the head: a dark narrow face with an open mouth
    A("skull", ell(at(196, 156, 0.05), (44 * Q, 42 * Q, 38 * Q), sub=5), "head"); A("muzzle", tube([at(184, 164, 0.065), at(156, 172, 0.082), at(136, 176, 0.09)], [28 * Q, 18 * Q, 9 * Q], seg=24, per=8), "head"); A("jaw", tube([at(196, 186, 0.055), at(182, 208, 0.07), at(166, 216, 0.078)], [22 * Q, 15 * Q, 7 * Q], seg=20, per=6), "head")
    b.add("maw", ell(at(164, 200, 0.09), (17 * Q, 14 * Q, 23 * Q), rot=(0, 26, 0)), MOUTH, "head", carve=True); k.add("nose", ell(at(134, 176, 0.092), (8.5 * Q, 8.5 * Q, 8 * Q), sub=3), NOSE, "head", fuse=False, surface="skin")
    for i, (x, y, s) in enumerate(((158, 188, 1), (172, 212, -1))):
        p = np.array(at(x, y, 0.1)); k.add(f"tooth{i}", outward(tube([p + (0, 0, 0.003 * s), p - (0, 0, 7 * Q * s), p - (0, 0, 13 * Q * s)], [4.5 * Q, 3.2 * Q, 0.4 * Q], seg=12)), WHITE, "head", fuse=False, surface="shell")
    # the helmet: three bands of shell stepping back over the neck, two spikes, the horn with its barb
    for i, (x, y, d, rx, rz, ry, t) in enumerate(((258, 152, 0.01, 42, 60, 58, 24), (222, 134, 0.03, 48, 58, 60, 12), (184, 122, 0.05, 56, 44, 52, 0))):
        V, F = ell(at(x, y, d), (rx * Q, ry * Q, rz * Q), rot=(0, t, 0), sub=5); X0 = B.back(V)[0]; low = (150, 178, 206)[2 - i]; dn = np.clip(X0[:, 1] - low, 0, None); V = V + np.outer(dn * 0.8 * Q, (0, 0, 1.0)); k.add(f"helm{i}", (V, F), ("#D3BA78", "#DDC686", SHELL)[i], "head", fuse=False, surface="shell")
    spike(k, "spike0", (238, 92), (236, 20), 17, 0.03, "head"); spike(k, "spike1", (272, 104), (276, 24), 16, 0.012, "head"); spike(k, "horn", (172, 108), (36, 58), 19, 0.07, "head", 0.1); spike(k, "barbU", (122, 92), (134, 44), 10, 0.084, "head"); spike(k, "barbD", (112, 88), (104, 116), 9, 0.088, "head")
    # the whiskers: on the near side two great sweeps, on the far a crescent before the nose, a beard under the jaw
    lock(k, "wA", [(166, 178), (206, 182), (250, 160), (274, 108)], [6, 19, 17, 0.8], [0.11, 0.115, 0.105, 0.09], "head"); lock(k, "wB", [(182, 192), (246, 210), (330, 196), (414, 118)], [9, 25, 23, 0.8], [0.105, 0.112, 0.09, 0.04], "head"); lock(k, "wC", [(206, 206), (264, 226), (326, 216), (356, 206)], [9, 18, 13, 0.8], [0.1, 0.11, 0.09, 0.07], "head", WHITEDK)
    lock(k, "wL", [(142, 186), (122, 176), (110, 150), (116, 118)], [5, 13, 13, 0.8], [0.075, 0.07, 0.065, 0.06], "head"); lock(k, "wL2", [(150, 176), (128, 160), (124, 136)], [5, 8, 0.8], [0.06, 0.045, 0.04], "head", WHITEDK)
    for i, (p, q, r) in enumerate((((198, 214), (188, 252), 12), ((214, 214), (212, 262), 13), ((186, 208), (180, 232), 9))):
        lock(k, f"beard{i}", [p, ((p[0] + q[0]) / 2 - 2, (p[1] + q[1]) / 2), q], [r, r * 0.8, 0.8], 0.085, "head")
    # far side's own sweeps, so the face is whole from behind
    lock(k, "fA", [(170, 180), (214, 188), (262, 176), (306, 150)], [6, 18, 15, 0.8], [-0.005, -0.03, -0.055, -0.07], "head"); lock(k, "fB", [(188, 198), (240, 212), (306, 206), (366, 176)], [8, 21, 18, 0.8], [-0.01, -0.045, -0.075, -0.1], "head")
    # the armour of the limbs
    f = unit(*(B.N * 0.9 - B.E * 0.1 + np.array([0, 0, 0.3]))); bands(k, "cuffR", [at(334, 380, 0.14), at(350, 420, 0.152), at(368, 454, 0.158)], [38 * Q, 30 * Q, 25 * Q], 3, "legR", f); spike(k, "cuffspR", (336, 396), (334, 296), 17, 0.185, "legR", 0.165)
    bands(k, "cuffL", [at(164, 356, 0.034), at(136, 386, 0.044), at(104, 416, 0.055)], [35 * Q, 28 * Q, 21 * Q], 4, "legL", unit(*(B.N * 0.35 - B.E * 0.7 + np.array([0, 0, 0.8])))); bands(k, "cuffH", [at(428, 346, -0.02), at(446, 378, -0.006), at(462, 404, 0.004)], [38 * Q, 31 * Q, 25 * Q], 3, "hindR", f)
    # the tail: a stem and two broad flukes with a shell between
    A("stem", tube([at(386, 276, -0.1), at(400, 240, -0.13), at(398, 216, -0.14)], [40 * Q, 26 * Q, 22 * Q], seg=22, per=8), "tail"); lock(k, "flukeA", [(394, 240), (370, 196), (358, 168), (386, 158)], [20, 26, 17, 3], -0.14, "tail", BLUE, 0.42); lock(k, "flukeB", [(396, 240), (440, 222), (482, 200), (506, 178)], [20, 27, 20, 2.5], -0.135, "tail", BLUE, 0.42); lock(k, "flukeC", [(400, 226), (428, 196), (470, 180), (498, 178)], [14, 18, 13, 1], -0.128, "tail", "#8FA5AE", 0.4); spike(k, "tailshell", (404, 226), (428, 156), 14, -0.12, "tail")
    X = lambda P: B.back(P)[0]; b.paint(painted(B, [(196, 268), (212, 292), (240, 276), (276, 300), (286, 288), (292, 338), (276, 384), (224, 386), (198, 352), (192, 306)], ease=False), PLATE, on=["chest", "trunk"]); b.paint(lambda P: 0.55 * smoothstep(0.0, -0.14, P @ B.N), NAVY); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 1] - 262) / 24) ** 2) * (X(P)[:, 0] > 270), BLUELT, on=["trunk", "leg", "hind"]); b.paint(lambda P: np.ones(len(P)) * 0.7, NAVY, on=["muzzle", "jaw"])
    tree = b.skin(0.0068, 4); Z.seams(k, tree, [[(240, 284), (238, 312), (242, 336)], [(216, 356), (240, 362), (266, 354)]], 0, "body", 0.0016)
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.035)
    for t in ("legR", "legL", "hindR", "hindL"):
        C.share(ob, t, "body", 0.85)
    C.share(ob, "head", "body", 0.7); EYE = [(-1.0, -0.6), (-0.3, -0.05), (0.4, 0.35), (1.0, 0.8), (0.95, 0.0), (0.45, -0.65), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F2F1F2"), (len(u), 1)); q = np.hypot((u - 0.08) / 0.52, (v + 0.14) / 0.72); c[q < 1] = srgb("#D8584A"); c[q < 0.44] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(174, 158, 0.055), B.N * s - B.E * 0.4 + np.array([0, 0, 0.05])) for s in (1, -1)], (0.024, 0.0155), EYE, look, NAVY, rimwide=1.2, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    samurott(*args())
