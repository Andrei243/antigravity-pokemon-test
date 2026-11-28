# Dochita sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dochita.py -- <the export's Dochita.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10205-Dochita.jpg) and brief (CP-dex-4-folk-and-
# legends, 205): a small round bundle of sheepskin coats. A white hood of fleece over the top and sides, a cream
# lining round a small pale-blue face with two large dark eyes and a little blue nose, a cream muffler over its chin,
# a broad white scarf of fleece from the hood's left side down across the chest to the right hand; under it tiers of
# cream coats, each hem scalloped and hung with small pale-blue icicles nearly to the ground; a big cream sleeve on
# the left, a cream mitten on the right holding a grey-brown shepherd's crook hooked outward, frost and an icicle on
# the hook; two small pale-blue feet peeking out under the lowest hem.
# Reference ratios (the picture, its height 0.53 here): the bundle 0.87 of the height wide; the face window 0.27 of
# the height wide, its middle at 0.69 of the height; the eyes 0.047 of the height across, their middles 0.155 apart;
# the crook 0.80 of the height tall; the lowest hem 0.07 of the height over the ground.
#
# Written to be grown from (babadochia.py imports it with sibling("dochita")): the frame is a namespace scaled by S,
# and the coats, the hood, the scarf, the icicles, the feet, the sleeves and the crook are functions of it; the face
# is the species' own; the build is under __main__.
import os, sys, math
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, unit, eye_look, args, outward, polygon

# --- the line's colours (sampled from the pictures) ----------------------------------------------------------------
HOOD, HOOD_SHADE = "#EEF3F8", "#D6E1EC"          # the white fleece, bluish in its folds
CREAM, CREAM_PALE, CREAM_LOW = "#E3D8BC", "#F1EBDA", "#E9E2CF"       # the cream coats, two tones to part the tiers
GREY = "#BEC1C8"
CREAM_SHADE = "#CBBE9C"                          # the crease under each hem
SKIN, SKIN_DARK = "#C9D9F0", "#9FB5DE"           # the pale-blue face, its nose
ICE, ICE_PALE = "#A9D6F0", "#D2ECF8"
WOOD, WOOD_DARK = "#958672", "#6E6152"
FROST = "#F4F8FB"
FOOT = "#BCCDEB"
EYE_RIM, EYE_DARK = srgb("#2E4468"), srgb("#111A2A")
GLINT = srgb("#FFFFFF")
SHUT_LINE = srgb("#4E5F86")


def on_ell(c, r, d):
    """The point of an ellipsoid (centre c, radii r, unturned) along the direction d from its centre, and its normal."""
    d = unit(*d)
    c, r = np.array(c, float), np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def frame(S=1.0):
    """Dochita's frame at S = 1 (joints: body (0, 0, 0.25), head (0, -0.06, 0.29), arms (+-0.161, -0.03, 0.26),
    legs (+-0.07, 0, 0.06)); every length is multiplied by S, so a grown frame starts from it."""
    F = SimpleNamespace(S=S)
    v = lambda *a: np.array(a, float) * S
    F.CORE, F.CORE_R = v(0, 0.01, 0.23), v(0.165, 0.155, 0.205)
    F.HOOD, F.HOOD_R = v(0, 0.04, 0.37), v(0.2, 0.18, 0.15)
    F.FACE, F.FACE_R = v(0, -0.168, 0.362), v(0.076, 0.048, 0.062)
    F.WINDOW = v(0, -0.16, 0.36)                  # the middle of the hood's opening
    F.RIM_R, F.LINING_R = 0.122 * S, 0.088 * S     # how far the hood's rim and the lining stand round it
    # the tiers of coats: (height of the hem, radii of the ring the puffs stand on, the puffs' size, colour)
    F.TIERS = [(0.215 * S, (0.168 * S, 0.152 * S), 0.064 * S, CREAM_PALE, 12),
               (0.135 * S, (0.172 * S, 0.155 * S), 0.066 * S, CREAM, 12),
               (0.068 * S, (0.162 * S, 0.148 * S), 0.06 * S, CREAM_LOW, 13)]
    F.SCARF = [v(-0.175, -0.06, 0.43), v(-0.16, -0.15, 0.33), v(-0.07, -0.205, 0.265), v(0.05, -0.215, 0.235),
               v(0.155, -0.16, 0.215), v(0.215, -0.07, 0.205)]
    F.SCARF_R = 0.056 * S
    F.SCARF_BACK = [v(-0.16, 0.05, 0.43), v(-0.15, 0.16, 0.37), v(-0.12, 0.2, 0.28), v(-0.1, 0.21, 0.19)]
    F.LEG_X, F.FOOT_R = 0.07 * S, v(0.036, 0.046, 0.025)
    F.SLEEVE, F.SLEEVE_R = v(-0.182, -0.075, 0.2), v(0.066, 0.062, 0.072)
    F.MITTEN, F.MITTEN_R = v(0.215, -0.135, 0.235), v(0.045, 0.045, 0.048)
    F.STAFF_X, F.STAFF_Y, F.STAFF_TOP, F.STAFF_R = 0.245 * S, -0.15 * S, 0.43 * S, 0.0115 * S
    F.HOOK = 0.04 * S
    F.ICICLE = (0.0105 * S, 0.042 * S, 0.066 * S)    # root radius, shortest, longest
    F.EYE_D = unit(0.4, -0.84, 0.2)
    F.EYE_HALF = (0.025 * S, 0.027 * S)
    F.VOXEL = 0.0062 * S
    return F


# --- the parts -------------------------------------------------------------------------------------------------------
def puffs_on(k, name, pts, size, col, bone, seed=0, flat=0.85):
    """Round puffs of fleece along a list of points (a scarf, a rim), their size jittered."""
    rs = np.random.RandomState(seed)
    for i, p in enumerate(pts):
        s = size * rs.uniform(0.88, 1.12)
        k.add(f"{name}{i}", ell(p, (s, s, s * flat), sub=3), col, bone)


def path(pts, n):
    """n points along a smooth curve through pts."""
    p = np.array(pts, float)
    ext = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out_ = []
    segs = len(p) - 1
    for s in np.linspace(0, segs, n):
        i = min(int(s), segs - 1); t = s - i
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        out_.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                           + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.array(out_)


def icicle(k, name, top, length, r, bone="body", col=ICE):
    """A small hanging icicle: a loose cone from top straight down, its root sunk in the fleece."""
    length = min(length, top[2] - 0.003)
    prof = [(0.0, -0.3 * r), (r, 0.0), (0.92 * r, 0.25 * length), (0.55 * r, 0.62 * length), (0.0, length)]
    k.add(name, lathe(top, (0, 0, -1.0), prof, seg=12), col, bone, fuse=False, surface="shell")


def coats(k, F, tiers=None, icicles=True, skip_front=None, seed=5):
    """The tiers of coats round the core: each hem a ring of long puffs lying along it, the ones below standing
    out a little less, icicles hanging under the puffs of the lowest hem and some of the next."""
    rs = np.random.RandomState(seed)
    tiers = F.TIERS if tiers is None else tiers
    k.add("core", ell(F.CORE, F.CORE_R), CREAM, "body")
    n_ice = 0
    for t, (z, (rx, ry), size, col, n) in enumerate(tiers):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (t % 2) + rs.uniform(-0.12, 0.12)) / n
            if skip_front is not None and skip_front(a, t):
                continue
            dx, dy = math.sin(a), -math.cos(a)            # a = 0 is the front (-Y)
            s = size * rs.uniform(0.85, 1.18)
            wave = size * 0.22 * math.sin(3 * a + t * 1.7) + rs.uniform(-0.12, 0.12) * size
            c = np.array([dx * rx, dy * ry + F.CORE[1], z + size * 0.25 + wave])
            yaw = math.degrees(math.atan2(dy * rx, dx * ry)) + 90
            k.add(f"coat{t}_{i}", ell(c, (s * 1.2, s * 1.0, s * 0.92), rot=(rs.uniform(-12, 12), 0, yaw), sub=3),
                  col, "body")
            last = t == len(tiers) - 1
            if icicles and (last or (t == len(tiers) - 2 and i % 2 == 0)):
                r0, lo, hi = F.ICICLE
                top = c + np.array([dx * s * 0.35, dy * s * 0.35, -s * 0.55])
                icicle(k, f"ice{n_ice}", top, rs.uniform(lo, hi), r0 * rs.uniform(0.85, 1.1),
                       col=ICE if n_ice % 3 else ICE_PALE)
                n_ice += 1


def hood(k, F, seed=11):
    """The white hood of fleece over the top, the back and the sides, its rim of puffs standing round the face, a
    cream lining inside the rim."""
    rs = np.random.RandomState(seed)
    k.add("hood", ell(F.HOOD, F.HOOD_R), HOOD, "body")
    # puffs over the hood's top and back (a golden spiral, the front where the face is left out)
    golden = math.pi * (3 - math.sqrt(5)); j = 0
    n = 13
    for i in range(n):
        z = 1 - 1.55 * (i + 0.5) / n
        rr = math.sqrt(max(1 - z * z, 0))
        th = golden * i + rs.uniform(-0.2, 0.2)
        d = np.array([rr * math.cos(th), rr * math.sin(th), z])
        if d[1] < -0.45 and d[2] < 0.6:
            continue
        p = F.HOOD + d * F.HOOD_R
        nrm = unit(*(d / F.HOOD_R))
        s = 0.074 * F.S * rs.uniform(0.85, 1.15)
        k.add(f"hoodpuff{j}", ell(p + nrm * (s * -0.25), (s, s, s * 0.85), sub=3), HOOD, "body")
        j += 1
    # the rim round the face: top and sides (the muffler closes it below)
    W = F.WINDOW
    for i, a in enumerate(np.linspace(-115, 115, 7)):
        r = math.radians(a)
        p = W + np.array([math.sin(r) * F.RIM_R * 1.1, -0.035 * F.S + 0.012 * F.S * abs(math.sin(r)),
                          math.cos(r) * F.RIM_R * 0.92])
        s = 0.05 * F.S * rs.uniform(0.92, 1.08)
        k.add(f"rim{i}", ell(p, (s, s * 0.9, s), sub=3), HOOD, "head")
    for i, a in enumerate(np.linspace(-105, 105, 7)):
        r = math.radians(a)
        p = W + np.array([math.sin(r) * F.LINING_R * 1.08, -0.012 * F.S, math.cos(r) * F.LINING_R * 0.88])
        s = 0.036 * F.S
        k.add(f"lining{i}", ell(p, (s, s * 0.9, s), sub=3), CREAM, "head")


def scarf(k, F, n=9, seed=3, col=HOOD):
    """The broad white scarf of fleece from the hood's left side down across the chest to the right hand, and its
    other end hanging down the back from the left shoulder."""
    puffs_on(k, "scarf", path(F.SCARF, n), F.SCARF_R, col, "body", seed=seed)
    puffs_on(k, "scarfback", path(F.SCARF_BACK, 6), F.SCARF_R * 0.95, col, "body", seed=seed + 1)


def feet(k, F, col=FOOT, name="foot"):
    """Two small feet peeking out under the lowest hem."""
    k.add(name, ell((F.LEG_X, -0.055 * F.S, F.FOOT_R[2] * 1.02), F.FOOT_R), col, "leg{s}", mirror=True,
          surface="skin")


def sleeves(k, F, sleeve_col=CREAM, mitten_col=CREAM, ice=True):
    """The big sleeve on the left, the mitten on the right holding the crook."""
    k.add("sleeve", ell(F.SLEEVE, F.SLEEVE_R), sleeve_col, "armL")
    k.add("sleevecuff", ell(F.SLEEVE + np.array([0.01, -0.035, -0.02]) * F.S, F.SLEEVE_R * 0.6), sleeve_col, "armL")
    k.add("arm", ell(F.MITTEN + np.array([-0.02, 0.06, 0.03]) * F.S, F.MITTEN_R * 1.25), HOOD, "armR")
    k.add("mitten", ell(F.MITTEN, F.MITTEN_R), mitten_col, "armR")
    if ice:
        r0, lo, hi = F.ICICLE
        for i, dx in enumerate((-0.03, 0.02)):
            icicle(k, f"sleeveice{i}", F.SLEEVE + np.array([dx, -0.01, -0.06]) * F.S, (lo + hi) / 2, r0 * 0.9,
                   bone="armL")


def crook(k, F, bone="armR", seed=1):
    """The shepherd's crook in the right hand: a gnarled grey-brown shaft standing on the ground, its hook curled
    outward, frost on the hook's top and an icicle hanging from it."""
    rs = np.random.RandomState(seed)
    x, y, top, r, h = F.STAFF_X, F.STAFF_Y, F.STAFF_TOP, F.STAFF_R, F.HOOK
    pts = [(x + rs.uniform(-0.002, 0.002) * F.S, y, z) for z in np.linspace(r * 0.95, top - h * 0.6, 6)]
    pts += [(x + 0.002 * F.S, y, top - h * 0.15), (x + h * 0.45, y, top + h * 0.12), (x + h * 0.95, y, top - h * 0.05),
            (x + h * 1.05, y, top - h * 0.55)]
    radii = [r * f for f in (1.0, 0.98, 1.05, 0.95, 1.0, 0.97, 0.95, 0.92, 0.88, 0.84)]
    k.add("staff", outward(tube(pts, radii, seg=14, per=6)), WOOD, bone, fuse=False, surface="leather")
    for i, z in enumerate((0.3, 0.6)):
        k.add(f"knot{i}", outward(ell((x - r * 0.6, y, top * z), (r * 0.7, r * 0.7, r * 1.1), sub=2)), WOOD_DARK,
              bone, fuse=False, surface="leather")
    k.add("frost", outward(ell((x + h * 0.45, y, top + h * 0.12 + r * 0.7), (h * 0.55, r * 1.5, r * 1.1), sub=3)),
          FROST, bone, fuse=False, surface="shell")
    icicle(k, "hookice", (x + h * 1.0, y, top - h * 0.62), F.ICICLE[2] * 0.75, r * 0.85, bone=bone)
    icicle(k, "hookice2", (x + h * 0.15, y, top + h * 0.02), F.ICICLE[1] * 0.8, r * 0.75, bone=bone, col=ICE_PALE)


def shade_folds(k, F):
    for z, _, size, _, _ in F.TIERS[:-1]:
        k.paint(lambda P, z=z, size=size: inside(np.abs(P[:, 2] - z + size * 0.15) - size * 0.28, 0.012 * F.S) * 0.7, CREAM_SHADE,
                on=["coat", "core"])
    """A cool shade low on the hood where it meets the coats, so the hood reads apart from them."""
    k.paint(lambda P: inside(P[:, 2] - F.HOOD[2] + F.HOOD_R[2] * 0.5, 0.02 * F.S) * 0.6
            * inside(F.HOOD[2] - F.HOOD_R[2] * 1.1 - P[:, 2], 0.02 * F.S), HOOD_SHADE, on=["hood"])


# --- the eyes ----------------------------------------------------------------------------------------------------
def eye_open(u, v):
    """A large dark eye: a navy rim, a near-black middle, a big glint high and out and a small one low and in."""
    col = np.tile(EYE_RIM, (len(u), 1))
    col[np.hypot(u, v) < 0.72] = EYE_DARK
    col[np.hypot(u - 0.3, v - 0.34) < 0.27] = GLINT
    col[np.hypot(u + 0.3, v + 0.36) < 0.12] = GLINT
    return col


def eyes(k, F, centre, radii, d, half, lid, look=eye_open, cut=None, line=SHUT_LINE):
    E, N = on_ell(centre, radii, d)
    outline = (lambda th: min(1.0, cut(th))) if cut is not None else None
    def lay(state):
        k.decal(E, N, half, eye_look(state, look, srgb(lid), line, line=0.16), eps=0.0016, rings=20, segs=56,
                mirror=True, outline=outline)
    return lay


# --- Dochita -----------------------------------------------------------------------------------------------------
def dochita(src, out_path):
    F = frame()
    k = Kit(src, coat="fur")
    coats(k, F)
    hood(k, F)
    scarf(k, F)
    # the face peeking out of the hood, its little blue nose, the cream muffler over its chin
    k.add("face", ell(F.FACE, F.FACE_R), SKIN, "head", surface="skin")
    k.add("nose", ell(F.FACE + np.array([0, -0.041, -0.016]), (0.011, 0.008, 0.008)), SKIN_DARK, "head",
          surface="skin")
    k.add("muffler", ell((0.012, -0.185, 0.302), (0.085, 0.05, 0.038), rot=(0, -8, 0)), CREAM, "head")
    k.add("muffler2", ell((0.06, -0.19, 0.31), (0.045, 0.04, 0.035)), CREAM, "head")
    sleeves(k, F)
    feet(k, F)
    crook(k, F)
    shade_folds(k, F)
    k.paint(lambda P: inside(np.linalg.norm((P - F.FACE) / (F.FACE_R * 1.03), axis=1) - 1, 0.002)
            * inside(P[:, 1] + 0.17, 0.004) * inside(P[:, 2] - 0.322, 0.003), SKIN)
    k.build(voxel=F.VOXEL, smooth=4, band=0.004, wband=0.035)
    k.eye_states(eyes(k, F, F.FACE, F.FACE_R, F.EYE_D, F.EYE_HALF, SKIN))
    k.export(out_path)


if __name__ == "__main__":
    dochita(*args())
