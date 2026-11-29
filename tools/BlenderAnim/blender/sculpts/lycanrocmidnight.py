# Lycanroc (Midnight Form) sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lycanrocmidnight.py -- <the export's Lycanroc-Midnight.glb> <out.glb>
# Another body than the Midday Form's (lycanroc.py, whose eye, mouth line, claws, spikes and rocks it follows, through
# rockruff.py's helpers): a red werewolf risen on its hind legs, hunched forward. From the references, largest mass
# first: a great pale mane from the crown down over the back, spiky in thick locks swept up and back, one long lock
# hanging forward over the face's -X side with a dark tip; the head carried low and forward of the chest, a long
# pointed snout, white under the jaw, a black nose, small red ears; red-pink fierce eyes; a hunched trunk; long red
# arms hanging forward to below the knees, white hands with dark claws, a dark rock off the back of each upper arm;
# crouched legs, red thighs fused into the hips with white jagged marks on their lower part, white shins and big
# white feet with dark claws; a small white tufted tail low behind.
# Joints: body (0, 0, 0.32), head (0, -0.07, 0.42), arms (+-0.07, -0.04, 0.4), legs (+-0.05, 0.02, 0.22),
# tail (0, 0.03, 0.24). Height about 0.56.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, srgb, inside, unit, lumpy, tri, on_ell, args, sibling

r_ = sibling("rockruff")

RED, WHITE, MANE, LOCK = "#C42A3C", "#F2F0EE", "#E2DEDC", "#6A625E"
ROCK, CLAW, NOSE, INK = "#4E423C", "#4A4240", "#141414", "#2A1218"
PINK, IRIS, PUPIL, EARIN = "#F7A4BC", "#E2304E", "#1A0A10", "#6E5A58"

HC = np.array([0.0, -0.155, 0.415])        # the head's middle: low and forward of the chest
HR = np.array([0.066, 0.072, 0.062])
SC = HC + np.array([0, -0.088, -0.034])    # the long pointed snout, tipped down
SR = np.array([0.034, 0.07, 0.032])
MANE_C = np.array([0.0, -0.025, 0.455])      # the mane's middle, over the crown and the shoulders


def eye(u, v):
    """A fierce red eye: pink round a red iris, a small dark pupil, a glint."""
    P, R, D = srgb(PINK), srgb(IRIS), srgb(PUPIL)
    c = np.tile(P, (len(u), 1))
    c[np.hypot((u + 0.12) / 0.62, (v + 0.02) / 0.78) < 1] = R
    c[np.hypot((u + 0.12) / 0.26, (v + 0.02) / 0.36) < 1] = D
    c[np.hypot(u - 0.08, v - 0.32) < 0.15] = (1, 1, 1)
    return c


def lycanroc_midnight(src, out):
    k = Kit(src, coat="fur")

    # The hunched trunk, leaning some 40 degrees forward, chest high and forward, hips low behind
    k.add("rump", ell((0, 0.035, 0.25), (0.072, 0.068, 0.07)), RED, "body")
    k.add("trunk", ell((0, -0.015, 0.315), (0.07, 0.064, 0.105), rot=(40, 0, 0)), RED, "body")
    k.add("chest", ell((0, -0.075, 0.37), (0.072, 0.06, 0.062)), RED, "body")
    k.add("neck", tube([(0, -0.085, 0.385), (0, -0.13, 0.415)], [0.048, 0.044]), RED, "head")

    # Crouched legs: thighs fused into the hips, knees forward, shins back to the hock, big white feet forward
    k.add("thigh", ell((0.062, -0.01, 0.19), (0.052, 0.07, 0.066), rot=(-30, 0, 0)), RED, "leg{s}", mirror=True)
    k.add("shin", tube([(0.068, -0.055, 0.13), (0.074, 0.0, 0.075), (0.076, 0.03, 0.045)], [0.04, 0.032, 0.028]),
          WHITE, "leg{s}", mirror=True)
    k.add("foot", ell((0.076, -0.03, 0.022), (0.036, 0.062, 0.024)), WHITE, "leg{s}", mirror=True)
    # The thighs' white jagged marks on their lower part, the shins white
    k.paint(lambda P: inside(P[:, 2] - (0.15 + 0.022 * tri(P[:, 1] / 0.035)), 0.002), WHITE, on=["thigh", "shin"])
    for j, dx in enumerate((-1, 0, 1)):
        a = np.array([0.076 + dx * 0.02, -0.088, 0.016])
        k.add(f"toe{j}", r_.spike(a, (0.3 * dx, -1, -0.5), 0.036, 0.012, 0.009), CLAW, "leg{s}", fuse=False,
              mirror=True, surface="shell")

    # Long arms hanging forward from the shoulders, elbows bent out, red to the wrist, white hands with dark claws
    sh, el, wr = np.array([0.072, -0.05, 0.395]), np.array([0.1, -0.055, 0.265]), np.array([0.085, -0.2, 0.15])
    k.add("upperarm", tube([sh, el], [0.036, 0.03]), RED, "arm{s}", mirror=True)
    k.add("forearm", tube([el, wr], [0.03, 0.026]), RED, "arm{s}", mirror=True)
    k.add("hand", ell(wr + (0, -0.012, -0.025), (0.03, 0.034, 0.034)), WHITE, "arm{s}", mirror=True)
    k.paint(lambda P: inside(P[:, 2] - 0.148, 0.002) * (P[:, 1] < -0.15), WHITE, on=["forearm", "hand"])
    for j, dx in enumerate((-1, 0, 1)):
        a = wr + np.array([dx * 0.016, -0.036, -0.048])
        k.add(f"claw{j}", r_.spike(a, (0.25 * dx, -0.6, -1), 0.034, 0.01, 0.008), CLAW, "arm{s}", fuse=False,
              mirror=True, surface="shell")
    for s in (1, -1):
        k.add(f"armrock{'R' if s > 0 else 'L'}", r_.rock((s * 0.098, -0.06, 0.32), (s * 0.45, 0.8, 0.25), 0.075, 0.02,
                                                        seed=31 + s), ROCK, "arm" + ("R" if s > 0 else "L"),
              fuse=False, surface="shell")

    # The head low and forward, the long snout tipped down, white under the jaw, a black nose
    k.add("head", ell(HC, HR), RED, "head")
    k.add("snout", ell(SC, SR, rot=(20, 0, 0)), RED, "head")
    k.add("jaw", ell(SC + (0, 0.012, -0.02), (0.026, 0.052, 0.016), rot=(20, 0, 0)), WHITE, "head")
    k.paint(lambda P: inside(P[:, 2] - (SC[2] - 0.006 - 0.25 * (P[:, 1] - SC[1])), 0.002) * (P[:, 1] < HC[1] - 0.02),
            WHITE, on=["snout", "jaw", "head"])
    tip = SC + np.array([0, -SR[1] * 0.93, -SR[1] * 0.93 * math.tan(math.radians(20)) + SR[2] * 0.4])
    k.add("nose", ell(tip, (0.015, 0.012, 0.011)), NOSE, "head", fuse=False, surface="skin")

    # Small red ears up and back on the crown, dark inside, half in the mane
    for s, nm in ((1, "R"), (-1, "L")):
        b0 = HC + np.array([0.042 * s, -0.004, 0.046])
        tp = b0 + np.array([0.026 * s, 0.02, 0.08])
        k.add("ear" + nm, blade([b0, (b0 + tp) / 2, tp], [0.026, 0.018, 0.005], unit(0, 1, -0.3), 0.45), RED, "head")
    zb = HC[2] + 0.045
    k.paint(lambda P: inside(np.abs(np.abs(P[:, 0]) - 0.046 - 0.35 * (P[:, 2] - zb)) - 0.008, 0.0015)
            * (P[:, 2] > zb + 0.01) * (P[:, 2] < zb + 0.05) * (P[:, 1] < HC[1] + 0.02), EARIN, on=["ear"])

    # The great pale mane, the largest mass: over the crown, the shoulders and down the back, in thick locks swept
    # up and back that lift clear at their tips
    k.add("mane", ell(MANE_C, (0.11, 0.115, 0.085), deform=lumpy(6, 3, 0.08)), MANE, "head")
    k.add("maneback", ell((0, 0.02, 0.4), (0.092, 0.1, 0.085), deform=lumpy(5, 2, 0.07)), MANE, "body")
    k.add("manelow", ell((0, 0.075, 0.32), (0.072, 0.06, 0.06), deform=lumpy(5, 2, 0.08)), MANE, "body")
    locks = [  # (where on the mane, the way it sweeps, length, half-width): broad, laid back
        ((0.0, -0.2, 1.0), (0.0, 0.8, 0.6), 0.14, 0.045),
        ((0.5, -0.2, 0.8), (0.45, 0.8, 0.5), 0.13, 0.042),
        ((-0.5, -0.2, 0.8), (-0.45, 0.8, 0.5), 0.13, 0.042),
        ((0.25, 0.4, 1.0), (0.2, 1, 0.45), 0.14, 0.044),
        ((-0.25, 0.4, 1.0), (-0.2, 1, 0.45), 0.14, 0.044),
        ((0.9, 0.1, 0.3), (1, 0.7, 0.15), 0.11, 0.04),
        ((-0.9, 0.1, 0.3), (-1, 0.7, 0.15), 0.11, 0.04),
        ((0.6, 0.6, 0.4), (0.5, 1, 0.1), 0.12, 0.042),
        ((-0.6, 0.6, 0.4), (-0.5, 1, 0.1), 0.12, 0.042),
        ((0.85, -0.25, -0.15), (1, 0.3, -0.45), 0.09, 0.036),
        ((-0.85, -0.25, -0.15), (-1, 0.3, -0.45), 0.09, 0.036),
    ]
    R = np.array([0.11, 0.115, 0.085])
    for i, (d, w, ln, hw) in enumerate(locks):
        p, n = on_ell(MANE_C, R, d)
        k.add(f"manelock{i}", r_.spike(p - n * 0.02, w, ln, hw, hw * 0.6), MANE, "head", fuse=False, surface="fur")
    for i, (x, y, z, d) in enumerate(((0.06, 0.08, 0.42, (0.5, 1, 0.35)), (-0.06, 0.08, 0.42, (-0.5, 1, 0.35)),
                                      (0.0, 0.11, 0.36, (0.0, 1, -0.1)), (0.05, 0.1, 0.32, (0.6, 0.8, -0.4)),
                                      (-0.05, 0.1, 0.32, (-0.6, 0.8, -0.4)))):
        k.add(f"backlock{i}", r_.spike((x, y, z), d, 0.1, 0.032, 0.02), MANE, "body", fuse=False, surface="fur")

    # The long lock hanging forward over the face's -X side, its tip dark
    # (a crescent from the crown out past the -X cheek and down beside the snout: three hulls, broad, thick)
    a0, a1, a2, a3 = (HC + (-0.025, -0.0, 0.075), HC + (-0.068, -0.07, 0.04), HC + (-0.074, -0.12, -0.03),
                      HC + (-0.062, -0.15, -0.11))
    def seg(p, q, wp, wq):
        return hull([p + (-wp * 0.6, wp * 0.4, 0), p + (wp * 0.6, -wp * 0.4, 0), p + (0, 0, wp), p + (0, 0, -wp * 0.5),
                     q + (-wq * 0.6, wq * 0.4, 0), q + (wq * 0.6, -wq * 0.4, 0), q + (0, 0, wq), q + (0, 0, -wq * 0.5)])
    k.add("forelock", seg(a0, a1, 0.034, 0.03), MANE, "head", fuse=False, surface="fur")
    k.add("forelockmid", seg(a1, a2, 0.03, 0.024), MANE, "head", fuse=False, surface="fur")
    k.add("forelocktip", hull([a2 + (-0.016, 0.012, 0.0), a2 + (0.016, -0.01, 0.0), a2 + (0, 0, 0.022),
                               a2 + (0, 0, -0.012), a3]), LOCK, "head", fuse=False, surface="fur")

    # The small white tufted tail low behind
    TB = np.array([0.0, 0.08, 0.235])
    k.add("tail", tube([TB, TB + (0.02, 0.06, -0.04), TB + (0.035, 0.1, -0.08)], [0.03, 0.034, 0.024]), WHITE, "tail")
    for i, (d, ln) in enumerate((((0.3, 0.8, -0.6), 0.06), ((0.6, 0.6, -0.2), 0.05), ((0.1, 0.7, -1), 0.05))):
        k.add(f"tailfur{i}", r_.spike(TB + (0.03, 0.09, -0.06), d, ln, 0.02, 0.013), WHITE, "tail", fuse=False,
              surface="fur")

    # A grin along the jaw on both sides
    CR, CK = srgb(RED), srgb(INK)
    def mouth(u, v):
        c = np.tile(CR, (len(u), 1))
        c[(np.abs(v - 0.3 * u) < 0.28) & (np.abs(u) < 0.95)] = CK
        return c
    for s in (1, -1):
        k.decal(SC + (s * SR[0] * 0.88, -0.012, -0.012), (s, -0.35, -0.2), (0.032, 0.009),
                mouth if s > 0 else (lambda a, b: mouth(-a, b)), eps=0.002, rings=8, segs=40)

    k.build(voxel=0.0058, smooth=4, band=0.004, wband=0.05)

    # Fierce red eyes, their tops cut by a brow sloping down to the snout
    de = unit(0.55, -0.8, 0.14)
    E = HC + de / np.linalg.norm(de / HR) + np.array([0, -0.004, 0])
    cut = [(math.cos(t), min(math.sin(t), 0.25 + 0.45 * math.cos(t))) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
    k.eye_states(lambda s: r_.lay_eyes(k, s, E, de, (0.026, 0.024), eye, RED, INK, outline=cut))
    k.export(out)


if __name__ == "__main__":
    lycanroc_midnight(*args())
