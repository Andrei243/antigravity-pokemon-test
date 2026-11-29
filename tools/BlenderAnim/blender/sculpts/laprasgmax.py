# Gigantamax Lapras sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py),
# its face, flippers and colours copied from lapras.py (which builds as it is read):
#   blender --background --factory-startup --python sculpts/laprasgmax.py -- <the export's Lapras-Gmax.glb> <out.glb>
#
# From the two pictures: Lapras grown into a ship. The masses, largest first: the shell become a great hull on its
# back (0.62 of the height long, its top 0.6 up), grey-lilac, its upper half in ridged decks, its lower half a pale
# panel with dark six-sided portholes, a squat tower standing on its top (to 0.74) and a crest of dark points laid back
# along its ridge; a long thick neck rising from the front of the body nearly straight up (the head's top is the
# model's top), navy at the top shading to mauve and cream down its front; the low blue body under the hull, with
# four broad flippers spread flat, blue with cream under their trailing edges; a small navy head with rounded ears at
# its back, a maroon lower jaw and throat, and a stern half-lidded eye, pale yellow-green.
# Left out: the stave of ice lines and crystals that rings it (a drawn effect, no part of the creature).
# The red clouds circle the tower, on the body bone (the game's sculptor's).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, srgb, inside, unit, eye_look, polygon, outward, hull, loop, boxy,
                       max_clouds, MAX_RED, args)

src, out = args()
k = Kit(src, coat="scales")

BLUE, NAVY, CREAM, MAUVE, MAROON = "#3F78C2", "#3A3D78", "#F0E8CE", "#A07490", "#7A3C58"
SHELL, DECK, PANEL, PORT, POINT = "#8C88A6", "#625E7E", "#C9C9DA", "#34324A", "#4C4866"
WHITE, IRIS, PUPIL, INK = "#FAF8F2", "#D6DE78", "#1E1A22", "#1A1C34"
H = np.array([0.0, -0.33, 0.905])      # the head's centre (a little smaller against the whole than Lapras's)
HR = np.array([0.098, 0.122, 0.092])


def flat_bottom(V):
    V = V.copy()
    V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.75, V[:, 2])
    return V


# --- the body: low and broad under the hull ---------------------------------------------------------------------
k.add("body", ell((0, 0.08, 0.18), (0.29, 0.36, 0.16), deform=flat_bottom), BLUE, "body")
k.add("chest", ell((0, -0.15, 0.22), (0.2, 0.15, 0.15)), BLUE, "body")

# --- the neck: thick, rising nearly straight up from the front of the body -------------------------------------------
NECK = np.array([(0, -0.17, 0.27), (0, -0.245, 0.42), (0, -0.25, 0.58), (0, -0.258, 0.72), (0, -0.295, 0.84)])
NRAD = [0.135, 0.098, 0.082, 0.076, 0.073]
k.add("neck", tube(NECK, NRAD), NAVY, "neck")

# --- the head: small and rounded, round ears at its back -----------------------------------------------------------
k.add("head", ell(H, HR), NAVY, "head")
k.add("snout", ell((0, -0.43, 0.88), (0.067, 0.078, 0.058), rot=(-8, 0, 0)), NAVY, "head")
k.add("ear", ell((0.072, -0.262, 0.975), (0.036, 0.034, 0.04)), NAVY, "head", mirror=True)

# --- the hull ---------------------------------------------------------------------------------------------------------
SC = np.array([0.0, 0.16, 0.37])
SR = np.array([0.25, 0.34, 0.23])


def keel(V):
    """The hull: its lower half drawn in onto the body, its front a little fuller like a bow."""
    V = V.copy()
    V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.85, V[:, 2])
    V[:, 0] *= 1 + 0.06 * np.clip(-V[:, 1], 0, 1)
    return V


k.add("hull", ell(SC, SR, deform=keel), SHELL, "body", surface="shell")
# the tower on its top, a little forward of the middle
k.add("tower", ell((0, 0.1, 0.615), (0.072, 0.1, 0.115), deform=boxy(3)), DECK, "body", surface="shell")
# the deck below the panel's top edge is pale, with portholes; above it, darker bands
k.paint(lambda P: inside(P[:, 2] - 0.445, 0.004) * (P[:, 2] > 0.12) * (P[:, 1] > -0.2), PANEL, on=["hull"])
k.paint(lambda P: inside(0.53 - P[:, 2], 0.004) * inside(P[:, 2] - 0.565, 0.004), DECK, on=["hull"])


def ring_at(z, lift=0.006):
    """Points round the hull's upper half at a height (its unturned ellipsoid there)."""
    s = math.sqrt(max(1 - ((z - SC[2]) / SR[2]) ** 2, 0))
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    return [SC + np.array([SR[0] * s * math.sin(t) + lift * math.sin(t), -(SR[1] * s + lift) * math.cos(t), z - SC[2]])
            for t in a]


for i, z in enumerate((0.448, 0.49, 0.53)):
    k.add(f"deck{i}", loop(ring_at(z), 0.011 if i else 0.013), DECK, "body", fuse=False, surface="shell")

# the crest of points along the ridge, laid back; two small ones in front of the tower, four behind it
for i, (y, h) in enumerate(((-0.08, 0.05), (-0.0, 0.06), (0.22, 0.085), (0.31, 0.075), (0.39, 0.06), (0.45, 0.045))):
    zt = SC[2] + SR[2] * math.sqrt(max(1 - ((y - SC[1]) / SR[1]) ** 2, 0)) - 0.015
    base = np.array([0, y, zt])
    h *= 1.35
    tip = base + np.array([0, h * 0.55, h])
    w, d = 0.04, 0.055
    k.add(f"point{i}", hull([base + (w, -d * 0.4, 0), base + (-w, -d * 0.4, 0), base + (0, d, -0.005),
                             base + (0, -d, 0), tip]), POINT, "body", fuse=False, surface="shell")

# --- the cream: the throat, the lower neck and chest; the maroon jaw ---------------------------------------------
NC = []
for i in range(len(NECK) - 1):
    for t in np.linspace(0, 1, 20, endpoint=False):
        NC.append(NECK[i] * (1 - t) + NECK[i + 1] * t)
NC.append(NECK[-1])
NC = np.array(NC)
NT = np.gradient(NC, axis=0); NT /= np.linalg.norm(NT, axis=1, keepdims=True)


def throat_angle(P):
    j = ((P[:, None, :] - NC[None]) ** 2).sum(2).argmin(1)
    rad = P - NC[j]
    rad -= NT[j] * (rad * NT[j]).sum(1, keepdims=True)
    rad /= np.linalg.norm(rad, axis=1, keepdims=True) + 1e-9
    front = np.array([0, -1.0, 0])[None] - NT[j] * (NT[j] @ np.array([0, -1.0, 0]))[:, None]
    front /= np.linalg.norm(front, axis=1, keepdims=True)
    return np.arccos(np.clip((rad * front).sum(1), -1, 1))


# the neck's lower back shades into the body's blue
k.paint(lambda P: inside(P[:, 2] - 0.42, 0.07) * (P[:, 2] > 0.2), BLUE, on=["neck"])
# down its front: cream low, mauve above, maroon under the jaw, each eased into the next
FRONT = lambda P, w: inside(throat_angle(P) - w, 0.06) * (P[:, 1] < -0.12) * (P[:, 2] > 0.17)
NECKS = ["neck", "chest", "body", "head", "snout"]
k.paint(lambda P: FRONT(P, 0.95) * (P[:, 2] < 0.86), CREAM, on=NECKS)
k.paint(lambda P: FRONT(P, 0.7) * inside(0.5 - P[:, 2], 0.06) * (P[:, 2] < 0.86), MAUVE, on=NECKS)
k.paint(lambda P: FRONT(P, 0.62) * inside(0.7 - P[:, 2], 0.05) * (P[:, 2] < 0.86), MAROON, on=NECKS)
k.paint(lambda P: inside(P[:, 2] - (0.855 + 0.22 * (P[:, 1] + 0.45)), 0.003) * (P[:, 1] < -0.28) * (P[:, 2] > 0.76),
        MAROON)
k.paint(lambda P: inside(P[:, 2] - 0.07, 0.004) * (P[:, 2] < 0.2), CREAM)


# --- flippers (lapras.py's paddles), broader -----------------------------------------------------------------------
def paddle(o, ex, ey, L, w, th, sweep, droop, grow=1.0, thin=1.0, drop=0.0, back=0.0):
    """ex along the paddle (level), ey across toward its trailing side, up +z: a loose rounded paddle."""
    V, F = ell((0, 0, 0), (1, 1, 1), sub=4)
    t = np.clip((V[:, 0] + 1) / 2, 0, 1)
    wt = w * grow * (0.8 + 0.35 * np.sin(np.pi * np.minimum(t / 0.7, 1) * 0.5)) * np.sqrt(np.clip(1 - t ** 2.2, 0, 1))
    tt = th * thin * (1 - 0.65 * t) * np.sqrt(np.clip(1 - t ** 2.2, 0, 1)) + 0.002
    a = t * L
    b = V[:, 1] * wt + sweep * L * t ** 2 + back
    c = V[:, 2] * tt - droop * t ** 2 - drop
    P = np.array(o)[None] + a[:, None] * ex[None] + b[:, None] * ey[None] + c[:, None] * np.array([0, 0, 1.0])[None]
    return outward((P, F))


for name, root, d, L, w, bone in (("fore", (0.13, -0.13, 0.1), (0.82, -0.57, 0), 0.37, 0.13, "leg{s}"),
                                  ("hind", (0.13, 0.33, 0.09), (0.7, 0.72, 0), 0.31, 0.11, "hind{s}")):
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        ex = unit(*d) * m
        ey = np.cross((0, 0, 1.0), ex); ey /= np.linalg.norm(ey)
        if ey[1] < 0:
            ey = -ey
        o = np.array(root) * m
        k.add(f"{name}{side}", paddle(o, ex, ey, L, w, 0.02, 0.25, 0.07), BLUE, bone.format(s=side), fuse=False,
              surface="scales")
        k.add(f"{name}cream{side}", paddle(o, ex, ey, L * 0.99, w, 0.02, 0.25, 0.07, grow=1.08, thin=0.6,
                                           drop=0.009, back=0.005), CREAM, bone.format(s=side), fuse=False,
              surface="scales")
        k.add(f"{name}root{side}", blade([o - ex * 0.06 + np.array([0, 0, 0.02]), o + ex * 0.03, o + ex * 0.09],
                                         [0.065, 0.048, 0.028], (0, 0, 1), 0.5), BLUE, bone.format(s=side))

# --- portholes: six-sided, dark, along the pale panel on each side -------------------------------------------------
HEX = polygon([(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + math.pi / 6])
CPA, CPO = srgb(PANEL), srgb(PORT)


def porthole(u, v):
    c = np.tile(CPO, (len(u), 1))
    c[u * u + v * v < 0.3] = srgb("#8E8CA6")
    return c


for y in (-0.02, 0.16, 0.33):
    s = math.sqrt(max(1 - ((y - SC[1]) / SR[1]) ** 2, 0))
    p = np.array([SR[0] * s * 1.03 * math.cos(math.radians(8)), y, 0.375])
    n = unit(p[0] / SR[0] ** 2, (y - SC[1]) / SR[1] ** 2, 0.0)
    k.decal(p, n, (0.034, 0.034), porthole, eps=0.004, outline=HEX, rings=6, segs=36, mirror=True)

# --- the red clouds: three wisps circling the tower, in the open air, under the head's height ----------------------
for i, c in enumerate(max_clouds((0, 0.16, 0.775), 0.14, 0.045, n=3, arc=270, turn=35, sweep=70, rise=0.15)):
    k.add(f"cloud{i}", c, MAX_RED, "body", fuse=False, glow=MAX_RED)

k.build(voxel=0.0079, band=0.004)

# --- the eyes: stern, half lidded, pale yellow-green with a dark pupil, a dark line along the heavy lid ----------
CB, CW, CI, CP, CK = srgb(NAVY), srgb(WHITE), srgb(IRIS), srgb(PUPIL), srgb(INK)


def lid(u):
    return 0.18 - 0.16 * u


def eye(u, v):
    c = np.tile(CB, (len(u), 1))
    inn = (u * u + v * v < 0.92) & (v < lid(u))
    c[inn] = CW
    c[inn & (((u + 0.1) / 0.58) ** 2 + ((v + 0.05) / 0.7) ** 2 < 1)] = CI
    c[inn & (((u + 0.1) / 0.26) ** 2 + ((v + 0.1) / 0.36) ** 2 < 1)] = CP
    c[inn & (((u + 0.3) / 0.13) ** 2 + ((v - 0.02) / 0.13) ** 2 < 1)] = (1, 1, 1)
    c[(np.abs(v - lid(u)) < 0.14) & (u * u + v * v < 1.0)] = CK
    return c


de = unit(0.66, -0.68, 0.22)
E = H + np.array([0, -0.032, 0.0]) + de * 0.01


def eyes(state):
    k.decal(E, de, (0.042, 0.038), eye_look(state, eye, CB, CK, line=0.15), eps=0.005, rings=20, segs=56,
            mirror=True)


k.eye_states(eyes)
k.export(out)
