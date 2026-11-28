# Dulgherel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dulgherel.py -- <the export's Dulgherel.glb> <out.glb>
#
# From the picture (docs/art/reference/gemini/carpathia/10188-Dulgherel.jpg) and its brief (CP-dex-4-folk-and-legends.md,
# 188): a small brown carpenter beetle. The masses largest first: a domed shell of polished brown wood (its wing cases
# split by a seam down the back, a few lines of grain, a pale rope-twist band carved round its lower edge), a pile of
# pale curled shavings on its back with leaves and moss among them, a big round head under a darker hood (the
# pronotum, a dark crease between it and the shell), and two wooden jaws like chisels with steel edges, curving
# forward under the face. Big glossy dark eyes, a round nose between them, a small mouth; two beaded antennae up and
# out, a pencil lying behind the +X one; six short legs of darker grey-brown hooked close under the body.
# The picture adds moss and leaves among the shavings, which the brief does not name: kept. Its legs spread wide: the
# game's board would cut that, so they are short hooks close under the shell (the four-corner sum is printed).
# Written to be grown from: poartaur.py imports it with sibling("dulgherel") (the palette, the rope, the curls, the
# eyes, the board check).
# Skeleton: body (0, 0.04, 0.16), head (0, -0.1, 0.15), legs (+-0.08, -0.06, 0.12), mids (+-0.08, 0.06, 0.12), hinds
# (+-0.08, 0.17, 0.12). The export stands 0.35 tall to its antennae; this one about the same to its shavings.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, srgb, unit, inside, eye_look, polygon, lumpy, args, hull, lathe, sheet, leaf,
                       outward, axes)

# --- the line's colours (sampled from the two pictures) ----------------------------------------------------------------
SHELL = "#A86A3A"          # the polished wood of the shell
HOOD = "#8A5230"           # the darker hood over the head
GRAIN = "#7A4628"          # lines of grain, the seam, the crease
ROPE = "#C99560"           # the carved rope twist, paler
HEAD = "#A57B55"           # the head's tan-brown
NOSE = "#B88D63"
UNDER = "#7C5C42"          # the legs and the underside, grey-brown
CLAW = "#4E3A2C"
JAW = "#B48456"            # the jaws' wood
STEEL = "#C9CDD2"          # their edges
SHAVE = "#ECD5A8"          # pale shavings
SHAVE2 = "#D9B887"
LEAFC = "#6A9A3C"
MOSS = "#7F9C3A"
PENCIL = "#94603A"
POINT = "#DDBE90"
LEAD = "#3A3634"
MOUTHC = srgb("#3A2418")
EYE_IRIS, EYE_PUPIL, GLINT = srgb("#2C1E18"), srgb("#0F0B09"), np.array([1.0, 1.0, 1.0])
INK = srgb("#2A1A12")

# --- Dulgherel's frame -----------------------------------------------------------------------------------------------
HC = np.array([0.0, -0.158, 0.128])        # the head
HR = np.array([0.08, 0.074, 0.074])
EYE_D = (0.56, -0.78, 0.22)
EYE_HALF = (0.027, 0.03)
SC = np.array([0.0, 0.075, 0.158])          # the shell
SR = np.array([0.138, 0.178, 0.112])


def on_ell(c, r, d):
    """The point of an ellipsoid (centre c, radii r) along the direction d from its centre, and its normal there."""
    d = unit(*d)
    c, r = np.array(c, float), np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def board(ob):
    """The game board's check: what the model's corners show turned 31.5 degrees, against the square it is framed in."""
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    spans = []
    for sgn in (1, -1):
        a = math.radians(31.5)
        proj = V[:, 0] * math.cos(a) + sgn * V[:, 1] * math.sin(a)
        spans.append(np.ptp(proj))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l) = %.2f of the square, true span %.3f = %.2f, square %.3f"
          % (0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq, max(spans), max(spans) / sq, sq))


def framed(c, ex, ey, ez, r, sub=2, deform=None):
    """An ellipsoid of radii r along a right-handed frame (ex, ey, ez) about c: a loose piece wound outward."""
    V, F = ell((0, 0, 0), (1, 1, 1), sub=sub, deform=deform)
    V = V * np.array(r)
    M = np.stack([ex, ey, ez], axis=1)
    return outward((V @ M.T + np.array(c, float), F))


def rope(k, name, path, outs, colour, bone, lobe=0.034, thick=0.012, wide=0.014, step=0.017, tilt=42, lift=0.0):
    """
    A carved rope twist: slanted lobes laid along a path (points) over a surface whose outward directions are outs, each
    lobe a loose ellipsoid tilted tilt degrees across the band, so the band reads as twisted strands.
    """
    path = np.array(path, float); outs = np.array(outs, float)
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    n_l = max(2, int(cum[-1] / step))
    for i in range(n_l + 1):
        s = cum[-1] * i / n_l
        j = min(np.searchsorted(cum, s, side="right") - 1, len(seg) - 1)
        f = (s - cum[j]) / seg[j]
        p = path[j] + (path[j + 1] - path[j]) * f
        n = outs[j] + (outs[j + 1] - outs[j]) * f
        t = path[j + 1] - path[j]; t /= np.linalg.norm(t)
        n = n - t * (n @ t); n /= np.linalg.norm(n)
        b = np.cross(t, n)
        a = math.cos(math.radians(tilt)) * t + math.sin(math.radians(tilt)) * b
        c = np.cross(n, a)
        k.add(f"{name}{i}", framed(p + n * (thick * 0.4 + lift), a, c, n, (lobe / 2, wide / 2, thick / 2)), colour, bone,
              fuse=False, surface="shell")


def curl(c, e1, e2, R, width, thick, turns=1.5, shrink=0.6, start=0.0):
    """A wood shaving: a flat ribbon rolled in a spiral in the plane of e1 and e2 about c, as wide as width across."""
    e1 = np.array(e1, float); e1 /= np.linalg.norm(e1)
    e2 = np.array(e2, float); e2 = e2 - e1 * (e2 @ e1); e2 /= np.linalg.norm(e2)
    ax = np.cross(e1, e2)
    c = np.array(c, float)
    def at(u, v):
        th = start + u * turns * 2 * math.pi
        r = R * (1 - shrink * u)
        w = width * (1 - 0.35 * u) * (v - 0.5)
        return (c + r[..., None] * (np.cos(th)[..., None] * e1 + np.sin(th)[..., None] * e2) + w[..., None] * ax)
    return outward(sheet(at, 72, 4, thick))


def eye_open(iris=EYE_IRIS, pupil=EYE_PUPIL):
    """The line's eye: glossy near black, a dark iris round a black pupil, a big glint high and outward, a small low."""
    def look(u, v):
        c = np.tile(iris, (len(u), 1))
        c[(u / 0.62) ** 2 + ((v + 0.06) / 0.68) ** 2 < 1] = pupil
        c[((u - 0.26) / 0.34) ** 2 + ((v - 0.34) / 0.3) ** 2 < 1] = GLINT
        c[((u + 0.32) / 0.14) ** 2 + ((v + 0.46) / 0.12) ** 2 < 1] = GLINT
        return c
    return look


def jaw(k, name, s, root, mid, tip, bone, h0=0.026, w0=0.032):
    """A chisel jaw: a wooden stem from under the face and a steel chisel at its end with a notch tooth inside."""
    root, mid, tip = (np.array(p, float) for p in (root, mid, tip))
    def box(a, b, h, w):
        d = b - a; d /= np.linalg.norm(d)
        side = np.cross(d, (0, 0, 1.0)); side /= np.linalg.norm(side)
        pts = []
        for p, hh, ww in ((a, h, w), (b, h * 0.85, w * 0.85)):
            for sx in (-1, 1):
                for sz in (-1, 1):
                    pts.append(p + side * sx * ww / 2 + np.array([0, 0, sz * hh / 2]))
        return hull(pts)
    k.add(f"{name}stem", box(root, mid, h0, w0), JAW, bone, fuse=False, surface="shell")
    # The chisel: a wedge whose cutting edge is the thin end
    d = tip - mid; L = np.linalg.norm(d); d /= L
    side = np.cross(d, (0, 0, 1.0)); side /= np.linalg.norm(side)
    a = mid - d * 0.006
    pts = [a + side * sx * w0 * 0.45 + np.array([0, 0, sz * h0 * 0.42]) for sx in (-1, 1) for sz in (-1, 1)]
    pts += [tip + side * sx * 0.004 + np.array([0, 0, sz * 0.004]) for sx in (-1, 1) for sz in (-1, 1)]
    k.add(f"{name}chisel", hull(pts), STEEL, bone, fuse=False, surface="metal")
    # A notch tooth on the inner edge of the stem, pointing in
    inner = -side * s if (side[0] * s) > 0 else side * s
    q = (root + mid) / 2 + inner * w0 * 0.4
    k.add(f"{name}tooth", hull([q + d * 0.01 + np.array([0, 0, 0.007]), q + d * 0.01 - np.array([0, 0, 0.007]),
                                 q - d * 0.01 + np.array([0, 0, 0.007]), q - d * 0.01 - np.array([0, 0, 0.007]),
                                 q + inner * 0.016]), JAW, bone, fuse=False, surface="shell")


def leg(k, s, bone, hip, knee, foot, r=(0.017, 0.015, 0.012)):
    """A short hooked leg close under the shell: a thick femur out, a shin down, a two-hooked claw."""
    m = np.array([s, 1, 1.0])
    hip, knee, foot = np.array(hip) * m, np.array(knee) * m, np.array(foot) * m
    k.add(f"femur{bone}", tube([hip, (hip + knee) / 2 + np.array([0, 0, 0.012]), knee], [r[0], r[0] * 1.05, r[1]]),
          UNDER, bone)
    k.add(f"shin{bone}", tube([knee, knee + (foot - knee) * 0.55, foot + np.array([0, 0, 0.012])], [r[1], r[2] * 1.05, r[2]]),
          UNDER, bone)
    for j, dy in enumerate((-0.012, 0.012)):
        b0 = foot + np.array([0, dy, 0.012])
        tipp = foot + np.array([0.016 * s, dy * 1.6, 0.0])
        k.add(f"claw{bone}{j}", hull([b0 + np.array([0, 0.005, 0.005]), b0 - np.array([0, 0.005, 0]),
                                      b0 + np.array([0, -0.005, 0.005]), b0 + np.array([0, 0.005, -0.004]),
                                      tipp]), CLAW, bone, fuse=False, surface="shell")


def dulgherel(src, out):
    k = Kit(src, coat="shell")
    # The underside and the shell: a long domed back of wood, the hood over the head before it
    k.add("under", ell((0, 0.07, 0.1), (0.112, 0.168, 0.062)), UNDER, "body")
    k.add("shell", ell(SC, SR), SHELL, "body")
    k.add("hood", ell((0, -0.07, 0.17), (0.11, 0.08, 0.085)), HOOD, "body")
    # The head: big and round, a round nose between the eyes
    k.add("head", ell(HC, HR), HEAD, "head")
    k.add("nose", ell((0, -0.226, 0.108), (0.036, 0.026, 0.028)), NOSE, "head")
    k.add("cheek", ell((0.045, -0.2, 0.094), (0.032, 0.03, 0.028)), HEAD, "head", mirror=True)
    # Six short legs hooked close under the body
    for s, side in ((1, "R"), (-1, "L")):
        leg(k, s, f"leg{side}", (0.07, -0.06, 0.1), (0.135, -0.09, 0.094), (0.142, -0.13, 0.008))
        leg(k, s, f"mid{side}", (0.085, 0.06, 0.09), (0.148, 0.065, 0.09), (0.155, 0.075, 0.008))
        leg(k, s, f"hind{side}", (0.075, 0.17, 0.09), (0.138, 0.2, 0.092), (0.142, 0.245, 0.008))

    # Paint: the crease between hood and shell, the seam down the back, lines of grain on the wing cases
    k.paint(lambda P: inside(np.abs(P[:, 1] + 0.005 - 0.012 * (P[:, 0] / 0.1) ** 2) - 0.0045, 0.002)
            * inside(0.1 - P[:, 2], 0.004), GRAIN, on=["shell", "hood"])
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.0035, 0.0018) * inside(0.012 - P[:, 1], 0.003)
            * inside(0.22 - P[:, 2], 0.004), GRAIN, on=["shell"])
    for i, (y0, z0, bend) in enumerate(((0.02, 0.215, 0.6), (0.1, 0.19, 0.4), (0.17, 0.205, -0.4))):
        k.paint(lambda P, y0=y0, z0=z0, bend=bend: inside(np.abs(P[:, 1] - y0 - bend * 0.05 * ((np.abs(P[:, 0]) - 0.07) / 0.06) ** 2)
                                                         - 0.003, 0.0018)
                * inside(np.abs(np.abs(P[:, 0]) - 0.075) - 0.045, 0.004) * inside(z0 - P[:, 2], 0.004), GRAIN, on=["shell"])

    # The rope twist round the shell's lower edge, from the +X front round the back to the -X front
    zr = 0.122
    a = SR[0] * math.sqrt(1 - ((zr - SC[2]) / SR[2]) ** 2)
    b = SR[1] * math.sqrt(1 - ((zr - SC[2]) / SR[2]) ** 2)
    ph = np.radians(np.linspace(-72, 252, 46))
    path = np.stack([a * np.cos(ph), SC[1] + b * np.sin(ph), np.full_like(ph, zr)], axis=1)
    outs = np.stack([np.cos(ph) / a, np.sin(ph) / b, np.full_like(ph, -0.4 / SR[2])], axis=1)
    outs /= np.linalg.norm(outs, axis=1, keepdims=True)
    rope(k, "rope", path, outs, ROPE, "body", lobe=0.032, thick=0.011, wide=0.013, step=0.0155)

    # The shavings on the back: a low pile of pale curls standing up off the shell, leaves and moss among them
    CURLS = [((-0.05, 0.04, 0.29), (0, 1, 0.2), (0, 0, 1), 0.036, 0.3, SHAVE),
             ((0.04, 0.02, 0.295), (0.2, 1, 0), (0, 0.2, 1), 0.034, 2.0, SHAVE2),
             ((0.0, 0.09, 0.3), (1, 0.3, 0), (0, 0, 1), 0.037, 4.0, SHAVE),
             ((0.08, 0.1, 0.27), (0.3, 1, -0.3), (-0.6, 0, 1), 0.032, 1.0, SHAVE),
             ((-0.08, 0.11, 0.268), (0.3, 1, 0.3), (0.6, 0, 1), 0.031, 5.0, SHAVE2),
             ((0.025, 0.16, 0.262), (1, 0, 0), (0, -0.4, 1), 0.031, 3.0, SHAVE),
             ((-0.035, 0.175, 0.25), (0.6, 1, 0), (0, -0.3, 1), 0.027, 1.5, SHAVE2)]
    for i, (c, e1, e2, R, st, col) in enumerate(CURLS):
        k.add(f"curl{i}", curl(c, e1, e2, R, 0.036, 0.009, turns=1.45, shrink=0.62, start=st), col, "body",
              fuse=False, surface="leaf")
    for i, (base, d) in enumerate((((-0.025, 0.0, 0.262), (-0.7, -0.6, 0.4)), ((0.07, 0.05, 0.258), (0.85, -0.2, 0.4)),
                                   ((-0.06, 0.16, 0.245), (-0.6, 0.6, 0.4)), ((0.08, 0.16, 0.24), (0.7, 0.5, 0.35)))):
        k.add(f"leaf{i}", outward(leaf(base, d, 0.055, 0.018, 0.008)), LEAFC, "body", fuse=False, surface="leaf")
    for i, (c, r) in enumerate((((-0.03, 0.085, 0.262), 0.024), ((0.055, 0.06, 0.255), 0.02), ((0.0, 0.15, 0.248), 0.022),
                                ((-0.08, 0.07, 0.24), 0.017), ((0.08, 0.14, 0.236), 0.017))):
        k.add(f"moss{i}", outward(ell(c, (r * 1.3, r * 1.2, r * 0.6), deform=lumpy(4, 3, 0.25), sub=3)), MOSS, "body",
              fuse=False, surface="leaf")

    # The jaws: wooden stems from under the face, steel chisels curving forward and in
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        jaw(k, f"jaw{side}", s, np.array((0.03, -0.2, 0.084)) * m, np.array((0.08, -0.262, 0.08)) * m,
            np.array((0.035, -0.322, 0.072)) * m, "head")
    # Beaded antennae up and out from the head's top, the pencil behind the +X one
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        pts = [np.array(p) * m for p in ((0.036, -0.17, 0.19), (0.054, -0.19, 0.23), (0.074, -0.208, 0.27),
                                         (0.088, -0.218, 0.305))]
        k.add(f"feeler{side}", outward(tube(pts, [0.0068, 0.0064, 0.006, 0.0058])), UNDER, "head", fuse=False,
              surface="shell")
        for j in range(4):
            q = pts[0] + (pts[-1] - pts[0]) * (0.18 + 0.27 * j)
            k.add(f"bead{side}{j}", outward(ell(q, (0.0095, 0.0095, 0.011), sub=2)), UNDER, "head", fuse=False,
                  surface="shell")
    p0 = np.array((0.012, -0.152, 0.218)); d = unit(0.92, -0.25, -0.3)
    k.add("pencil", lathe(p0, d, [(0, 0), (0.0078, 0.0), (0.0078, 0.092), (0, 0.092)], seg=6), PENCIL, "head",
          fuse=False, surface="leaf")
    k.add("point", lathe(p0, d, [(0, 0.0915), (0.0076, 0.0915), (0.003, 0.108), (0, 0.108)], seg=6), POINT, "head",
          fuse=False, surface="leaf")
    k.add("lead", lathe(p0, d, [(0, 0.1065), (0.0034, 0.1065), (0, 0.116)], seg=6), LEAD, "head", fuse=False,
          surface="leaf")

    # The small mouth under the nose, between the jaws' roots
    mp, mn = on_ell((0, -0.226, 0.108), (0.036, 0.026, 0.028), (0, -0.6, -0.8))
    CB = srgb(NOSE)
    def mouth(u, v):
        c = np.tile(CB, (len(u), 1))
        c[(np.abs(v - (0.25 - 0.55 * (1 - u * u))) < 0.32) & (np.abs(u) < 0.8)] = MOUTHC
        return c
    k.decal(mp, mn, (0.02, 0.012), mouth, eps=0.0022, rings=8, segs=40)
    k.build(voxel=0.0042, smooth=4, band=0.006, wband=0.035)
    board(k.ob)

    def eyes(state):
        p, nrm = on_ell(HC, HR, EYE_D)
        k.decal(p, nrm, EYE_HALF, eye_look(state, eye_open(), srgb(HEAD), INK, line=0.16), eps=0.0026, rings=20,
                segs=56, mirror=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    dulgherel(*args())
