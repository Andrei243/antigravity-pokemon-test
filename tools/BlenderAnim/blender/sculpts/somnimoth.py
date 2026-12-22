# Somnimoth (No. 2049 of our own, grown from Venomoth) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/somnimoth.py -- <the export's Somnimoth.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2049-Somnimoth.jpg): Venomoth grown into a great moon moth: its body
# thick and furred, a deep pale ruff round the neck, an abdomen banded in rose and mauve, two thin arms folded on the
# breast and two legs hanging in fluffy cuffs; the crest gone for two antennae like fern fronds, the eyes grown large and
# dark. The forewings are long and lilac, edged along the front in deep violet, a ragged field of cream and a crescent
# on each; the hind wings carry a ringed eyespot and run out into long tails that hang below everything and end in a drop.
# As the sheet has it the backs of the wings are plain but for the dark edges. The wings are Venomoth's way of building
# (venomoth.py): flat plates laid one on another, the pair swept back so that neither is edge-on to the game's cameras.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, slab, srgb, inside, tri, unit, eye_look, on_ell, spline, outward, args

LILAC, VIOLET, MAUVE, CREAM, PINK, VEIN = "#CBAFD8", "#4B3878", "#A98BB9", "#F4E9C6", "#DE9DB6", "#A88BBE"
RUFF, RUFF_DARK, FUR, ROSE, HEAD, LEG, CLAW = "#E9DDF0", "#CDB9DA", "#A488AE", "#E0B7C6", "#B39ABC", "#A98DB2", "#6E5480"
FROND, STEM = "#7D6888", "#5F4B6C"

H, HR = np.array([0, -0.075, 0.69]), np.array([0.076, 0.068, 0.066])         # the head
RC, RR = np.array([0, -0.035, 0.638]), np.array([0.122, 0.1, 0.09])        # the ruff
NC, NR = np.array([0, 0.022, 0.68]), np.array([0.096, 0.08, 0.076])              # its back, over the wings' roots
AC, AR, ATILT = np.array([0, 0.05, 0.42]), np.array([0.096, 0.09, 0.132]), -14     # the abdomen


def lock(base, d, length, w, t, up=(0, 0, 1.0), flick=0.12):
    """A lock of fur: a flat tapering tongue, widest near its root, its point flicked up by flick of its length."""
    base = np.array(base, float); d = unit(*d)
    a = np.cross(d, up); a /= np.linalg.norm(a)
    b = np.cross(a, d)
    if np.dot(b, up) < 0:
        b = -b
    V, m = [base - d * t * 0.6], 8
    for f, g in ((0.0, 0.7), (0.25, 1.0), (0.55, 0.78), (0.8, 0.42)):
        c = base + d * length * f + b * length * flick * f * f
        V += [c + a * w / 2 * g * math.cos(q) + b * t / 2 * g * math.sin(q) for q in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    V.append(base + d * length + b * length * flick)
    F = [[0, 1 + (j + 1) % m, 1 + j] for j in range(m)]
    for i in range(3):
        F += [[1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i + 1) * m + (j + 1) % m, 1 + (i + 1) * m + j] for j in range(m)]
    F += [[1 + 3 * m + j, 1 + 3 * m + (j + 1) % m, len(V) - 1] for j in range(m)]
    return outward((np.array(V), F))


# --- the wings, drawn as the sheet has them: out from the shoulder and up, in its own pixels -------------------------------
ROOT, EX, EZ = np.array([0.03, 0.035, 0.71]), unit(0.88, 0.475, 0), np.array([0, 0, 1.0])
SX, SZ = 0.00184, 0.0014                                    # the pixels' size: the wings drawn a third wider than tall
FORE = [(0, 0), (52, 65), (112, 115), (172, 145), (217, 157), (237, 150), (240, 125), (222, 85), (202, 45), (191, 0), (180, -45), (158, -75), (127, -88), (92, -83), (47, -62), (5, -46)]
HIND = [(2, -44), (47, -56), (97, -73), (137, -95), (153, -122), (150, -160), (130, -190), (110, -215), (105, -250), (116, -290), (143, -335), (166, -375), (178, -408),
        (174, -434), (156, -439), (144, -420), (141, -388), (118, -352), (86, -312), (62, -270), (42, -220), (20, -170), (2, -120)]
EDGE_IN = [(214, 143), (172, 128), (118, 97), (62, 47), (16, -6)]              # the dark edges' inner sides
OUTER = [(176, 66), (166, 60), (163, 22), (150, -18), (134, -48), (108, -64), (112, -78), (128, -80), (153, -68), (173, -41), (184, 0), (192, 36), (184, 46)]
SCALLOP = [(212, 143), (190, 124), (176, 98), (187, 90), (177, 66), (190, 52), (202, 60), (199, 84), (212, 104), (206, 122), (224, 146)]
FIELD = [(158, 122), (112, 92), (62, 46), (92, 58), (54, 20), (88, 26), (44, -8), (84, 0), (52, -36), (92, -28), (78, -62), (108, -52), (130, -42), (144, -14), (156, 24), (158, 58), (170, 74), (166, 96), (182, 122)]
CELL = [(140, 92), (112, 74), (92, 44), (96, 18), (112, 4), (122, 22), (138, 34), (148, 62)]
MOON = [(118, 82), (98, 66), (88, 42), (92, 18), (106, 0), (103, 22), (106, 42), (114, 60), (128, 74)]
MARGIN_IN = [(96, -222), (108, -200), (122, -180), (134, -156), (138, -126), (124, -100)]
BAY = [(100, -78), (118, -92), (127, -122), (121, -152), (106, -182), (84, -205), (60, -210), (42, -188), (52, -150), (70, -106)]
BAYIN = [(98, -86), (111, -98), (116, -124), (110, -150), (96, -174), (78, -192), (60, -194), (48, -176), (60, -138), (78, -102)]
SPOT = (76, -148)


def smooth(p, per=5):
    P = spline([(a, b, 0.0) for a, b in p], per=per, closed=True)
    return P[:, :2]


def rim(p, i, j, inner, by=2.0):
    """The strip along a wing's own edge from its point i to its point j, standing a hair outside it, and back along inner."""
    q = smooth(p)
    t = np.roll(q, -1, axis=0) - np.roll(q, 1, axis=0)
    o = np.stack([-t[:, 1], t[:, 0]], 1) / np.linalg.norm(t, axis=1, keepdims=True)
    return np.vstack([(q + o * by)[5 * i:5 * j + 1], spline([(a, b, 0.0) for a, b in inner], per=5)[:, :2]])


def add_wings(k):
    n = np.cross(EX, EZ)                                      # the wings' front
    def plate(name, outline, colour, thick, off=0.0, curved=True):
        q = smooth(outline) if curved else np.array(outline, float)
        k.add(name, slab(q * (SX, SZ), ROOT + n * off, EX, EZ, thick), colour, "wing{s}", fuse=False, mirror=True, surface="leaf")
    # through both faces: the plates themselves, the hind wing a little behind, their dark edges, their veins
    plate("fore", FORE, LILAC, 0.011); plate("hind", HIND, LILAC, 0.011, off=-0.013)
    plate("edge", rim(FORE, 0, 5, EDGE_IN), VIOLET, 0.018, curved=False); plate("outer", OUTER, VIOLET, 0.0155); plate("margin", rim(HIND, 3, 8, MARGIN_IN), VIOLET, 0.0155, off=-0.013, curved=False)
    for i, (a, b, h) in enumerate((((26, 10), (182, 118), 0), ((26, 2), (196, 62), 0), ((26, -8), (178, 4), 0), ((24, -18), (150, -58), 0),
                                   ((18, -62), (134, -110), 1), ((18, -78), (126, -178), 1), ((16, -100), (112, -300), 1), ((112, -300), (160, -418), 1))):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s = np.array([-d[1], d[0]]) * 1.9
        plate(f"vein{i}", [a - s, b - s * 0.6, b + s * 0.6, a + s], VEIN, 0.0135, off=-0.013 * h, curved=False)
    # on the front alone: each a thin plate standing a little prouder than the one under it
    plate("field", FIELD, CREAM, 0.004, off=0.0065, curved=False)
    plate("scallop", SCALLOP, MAUVE, 0.004, off=0.0065)
    plate("cell", CELL, "#DCC6E4", 0.004, off=0.0092)
    plate("moon", MOON, VIOLET, 0.004, off=0.0118)
    plate("bay", BAY, VIOLET, 0.004, off=-0.0065); plate("bayin", BAYIN, CREAM, 0.004, off=-0.0038)
    c = np.array(SPOT) * (SX, SZ)
    for i, (r, colour) in enumerate(((0.049, PINK), (0.0385, VIOLET), (0.0245, "#C3A5D6"), (0.0145, VIOLET))):
        ring = [(c[0] + r * 0.92 * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)]
        k.add(f"spot{i}", slab(ring, ROOT + n * (-0.0012 + 0.0026 * i), EX, EZ, 0.004), colour, "wing{s}", fuse=False, mirror=True, surface="leaf")


def add_antennae(k):
    """Each a fern's frond: a bent stem in a comb of barbs, one solid plate a side of it, turned to the front camera."""
    ex, ez = unit(0.93, 0.36, 0), np.array([0, 0, 1.0])
    o = np.array([0.026, -0.068, 0.742])
    line = spline([(0, 0, 0), (0.026, 0.045, 0), (0.058, 0.095, 0), (0.088, 0.142, 0), (0.1, 0.186, 0)], n=41)[:, :2]
    T = np.gradient(line, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    for s, side in ((1, "in"), (-1, "out")):
        for i in range(10):
            a = 5 + round(i * 3.5)
            w = 0.05 * math.sin(math.pi * min((i + 1.6) / 11.4, 1)) ** 0.6
            p, u, v = line[a], N[a] * s, T[a]
            k.add(f"barb{side}{i}", slab([p - v * 0.0075, p + u * w * 0.6 - v * 0.0015, p + u * w + v * 0.014, p + u * w * 0.55 + v * 0.012, p + v * 0.0075], o, ex, ez, 0.011), FROND,
                  "ear{s}", fuse=False, mirror=True, surface="hair")
    k.add("stem", tube([o + ex * p[0] + ez * p[1] for p in line[::8]], [0.0105, 0.0095, 0.0085, 0.0075, 0.006, 0.003], seg=10), STEM, "ear{s}", fuse=False, mirror=True, surface="hair")


def somnimoth(src, out):
    k = Kit(src, coat="fur")

    # --- the body: a furred thorax and a great banded egg of an abdomen, hanging a little back -----------------------------------
    k.add("thorax", ell((0, -0.005, 0.555), (0.078, 0.074, 0.095)), FUR, "body")
    k.add("abdomen", ell(AC, AR, rot=(ATILT, 0, 0), deform=lambda V: V * np.stack([1 - 0.12 * np.clip(-V[:, 2], 0, 1) ** 2] * 2 + [np.ones(len(V))], 1)), ROSE, "body")
    q = math.radians(ATILT)
    ax = np.array([0, -math.sin(q), math.cos(q)])
    def bands(P):
        z = (P - AC) @ ax
        a = np.arctan2(P[:, 0], -(P[:, 1] - AC[1]))
        f = ((z + 0.0065 * tri(a * 13 / (2 * math.pi)) + 0.012 * np.cos(a)) / 0.054 + 0.5) % 1.0
        return inside((np.abs(f - 0.5) - 0.24) * 0.054, 0.0035)
    k.paint(bands, FUR, on=["abdomen"])
    for i, (a, z) in enumerate(((0.0, -0.12), (1.2, -0.112), (-1.2, -0.112), (2.4, -0.115), (-2.4, -0.115))):   # its ragged end
        p = AC + ax * z + (0.03 * math.sin(a), -0.03 * math.cos(a), 0)
        k.add(f"end{i}", lock(p, (math.sin(a) * 0.35, 0.2 - math.cos(a) * 0.2, -1), 0.04, 0.04, 0.03, up=(math.sin(a), -math.cos(a), 0.1)), ROSE, "body", fuse=False)
    for i in range(9):                                                                       # the fringe of the thorax over it
        a = 2 * math.pi * (i + 0.5) / 9
        if abs(a - math.pi) > 2.2:
            continue
        d0 = np.array([math.sin(a), -math.cos(a), 0])
        k.add(f"fringe{i}", lock(np.array([0, 0.012, 0.52]) + d0 * (0.073, 0.072, 0), d0 * 0.45 + (0, 0, -1), 0.06, 0.056, 0.028, up=d0), FUR, "body", fuse=False)

    # --- the ruff: one deep mass, its locks lying down and out, running to a point on the breast ------------------------------------
    k.add("ruff", ell(RC, RR), RUFF, "body")
    k.add("bib", ell((0, -0.075, 0.6), (0.07, 0.055, 0.06)), RUFF, "body")
    k.add("nape", ell(NC, NR), RUFF, "head")
    rs = np.random.RandomState(2049)
    j = 0
    for row, (up, count, L, w, lean) in enumerate(((0.75, 11, 0.085, 0.062, 0.75), (0.1, 13, 0.085, 0.06, 0.5), (-0.55, 11, 0.07, 0.055, 0.28))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (row % 2) + rs.uniform(-0.15, 0.15)) / count
            size, tone = 1 + rs.uniform(-0.15, 0.2) + 0.18 * max(math.cos(a), 0) * (row > 0), rs.rand()
            if row == 0 and math.cos(a) > 0.55:                     # the face stands here
                continue
            p, nrm = on_ell(RC, RR, (math.sin(a), -math.cos(a), up))
            flat = unit(nrm[0], nrm[1], 0)
            k.add(f"ruff{j}", lock(p - nrm * 0.016, flat * lean + (0, 0, -1), L * size, w, 0.034, up=nrm, flick=0.16), RUFF if tone > 0.3 else RUFF_DARK, "head" if row == 0 else "body", fuse=False)
            j += 1
    for row, (up, angles, L) in enumerate(((0.8, (-60, 0, 60), 0.09), (0.25, (-88, -45, -4, 42, 86), 0.1), (-0.35, (-66, -24, 20, 64), 0.1))):       # down the nape
        for i, deg in enumerate(angles):
            a = math.radians(deg)
            p, nrm = on_ell(NC, NR, (math.sin(a), math.cos(a), up))
            flat = unit(nrm[0], nrm[1], 0)
            k.add(f"nape{row}{i}", lock(p - nrm * 0.018, flat * (0.55 + 0.4 * max(up, 0)) + (0, 0, -1), L * (1 + 0.12 * (i % 2)), 0.066, 0.036, up=nrm, flick=0.2), RUFF_DARK if row and i in (1, 3) else RUFF, "head", fuse=False)
    k.add("point", lock((0, -0.112, 0.575), (0, 0.12, -1), 0.085, 0.06, 0.034, up=(0, -1, 0)), RUFF, "body", fuse=False)

    # --- the head: round, a short snub of a face between two great eyes -----------------------------------------------------------------
    k.add("head", ell(H, HR), HEAD, "head")
    k.add("snub", ell(H + (0, -0.055, -0.026), (0.03, 0.03, 0.03)), "#CDB6D2", "head")
    k.add("socket", ell(H + (0.043, -0.03, 0.006), (0.036, 0.036, 0.042)), HEAD, "head", mirror=True)
    add_antennae(k)

    # --- two arms folded on the breast, two legs hanging in cuffs of fur ------------------------------------------------------------------
    k.add("arm", tube([(0.07, -0.05, 0.575), (0.094, -0.092, 0.505), (0.07, -0.158, 0.52), (0.058, -0.17, 0.485)], [0.025, 0.021, 0.018, 0.015]), LEG, "body", mirror=True, fuse=False)
    k.add("hand", tube([(0.059, -0.17, 0.49), (0.056, -0.168, 0.455), (0.052, -0.155, 0.432)], [0.0135, 0.01, 0.003], seg=10), CLAW, "body", mirror=True, fuse=False, surface="shell")
    k.add("leg", tube([(0.05, -0.05, 0.515), (0.08, -0.108, 0.42), (0.077, -0.1, 0.375), (0.073, -0.07, 0.3), (0.074, -0.066, 0.265)], [0.032, 0.026, 0.02, 0.018, 0.023]), LEG, "leg{s}", mirror=True, fuse=False)
    for i, (dx, dy) in enumerate(((0.012, -0.012), (-0.013, -0.008), (0.002, 0.014))):
        k.add(f"cuff{i}", lock((0.074 + dx, -0.066 + dy, 0.285), (dx * 8, dy * 8, -1), 0.06, 0.036, 0.026, up=(dx, dy, 0)), LEG, "leg{s}", mirror=True, fuse=False)
    k.add("foot", tube([(0.074, -0.066, 0.255), (0.076, -0.074, 0.215), (0.08, -0.084, 0.182)], [0.0145, 0.0125, 0.003], seg=10), CLAW, "leg{s}", mirror=True, fuse=False, surface="shell")

    add_wings(k)
    k.build(voxel=0.0055, smooth=4, band=0.006, wband=0.04)

    # --- the eyes: great dark ovals, magenta deepening to violet, a pale sheen on each --------------------------------------------------------
    CP, CM, CD = srgb("#A83A8C"), srgb("#6E2470"), srgb("#331642")
    def eye(u, v):
        t = np.clip((v + 0.75) / 1.5, 0, 1)[:, None]
        c = CP * (1 - t) + CM * t
        c[np.hypot(u, v) > 0.83] = CD
        return c
    de = unit(0.68, -0.72, 0.08)
    E = H + np.array([0.06, -0.053, 0.006])
    def eyes(state):
        if state in ("Open", "Fierce"):
            k.decal(E + (0.0, 0, 0.012 if state == "Open" else -0.008), de, (0.0095, 0.0105), "#F3D3F0", eps=0.0062, rings=4, segs=24, mirror=True)
        k.decal(E, de, (0.037, 0.043), eye_look(state, eye, srgb(HEAD), CD, line=0.15), eps=0.004, rings=30, segs=96, mirror=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    somnimoth(*args())
