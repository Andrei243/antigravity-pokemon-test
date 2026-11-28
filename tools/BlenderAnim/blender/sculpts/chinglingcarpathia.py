# Chingling-Carpathia (plan 48, for plan 46), sculpted on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/chinglingcarpathia.py -- <Chingling-Carpathia.glb> <out.glb>
#
# The little toaca: Chingling carved of pale beech wood. Grown by copying chingling.py (which builds as it is read, so
# it cannot be imported): the same round body, knob, arms, feet, cords and small upright eyes on the same joints; what
# the form's picture changes is laid on that frame.
# From the picture (docs/art/reference/gemini/carpathia/11433-Carpathian-Chingling.jpg): the bell is a ball of pale
# beech; the thin seam is now a wide dark slot of a smile rimmed in green, the toaca's sounding slit, with a little
# wooden striker sitting in it; a folk band round the lower body (a green line, red teeth, a dark brown band) and a
# green zigzag star round the crown with red teeth inside it and a dark brown middle; the arms and feet are round
# wooden pegs; the two cords are braids banded green, red and cream, wrapped in cream near their ends and ending in
# bushy tassels of green, red and cream. The side openings of the bell are gone (the slot is the opening).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, tri, eye_look, args

src, out = args()
k = Kit(src, coat="shell")

WOOD, PEG, INK, GREEN, RED, CREAM, DARK = "#E0C79C", "#D8BC8C", "#3B2620", "#3F7A3A", "#A8363A", "#E6D2A2", "#4E3024"
C = np.array([0.0, 0.0, 0.215])
R = np.array([0.145, 0.132, 0.132])
KNOB = np.array([0.0, 0.075, 0.325])

# The body, the knob on its back, the arms and feet as round pegs
k.add("bell", ell(C, R), WOOD, "body")
k.add("knob", ell(KNOB, (0.032, 0.032, 0.03)), PEG, "body")
arm_d = unit(math.cos(math.radians(28)), -0.3, -math.sin(math.radians(28)))
a0 = np.array([0.125, -0.03, 0.2])
k.add("arm", tube([a0, a0 + arm_d * 0.04, a0 + arm_d * 0.062], [0.024, 0.024, 0.022]), PEG, "arm{s}",
      mirror=True)
k.add("foot", tube([(0.06, -0.06, 0.1), (0.062, -0.074, 0.07), (0.063, -0.08, 0.055)], [0.025, 0.025, 0.024]),
      PEG, "leg{s}", mirror=True)


def arc(P):
    """Each point's place round the body's front: arc length from the middle of the face (+ toward +X) and height."""
    q = P - C
    return np.arctan2(q[:, 0], -q[:, 1]) * R[0], P[:, 2]


# The slot: a wide smile of a dark slit rimmed in green, the toaca's sounding opening
Z0, BEND, L, HW, RIM = C[2] - 0.045, 1.5, 0.102, 0.016, 0.008
def slot_dist(P):
    s, z = arc(P)
    sc = np.clip(s, -L, L)
    d = np.sqrt((s - sc) ** 2 + (z - (Z0 + BEND * sc * sc)) ** 2)
    return d * (P[:, 1] < 0.0) + 9 * (P[:, 1] >= 0.0)
k.paint(lambda P: inside(slot_dist(P) - (HW + RIM), 0.0015), GREEN, on=["bell"])
k.paint(lambda P: inside(slot_dist(P) - HW, 0.0015), DARK, on=["bell"])

# The folk band round the lower body: a green line, red teeth hanging from it, a dark brown band under them
ZB = C[2] - 0.078
def teeth(P):
    th = np.arctan2(P[:, 0], -P[:, 1])
    t = tri(th * 22 / (2 * math.pi))                         # 22 teeth round the body
    z = P[:, 2]
    return inside(z - (ZB - 0.005), 0.002) * inside((ZB - 0.005 - 0.009 * (1 - t)) - z, 0.002)
k.paint(lambda P: inside(P[:, 2] - ZB, 0.002) * inside((ZB - 0.005) - P[:, 2], 0.002), GREEN, on=["bell"])
k.paint(teeth, RED, on=["bell"])
k.paint(lambda P: inside(P[:, 2] - (ZB - 0.026), 0.002) * inside((ZB - 0.034) - P[:, 2], 0.002), DARK, on=["bell"])

# The crown: a green zigzag star round the top, red teeth inside it, a dark brown middle (the knob stays wood)
def crown(level, depth, n):
    def m(P):
        q = P - C
        th = np.arctan2(q[:, 0], -q[:, 1])
        edge = level - depth * tri(th * n / (2 * math.pi))
        return inside(edge - q[:, 2], 0.0015) * (np.linalg.norm(P - KNOB, axis=1) > 0.045)
    return m
k.paint(crown(0.104, 0.016, 10), GREEN, on=["bell"])
k.paint(crown(0.118, 0.01, 10), RED, on=["bell"])
k.paint(crown(0.127, 0.0, 10), DARK, on=["bell"])


# The two cords: thick plaited braids fused to the knob, rising up and a little back and curling over toward +X as
# the picture has them; their plaits are paint in chevrons of green, red and cream round each cord's own line; each
# ends in a cream wrap and a short flared brush of green, red and cream strands.
def bez(p0, p1, p2, t):
    t = np.asarray(t)[:, None]
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2

CORDS = [  # (start at the knob, control, end) for each braid
    (np.array([0.0, 0.07, 0.33]), np.array([-0.005, 0.11, 0.44]), np.array([0.07, 0.13, 0.452])),
    (np.array([0.02, 0.06, 0.322]), np.array([0.065, 0.14, 0.385]), np.array([0.1, 0.13, 0.352])),
]
CORD_R0, CORD_R1, NS = 0.042, 0.034, 9
PLAIT = [GREEN, RED, CREAM]
lines = []
for i, (p0, p1, p2) in enumerate(CORDS):
    ts = np.linspace(0, 1, NS)
    k.add(f"cord{i}", tube(bez(p0, p1, p2, ts), [CORD_R0 + (CORD_R1 - CORD_R0) * t for t in ts]), GREEN, "body",
          surface="cloth")
    T = np.linspace(0, 1, 240)
    Q = bez(p0, p1, p2, T)
    D = np.gradient(Q, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True)
    up = np.array([0, -1.0, 0.4]); Nn = up - D * (D @ up)[:, None]; Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
    lines.append((Q, D, Nn, T))


def plait(which):
    """Chevrons along each cord: the strand a point lies on, by its place along the cord and round it."""
    def m(P):
        best = np.full(len(P), 9.0); ph = np.zeros(len(P))
        for Q, D, Nn, T in lines:
            j = np.concatenate([((P[a:a + 4000, None, :] - Q[None]) ** 2).sum(2).argmin(1)
                                for a in range(0, len(P), 4000)]).astype(int)
            dist = np.linalg.norm(P - Q[j], axis=1)
            q = P - Q[j]
            x = (q * Nn[j]).sum(1); y = (q * np.cross(D[j], Nn[j])).sum(1)
            ang = np.arctan2(y, x)
            p = T[j] * 2.6 + 0.5 * np.abs(ang) / math.pi
            take = dist < best
            best = np.where(take, dist, best); ph = np.where(take, p, ph)
        strand = np.floor(ph * 3).astype(int) % 3
        return ((strand == which) * (best < CORD_R0 + 0.02)).astype(float)
    return m
for which in (1, 2):
    k.paint(plait(which), PLAIT[which], on=["cord"])

for i, (p0, p1, p2) in enumerate(CORDS):
    end = bez(p0, p1, p2, [1.0])[0]
    D = end - bez(p0, p1, p2, [0.96])[0]; D /= np.linalg.norm(D)
    up = np.array([0, 0, 1.0]); n = up - D * np.dot(up, D); n /= np.linalg.norm(n)
    w = np.cross(D, n)
    # the cream wrap tying the brush
    k.add(f"wrap{i}", tube([end - D * 0.012, end + D * 0.004, end + D * 0.016], [0.039, 0.04, 0.038]), CREAM,
          "body", fuse=False, surface="cloth")
    # a short flared brush: a strand in the middle and eight round it, splaying out
    base = end + D * 0.008
    dirs = [(0.0, 0.0)] + [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    for j, (cx, cy) in enumerate(dirs):
        f = D + 0.4 * (cx * n + cy * w); f /= np.linalg.norm(f)
        b0 = base + 0.02 * (cx * n + cy * w)
        k.add(f"brush{i}_{j}", tube([b0, b0 + f * 0.022, b0 + f * 0.04], [0.0125, 0.0125, 0.0105]),
              PLAIT[j % 3], "body", fuse=False, surface="cloth")

# The striker: a little wooden peg sitting in the slot, low in its middle
k.add("striker", ell(C + unit(0.06, -1, -0.32) * (R - 0.012), (0.024, 0.016, 0.014), rot=(-18, 0, 0)), PEG, "body",
      fuse=False)

# The eyes: small dark upright ovals above the slot, as Chingling's
CW, CI = srgb(WOOD), srgb(INK)
def eye(u, v):
    c = np.tile(CI, (len(u), 1))
    c[((u - 0.25) / 0.22) ** 2 + ((v - 0.45) / 0.2) ** 2 < 1] = srgb("#7A5A48")
    return c
def eyes(state):
    for s in (1, -1):
        dn = unit(s * 0.42, -0.9, 0.12)
        e = C + dn * R
        look = eye_look(state, eye, CW, CI, line=0.2)
        lk = look if s > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
        k.decal(e, dn, (0.0145, 0.023), lk, eps=0.003, rings=20, segs=56)

k.build(voxel=0.004, smooth=3)
k.eye_states(eyes)
k.export(out)
