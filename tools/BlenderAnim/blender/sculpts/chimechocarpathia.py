# Chimecho-Carpathia (plan 48, for plan 46), sculpted on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/chimechocarpathia.py -- <Chimecho-Carpathia.glb> <out.glb>
#
# The wooden chime: Chimecho carved of pale wood. Grown by copying chimecho.py (which builds as it is read, so it
# cannot be imported): the same flat-bottomed head, nubs of arms, hollow underneath, stalk and ribbon of a tail on the
# same joints; what the form's picture changes is laid on that frame, and the family's way is chinglingcarpathia.py's
# (the same wood, green, red, cream and dark brown, the same small dark eyes and dark slot of a mouth).
# From the picture (docs/art/reference/gemini/carpathia/11358-Carpathian-Chimecho.jpg): the head is a ball of pale
# carved wood; two raised rope-twist bands go round it, one above the eyes and one below the mouth; a zigzag folk
# band of green and red teeth round the crown and another round the underside; a carved spiral on each side with
# short green and red bars under it on the +X side; two small dark eyes and a long dark slot of a mouth; on top, in
# the sucker's place, a wooden bead with a braided loop of red, green and cream; underneath a short braided cord to
# the tail, which is a woven strip of red cloth with cream and green folk bands across it and a fringe at its foot.
# The wooden-brown sound rings beside it are a drawn effect and are not built.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, sheet, srgb, inside, smoothstep, unit, tri, eye_look, args

src, out = args()
k = Kit(src, coat="shell")

WOOD, PEG, INK, GREEN, RED, CREAM, DARK = "#E0C79C", "#D8BC8C", "#3B2620", "#3F7A3A", "#B03A36", "#E6D2A2", "#4E3024"
TAN, CARVE, HOLLOW = "#B39066", "#9A7650", "#5A4030"
H = np.array([0.0, 0.0, 0.652])
R = np.array([0.125, 0.115, 0.092])
LOW = 0.8                      # the head's underside is flattened by this
E_ = 0.0025


def flatbottom(V):
    V = V.copy()
    V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * LOW, V[:, 2])
    return V


# --- the head, its nubs of arms, the hollow underneath -------------------------------------------------------
k.add("head", ell(H, R, deform=flatbottom), WOOD, "body")
k.add("nub", ell((0.122, -0.035, 0.6), (0.036, 0.026, 0.024), rot=(0, 34, 0)), WOOD, "arm{s}", mirror=True)
k.add("mouth", ell((0, 0, 0.583), (0.07, 0.064, 0.026)), HOLLOW, "body", carve=True)


# --- the rope-twist bands: a raised rope round the head above the eyes and below the mouth --------------------
def rope(name, dz, n=40):
    semi = R[2] if dz > 0 else R[2] * LOW
    f = math.sqrt(max(0.0, 1 - (dz / semi) ** 2))
    rx, ry = R[0] * f, R[1] * f
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1.04) / n
        ts = np.linspace(t0, t1, 3)
        pts = [(rx * math.sin(t), -ry * math.cos(t), H[2] + dz) for t in ts]
        k.add(f"{name}{i}", tube(pts, [0.0068] * 3), CREAM if i % 2 == 0 else TAN, "body", fuse=False,
              surface="shell")
rope("ropeup", 0.06)
rope("ropelow", -0.04)


# --- the folk bands: green and red teeth round the crown and round the underside --------------------------------
def band(z_line, z_tooth, n):
    def m(P):
        th = np.arctan2(P[:, 0], -P[:, 1])
        t = 0.5 * (1 - tri(th * n / (2 * math.pi)))          # 0..1 along each tooth
        edge = z_line + (z_tooth - z_line) * t
        if z_tooth > z_line:
            tooth = inside(z_line - P[:, 2], E_) * inside(P[:, 2] - edge, E_)
        else:
            tooth = inside(P[:, 2] - z_line, E_) * inside(edge - P[:, 2], E_)
        return tooth * (np.linalg.norm(P - H, axis=1) < 0.16)
    return m
near = lambda P: np.linalg.norm(P - H, axis=1) < 0.16
# above the upper rope: a green line, red teeth rising from it, a dark brown ring round the bead
k.paint(lambda P: inside(P[:, 2] - 0.726, E_) * inside(0.721 - P[:, 2], E_) * near(P), GREEN, on=["head"])
k.paint(band(0.726, 0.737, 16), RED, on=["head"])
k.paint(lambda P: inside(0.739 - P[:, 2], E_) * near(P), DARK, on=["head"])
# below the lower rope: a green line, red teeth hanging from it
k.paint(lambda P: inside(P[:, 2] - 0.603, E_) * inside(0.598 - P[:, 2], E_) * near(P), GREEN, on=["head"])
k.paint(band(0.598, 0.588, 16), RED, on=["head"])


# --- the carved side: green and red bars on the +X side under its spiral --------------------------------------
BARS = [(0.95, 1.55, 0.648, 0.655, GREEN), (1.05, 1.6, 0.636, 0.643, RED)]
for a0, a1, z0, z1, col in BARS:
    def bar(P, a0=a0, a1=a1, z0=z0, z1=z1):
        q = P - H
        a = np.arctan2(q[:, 0], -q[:, 1])
        return (inside(a0 - a, 0.008) * inside(a - a1, 0.008) * inside(z0 - P[:, 2], E_) * inside(P[:, 2] - z1, E_)
                * (np.linalg.norm(q, axis=1) < 0.16))
    k.paint(bar, col, on=["head"])

# --- the top: a wooden bead and a braided loop in the sucker's place -------------------------------------------
k.add("bead", ell((0, 0.0, 0.758), (0.027, 0.027, 0.024)), PEG, "body", fuse=False, surface="shell")
LOOP = [RED, GREEN, CREAM]
NL = 18
for i in range(NL):
    ts = np.linspace(2 * math.pi * i / NL, 2 * math.pi * (i + 1.08) / NL, 3)
    pts = [(0.034 * math.sin(t) * (0.55 + 0.45 * math.sin(t / 2)), 0.0, 0.777 + 0.085 * (1 - math.cos(t)) / 2)
           for t in ts]
    k.add(f"loop{i}", tube(pts, [0.0115] * 3), LOOP[i % 3], "body", fuse=False, surface="cloth")

# --- the braided cord under the head and the woven strip of a tail ---------------------------------------------
NC = 5
for i in range(NC):
    z0, z1 = 0.6 - 0.11 * i / NC, 0.6 - 0.11 * (i + 1.08) / NC
    k.add(f"cord{i}", tube([(0, 0, z0), (0, 0, (z0 + z1) / 2), (0, 0, z1)], [0.0125] * 3),
          GREEN if i % 2 == 0 else RED, "tail", fuse=False, surface="cloth")
k.add("neck", blade([(0, 0.0, 0.5), (0, 0.0, 0.485), (0, 0.0, 0.458)], [0.013, 0.016, 0.034], (0, 1, 0), 0.55),
      RED, "tail", fuse=False, surface="cloth")

TOP, LEN = 0.462, 0.4
def ribbon(v0, v1, thick_out=0.0, ua=0.0, ub=1.0):
    """The tail's middle surface from v0(u) to v1(u) along it (0 the top), across from ua to ub."""
    def at(u, v):
        uu = ua + (ub - ua) * u
        a, b = v0(uu), v1(uu)
        v = a + (b - a) * (0.015 + 0.97 * v)
        c = 2 * uu - 1
        w = (0.056 + 0.08 * np.minimum(v, 1) ** 2) * (0.6 + 0.4 * np.clip(v / 0.06, 0, 1) ** 0.5) * (1 + thick_out)
        x = c * w + 0.025 * v ** 2
        z = TOP - LEN * v - 0.022 * np.minimum(v, 1) ** 4 * c
        y = 0.018 * np.sin(np.pi * np.minimum(v, 1)) - 0.025 * v ** 2
        return np.stack([x, y, z], -1)
    return at

const = lambda x: (lambda u: 0 * u + x)
k.add("tail", sheet(ribbon(const(0.0), const(1.0)), 22, 64, 0.022), RED, "tail", fuse=False, surface="cloth")
# the folk bands across it: green with a cream middle near the top and the foot, a green zigzag between
for name, a, b, col, th, to in (("bandtop", 0.05, 0.15, GREEN, 0.03, 0.02), ("bandtopin", 0.068, 0.132, CREAM, 0.036, 0.035),
                                ("bandlow", 0.64, 0.82, GREEN, 0.03, 0.02), ("bandlowin", 0.665, 0.795, CREAM, 0.036, 0.035)):
    k.add(name, sheet(ribbon(const(a), const(b), to), 22, 12, th), col, "tail", fuse=False, surface="cloth")
zig = lambda off: (lambda u: off + 0.035 * tri(u * 3.5))
k.add("bandzig", sheet(ribbon(zig(0.3), zig(0.36), 0.02), 49, 10, 0.03), GREEN, "tail", fuse=False, surface="cloth")
k.add("bandlowzig", sheet(ribbon(zig(0.705), zig(0.755), 0.05), 49, 8, 0.042), RED, "tail", fuse=False,
      surface="cloth")
# the fringe at its foot: short thick tabs
NT = 7
for i in range(NT):
    ua, ub = (i + 0.18) / NT, (i + 0.82) / NT
    k.add(f"fringe{i}", sheet(ribbon(const(0.985), const(1.075), 0.0, ua, ub), 5, 6, 0.022), "#962E2C", "tail",
          fuse=False, surface="cloth")

# --- the face: small dark eyes; a long dark slot of a mouth; a carved spiral on each side ----------------------
CW, CI = srgb(WOOD), srgb(INK)
def slot_outline(th):
    return 1.0 / (np.abs(np.cos(th)) ** 5 + np.abs(np.sin(th)) ** 5) ** 0.2
md = unit(0.03, -1, -0.12)
k.decal(H + md * R, md, (0.068, 0.017), srgb(DARK), eps=0.004, outline=slot_outline, rings=10, segs=120)

CC = srgb(CARVE)
def spiral(u, v):
    c = np.tile(CW, (len(u), 1))
    r = np.sqrt(u * u + v * v); a = np.arctan2(v, u) / (2 * math.pi)
    ph = (r * 2.6 - a) % 1.0
    c[(np.abs(ph - 0.5) < 0.17) & (r < 0.92) & (r > 0.08)] = CC
    return c
sd = unit(0.9, -0.38, 0.28)
k.decal(H + sd * R, sd, (0.034, 0.034), spiral, eps=0.003, rings=16, segs=56, mirror=True)

def eye(u, v):
    c = np.tile(CI, (len(u), 1))
    c[((u - 0.25) / 0.24) ** 2 + ((v - 0.35) / 0.24) ** 2 < 1] = srgb("#7A5A48")
    return c
def eyes(state):
    for s in (1, -1):
        dn = unit(s * 0.42, -0.86, 0.35)
        e = H + dn * R
        look = eye_look(state, eye, CW, CI, line=0.18)
        lk = look if s > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
        k.decal(e, dn, (0.0165, 0.02), lk, eps=0.003, rings=20, segs=56)

k.build(voxel=0.004, smooth=3)
k.eye_states(eyes)
k.export(out)
