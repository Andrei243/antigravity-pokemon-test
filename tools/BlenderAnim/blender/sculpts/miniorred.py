# Minior's Red Core, and the family's core: a sculpt of its own (sculptkit.py), since the core is another body than the
# Meteor Form's (minior.py: lumpy cracked rock, holes, a knob), which variant() could not turn into it:
#   blender --background --factory-startup --python sculpts/miniorred.py -- <the export's Minior-Red.glb> <out.glb>
# The other six cores (miniororange.py ... miniorviolet.py) call core() with their own row of CORES.
#
# From the references (the seven cores' 3D pictures and art): a glossy ball of one bright colour, a soft shine on its
# upper -X side, scattered with a few triangles of a deeper tone; out of it short drums of a lighter tone, each with a
# pale band under a long white cone; on its face two large white round eyes set close, each wrapped by a thick pale
# crescent (the +X eye's over its top and outer side, the -X eye's round its outer side and bottom: one turned half
# round from the other) and a small pale smile between and below them. The Meteor Form's directions of points
# (minior.SPIKES) are kept, so the core is the meteor's body opened; the picture turns the ball, here its face looks
# to the front.
# The skeleton (the form's own section): root (0, 0, 0), body (0, 0, 0.21), lower than the meteor's 0.223.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, lathe, polygon, srgb, inside, smoothstep, unit, eye_look, sibling, args

MET = sibling("minior")                     # the meteor's directions of points and its triangle outline

# Each core's colours, sampled from its own 3D picture: the ball, its triangles, the pale crescents, smile and bands,
# and the shine (also the drums under the cones).
CORES = {
    "Red":    dict(body="#EC6894", mark="#C9497A", pale="#FAD9E9", shine="#FF8CC8"),
    "Orange": dict(body="#F2AE42", mark="#D88A26", pale="#FEF0CE", shine="#FFD465"),
    "Yellow": dict(body="#F4DC50", mark="#D6B82C", pale="#F9F0D2", shine="#FFF36C"),
    "Green":  dict(body="#A6CF6A", mark="#7FAE4C", pale="#E5ECDB", shine="#CAEE87"),
    "Blue":   dict(body="#A4D4EC", mark="#7DB8D6", pale="#E6F1F6", shine="#C2EAFE"),
    "Indigo": dict(body="#2DA8D8", mark="#127FB4", pale="#D8EAF1", shine="#55E0FF"),
    "Violet": dict(body="#BA80D4", mark="#9560B4", pale="#F1D6F2", shine="#E69AFC"),
}
WHITE, EYESHADE = "#FBF8F9", "#E9E2E6"

C = np.array([0.0, 0.0, 0.21])
R = 0.112
EYE_AZ, EYE_EL = 25.0, -4.0                 # degrees off straight ahead, and down
EYE_HALF = 0.03
SWIRL_R, SWIRL_W = 1.52, 0.66               # the crescent's middle line and its widest, in eye halves
SWIRL_FROM, SWIRL_TO = 150.0, -62.0         # the +X eye's crescent, angles in its own plane (0 is +X, 90 up)


def on(d, lift=0.0):
    return C + np.array(d) * (R + lift)


def direction(az, el):
    a, e = math.radians(az), math.radians(el)
    return unit(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))


EYE_DIR = [direction(EYE_AZ * s, EYE_EL) for s in (1, -1)]
MOUTH_DIR = direction(0.0, -27.0)


def frame(d):
    """The tangent plane's right (+X as seen) and up at a direction on the ball."""
    up = np.array([0, 0, 1.0]) - d * d[2]
    up /= np.linalg.norm(up)
    return np.cross(up, d), up


def spikes(k, col):
    """The meteor's points opened: a drum of the shine's tone, a pale band, a long white cone."""
    for i, d in enumerate(MET.SPIKES):
        base = C + d * (R - 0.012)
        k.add(f"drum{i}", lathe(base, d, [(0.0, 0.0), (0.033, 0.0), (0.033, 0.026), (0.0, 0.026)], seg=40),
              col["shine"], "body", fuse=False, surface="shell")
        k.add(f"band{i}", lathe(base + d * 0.026, d, [(0.0, 0.0), (0.0335, 0.0), (0.0335, 0.009), (0.0, 0.009)], seg=40),
              col["pale"], "body", fuse=False, surface="shell")
        k.add(f"cone{i}", lathe(base + d * 0.035, d, [(0.0, 0.0), (0.03, 0.0), (0.026, 0.016), (0.015, 0.042),
                                                     (0.004, 0.064), (0.0, 0.068)], seg=40),
              WHITE, "body", fuse=False, surface="shell")


def marks(k, col):
    """A few triangles of a deeper tone, each pointing its own way, clear of the face and the drums."""
    rs = np.random.RandomState(1774)
    n = 46
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        a = i * math.pi * (3 - math.sqrt(5))
        d = np.array([math.cos(a) * math.sqrt(1 - y * y), math.sin(a) * math.sqrt(1 - y * y), y])
        if d @ direction(0, -12) > math.cos(math.radians(58)):
            continue
        if any(d @ s > math.cos(math.radians(26)) for s in MET.SPIKES):
            continue
        if rs.rand() > 0.55:
            continue
        t, b = frame(d) if abs(d[2]) < 0.95 else (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]))
        ang = rs.rand() * 2 * math.pi
        k.decal(on(d), d, (0.019, 0.019), col["mark"], up=math.cos(ang) * t + math.sin(ang) * b,
                outline=MET.TRIANGLE, eps=0.003, rings=7, segs=36)


def crescent(k, centre_dir, turn, colour, n=16):
    """A thick pale crescent round an eye, laid as overlapping strokes along its arc, tapering to points."""
    e1, e2 = frame(centre_dir)
    rho = SWIRL_R * EYE_HALF
    a0, a1 = math.radians(SWIRL_FROM + turn), math.radians(SWIRL_TO + turn)
    step = abs(a1 - a0) / (n - 1) * rho
    for i in range(n):
        t = i / (n - 1)
        a = a0 + (a1 - a0) * t
        q = centre_dir + (rho / R) * (math.cos(a) * e1 + math.sin(a) * e2)
        q = q / np.linalg.norm(q)
        tangent = -math.sin(a) * e1 + math.cos(a) * e2
        tangent = tangent - q * (tangent @ q)
        w = EYE_HALF * (0.1 + SWIRL_W * 0.5 * math.sin(math.pi * (0.06 + 0.88 * t)) * 2)
        k.decal(on(q), q, (w * 0.5, step * 1.05), colour, up=unit(*tangent), eps=0.003 + 0.00008 * i, rings=8, segs=36)


def face(k, col):
    for s, d in zip((1, -1), EYE_DIR):
        crescent(k, d, 0.0 if s > 0 else 180.0, col["pale"])
    body, pale = srgb(col["body"]), srgb(col["pale"])
    def smile(u, v):
        c = np.tile(body, (len(u), 1))
        c[np.abs(v - (-0.25 + 0.75 * u * u)) < 0.3] = pale
        return c
    k.decal(on(MOUTH_DIR), MOUTH_DIR, (0.023, 0.011), smile, eps=0.003, rings=10, segs=60)


def eye_open(u, v):
    c = np.tile(srgb(WHITE), (len(u), 1))
    c[np.hypot(u, v) > 0.86] = srgb(EYESHADE)
    return c


def eyes(k, state, col):
    look = eye_look(state, eye_open, srgb(col["body"]), srgb(col["mark"]), line=0.17)
    for s, d in zip((1, -1), EYE_DIR):
        lk = look if s > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
        k.decal(on(d), d, (EYE_HALF, EYE_HALF), lk, up=frame(d)[1], eps=0.0048, rings=20, segs=56)


def core(src, out, colour):
    col = CORES[colour]
    k = Kit(src, coat="shell")
    k.add("ball", ell(C, (R, R, R)), col["body"], "body")
    shine = unit(-0.45, -0.45, 0.77)
    k.paint(lambda P: smoothstep(0.78, 0.92, ((P - C) / np.linalg.norm(P - C, axis=1)[:, None]) @ shine),
            col["shine"], on=["ball"])
    marks(k, col)
    face(k, col)
    spikes(k, col)
    k.build(voxel=0.0034, smooth=3, band=0.005, wband=0.05)
    k.eye_states(lambda state: eyes(k, state, col))
    k.export(out)


if __name__ == "__main__":
    core(*args(), "Red")
