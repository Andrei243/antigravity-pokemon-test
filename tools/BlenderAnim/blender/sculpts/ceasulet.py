# Ceasulet sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ceasulet.py -- <the export's Ceasulet.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10213-Ceasulet.jpg) and brief (CP-dex-4b-towns-more.md,
# "213. Ceasulet: a pocket watch"): a small round brass pocket watch standing on its edge, its thick case's rim and
# bezel engraved with scrolls, a cream dial with twelve ticks and no hands, two worried eyes on it (white, a dark
# rim, big dark pupils looking down toward the middle, brows rising to the middle) and a small wavering mouth. On top
# the pendant: a short stem, a collar, a knurled crown and the bow ring standing face to the front. Under it two short
# brass legs of rods with a little gear at each knee and small flat feet, knees bent. Its thin chain hangs from the
# case's -X back edge, runs along the ground behind it and ends in a small fob. The back cover is engraved (a ring and
# a rosette) so the camera behind sees a watch's back, not a blank.
# The first of its line (Ceasulet, Orologiu): the brass, the gears, the dial's ticks, the board check are here and
# Orologiu takes them through sibling("ceasulet").
#
# Skeleton: root, body (0, 0, 0.2), head (0, 0, 0.34), tail (-0.06, 0.03, 0.14), legL/legR (-+0.05, 0, 0.1).
# The case and its dial on body, the pendant on head, the chain on tail, each leg on its leg.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, outward, srgb, inside, unit, boxy, tri, eye_look, args

# --- the line's palette (sampled from the pictures) -------------------------------------------------------------------
BRASS, BRASS_DK, BRASS_LT, BRASS_DEEP = "#B48C40", "#7A5A24", "#D8B866", "#54401C"
DIAL, INK, PUPIL, WHITE = "#F1E7C8", "#3E2E1E", "#2A1C10", "#FBF7EC"

# --- the frame ----------------------------------------------------------------------------------------------------------
C = np.array([0.0, 0.0, 0.228])      # the case's centre
R = 0.144                             # its radius
# The case's profile along the front (-Y) from the back's middle round to the dial's middle: (radius, depth to the front)
PROFILE = [(0.0, -0.05), (0.06, -0.048), (0.105, -0.042), (0.13, -0.033), (0.141, -0.02), (0.145, 0.0),
           (0.142, 0.018), (0.136, 0.029), (0.128, 0.035), (0.12, 0.037), (0.115, 0.035), (0.111, 0.03),
           (0.06, 0.033), (0.0, 0.035)]
DIAL_R = 0.108                        # the cream dial's radius
EYE_X, EYE_Z, EYE_HALF = 0.05, 0.006, (0.028, 0.027)


def dial_y(r):
    """The front of the dial (its y) at a distance r from the case's axis."""
    rs = [0.0, 0.06, 0.111]
    ds = [0.035, 0.033, 0.03]
    return -float(np.interp(r, rs, ds))


def torus(c, axis, R_, r_, seg=40, ring=14, stretch=None):
    """A ring: a lathe of a circle about axis. stretch: (direction, factor) to make it an oval link."""
    prof = [(R_ + r_ * math.cos(a), r_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, ring + 1)]
    V, F = lathe(c, axis, prof, seg=seg)
    if stretch is not None:
        d, f = stretch
        d = np.array(d, float); d /= np.linalg.norm(d)
        cc = np.array(c, float)
        V = V + np.outer(((V - cc) @ d) * (f - 1), d)
    return outward((V, F))


def gear(c, axis, radius, thick, teeth=8, depth=0.22):
    """A gear: a short disc about axis whose rim is cut into teeth (a lathe's points pushed out by a square wave)."""
    a = unit(*axis)
    e1 = np.cross(a, (0, 0, 1.0))
    if np.linalg.norm(e1) < 1e-3:
        e1 = np.cross(a, (1.0, 0, 0))
    e1 /= np.linalg.norm(e1); e2 = np.cross(a, e1)
    # A convex hull of the whole rim would fill the gaps between teeth: build the disc and the teeth apart
    disc = lathe(c, a, [(0, -thick / 2), (radius * 0.8, -thick / 2), (radius * 0.8, thick / 2), (0, thick / 2)], seg=32)
    parts = [disc]
    for t in range(teeth):
        th = 2 * math.pi * (t + 0.5) / teeth
        w = math.pi / teeth * 0.55
        q = []
        for dth in (-w, w):
            for rr in (radius * 0.74, radius):
                p = np.array(c, float) + rr * (math.cos(th + dth * (0.8 if rr == radius else 1)) * e1
                                                + math.sin(th + dth * (0.8 if rr == radius else 1)) * e2)
                q.append(p + a * thick / 2); q.append(p - a * thick / 2)
        parts.append(hull(q))
    return join(parts)


def join(parts):
    V, F, off = [], [], 0
    for pv, pf in parts:
        V.append(np.asarray(pv)); F.extend([[i + off for i in f] for f in pf]); off += len(pv)
    return np.vstack(V), F


def dial_ticks(k, centre, radius, ylift, big=(0.0055, 0.012), small=(0.0038, 0.0075), skip=(), ink=INK, normal=(0, -1, 0)):
    """Twelve ticks round a dial seen along -Y: the four quarters larger. ylift(r) gives the dial's y at radius r."""
    for i in range(12):
        if i in skip:
            continue
        a = i * math.pi / 6
        rad = np.array([math.sin(a), 0, math.cos(a)])
        at = centre + rad * radius
        at[1] = ylift(radius)
        half = big if i % 3 == 0 else small
        k.decal(at, normal, half, ink, up=rad, eps=0.0025, rings=4, segs=24,
                outline=lambda th: 1.0 / max(abs(math.cos(th)), abs(math.sin(th))) * 0.98)


def board(ob):
    """The game's board check: the four-corner sum and the true span at its angle, against its square."""
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l) = %.2f of the square, shows %.3f = %.2f, in a square of %.3f"
          % (0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq, np.ptp(proj), np.ptp(proj) / sq, sq))


def round_eye(white=WHITE, rim=INK, pupil=PUPIL, look=(-0.14, -0.14), pr=(0.5, 0.56), rimw=0.84):
    cw, cr, cp = srgb(white), srgb(rim), srgb(pupil)
    def f(u, v):
        c = np.tile(cw, (len(u), 1))
        c[((u - look[0]) / pr[0]) ** 2 + ((v - look[1]) / pr[1]) ** 2 < 1] = cp
        c[((u - look[0] - 0.12) / 0.15) ** 2 + ((v - look[1] - 0.24) / 0.15) ** 2 < 1] = (1, 1, 1)
        c[u * u + v * v > rimw * rimw] = cr
        return c
    return f


def case(k):
    """The case: one fused solid of turning, its dial cream, the bezel and rim engraved, the back cover's ring."""
    k.add("case", lathe(C, (0, -1, 0), PROFILE, seg=96), BRASS, "body")
    def rr(P):
        return np.hypot(P[:, 0] - C[0], P[:, 2] - C[2])
    def th(P):
        return np.arctan2(P[:, 0] - C[0], P[:, 2] - C[2])
    front = lambda P: inside(P[:, 1] + 0.02, 0.003)
    back = lambda P: inside(0.03 - P[:, 1], 0.003)
    # the dial
    k.paint(lambda P: inside(rr(P) - DIAL_R, 0.0018) * front(P), DIAL)
    # a dark line round it, then the bezel's engraving: a wave of dark scroll between two dark lines
    k.paint(lambda P: inside(np.abs(rr(P) - 0.1115) - 0.0032, 0.0015) * front(P), BRASS_DEEP)
    k.paint(lambda P: inside(np.abs(rr(P) - 0.132 - 0.0045 * np.sin(th(P) * 18)) - 0.0022, 0.0012)
            * inside(0.122 - rr(P), 0.002) * front(P), BRASS_DK)
    # the rim: a band of brighter brass with a scroll wave running round it
    rim = lambda P: inside(0.137 - rr(P), 0.002)
    k.paint(lambda P: rim(P) * inside(np.abs(P[:, 1] - 0.011 * np.sin(th(P) * 12)) - 0.0028, 0.0013), BRASS_DK)
    k.paint(lambda P: rim(P) * inside(np.abs(np.abs(P[:, 1]) - 0.026) - 0.0018, 0.001), BRASS_DK)
    # the back cover: a ring, a rosette in the middle, and a few scrolls between
    k.paint(lambda P: back(P) * inside(np.abs(rr(P) - 0.1) - 0.004, 0.0015), BRASS_DK)
    k.paint(lambda P: back(P) * inside(rr(P) - 0.032 * (0.72 + 0.28 * tri(th(P) * 8 / (2 * math.pi))), 0.0015), BRASS_DK)
    k.paint(lambda P: back(P) * inside(rr(P) - 0.014, 0.0015), BRASS_LT)
    k.paint(lambda P: back(P) * inside(np.abs(rr(P) - 0.066 - 0.012 * np.sin(th(P) * 6)) - 0.0028, 0.0013), BRASS_DK)


def pendant(k):
    """The stem, the collar, the knurled crown and the bow ring, face to the front, on the head."""
    top = C[2] + R
    k.add("stem", tube([(0, 0, top - 0.012), (0, 0, top + 0.022)], [0.014, 0.013]), BRASS, "head", fuse=False,
          surface="metal")
    k.add("collar", lathe((0, 0, top + 0.016), (0, 0, 1), [(0, 0), (0.024, 0.0), (0.03, 0.006), (0.028, 0.012),
                                                          (0.018, 0.014), (0, 0.014)], seg=32),
          BRASS_DK, "head", fuse=False, surface="metal")
    # the crown, knurled: a stack of rings, alternately wider
    prof = [(0, 0.0)]
    for i in range(6):
        z = 0.003 + i * 0.0045
        w = 0.019 if i % 2 == 0 else 0.0165
        prof += [(w, z), (w, z + 0.003)]
    prof += [(0.012, 0.031), (0.0, 0.033)]
    k.add("crown", lathe((0, 0, top + 0.028), (0, 0, 1), prof, seg=24), BRASS_LT, "head", fuse=False,
          surface="metal")
    k.add("bow", torus((0, 0, top + 0.054), (0, -1, 0), 0.04, 0.009), BRASS, "head", fuse=False, surface="metal")


def legs(k):
    """Two short legs of brass rods, knees bent out with a gear at each, small flat feet."""
    for s, side in ((1, "R"), (-1, "L")):
        hip = np.array([s * 0.047, 0.0, 0.098])
        knee = np.array([s * 0.066, -0.012, 0.052])
        ank = np.array([s * 0.058, -0.016, 0.02])
        bone = f"leg{side}"
        k.add(f"thigh{side}", tube([hip, knee], [0.0105, 0.0095]), BRASS, bone, fuse=False, surface="metal")
        k.add(f"shin{side}", tube([knee, ank], [0.0095, 0.0085]), BRASS, bone, fuse=False, surface="metal")
        k.add(f"knee{side}", ell(knee, (0.014, 0.014, 0.014), sub=3), BRASS_DK, bone, fuse=False, surface="metal")
        k.add(f"kneegear{side}", gear(knee + np.array([s * 0.014, 0, 0]), (s, 0, 0), 0.02, 0.007, teeth=7),
              BRASS_LT, bone, fuse=False, surface="metal")
        k.add(f"ankle{side}", ell(ank, (0.011, 0.011, 0.011), sub=3), BRASS_DK, bone, fuse=False, surface="metal")
        k.add(f"foot{side}", ell((s * 0.058, -0.03, 0.01), (0.019, 0.028, 0.0105), deform=boxy(3.2), sub=3),
              BRASS_DK, bone, fuse=False, surface="metal")


def chain(k, pts, link=(0.009, 0.0052), gap=0.0165, bone="tail", fob=0.02):
    """A chain of oval links along a smooth path, each link turned a quarter from the one before, a fob at its end."""
    P = np.array(pts, float)
    # a dense smooth path (the tube's own spline) and links at equal steps along it
    ext = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    dense = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(30):
            t = j / 30
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    dense.append(P[-1]); dense = np.array(dense)
    seg = np.linalg.norm(np.diff(dense, axis=0), axis=1)
    acc = np.concatenate([[0], np.cumsum(seg)])
    pieces = []
    n = int(acc[-1] / gap)
    for i in range(n):
        s = i * gap + gap * 0.5
        j = min(np.searchsorted(acc, s), len(dense) - 1)
        c = dense[j]
        t = dense[min(j + 1, len(dense) - 1)] - dense[max(j - 1, 0)]; t /= np.linalg.norm(t)
        a = np.cross(t, (0, 0, 1.0))
        if np.linalg.norm(a) < 1e-3:
            a = np.array([1.0, 0, 0])
        a /= np.linalg.norm(a)
        if i % 2:
            a = np.cross(t, a)
        pieces.append(torus(c, a, link[0], link[1], seg=14, ring=8, stretch=(t, 1.35)))
    k.add("chain", join(pieces), BRASS, bone, fuse=False, surface="metal")
    # the fob: a small rounded tag tilted to show its face, and its ring
    end = dense[-1]
    d = dense[-1] - dense[-6]; d /= np.linalg.norm(d)
    fc = end + d * fob * 0.75 + np.array([0, 0, fob * 0.2])
    k.add("fob", lathe(fc, unit(d[0] * 0.3, d[1] * 0.3, 1.0), [(0, -0.004), (fob, -0.004), (fob * 1.05, 0.0),
                                                                  (fob, 0.004), (0, 0.005)], seg=28),
          BRASS_LT, bone, fuse=False, surface="metal")
    return pieces


def face(k):
    """What is on the dial in every state: its ticks and the small wavering mouth."""
    dial_ticks(k, C.copy(), 0.096, lambda r: dial_y(r))
    ink = srgb(INK); cream = srgb(DIAL)
    def mouth(u, v):
        c = np.tile(cream, (len(u), 1))
        c[(np.abs(v - 0.42 * np.sin(u * 2.6 * math.pi)) < 0.34) & (np.abs(u) < 0.9)] = ink
        return c
    k.decal((0, dial_y(0.042), C[2] - 0.044), (0, -1, 0), (0.033, 0.012), mouth, eps=0.0028, rings=12, segs=48)


def eyes(k, look=None):
    look = look or round_eye()
    LID, BROW = srgb(DIAL), srgb(INK)
    def lay(state):
        f = eye_look(state, look, LID, BROW, line=0.17)
        for s in (1, -1):
            lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            r = math.hypot(EYE_X, EYE_Z)
            k.decal((s * EYE_X + 0.001 * s, dial_y(r), C[2] + EYE_Z), (s * 0.06, -1, 0.02), EYE_HALF, lk, eps=0.003,
                    rings=20, segs=56)
            # the brow: rising toward the middle (worried), falling toward it when fierce
            t = math.radians((24 if state == "Fierce" else -22) * s)
            up = (-math.sin(t), 0, math.cos(t))
            k.decal((s * 0.049, dial_y(0.065), C[2] + 0.05), (0, -1, 0), (0.022, 0.0062), INK, up=up, eps=0.0034,
                    rings=6, segs=32)
    return lay


def ceasulet(src, dest):
    k = Kit(src, coat="metal")
    case(k)
    face(k)
    pendant(k)
    legs(k)
    chain(k, [(-0.088, 0.03, 0.112), (-0.13, 0.06, 0.06), (-0.155, 0.09, 0.016), (-0.19, 0.15, 0.015),
              (-0.17, 0.215, 0.015), (-0.11, 0.245, 0.015)])
    k.build(voxel=0.0032, smooth=3, band=0.004)
    board(k.ob)
    k.eye_states(eyes(k))
    k.export(dest)


if __name__ == "__main__":
    ceasulet(*args())
