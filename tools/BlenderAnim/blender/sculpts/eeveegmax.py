# Gigantamax Eevee sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py),
# its face, ears and colours copied from eevee.py (which builds as it is read):
#   blender --background --factory-startup --python sculpts/eeveegmax.py -- <the export's Eevee-Gmax.glb> <out.glb>
#
# From the two pictures: Eevee all but swallowed by its ruff. The masses, largest first: an enormous cloud of fur round
# the neck and chest (0.68 of the height across, 0.4 tall), cream below and grey-brown along its top, in round lobes
# with pointed tufts; the head sitting on it, its chin in the fur (0.24 of the height); two very long ears, the one on
# the -X side standing straight up (0.35 of the height), the other flung out sideways and a little up, lined dark
# brown; the big bushy tail behind, grey-brown at its pointed top, a cream band, tan below; short legs under the ruff.
# The face: big dark-brown eyes with a white glint, pink cheeks under them, a small dark nose and a little smile; a
# tuft of spikes on the crown. The red clouds circle the upright ear, on the head bone (the game's sculptor's).
# The pictures have the tail on the -X side: it is swept to +X here, where the front camera sees it beside the ruff.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, tri, unit, eye_look, polygon, max_clouds, MAX_RED, args

src, out = args()
k = Kit(src, coat="fur")

BROWN = "#B8763F"          # the head and ears
TAN = "#C8904E"            # the legs and the tail's root
CREAM = "#F4E6B4"          # the ruff and the tail's band
DUSK = "#9C8466"           # the grey-brown along the ruff's top and the tail's point
LINING = "#5E2C1A"
EYE, PUPIL = "#3E2416", "#170C08"
NOSE, INK, CHEEK = "#2A1A14", "#2A1810", "#EC6F88"

H = np.array([0, -0.12, 0.465])          # the head's centre, high over its joint, sitting on the ruff
HR = np.array([0.126, 0.11, 0.108])
LEG_X, FORE_Y, HIND_Y = 0.065, -0.085, 0.1


def along(P, pts, n=200, fold=True):
    """Nearest place on a polyline: its share of the length and the offset (|x| taken for a mirrored pair)."""
    pts = np.array(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)]); L = cum[-1]
    s = np.linspace(0, L, n)
    line = np.stack([np.interp(s, cum, pts[:, i]) for i in range(3)], axis=1)
    Q = P.copy()
    if fold:
        Q[:, 0] = np.abs(Q[:, 0])
    j = np.concatenate([((Q[a:a + 4000, None, :] - line[None]) ** 2).sum(2).argmin(1) for a in range(0, len(Q), 4000)])
    return s[j] / L, Q - line[j]


# --- the body, hidden in the fur, and short legs under it ---------------------------------------------------------
k.add("body", ell((0, 0.01, 0.17), (0.115, 0.15, 0.115)), TAN, "body")
k.add("rump", ell((0, 0.1, 0.15), (0.12, 0.09, 0.1)), TAN, "body")
k.add("leg", tube([(LEG_X, FORE_Y + 0.01, 0.16), (LEG_X, FORE_Y, 0.07), (LEG_X + 0.002, FORE_Y - 0.005, 0.03)],
                  [0.042, 0.038, 0.035]), TAN, "leg{s}", mirror=True)
k.add("paw", ell((LEG_X + 0.003, FORE_Y - 0.022, 0.022), (0.04, 0.05, 0.024)), TAN, "leg{s}", mirror=True)
k.add("hind", tube([(LEG_X, HIND_Y + 0.01, 0.16), (LEG_X + 0.002, HIND_Y + 0.005, 0.07),
                    (LEG_X + 0.002, HIND_Y - 0.004, 0.03)], [0.045, 0.04, 0.035]), TAN, "hind{s}", mirror=True)
k.add("hpaw", ell((LEG_X + 0.003, HIND_Y - 0.02, 0.022), (0.04, 0.05, 0.024)), TAN, "hind{s}", mirror=True)

# --- the ruff: one great cloud of fur, round lobes, pointed tufts along its top, cream below and grey-brown on top -
RUFF = np.array([0, -0.11, 0.245])
k.add("ruff", ell(RUFF, (0.26, 0.17, 0.165)), CREAM, "body")
LOBES = [((0.0, -0.245, 0.25), 0.115), ((0.13, -0.215, 0.26), 0.11), ((-0.13, -0.215, 0.26), 0.11),
         ((0.25, -0.12, 0.24), 0.105), ((-0.25, -0.12, 0.24), 0.105), ((0.2, 0.02, 0.26), 0.095),
         ((-0.2, 0.02, 0.26), 0.095), ((0.07, -0.21, 0.16), 0.09), ((-0.07, -0.21, 0.16), 0.09),
         ((0.19, -0.15, 0.15), 0.09), ((-0.19, -0.15, 0.15), 0.09), ((0.0, 0.07, 0.3), 0.09),
         ((0.0, -0.235, 0.125), 0.09), ((0.12, -0.2, 0.11), 0.08), ((-0.12, -0.2, 0.11), 0.08),
         ((-0.25, -0.2, 0.2), 0.08), ((0.25, 0.0, 0.17), 0.08)]
for i, (c, r) in enumerate(LOBES):
    k.add(f"ruffball{i}", ell(c, (r, r * 0.92, r * 0.88)), CREAM, "body")
# tufts pointing up and out from the top of the lobes
for i, a in enumerate(np.linspace(-1.6, 1.6, 9)):
    base = np.array((0.21 * math.sin(a), RUFF[1] - 0.12 * math.cos(a) + 0.02, 0.33 - 0.02 * abs(a)))
    d = unit(0.6 * math.sin(a), -0.35 * math.cos(a), 1.0)
    ln = 0.1 - 0.014 * abs(a)
    k.add(f"rufftuft{i}", blade([base, base + d * ln * 0.55, base + d * ln], [0.048, 0.028, 0.005],
                                (math.sin(a), -math.cos(a), 0.0), 0.5), CREAM, "body")
k.paint(lambda P: inside(0.33 - P[:, 2], 0.015), DUSK, on=["ruff"])

# --- the head: Eevee's, a little fuller, sitting on the ruff -----------------------------------------------------
def head_shape(V):
    V = V.copy()
    V[:, 0] *= 1 + 0.06 * np.clip(-V[:, 2], 0, 1) * (1 - np.clip(-V[:, 2], 0, 1))
    return V


k.add("head", ell(H, HR, deform=head_shape), BROWN, "head")
k.add("muzzle", ell(H + (0, -0.09, -0.036), (0.052, 0.036, 0.033)), BROWN, "head")
for i, (x, h, lean) in enumerate(((0.0, 0.07, 0.0), (0.028, 0.058, 0.35), (0.052, 0.044, 0.75))):
    base = H + (x, -0.005, HR[2] - 0.014)
    d = unit(lean, 0.15, 1)
    k.add(f"crown{i}", blade([base, base + d * h * 0.6, base + d * h], [0.024, 0.013, 0.002], (0, 1, 0), 0.6),
          BROWN, "head", mirror=x > 0)

# --- the ears: very long, one straight up on -X, the other flung out to +X; the dark lining on their fronts ----------
EARS = {"L": [(-0.065, -0.1, 0.53), (-0.082, -0.1, 0.63), (-0.096, -0.1, 0.74), (-0.108, -0.1, 0.858)],
        "R": [(0.07, -0.1, 0.535), (0.145, -0.1, 0.575), (0.215, -0.1, 0.61), (0.285, -0.1, 0.645)]}
EAR_R = [0.054, 0.056, 0.038, 0.005]
for side, pts in EARS.items():
    k.add(f"ear{side}", blade(pts, EAR_R, (0, 1, 0), 0.32), BROWN, f"ear{side}")
    d = unit(*(np.array(pts[-1]) - np.array(pts[0])))
    across = np.cross(d, (0, 1.0, 0)); across /= np.linalg.norm(across)

    def lining(P, pts=pts, across=across):
        t, off = along(P, pts, fold=False)
        half = 0.04 * np.sin(np.pi * np.clip((t + 0.12) / 1.0, 0, 1)) ** 0.7
        w = off @ across
        return (inside(np.abs(w) - half, 0.0025) * inside(off[:, 1] + 0.002, 0.002) * inside(t - 0.9, 0.01)
                * inside(np.linalg.norm(off, axis=1) - 0.08, 0.001) * (P[:, 2] > 0.5))
    k.paint(lining, LINING, on=[f"ear{side}"])

# --- the tail: a big plume behind, swept out to +X; tan at its root, a cream band, grey-brown at its point ----------
TAIL = [(0.03, 0.12, 0.2), (0.13, 0.21, 0.24), (0.23, 0.27, 0.32), (0.28, 0.29, 0.43), (0.3, 0.28, 0.53)]
TAIL_R = [0.05, 0.125, 0.145, 0.115, 0.01]
k.add("tail", blade(TAIL, TAIL_R, unit(1, -0.6, 0), 0.7), TAN, "tail")
k.paint(lambda P: inside(0.6 - along(P, TAIL, fold=False)[0], 0.01) * (P[:, 1] > 0.12), CREAM, on=["tail"])
k.paint(lambda P: inside(0.74 + 0.03 * tri(np.arctan2(along(P, TAIL, fold=False)[1][:, 2],
                                                    along(P, TAIL, fold=False)[1][:, 0] + 1e-9) * 3 / math.pi)
                         - along(P, TAIL, fold=False)[0], 0.006) * (P[:, 1] > 0.12), DUSK, on=["tail"])

# --- the face: patches on the fused head, laid before the body's build ----------------------------------------------
CB, CI = srgb(BROWN), srgb(INK)
k.decal(H + (0, -0.124, -0.026), unit(0, -1, 0.1), (0.013, 0.01), NOSE, eps=0.003,
        outline=polygon([(-1, 0.7), (1, 0.7), (0, -1)]), rings=6, segs=24)


def mouth(u, v):
    c = np.tile(CB, (len(u), 1))
    c[(np.abs(v - (-0.2 + 1.4 * (np.abs(u) - 0.45) ** 2)) < 0.26) & (np.abs(u) < 0.88)] = CI
    return c


k.decal(H + (0, -0.118, -0.056), unit(0, -1, -0.2), (0.027, 0.016), mouth, eps=0.003, rings=16, segs=72)
# pink cheeks under the outer corners of the eyes
CHD = unit(0.58, -0.8, -0.12)
k.decal(H + CHD * 0.11 + (0, 0, -0.008), CHD, (0.02, 0.014), CHEEK, eps=0.003, rings=6, segs=32, mirror=True)

EYE_DIR = unit(0.47, -0.88, -0.02)
EYE_HALF = (0.03, 0.042)
CE, CP = srgb(EYE), srgb(PUPIL)


def eye(u, v):
    c = np.tile(CE, (len(u), 1))
    c[((u + 0.05) / 0.62) ** 2 + ((v + 0.08) / 0.7) ** 2 < 1] = CP
    c[((u - 0.2) / 0.3) ** 2 + ((v - 0.4) / 0.26) ** 2 < 1] = (1, 1, 1)
    return c


E = H + EYE_DIR * 0.108 + np.array([0, 0, 0.008])


def eyes(state):
    k.decal(E, EYE_DIR, EYE_HALF, eye_look(state, eye, CB, CI), eps=0.004, rings=20, segs=56, mirror=True)


# --- the red clouds: three wisps circling the upright ear, in the open air -------------------------------------------
for i, c in enumerate(max_clouds((-0.09, -0.1, 0.68), 0.13, 0.04, n=3, arc=300, turn=10, sweep=80, rise=0.5)):
    k.add(f"cloud{i}", c, MAX_RED, "head", fuse=False, glow=MAX_RED)

k.build(voxel=0.0064)
k.eye_states(eyes)
k.export(out)
