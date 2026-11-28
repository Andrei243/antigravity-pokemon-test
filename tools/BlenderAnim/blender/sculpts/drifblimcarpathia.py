# Drifblim-Carpathia (plan 46's Carpathian Drifblim, "the festival of lanterns"), on the skeleton and clips of the
# game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/drifblimcarpathia.py -- <Drifblim-Carpathia.glb> <out.glb>
#
# Copied from drifblim.py (which builds as it is read and takes no colours): the same balloon, scalloped pale band,
# seams, cloud with its curl, knot, eyes and the four arms' paths and bones, at the same places to the digit. Grown
# from driflooncarpathia.py (sibling) for what the line shares: the braid, the grass tuft, the painted flower, the flame.
# What the form changes, from its picture and its brief:
# - the paper is rose at the edges and top, warming to amber and a bright gold round the fire inside;
# - the pale scalloped band is peach; the seams are deeper rose;
# - the X is two crossed bundles of straw, a little toward -X, the flame glowing low in the middle toward +X;
# - painted orange folk flowers: a large one on the +X front three-quarter, one on the pale band, one on the -X side and
#   two behind;
# - the paper frill under the balloon is a skirt of dry grass tied with a red cord, a red tassel hanging from it;
# - the four ribbon arms are ropes braided of two grasses and a red thread, each tied in red and ending in a brush.
# The picture's wisps of cloud and its swung arms are dropped; the arms keep drifblim.py's rest paths.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, ring_band, srgb, inside, smoothstep, unit, eye_look, polygon, args,
                       sibling)

d = sibling("driflooncarpathia")

src, out = args()
k = Kit(src, coat="cloth")

ROSE, SEAM, AMBER, GOLD = "#D7767A", "#A9505A", "#F2AA6A", "#FBD488"
PALE, PALESEAM = "#F4C497", "#D3946E"
CLOUD, SHADE = "#F7F8FB", "#CDD6E6"
STRAWX, STRAWLINE, STRAWRIM = "#E7D48A", "#B79A4C", "#6E4E22"
EYE, EYERIM, SHINE = "#4A2A22", "#2A1814", "#F4E6D8"
PETAL, CENTRE, LEAFG = "#EE6E2A", "#F7C33C", "#7E9A3C"
RED, REDDARK = "#C23A38", "#8E2628"
SKIRT = ("#5E6B35", "#6F5A36", "#7C8442")
ROPE = ("#6D7A3E", "#B8AE6A", RED)
BRUSH = ("#B8B06A", "#9AA04E", "#C9B877")
FLAME, FLAMECORE = "#FF6A14", "#FFD03A"

C = np.array([0.0, 0.0, 0.71])
R = np.array([0.245, 0.238, 0.25])
BOTTOM = C[2] - R[2]

# --- the balloon -------------------------------------------------------------------------------------------------------
k.add("balloon", ell(C, R), ROSE, "body")

def ang(P):
    return np.arctan2(P[:, 0] - C[0], -(P[:, 1] - C[1]))
def hrad(P):
    return np.sqrt((P[:, 0] - C[0]) ** 2 + (P[:, 1] - C[1]) ** 2)
SEAMS = math.radians(45)
def seamdist(P):
    a = ang(P) - math.radians(22.5)
    a = (a + SEAMS / 2) % SEAMS - SEAMS / 2
    return np.abs(a) * hrad(P)
def palebelow(P):
    a = ang(P) - math.radians(22.5)
    t = ((a % SEAMS) / SEAMS) * 2 - 1
    h = BOTTOM + 0.125 + 0.05 * np.sqrt(np.clip(1 - t * t, 0, 1))
    return h - P[:, 2]

# the fire inside, low in the middle of the face toward +X; the paper warms round it
FD = unit(0.17, -1, -0.25)
FP, _ = d.on_surface(C, R, FD)
def near_fire(P):
    return np.linalg.norm(P - FP, axis=1)
k.paint(lambda P: (1 - smoothstep(0.06, 0.16, near_fire(P))) * 0.9, AMBER, on=["balloon"])
k.paint(lambda P: (1 - smoothstep(0.03, 0.07, near_fire(P))) * 0.9, GOLD, on=["balloon"])

E = 0.0035
k.paint(lambda P: inside(-palebelow(P), E), PALE, on=["balloon"])
k.paint(lambda P: inside(seamdist(P) - 0.0045, E) * inside(palebelow(P) + 0.004, E) * (P[:, 2] < C[2] + 0.22),
        SEAM, on=["balloon"])
k.paint(lambda P: inside(seamdist(P) - 0.0045, E) * inside(-palebelow(P), E) * (hrad(P) > 0.04),
        PALESEAM, on=["balloon"])

# --- the cloud, as drifblim.py's ----------------------------------------------------------------------------------------
CC = np.array([0.075, 0.045, 0.94])
PUFFS = [(-0.1, 0.0, -0.01, 0.055), (-0.055, -0.015, 0.035, 0.06), (0.0, -0.01, 0.05, 0.062),
         (0.055, 0.0, 0.03, 0.056), (0.095, 0.005, -0.02, 0.046), (0.045, -0.03, -0.035, 0.052),
         (-0.03, -0.035, -0.035, 0.054), (-0.1, 0.015, -0.05, 0.042), (0.0, 0.045, 0.005, 0.064),
         (-0.06, 0.04, 0.0, 0.054), (0.06, 0.04, -0.015, 0.052), (0.0, 0.0, 0.0, 0.07)]
for i, (dx, dy, dz, r) in enumerate(PUFFS):
    k.add(f"cloud{i}_", ell(CC + np.array([dx, dy, dz]), (r, r * 0.9, r * 0.85)), CLOUD, "body", surface="fur")
k.paint(lambda P: smoothstep(CC[2] - 0.0, CC[2] - 0.06, P[:, 2]) * 0.8, SHADE, on=["cloud"])
k.add("curl", blade([(0.005, 0.05, 0.97), (-0.035, 0.05, 1.005), (-0.06, 0.045, 1.04), (-0.07, 0.04, 1.065)],
                    [0.02, 0.015, 0.008, 0.002], (0, 1, 0), 0.45), CLOUD, "body", fuse=False, surface="fur")

# --- the knot: a skirt of dry grass tied with a red cord, a red tassel under it -----------------------------------------
KB = np.array([0.0, 0.0, BOTTOM + 0.0])
k.add("knot", ell(KB, (0.045, 0.045, 0.035)), SKIRT[0], "body", surface="leaf")
for i, (shape, col) in enumerate(d.tuft(KB + (0, 0, -0.004), 14, 0.095, 0.02, SKIRT, 0.9, spread=0.9)):
    k.add(f"skirt{i}", shape, col, "body", fuse=False, surface="leaf")
k.add("cord", ring_band(KB + (0, 0, -0.012), (0, 0, 1), 0.046, 0.014, thick=0.009), RED, "body", fuse=False,
      surface="cloth")
k.add("tasselknob", ell(KB + (0, -0.012, -0.05), (0.014, 0.014, 0.014)), REDDARK, "body", fuse=False, surface="cloth")
k.add("tassel", tube([KB + (0, -0.012, -0.055), KB + (0, -0.012, -0.08), KB + (0, -0.012, -0.105)],
                     [0.012, 0.017, 0.013]), RED, "body", fuse=False, surface="cloth")

# --- the four arms: braided grass and red thread, tied in red, ending in a brush of straw -------------------------------
def bezier(path, v):
    p0, p1, p2 = [np.array(p, float) for p in path]
    v = np.asarray(v, float)[:, None]
    return (1 - v) ** 2 * p0 + 2 * (1 - v) * v * p1 + v * v * p2

ARMS = [("arm", -0.1, (0.16, -0.18, 0.38), (0.25, -0.24, 0.22)),
        ("backArm", 0.1, (0.26, 0.14, 0.42), (0.43, 0.19, 0.29))]
for bone, y, mid, end in ARMS:
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1])
        path = [np.array((0.1, y, 0.5)) * m, np.array(mid) * m, np.array(end) * m]
        name = f"{bone}{sd}"
        P = bezier(path, np.linspace(0.0, 0.83, 130))
        for j, (shape, col) in enumerate(d.braid(P, [0.0118, 0.0118, 0.0072], 0.0105, 0.075, ROPE)):
            k.add(f"rope{sd}{bone}{j}", shape, col, name, fuse=False, surface="leaf")
        # the red tie and the brush beyond it, splayed round the rope's line
        tie = P[-1]
        T = P[-1] - P[-6]; T /= np.linalg.norm(T)
        k.add(f"tie{sd}{bone}", ring_band(tie, T, 0.024, 0.02, thick=0.01), RED, name, fuse=False, surface="cloth")
        a = np.cross(T, (0, 1.0, 0)); a /= np.linalg.norm(a)
        b = np.cross(T, a)
        rs = np.random.RandomState(5)
        for q in range(9):
            th = 2 * math.pi * q / 9 + rs.uniform(-0.2, 0.2)
            w = math.cos(th) * a + math.sin(th) * b
            L = 0.08 * rs.uniform(0.85, 1.1)
            p0 = tie + w * 0.008 - T * 0.006
            p2 = tie + T * L + w * 0.022
            k.add(f"brush{sd}{bone}{q}", blade([p0, (p0 + p2) / 2 + w * 0.008, p2], [0.017, 0.015, 0.004], w, 0.6),
                  BRUSH[q % 3], name, fuse=False, surface="leaf")

# --- the X: two crossed bundles of straw, a little toward -X ------------------------------------------------------------
def x_outline(w=0.3):
    pts = []
    for q in range(4):
        a = math.pi / 4 + q * math.pi / 2
        dd = np.array([math.cos(a), math.sin(a)]); sv = np.array([-dd[1], dd[0]])
        corner = np.array([math.cos(a - math.pi / 4), math.sin(a - math.pi / 4)]) * w * math.sqrt(2)
        pts += [corner, dd - sv * w, dd + sv * w]
    return polygon(np.array(pts))
CS, CSL = srgb(STRAWX), srgb(STRAWLINE)
def straw(u, v):
    c = np.tile(CS, (len(u), 1))
    a1, a2 = (u - v) / math.sqrt(2), (u + v) / math.sqrt(2)      # across each bundle
    on1 = np.abs(a1) < np.abs(a2)                               # the bundle that runs up to the right lies on top
    across = np.where(on1, a1, a2)
    c[np.abs(np.sin(across * math.pi * 3.2 / 0.3)) > 0.82] = CSL
    return c
dx = unit(-0.3, -1, -0.1)
k.decal(C + dx * R, dx, (0.073, 0.073), STRAWRIM, eps=0.0035, outline=x_outline(0.35), rings=16, segs=120)
k.decal(C + dx * R, dx, (0.064, 0.064), straw, eps=0.005, outline=x_outline(0.32), rings=16, segs=120)

# --- the flame and the painted flowers ----------------------------------------------------------------------------------
d.flame(k, C, R, FD, (0.03, 0.046), FLAME, FLAMECORE)
d.flower(k, C, R, unit(0.72, -0.5, -0.15), 0.058, PETAL, CENTRE, LEAFG)
d.flower(k, C, R, unit(-0.12, -1, -0.78), 0.04, PETAL, CENTRE, LEAFG, twist=36)
d.flower(k, C, R, unit(-0.95, -0.2, 0.05), 0.05, PETAL, CENTRE, LEAFG, twist=10)
d.flower(k, C, R, unit(0.6, 0.8, 0.12), 0.05, PETAL, CENTRE, LEAFG, twist=20)
d.flower(k, C, R, unit(-0.6, 0.8, 0.12), 0.05, PETAL, CENTRE, LEAFG, twist=-20)

k.build(voxel=0.006, smooth=3)

# --- the eyes: drifblim.py's small ovals, set wide and above the X, brown with a shine; the lid the rose paper ----------
CE, CR, CH, CL, CLINE = srgb(EYE), srgb(EYERIM), srgb(SHINE), srgb(ROSE), srgb(EYERIM)
def eye(u, v):
    c = np.tile(CE, (len(u), 1))
    c[u * u + v * v > 0.62] = CR
    c[(u + 0.15) ** 2 + (v - 0.35) ** 2 < 0.09] = CH
    return c
def eyes(state):
    for s in (1, -1):
        dn = unit(s * 0.62, -0.75, 0.3)
        look = eye_look(state, eye, CL, CLINE, line=0.2)
        lk = look if s > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
        k.decal(C + dn * R, dn, (0.019, 0.026), lk, eps=0.004, rings=20, segs=56)
k.eye_states(eyes)
k.export(out)
