# Bergmaw (No. 2362, Ice, from Glalie at level 150) sculpted on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bergmaw.py -- <the export's Bergmaw.glb> <out.glb>
#
# The design (plan 03 · D14, Hoenn's batch: "Glalie's face of ice grown into a jagged iceberg on four stout legs,
# crags of ice heaped round its face and over its back, four horns, its dark rock showing beneath and its cyan eyes
# glaring from the black"), grown from glalie.py (its black rock face, its pale blue eyes with black pupils under a
# sloping brow, its grin of flat white teeth with grey lines between them, its faceted black horns): a heavy berg of
# pale ice cut into flat facets, low and broad, carried on four short legs of dark rock that end in feet cuffed in
# ice; at its front the old face of black rock, wider, its jaw broader and its grin wider, under a heavy brow crag of
# ice; jagged crags of ice heaped in a ridge round the face and over the back, flat-faced so they read as cut ice;
# the old two horns at the upper sides and a second, lower pair standing forward from the cheeks; the berg's
# underside and its legs dark rock. Its skeleton: body (0, 0, 0.298), four legs at x ±0.15, y ±0.1, z 0.178.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, unit, eye_look, args, facets, inside, on_ell, smoothstep

ICE, DEEP, DARK, ROCK, HORN, WHITE, LINE, BLUE = ("#C4DCF0", "#96BEE2", "#222C42", "#2C2E36", "#34363F", "#F6F6F2",
                                                  "#8E939C", "#4CB8EC")

BC = np.array([0.0, 0.035, 0.30])             # the berg's middle
BR = np.array([0.215, 0.235, 0.175])
FC = np.array([0.0, -0.17, 0.28])           # the face of black rock
FR = np.array([0.165, 0.11, 0.135])
JC = np.array([0.0, -0.175, 0.2])            # its jaw, broader
JR = np.array([0.18, 0.105, 0.075])


def crag(base, d, length, width, seed, sides=5):
    """A jagged crag of ice: a flat-faced spire from base along d, leaning, its sides uneven."""
    rs = np.random.RandomState(seed)
    d = unit(*d)
    a = np.cross(d, (0, 0, 1.0))
    if np.linalg.norm(a) < 1e-3:
        a = np.array([1.0, 0, 0])
    a /= np.linalg.norm(a); b = np.cross(d, a)
    pts = []
    for j in range(sides):
        t = 2 * math.pi * (j + rs.rand() * 0.4) / sides
        rr = width * (0.75 + 0.5 * rs.rand())
        pts.append(base - d * width * 0.6 + rr * (math.cos(t) * a + math.sin(t) * b))
    for j in range(3):
        t = 2 * math.pi * (j + 0.5) / 3
        pts.append(base + d * length * 0.55 + width * 0.45 * (math.cos(t) * a + math.sin(t) * b))
    pts.append(base + d * length + a * width * 0.15 * (rs.rand() - 0.5))
    return hull(np.array(pts))


def horn(root, tip, r, sides=6):
    d = unit(*(tip - root)); a = np.cross(d, (0, 0, 1.0)); a /= np.linalg.norm(a); b = np.cross(d, a)
    pts = []
    for ring, rr in ((0.0, r), (0.45, r * 0.7)):
        base = root + (tip - root) * ring
        for j in range(sides):
            t = 2 * math.pi * (j + ring * 2) / sides
            pts.append(base + rr * (math.cos(t) * a + 0.8 * math.sin(t) * b))
    pts.append(tip)
    return hull(np.array(pts))


def bergmaw(src, out):
    k = Kit(src, coat="shell")

    # --- the berg: pale ice cut into facets, the face of black rock and its broad jaw at its front -------------------
    k.add("berg", ell(BC, BR, deform=facets(20, 1.0, 2362, keep_front=0.6, depth=(0.72, 0.9))), ICE, "body")
    k.add("face", ell(FC, FR), ROCK, "body")
    k.add("jaw", ell(JC, JR), ROCK, "body")
    k.add("belly", ell(BC + np.array([0, 0.0, -0.08]), BR * np.array([0.92, 0.9, 0.6])), DARK, "body")

    # --- four short legs of dark rock, feet cuffed in ice -----------------------------------------------------------
    for (y, bone) in ((-0.1, "leg{s}"), (0.12, "hind{s}")):
        top = np.array([0.15, y, 0.2]); foot = np.array([0.17, y - 0.01, 0.045])
        k.add("haunch" + ("F" if y < 0 else "H"), ell(top, (0.1, 0.115, 0.11)), DARK, bone, mirror=True)
        k.add("leg" + ("F" if y < 0 else "H"), tube([top, foot], [0.085, 0.074]), DARK, bone, mirror=True)
        k.add("foot" + ("F" if y < 0 else "H"), ell(foot + np.array([0, -0.018, -0.012]), (0.075, 0.085, 0.045)), DEEP,
              bone, mirror=True)

    # dark beneath: the berg's underside rock below its waist
    def under(P):
        return inside(P[:, 2] - (0.2 + 0.04 * np.clip((P[:, 1] + 0.1) / 0.3, 0, 1)), 0.006)
    k.paint(under, DARK, on=["berg", "belly"])

    # --- crags of ice: a heavy brow over the face, a ridge round it, and a heap over the back ------------------------
    flat = []

    def add_crag(name, base, d, length, width, seed, color=ICE):
        V, F = crag(base, d, length, width, seed)
        k.add(name, (V, F), color, "body", fuse=False, surface="shell")

    # the brow: three crags leaning forward over the eyes
    for i, (x, l, w) in enumerate(((0.0, 0.1, 0.05), (0.085, 0.085, 0.045), (-0.085, 0.085, 0.045))):
        add_crag(f"brow{i}", np.array([x, -0.2, 0.385]), (x * 2.0, -0.85, 0.75), l, w, 10 + i)
    # the ridge round the face: crags standing outward from the berg's front rim
    for i, a in enumerate(np.linspace(-115, 115, 9)):
        if abs(a) < 20:
            continue
        ra = math.radians(a)
        d = unit(math.sin(ra), -0.55 * math.cos(ra) - 0.1, 0.55 * math.cos(ra * 0.6))
        p, n = on_ell(BC, BR, d)
        add_crag(f"rim{i}", p - n * 0.02, n * 0.7 + np.array([0, -0.15, 0.35]), 0.075 + 0.03 * (i % 2), 0.04, 30 + i,
                 DEEP if i % 3 == 0 else ICE)
    # the heap over the back: tall crags leaning back and out
    for i, (x, y, l) in enumerate(((0.0, 0.08, 0.17), (0.1, 0.0, 0.13), (-0.11, 0.03, 0.14), (0.06, 0.18, 0.12),
                                   (-0.07, 0.17, 0.12), (0.16, 0.14, 0.09), (-0.16, 0.12, 0.09))):
        p, n = on_ell(BC, BR, (x * 3, y * 3 + 0.2, 1.0))
        add_crag(f"back{i}", p - n * 0.025, n + np.array([0, 0.35, 0.2]), l, 0.05, 60 + i, DEEP if i in (3, 6) else ICE)

    # --- the four horns: the old pair at the upper sides, a lower pair standing forward from the cheeks --------------
    for s, side in ((1, "R"), (-1, "L")):
        root = np.array([0.15 * s, -0.08, 0.39])
        k.add("horn" + side, horn(root, root + np.array([0.11 * s, 0.03, 0.16]), 0.048), HORN, "body", fuse=False,
              surface="shell")
        root2 = np.array([0.16 * s, -0.175, 0.26])
        k.add("tusk" + side, horn(root2, root2 + np.array([0.06 * s, -0.1, 0.06]), 0.038), HORN, "body", fuse=False,
              surface="shell")

    # --- the grin: a wide band of flat white teeth with grey lines between them, the mouth dark under it -------------
    DK, W, L = srgb(ROCK), srgb(WHITE), srgb(LINE)

    def grin(u, v):
        c = np.tile(DK, (len(u), 1))
        top = 0.55 - 0.35 * u * u
        teeth = (v < top) & (v > top - 0.75)
        c[teeth] = W
        g = np.abs(((u + 1) * 4.5) % 1 - 0.5) < 0.07
        c[teeth & g] = L
        return c

    p, n = on_ell(JC, JR, (0, -1, 0.25))
    k.decal(p, n, (0.13, 0.05), grin, outline=lambda t: 1.0 / (1 + 0.15 * abs(math.sin(t))), eps=0.003, rings=20,
            segs=72)

    k.build(voxel=0.0055, smooth=5, band=0.004)

    # --- the eyes: Glalie's, pale blue with a black pupil in the black, the brow cutting their top toward the middle --
    BL, PUP, PALE = srgb(BLUE), srgb("#141820"), srgb("#BCE6F8")

    def eye(u, v):
        c = np.tile(DK, (len(u), 1))
        blue = ((u / 0.85) ** 2 + ((v + 0.05) / 0.72) ** 2 < 1) & (v < 0.18 + 0.45 * u)
        c[blue] = BL
        c[blue & (((u + 0.12) / 0.28) ** 2 + ((v + 0.1) / 0.38) ** 2 < 1)] = PUP
        c[blue & (((u - 0.3) / 0.14) ** 2 + ((v - 0.0) / 0.15) ** 2 < 1)] = (1, 1, 1)
        return c

    def eyes(state):
        for s in (1, -1):
            inner = eye_look(state, eye, DK, PALE, line=0.18)
            f = inner if s > 0 else (lambda u, v, g=inner: g(-u, v))
            p, n = on_ell(FC, FR, (0.42 * s, -1, 0.12))
            k.decal(p, n, (0.05, 0.043), f, eps=0.005, rings=20, segs=56)

    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    bergmaw(*args())
