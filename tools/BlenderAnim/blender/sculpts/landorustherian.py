# Landorus in its Therian Forme, sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/landorustherian.py -- <Landorus-Therian.glb> <out.glb>
#
# Another body than the Incarnate genie (landorus.py and tornadus.py are the examples for its palette, its white log of
# cloud, its pink points and its fierce eyes). From the references: a stocky orange beast like a great cat on four short
# thick legs, its head large and broad and carried low in front; a great white log of cloud lying across the crown,
# wider than the head, its ends grey; four pink points up the forehead under it; a ragged white beard down the cheeks
# and the chin, two white fangs; fierce yellow eyes under a dark scowling brow; big round pink spots on the haunches
# and the flanks, a pink band round each leg; each paw in a cuff of white cloud with pink claws; its tail a heavy brown
# branch rising from the rump high over the back and curling forward, knobbly, its stubs and its end capped pink.
# The joints: body (0, 0, 0.36), tail (0, 0.19, 0.4), head (0, -0.17, 0.42), legs (+-0.09, -0.15, 0.3),
# hind legs (+-0.09, 0.16, 0.3).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, lathe, boxy, srgb, inside, smoothstep, unit, eye_look, polygon, on_ell, lumpy, args,
                       sibling)

T = sibling("tornadus")

ORANGE, DARKORANGE, PINK, CLAW = "#F28A32", "#B85A22", "#E68E9C", "#E77A8E"
WHITE, SHADE, LOGEND, BROWN = "#F4F4F6", "#C8CCD6", "#CBC8C2", "#7C6556"
EYEYEL, INK, PUPIL, MOUTH = "#F6CC3A", "#1E1418", "#141012", "#3A1C2A"

H = np.array([0.0, -0.3, 0.44])             # the head's middle
S = 1.22                                     # the head grown about its middle, past the measured ratio
HR = np.array([0.112, 0.098, 0.098]) * S
EYE_DIR = unit(0.5, -0.82, 0.22)
LEG_X = 0.1
LOG_C, LOG_R, LOG_HALF = H + np.array([0.0, 0.005, 0.1]), 0.066, 0.23


def trunk(k):
    k.add("trunk", ell((0, -0.01, 0.32), (0.14, 0.215, 0.13)), ORANGE, "body")
    k.add("chestmass", ell((0, -0.16, 0.34), (0.12, 0.09, 0.105)), ORANGE, "body")
    k.add("shoulder", ell((0.085, -0.15, 0.33), (0.07, 0.085, 0.1)), ORANGE, "leg{s}", mirror=True)
    k.add("haunch", ell((0.085, 0.15, 0.33), (0.075, 0.095, 0.1)), ORANGE, "hind{s}", mirror=True)
    k.add("neck", tube([(0, -0.16, 0.37), (0, -0.22, 0.41)], [0.095, 0.085]), ORANGE, "head")
    # the big round pink spots on the haunches, the flanks and the back, the stripes on the shoulders
    k.paint(T.blob_mask([((0.15, 0.16, 0.35), 0.048), ((-0.15, 0.16, 0.35), 0.046), ((0.13, -0.02, 0.33), 0.035),
                         ((-0.13, -0.03, 0.34), 0.032), ((0.06, 0.06, 0.43), 0.03), ((-0.05, 0.12, 0.43), 0.028),
                         ((0.15, 0.06, 0.38), 0.024), ((-0.15, 0.06, 0.38), 0.022)]), PINK,
            on=["trunk", "haunch", "shoulder"])
    def stripe(P):
        ax = np.abs(P[:, 0])
        d = np.abs((P[:, 2] - 0.36) - 0.6 * (P[:, 1] + 0.15))
        return inside(d - 0.011, 0.003) * (ax > 0.12) * (np.abs(P[:, 1] + 0.15) < 0.06)
    k.paint(stripe, PINK, on=["shoulder", "trunk"])


def legs(k):
    for bone, y, knee in (("leg{s}", -0.165, -0.19), ("hind{s}", 0.16, 0.2)):
        if bone.startswith("leg"):
            pts = [(LEG_X, y, 0.3), (LEG_X + 0.025, y + 0.02, 0.17), (LEG_X + 0.035, y - 0.03, 0.07)]
        else:
            pts = [(LEG_X, y, 0.3), (LEG_X + 0.025, y + 0.065, 0.18), (LEG_X + 0.035, y + 0.0, 0.07)]
        k.add(f"limb{bone[0]}", tube(pts, [0.066, 0.058, 0.05]), ORANGE, bone, mirror=True)
        paw = np.array((pts[-1][0], pts[-1][1] - 0.02, 0.04))
        k.add(f"paw{bone[0]}", ell(paw, (0.05, 0.062, 0.035)), ORANGE, bone, mirror=True)
        # the cuff of white cloud round the paw
        for i, d in enumerate(np.linspace(0, 2 * math.pi, 7, endpoint=False)):
            c = paw + (0.05 * math.cos(d), 0.055 * math.sin(d), 0.035 + 0.008 * math.sin(3 * d))
            k.add(f"cuff{bone[0]}{i}_", ell(c, (0.032, 0.032, 0.03)), WHITE, bone, mirror=True)
        for j, dx in enumerate((-0.028, 0.0, 0.028)):
            b = paw + (dx, -0.055, -0.01)
            k.add(f"claw{bone[0]}{j}", T.spike(b, b + unit(dx, -1, -0.25) * 0.045, 0.014, n=6, flat=0.8), CLAW, bone,
                  fuse=False, mirror=True, surface="shell")
    # a pink band round each leg, crisp, kept to the legs by place
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.15) - 0.016, 0.003) * (np.abs(P[:, 0]) > 0.05), PINK, on=["limb"])
    k.paint(lambda P: smoothstep(0.06, 0.02, P[:, 2]) * 0.7, SHADE, on=["cuff"])


def head(k):
    k.add("head", ell(H, HR, deform=boxy(2.3)), ORANGE, "head")
    k.add("muzzle", ell(H + S * np.array((0, -0.08, -0.04)), (0.065 * S, 0.045 * S, 0.045 * S)), ORANGE, "head")
    k.add("brow", tube([H + S * np.array((0.012, -0.09, 0.035)), H + S * np.array((0.05, -0.08, 0.05)), H + S * np.array((0.09, -0.05, 0.05))],
                       [0.014, 0.017, 0.014]), ORANGE, "head", mirror=True)
    # the ragged white beard: puffs on the cheeks and under the chin, solid locks hanging from them
    for i, (o, r) in enumerate((((0.075, -0.06, -0.04), 0.045), ((-0.075, -0.06, -0.04), 0.045),
                                ((0.0, -0.08, -0.08), 0.045), ((0.05, -0.07, -0.075), 0.04), ((-0.05, -0.07, -0.075), 0.04),
                                ((0.1, -0.02, -0.03), 0.04), ((-0.1, -0.02, -0.03), 0.04))):
        k.add(f"beard{i}_", ell(H + S * np.array(o), (S * r, S * r * 0.9, S * r)), WHITE, "head")
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        for j, (b, t, r) in enumerate((((0.1, -0.04, -0.05), (0.14, -0.05, -0.1), 0.026),
                                       ((0.065, -0.08, -0.09), (0.08, -0.1, -0.13), 0.024),
                                       ((0.13, 0.0, -0.02), (0.17, 0.0, -0.065), 0.022))):
            k.add(f"lock{sd}{j}", T.spike(H + S * np.array(b) * m, H + S * np.array(t) * m, r, n=5, flat=0.75), WHITE, "head",
                  fuse=False, surface="fur")
    k.add("lockchin", T.spike(H + S * np.array((0, -0.09, -0.11)), H + S * np.array((0, -0.1, -0.145)), 0.024, n=5, flat=0.75), WHITE, "head",
          fuse=False, surface="fur")
    # the mouth under the muzzle: dark, two white fangs down from its top
    CM, CF = srgb(MOUTH), srgb(WHITE)
    def mouth(u, v):
        c = np.tile(CM, (len(u), 1))
        for x in (-0.5, 0.5):
            c[(v > -0.1) & (np.abs(u - x) < 0.25 * (v + 0.1) + 0.02)] = CF
        return c
    k.decal(H + S * np.array((0, -0.14, -0.065)), unit(0, -1, -0.25), (0.034, 0.02), mouth, eps=0.004, rings=14, segs=48,
            outline=polygon([(-1, 1), (1, 1), (0.6, -0.7), (0, -1), (-0.6, -0.7)]))
    # the dark nose on the muzzle's tip
    k.decal(H + S * np.array((0, -0.135, -0.02)), unit(0, -1, 0.3), (0.018, 0.012), srgb(DARKORANGE), eps=0.003,
            outline=polygon([(-1, 1), (1, 1), (0, -1)]), rings=8, segs=40)
    # four pink points up the forehead, under the log
    for i, x in enumerate((-0.05, -0.017, 0.017, 0.05)):
        h = 0.095 if abs(x) < 0.03 else 0.078
        b = H + (x, -0.088 + abs(x) * 0.4, 0.045)
        k.add(f"point{i}", T.spike(b, b + (x * 0.35, -0.03, h), 0.022, n=5, flat=0.7), PINK, "head", fuse=False,
              surface="shell")
    # the log of white cloud across the crown, its ends grey, sunk a little into the head
    k.add("log", lathe(LOG_C, (1, 0, 0), [(0, -LOG_HALF), (LOG_R * 0.84, -LOG_HALF), (LOG_R, -LOG_HALF + 0.012),
                                          (LOG_R, LOG_HALF - 0.012), (LOG_R * 0.84, LOG_HALF), (0, LOG_HALF)], seg=40),
          WHITE, "head", fuse=False, surface="fur")
    for s, sd in ((1, "R"), (-1, "L")):
        k.add(f"logend{sd}", lathe(LOG_C + [s * (LOG_HALF + 0.001), 0, 0], (s, 0, 0),
              [(0, -0.003), (LOG_R * 0.72, -0.003), (LOG_R * 0.72, 0.003), (0, 0.003)], seg=40), LOGEND, "head",
              fuse=False, surface="fur")


def eyes(k):
    LID, BROW = srgb(ORANGE), srgb(DARKORANGE)
    IR, CK, CP = srgb(EYEYEL), srgb(INK), srgb(PUPIL)
    def top(u):
        return 0.2 + 0.45 * u
    def open_eye(u, v):
        r = (u / 0.98) ** 2 + (v / 0.92) ** 2
        c = np.tile(LID, (len(u), 1))
        c[r < 1] = CK
        c[r < 0.66] = IR
        c[((u + 0.05) / 0.3) ** 2 + ((v + 0.05) / 0.36) ** 2 < 1] = CP
        c[((u + 0.25) / 0.12) ** 2 + ((v - 0.12) / 0.12) ** 2 < 1] = (1, 1, 1)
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
        k.decal(p, nrm, (0.036, 0.03), look, eps=0.005, rings=20, segs=56, mirror=True)
    return lay


# --- the tail: a heavy brown branch from the rump up over the back, curling forward, its stubs capped pink ----------
TAIL = [(0.0, 0.19, 0.39), (0.035, 0.29, 0.47), (0.075, 0.33, 0.57), (0.095, 0.305, 0.67), (0.09, 0.23, 0.74),
        (0.07, 0.13, 0.765), (0.045, 0.06, 0.74)]
TAIL_R = [0.05, 0.052, 0.05, 0.048, 0.046, 0.046, 0.05]
STUBS = [(1, (1, 0.3, 0.2)), (2, (-1, 0.5, 0.0)), (3, (1, 0.5, 0.3)), (4, (-0.6, 0.2, 1)), (5, (0.7, -0.2, 0.6))]


def tail(k):
    P = [np.array(p) for p in TAIL]
    k.add("tail", tube(P, TAIL_R, per=10), BROWN, "tail")
    rs = np.random.RandomState(7)
    for i in range(1, len(P)):
        for j in range(2):
            d = unit(*rs.uniform(-1, 1, 3))
            k.add(f"tailknob{i}_{j}", ell(P[i] + d * TAIL_R[i] * 0.7, (0.026, 0.026, 0.026)), BROWN, "tail")
    caps = []
    for i, d in STUBS:
        d = unit(*d)
        a = P[i] + d * TAIL_R[i] * 0.6
        b = P[i] + d * (TAIL_R[i] + 0.035)
        k.add(f"tailstub{i}", tube([a, b], [0.03, 0.028]), BROWN, "tail")
        caps.append((b + d * 0.02, 0.028))
    end = P[-1] + unit(0, -0.5, -0.5) * TAIL_R[-1] * 0.8
    caps.append((end, 0.045))
    k.paint(T.blob_mask(caps), PINK, on=["tail"])


if __name__ == "__main__":
    src, out = args()
    k = Kit(src, coat="fur")
    trunk(k)
    legs(k)
    head(k)
    tail(k)
    k.build(voxel=0.0068, band=0.005)
    k.eye_states(eyes(k))
    k.export(out)
