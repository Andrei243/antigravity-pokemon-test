# Ursaluna's Bloodmoon form sculpted on the skeleton and clips of the game's own export of it (sculptkit.py), grown
# from ursaluna.py (sibling("ursaluna")): its trunk and mound (trunk, in the form's colours), its planks (plank), its
# head's frame, eye places and way of laying the eyes; Teddiursa's paws, claws and ears (sibling("teddiursa")).
#   blender --background --factory-startup --python sculpts/ursalunabloodmoon.py -- <Ursaluna-Bloodmoon.glb> <out.glb>
#
# What the two pictures change from Ursaluna, largest first: (1) the peat: paler grey, heavier, over the shoulders
# and the back of the head as a hood, blotched with brown, its crown of planks only a short row along the ridge and a
# fringe of brown tabs hanging at its lower edge; (2) the body a lighter, warmer brown, the legs brown with grey only
# at the elbows and over the paws, white claws; (3) the head: the face grey under the peat, pale grey tufts of a mane
# flaring back round the cheeks and under the jaw; the crown grey under the hood, brown only round the moon and at the small round ears; a great red moon,
# filled, pink in a darker red rim, on the +X side of the brow; heavy grey brows; (4) the eyes: on +X one open green
# eye under a heavy lid, on -X the eye shut under a black scar running across it; (5) a grey muzzle with a dark nose,
# the mouth a little open, a tan jaw and two small fangs. The pictures stand it half up on its hind legs; the
# skeleton is Ursaluna's, on all fours, and decides the pose.
# Reference ratios (3D picture): the moon 0.42 of the face's width, the peat 0.55 of the whole's height over the
# back, the mane's reach 1.3 of the head's width.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, polygon, srgb, inside, unit, boxy, tri, on_ell, eye_look, args, sibling

u = sibling("ursaluna")
t = sibling("teddiursa")
sk = sibling("skiddo")

BROWN, PEAT, GREY, FACE, PLANK = "#9E6446", "#A6A4A3", "#9A9897", "#ABA9A8", "#8A5236"
MANE, BROWS, MUZZLE, JAW, NOSE = "#C2C0BE", "#7C7A79", "#B9B7B5", "#E4BC84", "#2E2828"
MOON, MOON_RIM, MOUTH, SCAR = "#F27088", "#C33650", "#6E2A34", "#1C1818"
H, HR, M, MR = u.H, u.HR, u.M, u.MR


def body(k):
    u.BROWN, u.PEAT, u.GREY, u.PLANK = BROWN, PEAT, GREY, PLANK
    u.trunk(k)
    # the peat heavier over the shoulders and the back of the head, a hood
    k.add("peatfront", ell((0, -0.2, 0.37), (0.235, 0.14, 0.13), deform=None), PEAT, "body")
    # brown blotches over the peat
    # (each two overlapping rounds, so their outlines are ragged; most toward the front and the top, as the pictures)
    spots = [(0.5, -0.5, 0.7, 0.06), (0.32, -0.62, 0.72, 0.048), (-0.4, -0.1, 0.9, 0.055), (-0.22, 0.06, 0.95, 0.042),
             (0.55, 0.5, 0.6, 0.05), (0.68, 0.33, 0.55, 0.038), (-0.75, 0.45, 0.4, 0.046), (-0.6, -0.55, 0.5, 0.04)]
    cs = [(on_ell(M, MR, d)[0], r) for *d, r in spots]
    def blotch(P):
        m = np.zeros(len(P))
        for c, r in cs:
            m = np.maximum(m, inside(np.linalg.norm(P - c, axis=1) - r, 0.004))
        return m
    k.paint(blotch, BROWN, on=["mound", "moundfront", "peatfront"])


def fringe(k):
    """A short row of planks standing on the peat's ridge, and the brown tabs hanging at its lower edge."""
    for i, y in enumerate(np.linspace(-0.13, 0.26, 7)):
        s = 1 if i % 2 == 0 else -1
        top = on_ell(M, MR, (0.18 * s, y / MR[1], 0.95))[0]
        u.plank(k, f"ridge{i}", top - (0, 0, 0.035), (0.35 * s, 0.1, 1), (s, 0, 0.3), 0.1 + 0.02 * (i % 3 == 1),
                0.03, 0.024, "body", short=0.02 * (i % 2))
    for i in range(22):
        a = math.radians(-160 + 320 * i / 21)
        o = np.array([math.sin(a), -math.cos(a), 0.0])
        if abs(o[0]) < 0.3 and o[1] < 0:                   # the front is the head's
            continue
        root = np.array([0, 0.03, 0.29]) + o * np.array([0.235, 0.33, 0]) + (0, 0, 0.006 * (i % 2))
        u.plank(k, f"tab{i}", root, o * 0.5 + np.array([0, 0, -0.87]), o, 0.095 + 0.02 * (i % 2), 0.032, 0.022,
                "body", short=0.012 * (i % 3 == 0))


def head(k):
    def shape(V):
        V = boxy(2.4)(V)
        V[:, 0] *= 1 + 0.05 * np.clip(-V[:, 2], 0, 1)
        return V
    HEAD = ell(H, HR, deform=shape)
    k.add("head", HEAD, FACE, "head")
    k.add("neck", ell((0, -0.24, 0.29), (0.15, 0.12, 0.13)), FACE, "head")
    # the crown is under the peat's hood, grey; brown only round the moon on the +X side of the brow and at the ears
    MC = t.hit(HEAD, (0.045, -1, H[2] + 0.075), (0, 1, 0))
    k.paint(lambda P: inside(np.linalg.norm(P - MC, axis=1) - 0.085, 0.004), BROWN, on=["head"])
    k.add("muzzle", ell(H + (0, -0.115, -0.045), (0.078, 0.07, 0.052)), MUZZLE, "head")
    k.add("jaw", ell(H + (0, -0.085, -0.12), (0.066, 0.068, 0.034)), JAW, "head")
    k.add("mouth", ell(H + (0, -0.13, -0.09), (0.05, 0.03, 0.024)), MOUTH, "head")
    k.decal(t.hit(ell(H + (0, -0.115, -0.045), (0.078, 0.07, 0.052)), (0, -1, H[2] - 0.022), (0, 1, 0)),
            unit(0, -1, 0.6), (0.03, 0.019), NOSE, eps=0.004, rings=10, segs=48)
    t.round_ear(k, (0.105, -0.3, 0.41), (0.042, 0.026, 0.04), (0.3, -1, 0.2), "ear{s}", BROWN, u.LINING, (0.022, 0.024))
    # the red moon, filled, on the +X side of the brow
    pink, rim = srgb(MOON), srgb(MOON_RIM)
    def moon(uu, vv):
        c = np.tile(pink, (len(uu), 1))
        c[uu * uu + vv * vv > 0.62] = rim
        return c
    k.decal(MC, unit(0.3, -1, 0.45), (0.06, 0.06), moon, eps=0.0055, rings=16, segs=64)
    # heavy grey brows over the eyes, sloping down to the nose
    for s in (1, -1):
        b0 = H + np.array([0.022 * s, -0.128, 0.032])
        p = [b0, b0 + (0.035 * s, 0.006, 0.01), b0 + (0.07 * s, 0.03, 0.016)]
        k.add(f"brow{'R' if s > 0 else 'L'}", tube(p, [0.017, 0.019, 0.014]), BROWS, "head", fuse=False, surface="fur")
    # two small fangs from the upper lip
    for s in (1, -1):
        t.claw(k, f"fang{'R' if s > 0 else 'L'}", H + (0.03 * s, -0.17, -0.078), (0.1 * s, -0.25, -1), 0.024, 0.01,
               "head", u.WHITE)
    # the mane: pale grey tufts flaring back round the cheeks and under the jaw
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        for i, (o, d, L) in enumerate([((0.13, -0.3, 0.34), (0.85, 0.8, 0.35), 0.12),
                                      ((0.145, -0.31, 0.27), (0.9, 0.75, -0.05), 0.13),
                                      ((0.13, -0.33, 0.2), (0.8, 0.6, -0.5), 0.11),
                                      ((0.06, -0.39, 0.175), (0.4, 0.1, -0.9), 0.09)]):
            sk.spike(k, f"mane{'R' if s > 0 else 'L'}{i}", np.array(o) * m, np.array(d) * m, L, 0.06, 0.028, "head",
                     MANE, mid=0.3, belly=0.8)
    # the scar across the -X eye, in every state: a stroke from above the brow down over the cheek, and a short cross
    E = t.hit(HEAD, (0.062, -1, H[2] + 0.012), (0, 1, 0))
    EL = E * np.array([-1, 1, 1])
    de = unit(-0.42, -0.9, 0.05)
    k.decal(EL + np.array([0, -0.004, 0.0]), de, (0.016, 0.052), SCAR, eps=0.0055, rings=10, segs=48,
            outline=polygon([(-0.55, 1), (0.1, 1), (0.6, -0.95), (-0.05, -1)]))
    return HEAD, E


def legs(k):
    for s, bone in ((1, "legR"), (-1, "legL")):
        m = np.array([s, 1, 1.0])
        k.add("shoulder" + bone[-1], ell(np.array((0.17, -0.2, 0.26)) * m, (0.1, 0.12, 0.13)), BROWN, bone)
        k.add("fore" + bone[-1], tube([np.array(p) * m for p in [(0.19, -0.24, 0.2), (0.215, -0.31, 0.11),
                                                                 (0.225, -0.36, 0.06)]], [0.085, 0.078, 0.072]),
              BROWN, bone)
        t.paw(k, "paw" + bone[-1], np.array((0.23, -0.4, 0.045)) * m, (0.075, 0.08, 0.045), (0.12 * s, -1, -0.25),
              bone, GREY, claws=5, length=0.095, width=0.017, spread=0.36, claw_color=u.CLAW)
    for s, bone in ((1, "hindR"), (-1, "hindL")):
        m = np.array([s, 1, 1.0])
        k.add("haunch" + bone[-1], ell(np.array((0.165, 0.2, 0.22)) * m, (0.105, 0.135, 0.14)), BROWN, bone)
        k.add("shin" + bone[-1], tube([np.array(p) * m for p in [(0.18, 0.2, 0.13), (0.19, 0.19, 0.06)]],
                                      [0.075, 0.07]), BROWN, bone)
        t.paw(k, "foot" + bone[-1], np.array((0.19, 0.15, 0.035)) * m, (0.068, 0.085, 0.035), (0.1 * s, -1, -0.2),
              bone, GREY, claws=4, length=0.06, width=0.015, spread=0.4, claw_color=u.CLAW)
    # grey over the paws (a ragged line round each leg) and a grey patch on each elbow's outer side
    def leg_grey(P):
        out = np.zeros(len(P))
        for (x, y), z0 in (((0.225, -0.35), 0.085), ((0.19, 0.18), 0.075)):
            d = np.hypot(np.abs(P[:, 0]) - x, P[:, 1] - y)
            ang = np.arctan2(P[:, 1] - y, np.abs(P[:, 0]) - x)
            edge = z0 + 0.014 * tri(ang * 7 / (2 * math.pi))
            out = np.maximum(out, inside(P[:, 2] - edge, 0.003) * inside(d - 0.13, 0.01))
        q = np.stack([np.abs(P[:, 0]) - 0.235, P[:, 1] + 0.25, P[:, 2] - 0.19], axis=1)    # the elbow's outer side
        out = np.maximum(out, inside(np.linalg.norm(q, axis=1) - 0.05, 0.004))
        return out
    k.paint(leg_grey, GREY, on=["fore", "shin", "paw", "foot", "shoulder"])


# --- the eyes: on +X one open green eye under a heavy grey lid; on -X the eye shut under its scar ---------------------
CF, CK = srgb(FACE), srgb(u.INK)


def eyes(k, E):
    de = unit(0.42, -0.9, 0.05)
    def fierce(uu, vv):
        c = u.open_eye(uu, vv)
        c[vv > -0.05 + 0.4 * uu] = CK
        c[vv > 0.12 + 0.4 * uu] = CF
        return c
    def lay(state):
        look = fierce if state == "Fierce" else eye_look(state, u.open_eye, CF, CK, line=0.18)
        shut = eye_look("Shut" if state in ("Open", "Fierce", "Shut") else state, u.open_eye, CF, CK, line=0.22)
        for s, f in ((1, look), (-1, shut)):
            shape = polygon([(a * s, b) for a, b in u.OUT])
            col = f if s > 0 else (lambda uu, vv, f=f: f(-uu, vv))
            k.decal(E * np.array([s, 1, 1]), de * np.array([s, 1, 1]), (0.029, 0.024), col, eps=0.004,
                    outline=shape, rings=20, segs=56)
    return lay


def bloodmoon(src, out):
    k = Kit(src, coat="fur")
    body(k)
    fringe(k)
    HEAD, E = head(k)
    legs(k)
    k.build(voxel=0.007, band=0.005)
    k.eye_states(eyes(k, E))
    k.export(out)


if __name__ == "__main__":
    bloodmoon(*args())
