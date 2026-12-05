# Chimchar sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chimchar.py -- <the export's Chimchar.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, polygon, srgb, inside, unit, eye_look, on_ell, args

src, out = args()
k = Kit(src, coat="fur")

ORANGE, CREAM, RED, LINING, FLAME, CORE = "#F0902E", "#F7E0A2", "#E2452C", "#E65048", "#EF5A2B", "#FFD43F"
INK = "#8A4A2A"
E = 0.003           # a painted edge under a voxel wide

# The export's joints: body (0, 0, 0.4), head (0, 0, 0.58), ears (+-0.2, 0, 0.79), arms (+-0.16, 0, 0.5),
# legs (+-0.1, 0, 0.24), flame (0, 0.16, 0.3)

# The head is the design's largest part, wider than it is tall, and stands on the neck's joint: nearly half the
# standing height without the tuft
H, HR = np.array([0, -0.01, 0.755]), np.array([0.255, 0.225, 0.225])
k.add("head", ell(H, HR), ORANGE, "head")
# A low muzzle under the eyes
MZ, MR = np.array([0, -0.18, 0.624]), np.array([0.076, 0.05, 0.05])
k.add("muzzle", ell(MZ, MR), CREAM, "head")
# Big round ears at the head's sides, level with its middle, turned a little outward (their rims further back)
EAR, TURN = np.array([0.27, 0.0, 0.75]), 20
k.add("ear", ell(EAR, (0.1, 0.036, 0.115), rot=(0, 0, TURN)), CREAM, "ear{s}", mirror=True)
# The tuft: a fat dollop of hair on the crown that narrows in a lazy S to a small hooked tip
k.add("tuft", tube([(0, -0.005, 0.94), (-0.006, -0.005, 0.995), (-0.03, -0.005, 1.045), (-0.012, -0.005, 1.086),
                    (0.03, -0.005, 1.102), (0.064, -0.005, 1.082)],
                   [0.102, 0.092, 0.06, 0.04, 0.022, 0.007]), ORANGE, "head")

# A small pear of a body: narrow at the chest, round at the belly and hips
def pear(V):
    V = V.copy()
    t = np.clip(V[:, 2], 0, 1)
    s = 1 - 0.3 * t ** 1.5
    V[:, 0] *= s; V[:, 1] *= s
    return V
k.add("torso", ell((0, 0.005, 0.37), (0.128, 0.108, 0.185), deform=pear), ORANGE, "body")
# Long thin arms that hang from the shoulders' joints, with big hands: a palm, three fingers and a thumb
k.add("arm", tube([(0.085, 0, 0.5), (0.165, 0, 0.47), (0.228, -0.008, 0.37), (0.262, -0.02, 0.265)],
                  [0.036, 0.036, 0.031, 0.029]), ORANGE, "arm{s}", mirror=True)
k.add("hand", ell((0.27, -0.03, 0.212), (0.054, 0.042, 0.06)), CREAM, "arm{s}", mirror=True)
for i, (x, y, z) in enumerate([(0.24, -0.05, 0.158), (0.27, -0.058, 0.148), (0.3, -0.048, 0.158)]):
    k.add(f"finger{i}", ell((x, y, z), (0.018, 0.018, 0.037)), CREAM, "arm{s}", mirror=True)
k.add("thumb", ell((0.224, -0.052, 0.208), (0.016, 0.018, 0.032), rot=(0, 25, 0)), CREAM, "arm{s}", mirror=True)
# Short legs on the hips' joints, a fat thigh that runs into the hips and a thin shin; long cream feet of three toes
k.add("leg", tube([(0.082, 0, 0.265), (0.094, 0, 0.16), (0.1, -0.005, 0.065)], [0.066, 0.05, 0.034]), ORANGE, "leg{s}",
      mirror=True)
FOOT = (0.102, -0.052)
k.add("foot", ell((FOOT[0], FOOT[1], 0.04), (0.06, 0.104, 0.04)), CREAM, "leg{s}", mirror=True)
for i, a in enumerate((-30, 0, 30)):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    k.add(f"toe{i}", ell((FOOT[0] + 0.054 * s, FOOT[1] - 0.09 * c, 0.032), (0.025, 0.04, 0.029), rot=(0, 0, a)), CREAM,
          "leg{s}", mirror=True)

# The flame on its rear, standing on the flame's joint and leaning back and to the model's +X, where both boards
# see it: a red-orange tongue with two smaller ones licking out to its sides, and a yellow heart that is thicker
# than the tongue from front to back, so it shows through both of its faces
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
BACK, SIDE = -25, 20
AXIS = np.array([math.sin(math.radians(SIDE)) * math.cos(math.radians(BACK)), -math.sin(math.radians(BACK)),
                 math.cos(math.radians(SIDE)) * math.cos(math.radians(BACK))])
FC = np.array([0.0, 0.118, 0.275]) + AXIS * 0.19
k.add("flame", join(ell(FC, (0.108, 0.044, 0.19), rot=(BACK, SIDE, 0), deform=teardrop),
                    ell(FC + (-0.072, 0.0, -0.04), (0.054, 0.038, 0.13), rot=(BACK, SIDE - 36, 0), deform=teardrop),
                    ell(FC + (0.078, 0.012, -0.012), (0.048, 0.036, 0.114), rot=(BACK, SIDE + 36, 0), deform=teardrop)),
      FLAME, "flame", fuse=False, glow="#FF7A2A")
k.add("flamecore", ell(FC - AXIS * 0.045, (0.06, 0.072, 0.125), rot=(BACK, SIDE, 0), deform=teardrop), CORE, "flame",
      fuse=False, glow="#FFE070")

# The face: cream under a hairline that arches over each eye and comes down to a point between them, the shape of
# a heart's top, and runs out to the ears; cream down to the chin and back to the ears, the back of the head orange
def hairline(x):
    a = np.minimum(np.abs(x), 0.25)
    return np.where(a < 0.105, 0.775 + 0.093 * (1 - (1 - a / 0.105) ** 2), 0.868 - 0.075 * ((a - 0.105) / 0.145) ** 2)
k.paint(lambda P: inside(P[:, 2] - hairline(P[:, 0]) + 0.003, E) * inside(P[:, 1] + 0.005, 0.004), CREAM,
        on=["head", "muzzle"])
# The hairline's own edge is a patch, so its point and its arches are exact: the paint under it stops just short
FZ, FA, FB = 0.70, 0.228, 0.17
top = [(x / FA, (float(hairline(np.array([x]))[0]) - FZ) / FB) for x in np.linspace(-FA, FA, 49)]
low = [(math.cos(t), -0.115 / FB * math.sin(t)) for t in np.linspace(0, math.pi, 25)]
mask = polygon(top + low)
k.decal((0, -0.25, FZ), (0, -1, 0), (FA, FB), CREAM, eps=0.003, outline=lambda th: min(mask(th), 1.45), rings=18, segs=120)

# The belly: a cream oval from the chest to between the legs, with a small swirl in its middle
SWIRL, BELLY = srgb("#DD8F3C"), srgb(CREAM)
BA, BB = 0.08, 0.112
def belly(u, v):
    x, z = u * BA, v * BB
    r = np.hypot(x, z) / BA
    turn = (r * 3.0 - np.arctan2(z, x) / (2 * math.pi)) % 1
    c = np.tile(BELLY, (len(u), 1))
    c[(turn < 0.34) & (r > 0.1) & (r < 0.6)] = SWIRL
    return c
k.decal((0, -0.11, 0.36), (0, -1, 0), (BA, BB), belly, eps=0.003, rings=30, segs=72)
# The red lining of each ear, laid along the ear's own facing, clear of the head
en = np.array([math.sin(math.radians(TURN)), -math.cos(math.radians(TURN)), 0])
ex = np.array([math.cos(math.radians(TURN)), math.sin(math.radians(TURN)), 0])
k.decal(EAR + ex * 0.034 + en * 0.03, en, (0.05, 0.08), LINING, eps=0.003, rings=8, segs=40, mirror=True)
# Two nostrils and a small smile on the muzzle
def on_muzzle(x, z):
    """The muzzle's front at x and z, and its normal there."""
    d = np.array([x / MR[0], -math.sqrt(1 - (x / MR[0]) ** 2 - ((z - MZ[2]) / MR[2]) ** 2), (z - MZ[2]) / MR[2]])
    n = d / MR
    return MZ + d * MR, n / np.linalg.norm(n)
k.decal(*on_muzzle(0.015, 0.644), (0.0055, 0.0075), INK, eps=0.005, rings=3, segs=12, mirror=True)
k.decal(*on_muzzle(0, 0.6), (0.02, 0.005), INK, eps=0.005, rings=3, segs=20)
k.decal(*on_muzzle(0.032, 0.6045), (0.0155, 0.0046), INK, up=(-math.sin(math.radians(24)), 0, math.cos(math.radians(24))),
        eps=0.005, rings=3, segs=20, mirror=True)

# The eyes: tall dark ovals low on the face and wide apart, each under a red mark that shows over its top and its
# outer side like a hood
EP, EN = on_ell(H, HR, (0.45, -0.89, -0.2))
right = np.cross((0, 0, 1.0), EN); right /= np.linalg.norm(right)
up = np.cross(EN, right)
EYE = (0.046, 0.068)
k.decal(EP + right * 0.006 + up * 0.025, EN, (0.06, 0.07), RED, eps=0.006, rings=10, segs=40, mirror=True)
DARK, LID = srgb("#241610"), srgb(CREAM)
def eye(u, v):
    return np.tile(DARK, (len(u), 1))
def eyes(state):
    k.decal(EP, EN, EYE, eye_look(state, eye, LID, DARK), eps=0.009, rings=20, segs=56, mirror=True)
    if state == "Open":
        # The open eye's highlight is a patch of its own, or its edge is a star's
        k.decal(EP + right * 0.14 * EYE[0] + up * 0.42 * EYE[1], EN, (0.3 * EYE[0], 0.27 * EYE[1]), "#FFFFFF", eps=0.011,
                rings=4, segs=24, mirror=True)

k.build(voxel=0.0075)
k.eye_states(eyes)
k.export(out)
