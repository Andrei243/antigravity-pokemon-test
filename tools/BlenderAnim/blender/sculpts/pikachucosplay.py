# Pikachu-Cosplay sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pikachucosplay.py -- <the export's Pikachu-Cosplay.glb> <out.glb>
#
# The design, from the drawing (the form has no 3D picture): Pikachu itself (pikachu.py, which builds as it is read, so
# its body, face and tail are copied here to the digit), a female: the broad end of the bolt of a tail is a black heart,
# notched at its far edge, its point toward the root. Everything else is the base.
#
# This script is also the one Pikachu the five costumes are laid on: pikachu(src, out, dress) builds it, and dress(P)
# (each costume's own script, through sibling) sets what the costume changes (the ears' lean, the mouth, the eyes, the
# back's stripes) and gives P.clothes(k), which lays the costume's parts on the body before it is built.
import os, sys, math
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, slab, srgb, inside, unit, eye_look, polygon, args)

YELLOW, INK, RED, BROWN = "#F8D23A", "#1E1E26", "#E2392E", "#8A5428"
NOSE, MOUTH, TONGUE = "#2A2026", "#7E2430", "#EE7A86"
H = np.array([0, -0.01, 0.386])           # the head's centre
HR = np.array([0.142, 0.124, 0.112])
EA = unit(0.52, 0.1, 0.86)                # the base's ears
EO = np.array([0.066, 0.01, 0.462])
EL = 0.22
ARM = [(0.078, -0.03, 0.24), (0.112, -0.074, 0.222), (0.122, -0.108, 0.204)]
PAW = np.array([0.124, -0.118, 0.2])
TO = np.array([0.016, 0.104, 0.15])       # the tail's plane
TU = np.array([0, 0, 1.0])
TD = unit(0.6, 0.8, 0)
DE = unit(0.47, -0.87, 0.14)              # the +X eye's direction from the head's centre
EYE_HALF = (0.023, 0.027)
DM = unit(0, -1, -0.34)                   # the mouth's


def on_head(d, lift=0.0):
    d = unit(*d)
    s = 1 / math.sqrt(((d / HR) ** 2).sum())
    return H + d * (s + lift)


def head_normal(p):
    n = (np.array(p, float) - H) / HR ** 2
    return n / np.linalg.norm(n)


def face_frame(d):
    """The point of the head along d, its normal, and the two ways across the face there (up, and out to +X)."""
    p = on_head(d)
    n = head_normal(p)
    up = np.array([0, 0, 1.0]) - n * n[2]; up /= np.linalg.norm(up)
    side = np.cross(up, n); side /= np.linalg.norm(side)
    return p, n, up, side


def onto_head(q):
    """A point carried onto the head's surface along the line from the head's centre."""
    return on_head(np.array(q, float) - H)


def body_at(theta, z, lift=0.0):
    """The body's surface (the pear's) at a height z and theta degrees round from the front toward +X, and its
    outward normal there: where a costume's studs, buttons and bows sit."""
    vz = np.clip((z - 0.178) / 0.148, -0.999, 0.999)
    s = 1 - 0.13 * vz
    r = math.sqrt(1 - vz * vz)
    t = math.radians(theta)
    rx, ry = 0.12 * s * r, 0.108 * s * r
    p = np.array([rx * math.sin(t), 0.004 - ry * math.cos(t), z])
    n = np.array([math.sin(t) / max(rx, 1e-6), -math.cos(t) / max(ry, 1e-6), vz / 0.148 * 0.3])
    n /= np.linalg.norm(n)
    return p + n * lift, n


def stroke(pts, half, edge=0.0018):
    """A paint mask: within half of the polyline through pts (points on the surface): a line that keeps its shape."""
    A = np.array(pts[:-1], float); B = np.array(pts[1:], float)
    def m(P):
        best = np.full(len(P), 9.0)
        for a, b in zip(A, B):
            ab = b - a
            t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
            best = np.minimum(best, np.linalg.norm(P - (a + t[:, None] * ab), axis=1))
        return inside(best - half, edge)
    return m


def heart(n=48):
    """A heart's outline, its point at (0, -1) and its notch at the top, about 2 wide and 1.7 tall."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return np.stack([x, y], axis=1) / 16.0


def offset_outline(line, widths, longest=3.0):
    """A closed outline round a polyline, each point its half-width, its corners mitred to points."""
    line = np.array(line, float)
    n = len(line)
    seg = [(line[i + 1] - line[i]) / np.linalg.norm(line[i + 1] - line[i]) for i in range(n - 1)]
    left = lambda t: np.array([-t[1], t[0]])
    L, R = [], []
    for i in range(n):
        w = widths[i]
        if i == 0 or i == n - 1:
            t = seg[0] if i == 0 else seg[-1]
            m = left(t); kk = 1.0
            p = line[i] + (-t if i == 0 else t) * w * 0.3
        else:
            m = left(seg[i - 1]) + left(seg[i]); m /= np.linalg.norm(m)
            kk = min(1 / max(np.dot(m, left(seg[i])), 1e-3), longest)
            p = line[i]
        L.append(p + m * w * kk); R.append(p - m * w * kk)
    return [tuple(p) for p in L + R[::-1]]


def pear(V):
    V = V.copy(); s = 1 - 0.13 * V[:, 2]
    V[:, 0] *= s; V[:, 1] *= s
    return V


CY, CI, CM, CT = srgb(YELLOW), srgb(INK), srgb(MOUTH), srgb(TONGUE)


def black_eye(u, v):
    c = np.tile(CI, (len(u), 1))
    c[((u - 0.12) / 0.36) ** 2 + ((v - 0.36) / 0.32) ** 2 < 1] = (1, 1, 1)
    return c


def open_mouth(u, v):
    c = np.tile(CM, (len(u), 1))
    c[(u / 0.62) ** 2 + ((v + 0.8) / 0.55) ** 2 < 1] = CT
    return c


def mouth_shape(th):
    s = math.sin(th)
    return min(1.0, 0.3 / s) if s > 0 else 1.0


def cat_mouth(w=0.015, d=0.0065, half=0.0034):
    """A closed smile as two small arcs side by side (a w), painted: the costumes' ':3'."""
    M = on_head(DM)
    pts = []
    for x in np.linspace(-w, w, 25):
        a = abs(x)
        z = M[2] + 0.004 - d * (1 - ((a - w / 2) / (w / 2)) ** 2)
        pts.append(onto_head((x, M[1], z)))
    return stroke(pts, half)


def frown(w=0.016, d=0.006, half=0.0034):
    """A small closed mouth curving down."""
    M = on_head(DM)
    pts = [onto_head((x, M[1], M[2] - 0.003 + d * (1 - (x / w) ** 2))) for x in np.linspace(-w, w, 17)]
    return stroke(pts, half)


def lash(k, colour=INK, at=(0.026, 0.02), half=(0.012, 0.0075)):
    """An eyelash flicking up and out from the top of each eye's outer corner (a patch, in every state)."""
    pt, n, up, side = face_frame(DE)
    q = onto_head(pt + side * at[0] + up * at[1])
    k.decal(q, head_normal(q), half, colour, eps=0.003, rings=6, segs=28, mirror=True, mirror_outline=True,
            outline=polygon([(-1, -0.55), (0.2, -0.2), (1, 0.75), (0.55, 1), (-1, 0.45)]))


def pikachu(src, out, dress=None):
    P = SimpleNamespace(ear_axis=EA, mouth="open", stripes=True, eye=black_eye, eye_half=EYE_HALF, lid=CY,
                        eye_outline=None, eye_dir=DE, clothes=None)
    if dress:
        dress(P)
    k = Kit(src, coat="fur")
    P.k = k

    # The head, and a plump pear of a body as wide under it
    k.add("head", ell(H, HR), YELLOW, "head")
    k.add("body", ell((0, 0.004, 0.178), (0.12, 0.108, 0.148), deform=pear), YELLOW, "body")
    k.add("chest", ell((0, 0.01, 0.288), (0.104, 0.07, 0.07)), YELLOW, "body")
    # Short legs and small feet
    k.add("thigh", ell((0.064, -0.004, 0.075), (0.05, 0.055, 0.056)), YELLOW, "leg{s}", mirror=True)
    k.add("foot", ell((0.068, -0.05, 0.02), (0.032, 0.05, 0.02)), YELLOW, "leg{s}", mirror=True)
    # Short arms held forward and a little out, rounded paws
    k.add("arm", tube(ARM, [0.034, 0.03, 0.027]), YELLOW, "arm{s}", mirror=True)
    k.add("paw", ell(PAW, (0.028, 0.028, 0.027)), YELLOW, "arm{s}", mirror=True)

    # Long pointed ears, black over their last third (a loose tip a little fuller than the ear, its edge crisp)
    ea = P.ear_axis
    TS = np.round(np.arange(-0.1, 1.0001, 0.1), 3)
    def ear_r(t):
        if t <= 0.45:
            return 0.03 + 0.014 * min(max(t, 0) / 0.4, 1)
        return 0.044 * (1 - ((t - 0.45) / 0.58) ** 1.6)
    RS = [max(ear_r(t), 0.004) for t in TS]
    PTS = [EO + ea * EL * t for t in TS]
    k.add("ear", blade(PTS, RS, (0, 1, 0), 0.48), YELLOW, "ear{s}", mirror=True)
    TIP = TS >= 0.695
    k.add("eartip", blade([p for p, w in zip(PTS, TIP) if w], [r + 0.0028 for r, w in zip(RS, TIP) if w], (0, 1, 0), 0.5),
          INK, "ear{s}", fuse=False, mirror=True)

    if P.clothes:
        P.clothes(k)

    # Two brown stripes across the back (lens patches cast from behind)
    if P.stripes:
        LENS = polygon([(-1, 0), (-0.8, 0.45), (-0.4, 0.82), (0, 1), (0.4, 0.82), (0.8, 0.45), (1, 0),
                        (0.8, -0.45), (0.4, -0.82), (0, -1), (-0.4, -0.82), (-0.8, -0.45)])
        for zc, hw in ((0.252, 0.078), (0.196, 0.088)):
            k.decal((0, 0.1, zc), unit(0, 1, 0.06), (hw, 0.016), BROWN, eps=0.003, outline=LENS, rings=10, segs=64)

    # The tail: the base's flat bolt, brown at its root, in a plane turned toward the front three-quarter; its last
    # zag ends in a black heart (a female's), a little thicker than the bolt so that it covers its end on both faces
    ZIG = [(0.0, 0.0), (0.04, 0.06), (0.005, 0.085), (0.1, 0.18), (0.05, 0.212), (0.2, 0.36)]
    WID = [0.013, 0.018, 0.026, 0.036, 0.044, 0.07]
    p4, p5 = np.array(ZIG[4]), np.array(ZIG[5])
    dz = (p5 - p4) / np.linalg.norm(p5 - p4)
    nz = np.array([-dz[1], dz[0]])
    bolt = ZIG[1:5] + [tuple(p5 - dz * 0.06)]
    k.add("tailbase", slab(offset_outline(ZIG[:2] + [(0.03, 0.08)], [0.013, 0.018, 0.02]), TO, TD, TU, 0.022), BROWN,
          "tail", fuse=False)
    k.add("tailbolt", slab(offset_outline(bolt, WID[1:5] + [0.06], longest=2.6), TO, TD, TU, 0.016), YELLOW, "tail",
          fuse=False)
    sc = 0.08
    C = p5 - dz * 0.05
    hp = [tuple(C + dz * (y * sc) + nz * (x * sc)) for x, y in heart()]
    k.add("tailheart", slab(hp, TO, TD, TU, 0.022), INK, "tail", fuse=False)
    k.add("tailroot", ell(TO + np.array([-0.006, -0.012, 0.0]), (0.022, 0.022, 0.02)), YELLOW, "tail")

    # The face: round red cheeks, a dot of a nose and the mouth
    dc = unit(0.82, -0.5, -0.24)
    k.decal(on_head(dc), dc, (0.041, 0.039), RED, eps=0.003, rings=10, segs=40, mirror=True)
    k.add("nose", ell(on_head((0, -1, -0.02), -0.002), (0.008, 0.005, 0.005)), NOSE, "head", fuse=False, surface="skin")
    if P.mouth == "open":
        k.decal(on_head(DM), DM, (0.025, 0.024), open_mouth, eps=0.003, outline=mouth_shape, rings=20, segs=64)
    elif P.mouth == "small":
        k.decal(on_head(DM), DM, (0.018, 0.017), open_mouth, eps=0.003, outline=mouth_shape, rings=20, segs=64)
    elif P.mouth == "cat":
        k.paint(cat_mouth(), INK, on=["head"])
    elif P.mouth == "frown":
        k.paint(frown(), INK, on=["head"])

    de = P.eye_dir
    E = on_head(de)
    def eyes(state):
        k.decal(E, de, P.eye_half, eye_look(state, P.eye, P.lid, CI), eps=0.004, rings=20, segs=56, mirror=True,
                outline=P.eye_outline, mirror_outline=P.eye_outline is not None)

    k.build(voxel=0.005)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    src, out = args()
    pikachu(src, out)
