# Lodestatic (No. 2989 of our own, grown from Sandy Shocks) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lodestatic.py -- <the export's Lodestatic.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2989-Lodestatic.jpg) and the side view of its three-view sheet, whose own
# pixels its places are written in: what was three magnets is one beast. A heavy body of rusted iron on four legs under
# riveted plates of steel; the iron filings that burst from Sandy Shocks' magnets grown into a coat that stands on end from
# its cheeks to its tail; a broad stone face with an underbite and lit yellow eyes; and its new feature, two great twisted
# horns of fused sand with charge running in their furrows. Its skeleton has two legs: the forelegs take them.
# For others: filings (a coat of iron spikes in one mesh, each a colour from root to tip), Side (places on a flank seen from
# the side, in the sheet's pixels), crystal.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, axes, sibling, args

cb = sibling("cobaltarch"); Bird, ramp, cutout, caster, lick, so, Sheet, Limb, metal, paws, tone = cb.Bird, cb.ramp, cb.cutout, cb.caster, cb.lick, cb.so, cb.Sheet, cb.Limb, cb.metal, cb.paws, cb.tone
eyes_of = sibling("excavabbit").eyes_of
wood = sibling("glaciarbor").wood
lobe = sibling("uxinous").lobe
hem = sibling("pyropaladin").hem
build_worn = sibling("scimitail").build_worn
eased = sibling("mephitarch").eased

RUST, RUSTL, RUSTD = "#64472C", "#7E6139", "#402D1E"
IRON, STEEL = "#4E4C48", ("#4C4C4A", "#7E7E7A", "#2A2A29")
FACE, FACEL, FACED = "#77684B", "#8F7E58", "#4B4232"
COAT = "#2D2B2A"
SPIKE = [(0, "#262524"), (0.35, "#3F3E3D"), (0.8, "#5E5D5B"), (1, "#75736F")]
RUSTY = [(0, "#2B2421"), (0.35, "#5A3826"), (0.75, "#7E5232"), (1, "#8C6A48")]
SAND = ("#3B2A1A", "#765738", "#A5834F")
EYE, CLAW = "#F2EC4A", ("#4B4A48", "#7C7A76", "#2A2928")

Q = 0.00166
S = Sheet(632, 611, Q, -1)
HC, BIG = np.array([506.0, 352.0]), 1.26
hd = lambda X, Y, x=0.0: S(HC[0] - 12 + (X - HC[0]) * BIG, HC[1] + 4 + (Y - HC[1]) * BIG, x * BIG)

TRUNK = Limb(S, [(552, 385, 58, 0, 52), (590, 378, 84, 0, 70), (640, 384, 88, 0, 80), (700, 398, 78, 0, 74), (755, 410, 68, 0, 64), (805, 418, 58, 0, 60), (842, 430, 42, 0, 44)], ref=(0, 0.2, 1.0))
MANE = Limb(S, [(544, 340, 62, 0, 60), (586, 298, 80, 0, 82), (640, 280, 80, 0, 90), (700, 304, 76, 0, 85), (758, 348, 64, 0, 70), (812, 402, 50, 0, 54), (858, 454, 35, 0, 37), (905, 491, 23, 0, 24), (940, 500, 15, 0, 17)], ref=(0, 0.2, 1.0))
FORE = Limb(S, [(646, 372, 56, 74, 36), (640, 420, 53, 90, 38), (640, 462, 45, 98, 38), (622, 505, 39, 102, 38), (606, 545, 34, 104, 36), (598, 572, 30, 105, 33)])
HIND = Limb(S, [(790, 416, 54, 52, 34), (786, 450, 54, 64, 40), (798, 486, 43, 74, 38), (828, 520, 30, 80, 31), (838, 552, 26, 82, 28), (832, 580, 26, 83, 28)])


def filings(b, name, rows, bone, seed, sides=5):
    """A coat of iron spikes in one mesh: rows of (root, way, length, half width, colours); each five-sided, thickest near
    its root and drawn straight to its point, its lower side darker."""
    Vs, Fs, Cs, at = [], [], [], 0; rs = np.random.RandomState(seed)
    for p, d, L, r, stops in rows:
        d = unit(*d); x, y = axes(d); P, C = [], []; h = rs.uniform(0, 6)
        for t, g in ((0.0, 0.8), (0.22, 1.0), (0.6, 0.62)):
            for j in range(sides):
                a = h + 2 * math.pi * j / sides; m = x * math.cos(a) + y * math.sin(a); P.append(p + d * L * t + m * r * g); C.append(ramp(np.array([t]), stops)[0] * (0.82 + 0.32 * m[2]) * (1.12 if j % 2 else 0.92))
        P.append(p + d * L); C.append(ramp(np.array([1.0]), stops)[0]); P.append(p - d * r * 0.4); C.append(srgb(stops[0][1]))
        n = sides; F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(2) for j in range(n)] + [[2 * n + j, 2 * n + (j + 1) % n, 3 * n] for j in range(n)] + [[(j + 1) % n, j, 3 * n + 1] for j in range(n)]
        V, F = outward((np.array(P), F)); Vs.append(V); Fs += [[q + at for q in f] for f in F]; Cs.append(np.array(C)); at += len(V)
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="metal")


class Side:
    """Places on the +X flank seen from the side, in the sheet's pixels; a mirrored piece takes them over to the other."""

    def __init__(self, tree, x=0.32):
        self.at = caster(tree, lambda u, v: (S(u, v) + np.array([x, 0, 0]), np.array([-1.0, 0, 0])))


def add_body(b):
    b.add("trunk", TRUNK.shape(seg=28), RUST, "body"); b.add("belly", ell(S(690, 440), (0.1, 0.17, 0.055)), RUST, "body")
    for nm, L, bone in (("fore", FORE, "leg{s}"), ("hind", HIND, "body")):
        b.add(nm, L.shape(seg=24), RUST, bone, mirror=True)
    paws(b, "forepaw", "leg{s}", RUST, CLAW, S(590, 611, 106), (0.069, 0.076, 0.04), toes=4, size=1.4); paws(b, "hindpaw", "body", RUST, CLAW, S(822, 611, 85), (0.054, 0.06, 0.033), toes=4, size=1.25)
    # rust in patches, grey iron between
    n = lambda P: np.sin(P[:, 0] * 31 + 2) * np.sin(P[:, 1] * 23 + P[:, 2] * 17) + 0.6 * np.sin(P[:, 2] * 41 - P[:, 1] * 29 + 1)
    on = ["trunk", "belly", "fore", "hind"]
    b.paint(lambda P: 0.8 * smoothstep(0.15, 0.5, n(P)), IRON, on=on); b.paint(lambda P: 0.6 * smoothstep(-0.5, -0.95, n(P)), RUSTL, on=on); b.paint(lambda P: 0.55 * smoothstep(0.3, 0.16, P[:, 2]) * (np.abs(P[:, 0]) < 0.12), RUSTD, on=["trunk", "belly"])


def add_mane_mass(b):
    b.add("mane", MANE.shape(seg=26), COAT, "body"); b.add("beard", ell(S(556, 424), (0.1, 0.074, 0.13), rot=(-8, 0, 0)), COAT, "body"); b.add("jowl", ell(S(538, 380), (0.112, 0.06, 0.09)), COAT, "body")


def add_tail(b):
    swing = lambda y: 0.9 * max(y - 0.34, 0) ** 1.5
    P = [S(X, Y) + (swing(S(X, Y)[1]), 0, 0) for X, Y in ((822, 432), (862, 474), (905, 503), (948, 505), (978, 484), (992, 452))]
    b.add("tail", tube(P, [0.062, 0.056, 0.044, 0.034, 0.0275, 0.025], seg=18), IRON, "tail")
    b.paint(lambda V: 0.8 * smoothstep(0.52, 0.58, V[:, 1]) * inside(np.sin(V[:, 2] * 60 + V[:, 0] * 40) - 0.2, 0.3), RUST, on=["tail"])
    e, d = P[-1], unit(*(P[-1] - P[-2])); x, y = axes(d); i = 0
    for r, n, L, w, up in ((0.0, 1, 0.105, 0.027, 0.0), (0.026, 5, 0.082, 0.023, -0.012), (0.036, 6, 0.058, 0.02, -0.036)):   # the clump of ore at its end
        for j in range(n):
            a = 2 * math.pi * (j + 0.4 * n) / n; m = x * math.cos(a) + y * math.sin(a); crystal(b, f"ore{i}", e + d * up + m * r * 0.5, unit(*(d + m * r * 17)), L * (1 + 0.12 * math.sin(i * 2.1)), w, "tail", i); i += 1


def crystal(b, name, p, d, L, r, bone, seed):
    """A blunt prism of ore, flat-faced, its end cut aslant."""
    rs = np.random.RandomState(seed); x, y = axes(d); P = []
    for t, g in ((-0.1, 0.7), (0.3, 1.0), (0.78, 0.86), (1.0, 0.3)):
        for j in range(5):
            a = 2 * math.pi * j / 5 + seed; P.append(p + d * L * (t + (0.09 * math.cos(a + 1) if t > 0.7 else 0)) + (x * math.cos(a) + y * math.sin(a)) * r * g * rs.uniform(0.9, 1.1))
    metal(b, name, hull(P, merge=4.0), ("#45464A", "#77797C", "#28292C"), bone)


def add_plates(b, tree):
    f, h, s = FORE.at(tree), HIND.at(tree), Side(tree).at; st = dict(mirror=True); rust = (RUST, RUSTL, RUSTD); k = 0
    def plate(nm, at, O, tones, lift, bone, fine):
        metal(b, nm, cutout(at, O, lift, 0.014, fine), tones, bone, **st)
    def rivet(at, u, v, bone, lift, r=0.0072):
        nonlocal k
        p = at(np.array([u]), np.array([v]), np.array([lift]))[0]; metal(b, f"rivet{k}", ell(p, (r, r, r), sub=2), rust if k % 2 else ("#6A6964", "#98968F", "#3A3937"), bone, **st); k += 1
    # the shoulder: a cap of rust, three lames of steel lapped under it, each stepped like the drawing's
    ff = lambda u, v, l: f(u, v, l).reshape(*np.shape(u), 3)
    U = np.linspace(4, 172, 27); step = 5.5 * smoothstep(74, 98, U) - 7.0 * np.exp(-((U - 100) / 20) ** 2)
    metal(b, "cap", hem(ff, U, np.full(27, 1.0), 15 - step, 0.0175, 0.02, 5), rust, "body", **st); rivet(f, 58, 9, "body", 0.019, 0.0105); rivet(f, 118, 9, "body", 0.019, 0.0105)
    for i in range(3):
        metal(b, f"lame{i}", hem(ff, U, 15.5 - step + 8.6 * i, 26.0 - step + 8.6 * i, 0.0215 - 0.003 * i, 0.02, 5), STEEL, "body", **st)
    # the flank: two riveted plates and a small one under the belly's edge
    plate("flank0", s, [(716, 386), (736, 380), (738, 434), (716, 428)], STEEL, 0.012, "body", 22); plate("flank1", s, [(742, 380), (764, 388), (760, 426), (748, 436), (741, 434)], STEEL, 0.012, "body", 22)
    for X, Y in ((727, 396), (726, 420), (752, 400)):
        rivet(s, X, Y, "body", 0.014)
    # the foreleg's greave, rust at its cuff, and the thigh's and the shank's plates with a wave of bright steel
    plate("greave", f, [(-62, 56), (-20, 50), (30, 53), (72, 60), (92, 72), (84, 90), (40, 95), (-10, 94), (-58, 92), (-74, 74)], STEEL, 0.0115, "leg{s}", 17); plate("cuff", f, [(-66, 88), (-10, 91), (40, 92), (100, 86), (108, 95), (40, 101), (-10, 100), (-72, 97)], rust, 0.0165, "leg{s}", 17)
    plate("greavewave", f, [(28, 60), (40, 60), (52, 70), (44, 78), (58, 88), (44, 88), (32, 78), (40, 70)], ("#8E9196", "#B4B7BB", "#5A5C62"), 0.0145, "leg{s}", 15); rivet(f, -30, 62, "leg{s}", 0.0135); rivet(f, -36, 82, "leg{s}", 0.0135); rivet(f, 72, 82, "leg{s}", 0.0135)
    plate("elbow", f, [(52, 32), (92, 28), (128, 34), (122, 46), (88, 50), (56, 45)], rust, 0.0115, "leg{s}", 17); rivet(f, 90, 39, "leg{s}", 0.014, 0.0105)
    plate("thigh", h, [(30, 14), (62, 6), (84, 14), (76, 30), (88, 42), (68, 56), (40, 50), (26, 32)], STEEL, 0.0115, "body", 17); plate("thigh2", h, [(100, 14), (128, 18), (134, 40), (112, 52), (98, 42), (106, 28)], STEEL, 0.0115, "body", 17); plate("thighwave", h, [(66, 12), (76, 13), (68, 28), (79, 41), (66, 51), (58, 47), (67, 40), (58, 28)], ("#8E9196", "#B4B7BB", "#5A5C62"), 0.0145, "body", 15)
    for u, v in ((38, 40), (116, 24), (116, 42)):
        rivet(h, u, v, "body", 0.0135)
    plate("shank", h, [(20, 72), (80, 68), (134, 74), (130, 90), (76, 94), (24, 90)], STEEL, 0.009, "body", 17)


def add_coat(b, tree):
    """The filings: rows over the mane from the face to the tail, the beard's, the cheeks' and the forearms'."""
    rs = np.random.RandomState(21); rows = []; C = S(505, 372)
    hue = lambda: RUSTY if rs.rand() < 0.27 else SPIKE
    g = [544, 586, 640, 700, 758, 812, 858, 905, 940]
    for i, X in enumerate((552, 576, 602, 628, 654, 680, 704, 728, 750, 772, 794, 816, 840, 864, 888, 912)):
        t = np.interp(X, g, np.arange(9)) / 8; fall = smoothstep(620, 860, X)
        for a in np.arange(-108, 109, 21.6 if X < 800 else 36) + (10.8 if i % 2 else 0):
            if abs(a) > 118:
                continue
            c, r = MANE.ring(math.radians(a + rs.uniform(-7, 7)), min(t + rs.uniform(-0.012, 0.012), 1)); n = unit(*r); flow = np.array([0, 1.0, 0.35 - 1.3 * fall]) - np.array([0, 0, 0.55]) * abs(n[0]) + np.array([0.35 * n[0], 0, 0]) * fall; flow = unit(*(flow - n * (n @ flow)))
            L = np.interp(X, [552, 640, 760, 860, 912], [0.15, 0.185, 0.16, 0.115, 0.075]) * rs.uniform(0.82, 1.18); rows.append((c + r * 0.9, n * np.interp(X, [552, 640, 760, 912], [1.0, 0.58, 0.38, 0.28]) + flow, L, 0.0165 * (0.7 + 0.3 * L / 0.17), hue()))
    for r, (R, z, n, L) in enumerate(((0.082, 0.0, 11, 0.12), (0.096, -0.055, 11, 0.135), (0.09, -0.115, 9, 0.125))):        # the beard, down the breast
        for j in range(n):
            a = math.radians(-104 + 208 * (j + 0.5 * (r % 2)) / (n - 0.5)); m = np.array([math.sin(a), -math.cos(a) * 0.72, 0]); p = S(556, 402) + m * R * 1.05 + (0, 0, z); rows.append((p, m * 0.42 + np.array([0, 0.12, -1.0]), L * rs.uniform(0.85, 1.15), 0.0155, hue()))
    for j in range(13):                                                     # round the face, combed back from it
        a = math.radians(-122 + 244 * j / 12); m = np.array([math.sin(a), 0, math.cos(a)]); p = S(526, 362) + m * (0.098, 0, 0.1); rows.append((p, m * 0.8 + np.array([0, 0.62, 0.0]), 0.105 * rs.uniform(0.85, 1.15), 0.0145, hue()))
    filings(b, "coat", rows, "body", 5)
    for s, side in ((1, "R"), (-1, "L")):                                     # the forearms' own, up and back from the shin
        rows = []
        for i, v in enumerate((56, 66, 76, 86)):
            for a in (128, 156, 184, 212):
                c, r = FORE.ring(math.radians(a + 8 * (i % 2)), v / 100); p = (c + r * 0.85) * (s, 1, 1); rows.append((p, (unit(*r) * 0.6 + np.array([0.1, 0.55, 0.72])) * (s, 1, 1), 0.095 * rs.uniform(0.8, 1.2), 0.0125, hue()))
        filings(b, "cuffcoat" + side, rows, "leg" + side, 7)


def add_head(b):
    h = "head"
    b.add("skull", ell(hd(508, 336), (0.078, 0.084, 0.07)), FACE, h); b.add("snout", tube([hd(500, 350), hd(482, 356), hd(466, 366)], [0.066, 0.055, 0.041]), FACE, h)
    b.add("nosepad", ell(hd(460, 366), (0.038, 0.022, 0.024)), FACE, h); b.add("cheek", ell(hd(502, 366, 24), (0.036, 0.05, 0.042)), FACE, h, mirror=True)
    b.add("jaw", tube([hd(520, 392), hd(494, 400), hd(470, 404)], [0.06, 0.057, 0.045]), FACE, h); b.add("chin", ell(hd(466, 408), (0.053, 0.032, 0.033)), FACE, h); b.add("jawside", tube([hd(518, 382, 30), hd(494, 392, 24), hd(472, 396, 18)], [0.03, 0.026, 0.017]), FACE, h, mirror=True)
    b.add("brow", tube([hd(472, 344, 5), hd(478, 332, 17), hd(492, 324, 31), hd(508, 326, 37)], [0.0145, 0.0195, 0.0185, 0.011]), FACE, h, mirror=True); b.add("browmid", tube([hd(466, 350), hd(478, 330), hd(496, 314)], [0.0135, 0.02, 0.024]), FACE, h)
    b.add("under", tube([hd(480, 362, 16), hd(496, 362, 30), hd(512, 352, 38)], [0.0085, 0.0115, 0.008]), FACE, h, mirror=True)
    m = lambda P: P * np.where(P[:, :1] < 0, -1, 1) ** np.array([1, 0, 0])
    # the hollows of eye and nostril, the face's planes
    b.paint(lambda P: 0.7 * smoothstep(0.35, 0.9, np.sin(P[:, 2] * 88 + 3 * np.sin(P[:, 1] * 40))) * (P[:, 2] > 0.3), FACED, on=["browmid", "skull"]); b.paint(lambda P: 0.55 * smoothstep(-0.2, -0.32, P[:, 1]) * smoothstep(0.36, 0.44, P[:, 2]), FACEL, on=["snout", "brow", "browmid", "nosepad"])
    b.paint(lambda P: 0.45 * smoothstep(hd(480, 388)[2], hd(480, 402)[2], P[:, 2]), IRON, on=["jaw", "chin", "jawside"])
    b.paint(lambda P: 0.95 * inside(np.linalg.norm((m(P) - hd(485, 347, 24)) / (0.034, 0.034, 0.021), axis=1) - 1, 0.3), "#1C1914", on=["snout", "skull", "cheek", "brow", "under", "browmid"])


def add_face(b, tree):
    st = dict(fuse=False, mirror=True, surface="skin")
    for s, side in ((1, "R"), (-1, "L")):
        n = so.Face(tree, hd(452, 366, 11), (0.35, -1, 0.05), s); b.add("nostril" + side, cutout(n.at, [(-0.009, 0.004), (0.002, 0.01), (0.015, 0.007), (0.021, -0.004), (0.014, -0.011), (0.004, -0.005), (-0.006, -0.004)], 0.0052, 0.008, 0.007), "#15120F", "head", fuse=False, surface="skin")
    lip = [hd(500, 400, 40), hd(488, 392, 35), hd(474, 385, 26), hd(461, 381, 14), hd(454, 380, 0)]; lip = spline(lip + [p * (-1, 1, 1) for p in lip[-2::-1]], n=41)
    on = [np.array(q[0]) + np.array(q[1]) * 0.0012 for q in (tree.find_nearest(Vector(p)) for p in lip)]; on = np.array(on); on[1:-1] = (on[:-2] + on[1:-1] * 2 + on[2:]) / 4
    b.add("lipline", outward(tube(on, 0.0062 * np.interp(np.linspace(0, 1, 41), [0, 0.15, 0.85, 1], [0.15, 1, 1, 0.15]), seg=8, per=1)), "#1E1A15", "head", fuse=False, surface="skin")
    tusk = lambda nm, P, r: lobe(b, nm, P, [r, r * 0.95, r * 0.6, 0.0014], ("#B9AE94", "#978C74", "#5F5747"), "head", seg=8, n=10, mirror=True)
    tusk("tusk", [hd(470, 396, 22), hd(464, 388, 24), hd(464, 376, 24), hd(467, 365, 22)], 0.0165); tusk("tooth", [hd(486, 392, 30), hd(481, 386, 32), hd(481, 379, 32)], 0.0095)
    lobe(b, "browplate", [hd(464, 350, 4), hd(471, 338, 14), hd(482, 327, 28), hd(499, 323, 40), hd(512, 328, 45)], [0.007, 0.0155, 0.0185, 0.0145, 0.002], (FACEL, FACE, FACED), "head", axis=(0.3, -0.7, 0.65), f=0.7, seg=10, n=16, mirror=True)
    lobe(b, "ear", [hd(518, 334, 34), hd(524, 326, 54), hd(534, 320, 76), hd(540, 316, 90)], [0.02, 0.027, 0.018, 0.0015], (FACEL, FACE, FACED), "head", axis=(0.25, -0.9, 0.2), f=0.45, seg=10, n=14, mirror=True)
    lobe(b, "earin", [hd(516, 334, 40), hd(521, 327, 55), hd(530, 321, 74)], [0.008, 0.0155, 0.002], ("#4B3A2C", "#3A2E25", "#2A221C"), "head", axis=(0.25, -0.9, 0.2), f=0.62, seg=9, n=10, mirror=True)


HORN = [hd(508, 334, 12), hd(500, 318, 23), hd(490, 302, 40), hd(481, 276, 62), hd(486, 246, 66), hd(502, 220, 54), hd(511, 196, 49), hd(506, 172, 55), hd(492, 152, 64)]
HORN_R = [0.03, 0.043, 0.05, 0.049, 0.042, 0.034, 0.0255, 0.016, 0.003]


def add_horns(b):
    """Two horns of fused sand, twisted like rope, a thread of charge lying in a furrow of each and leaping its bend."""
    wood(b, "horn", HORN, HORN_R, "head", ridges=3, twist=11.0, seg=30, per=7, mirror=True, tones=SAND, seed=3)
    L = spline(HORN, n=90); R = np.interp(np.linspace(0, 1, 90), np.linspace(0, 1, len(HORN_R)), HORN_R)
    for i, (t0, t1, a0, turn) in enumerate(((0.2, 0.52, -0.9, 1.2), (0.55, 0.83, -1.9, 1.5))):
        rs = np.random.RandomState(12 + i); P = []; T = np.gradient(L, axis=0)
        for q in np.linspace(t0, t1, 9):
            j = int(q * 89); d = unit(*T[j]); x = unit(*np.cross(d, (0, 1.0, 0))); y = np.cross(d, x); a = a0 + turn * (q - t0) / (t1 - t0) + rs.uniform(-0.26, 0.26); m = x * math.cos(a) + y * math.sin(a); m = m if m @ np.array([0.3, -1, 0]) > -0.2 else -m; P.append(L[j] + m * (R[j] * 1.0 + 0.002))
        D = [P[0]] + [q for a, c in zip(P, P[1:]) for q in (a + (c - a) * 0.5, c)]
        b.add(f"charge{i}", outward(tube(D, [0.0036] * (len(D) - 1) + [0.001], seg=6, per=1)), "#F6E04A", "head", fuse=False, mirror=True, glow=(0.95, 0.8, 0.2), surface="skin")


def lodestatic(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_body(b); tree = b.skin(0.0095)                                      # the plates are cast before mane and tail stand in their way
    add_plates(b, tree); add_mane_mass(b); add_tail(b); add_head(b); tree = b.skin(0.0095); add_face(b, tree); add_coat(b, tree); add_horns(b)
    ob = build_worn(b, ("cap", "lame", "rivet0", "rivet1"), voxel=0.0095, smooth=3, band=0.005, wband=0.04)
    import bpy
    from mathutils.bvhtree import BVHTree
    P, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(P.tolist(), F)
    almond = [(-1.0, -0.5), (-0.4, -0.02), (0.3, 0.5), (0.95, 0.82), (1.05, 0.2), (0.62, -0.55), (-0.1, -0.88), (-0.7, -0.82)]
    lit = lambda u, v: ramp(np.clip(np.hypot(u - 0.05, v + 0.1), 0, 1), [(0, "#FDFBB0"), (0.45, EYE), (1, "#CFC42C")])
    eyes_of(b, skin, hd(480, 348, 23), (0.55, -0.83, 0.1), (0.0265, 0.0185), almond, [(None, lit, EYE)], "#0F0D0A", brow=(0.05, 0.6), line=0.36, head="head", rim=1.3, shut="#A89C3A", fine=0.012)
    for o in bpy.data.objects:                                              # the head's joint lies far behind the face, the tail's far before its root
        if o.type == "MESH":
            eased(o, "head", "body", 0.62); eased(o, "tail", "body", 0.42)
    k.export(out)


if __name__ == "__main__":
    lodestatic(*args())
