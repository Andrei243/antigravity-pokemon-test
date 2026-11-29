# Thundurus in its Therian Forme, sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/thundurustherian.py -- <Thundurus-Therian.glb> <out.glb>
#
# Another body than the Incarnate genie (thundurus.py and tornadus.py are the examples for its palette, its spiked
# chain, its solid points and its fierce eyes). From the references: a sky-blue beast held upright, a broad muscular
# chest spotted dark purple (a great heart-shaped patch over the +X breast), its hips and short crouched legs dark
# purple; short thick arms ending in great hands of white cloud with dark purple claws; a blue head with a white fanged
# beard round the open mouth, fierce yellow eyes, one purple horn rising from the brow and a great mane of white cloud
# swept up and back behind it, its largest mass; its tail a dark purple cord threaded with black spiked balls, back and
# down to the ground behind it; a small pale blue gem on the belly.
# The joints: body (0, 0, 0.322), arms (+-0.08, -0.02, 0.402), tail (0, 0.05, 0.202), head (0, -0.05, 0.442),
# legs (+-0.05, 0, 0.222).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, boxy, srgb, inside, smoothstep, unit, eye_look, polygon, on_ell, args, sibling)

T = sibling("tornadus")

BLUE, DARKBLUE, PURPLE, WHITE, SHADE = "#7CC6EC", "#4A8CBC", "#4E3C86", "#F4F5F8", "#C6CAD6"
CLAW, CORD, BALL, HORN, GEM = "#4A3A80", "#3E3070", "#36363E", "#6E52B0", "#5ED2F8"
EYEYEL, INK, PUPIL, MOUTH = "#F4B23A", "#1E1418", "#141012", "#3A1C2A"

H = np.array([0.0, -0.07, 0.565])            # the head's middle
HR = np.array([0.066, 0.07, 0.062])
EYE_DIR = unit(0.55, -0.78, 0.22)
LOWER = 0.275                                  # the purple of the hips comes up to here


def body(k):
    k.add("chest", ell((0, -0.02, 0.445), (0.115, 0.088, 0.095)), BLUE, "body")
    k.add("abdomen", ell((0, -0.01, 0.34), (0.085, 0.072, 0.1)), BLUE, "body")
    k.add("hips", ell((0, 0.02, 0.265), (0.1, 0.085, 0.075)), BLUE, "body")
    k.add("neck", tube([(0, -0.02, 0.48), (0, -0.05, 0.54)], [0.06, 0.05]), BLUE, "head")
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"thigh{sd}", ell(np.array((0.08, -0.06, 0.22)) * m, (0.068, 0.085, 0.068)), BLUE, f"leg{sd}")
        k.add(f"shin{sd}", tube([np.array((0.088, -0.115, 0.2)) * m, np.array((0.092, -0.125, 0.145)) * m],
                                [0.042, 0.036]), BLUE, f"leg{sd}")
        foot = np.array((0.094, -0.14, 0.12)) * m
        k.add(f"foot{sd}", ell(foot, (0.036, 0.05, 0.026)), BLUE, f"leg{sd}")
        for j, a in enumerate((-22, 0, 22)):
            d = np.array((math.sin(math.radians(a)) * s, -math.cos(math.radians(a)), -0.9))
            b = foot + d * np.array((0.025, 0.04, 0.0))
            k.add(f"toe{sd}{j}", T.spike(b, b + unit(*d) * 0.035, 0.013, n=6, flat=0.8), CLAW, f"leg{sd}",
                  fuse=False, surface="shell")
    # the hips and legs dark purple, its edge ragged as the pictures draw it
    def lower(P):
        edge = LOWER + 0.018 * np.sin(P[:, 0] * 60) + 0.012 * np.sin(P[:, 1] * 45)
        return inside(P[:, 2] - edge, 0.003)
    k.paint(lower, PURPLE, on=["hips", "abdomen", "thigh", "shin", "foot", "tailroot"])
    # the dark purple spots: a great heart over the +X breast, others over the chest, arms and back
    k.paint(T.blob_mask([((0.06, -0.1, 0.47), 0.034), ((0.1, -0.08, 0.47), 0.032), ((0.08, -0.1, 0.43), 0.028),
                         ((-0.07, -0.09, 0.5), 0.022), ((-0.05, -0.08, 0.38), 0.02), ((0.04, -0.08, 0.36), 0.016),
                         ((0.0, 0.08, 0.46), 0.035), ((-0.07, 0.07, 0.4), 0.028), ((0.07, 0.07, 0.38), 0.024),
                         ((0.16, -0.02, 0.48), 0.022), ((-0.16, -0.02, 0.48), 0.02)]), PURPLE,
            on=["chest", "abdomen", "shoulder", "upper"])
    k.decal((0.0, -0.08, 0.33), unit(0, -1, 0.05), (0.012, 0.02), srgb(GEM), eps=0.003,
            outline=polygon([(0, 1), (1, 0), (0, -1), (-1, 0)]), rings=10, segs=48)


def arms(k):
    """Short thick arms out and forward, each ending in a great hand of white cloud with dark claws."""
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"shoulder{sd}", ell(np.array((0.105, -0.02, 0.47)) * m, (0.058, 0.058, 0.058)), BLUE, f"arm{sd}")
        k.add(f"upper{sd}", tube([np.array((0.12, -0.02, 0.46)) * m, np.array((0.17, -0.06, 0.42)) * m,
                                  np.array((0.19, -0.11, 0.42)) * m], [0.042, 0.038, 0.034]), BLUE, f"arm{sd}")
        hand = np.array((0.2, -0.15, 0.42)) * m
        for i, (o, r) in enumerate((((0, 0, 0), 0.05), ((0.025, -0.02, 0.03), 0.04), ((-0.02, -0.025, 0.025), 0.038),
                                    ((0.03, 0.01, -0.03), 0.036), ((-0.015, 0.02, -0.035), 0.034),
                                    ((0.0, -0.045, -0.005), 0.034))):
            k.add(f"hand{sd}{i}_", ell(hand + np.array(o) * m, (r, r, r * 0.95)), WHITE, f"arm{sd}")
        for j, (o, d) in enumerate((((0.02, -0.07, 0.03), (0.2, -1, 0.35)), ((-0.015, -0.075, 0.01), (-0.1, -1, 0.1)),
                                    ((0.025, -0.07, -0.02), (0.25, -1, -0.25)), ((-0.04, -0.04, 0.035), (-0.6, -0.8, 0.3)))):
            b = hand + np.array(o) * m
            k.add(f"claw{sd}{j}", T.spike(b, b + unit(*(np.array(d) * m)) * 0.045, 0.017, n=6, flat=0.75), CLAW,
                  f"arm{sd}", fuse=False, surface="shell")
    k.paint(lambda P: smoothstep(0.4, 0.36, P[:, 2]) * 0.6, SHADE, on=["hand"])


def head(k):
    k.add("head", ell(H, HR, deform=boxy(2.3)), BLUE, "head")
    k.add("snout", ell(H + (0, -0.055, -0.02), (0.05, 0.04, 0.036)), BLUE, "head")
    k.add("brow", tube([H + (0.01, -0.068, 0.03), H + (0.04, -0.062, 0.042), H + (0.066, -0.04, 0.044)],
                       [0.012, 0.014, 0.012]), BLUE, "head", mirror=True)
    # the white fanged beard: a mass round the mouth, its solid points out past the cheeks and down past the chin
    k.add("beard", ell(H + (0, -0.075, -0.035), (0.06, 0.03, 0.028)), WHITE, "head")
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        for j, (b, t, r) in enumerate((((0.05, -0.07, -0.03), (0.115, -0.065, -0.02), 0.02),
                                       ((0.055, -0.07, -0.045), (0.095, -0.08, -0.1), 0.019),
                                       ((0.025, -0.09, -0.05), (0.035, -0.105, -0.105), 0.017))):
            k.add(f"fang{sd}{j}", T.spike(H + np.array(b) * m, H + np.array(t) * m, r, n=5, flat=0.75), WHITE, "head",
                  fuse=False, surface="fur")
    # the open mouth on the beard's front: dark, two white fangs down from its top
    CM, CF = srgb(MOUTH), srgb(WHITE)
    def mouth(u, v):
        c = np.tile(CM, (len(u), 1))
        for x in (-0.5, 0.5):
            c[(v > 0.0) & (np.abs(u - x) < 0.26 * v + 0.02)] = CF
        return c
    k.decal(H + (0, -0.104, -0.036), unit(0, -1, -0.1), (0.032, 0.018), mouth, eps=0.004, rings=14, segs=48,
            outline=polygon([(-1, 1), (1, 1), (0.7, -0.6), (0.25, -1), (-0.25, -1), (-0.7, -0.6)]))
    # the purple horn up out of the brow
    k.add("horn", T.spike(H + (0.0, -0.035, 0.05), H + (0.012, 0.0, 0.18), 0.024, n=6), HORN, "head", fuse=False,
          surface="shell")
    # the great mane of white cloud swept up and back: billows in a fan behind the crown
    for i, (o, r) in enumerate((((0, 0.04, 0.05), (0.07, 0.06, 0.05)), ((0.06, 0.07, 0.07), (0.055, 0.075, 0.045)),
                                ((-0.06, 0.07, 0.07), (0.055, 0.075, 0.045)), ((0.0, 0.1, 0.11), (0.065, 0.08, 0.045)),
                                ((0.1, 0.11, 0.05), (0.045, 0.07, 0.04)), ((-0.1, 0.11, 0.05), (0.045, 0.07, 0.04)),
                                ((0.05, 0.16, 0.12), (0.05, 0.075, 0.04)), ((-0.05, 0.16, 0.12), (0.05, 0.075, 0.04)),
                                ((0.0, 0.2, 0.08), (0.06, 0.07, 0.042)), ((0.09, 0.18, 0.06), (0.04, 0.06, 0.035)),
                                ((-0.09, 0.18, 0.06), (0.04, 0.06, 0.035)), ((0, 0.05, -0.02), (0.06, 0.05, 0.05)))):
            k.add(f"mane{i}_", ell(H + np.array(o) + (0, 0.035 if o[1] > 0.06 else 0.0, -0.015), r), WHITE, "head")
    k.paint(lambda P: smoothstep(H[2] + 0.06, H[2] - 0.0, P[:, 2]) * 0.7 * (P[:, 1] > H[1] + 0.1), SHADE, on=["mane"])


def eyes(k):
    LID, BROW = srgb(BLUE), srgb(DARKBLUE)
    IR, CK, CP = srgb(EYEYEL), srgb(INK), srgb(PUPIL)
    def top(u):
        return 0.15 + 0.5 * u
    def open_eye(u, v):
        r = (u / 0.98) ** 2 + (v / 0.9) ** 2
        c = np.tile(LID, (len(u), 1))
        c[r < 1] = CK
        c[r < 0.64] = IR
        c[((u + 0.06) / 0.32) ** 2 + ((v + 0.06) / 0.4) ** 2 < 1] = CP
        c[((u + 0.25) / 0.12) ** 2 + ((v - 0.15) / 0.12) ** 2 < 1] = (1, 1, 1)
        return c
    p, nrm = on_ell(H, HR, EYE_DIR)
    def lay(state):
        base = eye_look(state, open_eye, LID, CK, line=0.16)
        def look(u, v):
            c = base(u, v)
            if state in ("Open", "Fierce"):
                t = top(u)
                c[v > t] = BROW
                c[np.abs(v - t) < 0.11] = CK
            return c
        k.decal(p, nrm, (0.028, 0.022), look, eps=0.005, rings=20, segs=56, mirror=True)
    return lay


# --- the tail: a dark purple cord threaded with black spiked balls, back and down to the ground behind ---------------
TAIL = [(0.0, 0.05, 0.25), (0.04, 0.15, 0.23), (0.09, 0.235, 0.2), (0.135, 0.29, 0.16), (0.16, 0.325, 0.11),
        (0.15, 0.335, 0.07), (0.1, 0.32, 0.05)]
BALLS = [(2, 0.05), (3, 0.044), (4, 0.038), (5, 0.033), (6, 0.028)]


def tail(k):
    P = [np.array(p) for p in TAIL]
    k.add("tailcord", tube(P[1:], [0.016, 0.015, 0.014, 0.013, 0.013, 0.012], per=10), CORD, "tail", fuse=False)
    mid = np.array([0.1, 0.24, 0.12])
    for i, r in BALLS:
        c = P[i]
        k.add(f"tailball{i}", ell(c, (r, r, r), sub=3), BALL, "tail", fuse=False, surface="metal")
        o = c - mid; o[1] *= 0.5; o /= np.linalg.norm(o)
        for j, d in enumerate([unit(*(o + np.array([0, 0, 0.8]))), unit(*(o + np.array([0.6, -0.5, 0])))]):
            k.add(f"tailspike{i}_{j}", T.spike(c + d * r * 0.6, c + d * r * 1.85, r * 0.38, n=6), BALL, "tail",
                  fuse=False, surface="metal")
    # the thick purple root of the tail, one line out of the hips, tapering to the cord
    k.add("tailroot", tube([P[0], P[1], (P[1] + P[2]) / 2], [0.07, 0.045, 0.022]), PURPLE, "tail")


if __name__ == "__main__":
    src, out = args()
    k = Kit(src, coat="fur")
    body(k)
    arms(k)
    head(k)
    tail(k)
    k.build(voxel=0.006, band=0.005)
    k.eye_states(eyes(k))
    k.export(out)
