# Porumbel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/porumbel.py -- <the export's Porumbel.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10215-Porumbel.jpg) and brief (CP-dex-4b-towns-more.md,
# "215. Porumbel: a city pigeon"): a plump little city pigeon in soft blue-grey, its round head nearly as wide as its
# body; a big round orange eye in a thin dark rim with a black pupil and a glint; a puffy pale cere over a short dark
# bill; two small pale tufts over the eyes; a ruff of iridescent feathers round the neck, green above and violet at
# its ragged lower edge, coming to a point on the chest; a pale grey belly; folded wings with two dark bars curving
# across; a short dark fan of a tail; short pink legs and toes with dark claws. The back carries the ruff and the
# wings' bars round, the tail fan swept a little to +X so both cameras see its face.
# The first of its line (Porumbel, Porumbor): its frame, colours, eyes, bill, ruff, wings and feet are here, built by
# porumbel(src, out, K, grown), and Porumbor grows from it through sibling("porumbel").
#
# Skeleton (Porumbel): root, body (0, 0, 0.17), wingL/R (-+0.075, 0, 0.2), tail (0, 0.11, 0.14),
# head (0, -0.045, 0.23), legL/R (-+0.035, -0.01, 0.08). Porumbor's is the same times 2.05.
import os, sys, math
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, slab, srgb, inside, unit, eye_look, args, sibling

g = sibling("pidgey")           # its helpers: spike, poly_mask, mirrored, pointed, hooked, legs

# --- the line's colours (sampled from the pictures) ---------------------------------------------------------------------
GREY, HEADC, BELLY, WINGC, BAR = "#8F97AC", "#8890A6", "#C7CBDB", "#99A1B5", "#4D5466"
TAILC, BILL, CERE = "#5E6578", "#3E4250", "#ECDDE0"
GREEN, GREEN_LT, VIOLET = "#34A374", "#5CC79A", "#8A5CC8"
FOOT, CLAW, TUFT = "#E79A9C", "#3A2E3A", "#BFC5D4"


# --- the frame: every place and size from the skeleton's joints, times K ------------------------------------------------
def frame(K=1.0, head=1.0):
    F = SimpleNamespace(K=K)
    s = lambda v: np.array(v, float) * K
    F.H = s((0, -0.042, 0.283))
    F.HR = s((0.074, 0.07, 0.066)) * head
    F.BODY = (s((0, 0.015, 0.135)), s((0.105, 0.128, 0.105)), (-8, 0, 0))
    F.BREAST = (s((0, -0.045, 0.15)), s((0.092, 0.08, 0.092)))
    F.NECK = (s((0, -0.03, 0.222)), s((0.08, 0.07, 0.056)))
    F.WING = ([s(p) for p in ((0.08, -0.03, 0.205), (0.102, 0.02, 0.17), (0.1, 0.09, 0.128), (0.066, 0.16, 0.105))],
              [r * K for r in (0.026, 0.05, 0.046, 0.012)], 0.34)
    F.WINGZ0 = 0.165 * K
    F.BARS = [(0.03 * K, 0.055 * K), (0.085 * K, 0.11 * K)]
    F.LEGX, F.LEGTOP, F.ANKLE, F.LEGY = 0.036 * K, 0.06 * K, 0.016 * K, -0.012 * K
    F.LEGR = (0.0135 * K, 0.012 * K)
    F.TOE, F.HEEL, F.TOER = 0.032 * K, 0.017 * K, 0.0072 * K
    F.TAILBASE = s((0, 0.125, 0.12))
    F.RUFF = (0.207 * K, 0.178 * K, 0.258 * K, 0.245 * K)      # its lower edge at the sides, its point, its top behind, in front
    F.VOXEL = 0.0034 * K
    bill_at(F)
    return F


def bill_at(F):
    """The bill and cere set on the head's front, whatever the head's size."""
    H, HR, K = F.H, F.HR, F.K
    fy = H[1] - HR[1]
    F.BILL = ((0, fy - 0.022 * K, H[2] - 0.014 * K), (0.015 * K, 0.028 * K, 0.011 * K), 12)
    F.BILLLOW = ((0, fy - 0.016 * K, H[2] - 0.029 * K), (0.011 * K, 0.02 * K, 0.0072 * K), -12)
    F.CERE = ((0, fy + 0.004 * K, H[2] + 0.004 * K), (0.024 * K, 0.018 * K, 0.018 * K))
    F.EYEDIR = unit(0.6, -0.74, 0.22)
    F.EYE = (0.021 * K, 0.021 * K)


def eye_centre(F):
    de = F.EYEDIR
    return F.H + de / np.linalg.norm(de / F.HR)


# --- the parts ----------------------------------------------------------------------------------------------------------
def body(k, F):
    c, r, rot = F.BODY
    k.add("body", ell(c, r, rot=rot), GREY, "body")
    k.add("breast", ell(*F.BREAST), GREY, "body")
    k.add("neck", ell(*F.NECK), HEADC, "head")
    k.add("head", ell(F.H, F.HR), HEADC, "head")


def belly(k, F):
    K = F.K
    k.paint(lambda P: inside(np.hypot(P[:, 0] / (0.078 * K), (P[:, 2] - 0.112 * K) / (0.08 * K)) - 1, 0.04)
            * inside(P[:, 1] + 0.03 * K, 0.008 * K), BELLY)


def ruff_lower(F, P):
    """The ruff's lower edge at each point: level at the sides and back, dropping to a point on the chest."""
    K = F.K
    lo, point = F.RUFF[0], F.RUFF[1]
    front = np.clip(-(P[:, 1] + 0.0) / (0.09 * K), 0, 1)
    v = np.clip(1 - np.abs(P[:, 0]) / getattr(F, "RUFFW", 0.06 * K), 0, 1)
    return lo - (lo - point) * v * front + 0.006 * K * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 9)


def ruff(k, F, locks=14):
    """The iridescent ruff: painted green with a violet lower edge, and thick short locks hanging from that edge."""
    K = F.K
    top = lambda P: F.RUFF[3] + (F.RUFF[2] - F.RUFF[3]) * np.clip((P[:, 1] + 0.02 * K) / (0.06 * K), 0, 1)
    band = lambda P: inside(ruff_lower(F, P) - P[:, 2], 0.002) * inside(P[:, 2] - top(P), 0.004)
    k.paint(band, GREEN)
    k.paint(lambda P: band(P) * inside(P[:, 2] - ruff_lower(F, P) - 0.028 * K, 0.004)
            * inside(np.abs(np.sin(np.arctan2(P[:, 0], P[:, 1]) * 9)) - 0.35, 0.12), GREEN_LT)
    k.paint(lambda P: inside(ruff_lower(F, P) - P[:, 2], 0.002) * inside(P[:, 2] - ruff_lower(F, P) - 0.013 * K, 0.002),
            VIOLET)
    cx, cy = 0.0, -0.025 * K
    for i in range(locks):
        a = 2 * math.pi * (i + 0.5) / locks
        dx, dy = math.sin(a), -math.cos(a)            # a = 0 the front
        rad = 0.082 * K if dy > -0.3 else 0.09 * K
        P = np.array([[cx + dx * rad, cy + dy * rad, 0.0]])
        z = float(ruff_lower(F, P)[0]) + 0.006 * K
        base = np.array([cx + dx * rad * 0.82, cy + dy * rad * 0.82, z + 0.004 * K])
        tip = base + np.array([dx * 0.016 * K, dy * 0.016 * K, -0.022 * K])
        col = VIOLET if i % 2 else GREEN
        k.add("lock", g.spike(base, tip, 0.026 * K, 0.011 * K, side=(math.cos(a), math.sin(a), 0)), col, "head",
              fuse=False, surface="fur")


def wings(k, F, colour=WINGC, bar=BAR):
    pts, radii, f = F.WING
    k.add("wing", blade(pts, radii, (1, 0, 0), f), colour, "wing{s}", mirror=True)
    z0 = F.WINGZ0
    t = lambda P: P[:, 1] + 0.45 * (P[:, 2] - z0) + 0.004 * F.K * np.sin(P[:, 2] * math.pi / (0.03 * F.K))
    for a, b in F.BARS:
        k.paint(lambda P, a=a, b=b: inside(a - t(P), 0.002) * inside(t(P) - b, 0.002), bar, on=["wing"])


def bill(k, F):
    c, r, tilt = F.BILL
    k.add("bill", ell(c, r, rot=(tilt, 0, 0), deform=g.hooked), BILL, "head", fuse=False, surface="shell")
    c, r, tilt = F.BILLLOW
    k.add("billlow", ell(c, r, rot=(tilt, 0, 0), deform=g.pointed), BILL, "head", fuse=False, surface="shell")
    k.add("cere", ell(*F.CERE), CERE, "head", fuse=False, surface="skin")


def tufts(k, F, colour=TUFT):
    """Two small pale tufts over each eye."""
    E = eye_centre(F)
    K = F.K
    for s in (1, -1):
        e = E * np.array([s, 1, 1])
        for j, (dx, dz) in enumerate(((0.006, 0.0), (-0.008, -0.002))):
            base = e + np.array([s * dx * K, 0.004 * K, 0.022 * K + dz * K])
            tip = base + np.array([s * 0.01 * K, 0.014 * K, 0.006 * K])
            k.add("tuft", g.spike(base, tip, 0.014 * K, 0.008 * K, side=(1, 0, 0)), colour, "head", fuse=False)


def tail(k, F, feathers, pitch=22, thick=0.011):
    """A fan of flat feathers from the rump, raised a little, swept toward +X."""
    base = F.TAILBASE
    p = math.radians(pitch)
    for i, (yaw, ln, w, col) in enumerate(feathers):
        y = math.radians(yaw)
        d = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)])
        side = np.array([math.cos(y), -math.sin(y), 0])
        r = math.radians(1.2 * yaw)
        side = side * math.cos(r) - np.array([0, 0, 1.0]) * math.sin(r)
        half = [(0.0, w * 0.32), (ln * 0.35, w * 0.5), (ln * 0.8, w * 0.48), (ln, w * 0.2), (ln * 1.02, 0.0)]
        out = half + [(a, -h) for a, h in half[::-1][1:-1]]
        k.add(f"tail{i}", slab(out, base + np.array([math.sin(y) * 0.01 * F.K, 0, 0]), d, side, thick * F.K),
              col, "tail", fuse=False, surface="fur")


def legs(k, F):
    g.legs(k, F, foot=FOOT, claw=CLAW)


# --- the eyes -----------------------------------------------------------------------------------------------------------
WHITEC, INK, PUP, IRIS = np.array([1.0, 1.0, 1.0]), srgb("#24222C"), srgb("#14121A"), srgb("#F0891E")


def eye_open(u, v):
    r = np.hypot(u, v)
    c = np.tile(IRIS, (len(u), 1))
    c[r > 0.84] = INK
    c[np.hypot(u + 0.12, v + 0.02) < 0.46] = PUP
    c[np.hypot(u - 0.08, v - 0.28) < 0.16] = WHITEC
    return c


def eyes(k, F, lid=HEADC, brow=None):
    """Two round eyes, u outward on both. brow(u, v): True where a brow lies over the eye in every state."""
    LID = srgb(lid)
    E = eye_centre(F)
    m = np.array([-1, 1, 1.0])
    def lay(state):
        look = eye_look(state, eye_open, LID, INK, line=0.17)
        if brow is not None:
            base = look
            def look(u, v, base=base):
                c = base(u, v)
                c[brow[0](u, v)] = srgb(brow[1])
                return c
        kw = dict(eps=0.0035 * F.K, rings=20, segs=56)
        k.decal(E, F.EYEDIR, F.EYE, look, **kw)
        k.decal(E * m, F.EYEDIR * m, F.EYE, lambda u, v: look(-u, v), **kw)
    return lay


def porumbel(src, out, extra=None, K=1.0, head=1.0, frame_edit=None, feathers=None, brow=None):
    F = frame(K, head)
    if frame_edit:
        frame_edit(F)
    k = Kit(src, coat="fur")
    body(k, F)
    belly(k, F)
    ruff(k, F)
    wings(k, F)
    bill(k, F)
    tail(k, F, feathers or [(12, 0.105, 0.06, TAILC), (36, 0.095, 0.05, TAILC), (-14, 0.095, 0.05, TAILC)])
    legs(k, F)
    if extra:
        extra(k, F)
    else:
        tufts(k, F)
    k.build(voxel=F.VOXEL, band=0.006 * K)
    sibling("ceasulet").board(k.ob)
    k.eye_states(eyes(k, F, brow=brow))
    k.export(out)


if __name__ == "__main__":
    porumbel(*args())
