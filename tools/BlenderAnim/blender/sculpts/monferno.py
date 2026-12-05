# Monferno sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/monferno.py -- <the export's Monferno.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, leaf, polygon, spline, srgb, inside, unit, eye_look, on_ell, args

src, out = args()
k = Kit(src, coat="fur")

# The line's fur deepens from Chimchar's orange to Infernape's, and its flame reddens: Monferno stands between
ORANGE, TAN, WHITE, INNER = "#EC862E", "#EBCFA6", "#FBF7EF", "#D8A888"
BLUE, RED, GOLD = "#2F80CC", "#E2452C", "#F4C43C"
FLAME, CORE = "#EC4E2A", "#FFD43F"
E = 0.003           # a painted edge under a voxel wide

# The export's joints: body (0, 0, 0.48), head (0, 0, 0.66), ears (+-0.2, 0, 0.87), arms (+-0.16, 0, 0.58),
# legs (+-0.1, 0, 0.32), tail (0, 0.12, 0.36), flame (0, 0.42, 0.7)

def outline(pts, cap=1.8):
    """A patch's outline from a polygon in its own u and v, asked once an angle."""
    f, seen = polygon(pts), {}
    def r(th):
        key = round(th, 9)
        if key not in seen:
            seen[key] = min(f(th), cap)
        return seen[key]
    return r

# The head: a round ball a little wider than tall on the neck's joint, a muzzle standing forward low on its face
H, HR = np.array([0, -0.01, 0.85]), np.array([0.22, 0.2, 0.2])
k.add("head", ell(H, HR), ORANGE, "head")
MZ, MR = np.array([0, -0.19, 0.736]), np.array([0.095, 0.065, 0.058])
k.add("muzzle", ell(MZ, MR), TAN, "head")
# Big round ears, tan like the face, level with the eyes and turned a little outward (their rims further back)
EAR, TURN = np.array([0.255, 0.0, 0.865]), 18
k.add("ear", ell(EAR, (0.098, 0.034, 0.105), rot=(0, 0, TURN)), TAN, "ear{s}", mirror=True)
# The crown's lick of fur: short, pointed and swept back
k.add("tuft", tube([(0, 0.0, 0.985), (0, 0.02, 1.045), (0, 0.06, 1.085), (0, 0.105, 1.095)],
                   [0.058, 0.04, 0.02, 0.004]), ORANGE, "head")

# A slim body, narrower at the chest than at the hips
def pear(V):
    V = V.copy()
    t = np.clip(V[:, 2], 0, 1)
    s = 1 - 0.22 * t ** 1.5
    V[:, 0] *= s; V[:, 1] *= s
    return V
k.add("torso", ell((0, 0.005, 0.5), (0.118, 0.102, 0.18), deform=pear), ORANGE, "body")
# The white ruff under the chin: a bib of five pointed tufts that fan down over the chest
k.add("ruff", ell((0, -0.075, 0.672), (0.1, 0.062, 0.038)), WHITE, "body")
for i, a in enumerate((-66, -33, 0, 33, 66)):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    k.add(f"ruff{i}", leaf((0.085 * s, -0.045 - 0.055 * c, 0.69), (0.22 * s, -0.22 * c, -0.97),
                           0.125 - 0.022 * abs(a) / 66, 0.05, 0.03), WHITE, "body")
# Long thin arms from the shoulders' joints, a golden band above each wrist, big tan hands: a palm, three long
# fingers and a thumb
k.add("arm", tube([(0.09, 0, 0.6), (0.17, 0, 0.53), (0.215, -0.01, 0.43), (0.245, -0.03, 0.32)],
                  [0.036, 0.034, 0.03, 0.03]), ORANGE, "arm{s}", mirror=True)
k.add("hand", ell((0.255, -0.035, 0.262), (0.05, 0.04, 0.056)), TAN, "arm{s}", mirror=True)
for i, (x, y, z) in enumerate([(0.228, -0.05, 0.2), (0.257, -0.058, 0.19), (0.286, -0.048, 0.2)]):
    k.add(f"finger{i}", ell((x, y, z), (0.017, 0.017, 0.042)), TAN, "arm{s}", mirror=True)
k.add("thumb", ell((0.21, -0.055, 0.252), (0.016, 0.018, 0.034), rot=(0, 25, 0)), TAN, "arm{s}", mirror=True)
k.paint(lambda P: inside(np.abs(P[:, 2] - 0.358) - 0.02, E), GOLD, on=["arm"])
# Legs on the hips' joints, orange down to the ankle, and big tan feet of three toes
k.add("leg", tube([(0.075, 0, 0.38), (0.095, -0.01, 0.24), (0.105, 0, 0.085)], [0.052, 0.042, 0.034]), ORANGE,
      "leg{s}", mirror=True)
FOOT = (0.11, -0.055)
k.add("foot", ell((FOOT[0], FOOT[1], 0.04), (0.064, 0.11, 0.04)), TAN, "leg{s}", mirror=True)
for i, a in enumerate((-30, 0, 30)):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    k.add(f"toe{i}", ell((FOOT[0] + 0.056 * s, FOOT[1] - 0.095 * c, 0.032), (0.026, 0.042, 0.03), rot=(0, 0, a)), TAN,
          "leg{s}", mirror=True)

# The long thin tail from its joint, curling up behind to the flame's joint
k.add("tail", tube([(0, 0.08, 0.38), (0, 0.2, 0.3), (0, 0.33, 0.31), (0, 0.42, 0.42), (0, 0.435, 0.56), (0, 0.42, 0.7)],
                   [0.03, 0.027, 0.025, 0.024, 0.023, 0.022]), ORANGE, "tail")
# The flame at its tip, standing on the flame's joint and leaning to the model's +X, where both boards see it past
# the head: a red-orange tongue with two smaller ones licking out to its sides, and a yellow heart at its foot that
# is thicker than the tongue from front to back, so it shows through both of its faces
def teardrop(V):
    V = V.copy()
    t = np.clip(V[:, 2], -1, 1)
    w = np.sqrt(np.clip(1 + t, 0, None)) * np.clip(1 - t, 0, None) ** 1.2 / 1.16
    V[:, 0] *= w; V[:, 1] *= w
    return V
def join(*shapes):
    V, F, off = [], [], 0
    for v, f in shapes:
        V.append(v); F.extend([[i + off for i in q] for q in f]); off += len(v)
    return np.vstack(V), F
BACK, SIDE = -10, 32
AXIS = np.array([math.sin(math.radians(SIDE)) * math.cos(math.radians(BACK)), -math.sin(math.radians(BACK)),
                 math.cos(math.radians(SIDE)) * math.cos(math.radians(BACK))])
FC = np.array([0.0, 0.42, 0.7]) + AXIS * 0.17
k.add("flame", join(ell(FC, (0.088, 0.048, 0.185), rot=(BACK, SIDE, 0), deform=teardrop),
                    ell(FC + (-0.06, 0.0, -0.05), (0.042, 0.033, 0.108), rot=(BACK, SIDE - 36, 0), deform=teardrop),
                    ell(FC + (0.066, 0.01, -0.024), (0.038, 0.031, 0.098), rot=(BACK, SIDE + 36, 0), deform=teardrop)),
      FLAME, "flame", fuse=False, glow="#FF6226")
k.add("flamecore", ell(FC - AXIS * 0.08, (0.052, 0.064, 0.092), rot=(BACK, SIDE, 0), deform=teardrop), CORE, "flame",
      fuse=False, glow="#FFE070")

# The face. Its lower half is tan: the cheeks up to the eyes, the muzzle and the chin, a round-cornered field
def lower_face(P):
    r = (np.abs(P[:, 0] / 0.185) ** 3 + np.abs((P[:, 2] - 0.745) / 0.112) ** 3) ** (1 / 3)
    return inside((r - 1) * 0.11, E) * inside(P[:, 1] + 0.03, 0.004)
k.paint(lower_face, TAN, on=["head", "muzzle"])
# Everything about an eye is laid in the eye's own plane (p outward, q up, in metres from the eye's middle): the
# brow is one straight line there, sloping down to the nose, that cuts the eye's top and is the blue mask's lower edge
EP, EN = on_ell(H, HR, (0.46, -0.89, -0.01))
right = np.cross((0, 0, 1.0), EN); right /= np.linalg.norm(right)
up = np.cross(EN, right)
EA, EB = 0.05, 0.056
C0, C1 = 0.45, 0.3                      # the brow's line in the eye's own u and v: v = C0 + C1 u
def brow(p):
    return EB * (C0 + C1 * p / EA)
def on_head(p, q):
    """The head's point under a point of the eye's plane."""
    o = EP + right * p + up * q + EN * 0.3
    a, b, c = ((EN / HR) ** 2).sum(), -2 * ((o - H) / HR) @ (EN / HR), (((o - H) / HR) ** 2).sum() - 1
    return o - EN * (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)
# The blue mask: a lobe over each eye, arched on top, that comes down round the eye's outer corner; the two meet
# over the nose. Its lower edge runs a hair under the brow's line and then behind the eye, which lies over it
arch = spline([(0.052, -0.036), (0.07, -0.016), (0.079, 0.014), (0.075, 0.048), (0.057, 0.072), (0.03, 0.084),
               (0.0, 0.087), (-0.032, 0.083), (-0.062, 0.07), (-0.086, 0.052), (-0.102, 0.03)], per=5)
LC, LH = (-0.012, 0.03), (0.1, 0.07)
lobe = [(-0.102, brow(-0.102) - 0.004), (-0.044, brow(-0.044) - 0.004), (0.0, -0.02), (0.03, -0.036)] \
    + [tuple(p) for p in arch]
k.decal(EP + right * LC[0] + up * LC[1], EN, LH, BLUE, eps=0.003, rings=14, segs=96, mirror=True, mirror_outline=True,
        outline=outline([((p - LC[0]) / LH[0], (q - LC[1]) / LH[1]) for p, q in lobe]))
# The red wedge between the eyes: its top is the brows' V, its point the nose on the muzzle
lo, hi = -0.13, -0.06
for _ in range(40):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if on_head(mid, brow(mid))[0] < 0 else (lo, mid)
arm = [on_head(p, brow(p))[[0, 2]] for p in np.linspace(hi, -0.042, 4)]
arm[0][0] = 0.0
NOSE = 0.77
wedge = [tuple(p) for p in arm] + [(0.017, NOSE + 0.018), (0.009, NOSE + 0.005), (0.0, NOSE), (-0.009, NOSE + 0.005),
                                   (-0.017, NOSE + 0.018)] + [(-p[0], p[1]) for p in arm[:0:-1]]
WZ, WH = (arm[0][1] + NOSE) / 2, (0.055, 0.045)
k.decal((0, -0.3, WZ), (0, -1, 0), WH, RED, eps=0.0045, rings=10, segs=72,
        outline=outline([(x / WH[0], (z - WZ) / WH[1]) for x, z in wedge]))
# The open grin low on the muzzle, its corners turned up, a fang at one side and the tongue below
MOUTH, TONGUE = srgb("#7A2420"), srgb("#E9705A")
def mouth(u, v):
    c = np.tile(MOUTH, (len(u), 1))
    c[v < -0.12] = TONGUE
    c[(v > 0.05) & (np.abs(u + 0.5) < 0.2 * (v - 0.05) / 0.4)] = (1, 1, 1)
    return c
grin = [(-1, 0.6), (-0.5, 0.45), (0, 0.4), (0.5, 0.45), (1, 0.6), (0.85, 0.1), (0.45, -0.4), (0, -0.6), (-0.45, -0.4),
        (-0.85, 0.1)]
k.decal((0, -0.255, 0.714), unit(0, -1, -0.3), (0.05, 0.028), mouth, eps=0.004, rings=10, segs=64, outline=outline(grin))
# The tan belly, from under the ruff's points to between the legs
k.decal((0, -0.1, 0.465), (0, -1, 0), (0.08, 0.1), TAN, eps=0.003, rings=12, segs=40)
# The ear's hollow, a shade deeper, laid along the ear's own facing, clear of the head
en = np.array([math.sin(math.radians(TURN)), -math.cos(math.radians(TURN)), 0])
ex = np.array([math.cos(math.radians(TURN)), math.sin(math.radians(TURN)), 0])
k.decal(EAR + ex * 0.03 + en * 0.03, en, (0.052, 0.07), INNER, eps=0.003, rings=8, segs=40, mirror=True)

# The eyes: white under the brow's line, a big dark pupil that the lid cuts, a dark lid along the brow. Shut, the
# lid is the cheek's tan; fierce, the blue brow comes down over the eye
root = math.sqrt((C0 * C1) ** 2 - (1 + C1 * C1) * (C0 * C0 - 1))
ua, ub = (-C0 * C1 - root) / (1 + C1 * C1), (-C0 * C1 + root) / (1 + C1 * C1)      # where the brow meets the eye's round
t0, t1 = math.atan2(C0 + C1 * ua, ua) % (2 * math.pi), math.atan2(C0 + C1 * ub, ub) + 2 * math.pi
EYE = outline([(math.cos(t), math.sin(t)) for t in np.linspace(t0, t1, 48)])
DARK, LID, BROW = srgb("#1E1410"), srgb(TAN), srgb(BLUE)
def eye(u, v):
    c = np.tile(np.array([1.0, 1.0, 1.0]), (len(u), 1))
    c[((u + 0.08) / 0.42) ** 2 + ((v + 0.1) / 0.55) ** 2 < 1] = DARK
    c[v > C0 + C1 * u - 0.13] = DARK
    return c
def fierce(u, v):
    c = eye(u, v)
    edge = 0.12 + 0.5 * u
    c[v > edge] = BROW
    c[np.abs(v - edge) < 0.13] = DARK
    return c
def eyes(state):
    look = fierce if state == "Fierce" else eye_look(state, eye, LID, DARK)
    k.decal(EP, EN, (EA, EB), look, eps=0.009, rings=20, segs=56, outline=EYE, mirror=True, mirror_outline=True)
    if state == "Open":
        # The open eye's highlight is a patch of its own, or its edge is a star's
        k.decal(EP + right * 0.06 * EA + up * 0.08 * EB, EN, (0.17 * EA, 0.17 * EB), "#FFFFFF", eps=0.011, rings=4,
                segs=24, mirror=True)

k.build(voxel=0.007)
k.eye_states(eyes)
k.export(out)
