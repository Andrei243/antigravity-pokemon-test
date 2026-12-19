# Heartreef (No. 2370, Water/Fairy, from Luvdisc at level 140 holding a Heart Scale) sculpted from nothing on the
# skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/heartreef.py -- <the export's Heartreef.glb> <out.glb>
#
# The design (plan 03 · D14, Hoenn's batch: "a reef of small pink coral hearts grown along its back, its lips fuller
# and its tail fin larger"), grown from luvdisc.py (its heart turned 45 degrees about the upright, its colours, its
# lips, cheek and eye): the heart plumper and rounder, a reef of coral grown out of the upper lobe's ridge, branching
# salmon coral each branch tipped with a little hard heart of deep pink, the lips fuller (two pouting lobes with the
# dark line between them), and from the notch between the lobes a long flowing veil of a tail fin, forked, pale pink
# with a deeper pink rim, drooping as it trails and lying in the heart's own plane so that both cameras see its face.
# The joints: body (0, 0, 0.204), tail (0, 0.033, 0.226): Luvdisc's grown by 1.13.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, slab, srgb, inside, unit, eye_look, args, outward

PINK, LIP, CHEEK, INKH, MOUTH = "#EE8A9E", "#F7D6DC", "#F8CBD4", "#181822", "#B83A56"
CORAL, CORAL_DEEP, HEART, FIN, FIN_RIM = "#F7806E", "#E25A5A", "#E2305E", "#F9C2CE", "#E8728C"

S = 1.133                                                # Luvdisc's frame grown to this skeleton
TURN = math.radians(45)
A = np.array([math.sin(TURN), math.cos(TURN), 0.0])      # from the nose back along the heart
Z = np.array([0.0, 0.0, 1.0])
N = np.cross(A, Z)                                       # the face the front three-quarter camera sees
MID = 0.105 * S
O = np.array([0.0, 0.0, 0.204]) - A * MID                # the nose, so the heart's middle is on the body joint
THICK = 0.076                                            # half the heart's thickness: plumper than Luvdisc's


def at(a, b, n=0.0):
    return O + a * A + b * Z + n * N


def local(shape):
    V, F = shape
    return O + V[:, :1] * A + V[:, 1:2] * Z + V[:, 2:] * N, F


def lobe(c, long, short, angle, thick=THICK):
    return local(ell((c[0] * S, c[1] * S, 0.0), (long * S, short * S, thick), rot=(0, 0, angle)))


def heart_outline(r, n=28):
    """A heart's outline (point down) of half width r, in (x, z)."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x = 16 * np.sin(t) ** 3
    z = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return np.stack([x, z], 1) * (r / 16.0)


def heartreef(src, out):
    k = Kit(src, coat="scales")

    # --- the heart: two lobes meeting at the nose, rounder and fuller than Luvdisc's ---------------------------------
    k.add("upper", lobe((0.118, 0.084), 0.158, 0.108, 36), PINK, "body")
    k.add("lower", lobe((0.118, -0.07), 0.12, 0.085, -32), PINK, "body")
    k.add("fill", local(ell((0.092 * S, 0.0, 0.0), (0.088 * S, 0.08 * S, THICK * 0.96))), PINK, "body")
    k.add("notch", local(ell((0.165 * S, 0.0, 0.0), (0.034 * S, 0.034 * S, THICK * 0.5))), PINK, "tail")

    # --- the lips: fuller, two pouting lobes off the point, the dark line between them --------------------------------
    LC = np.array([-0.016, -0.007]) * S
    k.add("lipup", local(ell((LC[0], LC[1] + 0.012, 0.0), (0.04, 0.022, 0.036), rot=(0, 0, -6))), LIP, "body")
    k.add("lipdown", local(ell((LC[0] + 0.003, LC[1] - 0.013, 0.0), (0.036, 0.02, 0.033), rot=(0, 0, 4))), LIP, "body")

    def mouthline(P):
        d = P - O
        a, b = d @ A, d @ Z
        return inside(np.abs(b - LC[1]) - 0.003, 0.0015) * inside(a - (LC[0] - 0.016), 0.002)

    k.paint(mouthline, MOUTH, on=["lipup", "lipdown"])

    # --- the reef: coral branches out of the upper lobe's ridge, each tipped with a hard heart -----------------------
    rs = np.random.RandomState(2370)
    hearts = []
    # (a along the heart, how far out on the faces, its lean back, its height)
    reef = [(0.04, 0.1, -0.5, 0.05), (0.085, 0.55, -0.2, 0.068), (0.125, -0.5, 0.0, 0.07), (0.17, 0.4, 0.3, 0.062),
            (0.21, -0.25, 0.6, 0.05), (0.105, -0.95, -0.2, 0.05), (0.15, 0.95, 0.15, 0.05), (0.235, 0.6, 0.9, 0.042)]
    for i, (a, side, lean, h) in enumerate(reef):
        a *= S
        # the ridge of the upper lobe: its top at this a, a little inside the surface
        ang = math.radians(36)
        ca, cb = 0.118 * S, 0.084 * S
        la, lb = 0.158 * S, 0.108 * S
        # the lobe's top along its own frame, found by sampling
        tt = np.linspace(-math.pi, math.pi, 720)
        ea = ca + la * np.cos(tt) * math.cos(ang) - lb * np.sin(tt) * math.sin(ang)
        eb = cb + la * np.cos(tt) * math.sin(ang) + lb * np.sin(tt) * math.cos(ang)
        j = np.argmin(np.abs(ea - a) + (eb < cb) * 9)
        root = at(ea[j], eb[j] - 0.012, side * THICK * 0.45)
        up = unit(*(Z + A * lean + N * side * 0.35))
        mid = root + up * h * 0.55 + N * side * 0.008
        tip = root + up * h
        k.add(f"coral{i}", tube([root, mid, tip], [0.013, 0.01, 0.0075]), CORAL, "body", surface="shell")
        hearts.append((tip, h))
        # a short fork off the middle on the longer branches
        if h > 0.06:
            fd = unit(*(up + A * (0.7 if i % 2 else -0.7) + N * side * 0.2))
            ftip = mid + fd * h * 0.42
            k.add(f"fork{i}", tube([mid, mid + fd * h * 0.22, ftip], [0.0085, 0.0075, 0.0065]), CORAL, "body",
                  surface="shell")
            hearts.append((ftip, h * 0.7))
    k.paint(lambda P: smooth_up(P), CORAL_DEEP, on=["coral", "fork"])

    # the hearts at the tips: hard little plates facing the front three-quarter camera, point down
    ex = unit(*(A * 0.85 - N * 0.15))
    for i, (tip, h) in enumerate(hearts):
        r = 0.016 + 0.012 * (h / 0.11)
        k.add(f"heart{i}", slab(heart_outline(r), tip + Z * r * 0.45, ex, Z, max(0.009, r * 0.5)), HEART, "body",
              fuse=False, surface="shell")

    # --- the cheeks ---------------------------------------------------------------------------------------------------
    for s in (1, -1):
        k.decal(at(0.114 * S, -0.018 * S, s * THICK * 0.82), s * N, (0.02, 0.026), CHEEK, eps=0.004, rings=12, segs=48)

    # --- the tail fin: a long forked veil from the notch, in the heart's plane, drooping as it trails -----------------
    A0 = 0.175 * S

    def veil(scale_w, scale_l):
        def at_(u, v):
            u = 0.015 + 0.97 * u
            vv = (v - 0.5) * 2
            length = 0.22 * scale_l
            w = (0.035 + 0.1 * np.sin(math.pi * 0.62 * u) ** 0.9) * scale_w
            fork = 0.035 * scale_l * u ** 3 * (1 - np.abs(vv)) ** 2            # a shallow notch at the end
            fork = fork + 0.05 * scale_l * u ** 4 * np.abs(vv) ** 3              # the lobes' ends rounded
            a = A0 + u * length - fork
            b = vv * w - 0.07 * u ** 2 + 0.012 * np.sin(vv * 3.0 + u * 5)
            n = 0.014 * np.sin(u * 6.0 + vv * 2.0) * u
            return O[None, None, :] + a[..., None] * A + b[..., None] * Z + n[..., None] * N
        return at_
    k.add("finrim", outward(sheet(veil(1.0, 1.0), 26, 22, 0.006)), FIN_RIM, "tail", fuse=False, surface="skin")
    k.add("fin", outward(sheet(veil(0.84, 0.88), 26, 22, 0.011)), FIN, "tail", fuse=False, surface="skin")

    # --- the eyes: Luvdisc's, small and black with a blue low and a glint toward the nose -----------------------------
    CK, CB, CW, CP = srgb(INKH), srgb("#24306A"), np.array([1.0, 1.0, 1.0]), srgb(PINK)

    def eye(u, v):
        c = np.tile(CK, (len(u), 1))
        c[(u * u + (v + 0.55) ** 2 < 0.3)] = CB
        c[(u * u + v * v > 0.9)] = CK
        c[((u + 0.25) / 0.3) ** 2 + ((v - 0.3) / 0.32) ** 2 < 1] = CW
        return c

    def eyes(state):
        for s in (1, -1):
            n = unit(*(s * N * 0.94 - A * 0.34))
            f = eye_look(state, eye, CP, CK, line=0.18)
            look = f if s > 0 else (lambda u, v, f=f: f(-u, v))
            k.decal(at(0.083 * S, 0.026 * S, s * THICK * 0.8), n, (0.019, 0.025), look, up=(0, 0, 1), eps=0.004,
                    rings=20, segs=56)

    k.build(voxel=0.0046, smooth=4, band=0.006)
    k.eye_states(eyes)
    k.export(out)


def smooth_up(P):
    """The coral's lower half deeper: the colour darkening toward the roots."""
    return 1 - np.clip((P[:, 2] - 0.41) / 0.04, 0, 1)


if __name__ == "__main__":
    heartreef(*args())
