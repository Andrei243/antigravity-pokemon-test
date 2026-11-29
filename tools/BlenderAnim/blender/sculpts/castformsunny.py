# Castform's three weathers sculpted on the skeletons and clips of the game's own exports of them (sculptkit.py):
#   blender --background --factory-startup --python sculpts/castformsunny.py -- <the export's Castform-Sunny.glb> <out.glb>
# castformrainy.py and castformsnowy.py call castform_weather() below with their own weather.
#
# Each weather is another body round the same face, so the face is castform.py's (the head ball's size, the white
# lobes of the mask round the eyes with the wedge between them coming down to a lip, the big black eyes with a white
# glint and their five states), laid at each form's own head joint and in the form's colours; the rest is the form's
# own, from its two pictures:
#   Sunny: a red face, the round middle of a sun, framed by a thin orange rim and a ring of seven big orange balls
#     round its top and sides; pale yellow lobes; an open mouth; a small white cloud under it with a pointed wisp
#     trailing back to +X.
#   Rainy: a dark blue face inside a light blue raindrop that rounds under it and rises to a point high above, the
#     drop's rim showing round the face; pale blue lobes; an open mouth; a squat grey cloud of upright lobes under it.
#   Snowy: a purple face in a hood of mint cloud (puffs behind its top and at its sides, two big puffs in front below
#     it with a curl on each, and a point of cloud hanging below); pale lavender lobes; a small round open mouth; a
#     spiral ring of ice lying over its head, tipped toward the front camera.
# Copied from castform.py (which is not edited): its head's radii, the eyes' and the mask's places (as offsets from
# the head's middle), the mask's lobes, the lip and the open eye.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, srgb, inside, unit, eye_look, polygon, on_ell, scroll, axes, args,
                       sibling)

# castform.py's face, as offsets from the head's middle, which stood 0.065 under its head joint (0.337)
HR = np.array([0.112, 0.106, 0.104])
EYE_ARC, EYE_DZ, EYE_HALF = 0.052, -0.002, (0.027, 0.029)
MASK_ARC, MASK_HALF = 0.072, (0.074, 0.052)
LIP_DZ = -0.04
VOXEL = 0.0045
INK, EYE, GLINT = "#2A2A34", "#16161C", "#F8F8FB"
MOUTH, TONGUE = "#6E1A26", "#E9808E"

# weather: (head joint, face, mask lobes, lip, the form's own mass, cloud)
WEATHERS = {
    "sunny": (0.335, "#E04A2A", "#F6E68E", "#C23422", "#F5A549", "#F1F2F6"),
    "rainy": (0.342, "#2C7DD3", "#C3E7F6", "#2466B8", "#5DB8EE", "#B4B4BC"),
    "snowy": (0.332, "#8472C8", "#CCC4EE", "#6E5AB4", "#AEDDD2", "#AEDDD2"),
}
CURL, ICE = "#86BCAE", "#B6E6DE"


def frame(weather):
    joint = WEATHERS[weather][0]
    return np.array([0.0, 0.0, joint - 0.065])


def head_dir(H, arc, z):
    """The direction from the head's middle to the point an arc's length round the front at height z."""
    th = arc / HR[0]
    return unit(math.sin(th), -math.cos(th), (z - H[2]) / HR[2] * 1.05)


def lobes(H, P):
    """castform.py's white lobes round the eyes, in coordinates round the head's upright axis (arc, height)."""
    eye_z = H[2] + EYE_DZ
    th = np.arctan2(P[:, 0], -P[:, 1])
    a = np.abs(th) * HR[0]
    z = P[:, 2]
    lobe = (np.abs(a - MASK_ARC) / MASK_HALF[0]) ** 2.4 + (np.abs(z - eye_z - 0.006 - 0.12 * (a - MASK_ARC)) / MASK_HALF[1]) ** 2.4
    front = (P[:, 1] < 0.02) & (z > H[2] - 0.072) & (z < H[2] + 0.068)
    return inside(lobe - 1, 0.03) * front


def disc(H, P, r, before):
    """The face's round front: within r of the head's middle across, in front of y = before."""
    d = np.sqrt(P[:, 0] ** 2 + (P[:, 2] - H[2]) ** 2)
    return inside(d - r, 0.003) * inside(P[:, 1] - before, 0.003)


def lip(k, H, colour):
    outline = [(-1, 0.15), (-0.8, 0.55), (-0.35, 0.68), (0, 0.55), (0.35, 0.68), (0.8, 0.55), (1, 0.15),
               (0.85, -0.35), (0.5, -0.62), (0.18, -0.5), (0, -0.28), (-0.18, -0.5), (-0.5, -0.62), (-0.85, -0.35)]
    d = head_dir(H, 0.0, H[2] + LIP_DZ)
    k.decal(on_ell(H, HR, d)[0], d, (0.034, 0.02), colour, eps=0.0045, outline=polygon(outline), rings=12, segs=96)


def mouth(k, H, wide):
    """An open mouth under the lip: a wide D (Sunny, Rainy) or a small round O (Snowy), dark with a pink tongue."""
    CM, CT = srgb(MOUTH), srgb(TONGUE)
    def col(u, v):
        c = np.tile(CM, (len(u), 1))
        c[(u / 0.72) ** 2 + ((v + 0.62) / 0.5) ** 2 < 1] = CT
        return c
    if wide:
        d = head_dir(H, 0.0, H[2] - 0.07)
        D = [(-1, 0.55), (-0.5, 0.62), (0, 0.6), (0.5, 0.62), (1, 0.55), (0.92, 0.0), (0.66, -0.58), (0, -0.95),
             (-0.66, -0.58), (-0.92, 0.0)]
        k.decal(on_ell(H, HR, d)[0], d, (0.026, 0.02), col, eps=0.003, outline=polygon(D), rings=10, segs=60)
    else:
        d = head_dir(H, 0.0, H[2] - 0.072)
        k.decal(on_ell(H, HR, d)[0], d, (0.015, 0.016), col, eps=0.003, rings=8, segs=40)


def eye_open(u, v):
    c = np.tile(srgb(EYE), (len(u), 1))
    c[((u + 0.22) / 0.32) ** 2 + ((v - 0.3) / 0.34) ** 2 < 1] = srgb(GLINT)
    return c


# --- each weather's own mass ---------------------------------------------------------------------------------------

def sunny(k, H, face, mass, cloud):
    # the face's ball and, behind it, a rim a little wider, both orange; the round front is painted red after
    k.add("face", ell(H, HR), mass, "head", surface="skin")
    k.add("rim", ell(H + np.array([0, 0.03, 0]), (0.134, 0.07, 0.134)), mass, "head", surface="skin")
    # the ring of balls round the top and sides, in the face's plane and a little behind it, uneven as drawn: the
    # top one largest, none below where the cloud is
    for i, (a, r) in enumerate([(-38, 0.046), (2, 0.05), (44, 0.052), (90, 0.06), (136, 0.052), (178, 0.05),
                                (218, 0.046)]):
        t = math.radians(a)
        c = H + np.array([0.156 * math.cos(t), 0.028, 0.156 * math.sin(t)])
        k.add(f"ball{i}", ell(c, (r, r * 0.96, r)), mass, "head", surface="skin")
    # the cloud under it: two puffs in front, one behind, a short waist, and one long pointed wisp back to +X
    # (as wide as the face, as drawn)
    lo = H[2] - 0.21
    k.add("waist", ell((0, 0.01, lo + 0.08), (0.07, 0.06, 0.045)), cloud, "body")
    k.add("puff", ell((0.056, -0.022, lo + 0.052), (0.062, 0.058, 0.052)), cloud, "tail", mirror=True)
    k.add("puffback", ell((0.0, 0.04, lo + 0.056), (0.064, 0.056, 0.054)), cloud, "tail")
    k.add("wisp", blade([(0.07, 0.04, lo + 0.06), (0.13, 0.08, lo + 0.045), (0.2, 0.115, lo + 0.03)],
                        [0.042, 0.026, 0.01], (0, 0, 1), 0.6), cloud, "tail")
    k.paint(lambda P: disc(H, P, 0.11, H[1] - 0.02), face)


def rainy(k, H, face, mass, cloud):
    # the drop: round under and about the face, rising to a point high above it, a little back and to +X
    k.add("drop", ell(H + np.array([0, 0.012, 0.004]), (0.126, 0.118, 0.13)), mass, "head", surface="skin")
    k.add("spire", tube([H + np.array([0, 0.014, 0.06]), H + np.array([0, 0.02, 0.13]),
                         H + np.array([0.004, 0.026, 0.19]), H + np.array([0.01, 0.032, 0.236]),
                         H + np.array([0.014, 0.036, 0.26])], [0.112, 0.082, 0.048, 0.02, 0.009]), mass, "head",
          surface="skin")
    # the face, a little forward of the drop's front so that the drop's rim shows round it
    k.add("face", ell(H + np.array([0, -0.01, 0]), (0.106, 0.102, 0.104)), mass, "head", surface="skin")
    # the cloud under it: a squat grey dome of upright lobes
    lo = H[2] - 0.225
    k.add("cloud", ell((0, 0.008, lo + 0.06), (0.098, 0.09, 0.06)), cloud, "tail")
    for i in range(7):
        t = math.radians(-90 + 360 * i / 7)
        c = np.array([0.074 * math.cos(t), 0.008 + 0.068 * math.sin(t), lo + 0.052])
        k.add(f"lobe{i}", ell(c, (0.042, 0.042, 0.056), rot=(0, 0, math.degrees(t))), cloud, "tail")
    k.add("cloudtop", ell((0, 0.01, lo + 0.098), (0.07, 0.066, 0.04)), cloud, "body")
    k.paint(lambda P: disc(H, P, 0.101, H[1] - 0.03), face)


def snowy(k, H, face, mass, cloud):
    k.add("face", ell(H, HR * 0.97), face, "head")
    # the hood of cloud: a mass behind the face and puffs round its top and sides, all mint
    k.add("hood", ell(H + np.array([0, 0.05, 0.004]), (0.13, 0.07, 0.136)), cloud, "head")
    for i, (a, rr, y, r) in enumerate([(40, 0.112, 0.03, 0.054), (140, 0.112, 0.03, 0.054), (-12, 0.12, 0.005, 0.06),
                                       (192, 0.12, 0.005, 0.06), (90, 0.1, 0.05, 0.058)]):
        t = math.radians(a)
        k.add(f"puff{i}", ell(H + np.array([rr * math.cos(t), y, rr * math.sin(t)]), (r, r, r)), cloud, "head")
    # the two big puffs in front below the face, and one behind them
    P2 = (H + np.array([0.072, -0.066, -0.104]), np.array([0.056, 0.05, 0.05]))
    k.add("fist", ell(*P2), cloud, "head", mirror=True)
    k.add("under", ell(H + np.array([0, 0.02, -0.12]), (0.064, 0.056, 0.05)), cloud, "tail")
    # the point of cloud hanging below the face
    k.add("point", tube([H + np.array([0, -0.006, -0.135]), H + np.array([0, -0.012, -0.18]),
                         H + np.array([0.002, -0.016, -0.214])], [0.04, 0.022, 0.008]), cloud, "tail")
    # a curl on each front puff, a hair proud of it
    for s in (1, -1):
        c, n = on_ell(P2[0] * np.array([s, 1, 1]), P2[1], (0.35 * s, -1, 0.15), lift=0.003)
        k.add(f"curl{'R' if s > 0 else 'L'}", scroll(c, n, (0, 0, 1), 0.004, 0.031, 1.05, 0.0072, hand=s), CURL,
              "head", fuse=False)
    # the spiral ring of ice: a little over a turn, nearly level over the crown and tipped toward the front camera,
    # its tube thinning toward its inner end, which rides over the outer
    nrm = unit(0.12, -0.32, 1)
    u, v = axes(nrm)[:2]
    c0 = H + np.array([0, 0.03, 0.138])
    t = np.linspace(0, 1, 40)
    th = math.radians(-30) + 2 * math.pi * 1.12 * t
    R = 0.182 - 0.022 * t
    pts = [c0 + R[i] * (math.cos(th[i]) * u + math.sin(th[i]) * v) + nrm * (0.026 * t[i]) for i in range(len(t))]
    k.add("halo", tube(pts, list(0.022 - 0.01 * t), per=2), ICE, "head", fuse=False, surface="shell")
    k.paint(lambda P: inside(np.sqrt(P[:, 0] ** 2 + (P[:, 2] - H[2]) ** 2) - 0.1, 0.003)
            * inside(P[:, 1] - (H[1] - 0.02), 0.003), face)


def castform_weather(src, out, weather):
    joint, face, lobe, lipc, mass, cloud = WEATHERS[weather]
    H = frame(weather)
    k = Kit(src, coat="fur")
    {"sunny": sunny, "rainy": rainy, "snowy": snowy}[weather](k, H, face, mass, cloud)
    # the lobes stop short of the face's round edge, so a margin of the face's colour frames them, as drawn
    r = {"sunny": 0.094, "rainy": 0.09, "snowy": 0.09}[weather]
    k.paint(lambda P: lobes(H, P) * disc(H, P, r, H[1] + 0.02), lobe)
    lip(k, H, lipc)
    mouth(k, H, weather != "snowy")
    k.build(voxel=VOXEL, smooth=3, band=0.006)

    def eyes(state):
        for side in (1, -1):
            d = head_dir(H, EYE_ARC * side, H[2] + EYE_DZ)
            look = eye_look(state, eye_open, srgb(lobe), srgb(INK), line=0.16)
            col = look if side == 1 else (lambda u, v, f=look: f(-u, v))
            k.decal(on_ell(H, HR, d)[0], d, EYE_HALF, col, eps=0.0035, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(out)


# sibling("castform") is this face's source; it is copied, not run
if __name__ == "__main__":
    castform_weather(*args(), "sunny")
