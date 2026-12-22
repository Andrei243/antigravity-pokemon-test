# Molemount (No. 2051 of our own, grown from Dugtrio) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/molemount.py -- <the export's Molemount.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2051-Molemount.jpg): Dugtrio's hill come up with it: a great cone of
# broken brown earth, its foot flared and ragged, grey boulders set in its slopes, and five moles standing out of it, the
# tallest on the summit and four on the shoulders, each looking its own way. They are Diglett's pegs (diglett.py) gone
# dark and grown a mole's face: a short pale muzzle with a pink ball of a nose, a small dark eye with a glint cut by a
# heavy brow, a sour line of a mouth, and clods of earth on the crown.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, facets, srgb, inside, unit, eye_look, polygon, outward, spread, sibling, args

d = sibling("diglett")

FUR, MUZZLE, NOSE, SHINE, BROW = "#5E4E43", "#AC806B", "#E58F8B", "#F6BDB4", "#8C7562"
EARTH, PALE, DARK = "#8C6A45", "#9E7C54", "#6B4E33"
ROCK, ROCK2, ROCK3 = "#8F8E8E", "#A3A19E", "#7B7A7C"
INK = "#1B1210"

RX, RY = 0.435, 0.392                          # the mound's foot, half its width and length
PR = [0.0, 0.25, 0.42, 0.58, 0.72, 0.85, 0.93, 1.0]      # its slope: how high at each share of the way out
PH = [0.49, 0.465, 0.4, 0.325, 0.215, 0.105, 0.05, 0.012]
# where each mole stands, half its width, its crown's height, its bone, and which way it looks (degrees toward +X)
MOLES = dict(M=((0.0, 0.03), 0.112, 0.735, "body", 9), A=((-0.112, -0.155), 0.092, 0.505, "head0", 4), B=((0.138, -0.142), 0.092, 0.516, "head1", 40),
             C=((-0.228, 0.055), 0.088, 0.565, "head2", -34), D=((0.22, 0.055), 0.088, 0.55, "head3", 74))


def ragged(a):
    """The foot's outline, a share of its radius at the angle a: lobes, with a hollow on the board's diagonal."""
    return 1 + 0.035 * np.sin(5 * a + 0.4) + 0.025 * np.sin(9 * a + 1.7) - 0.035 * np.cos(2 * (a - math.radians(31.5)))


def slope(x, y):
    """The mound's height over (x, y), without its lumps."""
    a = np.arctan2(y / RY, x / RX)
    h = np.interp(np.hypot(x / RX, y / RY) / ragged(a), PR, PH, right=0.0)
    for (mx, my), R, _, _, _ in MOLES.values():                  # the earth heaped up round each mole
        h = h + 0.05 * np.exp(-np.clip(np.hypot(x - mx, y - my) - R, 0, 1) ** 2 / 0.045 ** 2) * np.clip(h / 0.1, 0, 1)
    return h


def mound(V):
    V = V.copy()
    a = np.arctan2(V[:, 1], V[:, 0])
    t = np.clip(np.arccos(np.clip(V[:, 2], -1, 1)) / (math.pi / 2), 0, 2)      # 0 at the top, 1 at the foot, 2 beneath
    r = np.where(t <= 1, t, 2 - t)
    q = ragged(a)
    up = np.where(t <= 1, slope(np.cos(a) * r * q * RX, np.sin(a) * r * q * RY), 0.0)
    lump = (np.sin(7 * a + 9 * r) * np.sin(13 * r + 2.0) * 0.55 + np.sin(17 * a - 6 * r + 1.0) * np.sin(21 * r) * 0.45)
    up = up + np.where(t <= 1, 0.014 * lump * np.clip((1 - r) * 5, 0, 1) * np.clip(r * 4, 0, 1), 0)
    r = r * ragged(a)
    return np.stack([np.cos(a) * r * RX, np.sin(a) * r * RY, up], 1)


def mole(k, tag, at, R, top, bone, yaw, seed, tilt=0.0):
    """One mole: its peg from inside the mound at (x, y), half its width R, its crown at top, looking yaw degrees toward
    +X; gives back where its eyes and brows go."""
    zc = top - R
    foot = float(slope(np.array([at[0]]), np.array([at[1]]))[0])
    C = np.array([at[0], at[1], zc])
    def put(p):
        return C + d.turn(np.array(p, float) * R, yaw)
    k.add(f"peg{tag}", ell(C, (R, R * 0.96, R), rot=(0, 0, yaw), deform=d.peg((zc - foot + 0.05) / R)), FUR, bone)
    # the muzzle: a short cone out of the face, pale under a pink ball of a nose
    k.add(f"muzzle{tag}", tube([put((0, -0.6, -0.12)), put((0, -1.0, -0.14)), put((0, -1.36, -0.1))], np.array([0.5, 0.42, 0.27]) * R),
          MUZZLE, bone)
    k.add(f"nose{tag}", ell(put((0, -1.56, -0.03)), np.array([0.27, 0.2, 0.2]) * R, rot=(0, 0, yaw)), NOSE, bone, fuse=False, surface="skin")
    k.add(f"shine{tag}", ell(put((0.06, -1.68, 0.08)), np.array([0.1, 0.06, 0.055]) * R, rot=(0, 0, yaw), sub=2), SHINE, bone, fuse=False, surface="skin")
    # clods of earth on the crown, back of the brow
    rs = np.random.RandomState(seed)
    for i, (x, y, z) in enumerate(((0.0, 0.15, 0.98), (0.36, 0.3, 0.84), (-0.34, 0.32, 0.84), (0.05, 0.62, 0.74))):
        s = R * rs.uniform(0.2, 0.27)
        k.add(f"clod{tag}{i}", ell(put((x, y, z)), (s * 1.25, s * 1.05, s), rot=tuple(rs.uniform(-30, 30, 3)), deform=facets(9, 0.8, seed + i), sub=3),
              EARTH if i % 2 else DARK, bone)
    # the brows: thick bars sloping down to the nose, over the top of each eye
    spots = []
    for s in (1, -1):
        de = unit(0.52 * s, -0.8, 0.2)
        e = put(de * np.array([1, 0.96, 1]))
        spots.append((e, d.turn(unit(0.42 * s, -0.9, 0.1), yaw), s))
        b = [put(unit(p[0] * s, p[1], p[2]) * (1.04, 1.0, 1.04)) for p in ((0.19, -0.95, 0.27), (0.5, -0.8, 0.4), (0.77, -0.56, 0.44))]
        k.add(f"brow{tag}{'R' if s > 0 else 'L'}", tube(b, np.array([0.1, 0.14, 0.08]) * R, seg=10), BROW, bone, fuse=False)
    # the mouth's sour line, under the muzzle and down at its corners
    k.add(f"mouth{tag}", tube([put(p) for p in ((0.4, -0.93, -0.42), (0.25, -1.16, -0.35), (0.0, -1.46, -0.3), (-0.25, -1.16, -0.35), (-0.4, -0.93, -0.42))],
                              np.array([0.03, 0.05, 0.05, 0.05, 0.03]) * R, seg=8, per=5), INK, bone, fuse=False, surface="skin")
    return spots


def boulder(k, name, c, size, seed, colour, turn=0.0):
    """A boulder half sunk in the slope: flat faces and hard edges, a loose piece."""
    rs = np.random.RandomState(seed)
    q = (spread(15, turn=seed) + rs.normal(size=(15, 3)) * 0.16) * rs.uniform(0.9, 1.06, (15, 1)) * np.array(size)
    a = math.radians(turn)
    q = q @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]).T + np.array(c)
    q[:, 2] = np.maximum(q[:, 2], 0.0)
    k.add(name, hull(q, merge=13.0), colour, "root", fuse=False, surface="shell")


# angle round the mound (0 is +X, -90 the front), share of the way out, half sizes, tone
BOULDERS = [(-112, 0.85, (0.082, 0.066, 0.108), 0), (-128, 0.99, (0.045, 0.04, 0.04), 1), (-52, 0.93, (0.052, 0.045, 0.085), 1), (-78, 0.98, (0.056, 0.04, 0.034), 0),
            (-82, 0.62, (0.044, 0.04, 0.048), 1), (-148, 0.66, (0.042, 0.04, 0.042), 0), (-25, 0.66, (0.046, 0.045, 0.056), 0), (-4, 0.9, (0.055, 0.06, 0.08), 2),
            (-34, 1.0, (0.036, 0.034, 0.03), 0), (178, 0.86, (0.062, 0.062, 0.076), 2), (-163, 0.97, (0.042, 0.04, 0.045), 1), (150, 0.93, (0.05, 0.045, 0.042), 0),
            (118, 0.72, (0.07, 0.056, 0.074), 0), (92, 0.5, (0.04, 0.04, 0.044), 1), (62, 0.74, (0.066, 0.06, 0.086), 1), (84, 0.95, (0.046, 0.042, 0.04), 2),
            (28, 0.92, (0.05, 0.05, 0.05), 0), (50, 0.42, (0.034, 0.032, 0.038), 2)]


def molemount(src, out):
    k = Kit(src, coat="scales")

    # --- the mound, paler where the earth is fresh and darker toward its foot ------------------------------------------------
    k.add("mound", ell((0, 0, 0), (1, 1, 1), deform=mound, sub=6), EARTH, "root", surface="shell")
    specs = [mole(k, tag, at, R, top, bone, yaw, 11 + 10 * i) for i, (tag, (at, R, top, bone, yaw)) in enumerate(MOLES.items())]
    # clods heaped round each mole's foot, broken and hard-edged
    rs = np.random.RandomState(2051)
    for tag, ((x, y), R, _, _, _) in MOLES.items():
        for i in range(12):
            a = 2 * math.pi * (i + rs.uniform(-0.3, 0.3)) / 12
            px, py = x + math.cos(a) * R * 1.04, y + math.sin(a) * R * 1.04
            s = rs.uniform(0.019, 0.031)
            boulder(k, f"crumb{tag}{i}", (px, py, float(slope(np.array([px]), np.array([py]))[0]) + 0.008), (s * 1.25, s, s * 0.95), 1000 + 20 * ord(tag) + i,
                    [EARTH, PALE, DARK, EARTH][i % 4], math.degrees(a))
    earth = ["mound"]
    k.paint(lambda P: inside(P[:, 2] - 0.05 - 0.025 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 7), 0.03) * 0.75, DARK, on=earth)
    for a, r, w, h in ((-100, 0.6, 0.1, 0.05), (-60, 0.75, 0.085, 0.045), (-20, 0.5, 0.07, 0.05), (-145, 0.75, 0.08, 0.04), (100, 0.6, 0.11, 0.055), (40, 0.65, 0.08, 0.05),
                       (170, 0.55, 0.07, 0.05), (-90, 0.32, 0.06, 0.03)):
        q = math.radians(a)
        c = np.array([math.cos(q) * r * RX, math.sin(q) * r * RY]); c = np.append(c, slope(c[:1], c[1:])[0])
        side = np.array([-math.sin(q), math.cos(q), 0])
        k.paint(lambda P, c=c, side=side, w=w, h=h: inside(np.hypot((P - c) @ side / w, (P[:, 2] - c[2]) / h) - 1 + 0.18 * np.sin(P[:, 0] * 90) * np.sin(P[:, 2] * 110), 0.12)
                * inside(np.linalg.norm(P - c, axis=1) - 0.16, 0.01), PALE, on=earth)

    # --- the boulders, and small stones between them ---------------------------------------------------------------------------
    for i, (a, r, size, tone) in enumerate(BOULDERS):
        q = math.radians(a)
        x, y = math.cos(q) * r * RX, math.sin(q) * r * RY
        z = float(slope(np.array([x]), np.array([y]))[0])
        boulder(k, f"rock{i}", (x, y, z + size[2] * 0.35), size, 300 + i, (ROCK, ROCK2, ROCK3)[tone], a + 90)
    for i in range(16):
        a, r = rs.uniform(-math.pi, math.pi), rs.uniform(0.45, 0.95)
        x, y, s = math.cos(a) * r * RX, math.sin(a) * r * RY, rs.uniform(0.013, 0.02)
        boulder(k, f"stone{i}", (x, y, float(slope(np.array([x]), np.array([y]))[0]) + 0.006), (s * 1.2, s, s), 500 + i, DARK if i % 2 else ROCK3)

    k.build(voxel=0.0078, smooth=3, band=0.005, wband=0.03)

    # --- the eyes: small and dark with a glint, their tops cut off by the brow ----------------------------------------------------
    CI = srgb(INK)
    def eye(u, v):
        c = np.tile(CI, (len(u), 1))
        c[(u / 0.62) ** 2 + ((v + 0.35) / 0.42) ** 2 < 1] = srgb("#5A3222")
        c[((u + 0.25) / 0.3) ** 2 + ((v - 0.22) / 0.27) ** 2 < 1] = (1, 1, 1)
        return c
    def eyes(state):
        look = eye_look(state, eye, srgb(FUR), CI, line=0.17)
        for spots, (_, R, _, _, _) in zip(specs, MOLES.values()):
            for at, n, s in spots:
                k.decal(at, n, (0.17 * R, 0.215 * R) if state in ("Open", "Fierce") else (0.22 * R, 0.19 * R), look if s > 0 else (lambda u, v, f=look: f(-u, v)),
                        eps=0.004, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    molemount(*args())
