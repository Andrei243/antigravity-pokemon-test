# Infernape sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/infernape.py -- <the export's Infernape.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, boxy, eye_look, args, leaf, polygon

src, out = args()
k = Kit(src, coat="fur")

ORANGE, WHITE, GOLD, GOLDLINE, BLUE, RED = "#E0702E", "#F7F3EA", "#F2C640", "#C2901E", "#2C5FB4", "#D8352C"
H = np.array([0, -0.03, 1.02])


def plate(c, n, r, t):
    """A flat round plate (a guard): radius r across, half thickness t along n, its middle at c."""
    V, F = ell((0, 0, 0), (r, r, t))
    n = unit(*n)
    a = np.cross(n, (0, 0, 1.0))
    if np.linalg.norm(a) < 1e-3:
        a = np.array([1.0, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    return V @ np.stack([a, b, n], axis=1).T + np.array(c, float), F

def join(*shapes):
    """Several shapes as one piece (a crown's tongues of one colour are one piece)."""
    Vs, Fs, n = [], [], 0
    for V, F in shapes:
        Vs.append(np.asarray(V, float))
        Fs += [[int(i) + n for i in f] for f in F]
        n += len(V)
    return np.vstack(Vs), Fs

def other(shape):
    """A shape's copy on the model's left."""
    V, F = shape
    return np.asarray(V, float) * np.array([-1, 1, 1.0]), [[int(i) for i in f][::-1] for f in F]

# The body: broad shoulders narrowing to the waist, white fur over chest and belly, a ragged skirt of white fur
# standing out all round the waist over orange hips
def vee(V):
    V = V.copy()
    s = 1 - 0.3 * np.clip(-V[:, 2], 0, 1)
    V[:, 0] *= s; V[:, 1] *= s
    return V
k.add("chest", ell((0, 0.0, 0.70), (0.168, 0.125, 0.195), deform=vee), ORANGE, "body")
k.add("shoulder", ell((0.18, 0.0, 0.80), (0.066, 0.06, 0.058)), ORANGE, "arm{s}", mirror=True)
k.add("hips", ell((0, 0.01, 0.5), (0.135, 0.11, 0.1)), ORANGE, "body")
k.add("waist", ell((0, -0.003, 0.59), (0.138, 0.108, 0.036)), WHITE, "body")
for i in range(10):
    a = 2 * math.pi * (i + 0.5) / 10                        # one point at the front's middle, one at the back's
    ca, sa = math.cos(a), math.sin(a)
    k.add(f"fringe{i}", leaf((0.085 * ca, 0.066 * sa - 0.003, 0.605), (0.6 * ca, 0.6 * sa, -1),
                             0.17 if i % 2 else 0.135, 0.046, 0.034), WHITE, "body")
def chest(P):
    return inside(0.57 - P[:, 2], 0.004) * inside(P[:, 1] - 0.03, 0.003)
k.paint(chest, WHITE, on=["chest"])
k.add("neck", ell((0, -0.01, 0.86), (0.08, 0.07, 0.06)), ORANGE, "head")

# The head: a little wider than tall, a monkey's snout standing forward of the face, big round ears blue within,
# white fur swept back from the cheeks in points
k.add("head", ell(H, (0.18, 0.16, 0.15)), ORANGE, "head")
k.add("muzzle", ell((0, -0.165, 0.962), (0.075, 0.07, 0.052)), ORANGE, "head")
for base, d, length, width, thick in [((0.10, -0.075, 0.945), (0.75, 0.5, -0.6), 0.17, 0.05, 0.036),
                                      ((0.12, -0.06, 0.995), (0.85, 0.62, -0.12), 0.16, 0.046, 0.034)]:
    k.add("tuft", leaf(base, d, length, width, thick), WHITE, "head", mirror=True)
# the head's sides white where the tufts grow from, so the cheek fur runs into them
k.paint(lambda P: inside(0.105 - np.abs(P[:, 0]), 0.004) * inside(P[:, 2] - 1.075, 0.004)
        * inside(P[:, 1] - 0.02, 0.004) * inside(0.9 - P[:, 2], 0.004), WHITE, on=["head"])
def pointed(V):
    """An ear rounded below and drawn up to a blunt point."""
    V = V.copy()
    t = np.clip(V[:, 2], 0, 1)
    V[:, 0] *= 1 - 0.5 * t ** 1.5
    V[:, 2] += 0.25 * t ** 2
    return V
k.add("ear", ell((0.205, 0.015, 1.09), (0.066, 0.022, 0.075), rot=(0, 25, 22), deform=pointed), ORANGE, "head",
      mirror=True)
k.decal((0.212, -0.008, 1.095), unit(0.37, -1, 0), (0.03, 0.045), BLUE, up=(0.42, 0, 1), eps=0.003, rings=10,
        segs=36, mirror=True, outline=lambda th: 1.0 - 0.25 * max(0.0, math.sin(th)))

# The crown of fire: a yellow heart standing on the brow, orange tongues round it, and a red plume streaming back
# from the top of the head in waves, its tips flicked up. One piece a colour, each giving its own light.
def lick(V):
    """A tongue of flame: round below, drawn to a point above, the point flicked toward -y (up, once laid back)."""
    V = V.copy()
    t = np.clip(V[:, 2], 0, 1)
    V[:, 0] *= 1 - 0.88 * t ** 1.3; V[:, 1] *= 1 - 0.88 * t ** 1.3
    V[:, 1] -= 0.5 * t ** 2
    return V
low_tongue = tube([(0.06, 0.07, 1.13), (0.095, 0.19, 1.12), (0.11, 0.30, 1.09), (0.125, 0.39, 1.10),
                   (0.135, 0.445, 1.15)], [0.055, 0.06, 0.045, 0.025, 0.003])
side_tongue = tube([(0.055, -0.03, 1.14), (0.10, 0.04, 1.19), (0.14, 0.13, 1.205), (0.168, 0.21, 1.25)],
                   [0.058, 0.058, 0.038, 0.003])
side_lick = ell((0.062, -0.06, 1.15), (0.035, 0.032, 0.06), rot=(-25, 0, -28), deform=lick)
k.add("crownred", join(
    tube([(0, -0.02, 1.13), (0, 0.09, 1.195), (0, 0.22, 1.205), (0, 0.35, 1.19), (0, 0.46, 1.22), (0, 0.525, 1.275)],
         [0.085, 0.095, 0.08, 0.055, 0.028, 0.003]),
    tube([(0, 0.05, 1.21), (0, 0.15, 1.255), (0, 0.26, 1.27), (0, 0.35, 1.308)], [0.06, 0.052, 0.03, 0.003]),
    low_tongue, other(low_tongue)), "#E8442A", "flame", fuse=False, glow="#FF4A22")
k.add("crownmid", join(ell((0, -0.015, 1.185), (0.085, 0.07, 0.105), rot=(-28, 0, 0), deform=lick),
                       side_tongue, other(side_tongue)), "#F8862A", "flame", fuse=False, glow="#FF8A30")
k.add("crownheart", join(ell((0, -0.08, 1.16), (0.058, 0.05, 0.095), rot=(-20, 0, 0), deform=lick),
                         side_lick, other(side_lick)), "#FFD43F", "flame", fuse=False, glow="#FFE070")

# Arms: golden shoulders, orange arms, golden bracers with a pale flame of fur, blue hands
# The guards: flat golden plates, each with its swirl (centre, facing, radius, half thickness, bone)
GUARDS = [((0.268, -0.016, 0.815), (0.85, -0.35, 0.45), 0.09, 0.03, "arm{s}"),       # shoulder
          ((0.37, -0.046, 0.43), (1, -0.55, 0.05), 0.052, 0.02, "arm{s}"),          # the back of the hand
          ((0.163, -0.072, 0.3), (0.15, -1, 0.1), 0.06, 0.023, "leg{s}"),          # knee
          ((0.088, -0.103, 0.755), (0.4, -1, 0.25), 0.048, 0.017, "body")]          # chest
for i, (c, n, r, t, bone) in enumerate(GUARDS):
    k.add(f"guard{i}", plate(c, n, r, t), GOLD, bone, mirror=True, surface="metal")
k.add("arm", tube([(0.22, 0, 0.78), (0.285, 0, 0.62), (0.325, -0.02, 0.45)], [0.05, 0.044, 0.042]), ORANGE, "arm{s}",
      mirror=True)
k.add("bracer", tube([(0.317, -0.016, 0.485), (0.332, -0.025, 0.415)], [0.052, 0.054]), GOLD, "arm{s}", mirror=True,
      surface="metal")
k.add("wisp", tube([(0.372, -0.02, 0.46), (0.392, -0.01, 0.52), (0.385, 0.0, 0.575), (0.365, 0.01, 0.61)],
                   [0.026, 0.02, 0.01, 0.002]), "#F8DC6A", "arm{s}", fuse=False, mirror=True, glow="#F6D060")
k.add("hand", ell((0.342, -0.035, 0.36), (0.055, 0.048, 0.052)), BLUE, "arm{s}", mirror=True)
for i, (x, y) in enumerate([(0.312, -0.068), (0.338, -0.075), (0.364, -0.066), (0.385, -0.045)]):
    k.add(f"finger{i}", tube([(x, y, 0.34), (x + 0.007 * (i - 1.5), y - 0.012, 0.29), (x + 0.01 * (i - 1.5), y - 0.006,
                              0.225)], [0.017, 0.015, 0.012]), BLUE, "arm{s}", mirror=True)
k.add("thumb", tube([(0.302, -0.05, 0.375), (0.285, -0.09, 0.325)], [0.016, 0.012]), BLUE, "arm{s}", mirror=True)

# Legs: orange thighs, golden knees, white shins of ragged fur, blue feet
k.add("leg", tube([(0.12, 0.02, 0.48), (0.16, -0.02, 0.3), (0.165, 0.0, 0.1)], [0.07, 0.055, 0.05]), ORANGE, "leg{s}",
      mirror=True)
k.paint(lambda P: inside(P[:, 2] - (0.235 + 0.02 * tri(np.arctan2(P[:, 0] - 0.16 * np.sign(P[:, 0]), -P[:, 1]) * 1.6)),
                         0.004), WHITE, on=["leg"])
def bell(V):
    """A shin of long fur: a small dome above, flaring below to a ragged hem cut flat."""
    V = V.copy()
    rho = np.sqrt(V[:, 0] ** 2 + V[:, 1] ** 2)
    ph = np.arctan2(V[:, 0], -V[:, 1])
    low = V[:, 2] < 0
    h = np.clip(-V[:, 2] / 0.866, 0, 1)                      # nought at the middle, one at the hem
    point = 0.5 + 0.5 * tri(ph * 7 / (2 * math.pi))          # one at a point of the hem, nought between two
    rag = 1 + 0.26 * h ** 2 * point
    R = np.where(low, np.where(rho > 0.5, (0.68 + 0.32 * h) * rag, (rho / 0.5) * rag), 0.68 * rho)
    s = R / np.maximum(rho, 1e-6)
    V[:, 0] *= s; V[:, 1] *= s
    V[:, 2] = np.where(low, -h * (1 - 0.3 * h * (1 - point)), V[:, 2])     # the hem rises between its points
    return V
k.add("shin", ell((0.166, 0.0, 0.15), (0.086, 0.09, 0.105), deform=bell), WHITE, "leg{s}", mirror=True)
k.add("foot", ell((0.168, -0.05, 0.0395), (0.066, 0.1, 0.04)), BLUE, "leg{s}", mirror=True)
for i, x in enumerate([0.12, 0.168, 0.216]):
    k.add(f"toe{i}", ell((x, -0.155 + 0.014 * abs(i - 1), 0.0275), (0.025, 0.052, 0.028)), BLUE, "leg{s}", mirror=True)

# The long tail, curling up behind
k.add("tail", tube([(0, 0.1, 0.48), (0, 0.26, 0.43), (0, 0.4, 0.5), (0.02, 0.48, 0.68), (0.03, 0.46, 0.86),
                    (0.0, 0.4, 0.93)], [0.036, 0.032, 0.03, 0.028, 0.026, 0.022]), ORANGE, "tail")

# The golden swirls on shoulders, bracers and knees
CG, CL = srgb(GOLD), srgb(GOLDLINE)
def swirl(u, v):
    r = np.sqrt(u * u + v * v)
    turn = (r * 1.6 - np.arctan2(v, u) / (2 * math.pi)) % 1
    c = np.tile(CG, (len(u), 1))
    c[(turn < 0.16) & (r > 0.08) & (r < 0.8)] = CL
    c[r > 0.9] = CL
    return c
for c, n, r, t, bone in GUARDS:
    n = unit(*n)
    k.decal(np.array(c) + n * t, n, (r * 0.92, r * 0.92), swirl, eps=0.004, rings=16, segs=48, mirror=True)

# The face: a thick red mask slanting down to a point over the nose, edged dark, a golden crest rising from it
# into white fur; orange below it, white fur only out at the cheeks
CO, CW, CR, CGd, CB, CRD = srgb(ORANGE), srgb(WHITE), srgb(RED), srgb(GOLD), srgb(BLUE), srgb("#8E1A16")
FC, FS = 1.04, 0.15                          # the face patch's middle height and half size
def mask_low(au):
    return -0.12 + 0.45 * au                 # the mask's lower edge, a point low between the eyes
def face(u, v):
    au = np.abs(u)
    c = np.tile(CO, (len(u), 1))
    low = mask_low(au)
    top = low + 0.33 + 0.12 * au
    c[(au > 0.7 - 0.12 * np.clip(-v, 0, 1)) & (v < low)] = CW
    c[v > top] = CW
    # the golden crest rising from the mask's middle in tongues of flame
    t0 = 0.21
    h = np.clip(v - t0, 0, 1)
    w = 0.08 + 0.55 * h - 0.09 * np.abs(np.sin(h * 9))      # widening upward in two tongues of flame
    c[(v > top - 0.03) & (au < w)] = CGd
    band = (v >= low) & (v <= top)
    c[band] = CR
    c[band & ((v - low < 0.03) | (top - v < 0.03))] = CRD
    return c
k.decal((0, -0.17, FC), (0, -1, 0), (FS, FS), face, eps=0.003, rings=64, segs=220)

# The snout: two small nostrils and a thin smirk low on it
NOSE = srgb("#4A2016")
k.decal((0.017, -0.224, 0.99), unit(0.2, -1, 0.7), (0.007, 0.0045), NOSE, eps=0.005, rings=4, segs=20, mirror=True)
def smirk(u, v):
    c = np.tile(CO, (len(u), 1))
    line = -0.15 + 0.25 * u * u + 0.22 * u + 0.2 * np.clip(u - 0.55, 0, 1)
    c[(np.abs(v - line) < 0.17) & (np.abs(u) < 0.9)] = NOSE
    return c
k.decal((0, -0.222, 0.94), unit(0, -1, -0.35), (0.04, 0.02), smirk, eps=0.005, rings=8, segs=40)

# The eyes: small slanted almonds tucked under the mask, which cuts their tops straight; a yellow white, a blue iris
# cut by the lid, a dark pupil. In each eye's own frame u runs outward and v up.
HE = 0.042                                  # an eye's half size
SL = 0.42                                    # the slope of its top, down toward the nose
def eye_top(u):
    return 0.25 + SL * u
def eye_bottom(u):
    return eye_top(u) - 0.95 * (1 - u * u) ** 0.8
ALMOND = [(u, eye_top(u)) for u in np.linspace(1, -1, 9)] + [(u, eye_bottom(u)) for u in np.linspace(-0.92, 0.92, 13)]
de = unit(0.38, -0.92, 0.06)
E = np.array([0.068, -0.176, 1.022 + 0.45 * 0.068 - 0.25 * HE])      # its top lies along the mask's lower edge
DARK, LID = srgb("#1E1410"), srgb("#5A1610")
SCLERA, IRIS, IRISRIM, LOWER = srgb("#F8DA5E"), srgb("#3C7DD4"), srgb("#1F3E86"), srgb("#C9864A")
RI = 0.42                                    # the iris's radius in the eye's units
UC = -0.12
VC = eye_top(UC) - (RI - 0.07) * math.sqrt(1 + SL * SL)
def lid_cut(state, u):
    """Where the lid comes down to: the eye's own top, or lower toward the nose when fierce."""
    return np.minimum(eye_top(u), 0.02 + 0.62 * u) if state == "Fierce" else eye_top(u)
def eye_open(state):
    def look(u, v):
        c = np.tile(SCLERA, (len(u), 1))
        cut = lid_cut(state, u)
        c[v > cut - 0.17] = LID
        c[v > cut] = srgb(RED)
        c[(v < eye_bottom(u) + 0.08)] = LOWER
        return c
    return look
def iris_look(state):
    def look(a, b):
        u, v = UC + a * RI, VC + b * RI
        r = np.sqrt(a * a + b * b)
        c = np.tile(IRIS, (len(a), 1))
        c[r > 0.78] = IRISRIM
        c[r < 0.5] = DARK
        c[((a + 0.25) / 0.2) ** 2 + ((b - 0.3) / 0.2) ** 2 < 1] = (1, 1, 1)
        c[v > lid_cut(state, u) - 0.17] = LID
        c[v > lid_cut(state, u)] = srgb(RED) if state == "Fierce" else LID
        c[(v < eye_bottom(u) + 0.08) | (np.abs(u) > 0.95)] = LOWER
        c[v < eye_bottom(u)] = CO
        return c
    return look
def frame(n):
    n = np.array(n, float); n /= np.linalg.norm(n)
    right = np.cross((0, 0, 1.0), n); right /= np.linalg.norm(right)
    return right, np.cross(n, right)
def eyes(state):
    for side in (1, -1):
        m = np.array([side, 1, 1.0])
        c, n = E * m, de * m
        right, up = frame(n)
        flip = (lambda f: f) if side == 1 else (lambda f: (lambda u, v: f(-u, v)))
        outline = polygon([(side * u, v) for u, v in (ALMOND if side == 1 else ALMOND[::-1])])
        if state in ("Open", "Fierce"):
            k.decal(c, n, (HE, HE), flip(eye_open(state)), eps=0.008, outline=outline, rings=16, segs=56)
            ic = c + right * side * UC * HE + up * VC * HE
            k.decal(ic, n, (RI * HE, RI * HE), flip(iris_look(state)), eps=0.010, rings=12, segs=40)
        else:
            k.decal(c, n, (HE, HE), flip(eye_look(state, eye_open("Open"), CO, DARK)), eps=0.008, outline=outline,
                    rings=16, segs=56)

k.build(voxel=0.0085)
k.eye_states(eyes)
k.export(out)
