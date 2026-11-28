# Sinistea-Carpathia sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sinisteacarpathia.py -- <the export's Sinistea-Carpathia.glb> <out.glb>
#
# Grown from Sinistea's script (sibling("sinistea")): its cup's profile, its rim and foot, its handle on -X and the drop
# over the rim on the +X front, its eyes' and mouth's places. What changes, from the project's own picture
# (11854-Carpathian-Sinistea.jpg) and its brief (CP-dex-5-forms.md, "271. Carpathian Sinistea: the linden cup"): the cup
# is glazed village earthenware, terracotta under an ochre-glazed rim and on its foot, a cream band round its belly
# edged by two wavy green lines with a row of brown dots inside each; on the cream two big brown spirals are its eyes,
# with a small brown smile under them and a brown swirl on each cheek; the tea is pale gold linden tea with a linden
# bract and a flower floating in it, and the drop over the rim is the same tea, greener, with a bract stuck in it and
# a flower hanging under it. The ghost's tea also wraps the handle's lower end (the base's little fist).
# Simplified for the game's size: the picture's brown dashes on the upper clay band and the fine green flicks between
# the spirals are left out; the tea ribbon that loops round the handle in the picture is a short band round its lower
# end (a ribbon outside the handle widened the cup past its cell).
# The skeleton: body (0, 0, 0.12) alone, the same as Sinistea's; everything is the body's.
# Written to be grown from: Polteageist-Carpathia imports the line's colours from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, eye_look, lathe, outward, slab, ring_band, args, sibling

si = sibling("sinistea")

# --- the line's colours, sampled from the picture -----------------------------------------------------------------
CLAY, CLAY_DARK = "#B65A3B", "#93432B"          # the terracotta glaze, and the foot's ring
CREAM = "#F2E5CC"                               # the painted band
BROWN = "#7E3520"                               # spirals, dots, the smile
GREEN = "#4C8A38"                               # the wavy lines
OCHRE = "#D3A83F"                               # the rim's glaze
TEA, GLEAM = "#D9C15A", "#F1E39A"               # the linden tea and its shine
TEA_GREEN = "#BFC96A"                           # the ghost's tea where it drips and wraps
LEAF, LEAF_DARK = "#93C05C", "#5E8F35"          # a linden bract
FLOWER, FLOWER_HEART = "#EEE07C", "#B9A63A"     # a linden flower

# --- the frame (the base's) ---------------------------------------------------------------------------------------
CUP, RIM_Z, RIM_R, TEA_Z = si.CUP, si.RIM_Z, si.RIM_R, si.TEA_Z
EYE_X, EYE_Z, EYE_HALF = 0.04, 0.118, (0.026, 0.035)
MOUTH_Z = 0.086
BAND_TOP, BAND_LOW = 0.161, 0.056               # the cream band's edges (the clay above and below)
WAVE_TOP, WAVE_LOW = 0.16, 0.071                # the wavy green lines
DOTS_TOP, DOTS_LOW = 0.152, 0.062               # the rows of brown dots
VOXEL = si.VOXEL


def spiral_look(ground, ink, turns=2, width=0.12, centre=0.17):
    """A spiral of `turns` turns from a solid middle out to the edge: the cup's eyes, and the pot's spirals."""
    g, k = srgb(ground), srgb(ink)
    pitch = (0.96 - centre) / turns
    def look(u, v):
        c = np.tile(g, (len(u), 1))
        rho = np.hypot(u, v)
        t = (np.arctan2(v, u) % (2 * math.pi)) / (2 * math.pi)
        best = np.full(len(u), 9.0)
        for turn in range(turns):
            r = centre + pitch * (t + turn)
            best = np.minimum(best, np.abs(rho - r))
        c[best < width] = k
        c[rho < centre + 0.02] = k
        return c
    return look


def wave(az, z0, amp=0.0045, n=7):
    return z0 + amp * np.sin(n * az)


def dots(az, z, P, z0, n=14, r=0.0042, phase=0.0):
    """A row of round dots round the cup at height z0, n of them, each of radius r on the surface."""
    rad = np.hypot(P[:, 0], P[:, 1])
    step = 2 * math.pi / n
    a = ((az + phase) % step) - step / 2
    return inside(np.hypot(a * rad, z - z0) - r, 0.0012)


# --- the parts ----------------------------------------------------------------------------------------------------
def cup(k):
    k.add("cup", si.cup_solid(CUP, TEA_Z), CLAY, "body")
    az = lambda P: np.arctan2(P[:, 0], -P[:, 1])
    rad = lambda P: np.hypot(P[:, 0], P[:, 1])
    side = lambda P: (rad(P) > np.interp(P[:, 2], [p[1] for p in CUP], [p[0] for p in CUP]) - 0.006)
    z = lambda P: P[:, 2]
    # the cream band round the belly
    k.paint(lambda P: inside(z(P) - BAND_TOP, 0.0015) * inside(BAND_LOW - z(P), 0.0015) * side(P), CREAM)
    # the two wavy green lines and the rows of brown dots inside them
    for z0 in (WAVE_TOP, WAVE_LOW):
        k.paint(lambda P, z0=z0: inside(np.abs(z(P) - wave(az(P), z0)) - 0.0028, 0.0011) * side(P), GREEN)
    k.paint(lambda P: dots(az(P), z(P), P, DOTS_TOP, phase=0.11) * side(P), BROWN)
    k.paint(lambda P: dots(az(P), z(P), P, DOTS_LOW, phase=0.33) * side(P), BROWN)
    # the tea, pale gold to the rim
    k.paint(lambda P: inside(TEA_Z - 0.004 - z(P), 0.0015) * inside(rad(P) - (RIM_R - 0.002), 0.0015), TEA)
    def gleam(u, v):
        c = np.tile(srgb(TEA), (len(u), 1))
        rho = np.hypot(u, v); ang = np.arctan2(v, u)
        c[(np.abs(rho - 0.52) < 0.09) & (ang > 0.35) & (ang < 2.4)] = srgb(GLEAM)
        return c
    k.decal((0, 0.006, TEA_Z), (0, 0, 1), (0.084, 0.084), gleam, up=(0, 1, 0), eps=0.0025, rings=16, segs=72)
    # the ochre rim and the clay foot
    k.add("rim", si.gold_ring((0, 0, RIM_Z), RIM_R + 0.004, 0.0062), OCHRE, "body", fuse=False, surface="shell")
    k.add("foot", lathe((0, 0, 0), (0, 0, 1), [(0.0, 0.009), (0.05, 0.009), (0.052, 0.016), (0.042, 0.022),
                                                (0.03, 0.032), (0.03, 0.046), (0.0, 0.046)], seg=56),
          CLAY, "body", fuse=False)
    k.add("footring", lathe((0, 0, 0), (0, 0, 1), [(0.0, 0.0), (0.055, 0.0), (0.058, 0.005), (0.056, 0.011),
                                                    (0.0, 0.011)], seg=56), CLAY_DARK, "body", fuse=False)


def handle(k):
    """The clay handle on -X, the base's loop run on into the cup's lower side; the tea wraps its lower end."""
    pts = [(-0.108, 0.004, 0.168), (-0.142, 0.004, 0.178), (-0.172, 0.004, 0.16), (-0.178, 0.004, 0.122),
           (-0.162, 0.004, 0.09), (-0.138, 0.004, 0.076), (-0.112, 0.004, 0.072), (-0.094, 0.004, 0.074)]
    k.add("handle", outward(tube(pts, [0.0095, 0.0095, 0.0095, 0.009, 0.0095, 0.0095, 0.0095, 0.0095])), CLAY,
          "body", fuse=False)
    # the tea's hand: a band of tea wound round the handle's lower bend
    k.add("teaband", ring_band((-0.15, 0.004, 0.082), (0.024, 0.0, -0.015), 0.0122, 0.016, thick=0.0056),
          TEA_GREEN, "body", fuse=False, surface="skin")


def bract(k, base, d, length, width, up=(0, 0, 1), name="bract"):
    """A linden bract: a long pointed leaf, a slab of the leaf's green with a darker midrib laid on its upper face."""
    d = unit(*d)
    up = np.array(up, float)
    across = np.cross(up, d); across /= np.linalg.norm(across)
    n = np.cross(d, across)
    out = [(t * length, width * math.sin(math.pi * t) ** 0.8 * (1 - 0.25 * t)) for t in np.linspace(0, 1, 9)]
    outline = out + [(a, -b) for a, b in out[-2:0:-1]]
    k.add(name, slab(outline, base, d, across, 0.0045), LEAF, "body", fuse=False, surface="leaf")
    rib = [np.array(base) + d * length * t + n * 0.0026 for t in (0.05, 0.85)]
    k.add(name + "rib", outward(tube(rib, [0.0018, 0.0012], seg=8)), LEAF_DARK, "body", fuse=False, surface="leaf")


def flower(k, c, r=0.0062, name="flower", up=(0, 0, 1)):
    """A linden flower: five round petals round a darker heart, small and loose."""
    up = unit(*up)
    a = np.cross(up, (0.0, 1.0, 0.0)) if abs(up[1]) < 0.9 else np.cross(up, (1.0, 0.0, 0.0))
    a /= np.linalg.norm(a); b = np.cross(up, a)
    c = np.array(c, float)
    for i in range(5):
        t = 2 * math.pi * i / 5
        p = c + (a * math.cos(t) + b * math.sin(t)) * r * 1.05
        k.add(f"{name}petal{i}", outward(ell(p, (r * 0.85, r * 0.85, r * 0.55), sub=2)), FLOWER, "body", fuse=False,
              surface="leaf")
    k.add(name + "heart", outward(ell(c + up * r * 0.35, (r * 0.6, r * 0.6, r * 0.5), sub=2)), FLOWER_HEART, "body",
          fuse=False, surface="leaf")


def drop(k):
    """The base's drop of tea over the rim on the +X front, a little larger, the tea's green, a bract stuck in it
    and a flower hanging under it on a short stalk."""
    a = 1.12
    r = si.radius_at(0.148) + 0.018
    c = np.array([r * math.sin(a), -r * math.cos(a), 0.148])
    def teardrop(V):
        V = V.copy()
        t = np.clip(V[:, 2], -1, 1)
        w = np.sqrt(np.clip(1 + t, 0, None)) * np.clip(1 - t, 0, None) ** 0.7 / 1.25
        V[:, 0] *= w; V[:, 1] *= w
        return V
    k.add("drop", outward(ell(c, (0.031, 0.024, 0.048), rot=(0, 0, math.degrees(a)), deform=teardrop)), TEA_GREEN,
          "body", fuse=False, surface="skin")
    top = np.array([0.098 * math.sin(a), -0.098 * math.cos(a), TEA_Z - 0.002])
    k.add("dropover", outward(tube([top, top + (0.013 * math.sin(a), -0.013 * math.cos(a), 0.009),
                                    c + (0, 0, 0.04)], [0.0095, 0.012, 0.012])), TEA_GREEN, "body", fuse=False,
          surface="skin")
    # the bract stuck in the drop's face, pointing down and out toward the front camera
    out_dir = np.array([math.sin(a), -math.cos(a), 0.0])
    face = c + out_dir * 0.021 + np.array([0, 0, 0.012])
    bract(k, face, out_dir * 0.35 + np.array([0.0, -0.25, -1.0]), 0.04, 0.0095, up=out_dir + np.array([0, -0.4, 0]),
          name="dropbract")
    # the flower hanging under the drop on a short stalk
    stalk_top = c + np.array([0.0, 0.0, -0.036])
    stalk_end = stalk_top + np.array([0.008, -0.01, -0.03])
    k.add("stalk", outward(tube([stalk_top, stalk_top + (0.004, -0.004, -0.016), stalk_end], [0.0034, 0.003, 0.003],
                                seg=10)), LEAF_DARK, "body", fuse=False, surface="leaf")
    flower(k, stalk_end + np.array([0.0, -0.004, -0.004]), r=0.0068, name="hangflower", up=(0.3, -0.9, -0.3))


def floaters(k):
    """A linden bract and a flower floating on the tea, the bract's tip lifted a little over the back of the rim."""
    bract(k, (-0.05, 0.03, TEA_Z + 0.002), (0.75, 0.35, 0.1), 0.06, 0.012, name="teabract")
    flower(k, (-0.012, -0.03, TEA_Z + 0.003), r=0.0075, name="teaflower")


def face(k):
    # the smile, brown on the cream
    def smile(u, v):
        c = np.tile(srgb(CREAM), (len(u), 1))
        line = -0.25 + 0.6 * u * u
        c[(np.abs(v - line) < 0.28) & (np.abs(u) < 0.9)] = srgb(BROWN)
        return c
    p, n = si.on_cup(0.0, MOUTH_Z)
    k.decal(p, n, (0.014, 0.0075), smile, eps=0.0022, rings=10, segs=56)
    # a brown swirl on each cheek, outside the eyes, thinner than the eyes' spirals
    for s in (1, -1):
        p, n = si.on_cup(0.088 * s, 0.114)
        look = si.curl_look(CREAM, BROWN, width=0.09)
        k.decal(p, n, (0.019, 0.019), look if s > 0 else (lambda u, v, f=look: f(-u, v)), eps=0.0022, rings=18, segs=64)
    # the pattern carried round the back: brown spirals and green curls on the cream
    for a, col, size in ((math.pi, BROWN, 0.026), (2.35, GREEN, 0.02), (-2.35, GREEN, 0.02), (1.95, BROWN, 0.022),
                         (-1.95, BROWN, 0.022)):
        r = si.radius_at(0.112)
        n = unit(math.sin(a), -math.cos(a), 0.0)
        p = np.array([r * math.sin(a), -r * math.cos(a), 0.112]) - n * 0.002
        k.decal(p, n, (size, size), si.curl_look(CREAM, col, width=0.1), eps=0.0022, rings=18, segs=64)


def spiral_eye(u, v):
    return spiral_look(CREAM, BROWN)(u, v)


def lay_eyes(k, state):
    for s in (1, -1):
        p, n = si.on_cup(EYE_X * s, EYE_Z)
        look = eye_look(state, spiral_eye, srgb(CREAM), srgb(BROWN), line=0.17)
        k.decal(p, n, EYE_HALF, look if s > 0 else (lambda u, v, f=look: f(-u, v)), eps=0.0022, rings=20, segs=56)


def board(k):
    """The game's board check: the four-corner sum, the true span and twice the reach from the origin at the
    board's 31.5 degrees, against the square."""
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    h = V[:, 2].max()
    w = V[:, 0].max() - V[:, 0].min(); l = V[:, 1].max() - V[:, 1].min()
    sq = 1.3 * max(h, 0.85 * max(w, l))
    corners = 0.853 * w + 0.522 * l
    spans, reach = [], 0.0
    for deg in (31.5, -31.5):
        t = math.radians(deg)
        x = V[:, 0] * math.cos(t) + V[:, 1] * math.sin(t)
        spans.append(x.max() - x.min()); reach = max(reach, 2 * np.abs(x).max())
    print(f"KIT: board: square {sq:.3f}, corners {corners:.3f} ({corners / sq:.2f}), span {max(spans):.3f} "
          f"({max(spans) / sq:.2f}), twice the reach {reach:.3f} ({reach / sq:.2f})")


def sinisteacarpathia(src, dst):
    k = Kit(src, coat="shell")
    cup(k)
    handle(k)
    drop(k)
    floaters(k)
    face(k)
    k.build(voxel=VOXEL, smooth=3, band=0.004, wband=0.03)
    board(k)
    k.eye_states(lambda st: lay_eyes(k, st))
    k.export(dst)


if __name__ == "__main__":
    sinisteacarpathia(*args())
