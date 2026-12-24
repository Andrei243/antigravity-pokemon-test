# Rillaboom's Gigantamax form sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rillaboomgmax.py -- <the export's Rillaboom-Gmax.glb> <out.glb>
#
# The form's skeleton is Rillaboom's own, so the gorilla is rillaboom.py's at its size (sibling: its body with the
# chest plate, legs, belt, face with the muzzle, black band and vine curl, and the same stern eyes), sitting behind
# its drum kit: what the game's sculptor's comment calls a great stump on its side and a tree of drums at each side.
# From the two pictures, largest mass first (shares of the height, the picture's then this build's; the build is
# the picture laid on the gorilla's head, 1.08 of the picture's height to a unit):
#   1. the bass drum in front, a stump on its side: its cream face 0.52 across (0.53) ringed in pale lines with a
#      green middle, a dark rim, its wooden shell, roots under it;
#   2. the two trees standing at the sides, rooted stumps with dark holes in them, from which trunks rise and fork to
#      cymbals: on +X the great tree (0.86 tall; 0.86) holding the largest cymbal (0.33 across; 0.33) and a small one,
#      a third disc low beside the head; on -X two cymbals, the outer low and far out (0.25 across), the inner high;
#      drumsticks standing up out of the forks (the tallest thing, 1.0);
#   3. the garlands: Rillaboom's mane run out as two vines of dark pointed leaves on each side, from the mane to the
#      cymbals, one high and one low;
#   4. three small drums with dark toothed bands before its chest, under its face;
#   5. Rillaboom itself behind them, its head at 0.67 of the height (0.65), a smaller crown of dark leaves than the
#      plain form's mane, its fists on the drum's top holding two sticks;
#   6. three wisps of red cloud circling over its crown (the kit's, on the head bone).
# The pictures overrule the sculptor's comment where it kept the plain form's whole mane and its fists on the ground.
# The kit is on the body bone, as the game's sculptor has it. Built for the back camera: the drum's shell and roots,
# the cymbals' dark undersides and the trees' trunks, which read from every side.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, lathe, torus, ring_band, lumpy, outward, axes, srgb, unit, eye_look,
                       polygon, spline, args, sibling, max_clouds, MAX_RED)

r = sibling("rillaboom_first")
g = sibling("grookey")
BROWN, BLACK, IRIS, INK, TAN = r.BROWN, r.BLACK, r.IRIS, r.INK, r.TAN
H, HR = r.H, r.HR
spike = r.spike

LEAF, LEAF_D = "#2E7444", "#1F5432"
WOOD, WOOD_D, WOOD_L = "#9C7356", "#6A4A38", "#C29C78"
HOLE = "#47332C"
CREAM, CREAM_D, DRUMGREEN, DRUMGREEN_D = "#EADFB4", "#D3C38E", "#2E9862", "#1F6E45"
CYMBAL, CYMBAL_U = "#D9A28E", "#87584A"
STICK, STICKTIP = "#B08A64", "#E2C8A2"
TEETH = "#4A3029"
BONE = "body"

DRUM_C = np.array([0.0, -0.36, 0.29])
DRUM_D = unit(0, -1, 0.2)                    # its face looks to the front and a little up
DRUM_R = 0.285


def bass_drum(k):
    c, d = DRUM_C, DRUM_D
    k.add("drumshell", lathe(c, d, [(0.0, -0.12), (0.255, -0.12), (DRUM_R, -0.09), (DRUM_R, 0.1), (0.262, 0.118),
                                    (0.0, 0.118)], seg=64), WOOD, BONE, fuse=False, surface="shell")
    k.add("drumrim", torus(c + d * 0.112, d, 0.262, 0.026, seg=64), WOOD_D, BONE, fuse=False, surface="shell")
    k.add("drumrimback", torus(c - d * 0.11, d, 0.262, 0.024, seg=64), WOOD_D, BONE, fuse=False, surface="shell")
    k.add("drumface", lathe(c, d, [(0.0, 0.11), (0.248, 0.11), (0.248, 0.122), (0.0, 0.127)], seg=64), CREAM, BONE,
          fuse=False, surface="shell")
    for i, rr in enumerate((0.16, 0.205)):
        k.add(f"drumline{i}", torus(c + d * 0.126, d, rr, 0.009, seg=64), CREAM_D, BONE, fuse=False, surface="shell")
    k.add("drumeye", lathe(c, d, [(0.0, 0.124), (0.092, 0.124), (0.092, 0.132), (0.0, 0.136)], seg=48), DRUMGREEN,
          BONE, fuse=False, surface="shell")
    k.add("drumeyering", torus(c + d * 0.13, d, 0.097, 0.01, seg=48), DRUMGREEN_D, BONE, fuse=False, surface="shell")
    # dark holes in the shell low down, and roots under it
    a, b = axes(d)
    for i, th in enumerate((-70, -105, -140, -35)):
        t = math.radians(th)
        o = math.cos(t) * a + math.sin(t) * b
        p = c + o * (DRUM_R + 0.002) + d * (-0.02 + 0.05 * (i % 2))
        k.add(f"drumhole{i}", outward(ell(p, (0.018, 0.018, 0.026))), HOLE, BONE, fuse=False, surface="shell")
    for i, (x, y) in enumerate(((0.2, -0.46), (-0.2, -0.46), (0.24, -0.28), (-0.24, -0.28))):
        top = np.array([x * 0.6, y, 0.11])
        k.add(f"drumroot{i}", tube([top, (x * 0.85, y - 0.03, 0.05), (x * 1.1, y - 0.05, 0.02)], [0.05, 0.04, 0.03]),
              WOOD, BONE, fuse=False, surface="shell")


def stump(k, name, c, radius, height, holes):
    """A tree stump that is a drum: its shell, a pale top, dark holes in its front, roots splayed at its foot."""
    c = np.array(c, float)
    k.add(name, lathe(c, (0, 0, 1), [(0.0, 0.0), (radius * 1.25, 0.0), (radius * 1.02, 0.08), (radius, height * 0.6),
                                     (radius * 1.04, height - 0.02), (radius * 0.98, height), (0.0, height)], seg=40),
          WOOD, BONE, fuse=False, surface="shell")
    k.add(name + "top", lathe(c, (0, 0, 1), [(0.0, height - 0.01), (radius * 0.93, height - 0.01),
                                             (radius * 0.93, height + 0.008), (0.0, height + 0.012)], seg=40),
          WOOD_L, BONE, fuse=False, surface="shell")
    for i, (th, z) in enumerate(holes):
        t = math.radians(th)
        o = np.array([math.cos(t), math.sin(t), 0.0])
        k.add(f"{name}hole{i}", outward(ell(c + o * (radius * 1.01) + (0, 0, z), (0.02, 0.02, 0.032))), HOLE, BONE,
              fuse=False, surface="shell")
    for i in range(5):
        t = math.radians(-90 + 72 * i + 20)
        o = np.array([math.cos(t), math.sin(t), 0.0])
        a = c + o * radius * 0.9 + (0, 0, 0.1)
        k.add(f"{name}root{i}", tube([a, a + o * 0.07 + (0, 0, -0.06), a + o * 0.13 + (0, 0, -0.09)],
                                     [0.045, 0.034, 0.024]), WOOD, BONE, fuse=False, surface="shell")


def cymbal(k, name, c, radius, n):
    n = unit(*n)
    k.add(name, lathe(c, n, [(0.0, 0.032), (0.035, 0.03), (0.048, 0.016), (radius * 0.98, 0.002), (radius, -0.008),
                             (radius * 0.9, -0.012), (0.0, -0.006)], seg=56), CYMBAL, BONE, fuse=False,
          surface="metal")
    k.add(name + "under", lathe(np.array(c) - n * 0.008, n, [(0.0, -0.006), (radius * 0.86, -0.008),
                                                              (radius * 0.84, -0.02), (0.0, -0.022)], seg=56),
          CYMBAL_U, BONE, fuse=False, surface="metal")


def stick(k, name, a, b):
    a, b = np.array(a, float), np.array(b, float)
    k.add(name, tube([a, (a + b) / 2, b], [0.018, 0.017, 0.016]), STICK, BONE, fuse=False, surface="shell")
    d = unit(*(b - a))
    k.add(name + "tip", outward(ell(b + d * 0.015, (0.026, 0.026, 0.036))), STICKTIP, BONE, fuse=False,
          surface="shell")


def trees(k):
    # -X: a stump drum forward, its trunk forking up and out to two cymbals
    stump(k, "stumpL", (-0.39, -0.2, 0.0), 0.12, 0.46, [(-100, 0.24), (-70, 0.33), (-130, 0.14)])
    L0, L1 = np.array([-0.43, -0.16, 0.42]), np.array([-0.5, -0.13, 0.6])
    k.add("trunkL", tube([L0, (-0.47, -0.15, 0.52), L1], [0.07, 0.06, 0.05]), WOOD, BONE, fuse=False, surface="shell")
    A, Bc = np.array([-0.67, -0.12, 0.67]), np.array([-0.36, -0.1, 0.78])
    k.add("branchLa", tube([L1, (-0.6, -0.13, 0.63), A + (0, 0, -0.03)], [0.045, 0.036, 0.03]), WOOD, BONE, fuse=False,
          surface="shell")
    k.add("branchLb", tube([L1, (-0.43, -0.12, 0.7), Bc + (0, 0, -0.03)], [0.045, 0.036, 0.03]), WOOD, BONE,
          fuse=False, surface="shell")
    cymbal(k, "cymbalLa", A, 0.13, (-0.35, -0.45, 0.82))
    cymbal(k, "cymbalLb", Bc, 0.12, (-0.2, -0.5, 0.84))
    stick(k, "stickLa", L1 + (0, 0, 0.02), (-0.52, -0.12, 0.9))
    stick(k, "stickLb", Bc + (0.04, 0.02, 0.0), (-0.24, -0.08, 1.02))
    # +X: a stump drum beside the drum, and behind it the great tree with the largest cymbal, a small one and a low disc
    stump(k, "stumpR", (0.35, -0.16, 0.0), 0.1, 0.42, [(-80, 0.22), (-50, 0.3), (-110, 0.12)])
    T = [np.array(p) for p in ((0.6, 0.06, 0.13), (0.6, 0.06, 0.24), (0.57, 0.05, 0.45), (0.55, 0.04, 0.7),
                               (0.56, 0.04, 0.86))]
    k.add("trunkR", tube(T, [0.13, 0.1, 0.075, 0.06, 0.05]), WOOD, BONE, fuse=False, surface="shell")
    for i in range(5):
        t = math.radians(-90 + 72 * i + 10)
        o = np.array([math.cos(t), math.sin(t), 0.0])
        a = T[0] + (0, 0, 0.01) + o * 0.08
        k.add(f"trunkRroot{i}", tube([a, a + o * 0.09 + (0, 0, -0.08), a + o * 0.17 + (0, 0, -0.125)],
                                     [0.055, 0.04, 0.026]), WOOD, BONE, fuse=False, surface="shell")
    Cc, Dc, Ec = np.array([0.5, 0.0, 0.9]), np.array([0.67, 0.06, 0.82]), np.array([0.28, -0.08, 0.66])
    k.add("branchRc", tube([T[3], (0.52, 0.02, 0.8), Cc + (0, 0, -0.03)], [0.05, 0.04, 0.032]), WOOD, BONE,
          fuse=False, surface="shell")
    k.add("branchRd", tube([T[3], (0.63, 0.05, 0.76), Dc + (0, 0, -0.025)], [0.04, 0.032, 0.028]), WOOD, BONE,
          fuse=False, surface="shell")
    k.add("branchRe", tube([T[2], (0.4, -0.03, 0.55), Ec + (0, 0, -0.03)], [0.045, 0.036, 0.03]), WOOD, BONE,
          fuse=False, surface="shell")
    cymbal(k, "cymbalRc", Cc, 0.175, (0.25, -0.45, 0.86))
    cymbal(k, "cymbalRd", Dc, 0.07, (0.4, -0.4, 0.82))
    cymbal(k, "cymbalRe", Ec, 0.11, (0.2, -0.5, 0.84))
    stick(k, "stickRa", T[4], (0.68, 0.04, 1.06))
    stick(k, "stickRb", Ec + (0.0, 0.03, 0.02), (0.24, -0.04, 0.98))


def garland(k, name, pts, n):
    """A vine of dark pointed leaves, Rillaboom's mane run out to the trees."""
    pts = np.array(pts, float)
    k.add(name, tube(pts, [0.03] * len(pts)), LEAF_D, BONE, fuse=False, surface="leaf")
    P = spline(pts, n=n)
    rs = np.random.RandomState(len(name) * 31 + n)
    m = 0
    for i in range(n):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); t /= np.linalg.norm(t)
        a, b = axes(t)
        for j in range(4):
            th = 2 * math.pi * (j + 0.5 * (i % 2)) / 4 + rs.rand() * 0.4
            o = math.cos(th) * a + math.sin(th) * b
            if o[2] < -0.75:
                continue
            d = unit(*(o + t * 0.35 + np.array([0, 0, 0.25])))
            k.add(f"{name}leaf{m}", spike(P[i] + o * 0.02, d, 0.055 + 0.03 * rs.rand(), 0.03, 0.02, up=tuple(t)),
                  LEAF if m % 2 else LEAF_D, BONE, fuse=False, surface="leaf")
            m += 1


def garlands(k):
    garland(k, "vineLhi", [(-0.17, 0.03, 0.73), (-0.27, -0.04, 0.77), (-0.36, -0.1, 0.8), (-0.5, -0.12, 0.72),
                           (-0.66, -0.12, 0.69)], 16)
    garland(k, "vineLlo", [(-0.16, -0.08, 0.63), (-0.28, -0.18, 0.58), (-0.42, -0.2, 0.52), (-0.5, -0.15, 0.58)], 11)
    garland(k, "vineRhi", [(0.17, 0.03, 0.73), (0.28, 0.0, 0.8), (0.4, 0.0, 0.82), (0.47, 0.02, 0.83)], 12)
    garland(k, "vineRlo", [(0.16, -0.08, 0.63), (0.27, -0.1, 0.66), (0.4, -0.04, 0.7), (0.54, 0.03, 0.74)], 11)


def small_drum(k, name, c, radius, height):
    c = np.array(c, float)
    k.add(name, lathe(c, (0, 0, 1), [(0.0, 0.0), (radius * 0.92, 0.0), (radius, height * 0.4), (radius * 1.02, height),
                                     (0.0, height)], seg=40), WOOD, BONE, fuse=False, surface="shell")
    k.add(name + "head", lathe(c, (0, 0, 1), [(0.0, height - 0.006), (radius * 0.95, height - 0.006),
                                              (radius * 0.95, height + 0.008), (0.0, height + 0.012)], seg=40),
          WOOD_L, BONE, fuse=False, surface="shell")
    k.add(name + "band", ring_band(c + (0, 0, height * 0.62), (0, 0, 1), radius * 1.02 + 0.004, height * 0.42,
                                   thick=0.008), TEETH, BONE, fuse=False, surface="shell")
    teeth = 10
    for i in range(teeth):
        t0 = 2 * math.pi * i / teeth
        dt = math.pi / teeth
        pts = []
        for rr in (radius * 1.02 + 0.008, radius * 1.02 + 0.016):
            pts += [c + (rr * math.cos(t0 - dt), rr * math.sin(t0 - dt), height * 0.84),
                    c + (rr * math.cos(t0 + dt), rr * math.sin(t0 + dt), height * 0.84),
                    c + (rr * math.cos(t0), rr * math.sin(t0), height * 0.44)]
        k.add(f"{name}tooth{i}", hull(pts), WOOD_L, BONE, fuse=False, surface="shell")


def drums(k):
    small_drum(k, "tomC", (-0.02, -0.32, 0.5), 0.07, 0.085)
    small_drum(k, "tomL", (-0.2, -0.28, 0.51), 0.075, 0.09)
    small_drum(k, "tomR", (0.23, -0.27, 0.5), 0.075, 0.09)


def arms(k):
    """Arms forward, fists on the drum's top holding up two sticks; a cuff of leaves on each forearm."""
    S, E, W = np.array((0.2, -0.05, 0.6)), np.array((0.31, -0.15, 0.55)), np.array((0.33, -0.31, 0.6))
    k.add("shoulder", ell(S + np.array([0.02, 0.0, -0.01]), (0.105, 0.11, 0.1)), BROWN, "arm{s}", mirror=True)
    k.add("upper", tube([S, (S + E) / 2 + np.array([0.02, 0, 0]), E], [0.088, 0.08, 0.072]), BROWN, "arm{s}",
          mirror=True)
    k.add("fore", tube([E, W], [0.072, 0.066]), BROWN, "arm{s}", mirror=True)
    d = unit(*(W - E))
    k.add("cuff", tube([E + d * 0.06, W - d * 0.01], [0.08, 0.082]), r.GREEN, "arm{s}", mirror=True)
    a, b = axes(d)
    for i in range(8):
        th = 2 * math.pi * (i + 0.5) / 8
        o = math.cos(th) * a + math.sin(th) * b
        base = W - d * 0.03 + o * 0.076
        k.add(f"cufftip{i}", spike(base, d + o * 0.35, 0.05 + 0.012 * (i % 3), 0.026, 0.02, up=tuple(o)),
              LEAF if i % 2 else LEAF_D, "arm{s}", fuse=False, mirror=True, surface="leaf")
    P = W + d * 0.06
    k.add("fist", ell(P, (0.074, 0.074, 0.064)), TAN, "arm{s}", mirror=True)
    for i, dx in enumerate((-0.042, -0.014, 0.014, 0.042)):
        k.add(f"knuckle{i}", ell(P + np.array([dx, -0.06, 0.0]), (0.021, 0.024, 0.026)), TAN, "arm{s}", mirror=True)
    for s in (1, -1):
        a0 = P * np.array([s, 1, 1]) + np.array([0, -0.01, 0.03])
        a1 = a0 + np.array([0.13 * s, -0.05, 0.18])
        k.add(f"held{'R' if s > 0 else 'L'}", tube([a0, a1], [0.018, 0.016]), STICK, f"arm{'R' if s > 0 else 'L'}",
              fuse=False, surface="shell")
        k.add(f"heldtip{'R' if s > 0 else 'L'}", outward(ell(a1 + unit(0.13 * s, -0.05, 0.18) * 0.015,
                                                            (0.026, 0.026, 0.034))), STICKTIP,
              f"arm{'R' if s > 0 else 'L'}", fuse=False, surface="shell")


def mane(k):
    """A crown of dark pointed leaves round the head, smaller than the plain form's mane: its vines run out to the
    trees instead."""
    M = np.array([0.0, -0.03, 0.765])
    k.add("mane", ell(M, (0.2, 0.13, 0.125), deform=lumpy(7, 4, 0.08)), LEAF, "head")
    k.add("maneback", ell(M + (0, 0.08, -0.05), (0.18, 0.11, 0.13), deform=lumpy(6, 4, 0.08)), LEAF, "body")
    k.add("brow", ell(H + (0, 0.015, 0.095), (0.12, 0.09, 0.055)), LEAF, "head")
    rs = np.random.RandomState(8120)
    n = 0
    for ring, (dy, scale, count) in enumerate(((-0.05, 1.0, 16), (0.06, 0.9, 13))):
        for i in range(count):
            th = 2 * math.pi * (i + 0.3 * ring) / count
            if math.sin(th) < -0.6:
                continue
            o = np.array([math.cos(th) * 0.2 * scale, 0, math.sin(th) * 0.125 * scale])
            base = M + np.array([o[0], dy, o[2] - (0.05 if math.sin(th) < 0 else 0.0)])
            out_ = unit(math.cos(th), 0.25 * (ring - 0.5), math.sin(th) * 1.1 + 0.15)
            L = (0.065 + 0.035 * rs.rand()) * scale * (0.6 if math.sin(th) > 0.6 else 1.0)
            k.add(f"manetip{n}", spike(base, out_, L, 0.036, 0.022, up=(0, 1, 0)), LEAF if n % 2 else LEAF_D, "head",
                  fuse=False, surface="leaf")
            n += 1


def clouds(k):
    for i, sh in enumerate(max_clouds((0.0, -0.02, 1.0), 0.17, 0.046, n=3, arc=270, turn=35, rise=0.25)):
        k.add(f"cloud{i}", sh, MAX_RED, "head", fuse=False, glow=MAX_RED)


def rillaboomgmax(src, out):
    k = Kit(src, coat="fur")
    r.body(k)
    r.legs(k)
    arms(k)
    r.belt(k)
    HEAD = ell(H, HR)
    k.add("head", HEAD, BROWN, "head")
    mane(k)
    EZ = r.face(k, HEAD)
    bass_drum(k)
    trees(k)
    garlands(k)
    drums(k)
    clouds(k)

    # the plain form's eyes, as rillaboom.py lays them
    OUT = [(-1.0, -0.1), (-0.6, -0.75), (0.2, -0.85), (0.85, -0.4), (1.0, 0.35), (0.3, 0.45), (-0.6, 0.05)]

    def open_look(u, v):
        c = np.tile(srgb(INK), (len(u), 1))
        c[(u / 0.8) ** 2 + ((v + 0.15) / 0.6) ** 2 < 1] = srgb(IRIS)
        c[((u + 0.1) / 0.3) ** 2 + ((v + 0.15) / 0.4) ** 2 < 1] = srgb(INK)
        c[((u + 0.32) / 0.13) ** 2 + ((v - 0.05) / 0.13) ** 2 < 1] = np.array([1.0, 1.0, 1.0])
        return c
    de = unit(0.4, -0.91, 0.04)
    E = g.on_ell(H, HR, de)
    E[2] = EZ

    def lay(state):
        look = eye_look(state, open_look, srgb(BLACK), srgb("#B8A8A0"), line=0.2)
        if state in ("Open", "Fierce"):
            look = eye_look(state, open_look, srgb(BLACK), srgb(INK), line=0.2)
        for s in (1, -1):
            out_ = polygon(OUT if s > 0 else [(-a, b) for a, b in OUT])
            col = look if s > 0 else (lambda u, v, look=look: look(-u, v))
            k.decal(E * np.array([s, 1, 1]), de * np.array([s, 1, 1]), (0.04, 0.032), col, outline=out_,
                    eps=0.002, rings=20, segs=56)

    k.build(voxel=0.0088, smooth=4, band=0.006, wband=0.07)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    rillaboomgmax(*args())
