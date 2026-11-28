# Bronzong-Carpathia (plan 46's Carpathian Bronzong, the sanctuary's sun) on the skeleton and clips of the game's own
# export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bronzongcarpathia.py -- <the export's Bronzong-Carpathia.glb> <out.glb>
#
# Bronzong's own body, copied from bronzong.py (which builds as it is read, so it can't be imported): the same
# straight-sided bell hollow underneath, its lip, the ring round its top, the crest's loop and lobes, the long flat arms
# from the shoulders, the eyes' place on the bell's front (its lathe and torus are copied too, as bell_lathe and
# torus). The line's palette and marks come from Bronzor-Carpathia through sibling("bronzorcarpathia").
# What the form changes, from its picture and brief (docs/plans/decisions/CP-dex-5-forms.md, "270. Carpathian
# Bronzong"): green-patinated bronze mottled with rust; the bell ringed with carved sun rays (a row pointing up under
# the top ring, a row pointing down under a band of andesite stone round its middle); a broad andesite band at its
# mouth; the eyes two gold studs, each in a dark carved frame; no teeth, no brow slots, no pale upper half; the arms
# carved with a spiral between two stone bands and ending in rough blocks of stone; the crest's knobs four dark balls
# of stone. The picture's meander glyphs and the ladder between the frames are left out at the game's size.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, srgb, inside, smoothstep, unit, eye_look, args, sibling

bz = sibling("bronzorcarpathia")       # the line's palette, weathering, rays and gold eye
PATINA, PATINA_LIGHT, PATINA_DARK, LINE = bz.PATINA, bz.PATINA_LIGHT, bz.PATINA_DARK, bz.LINE
STONE, STONE_DARK, DUST = bz.STONE, bz.STONE_DARK, bz.DUST
HOLLOW = "#1C2624"
E_ = bz.E_

src, out = args()
k = Kit(src, coat="metal")

Z0, Z1 = 0.16, 0.784           # where the straight side starts and ends (Bronzong's)
R0, R1 = 0.30, 0.22            # its radius at the mouth and at the top


def rb(z):
    return R0 + (R1 - R0) * np.clip((z - Z0) / (Z1 - Z0), 0, 1)


def bell_lathe(profile, n=72):
    """Bronzong's own solid of revolution about the upright axis from (radius, height) pairs."""
    V, rings = [], []
    for r, z in profile:
        if r <= 0:
            rings.append([len(V)]); V.append((0.0, 0.0, z))
        else:
            ring = []
            for i in range(n):
                a = 2 * math.pi * i / n
                ring.append(len(V)); V.append((r * math.cos(a), r * math.sin(a), z))
            rings.append(ring)
    F = []
    for A, B in zip(rings, rings[1:]):
        if len(A) == 1:
            F += [[A[0], B[(i + 1) % n], B[i]] for i in range(n)]
        elif len(B) == 1:
            F += [[A[i], A[(i + 1) % n], B[0]] for i in range(n)]
        else:
            F += [[A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]] for i in range(n)]
    return np.array(V, float), F


def torus(c, R, r, axis="z", n=64, m=16):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    b = np.linspace(0, 2 * math.pi, m, endpoint=False)
    A, Bb = np.meshgrid(a, b, indexing="ij")
    X, Y, Z = (R + r * np.cos(Bb)) * np.cos(A), (R + r * np.cos(Bb)) * np.sin(A), r * np.sin(Bb)
    V = np.stack([X, Y, Z] if axis == "z" else [X, Z, Y], -1).reshape(-1, 3) + np.array(c)
    F = []
    for i in range(n):
        for j in range(m):
            F.append([i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m])
    if axis != "z":
        F = [f[::-1] for f in F]
    return V, F


# --- the bell (Bronzong's), its lip of stone, the ring round its top ------------------------------------------------
k.add("bell", bell_lathe([(0, 0.122), (0.29, 0.122), (0.304, 0.135), (R0, Z0), (R1, Z1), (0.205, 0.805), (0.14, 0.838),
                          (0, 0.848)]), PATINA, "body")
k.add("lip", torus((0, 0, 0.138), 0.293, 0.021), STONE, "body", surface="shell")
k.add("hollow", bell_lathe([(0, -0.05), (0.262, -0.05), (0.262, 0.15), (R0 + (R1 - R0) * (0.5 - Z0) / (Z1 - Z0) - 0.036, 0.5),
                            (0.16, 0.6), (0, 0.62)]), HOLLOW, "body", carve=True)
k.add("collar", torus((0, 0, 0.776), 0.218, 0.027), PATINA, "body")

# --- the crest (Bronzong's loop and lobes); its knobs four balls of dark stone, two a side ------------------------
k.add("crestbase", ell((0, 0, 0.845), (0.19, 0.036, 0.045)), PATINA, "body")
k.add("loop", torus((0, 0, 0.9), 0.082, 0.034, axis="y"), PATINA, "body")
k.add("loopneck", ell((0, 0, 0.84), (0.07, 0.036, 0.045)), PATINA, "body")
for s in (1, -1):
    k.add(f"lobe{'R' if s > 0 else 'L'}", ell((0.15 * s, 0, 0.87), (0.085, 0.032, 0.062), rot=(0, -15 * s, 0)),
          PATINA, "body")
k.add("stoneknobA", ell((0.205, 0, 0.9), (0.034, 0.034, 0.034), sub=3), STONE_DARK, "body", fuse=False,
      mirror=True, surface="shell")
k.add("stoneknobB", ell((0.125, 0, 0.965), (0.032, 0.032, 0.032), sub=3), STONE_DARK, "body", fuse=False,
      mirror=True, surface="shell")

# --- the arms (Bronzong's flat bars), each ending in a rough block of stone ---------------------------------------
ARMPATH = [(0.2, 0.0, 0.6), (0.31, 0.0, 0.615), (0.44, 0.0, 0.612), (0.57, 0.0, 0.63), (0.69, 0.0, 0.665)]
k.add("arm", blade(ARMPATH, [0.058, 0.06, 0.06, 0.062, 0.066], (0, 1, 0), 0.42), PATINA, "arm{s}", mirror=True)
ENDX0, ENDX1 = 0.64, 0.762
END = [(ENDX0, -0.034, 0.585), (ENDX0, 0.034, 0.58), (ENDX0, -0.034, 0.74), (ENDX0, 0.034, 0.742),
       (ENDX1, -0.03, 0.612), (ENDX1, 0.028, 0.6), (ENDX1 - 0.006, -0.03, 0.75), (ENDX1 - 0.01, 0.032, 0.745),
       (0.70, -0.04, 0.64), (0.69, 0.04, 0.69), (0.72, -0.038, 0.745), (0.70, 0.04, 0.59)]
k.add("armend", hull(END), STONE, "arm{s}", fuse=False, mirror=True, surface="shell")


def armz(x):
    return np.interp(np.abs(x), [p[0] for p in ARMPATH], [p[2] for p in ARMPATH])


def onarm(P):
    return (np.abs(P[:, 0]) > 0.27) * (P[:, 2] > 0.5)


# --- the bell's colours, in coordinates round its axis (arc length round the side, height) -------------------------
def uz(P):
    ang = np.arctan2(P[:, 0], -P[:, 1])
    return ang * rb(P[:, 2]), P[:, 2]


def onbell(P):
    h = np.hypot(P[:, 0], P[:, 1])
    return (h > rb(P[:, 2]) - 0.012) & (h < rb(P[:, 2]) + 0.03) & (P[:, 2] > 0.125) & (P[:, 2] < 0.8)


EZ, EU, ER = 0.355, 0.13, 0.052          # the eyes: height, arc out from the middle, radius


def frame(grow):
    """Each eye's carved frame: a rounded box round the eye, open at the bottom onto the stone (the picture's U)."""
    def m(P):
        u, z = uz(P)
        du = np.abs(np.abs(u) - EU)
        hu, top, bot = 0.07 + grow, EZ + 0.085 + grow, 0.26
        corner = np.hypot(np.maximum(du - (hu - 0.03), 0), np.maximum(z - (top - 0.03), 0)) - 0.03
        return inside(corner, E_) * inside(bot - z, E_) * onbell(P) * (P[:, 1] < 0)
    return m


def eyezone(P):
    return frame(0.02)(P)


# the patina weathered all over, the frames' ground kept clean for the eyes' lids
bz.weathered(k, lambda P: np.ones(len(P)) * (P[:, 2] > 0.2), scale=1.5, keep_off=eyezone)

# the stone at the mouth and the stone band round the middle
k.paint(lambda P: inside(P[:, 2] - 0.255, E_) * onbell(P), STONE)
k.paint(lambda P: inside(P[:, 2] - 0.165, E_) * (P[:, 2] > 0.1) * (np.hypot(P[:, 0], P[:, 1]) > 0.27), STONE)
k.paint(lambda P: inside(np.abs(P[:, 2] - 0.258) - 0.004, E_) * onbell(P), LINE)
SB0, SB1 = 0.565, 0.64
k.paint(lambda P: inside(SB0 - P[:, 2], E_) * inside(P[:, 2] - SB1, E_) * onbell(P), STONE)
for zz in (SB0, SB1):
    k.paint(lambda P, zz=zz: inside(np.abs(P[:, 2] - zz) - 0.004, E_) * onbell(P), LINE)


# the sun's rays round the bell: a row pointing up under the top ring, a row pointing down under the stone band
def row(z0, z1, n, halfw, phase=0.0):
    def m(P):
        a = np.arctan2(P[:, 0], -P[:, 1])
        step = 2 * math.pi / n
        d = a - phase - np.round((a - phase) / step) * step
        return bz.spike(d * rb(P[:, 2]), (P[:, 2] - z0) / (z1 - z0), abs(z1 - z0), halfw) * onbell(P)
    return m


k.paint(row(0.668, 0.75, 16, 0.024), LINE)
k.paint(row(0.553, 0.47, 16, 0.024, phase=math.pi / 16), LINE)

# the eyes' frames: a dark carved line round a patina ground
k.paint(frame(0.02), LINE)
k.paint(frame(0.0), PATINA)

# the arms: two bands of stone, a spiral carved between them, the end dark under its block
k.paint(lambda P: (inside(0.3 - np.abs(P[:, 0]), E_) * inside(np.abs(P[:, 0]) - 0.355, E_)
                   + inside(0.535 - np.abs(P[:, 0]), E_) * inside(np.abs(P[:, 0]) - 0.585, E_)) * onarm(P), STONE)
k.paint(lambda P: inside(ENDX0 + 0.01 - np.abs(P[:, 0]), E_) * onarm(P), STONE_DARK)
SPX, SPR, SPP = 0.445, 0.044, 0.0145         # the spiral's middle out along the arm, its reach, its pitch


def spiral(P):
    dx = np.abs(P[:, 0]) - SPX
    dz = P[:, 2] - armz(P[:, 0])
    r = np.hypot(dx, dz)
    t = (np.arctan2(dz, dx) + math.pi) / (2 * math.pi)
    s = np.mod(r - SPP * t, SPP)
    return inside(np.abs(s - SPP / 2) - 0.0032, E_) * inside(r - SPR, E_) * onarm(P) * (P[:, 1] < -0.005)


k.paint(spiral, LINE)

# --- the eyes: round gold studs in their frames --------------------------------------------------------------------
def eyes(state):
    for s in (1, -1):
        th = s * EU / rb(EZ)
        r = rb(EZ)
        e = np.array([r * math.sin(th), -r * math.cos(th), EZ])
        n = np.array([math.sin(th), -math.cos(th), (R0 - R1) / (Z1 - Z0)])
        look = eye_look(state, bz.gold_eye(round_=True), srgb(PATINA), srgb(DUST), line=0.15)
        lk = look if s > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
        k.decal(e, n, (ER, ER), lk, eps=0.003, rings=20, segs=56)


k.build(voxel=0.0068, smooth=3)
k.eye_states(eyes)
k.export(out)
