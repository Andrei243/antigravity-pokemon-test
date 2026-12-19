# Beadruin (one of ours, plan 03 · D14: Chi-Yu at 258 with Wo-Chien in the party) sculpted on the skeleton and clips of
# the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/beadruin.py -- <the export's Beadruin.glb> <out.glb>
#
# The design (ours; the game's older sculptor, PokemonModels.Ours.Paldea.cs): Chi-Yu grown long into a serpent hanging
# in the air, its round fish's head kept blunt at the front; black scales cracked all over with glowing orange as a
# cooling lava flow is; a row of flame fins along its back, a flame sweeping back from each side of its head and a fan
# of three at the tail's raised tip, dark red with orange hearts; a red seal on its brow, a diamond with a gold mark;
# amber eyes with a black slit, each ringed in ember red; and six red beads hanging in a ring round its neck.
# The skeleton is Chi-Yu's lifted 0.071 (body (0, 0, 0.186), wing{s} (+-0.07, -0.01, 0.166), tail (0, 0.09, 0.186)): the
# head and neck are on `body`, the long body behind on `tail`, the head's side flames on `wing{s}`.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, flame, on_ell, spline, srgb, unit, eye_look, boxy, args

BLACK, EMBER, FLAME, HEART = "#2A2428", "#FF7A24", "#B0281A", "#FF9A30"
SEAL, SEALGOLD, BEAD, AMBER, SLIT, RING, GLINT = "#D8302A", "#F2B848", "#E2262C", "#FFB236", "#140C0A", "#E2481E", "#FFF4E0"

HC = np.array([0.0, -0.085, 0.24])           # the head's middle
HR = np.array([0.072, 0.082, 0.064])
# the long body, from behind the head round under itself and up to the tail's raised tip
SPINE = [(0, -0.03, 0.225), (0.0, 0.03, 0.19), (0.05, 0.085, 0.145), (0.045, 0.145, 0.095), (-0.02, 0.185, 0.07),
         (-0.07, 0.225, 0.095), (-0.065, 0.265, 0.16), (-0.02, 0.285, 0.235), (0.03, 0.28, 0.31)]
RADII = [0.06, 0.058, 0.054, 0.05, 0.045, 0.04, 0.034, 0.027, 0.018]


def body(k):
    k.add("head", ell(HC, HR, deform=boxy(2.2)), BLACK, "body")
    k.add("snout", ell(HC + (0, -0.06, -0.012), (0.056, 0.05, 0.046), deform=boxy(2.2)), BLACK, "body")
    k.add("jaw", ell(HC + (0, -0.045, -0.045), (0.05, 0.05, 0.026)), BLACK, "body")
    k.add("brow", ell(HC + (0, -0.04, 0.045), (0.06, 0.035, 0.02), rot=(-20, 0, 0)), BLACK, "body")
    k.add("neck", tube(SPINE[:4], RADII[:4], seg=20), BLACK, "body")
    k.add("coil", tube(SPINE[2:], RADII[2:], seg=20), BLACK, "tail")
    k.paint(cracks, EMBER, on=["neck", "coil", "head", "brow"])
    # the mouth's line, glowing as the cracks do
    k.decal(HC + (0, -0.11, -0.03), unit(0, -1, -0.2), (0.04, 0.0045), EMBER, eps=0.003, rings=4, segs=32)


def _seeds():
    """The cracks' cells: a fixed jittered lattice over the model's box (no chance: the same every build)."""
    xs, ys, zs = np.arange(-0.12, 0.13, 0.046), np.arange(-0.2, 0.4, 0.046), np.arange(0.0, 0.36, 0.046)
    G = np.array([(x, y, z) for x in xs for y in ys for z in zs])
    j = np.stack([np.sin(G @ (91.7, 37.3, 53.1)), np.sin(G @ (23.9, 71.3, 17.7)), np.sin(G @ (47.1, 13.9, 83.3))], 1)
    return G + j * 0.017


SEEDS = _seeds()


def cracks(P):
    """A web of thin lines where a point is nearly as close to its second cell as to its first: cracked crust."""
    out = np.zeros(len(P))
    for i in range(0, len(P), 4000):
        Q = P[i:i + 4000]
        d = np.sqrt(((Q[:, None, :] - SEEDS[None, :, :]) ** 2).sum(-1))
        d.sort(axis=1)
        gap = d[:, 1] - d[:, 0]
        # the face's front is left whole, so the eyes and the seal sit on plain black
        face = np.clip((Q[:, 1] - (HC[1] - 0.03)) / 0.02, 0, 1) + (Q[:, 2] < HC[2] - 0.035)
        out[i:i + 4000] = np.clip((0.0026 - gap) / 0.001, 0, 1) * np.clip(face, 0, 1)
    return out


def fins(k):
    P = spline(SPINE, n=40)
    # a row of flames along the back, leaning back, the largest over the coil's top
    for j, (f, ln, w) in enumerate([(0.1, 0.07, 0.04), (0.26, 0.085, 0.045), (0.42, 0.075, 0.042), (0.58, 0.065, 0.036),
                                    (0.72, 0.055, 0.03)]):
        i = int(f * (len(P) - 1))
        r = float(np.interp(f, np.linspace(0, 1, len(RADII)), RADII))
        t = unit(*(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]))
        up = unit(*(np.array([0, 0, 1.0]) - t * t[2]))
        base = P[i] + up * r * 0.7
        d = unit(*(up * 0.85 + t * 0.55))
        bone = "body" if f < 0.15 else "tail"
        k.add(f"fin{j}", flame(base, d, ln, w, thick=0.012, lean=0.35), FLAME, bone, fuse=False, surface="scales",
              glow=FLAME)
        k.add(f"finheart{j}", flame(base + d * ln * 0.06 + np.array([0.004, -0.006, 0.001]), d, ln * 0.62, w * 0.55,
                                    thick=0.014, lean=0.3), HEART, bone, fuse=False, surface="scales", glow=HEART)
    # a flame sweeping back from each side of the head
    for s in (1, -1):
        sd = "R" if s > 0 else "L"
        base, _ = on_ell(HC, HR, (0.9 * s, 0.25, -0.15))
        d = unit(0.55 * s, 0.75, -0.35)
        k.add("side" + sd, flame(base, d, 0.08, 0.036, thick=0.012, lean=0.3 * s, face=(0.6 * s, -0.5, 0.6)), FLAME,
              "wing" + sd, fuse=False, surface="scales", glow=FLAME)
        k.add("sideheart" + sd, flame(base + d * 0.006 + (0.004 * s, -0.004, 0.003), d, 0.05, 0.02, thick=0.014,
                                      lean=0.25 * s, face=(0.6 * s, -0.5, 0.6)), HEART, "wing" + sd, fuse=False,
              surface="scales", glow=HEART)
    # a fan of three at the tail's raised tip
    tip = np.array(SPINE[-1])
    for j, (d, ln, w) in enumerate([((0.25, 0.35, 0.9), 0.1, 0.045), ((0.6, 0.55, 0.45), 0.08, 0.038),
                                    ((-0.25, 0.6, 0.75), 0.075, 0.034)]):
        d = unit(*d)
        k.add(f"tailfin{j}", flame(tip - d * 0.01, d, ln, w, thick=0.012, lean=0.3), FLAME, "tail", fuse=False,
              surface="scales", glow=FLAME)
        k.add(f"tailheart{j}", flame(tip + d * 0.004 + (0.003, -0.005, 0), d, ln * 0.6, w * 0.55, thick=0.014,
                                     lean=0.25), HEART, "tail", fuse=False, surface="scales", glow=HEART)


def seal(k):
    """The red seal on the brow: a diamond plate with a gold mark at its middle."""
    c, n = on_ell(HC + (0, -0.04, 0.045), (0.06, 0.035, 0.02), (0, -0.55, 0.85), lift=0.002)
    n = unit(0, -0.75, 0.66)
    a = np.array([1.0, 0, 0]); b = unit(*np.cross(n, a))
    dia = [(0, 1), (0.7, 0), (0, -1), (-0.7, 0)]
    pts = [c + n * dz + 0.026 * (a * x + b * y) * sc for x, y in dia for dz, sc in ((-0.006, 1.0), (0.007, 0.85))]
    k.add("seal", hull(pts), SEAL, "body", fuse=False, surface="shell", glow=SEAL)
    mk = [c + n * 0.009 + 0.011 * (a * x + b * y) for x, y in dia] + [c + n * 0.004]
    k.add("sealmark", hull(mk), SEALGOLD, "body", fuse=False, surface="shell", glow=SEALGOLD)


def beads(k):
    """Six red beads hanging in a ring round its neck, none in front of its face."""
    c = np.array([0.0, 0.05, 0.19])
    ax = unit(0, 1, -0.45)
    a = np.array([1.0, 0, 0]); b = unit(*np.cross(ax, a))
    for j in range(6):
        q = math.radians(30 + 60 * j)
        p = c + 0.118 * (a * math.cos(q) + b * math.sin(q))
        k.add(f"bead{j}", lathe(p, ax, [(0, -0.026), (0.018, -0.019), (0.026, 0.0), (0.018, 0.019), (0, 0.026)], seg=20),
              BEAD, "body", fuse=False, surface="shell", glow=BEAD)


CB, CA, CS, CR, CG = srgb(BLACK), srgb(AMBER), srgb(SLIT), srgb(RING), srgb(GLINT)
CE = srgb(EMBER)


def eye_open(u, v):
    c = np.tile(CA, (len(u), 1))
    r = np.hypot(u, v)
    c[np.abs(u + 0.05) < 0.16 * np.sqrt(np.clip(1 - v * v, 0, 1)) + 0.02] = CS
    c[np.hypot(u + 0.32, v - 0.38) < 0.15] = CG
    c[r > 0.78] = CR
    return c


ED = (0.62, -0.72, 0.28)


def eyes(k, state):
    look = eye_look(state, eye_open, CB, CE, line=0.16)
    for s in (1, -1):
        p, n = on_ell(HC, HR, (ED[0] * s, ED[1], ED[2]))
        f = look if s > 0 else (lambda u, v, look=look: look(-u, v))
        k.decal(p, n, (0.03, 0.028), f, eps=0.002, rings=20, segs=56)


def beadruin(src, out):
    k = Kit(src, coat="scales")
    body(k)
    fins(k)
    seal(k)
    beads(k)
    k.build(voxel=0.0036, smooth=4, band=0.005, wband=0.035)
    k.eye_states(lambda st: eyes(k, st))
    k.export(out)


if __name__ == "__main__":
    beadruin(*args())
