# Nailar (Carpathia No. 10196) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), grown from Naiet's script (sibling("naiet")): its hollow reed, its leaf, its eye, its palette:
#   blender --background --factory-startup --python sculpts/nailar.py -- <the export's Nailar.glb> <out.glb>
#
# The design, from the project's picture (docs/art/reference/gemini/carpathia/10196-Nailar.jpg): a tall reed bird, the
# nai (panpipe) as its wings: each wing a row of eight golden-brown hollow pipes standing side by side, short by the
# body and longer toward the tip (their tops stepping up, their bottoms stepping down further), bound across their
# upper part by a thick carved green band with leaves at its ends; a short bundle of reeds wrapped in leaf for a body,
# reeds standing out of it above and below; a long neck of two reed stems to a small head in a pointed leaf hood
# knotted under the chin, a sprig of reed with leaves rising from it on one side; a pale tan face, a short beak, dark
# bold eyes; long green legs of reed with a knee at mid leg, three toes forward and one back with pale claws; a tail
# of long trailing leaves.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, ring_band, srgb, inside, unit, eye_look, args, sibling

n = sibling("naiet")
hit, reed, leaf_plate, reed_eye, board, drum = n.hit, n.reed, n.leaf_plate, n.reed_eye, n.board, n.drum

# The picture's colours, sampled
PIPES = ["#C08438", "#CA9447"]
BANDGREEN, CARVE = "#3F6E2C", "#7FAE4E"
LEAF, LEAFDARK, STEM, GOLDSTEM = n.LEAF, n.LEAFDARK, "#9DB25E", "#C9A456"
LEGGREEN, CLAW = "#6E9238", "#E3D3A0"
FACE, BEAK, INK, BLUSH = "#E4BB8A", "#C98F52", n.INK, "#E39A72"

WO = np.array([0.0, 0.02, 0.7])            # the wings' line starts here (the wing bones at +-0.08, 0.02, 0.68)
WD = unit(1, 0.24, 0.42)                    # and runs out, swept back a little and raised (redone 2026-12-19: was level)
PIPE_R = 0.028
HC = np.array([0.0, -0.11, 1.12])         # the head's middle (its bone at 0, -0.04, 1.06)


def wing(k):
    """One wing (authored on +X, mirrored): eight pipes stepping in length, a carved band across their upper part."""
    m = 8
    s0, s1 = 0.115, 0.465
    for i in range(m):
        t = i / (m - 1)
        p = WO + WD * (s0 + (s1 - s0) * t)
        top = p[2] + 0.12 + 0.13 * t
        bottom = p[2] - 0.02 - 0.3 * t
        reed(k, f"pipe{i}", (p[0] - 0.035 * t, p[1], bottom), (p[0] + 0.035 * t, p[1], top), PIPE_R, PIPES[i % 2], "wing{s}",
             nodes=(0.3, 0.72) if i % 2 else (0.22, 0.6), mirror=True)
    # The band: a thick flat-faced bar along the pipes, thicker than they are, so it shows front and back
    a, b = WO + WD * (s0 - 0.05), WO + WD * (s1 + 0.04)
    za, zb = a[2] + 0.07, b[2] + 0.085
    across = unit(-WD[1], WD[0], 0)              # the band's depth, square to the wing line in plan
    pts = []
    for q, z in ((a, za), (b, zb)):
        for dz in (-0.036, 0.036):
            for dy in (-0.042, 0.042):
                pts.append(np.array([q[0], q[1], z + dz]) + across * dy)
    k.add("band", hull(pts), BANDGREEN, "wing{s}", fuse=False, surface="leaf", mirror=True)
    # The carving: a pale wavy line along each face of the band
    for side in (-1, 1):
        pts = []
        for j in range(14):
            t = j / 13
            q = a + (b - a) * t
            z = za + (zb - za) * t + 0.012 * math.sin(t * 9.0)
            pts.append(np.array([q[0], q[1], z]) + across * side * 0.0445)
        k.add(f"carve{'ab'[side > 0]}", tube(pts, [0.0075] * 14, seg=10, per=4), CARVE, "wing{s}", fuse=False,
              surface="leaf", mirror=True)
    # Leaves tied at the band's outer end and by the shoulder
    tip = np.array([b[0], b[1], zb])
    leaf_plate(k, "wingleaf", tip + WD * 0.01, unit(0.35, 0.1, -0.9), (0, 1, 0.3), 0.09, 0.03, 0.014, LEAF, "wing{s}",
               mirror=True)
    leaf_plate(k, "wingleafb", tip + WD * 0.01 + (0, 0, 0.02), unit(0.3, 0.15, 0.9), (0, 1, 0.3), 0.07, 0.026,
               0.014, LEAF, "wing{s}", mirror=True)


def nailar(src, out):
    k = Kit(src, coat="leaf")

    # The body: a short bundle of reeds wrapped in leaf, the reeds standing out of it above and below
    # (Redone 2026-12-19: the leaf wrap was as tall as the bundle and the legs thick leaf-wrapped thighs bent
    # forward at the knee, so the whole read as a green person in a costume; now the golden reeds show, the wrap is a
    # band, and the legs are thin reed shanks bent back at the heel like a wading bird's.)
    CORE = ell((0, 0.01, 0.69), (0.125, 0.11, 0.048), deform=drum(5))
    k.add("pith", ell((0, 0.01, 0.6), (0.075, 0.065, 0.11), deform=drum(3)), n.CORE, "body")
    k.add("wrap", CORE, LEAF, "body")
    def edge(P):
        a = np.arctan2(P[:, 0], -(P[:, 1] - 0.01))
        line = (P[:, 2] - 0.69) - 0.03 * np.sin(a + 0.4) + 0.006 * a
        return inside(np.abs(line) - 0.005, 0.0018) * inside(np.abs(P[:, 2] - 0.69) - 0.06)
    k.paint(edge, LEAFDARK, on=["wrap"])
    for i in range(9):
        a = i * 2 * math.pi / 9 + 0.3
        x, y = math.sin(a) * 0.082, -math.cos(a) * 0.07 + 0.01
        top = 0.84 + 0.05 * ((i * 4) % 3) / 2
        reed(k, f"breed{i}", (x, y, 0.47 + 0.01 * (i % 2)), (x * 1.1, y * 1.1, top), 0.031,
             PIPES[i % 2], "body", nodes=(0.4, 0.86))

    wing(k)

    # The neck: two reed stems bound together, rising to the head and carried a little forward
    k.add("neck", tube([(0, -0.02, 0.76), (0, -0.015, 0.88), (0, -0.06, 0.98), (0, -0.1, 1.07)],
                       [0.036, 0.033, 0.032, 0.032]), STEM, "neck")
    k.add("neckb", tube([(0.03, 0.002, 0.77), (0.03, 0.002, 0.88), (0.024, -0.045, 0.98)], [0.023, 0.021, 0.02]),
          GOLDSTEM, "neck")
    for z, y in ((0.85, -0.016),):
        k.add(f"necknode{z}", ring_band((0, y, z), (0, -0.12, 1), 0.039, 0.009, thick=0.005, nu=37), n.NODE,
              "neck", fuse=False, surface="leaf")

    # The head: a pale face standing out of a leaf hood, the hood's point up and back, its ends knotted under the chin
    HOOD = ell(HC + (0, 0.03, 0.012), (0.1, 0.098, 0.104))
    k.add("hood", HOOD, LEAF, "head")
    FACESHAPE = ell(HC + (0, -0.02, -0.012), (0.079, 0.072, 0.074))
    k.add("face", FACESHAPE, FACE, "head")
    k.add("hoodtip", hull([HC + (0.035, 0.035, 0.07), HC + (-0.035, 0.035, 0.07), HC + (0, 0.07, 0.07),
                           HC + (0, 0.0, 0.08), HC + (0.012, 0.085, 0.17), HC + (-0.012, 0.085, 0.17),
                           HC + (0, 0.1, 0.18)]), LEAF, "head", fuse=False, surface="leaf")
    k.add("knot", ell(HC + (0, -0.04, -0.09), (0.03, 0.026, 0.024)), LEAF, "head")
    for s in (1, -1):
        leaf_plate(k, f"tie{'RL'[s < 0]}", HC + (0.01 * s, -0.05, -0.1), unit(0.6 * s, -0.4, -0.7), (0, 1, 0), 0.06,
                   0.02, 0.012, LEAF, "head")
    # The sprig of reed on the +X side, with two leaves
    sp = [HC + (0.05, 0.03, 0.05), HC + (0.068, 0.04, 0.11), HC + (0.08, 0.05, 0.155)]
    k.add("sprig", tube(sp, [0.014, 0.013, 0.012], seg=12), GOLDSTEM, "head", fuse=False, surface="leaf")
    leaf_plate(k, "sprigleaf", sp[2], unit(0.8, 0.0, 0.45), (0, 1, 0.2), 0.065, 0.022, 0.012, LEAF, "head")
    leaf_plate(k, "sprigleafb", sp[1] + (0, 0, 0.01), unit(-0.6, -0.1, 0.6), (0, 1, 0.2), 0.05, 0.018, 0.012, LEAF,
               "head")
    # A short beak
    FC = hit(FACESHAPE, HC + (0, -0.4, -0.02), (0, 1, 0))
    k.add("beak", hull([FC + (0.024, 0.012, 0.012), FC + (-0.024, 0.012, 0.012), FC + (0.022, 0.012, -0.016),
                        FC + (-0.022, 0.012, -0.016), FC + (0, -0.055, -0.012), FC + (0, -0.012, 0.016)]),
          BEAK, "head", fuse=False, surface="shell")

    # Long reed legs: the thigh a leaf-wrapped mass fused into the body, a knee at mid leg, the shank bent back a little
    for s, nm, dy in ((1, "R", -0.015), (-1, "L", 0.025)):
        m = np.array([s, 1, 1.0])
        hip, knee, ankle = (0.065, dy, 0.53), (0.082, dy + 0.07, 0.3), (0.092, dy - 0.01, 0.055)
        k.add("thigh" + nm, tube([np.array(p) * m for p in [hip, (0.075, dy + 0.035, 0.42), knee]], [0.05, 0.036, 0.026]),
              LEAF, "leg" + nm)
        k.add("shank" + nm, tube([np.array(p) * m for p in [knee, (0.088, dy + 0.03, 0.17), ankle]], [0.022, 0.02, 0.019]),
              STEM, "leg" + nm)
        mid = (np.array(knee) + np.array(ankle)) / 2 * m
        k.add("shanknode" + nm, ring_band(mid, (np.array(ankle) - np.array(knee)) * m, 0.022, 0.01, thick=0.006, nu=37),
              n.NODE, "leg" + nm, fuse=False, surface="leaf")
        k.add("knee" + nm, ell(np.array(knee) * m, (0.027, 0.027, 0.027)), LEGGREEN, "leg" + nm)
        A = np.array(ankle) * m
        for j, (dx, fy) in enumerate(((-0.035, -0.09), (0.0, -0.11), (0.04, -0.085))):
            toe = A + (dx * s, fy, -0.04)
            k.add(f"toe{j}" + nm, tube([A + (0, 0, -0.02), toe + (0, 0, 0.008)], [0.022, 0.018]), LEGGREEN, "leg" + nm)
            d = unit(dx * s * 0.4, -1, -0.3)
            k.add(f"claw{j}" + nm, hull([toe + (0.012, 0.004, 0.012), toe + (-0.012, 0.004, 0.012),
                                         toe + (0.012, 0.004, -0.008), toe + (-0.012, 0.004, -0.008),
                                         toe + d * 0.035]), CLAW, "leg" + nm, fuse=False, surface="shell")
        k.add("heel" + nm, tube([A + (0, 0, -0.02), A + (0, 0.05, -0.035)], [0.018, 0.016]), LEGGREEN, "leg" + nm)
    k.paint(lambda P: inside(np.abs((P[:, 2] - 0.41) - 0.3 * np.abs(P[:, 0])) - 0.006, 0.002) * (P[:, 2] > 0.33)
            * (P[:, 2] < 0.5), LEAFDARK, on=["thigh"])

    # The tail: five long trailing leaves from the rump, swept back and out toward +X, each laid its own way
    TB = np.array([0.0, 0.1, 0.53])
    for i, (d, L, W, ac) in enumerate((((0.5, 0.75, -0.42), 0.46, 0.05, (0.2, -0.3, 1)),
                                        ((0.75, 0.55, -0.4), 0.5, 0.048, (-0.1, 0.3, 1)),
                                        ((0.3, 0.85, -0.55), 0.4, 0.045, (0.4, -0.2, 1)),
                                        ((0.85, 0.35, -0.55), 0.42, 0.045, (0.0, 0.4, 1)),
                                        ((0.55, 0.6, -0.68), 0.36, 0.042, (0.3, 0.2, 1)))):
        leaf_plate(k, f"tail{i}", TB + (0.01 * i, 0.0, -0.01 * i), unit(*d), unit(*ac), L, W, 0.016,
                   LEAF if i % 2 == 0 else "#5E9A3A", "tail")

    # Blush under the eyes, in every state
    for s in (1, -1):
        d = unit(0.62 * s, -0.8, -0.3)
        k.decal(hit(FACESHAPE, HC + (0, -0.02, -0.012) + d * 0.4, -d), d, (0.014, 0.009), BLUSH, eps=0.003, rings=8,
                segs=40)

    k.build(voxel=0.0085, band=0.006, wband=0.06)
    board(k.ob)

    look = reed_eye()
    eyes = []
    for s in (1, -1):
        d = unit(0.42 * s, -0.9, 0.18)
        eyes.append((s, hit(FACESHAPE, HC + (0, -0.02, -0.012) + d * 0.4, -d), d))
    def lay(state):
        for s, C, d in eyes:
            f = eye_look(state, look, srgb(FACE), srgb(INK), line=0.2)
            fn = (lambda u, v, f=f: f(u, v)) if s > 0 else (lambda u, v, f=f: f(-u, v))
            k.decal(C, d, (0.022, 0.025), fn, eps=0.004, rings=20, segs=56)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    nailar(*args())
