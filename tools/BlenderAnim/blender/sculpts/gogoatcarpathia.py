# Gogoat-Carpathia (the capra of the New Year's goat dance), grown from Gogoat's script (gogoat.py, imported as
# sibling("gogoat_first")) and its line's form (skiddocarpathia.py, sibling("skiddocarpathia")): Gogoat's body, legs, head,
# face, eye cut by its brow, beard, horns and fringe are built by a copy of gogoat() below with only what the form
# changes changed; the collar, the bells, the blanket of ribbons, the ribbon tail and the ribbon knots are Skiddo-
# Carpathia's own pieces, so the two read as one family.
#   blender --background --factory-startup --python sculpts/gogoatcarpathia.py -- <the export's Gogoat-Carpathia.glb> <out.glb>
#
# The form, from its picture (docs/art/reference/gemini/carpathia/11673-Carpathian-Gogoat.jpg) and its brief
# (CP-dex-5-forms.md, 258): the same big goat and great curled horns as Gogoat; its coat dark brown all over (no tan,
# no saddle); the green mane of leaves is a shaggy ruff of dark brown fur round the neck; the woven collar of
# Skiddo-Carpathia, larger, with its gold bells; over the back a long blanket of ribbons in red, yellow, green and blue
# hanging down the flanks, strands of beads draped over it and small round mirrors on it; a long tail of ribbons
# cascading down; the horns wrapped in red cloth with gold tinsel wound round them, ribbons hanging from the +X horn's
# tip; on the muzzle the wooden clacking jaw of the dance, a box painted in red and yellow with its seam, held by a red
# halter; dark grey legs, white socks, red-orange hooves; a brown eye (the picture's) where Gogoat's is red.
# Picture ratios: head 0.24 of the height (Gogoat's build 0.25), the jaw box 0.11 of the height deep and as wide as the
# muzzle (here 0.075 deep, 0.12 wide), horns over the head 0.25, the ribbon tail hanging to 0.25 of the height from the
# ground (here 0.2), the collar 0.15 of the height deep at the front (here 0.16).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, ring_band, outward, srgb, inside, unit, lumpy, axes, args, sibling

go = sibling("gogoat_first")
sc = sibling("skiddocarpathia")
sk, t, dl, lv = go.sk, go.t, go.dl, go.lv

BODY, HEADC, DARK, SOCK, HOOF = "#4E3E37", "#5C4A41", "#47444B", "#F0F1F3", "#D85A3A"
MANE1, MANE2 = "#3C302C", "#5A4840"
WHITE, NOSE, HORN, RIM = "#F6F4F0", "#5E6068", "#47434A", "#7E7C86"
IRIS = srgb("#8C6A46")
WOOD, WOODDARK, SEAM = "#C08F50", "#8A5E30", "#2E2420"
RED, YELLOW, GREEN, BLUE = sc.RED, sc.YELLOW, sc.GREEN, sc.BLUE
TINSEL, PEARL, SILVER, GOLD = "#E3B43E", "#EEE9DE", "#C9D2DC", sc.GOLD


def ruff(k, cores, rings, colours, bone="body", seed=3):
    """Gogoat's mane (sk.mane) as a shaggy ruff of fur: the same fused lumpy cores and rings of spikes, in fur."""
    for i, (c, r) in enumerate(cores):
        k.add(f"mane{i}", ell(c, r, deform=lumpy(5, 3, 0.12)), colours[0], bone, surface="fur")
    n = 0
    rs = np.random.RandomState(seed)
    for c, r, angles, L, W, T, droop in rings:
        c = np.array(c, float)
        for a in np.radians(angles):
            o = np.array([math.sin(a), -math.cos(a), 0.0])
            root = c + o * np.array([r[0], r[1], 0]) + (0, 0, rs.uniform(-0.006, 0.006))
            d = o + np.array([0, 0, -droop])
            side = np.cross(unit(*d), (0, 0, 1.0))
            sk.spike(k, f"tuft{n}", root, d, L * rs.uniform(0.88, 1.08), W, T, bone, colours[n % len(colours)],
                     side=side if np.linalg.norm(side) > 1e-3 else None, surface="fur")
            n += 1


def tinsel(k, name, P, radii, turns, r, bone="head", start=0.08, end=0.92):
    """Gold tinsel wound round a horn: a fluffy tube spiralling round its centre line."""
    P = np.array(P, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    pts, rad = [], []
    for j, q in enumerate(np.linspace(start, end, 64)):
        i = min(np.searchsorted(s, q, side="right") - 1, len(P) - 2)
        f = (q - s[i]) / (s[i + 1] - s[i])
        c = P[i] + (P[i + 1] - P[i]) * f
        hr = radii[i] + (radii[i + 1] - radii[i]) * f
        a, b = axes(P[i + 1] - P[i])
        th = 2 * math.pi * turns * q
        pts.append(c + (hr + r * 0.55) * (math.cos(th) * a + math.sin(th) * b))
        rad.append(r * (1.0 - 0.3 * q) * (1.08 if j % 2 else 0.93))
    k.add(name, outward(tube(pts, rad, seg=10, per=2)), TINSEL, bone, fuse=False, surface="metal")


def jaw_box(k, H, bone="head"):
    """The wooden clacking jaw of the goat dance over the muzzle: two boxes, a dark seam between, painted in red and
    yellow, held by a red halter round the snout and up the cheeks."""
    xw, yf, yb = 0.06, -0.38, -0.29
    zb, zm, zt = 0.404, 0.43, 0.47
    k.add("jawbox", hull([(sx * xw, y, z) for sx in (1, -1) for y in (yf, yb)
                          for z in (zb, zt + (0.004 if y > -0.33 else 0.0))]), WOOD, bone, fuse=False,
          surface="leather")
    # the clacking seam: a dark slot across the front and back along the sides a third of the way
    k.add("jawseam", hull([(sx * (xw + 0.002), y, z) for sx in (1, -1) for y in (yf - 0.002, yf + 0.03)
                           for z in (zm - 0.0035, zm + 0.0035)]), SEAM, bone, fuse=False, surface="leather")
    # the folk paint: on the front a red diamond over the seam and a yellow one under it, on each side a red
    # diamond with a yellow one in it over the seam and a yellow one under it, all standing a hair off the wood
    def diamond(name, c, ea, eb, n, a, b, col, mirror=False):
        c, ea, eb, n = (np.array(v, float) for v in (c, ea, eb, n))
        k.add(name, hull([c + ea * a, c - ea * a, c + eb * b, c - eb * b, c - n * 0.004]), col, bone, fuse=False,
              mirror=mirror, surface="leather")
    zu, zl = (zm + zt) / 2 + 0.002, (zb + zm) / 2
    diamond("jawF1", (0, yf - 0.0025, zu), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.016, 0.014, RED)
    diamond("jawF2", (0, yf - 0.0035, zu), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.007, 0.006, YELLOW)
    diamond("jawF3", (0, yf - 0.0025, zl), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.012, 0.0085, YELLOW)
    sy = (yf + yb) / 2 + 0.006
    diamond("jawS1", (xw + 0.0025, sy, zu), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.02, 0.014, RED, mirror=True)
    diamond("jawS2", (xw + 0.0035, sy, zu), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.009, 0.006, YELLOW, mirror=True)
    diamond("jawS3", (xw + 0.0025, sy, zl), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.016, 0.0085, YELLOW, mirror=True)
    # the halter: a red band round the snout behind the box, and a strap up each cheek under the eye
    k.add("halter", ring_band((0, -0.282, 0.478), (0, -1, 0.55), lambda v: 0.054 + 0.0 * v, 0.014, thick=0.004),
          RED, bone, fuse=False, surface="leather")
    k.add("cheek", hull([(0.052, -0.286, 0.47), (0.056, -0.286, 0.484), (0.074, -0.214, 0.5), (0.078, -0.214, 0.514),
                         (0.048, -0.284, 0.477), (0.07, -0.215, 0.507)]), RED, bone, fuse=False, mirror=True,
          surface="leather")


def strand(k, shapes, name, ys, zs, colours, r, bone="body"):
    """A strand of beads draped over the blanket on both flanks: (y, z) along its sag, bead colours in turn."""
    for i, (y, z) in enumerate(zip(ys, zs)):
        x = sc.surface_x(shapes, y, z) + r * 0.45
        k.add(f"{name}{i}", ell((x, y, z), (r, r, r), sub=2), colours[i % len(colours)], bone, fuse=False,
              mirror=True, surface="plastic")


def mirror_disc(k, shapes, name, y, z, r, bone="body"):
    """A small round mirror sewn on the blanket: a silver disc in a gold rim, facing out of the flank."""
    x = sc.surface_x(shapes, y, z)
    x2 = sc.surface_x(shapes, y, z + 0.02)
    n = unit(1, 0, (x - x2) / 0.02)
    c = np.array([x, y, z]) + n * 0.002
    k.add(name + "rim", lathe(c, n, [(0, -0.002), (1.28 * r, -0.002), (1.28 * r, 0.0035), (0, 0.0035)], seg=24),
          GOLD, bone, fuse=False, mirror=True, surface="metal")
    k.add(name, lathe(c, n, [(0, 0.0), (r, 0.0), (r, 0.0055), (0, 0.0055)], seg=24), SILVER, bone, fuse=False,
          mirror=True, surface="metal")


HPTS = [(0.026, -0.215, 0.585), (0.034, -0.2, 0.645), (0.05, -0.158, 0.69), (0.068, -0.1, 0.705),
        (0.088, -0.04, 0.69), (0.104, 0.008, 0.652), (0.112, 0.03, 0.612), (0.116, 0.034, 0.585)]
HRAD = [0.022, 0.021, 0.019, 0.017, 0.015, 0.013, 0.011, 0.0085]


def gogoat_carpathia(src, out_path):
    k = Kit(src, coat="fur")
    H = np.array([0, -0.23, 0.53])              # the head's middle (its bone is at 0, -0.162, 0.364)
    HR = np.array([0.071, 0.079, 0.075])
    B = np.array([0, 0.03, 0.3])                # the trunk's middle

    # --- Gogoat's trunk and legs, dark brown, no saddle; dark grey legs, white socks -------------------------------
    TRUNK = [ell(B, (0.108, 0.21, 0.11)), ell((0, 0.03, 0.235), (0.095, 0.18, 0.075)),
             ell((0, 0.17, 0.31), (0.108, 0.1, 0.11)), ell((0, -0.13, 0.31), (0.1, 0.1, 0.115)),
             ell((0.077, 0.17, 0.235), (0.056, 0.072, 0.09))]
    k.add("barrel", TRUNK[0], BODY, "body")
    k.add("belly", TRUNK[1], BODY, "body")
    k.add("rump", TRUNK[2], BODY, "body")
    k.add("chest", TRUNK[3], BODY, "body")
    k.add("shoulder", ell((0.075, -0.16, 0.225), (0.05, 0.06, 0.085)), BODY, "leg{s}", mirror=True)
    k.add("thigh", TRUNK[4], BODY, "hind{s}", mirror=True)
    dl.leg(k, "fore", 0.079, -0.162, 0.19, (0.042, 0.034, 0.03), "leg{s}", color=DARK, hoof=HOOF)
    dl.leg(k, "hind", 0.08, 0.175, 0.19, (0.044, 0.034, 0.03), "hind{s}", color=DARK, hoof=HOOF, knee=0.008)
    LEGS = lambda P: inside(np.abs(P[:, 0]) - 0.16, 0.004)
    k.paint(lambda P: inside(P[:, 2] - 0.15, 0.003) * LEGS(P), DARK)
    k.paint(lambda P: inside(P[:, 2] - 0.1, 0.0025) * LEGS(P), SOCK)

    # --- Gogoat's neck, head, muzzle, nose and ears ------------------------------------------------------------------
    k.add("neck", tube([(0, -0.15, 0.36), (0, -0.19, 0.46), (0, -0.205, 0.5)], [0.07, 0.062, 0.058]), BODY, "head")
    HEAD = ell(H, HR)
    k.add("head", HEAD, HEADC, "head")
    MUZ = ell(H + (0, -0.068, -0.046), (0.05, 0.062, 0.046), rot=(28, 0, 0))
    k.add("muzzle", MUZ, HEADC, "head")
    k.add("nose", outward(ell(H + (0, -0.12, -0.052), (0.032, 0.021, 0.028), rot=(-25, 0, 0))), NOSE, "head",
          fuse=False, surface="skin")
    k.add("ear", ell((0.072, -0.2, 0.575), (0.04, 0.014, 0.02), rot=(0, -20, 25)), HEADC, "ear{s}", mirror=True)

    FRONT = lambda P: (P[:, 1] < H[1] + 0.02) * (P[:, 2] > 0.38)
    z0 = H[2]
    FACE = t.mirrored([(0.0, z0 - 0.005), (0.03, z0 - 0.01), (0.06, z0 - 0.022), (0.085, z0 - 0.03),
                       (0.09, z0 - 0.06), (0.075, z0 - 0.11), (0.0, z0 - 0.13)])
    k.paint(lambda P: t.poly_mask(*t.round_about(P, H, HR[0]), FACE, edge=0.002) * FRONT(P), WHITE,
            on=["head", "muzzle"])

    for i, (x, L, d) in enumerate(((0.0, 0.075, (0, -0.2, -1)), (0.022, 0.06, (0.35, -0.15, -1)),
                                   (-0.022, 0.06, (-0.35, -0.15, -1)), (0.042, 0.045, (0.7, -0.1, -0.8)),
                                   (-0.042, 0.045, (-0.7, -0.1, -0.8)))):
        sk.spike(k, f"beard{i}", (x, -0.262 + 0.02 * abs(x) / 0.042, 0.465), d, L, 0.02, 0.009, "head", WHITE,
                 side=(1, 0, 0))

    # --- the wooden clacking jaw and its halter -----------------------------------------------------------------------
    jaw_box(k, H)

    # --- Gogoat's great horns, dark, wrapped in red cloth with gold tinsel wound round; ribbons from the +X tip -----
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        sk.horn(k, HPTS, HRAD, [], s, colour=HORN)
        P = [np.array(p) * m for p in HPTS]
        nm = "R" if s > 0 else "L"
        for j, i in enumerate((1, 3, 5)):
            ax = P[i + 1] - P[i - 1]
            k.add(f"wrap{nm}{j}", ring_band(P[i], ax, HRAD[i] + 0.0013, HRAD[i] * 1.5, thick=0.0045), RED, "head",
                  fuse=False, surface="cloth")
        tinsel(k, f"tinsel{nm}", P, HRAD, 2.5, 0.0088)
    tip = np.array(HPTS[6]) + (0.002, 0.0, -0.01)
    sc.hanging(k, "hornrib", tip, [((0.15, 0.2, -1), 0.1, 0.0095, RED), ((0.35, 0.05, -1), 0.085, 0.0095, YELLOW),
                                   ((0.1, -0.15, -1), 0.075, 0.0095, GREEN), ((0.3, 0.35, -1), 0.065, 0.0095, BLUE)])

    # --- the ruff of dark fur round the neck where Gogoat's mane of leaves is ---------------------------------------
    ruff(k, [((0, -0.17, 0.4), (0.112, 0.105, 0.13)), ((0, -0.13, 0.515), (0.085, 0.068, 0.07))],
         [((0, -0.17, 0.37), (0.112, 0.1), np.linspace(-115, 115, 10), 0.07, 0.032, 0.012, 0.6),
          ((0, -0.15, 0.47), (0.098, 0.083), np.linspace(-120, 120, 9), 0.062, 0.03, 0.012, 0.35),
          ((0, -0.07, 0.43), (0.075, 0.06), [-140, -110, 110, 140], 0.05, 0.028, 0.011, 0.6)],
         [MANE1, MANE2])

    # --- Skiddo-Carpathia's woven collar, larger, with its bells ------------------------------------------------------
    sc.collar(k, (0, -0.15, 0.31), (0, -0.5, 1), [(-0.03, 0.118, 0.016, BLUE), (-0.003, 0.112, 0.016, YELLOW),
                                                  (0.024, 0.105, 0.016, GREEN), (0.051, 0.097, 0.016, RED)],
              np.linspace(-125, 125, 11), bell_r=0.0135)

    # --- Gogoat's shaggy fringe in the dark brown ----------------------------------------------------------------------
    roots = [((0.09, y, 0.215), (0.55, 0, -1)) for y in np.linspace(-0.08, 0.2, 6)]
    roots += [((0.04, y, 0.165), (0.3, 0.1, -1)) for y in (-0.02, 0.07, 0.15)]
    roots += [((0.105, -0.16, 0.2), (0.8, -0.2, -0.8)), ((0.11, 0.17, 0.2), (0.8, 0.2, -0.8)),
              ((0.06, 0.26, 0.26), (0.4, 0.9, -0.6))]
    sk.fringe(k, roots, BODY, 0.065, 0.026, 0.011)

    # --- the blanket of ribbons over the back, beads draped over it and small mirrors on it ---------------------------
    sc.blanket(k, TRUNK, -0.05, 0.205, 8, 0.25, 0.016, 0.085, 1.0, 0.008, bell_r=0.0125,
               mask=lambda P: inside(P[:, 2] - 0.44, 0.003))
    for j, (za, sag) in enumerate(((0.385, 0.05), (0.345, 0.05))):
        ys = np.linspace(-0.035, 0.19, 12)
        zs = za - sag * np.sin(math.pi * (ys + 0.035) / 0.225) ** 1.2
        strand(k, TRUNK, f"bead{j}_", ys, zs, [PEARL, RED, PEARL, BLUE] if j else [PEARL, YELLOW, PEARL, GREEN],
               0.0085)
    for j, (y, z) in enumerate(((0.005, 0.33), (0.085, 0.3), (0.16, 0.33))):
        mirror_disc(k, TRUNK, f"glass{j}", y, z, 0.0145)

    # --- the tail: a long cascade of ribbons, up and back from the rump and hanging down, swept toward +X -----------
    sc.ribbon_tuft(k, (0, 0.235, 0.39), [((0.15, 0.6, 0.8), (0.25, 0.25, -1), 0.3, 0.011, BLUE),
                                         ((0.35, 0.55, 0.7), (0.45, 0.2, -1), 0.28, 0.011, YELLOW),
                                         ((-0.1, 0.7, 0.65), (-0.1, 0.25, -1), 0.29, 0.011, RED),
                                         ((0.3, 0.8, 0.5), (0.35, 0.3, -1), 0.27, 0.011, GREEN),
                                         ((0.08, 0.9, 0.45), (0.15, 0.35, -1), 0.26, 0.011, RED),
                                         ((0.5, 0.6, 0.55), (0.55, 0.15, -1), 0.24, 0.011, BLUE),
                                         ((-0.2, 0.7, 0.6), (-0.15, 0.2, -1), 0.25, 0.011, YELLOW),
                                         ((0.15, 0.85, 0.6), (0.2, 0.25, -1), 0.3, 0.011, GREEN)],
                   bells=(1, 4), rise=0.3, fall=0.75)

    # --- Gogoat's eye: the white patch outlined in grey, the eye cut by the brow, brown where Gogoat's is red ------
    de = unit(0.62, -0.74, 0.18)
    E = t.hit(HEAD, H + (0.04, -1, 0.012), (0, 1, 0))
    RIMC, WC = srgb(RIM), srgb(WHITE)
    def patch(u, v):
        c = np.tile(WC, (len(u), 1))
        c[np.hypot(u, v / 0.8) > 0.8] = RIMC
        return c
    k.decal(E + (0, 0, -0.002), de, (0.034, 0.024), patch, eps=0.004, rings=12, segs=56, mirror=True)

    cut = lv.brow_cut(0.22, 0.25)
    look = lv.angry_eye(cut, iris=IRIS, rim=0.8, iris_c=(-0.15, -0.12), iris_r=0.55, pupil_r=0.22)
    m = np.array([-1, 1, 1.0])
    INK = lv.INK

    def eyes(state):
        lk = go.eye_look(state, look, WC, INK, line=0.16)
        k.decal(E, de, (0.022, 0.017), lk, eps=0.0065, rings=20, segs=56, outline=cut)
        k.decal(E * m, de * m, (0.022, 0.017), lambda u, v: lk(-u, v), eps=0.0065, rings=20, segs=56,
                outline=lambda th: cut(math.pi - th))

    k.build(voxel=0.006, band=0.006, wband=0.05)
    k.eye_states(eyes)
    k.export(out_path)


if __name__ == "__main__":
    gogoat_carpathia(*args())
