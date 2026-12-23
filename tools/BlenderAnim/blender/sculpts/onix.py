# Onix (No. 95) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/onix.py -- <the export's Onix.glb> <out.glb>
# From its two pictures: a serpent of boulders. The tail's pebbles lie before it on the ground and grow into stones that
# run round to its left, climb, and arch over in boulders as wide as a third of its height; from the arch hangs a head as
# large as any of them, cut from planes: a dome, a ridge from the horn down to the point of the snout, brows that cut two
# hard white eyes, cheek plates, a jaw dropped open on the dark; and the horn, a tall blade of stone.
# The line is written as both cameras see it: u to the right of the front one's picture, v away from it, z up.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, unit, srgb, hull, args, sibling

g = sibling("glacirune"); ramp = g.ramp
eyes5 = sibling("pharaurum").eyes5
boulder = sibling("ironwyrm").boulder

ROCK = ("#6B6B77", "#9C9DA8", "#C3C5CE")
DARK, INK = "#17151B", "#1C1B22"
W = lambda u, v, z: np.array([0.853 * u - 0.522 * v, 0.522 * u + 0.853 * v, z])

# (u, v, z), its half width, half its length along the line, the bone it goes on
LINE = [((-0.475, -0.075, 0.026), 0.026, 0.03, "tail"), ((-0.42, -0.125, 0.03), 0.033, 0.045, "tail"), ((-0.345, -0.155, 0.036), 0.04, 0.05, "tail"), ((-0.262, -0.17, 0.052), 0.056, 0.056, "tail"), ((-0.165, -0.172, 0.072), 0.077, 0.074, "tail"),
        ((-0.045, -0.165, 0.09), 0.096, 0.09, "body"), ((0.095, -0.14, 0.104), 0.111, 0.1, "seg1"), ((0.24, -0.085, 0.118), 0.125, 0.112, "seg2"), ((0.37, 0.02, 0.145), 0.137, 0.12, "seg3"), ((0.425, 0.12, 0.29), 0.146, 0.124, "seg4"),
        ((0.415, 0.165, 0.475), 0.156, 0.13, "seg5"), ((0.335, 0.165, 0.66), 0.168, 0.136, "seg6"), ((0.175, 0.13, 0.8), 0.178, 0.142, "seg7"), ((-0.01, 0.075, 0.825), 0.17, 0.136, "seg8")]

HC, R = W(-0.19, -0.09, 0.645), 0.182
PITCH = math.radians(9)


def hp(x, y, z):
    y, z = y * math.cos(PITCH) - z * math.sin(PITCH), z * math.cos(PITCH) + y * math.sin(PITCH)
    return HC + np.array([x, y, z]) * R


def rock(b, name, P, bone, seed, merge=6.0, tone=1.0):
    """Flat faces, each in a tone of its own by how it looks at the sky."""
    V, F = hull(P, merge=merge); r = np.random.RandomState(seed); C = np.zeros((len(V), 3)); up = unit(0.2, -0.45, 0.87)
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n = n / max(np.linalg.norm(n), 1e-12)
        C[f] = ramp([n @ up + r.uniform(-0.14, 0.14)], [(-0.8, ROCK[0]), (-0.1, ROCK[1]), (0.45, ROCK[1]), (0.95, ROCK[2])])[0] * r.uniform(0.95, 1.05)
    b.add(name, (V, F), None, bone, tint=np.clip(C * tone, 0, 1), fuse=False, surface="shell")


def add_line(b):
    P = [W(*p) for p, *_ in LINE] + [HC + (0, 0.05, 0.05)]
    for i, (p, r, L, bone) in enumerate(LINE):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        rock(b, f"stone{i}", boulder(P[i], d, r, L * 1.08, 300 + 7 * i, n=13 if r > 0.09 else 11), bone, 40 + i, merge=2.5, tone=0.86 + 0.012 * i)


def add_head(b):
    def H(n, P, m=False, seed=0, t=1.0, merge=6.0):
        for s in ((1, -1) if m else (1,)):                                      # the head hangs off the midline: its pairs are made here
            rock(b, n + ("L" if s < 0 else ""), [hp(x * s, y, z) for x, y, z in P], "head", 900 + seed, merge, t)
    pair = lambda P: P + [(-x, y, z) for x, y, z in P if x]
    b.add("core", ell(hp(0, -0.5, -0.1), np.array([0.86, 0.58, 0.44]) * R), "#8C8D98", "head")
    H("skull", pair([(0.5, -0.72, 0.84), (0.34, -0.2, 1.2), (0.9, -0.42, 0.62), (1.0, 0.2, 0.55), (1.02, 0.5, 0.05), (0.7, 0.75, 0.75), (0.45, 1.0, 0.1), (0.62, 0.8, -0.5), (0.95, 0.15, -0.5), (0.3, 0.5, 1.12), (0.86, -0.7, 0.25), (0.3, -0.98, 0.3), (0, -0.86, 0.82)]), seed=1)
    H("brow", [(0.05, -1.16, 0.0), (0.1, -1.0, 0.46), (0.5, -1.13, 0.22), (0.98, -0.78, 0.44), (1.04, -0.52, 0.38), (0.62, -0.86, 0.62), (0.16, -0.82, 0.07), (0.92, -0.5, 0.26), (0.94, -0.42, 0.6)], True, 2, 1.04)
    H("ridge", pair([(0.1, -0.98, 0.62), (0.14, -1.2, 0.12), (0.17, -1.34, -0.4), (0.2, -1.46, -0.84), (0.12, -1.4, -1.0), (0.24, -0.95, 0.1), (0.3, -1.1, -0.9), (0, -1.12, 0.5), (0, -1.5, -0.8), (0, -1.33, 0.0)]), seed=3, t=1.08)
    H("muzzle", [(0.12, -1.18, -0.3), (0.55, -1.05, -0.33), (0.9, -0.72, -0.26), (0.98, -0.5, -0.36), (0.84, -0.74, -0.66), (0.42, -1.22, -0.88), (0.16, -1.4, -0.92), (0.16, -1.36, -0.6), (0.3, -0.5, -0.8), (0.8, -0.35, -0.55), (0.3, -0.9, -0.2)], True, 4)
    H("jowl", [(0.88, -0.44, 0.22), (1.1, -0.2, 0.3), (1.2, 0.25, 0.06), (1.08, 0.36, -0.55), (0.9, 0.0, -0.76), (0.92, -0.42, -0.3), (0.7, 0.1, 0.1), (0.7, 0.2, -0.5)], True, 5)
    H("jaw", pair([(0.2, -1.36, -1.17), (0.42, -1.2, -1.1), (0.74, -0.66, -0.94), (0.92, -0.2, -0.66), (0.86, 0.1, -0.76), (0.6, -0.1, -1.18), (0.26, -0.98, -1.42), (0.62, -0.62, -1.24), (0, -1.38, -1.24), (0.4, 0.3, -0.9)]), seed=6, t=0.95)
    H("hinge", pair([(0.9, 0.0, -0.3), (0.94, 0.4, -0.35), (0.6, 0.82, -0.4), (0.62, 0.62, -0.8), (0.86, 0.12, -0.86), (0.6, 0.1, -1.05), (0.4, 0.4, -1.0)]), seed=9, t=0.96)
    b.add("mouth", hull([hp(*p) for p in pair([(0.16, -1.3, -0.86), (0.36, -1.14, -0.8), (0.78, -0.64, -0.6), (0.9, -0.3, -0.5), (0.9, -0.25, -0.74), (0.7, -0.62, -1.02), (0.38, -1.13, -1.2), (0.18, -1.27, -1.25), (0.3, -0.05, -0.7)])]), DARK, "head", fuse=False, surface="shell")
    # the horn: a blade cut square at its tip, with the spur behind its root
    H("horn", pair([(0.2, -0.93, 0.52), (0.2, -0.42, 0.95), (0.125, -0.66, 2.72), (0.125, -0.38, 2.66), (0.06, -1.0, 0.6), (0.05, -0.74, 2.6), (0.06, -0.34, 2.5)]), seed=7, t=1.06, merge=3)
    H("spur", pair([(0.13, -0.5, 0.9), (0.15, 0.1, 1.0), (0.06, -0.38, 1.78), (0.07, -0.12, 1.5)]), seed=8, t=0.98, merge=3)


EYE = [(-1.02, -0.42), (-0.4, 0.05), (0.2, 0.42), (0.75, 0.72), (1.0, 0.8), (0.98, 0.1), (0.7, -0.62), (0.0, -0.78), (-0.6, -0.72)]


def look(u, v):
    c = np.tile(srgb("#F1F1F3"), (len(u), 1)); c[np.abs(u + 0.02) < 0.085] = srgb("#1A181E")
    return c


def onix(src, out):
    k = Kit(src, coat="shell"); b = g.Bird(k)
    add_line(b); add_head(b)
    b.build(voxel=0.0075, smooth=2, band=0.006, wband=0.03)
    p, n = hp(0.5, -0.97, -0.075), unit(0.5, -1, 0.02)
    eyes5(b, k.name, [(p * (1, 1, 1), n), (hp(-0.5, -0.97, -0.075), n * (-1, 1, 1))], (0.063, 0.045), EYE, look, "#8C8D98", INK, rim=INK, rimwide=1.14, cut=(0.1, 0.45), shut=0.95, lw=0.2)
    k.export(out)


if __name__ == "__main__":
    onix(*args())
