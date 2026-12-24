# Slaking (No. 289) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/slaking.py -- <the export's Slaking.glb> <out.glb>
# From its two pictures: the laziest beast there is, lying on its side with its head in its hand. A great pale belly, one arm
# propped on its elbow, the other thrown over with the hand on its hip, both legs drawn up; ragged brown cuffs at wrists
# and ankles; and a big sloping head in a white mane that spills over the breast, a brow in folds hung over two bored eyes, a
# pink snout and two small tusks.
# Laid out in the 3D picture's pixels and stood nearly along the x axis, where a long body fills its cell (charizard.py's Turn).
# For others: skirt (a ragged cuff of fur in one piece).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, boxy, inside, smoothstep, unit, srgb, spline, outward, args, sibling

cz = sibling("charizard"); nk = cz.nk; ramp = nk.ramp
BROWN, BROWNLT, BROWNDK, CREAM, CREAMLT, CREAMDK = "#855F43", "#9C7455", "#5F4230", "#E0C99F", "#EEDCB8", "#BFA478"
WHITE, SHADE, PINK, PINKDK, FOLD, INK, LIPS = "#DCE0E4", "#B4BAC4", "#EE95A6", "#CC6C80", "#7D6A52", "#17130F", "#D8707A"
Q, X0, Y0 = 0.0021, 268.0, 497.0


class Sloth(cz.Turn):
    hide = BROWN; about = 9.0


def p(X, Y, d=0.0):
    """A place by the picture's pixels and how near the viewer it is."""
    return ((X - X0) * Q, -d, (Y0 - Y) * Q)


def skirt(b, name, bone, c, d, r, long, n=11, colour=BROWN, dark=BROWNDK, flare=1.28, seed=0):
    """A ragged cuff: a ring of fur round a limb at c, its hem torn into n points along d."""
    c, d = np.array(c, float), unit(*d); x = unit(*np.cross((0.2, 1, 0.1), d)); y = np.cross(d, x); m = 2 * n; w = np.linspace(0, 2 * math.pi, m, endpoint=False); R = np.random.RandomState(seed); j = R.uniform(0.75, 1.15, n)
    H = np.array([long * j[i // 2] if i % 2 == 0 else long * 0.28 for i in range(m)]); S = [(np.full(m, r * 0.8), np.full(m, -long * 0.5)), (np.full(m, r * 1.04), np.full(m, -long * 0.35)), (np.full(m, r * 1.14), np.full(m, long * 0.05)), (np.where(np.arange(m) % 2 == 0, r * flare, r * 1.12), H), (np.full(m, r * 0.9), np.full(m, long * 0.05))]
    V = np.concatenate([c + d * h[:, None] + (np.cos(w)[:, None] * x + np.sin(w)[:, None] * y) * q[:, None] for q, h in S]); k = len(S); F = [[i * m + a, i * m + (a + 1) % m, ((i + 1) % k) * m + (a + 1) % m, ((i + 1) % k) * m + a] for i in range(k) for a in range(m)]
    C = np.concatenate([np.tile(srgb(q), (m, 1)) for q in (colour, colour, colour, dark, dark)]); b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="fur")


def add_body(b):
    A = lambda n, P, r, bone="body", c=BROWN, seg=26: b.add(n, tube([p(*q) for q in P], [x * Q for x in r], seg=seg, per=8), c, bone)
    A("trunk", [(176, 412, -0.01), (222, 402, 0.0), (276, 392, 0.0), (318, 372, -0.01)], [66, 86, 84, 66], seg=36); b.add("belly", ell(p(232, 405, 0.035), (100 * Q, 82 * Q, 86 * Q)), BROWN, "body")
    # the arm thrown over, its elbow high, and the one it leans on
    A("overL", [(286, 300, 0.0), (250, 250, 0.02), (205, 232, 0.055), (166, 262, 0.095), (150, 302, 0.125)], [44, 40, 35, 36, 33], "legL"); A("propR", [(330, 410, 0.02), (385, 448, 0.045), (432, 462, 0.06)], [46, 40, 33], "legR"); A("foreR", [(434, 462, 0.06), (420, 425, 0.05), (402, 388, 0.04)], [33, 33, 27], "legR")
    A("handR", [(402, 388, 0.04), (415, 360, 0.04), (420, 334, 0.03)], [21, 20, 13], "legR", CREAM)
    b.add("handL", ell(p(148, 336, 0.15), (43 * Q, 26 * Q, 30 * Q), rot=(0, 8, 0)), CREAM, "legL")
    for i in range(4):
        x = 114 + 20 * i; A(f"finger{i}", [(x, 324, 0.17), (x - 1, 350, 0.18), (x + 13, 374, 0.165)], [12.5, 12, 9.5], "legL", CREAM, seg=16)
    A("thumb", [(180, 322, 0.165), (191, 344, 0.175), (187, 366, 0.17)], [12, 11, 9.5], "legL", CREAM, seg=16)
    # the legs: the near one along the ground, the other with its knee up behind
    A("legnear", [(196, 440, 0.03), (138, 440, 0.07), (88, 436, 0.085)], [47, 38, 29], "hindL"); A("legfar", [(176, 372, -0.07), (108, 338, -0.045), (100, 378, -0.03), (92, 398, -0.025)], [50, 42, 34, 27], "hindR")
    b.add("solenear", ell(p(60, 444, 0.09), (21 * Q, 25 * Q, 26 * Q)), CREAM, "hindL"); b.add("toenear", ell(p(57, 414, 0.095), (17 * Q, 19 * Q, 14 * Q)), CREAM, "hindL"); b.add("solefar", ell(p(68, 392, -0.02), (15 * Q, 20 * Q, 17 * Q)), CREAM, "hindR")


def add_cuffs(b):
    skirt(b, "cuffL", "legL", p(152, 296, 0.118), (-0.05, -0.12, -1), 34 * Q, 0.05, n=11, seed=1); skirt(b, "cuffR", "legR", p(404, 394, 0.041), (-0.12, 0.05, 1), 28 * Q, 0.045, n=10, seed=2)
    skirt(b, "cuffnear", "hindL", p(92, 436, 0.085), (-1, -0.05, -0.05), 30 * Q, 0.045, n=11, seed=3); skirt(b, "cufffar", "hindR", p(94, 392, -0.026), (-0.75, 0, -0.5), 28 * Q, 0.045, n=10, seed=4)


HAT = np.array(p(336, 316, 0.135)); HC = HAT * (0, 1, 1)                                   # the head is shaped about x = 0, so that its pairs mirror, and moved over
MANE = [(300, 246), (290, 262), (277, 254), (274, 270), (257, 262), (257, 281), (237, 280), (244, 297), (221, 299), (235, 314), (211, 328), (232, 334), (213, 346), (229, 353), (221, 367), (239, 383), (228, 409), (251, 404), (249, 428), (267, 424), (270, 445), (279, 437), (279, 459), (291, 446), (303, 463), (309, 448), (322, 466), (329, 448), (343, 456), (342, 440), (356, 447), (352, 431), (364, 436), (372, 408), (400, 380), (412, 330), (404, 270), (360, 240)]


def add_mane(b):
    """The white mane over the breast: one thick pad with a torn edge, hollowed to lie on the body behind the head."""
    def at(u, v, l):
        u, v, l = (np.ravel(a) for a in np.broadcast_arrays(u, v, l)); d = 0.165 + 0.02 * np.clip((v - 330) / 120, 0, 1) - 0.0000085 * ((u - 300) ** 2) * 0.45 - 0.05 * np.clip((v - 400) / 70, 0, 1) ** 2; return np.stack([(u - X0) * Q, -(d + l), (Y0 - v) * Q], 1)
    tone = lambda P: ramp(np.clip(np.hypot(P[:, 0] - 330, P[:, 1] - 320) / 150, 0, 1), [(0, SHADE), (0.5, SHADE), (0.75, WHITE), (1, WHITE)]); (V, F), C = nk.fr.cushion(at, MANE, tone, thick=0.03, edge=0.004, round_=26.0, step=9.0); b.add("mane", outward((V, F)), None, "body", tint=C, fuse=False, surface="fur")


def add_head(b):
    A = lambda n, s, c=CREAM, **kw: b.add(n, s, c, "head", **kw)
    b.look(HC, yaw=-16, pitch=10, roll=30, size=1.06, move=(HAT[0], -0.055, 0))
    A("skull", ell(HC + (0, 0.02, 0.0), (0.14, 0.125, 0.128))); A("dome", ell(HC + (0, -0.02, 0.066), (0.13, 0.118, 0.078))); A("lidfold", ell(HC + (0.062, -0.076, 0.035), (0.068, 0.062, 0.038), rot=(0, 14, 0)), mirror=True)
    A("muzzle", ell(HC + (0, -0.07, -0.062), (0.112, 0.085, 0.062))); A("jowl", ell(HC + (0.07, -0.03, -0.062), (0.066, 0.08, 0.056)), mirror=True)
    V, F = ell(HC + (0, 0.055, 0.02), (0.154, 0.128, 0.15), sub=5); t = (V[:, 2] - HC[2]) / 0.17; b.add("hood", (V, F), None, "head", tint=ramp(t, [(-1, SHADE), (0.1, WHITE), (1, "#E6E9EC")]), fuse=False, surface="fur")
    for i, (o, d) in enumerate((((0.02, 0.03, 0.155), (-0.5, 0.05, 1)), ((0.045, 0.04, 0.15), (0.75, 0.05, 0.8)))):
        o, d = HC + o, unit(*d); V, F = outward(blade([o - d * 0.01, o + d * 0.045, o + d * 0.08, o + d * 0.115], [0.008, 0.026, 0.02, 0.002], (0, 1, 0), 0.7)); b.add(f"knot{i}", (V, F), WHITE, "head", fuse=False, surface="fur")
    for s in (1, -1):
        V, F = ell(HC + (0.025 * s, -0.153, -0.026), (0.041, 0.024, 0.034), rot=(0, -12 * s, 0)); b.add(f"snout{s}", (V, F), None, "head", tint=ramp((V[:, 2] - HC[2] + 0.026) / 0.034, [(-1, PINKDK), (0.1, PINK), (1, "#F6AEBB")]), fuse=False, surface="skin"); b.add(f"nostril{s}", ell(HC + (0.024 * s, -0.1765, -0.026), (0.0075, 0.005, 0.0135), rot=(0, 16 * s, 0), sub=3), INK, "head", fuse=False)
    b.paint(lambda P: inside(np.hypot((np.abs(P[:, 0] - HC[0]) - 0.062) / 0.05, (P[:, 2] - HC[2] + 0.012) / 0.036) - 1, 0.1) * (P[:, 1] < HC[1] - 0.03), BROWN, on=["skull", "muzzle", "jowl"])
    b.ahead()


def draw(b, tree, name, P, colour, r):
    L = [nk.hit(tree, (HC[0] + x, HC[1] - 0.5, HC[2] + z), (0, 1, 0))[0] for x, z in np.array(spline([(x, 0, z) for x, z in P], per=10))[:, [0, 2]]]; L = [q for q in L if q is not None]; m = len(L); b.add(name, outward(tube(L, [r * min(1, 0.3 + 4 * min(i, m - 1 - i) / m) for i in range(m)], seg=8, per=1)), colour, "head", fuse=False)


def add_marks(b, tree):
    draw(b, tree, "fold0", [(0.0, 0.012), (-0.002, 0.06), (0.006, 0.115)], FOLD, 0.0034)
    for s in (1, -1):
        draw(b, tree, f"fold{s}", [(0.006 * s, 0.014), (0.05 * s, 0.05), (0.095 * s, 0.055), (0.118 * s, 0.03)], FOLD, 0.0034)
    draw(b, tree, "mouth", [(-0.098, -0.052), (-0.06, -0.078), (0.0, -0.088), (0.06, -0.078), (0.098, -0.052)], "#7A4A3C", 0.0036); draw(b, tree, "lip", [(-0.045, -0.092), (0.0, -0.098), (0.045, -0.092)], LIPS, 0.0065)
    for s in (1, -1):
        q, n = nk.hit(tree, HC + (0.08 * s, -0.5, -0.072), (0, 1, 0)); b.add(f"tusk{s}", outward(tube([q + (0, 0.004, -0.006), q + (0.002 * s, -0.006, 0.014), q + (0.007 * s, -0.004, 0.034)], [0.0125, 0.0105, 0.001], seg=12, per=4)), "#ECEDEE", "head", fuse=False, surface="shell")


EYE = [(-1.0, 0.25), (-0.5, 0.42), (0.2, 0.5), (1.0, 0.48), (0.95, -0.1), (0.45, -0.55), (-0.2, -0.65), (-0.75, -0.35)]        # its middle well inside, or the brow's cut loses it


def look(u, v):
    c = np.tile(srgb("#EEF0F1"), (len(u), 1)); c[np.hypot((u + 0.12) / 0.2, (v - 0.12) / 0.34) < 1] = srgb(INK); return c


def slaking(src, out):
    k = Kit(src, coat="fur"); b = Sloth(k); add_body(b); add_cuffs(b); add_mane(b); add_head(b)
    limbs = ["trunk", "over", "prop", "foreR", "leg"]; b.paint(lambda P: 0.5 * smoothstep(0.14, 0.0, P[:, 2]), BROWNDK, on=limbs); b.paint(lambda P: 0.45 * smoothstep(0.3, 0.58, P[:, 2]), BROWNLT, on=limbs)
    pale = lambda P: inside(P[:, 1] - 0.012, 0.005) * inside(np.hypot((P[:, 0] - (240 - X0) * Q) / 0.222, (P[:, 2] - 0.2) / 0.2) - 1, 0.03); b.paint(pale, CREAM, on=["trunk", "belly"]); b.paint(lambda P: 0.55 * pale(P) * smoothstep(0.17, 0.03, P[:, 2]), CREAMDK, on=["trunk", "belly"]); b.paint(lambda P: 0.5 * smoothstep(0.38, 0.56, P[:, 2]), CREAMLT, on=["dome", "skull"])
    b.again(); add_marks(b, nk.head_tree(b)); b.ahead(); b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.035)
    b.again(); b.eyes(HC + (0.064, -0.13, -0.011), unit(0.35, -1, -0.05), (0.034, 0.03), EYE, look, "#8F6848", cut=(0.24, 0.28), shut=0.9, lw=0.2, rimwide=1.14)
    k.export(out)


if __name__ == "__main__":
    slaking(*args())
