# Whismur-Carpathia (plan 46, No. 11293, Sound): Whismur's own script (whismur.py, through sibling) with the
# Carpathian form's changes: its lilac turned to pale wool-cream with a fleece of round puffs, its disc ears turned
# into the two ends of a shepherd's wooden flute (fluier), each rising out of the crown, arching over and hanging out
# and down to an open mouth, with finger holes along its outer side and a darker band of the wood near its root;
# small brown hoof-hands and brown hooves. The same small round ball, the same sparkle eyes and lobed open mouth.
#   blender --background --factory-startup --python sculpts/whismurcarpathia.py -- <the export's Whismur-Carpathia.glb> <out.glb>
#
# Written to be grown from (loudredcarpathia.py and exploudcarpathia.py import it through sibling): the wooden horn
# (`horn`), the fleece of puffs (`fleece`) and the board check (`board`) are functions of their own.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, ring_band, outward, srgb, inside, unit, args, sibling

W = sibling("whismur")

# --- colours (sampled from the picture) --------------------------------------------------------------------------------
WOOL = "#F4E9C8"          # the fleece
WOOL_DEEP = "#EEE2C4"     # the fleece's shaded puffs
WOOD = "#A96F3E"          # the flute's wood
WOOD_DEEP = "#7E5030"     # a band of the wood
HOLE = "#36200F"          # finger holes and the flute's bore
HOOF = "#8E5A34"
EYE = "#3C2416"
MOUTH = "#A0404A"
TONGUE = "#E68A92"

# --- the frame: whismur.py's (the ball's middle C, radii R; the ear bones at (+-0.06, 0, 0.29)) ------------------------
C, R = W.C, W.R
FLUTE = [(0.055, 0.0, 0.3), (0.08, 0.01, 0.395), (0.125, 0.02, 0.448), (0.18, 0.012, 0.438), (0.218, -0.005, 0.37),
         (0.24, -0.025, 0.285), (0.258, -0.05, 0.24)]
FLUTE_R = [0.04, 0.039, 0.037, 0.035, 0.034, 0.033, 0.033]


# --- a curve through points, as the kit's tube lays it (Catmull-Rom), with its tangents and its length's share -----------
def curve(pts, radii, per=40):
    pts = np.array(pts, float); radii = np.array(radii, float)
    ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    P, Rr = [], []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(per):
            t = j / per
            P.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                            + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
            Rr.append(radii[i] + (radii[i + 1] - radii[i]) * t)
    P.append(pts[-1]); Rr.append(radii[-1])
    P, Rr = np.array(P), np.array(Rr)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s /= s[-1]
    return P, Rr, T, s


def at(curve_, t):
    """The point, radius and tangent at the share t of a curve's length."""
    P, Rr, T, s = curve_
    i = int(np.argmin(np.abs(s - t)))
    return P[i], Rr[i], T[i]


def horn(k, name, pts, radii, bone, wood=WOOD, bands=(), band=WOOD_DEEP, band_len=0.8, bell=1.22, bell_len=1.3,
         bore=0.7, bore_col=HOLE, holes=(), hole_dir=(1, -0.6, 0.4), hole_r=0.011, hole_col=HOLE, mirror=True,
         surface="leather", lip=None):
    """
    A wooden horn (a flute's end, an alphorn, a bucium): a loose tube of wood through pts, its last point opening in
    a bell that flares a little, its mouth dark down a bore (`bore` is the bore's depth in the bell's radii, None for
    a closed end); `bands` are rings of darker wood or bark at those shares of its length; `holes` are finger holes
    at those shares, dark discs set into its side toward hole_dir. Authored on +X and copied to -X with mirror.
    """
    cv = curve(pts, radii)
    pe, re, te = at(cv, 1.0)
    # the tube ends inside the bell, so its round cap never shows
    body = [np.array(p, float) for p in pts[:-1]] + [pe - te * re * 0.6]
    k.add(name, outward(tube(body, list(radii[:-1]) + [re], seg=20, per=8)), wood, bone, fuse=False, mirror=mirror,
          surface=surface)
    r = re * 1.05
    L = r * bell_len
    c = pe - te * r * 0.9
    if bore:
        b = r * bore
        prof = [(0, 0), (r, 0), (r * (1 + (bell - 1) * 0.35), L * 0.6), (r * bell, L), (r * bell * 0.66, L),
                (r * 0.62, L - b), (0, L - b)]
    else:
        prof = [(0, 0), (r, 0), (r * bell, L * 0.85), (r * bell * 0.9, L), (0, L)]
    k.add(name + "bell", lathe(c, te, prof, seg=36), lip or wood, bone, fuse=False, mirror=mirror, surface=surface)
    if bore:
        floor = c + te * (L - r * bore + 0.0008)
        k.add(name + "bore", lathe(floor, te, [(0, 0), (r * 0.64, 0), (r * 0.64, 0.002), (0, 0.002)], seg=28),
              bore_col, bone, fuse=False, mirror=mirror, surface=surface)
    for j, t in enumerate(bands):
        p, rr, d = at(cv, t)
        k.add(f"{name}band{j}", ring_band(p, d, rr + 0.004, rr * band_len, thick=0.007), band, bone, fuse=False,
              mirror=mirror, surface=surface)
    for j, t in enumerate(holes):
        p, rr, d = at(cv, t)
        n = np.array(hole_dir, float); n = n - d * (n @ d); n /= np.linalg.norm(n)
        q = p + n * (rr - 0.003)
        k.add(f"{name}hole{j}", lathe(q, n, [(0, 0), (hole_r, 0), (hole_r, 0.0055), (0, 0.0055)], seg=20), hole_col,
              bone, fuse=False, mirror=mirror, surface=surface)
    return cv


def fleece(k, name, c, r, n, size, colours, bone_of, skip=None, seed=11, sink=0.62):
    """
    A fleece over an ellipsoid (c, r): n round puffs about its surface on a Fibonacci sphere, each `size` across
    (jittered), sunk `sink` of their radius into it, so the outline goes scalloped; colours taken in turn, so the
    fused coat is mottled; bone_of(p) names each puff's bone; skip(p) leaves a place clear (the face).
    """
    rs = np.random.RandomState(seed)
    c = np.array(c, float); r = np.array(r, float)
    g = math.pi * (3 - math.sqrt(5))
    m = 0
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rho = math.sqrt(1 - z * z)
        a = g * i + rs.uniform(-0.25, 0.25)
        u = np.array([rho * math.cos(a), rho * math.sin(a), z])
        p = c + u * r
        nrm = u / r; nrm /= np.linalg.norm(nrm)
        if skip is not None and skip(p):
            continue
        s = size * rs.uniform(0.8, 1.2)
        q = p - nrm * s * sink
        k.add(f"{name}{m}", ell(q, (s, s, s * 0.92)), colours[m % len(colours)], bone_of(q))
        m += 1
    return m


def board(ob, name):
    """The board check: the four-corner sum and the true span at the cameras' turn against the board's square."""
    V = np.array([v.co[:] for v in ob.data.vertices])
    W_, L_, H_ = float(np.ptp(V[:, 0])), float(np.ptp(V[:, 1])), float(V[:, 2].max())
    sq = 1.3 * max(H_, 0.85 * max(W_, L_))
    a = math.radians(31.5)
    reach = max(float(np.abs(V[:, 0] * math.cos(a) + s * V[:, 1] * math.sin(a)).max()) for s in (1, -1))
    print(f"KIT: board {name}: width {W_:.3f} length {L_:.3f} height {H_:.3f}; square {sq:.3f}; four-corner sum "
          f"{(0.853 * W_ + 0.522 * L_) / sq:.3f} of it; twice the reach at the cameras' turn {2 * reach / sq:.3f}")


# --- the form ---------------------------------------------------------------------------------------------------------
def recolour(w):
    """whismur.py's colours the face and mouth are made of, set to the form's."""
    w.CL, w.CI = srgb(WOOL), srgb(EYE)
    w.MOUTH, w.TONGUE = MOUTH, TONGUE


def face_clear(p):
    """The front of the ball where the eyes and mouth are, kept smooth."""
    return p[1] < C[1] - R[1] * 0.45 and abs(p[0]) < 0.125 and C[2] - 0.095 < p[2] < C[2] + 0.075


def whismurcarpathia(src, out):
    recolour(W)
    k = Kit(src, coat="fur")
    W.add_body(k, color=WOOL)
    fleece(k, "puff", C, R, 56, 0.05, (WOOL, WOOL, WOOL_DEEP), lambda q: "head" if q[2] > C[2] + 0.03 else "body",
           skip=lambda p: face_clear(p) or p[2] < 0.07)
    # the flute's two ends out of the crown's shoulders
    horn(k, "flute", FLUTE, FLUTE_R, "ear{s}", bands=(0.12,), band_len=0.7, holes=(0.6, 0.67, 0.74, 0.81),
         hole_dir=(1, -0.9, 0.25), bell=1.18, bore=0.75)
    # hands: woolly bumps with a brown hoof-hand turned in at the front
    W.add_hands(k, color=WOOL)
    k.add("hoofhand", ell((0.098, -0.15, 0.128), (0.026, 0.022, 0.025), rot=(0, 0, 25)), HOOF, "arm{s}", fuse=False,
          mirror=True, surface="shell")
    # feet: brown hooves under the fleece
    W.add_feet(k, color=HOOF, toe=None)
    k.paint(lambda P: np.ones(len(P)), WOOL, on=["leg"])
    W.add_mouth(k)
    ob = k.build(voxel=0.0055, band=0.008)
    board(ob, "Whismur-Carpathia")
    k.eye_states(lambda s: W.lay_eyes(k, s))
    k.export(out)


if __name__ == "__main__":
    whismurcarpathia(*args())
