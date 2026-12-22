# Cordyhusk (No. 2047 of our own, grown from Parasect) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cordyhusk.py -- <the export's Cordyhusk.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2047-Cordyhusk.jpg): the mushroom has finished what it began on
# Parasect. Its cap is a great torn parasol, tipped up at the front, crimson paling to rust at the rim, set all over with
# pale spots that glow, ribbed with gills beneath, and threads of white mycelium hang from its rim. Under it stands what
# is left of the insect, a dry pale husk hunched like a mantis: a skull with blank round sockets, ribs over a hollow
# breast, a ragged shroud down its back over a brown segmented belly, two hooked forelegs held up before it and four
# thin legs with their knees out.
# The skeleton is Parasect's, low and wide, under a figure that stands up: the skull hangs from the mushroom's bone (the
# head's own joint is far below it and would swing it out of its neck), the upper arms and thighs stay on the body, and
# the hooks and shins turn at their elbows and knees, which stand by the joints.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, lathe, srgb, inside, smoothstep, tri, unit, axes, eye_look, on_ell, outward, args

CRIMSON, DEEP, RUST = "#9A2230", "#74192B", "#A9462F"
UNDER, GILL, SPOT, SPOT_GLOW, THREAD = "#5E2C2E", "#A2604E", "#DDFBEA", "#C8F7E0", "#DEDAD6"
BONE, SHROUD, BELLY, SEG, HOLLOW, HIND, FUNGUS = "#DEDCC4", "#C6C1B2", "#9C9070", "#6F654C", "#6E675A", "#A9977A", "#A9744A"
SOCKET, INK = "#5F5A4E", "#2E2A24"

# --- the cap: a dome in a plane of its own, its front tipped up --------------------------------------------------------------
C, RX, RY, TILT = np.array([0, 0.035, 0.492]), 0.347, 0.315, math.radians(24)
DOME, HOLLOW_UP, LIP = 0.182, 0.085, 0.0165            # how high it stands, how hollow it is, half its thickness at the rim
NOTCH = (-2.5, -1.35, -0.62, 0.95, 1.9, 2.85)              # where its rim is torn, round from the front


def lean(p):
    """From the cap's own plane (x, y back, z up out of it) to the model."""
    p = np.asarray(p, float)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    return C + np.stack([x, y * math.cos(TILT) + z * math.sin(TILT), -y * math.sin(TILT) + z * math.cos(TILT)], -1)


def rim(a):
    r = 1 + 0.022 * np.sin(5 * a + 0.6) + 0.014 * np.sin(11 * a)
    for q in NOTCH:
        d = np.abs((a - q + math.pi) % (2 * math.pi) - math.pi)
        r = r - 0.1 * np.clip(1 - d / 0.075, 0, 1)
    return r


def cap_at(a, r, under=False):
    """The cap's surface at the angle a (nought at the front, toward +X) and the share r of the way out."""
    a, r = np.asarray(a, float), np.asarray(r, float)
    up = np.sqrt(np.clip(1 - r ** 2.1, 0, 1))
    z = up * HOLLOW_UP - LIP if under else up * DOME * (1 - 0.1 * np.sin(a) ** 2) + LIP * np.sqrt(np.clip(1 - 0.9 * r ** 12, 0, 1))
    z = z - 0.02 * r ** 6                                   # the lip turned down
    q = (1 + (rim(a) - 1) * r ** 3) * (0.945 if under else 1.0)      # the hollow drawn in, or the rim is a knife's edge and frays
    return lean(np.stack([np.sin(a) * r * q * RX, -np.cos(a) * r * q * RY, z], -1))


def cap(m=180):
    """The cap as one closed shell, in rings from its crown out to the rim and back in under it to the stalk, so that the
    rim is a ring of its own points and not a sphere's zigzag."""
    R = np.sin(np.linspace(0.04, 1, 24) * math.pi / 2)
    rows = [cap_at(np.linspace(0, 2 * math.pi, m, endpoint=False), np.full(m, r), under) for under, rr in ((False, R), (True, R[::-1])) for r in rr]
    V = np.vstack([cap_at(0.0, 0.0)[None]] + rows + [cap_at(0.0, 0.0, under=True)[None]])
    F = [[0, 1 + (j + 1) % m, 1 + j] for j in range(m)]
    for i in range(len(rows) - 1):
        F += [[1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i + 1) * m + (j + 1) % m, 1 + (i + 1) * m + j] for j in range(m)]
    e, last = len(V) - 1, 1 + (len(rows) - 1) * m
    F += [[e, last + j, last + (j + 1) % m] for j in range(m)]
    return outward((V, F))


def add_cap(k):
    k.add("cap", cap(), CRIMSON, "mushroom")
    inv = np.array([[1, 0, 0], [0, math.cos(TILT), -math.sin(TILT)], [0, math.sin(TILT), math.cos(TILT)]])
    def own(P):
        q = (P - C) @ inv.T
        a = np.arctan2(q[:, 0], -q[:, 1])
        return q, np.hypot(q[:, 0] / RX, q[:, 1] / RY) / (1 + (rim(a) - 1) * 0.85), a
    def beneath(P):
        q, r, a = own(P)
        up = np.sqrt(np.clip(1 - np.clip(r, 0, 1) ** 2.1, 0, 1))
        return inside(q[:, 2] - (up * (HOLLOW_UP + DOME) / 2 - 0.02 * np.clip(r, 0, 1) ** 6 - 0.4 * LIP), 0.003)
    k.paint(lambda P: smoothstep(0.7, 1.02, own(P)[1] + 0.05 * np.sin(own(P)[2] * 6)) * 0.85, RUST, on=["cap"])
    k.paint(lambda P: 0.8 * inside(np.sin(P[:, 0] * 17 + 1.0) * np.sin(P[:, 1] * 15 + 0.4) + 0.5 * np.sin(P[:, 2] * 27 + P[:, 0] * 9) - 0.0, 0.35) * (own(P)[1] < 0.8), DEEP, on=["cap"])
    k.paint(beneath, UNDER, on=["cap"])
    # the gills: ribs fanning out under it from the stalk
    for i in range(30):
        a = 2 * math.pi * (i + 0.5) / 30
        P = [cap_at(a + 0.12 * (1 - r), r, under=True) for r in (0.24, 0.5, 0.75, 0.93)]
        k.add(f"gill{i}", tube(P, [0.006, 0.0085, 0.0105, 0.006], seg=8, per=3), GILL, "mushroom", fuse=False)
    # the spots: low domes of their own light, large and small, over the whole of the cap
    rs = np.random.RandomState(2047)
    kept = []
    for i in range(600):
        if len(kept) == 34:
            break
        a, r = rs.uniform(-math.pi, math.pi), math.sqrt(rs.uniform(0.0, 0.88))
        if r > 0.7 and rim(a) < 0.96:                          # none across a tear
            continue
        s = (0.026, 0.02, 0.015, 0.0115)[len(kept) * 4 // 34]
        p = cap_at(a, r)
        if any(np.linalg.norm(p - q) < s + t + 0.026 for q, t in kept):
            continue
        kept.append((p, s))
        e = 0.01
        d1, d2 = cap_at(a, r + e) - cap_at(a, r - e if r > e else r), cap_at(a + 0.04, max(r, 0.05)) - cap_at(a - 0.04, max(r, 0.05))
        n = unit(*np.cross(d2, d1)); n = n if n @ (p - C) > 0 else -n
        u, w = axes(n)
        V, F = ell((0, 0, 0), (s, s * 0.9, s * 0.32), sub=2)
        k.add(f"spot{len(kept)}", outward((V @ np.stack([u, w, n]) + p + n * 0.001, F)), SPOT, "mushroom", fuse=False, glow=SPOT_GLOW)


def add_threads(k):
    """The mycelium: strands let down from the rim, in twos and threes that run together, the way before the skull clear."""
    rs = np.random.RandomState(47)
    n = 0
    for deg, L in ((-158, 0.15), (-128, 0.21), (-100, 0.25), (-74, 0.23), (-50, 0.17), (-30, 0.1), (60, 0.13), (80, 0.22), (103, 0.26), (128, 0.21), (154, 0.17), (178, 0.13)):
        a = math.radians(deg)
        top = cap_at(a, 0.965, under=True) + (0, 0, 0.008)
        L = min(L * rs.uniform(0.9, 1.12), top[2] - 0.05)
        sway = lambda s: np.array([rs.uniform(-s, s), rs.uniform(-s, s), 0])
        main = [top, top + (0, 0, -L * 0.3) + sway(0.006), top + (0, 0, -L * 0.65) + sway(0.01), top + (0, 0, -L) + sway(0.012)]
        k.add(f"thread{n}", tube(main, [0.0135, 0.0105, 0.0085, 0.002], seg=8, per=4), THREAD, "mushroom", fuse=False, surface="hair")
        for s, f, g in ((1, 0.42, 0.62), (-1, 0.3, 0.8)):
            b = cap_at(a + s * 0.15, 0.965, under=True) + (0, 0, 0.008)
            join = main[0] * (1 - f) + main[2] * f + (0, 0, -0.01)
            tail = join * 0.35 + b * 0.65; tail[2] = b[2] - L * g
            k.add(f"web{n}", tube([b, b * 0.45 + join * 0.55 + (0, 0, -0.012), join], [0.0115, 0.008, 0.006], seg=8, per=4), THREAD, "mushroom", fuse=False, surface="hair")
            k.add(f"fall{n}", tube([b, b * 0.5 + tail * 0.5 + sway(0.006), tail], [0.0105, 0.0085, 0.002], seg=8, per=4), THREAD, "mushroom", fuse=False, surface="hair")
            n += 1


def thorn(k, name, at, d, length, r, colour, bone, mirror=True):
    at, d = np.array(at, float), unit(*d)
    a, b = axes(d)
    k.add(name, hull([at - d * r * 0.4 + (a * math.cos(q) + b * math.sin(q)) * r * 1.1 for q in np.linspace(0, 2 * math.pi, 5, endpoint=False)] + [at + d * length]), colour, bone, fuse=False,
          mirror=mirror, surface="shell")


def sprout(k, name, at, d, size, bone, mirror=False):
    """A little brown mushroom."""
    at, d = np.array(at, float), unit(*d)
    k.add(name + "stalk", tube([at - d * size * 0.3, at + d * size], [size * 0.22, size * 0.2], seg=8), FUNGUS, bone, fuse=False, mirror=mirror)
    k.add(name, lathe(at + d * size * 0.9, d, [(0, -0.05 * size), (0.72 * size, -0.12 * size), (0.66 * size, 0.14 * size), (0.36 * size, 0.4 * size), (0, 0.48 * size)], seg=16), "#8C5A38", bone, fuse=False, mirror=mirror)


def add_husk(k):
    # the hunched trunk, the shroud over its back, and the belly hanging behind
    k.add("breast", ell((0, -0.02, 0.36), (0.075, 0.062, 0.098), rot=(18, 0, 0)), SHROUD, "body")
    k.add("shoulders", ell((0, 0.008, 0.418), (0.088, 0.064, 0.055), rot=(20, 0, 0)), SHROUD, "body")
    k.add("belly", ell((0, 0.075, 0.222), (0.077, 0.078, 0.118), rot=(22, 0, 0)), SHROUD, "body")
    k.add("loin", ell((0, 0.02, 0.29), (0.066, 0.062, 0.07)), SHROUD, "body")
    k.add("stalk", tube([(0, 0.02, 0.41), (0, 0.045, 0.48), (0, 0.072, 0.56)], [0.05, 0.046, 0.06]), SHROUD, "mushroom")
    def bare(P):                                                # where the shroud has torn open: the belly's front
        w = 0.052 + 0.016 * tri(P[:, 2] * 19)
        return inside(np.abs(P[:, 0]) - w, 0.004) * inside(P[:, 1] - 0.075 - 0.01 * np.sin(P[:, 2] * 60), 0.004) * inside(P[:, 2] - 0.275 - 0.01 * tri(P[:, 0] * 30), 0.004)
    k.paint(bare, BELLY, on=["belly", "loin"])
    k.paint(lambda P: bare(P) * inside(np.abs((P[:, 2] + 0.5 * P[:, 1] + 0.35 * np.abs(P[:, 0])) % 0.036 - 0.018) - 0.0042, 0.0025), SEG, on=["belly", "loin"])
    def cage(P):
        return inside(np.hypot(P[:, 0] / 0.058, (P[:, 2] - 0.352) / 0.066) - 1, 0.06) * (P[:, 1] < -0.02)
    k.paint(cage, HOLLOW, on=["breast", "loin", "shoulders"])
    for i, z in enumerate((0.395, 0.364, 0.333, 0.304)):         # the ribs
        w = (0.05, 0.057, 0.055, 0.044)[i]
        y = lambda x: -0.02 - 0.0605 * math.sqrt(max(1 - (x / 0.08) ** 2 - ((z - 0.36) / 0.115) ** 2, 0.05)) + 0.31 * (0.36 - z) - 0.002
        k.add(f"rib{i}", tube([(x, y(x), z - 0.012 * (1 - (x / w) ** 2) + 0.012) for x in np.linspace(0.006, w + 0.008, 5)], [0.0075, 0.0085, 0.0085, 0.008, 0.005], seg=8, per=3), BONE, "body", fuse=False, mirror=True)
    # the shroud's torn hem
    for i, (x, y, z, L) in enumerate(((0.0, 0.135, 0.165, 0.1), (0.045, 0.118, 0.17, 0.085), (-0.043, 0.122, 0.168, 0.105), (0.07, 0.075, 0.19, 0.075), (-0.07, 0.078, 0.19, 0.085))):
        b = np.array([x, y, z])
        k.add(f"hem{i}", outward(blade([b + (0, 0, 0.03), b + (x * 0.1, 0.004, -L * 0.4), b + (x * 0.15, -0.002, -L)], [0.022, 0.019, 0.002], (x * 4, 1 if y > 0.1 else 0.2, 0), 0.45)), SHROUD, "body", fuse=False)
    sprout(k, "bud0", (0.055, 0.075, 0.36), (0.7, 0.6, 0.7), 0.034, "body")
    sprout(k, "bud1", (-0.03, 0.135, 0.29), (-0.3, 1, 0.6), 0.03, "body")
    sprout(k, "bud2", (0.03, 0.142, 0.255), (0.4, 1, 0.45), 0.026, "body")

    # --- the skull, on a bent dry neck, and the twigs of fungus grown out of its crown -----------------------------------------------
    k.add("neck", tube([(0, 0.0, 0.43), (0, -0.055, 0.468), (0, -0.105, 0.498)], [0.044, 0.034, 0.032]), SHROUD, "mushroom")
    def skull(V):
        V = V.copy(); t = np.clip(-V[:, 2], 0, 1)
        V[:, 0] *= 1 - 0.38 * t ** 1.4
        return V
    k.add("skull", ell(SC, SR, deform=skull), BONE, "mushroom")
    k.add("snout", tube([SC + (0, -0.03, -0.03), SC + (0, -0.046, -0.066), SC + (0, -0.042, -0.092)], [0.034, 0.026, 0.015]), BONE, "mushroom")
    k.add("cheekbone", ell(SC + (0.038, -0.028, -0.022), (0.02, 0.024, 0.018)), BONE, "mushroom", mirror=True)
    for s in (1, -1):                                             # the nostrils, two slits, and the seam of the jaws
        k.decal(SC + (0.0095 * s, -0.075, -0.056), (0.15 * s, -1, 0.1), (0.0048, 0.0125), INK, up=(0.25 * s, 0, 1), eps=0.003, rings=5, segs=28)
    k.decal(SC + (0, -0.07, -0.088), (0, -1, -0.1), (0.0035, 0.014), INK, eps=0.003, rings=4, segs=24)
    for i, (s, L) in enumerate(((1, 0.062), (-1, 0.054))):       # twigs of fungus, forked, out from the sides of the crown
        b, d = SC + (0.044 * s, 0.004, 0.036), unit(0.85 * s, -0.15, 0.62)
        k.add(f"twig{i}", tube([b, b + d * L * 0.6 - (0, 0, 0.004), b + d * L + (0, 0, 0.01)], [0.0115, 0.0095, 0.004], seg=8, per=4), FUNGUS, "mushroom", fuse=False)
        k.add(f"fork{i}", tube([b + d * L * 0.45, b + d * L * 0.62 + (0, 0, 0.026)], [0.009, 0.004], seg=8, per=4), FUNGUS, "mushroom", fuse=False)


SC, SR = np.array([0, -0.152, 0.5]), np.array([0.066, 0.062, 0.062])


def add_limbs(k):
    # the forelegs: the upper arm let down from the shoulder, the forearm held up from the elbow, a long toothed hook hanging from it
    k.add("socket", ell((0.074, -0.018, 0.412), (0.033, 0.032, 0.033)), BONE, "body", mirror=True)
    k.add("upper", tube([(0.076, -0.02, 0.405), (0.106, -0.044, 0.32), (0.122, -0.072, 0.236)], [0.0225, 0.018, 0.0195], seg=12), BONE, "body", fuse=False, mirror=True, surface="shell")
    k.add("elbow", ell((0.122, -0.074, 0.236), (0.025, 0.025, 0.025), sub=2), BONE, "arm{s}", fuse=False, mirror=True, surface="shell")
    k.add("fore", tube([(0.122, -0.074, 0.236), (0.126, -0.14, 0.27), (0.12, -0.2, 0.312)], [0.0225, 0.022, 0.0165], seg=12), BONE, "arm{s}", fuse=False, mirror=True, surface="shell")
    k.add("hook", outward(blade([(0.12, -0.2, 0.314), (0.124, -0.232, 0.262), (0.12, -0.234, 0.19), (0.108, -0.21, 0.122)], [0.019, 0.022, 0.0165, 0.002], (1, 0, 0), 0.75)), HIND, "arm{s}", fuse=False,
          mirror=True, surface="shell")
    for i, (p, d, L) in enumerate((((0.123, -0.22, 0.242), (0, 1, -0.35), 0.03), ((0.121, -0.221, 0.206), (0, 1, -0.45), 0.028), ((0.116, -0.213, 0.17), (0, 1, -0.6), 0.024),
                                   ((0.125, -0.13, 0.282), (0.1, -0.25, 1), 0.032), ((0.122, -0.172, 0.31), (0.1, -0.25, 1), 0.03))):
        thorn(k, f"tooth{i}", p, d, L, 0.0105, HIND, "arm{s}")

    # the four legs: thighs on the body, knees by the joints, thin shins down to one long toe
    def leg(tag, bone, hip, knee, mid, foot, toe, r, colour):
        k.add(tag + "thigh", tube([hip, (np.array(hip) + knee) / 2 + (0, 0, 0.006), knee], [r * 1.35, r * 1.1, r * 1.15], seg=12), colour, "body", fuse=False, mirror=True, surface="shell")
        k.add(tag + "knee", ell(knee, (r * 1.45,) * 3, sub=2), colour, bone, fuse=False, mirror=True, surface="shell")
        k.add(tag + "shin", tube([knee, mid, foot], [r * 1.15, r, r * 0.8], seg=12), colour, bone, fuse=False, mirror=True, surface="shell")
        k.add(tag + "toe", outward(blade([foot, (np.array(foot) + toe) / 2 + (0, 0, 0.004), toe], [r * 0.95, r * 0.8, 0.002], (0, 0, 1), 0.8)), colour, bone, fuse=False, mirror=True, surface="shell")
    leg("front", "leg{s}", (0.048, -0.012, 0.3), (0.14, -0.045, 0.2), (0.166, -0.075, 0.11), (0.186, -0.108, 0.022), (0.21, -0.158, 0.007), 0.0175, BONE)
    leg("back", "hind{s}", (0.052, 0.06, 0.2), (0.16, 0.145, 0.252), (0.188, 0.176, 0.13), (0.204, 0.186, 0.022), (0.248, 0.186, 0.007), 0.018, HIND)
    for i, (p, d) in enumerate((((0.196, 0.16, 0.2), (1, 0.4, 0.4)), ((0.2, 0.176, 0.15), (1, 0.4, 0.4)), ((0.206, 0.183, 0.1), (1, 0.4, 0.4)), ((0.162, 0.15, 0.262), (0.3, 0.3, 1)))):
        thorn(k, f"spur{i}", np.array(p) - np.array((0.014, 0.004, 0)) * (i < 3), d, 0.03, 0.0105, HIND, "hind{s}")
    sprout(k, "shelf", (0.182, 0.156, 0.212), (0.9, -0.2, 0.55), 0.021, "hindR")


def cordyhusk(src, out):
    k = Kit(src, coat="shell")
    add_cap(k)
    add_threads(k)
    add_husk(k)
    add_limbs(k)
    k.build(voxel=0.007, smooth=4, band=0.005, wband=0.05)

    # --- the eyes: two blank round sockets, painted out in grey --------------------------------------------------------------------------
    CS, CI = srgb(SOCKET), srgb(INK)
    def blank(u, v):
        r = np.hypot(u, v)
        c = np.tile(CS, (len(u), 1))
        c[r > 0.74] = CI
        c[np.hypot((u - 0.05) / 0.4, (v + 0.3) / 0.26) < 1] = srgb("#837D6C")
        return c
    de = unit(0.52, -0.85, 0.06)
    E, _ = on_ell(SC, SR, (0.46, -0.86, 0.1))
    def eyes(state):
        k.decal(E, de, (0.0235, 0.026), eye_look(state, blank, srgb(BONE), CI, line=0.16), eps=0.004, rings=20, segs=56, mirror=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    cordyhusk(*args())
