# Morpeko-Hangry sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/morpekohangry.py -- <the export's Morpeko-Hangry.glb> <out.glb>
# A form of the base with changes: morpeko.py's bean of a body, its split hood with the zigzag edges, its ears, feet
# and cheeks (its frame through sibling), in the Hangry Mode's colours and temper. From the references: purple where
# the base is yellow (the face, the belly and the V down the front), both halves of the hood and both ears dark grey;
# red eyes slanting down to the nose under a black brow; a grimace of clenched white teeth in a dark rim, a frown;
# the same pink cheeks and tiny nose; no seed; both arms raised with their claws spread, beside the face (held a
# little forward and clear of the cheeks); grey tail, purple feet. The drawing kicks one foot up: the rest pose
# stands on both.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, eye_look, args, outward, polygon, sibling

m_ = sibling("morpeko")
C, R, on_body, hood = m_.C, m_.R, m_.on_body, m_.hood
PURPLE, GREY = "#8A5AC4", "#66676E"
CHEEK, INK = m_.CHEEK, m_.INK
RED, BROW, TEETH, GUM = "#EC2A2E", "#2A0E16", "#FFFFFF", "#3A1C3E"


def ears(k):
    def leaf(V):
        V = V.copy()
        t = (V[:, 2] + 1) / 2
        V[:, 0] *= 1.25 - 0.95 * t ** 1.6
        return V
    for s, side in ((-1, "L"), (1, "R")):
        k.add(f"ear{side}", ell((s * 0.062, 0.006, 0.3), (0.031, 0.013, 0.05), rot=(0, -14 * s, 0), deform=leaf),
              GREY, "head")
        k.add(f"earlobe{side}", ell((s * 0.088, 0.006, 0.262), (0.022, 0.011, 0.014), rot=(0, 30 * s, 0)), GREY, "head")


def arms(k):
    """Both raised, claws spread, beside the face and a little forward of it."""
    for s, side in ((1, "R"), (-1, "L")):
        sh = np.array([0.08 * s, -0.018, 0.132])
        el = np.array([0.112 * s, -0.026, 0.152])
        hand = np.array([0.122 * s, -0.038, 0.196])
        k.add(f"arm{side}", tube([sh, el, hand], [0.021, 0.019, 0.019]), GREY, f"arm{side}")
        k.add(f"paw{side}", ell(hand + (0.0, 0.0, 0.006), (0.021, 0.017, 0.022)), GREY, f"arm{side}")
        for j, a in enumerate((-35, 0, 35)):
            d = unit(math.sin(math.radians(a)) * s * 0.8 + 0.25 * s, -0.25, math.cos(math.radians(a)))
            base = hand + (0.0, 0.0, 0.012) + d * 0.012
            k.add(f"claw{side}", tube([base, base + d * 0.016], [0.0085, 0.006]), GREY, f"arm{side}")


def body(k):
    k.add("body", ell(C, R, deform=m_.bean), PURPLE, "body")
    k.add("top", ell(C + (0, 0.0, 0.07), (0.083, 0.072, 0.07)), PURPLE, "head")
    k.paint(hood(-1), GREY, on=["body", "top", "ear"])
    k.paint(hood(1), GREY, on=["body", "top", "ear"])
    ears(k)
    k.add("foot", ell((0.045, -0.034, 0.016), (0.027, 0.036, 0.015)), PURPLE, "leg{s}", mirror=True)
    arms(k)
    k.add("tail", outward(tube([(0.0, 0.07, 0.07), (0.03, 0.105, 0.06), (0.05, 0.12, 0.085)], [0.011, 0.01, 0.009],
                               seg=10)), GREY, "tail", fuse=False)


def face(k):
    for s in (1, -1):
        p, n = on_body(s * 0.066, 0.17)
        k.decal(p, unit(0.42 * s, -0.9, 0.05), (0.021, 0.019), CHEEK, eps=0.0016, rings=10, segs=40)
    p, n = on_body(0.0, 0.198)
    k.decal(p, n, (0.0035, 0.0028), INK, eps=0.0016, rings=5, segs=20)
    G, W = srgb(GUM), srgb(TEETH)
    def teeth(u, v):
        c = np.tile(W, (len(u), 1))
        c[np.abs(v + 0.02) < 0.14] = G                                    # between the two rows
        c[(np.abs(np.abs(u) - 0.36) < 0.085) & (np.abs(v) < 0.6)] = G      # two gaps between teeth
        return c
    MOUTH = [(-1.0, -0.62), (-0.82, 0.5), (-0.38, 0.9), (0.38, 0.9), (0.82, 0.5), (1.0, -0.62), (0.5, -0.82),
             (-0.5, -0.82)]
    p, n = on_body(0.0, 0.166)
    k.decal(p, unit(0, -1, -0.1), (0.035, 0.022), GUM, eps=0.0016, outline=polygon(MOUTH), rings=12, segs=60)
    k.decal(p, unit(0, -1, -0.1), (0.035 * 0.82, 0.022 * 0.7), teeth, eps=0.0026, outline=polygon(MOUTH), rings=16,
            segs=60)


EYE = [(-1.0, -0.05), (1.0, 0.78), (1.0, 0.1), (0.72, -0.55), (0.1, -0.95), (-0.6, -0.78), (-0.95, -0.4)]


def eye_open(u, v):
    c = np.tile(srgb(RED), (len(u), 1))
    top = -0.05 + 0.415 * (u + 1)                     # the outline's slanting top edge
    c[v > top - 0.36] = srgb(BROW)
    c[((u + 0.25) / 0.26) ** 2 + ((v + 0.3) / 0.3) ** 2 < 1] = srgb("#7A0E16")
    return c


def eyes(k, state):
    look = eye_look(state, eye_open, srgb(PURPLE), srgb(BROW), line=0.18)
    p, n = on_body(0.047, 0.208)
    k.decal(p, n, (0.024, 0.02), look, eps=0.0016, outline=polygon(EYE), rings=20, segs=56, mirror=True,
            mirror_outline=True)


def morpeko_hangry(src, dest):
    k = Kit(src, coat="fur")
    body(k)
    face(k)
    k.build(voxel=0.0034, band=0.004, wband=0.03)
    k.eye_states(lambda state: eyes(k, state))
    k.export(dest)


if __name__ == "__main__":
    morpeko_hangry(*args())
