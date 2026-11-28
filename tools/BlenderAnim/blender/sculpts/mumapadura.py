# Mumapadura sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mumapadura.py -- <the export's Mumapadura.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10244-Mumapadura.jpg) and its brief (CP-dex-6, "244.
# Mumapadura: the forest mother"): Muma Padurii, the old mother of the forest, part tree and part old woman. A tall
# hunched figure of gnarled grey-brown bark: two thick trunk legs bent and splayed wide on feet of spreading roots, a
# body leaning forward, and over her shoulders and back a great hump of moss with shelf mushrooms on its far side, a
# hollow with a little owl in it and ferns rising out of its top. Her old face is thrust forward and low under the
# hump: a heavy brow, a long hooked nose, a downturned mouth, eyes that glow pale green out of dark hollows, and long
# hair of hanging moss down both sides of the face. One long arm hangs as a branch with twig fingers; the other, on +X,
# grips the top of a crooked staff planted before her.
#
# The skeleton: body (0, 0, 0.6), head (0, -0.14, 0.82), armR (0.15, -0.1, 0.74), armL (-0.15, -0.08, 0.74), legs
# (+-0.1, 0.02, 0.46). The head hangs forward and below its joint, as the picture's hunch has it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lumpy, outward, srgb, inside, smoothstep, unit, eye_look, polygon, args

BARK, BARKDK, BARKLT, FACE = "#6E6650", "#3A3326", "#8A8268", "#887C64"      # sampled: grey-olive brown
MOSS, MOSS2, MOSSDK = "#5E7C36", "#7E9A4A", "#465E28"
LEG = ((0.12, 0.02, 0.37), (0.21, -0.07, 0.22), (0.25, -0.01, 0.1))           # hip, knee, ankle on +X
FUNGUS, FUNGUSDK = "#CDBDA6", "#9C8A74"
OWL, OWLFACE, HOLLOW = "#B8A68A", "#E6DCC6", "#2A2018"
GLOW, GLOWLT, SOCKET = "#7FE0A8", "#E2FFEE", "#22180F"

HC = np.array([0.0, -0.27, 0.75])          # the face, forward and low under the hump
HR = np.array([0.068, 0.07, 0.082])
_Y = math.radians(18)
HYAW = np.array([[math.cos(_Y), -math.sin(_Y), 0], [math.sin(_Y), math.cos(_Y), 0], [0, 0, 1.0]])   # the face turned toward +X, so the front camera sees both eyes past the nose
HS = 1.15                                  # the head grown about its middle: the face reads small in the game
HUMP = np.array([0.0, 0.05, 0.84]); HUMPR = np.array([0.19, 0.17, 0.15])


def legs(k):
    for s, nm in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        # short thick root-stumps, a third of her height, set wide and bent
        hip, knee, ankle = (np.array(p) * m for p in LEG)
        k.add(f"leg{nm}", tube([hip, (hip + knee) / 2 + (0.01 * s, 0, 0), knee, ankle],
                               [0.11, 0.1, 0.092, 0.095]), BARK, f"leg{nm}", surface="leaf")
        k.add(f"knot{nm}", ell(knee + np.array([0.045 * s, -0.04, 0.01]), (0.05, 0.045, 0.055)), BARK, f"leg{nm}",
              surface="leaf")
        # roots spreading wide from the foot over the ground
        for j, a in enumerate((-65, -25, 15, 55, 100, 150, 210)):
            ar = math.radians(a)
            d = np.array([math.sin(ar) * s, -math.cos(ar), 0])
            L = 0.17 if j < 5 else 0.12
            pts = [ankle + (0, 0, -0.01), ankle + d * L * 0.4 + (0, 0, -0.06), ankle + d * L * 0.75 + (0, 0, -0.08),
                   ankle + d * L + (0, 0, -0.086)]
            k.add(f"leg{nm}root{j}", tube(pts, [0.05, 0.034, 0.022, 0.012]), BARK, f"leg{nm}", surface="leaf")


def body(k):
    k.add("hips", ell((0, 0.02, 0.38), (0.2, 0.13, 0.11)), BARK, "body", surface="leaf")
    k.add("trunk", tube([(0, 0.03, 0.38), (0, 0.02, 0.5), (0, -0.01, 0.62), (0, -0.05, 0.72), (0, -0.1, 0.78)],
                        [0.15, 0.135, 0.13, 0.13, 0.11]), BARK, "body", surface="leaf")
    k.add("chest", ell((0, -0.07, 0.7), (0.14, 0.1, 0.1), rot=(-30, 0, 0)), BARK, "body", surface="leaf")
    k.add("hump", ell(HUMP, HUMPR, rot=(18, 0, 0), deform=lumpy(4, 3, 0.06)), BARK, "body", surface="fur")
    for j, (c, r) in enumerate((((-0.09, 0.1, 0.96), (0.08, 0.07, 0.06)), ((0.08, 0.0, 0.96), (0.08, 0.07, 0.055)),
                                ((0.0, 0.14, 0.92), (0.09, 0.07, 0.06)), ((-0.15, 0.02, 0.88), (0.06, 0.07, 0.06)))):
        k.add(f"tuft{j}", ell(c, r), MOSS, "body", surface="fur")
    # moss over the hump's top, its edge wavy with drips; the bark under it
    def moss(Q):
        x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
        th = np.arctan2(x, y - 0.05)
        edge = 0.83 - 0.04 * np.sin(5 * th) - 0.03 * np.abs(np.sin(9 * th + 1))
        return inside(edge - z, 0.006) * (y > -0.14) * inside(np.hypot(x, y - 0.05) - 0.24, 0.01)
    k.paint(moss, MOSS, on=["hump", "tuft", "chest", "trunk"])
    def moss2(Q):
        x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
        return inside(0.95 - z, 0.01) * inside(np.hypot(x - 0.05, y - 0.03) - 0.11, 0.01)
    k.paint(moss2, MOSS2, on=["hump", "tuft"])
    # moss patches on her legs and body, as the picture has them
    for c, r in (((0.2, -0.1, 0.3), 0.045), ((-0.19, -0.05, 0.22), 0.04), ((0.1, -0.12, 0.6), 0.04)):
        k.paint(lambda Q, c=c, r=r: inside(np.linalg.norm(Q - np.array(c), axis=1) - r, 0.008), MOSS)
    # bold dark grain running along the trunk and the legs
    k.paint(grain((0, 0.03, 0.3), (0, -0.1, 0.8), 0.2, 9, 0.11), BARKDK, on=["trunk", "hips", "chest"])
    for s, nm in ((1, "R"), (-1, "L")):
        hip, knee, ankle = (np.array(p) * np.array([s, 1, 1.0]) for p in LEG)
        k.paint(grain(hip, knee, 0.15, 7, 0.13, seed=s), BARKDK, on=[f"leg{nm}"])
        k.paint(grain(knee, ankle + (0, 0, -0.03), 0.15, 7, 0.13, seed=2 * s), BARKDK, on=[f"leg{nm}"])
    # moss on the upper surfaces: over her shoulders and the tops of the knees
    def upper(Q):
        up = inside(0.64 - Q[:, 2], 0.02) * inside(np.abs(Q[:, 0]) - 0.2, 0.02) * (np.sin(Q[:, 0] * 40 + Q[:, 1] * 25) > -0.2)
        return up
    k.paint(upper, MOSS, on=["trunk", "chest"])


def grain(a, b, reach, n, width, seed=0):
    """Dark lines running along a part from a to b: n of them round it, each wandering a little, width a share of the gap."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a; L = np.linalg.norm(d); d /= L
    e1 = np.cross(d, (0, 1.0, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    def m(Q):
        t = np.clip((Q - a) @ d / L, 0, 1)
        rad = Q - (a + np.outer(t * L, d))
        th = np.arctan2(rad @ e2, rad @ e1)
        s = th * n / (2 * math.pi) + 0.3 * np.sin(t * 7 + seed) + 0.15 * np.sin(t * 17 + 2 * seed + th)
        f = np.abs((s % 1) - 0.5)
        return inside((0.5 - f) - width * 0.5, 0.02) * inside(np.linalg.norm(rad, axis=1) - reach, 0.01)
    return m


def hump_things(k):
    # shelf mushrooms on the hump's far side and back, and one on the body
    for j, (c, rot) in enumerate((((-0.2, 0.06, 0.84), (0, 0, -10)), ((-0.21, 0.0, 0.77), (0, 0, -6)),
                                  ((-0.12, 0.2, 0.86), (0, 0, 20)), ((-0.15, 0.13, 0.94), (0, 10, -15)),
                                  ((0.13, 0.04, 0.6), (0, 0, 10)))):
        r = (0.065, 0.05, 0.022) if j < 4 else (0.045, 0.035, 0.018)
        k.add(f"shelf{j}", ell(c, r, rot=rot, sub=3), FUNGUS, "body", fuse=False, surface="shell")
        k.add(f"gill{j}", ell(np.array(c) - (0, 0, 0.008), np.array(r) * (0.9, 0.9, 0.6), rot=rot, sub=3), FUNGUSDK,
              "body", fuse=False, surface="shell")
    # the owl in its hollow on the back of the hump, turned to +X (on the front it read as a great eye)
    o = np.array([0.1, 0.19, 0.92])
    k.add("owl", outward(ell(o, (0.032, 0.03, 0.038), sub=3)), OWL, "body", fuse=False, surface="fur")
    k.add("owlface", outward(ell(o + (0.01, 0.02, 0.004), (0.022, 0.012, 0.022), sub=3)), OWLFACE, "body",
          fuse=False, surface="fur")
    for s in (1, -1):
        k.add(f"owlear{s}", hull([o + (0.016 * s, 0, 0.03), o + (0.006 * s, 0.006, 0.028), o + (0.006 * s, -0.008, 0.028),
                                   o + (0.02 * s, -0.002, 0.056)]), OWL, "body", fuse=False, surface="fur")
    # ferns rising out of the moss: a few thick fronds
    FROND = [(0, -0.016), (0.04, -0.026), (0.08, -0.02), (0.11, 0.0), (0.08, 0.02), (0.04, 0.026), (0, 0.016)]
    for j, (b, d) in enumerate((((-0.05, 0.08, 0.98), (-0.4, 0.3, 1)), ((0.02, 0.14, 0.96), (0.2, 0.6, 1)),
                                ((0.07, 0.04, 0.97), (0.6, 0.0, 1)), ((-0.12, 0.12, 0.92), (-0.8, 0.4, 0.8)),
                                ((0.1, 0.12, 0.92), (0.8, 0.5, 0.7)))):
        d = unit(*(np.array(d) + (0, 0.7, -0.2)))
        side = np.cross(d, (0, -1.0, 0)); side /= np.linalg.norm(side)
        side = unit(*(side + np.array([0, -0.3, 0])))
        k.add(f"fern{j}", slab(FROND, np.array(b), d, side, 0.018), MOSS if j % 2 else MOSSDK, "body", fuse=False,
              surface="leaf")


def head(k):
    n0 = len(k.parts)
    head_parts(k)
    for p in k.parts[n0:]:
        p["V"] = HC + ((p["V"] - HC) * HS) @ HYAW.T


def head_parts(k):
    k.add("neck", tube([(0, -0.08, 0.77), (0, -0.16, 0.77), (0, -0.23, 0.76)], [0.075, 0.065, 0.06]), BARK, "head",
          surface="leaf")
    k.add("skull", ell(HC, HR), FACE, "head", surface="leaf")
    k.add("brow", ell(HC + (0, -0.05, 0.035), (0.064, 0.03, 0.022), rot=(-10, 0, 0)), FACE, "head", surface="leaf")
    k.add("nose", tube([HC + (0, -0.06, 0.025), HC + (0, -0.1, 0.0), HC + (0, -0.118, -0.04)], [0.025, 0.027, 0.022]),
          FACE, "head", surface="leaf")
    k.add("chin", ell(HC + (0, -0.045, -0.065), (0.04, 0.035, 0.03)), FACE, "head", surface="leaf")
    k.add("cheek", ell(HC + (0.035, -0.045, -0.025), (0.03, 0.03, 0.03)), FACE, "head", mirror=True, surface="leaf")
    # wrinkles: a few dark lines over the brow and down beside the nose
    def wrinkles(Q):
        L = Q - HC
        x, y, z = L[:, 0], L[:, 1], L[:, 2]
        front = y < -0.03
        brow = (inside(np.abs(z - 0.058 - 0.05 * x * x / 0.004) - 0.0035, 0.002)
                + inside(np.abs(z - 0.07 - 0.05 * x * x / 0.004) - 0.0035, 0.002)) * (np.abs(x) < 0.04)
        fold = inside(np.abs(np.abs(x) - 0.025 - 0.25 * (-0.01 - z)) - 0.0035, 0.002) * (z < -0.01) * (z > -0.055)
        return np.clip(brow + fold, 0, 1) * front
    k.paint(wrinkles, BARKDK, on=["skull", "brow", "cheek", "chin"])
    # hair of hanging moss: locks from round the crown, down both sides of the face and behind it
    rs = np.random.RandomState(4)
    for j in range(15):
        a = math.radians(-78 + 156 * j / 14)                  # from beside her right ear over the back to her left: the face left clear
        d = np.array([math.sin(a), math.cos(a) * 0.9 + 0.1, 0.0])
        root = HC + d * HR * 0.95 + (0, 0, 0.055)
        out = d * (0.03 + 0.01 * rs.rand())
        L = 0.24 + 0.1 * rs.rand() - 0.06 * abs(math.cos(a))
        if abs(math.sin(a)) > 0.85:
            L += 0.06
        pts = [root, root + out + (0, 0, -0.03), root + out * 1.6 + (0, 0.01, -L * 0.5),
               root + out * 1.5 + (0, 0.0, -L * 0.85), root + out * 1.3 + (0, -0.01, -L)]
        col = (MOSS, MOSSDK, MOSS2)[j % 3]
        k.add(f"lock{j}", tube(pts, [0.024, 0.022, 0.018, 0.013, 0.008]), col, "head", surface="fur")
    k.add("crownmoss", ell(HC + (0, 0.015, 0.05), (0.07, 0.065, 0.04)), MOSS, "head", surface="fur")


def limb_bark(k, sh, el, hd, name):
    """Grain along an arm, and moss on its upper side."""
    for a, b, sd in ((sh, el, 1), (el, hd, 3)):
        k.paint(grain(a, b, 0.07, 5, 0.16, seed=sd), BARKDK, on=[name])
    def top(Q, a=sh, b=el):
        d = b - a; L = np.linalg.norm(d); d = d / L
        t = np.clip((Q - a) @ d / L, 0, 1)
        rad = Q - (a + np.outer(t * L, d))
        return inside(0.6 - rad[:, 2] / (np.linalg.norm(rad, axis=1) + 1e-9), 0.08) * (t < 0.8)
    k.paint(top, MOSS, on=[name])


def arms(k):
    # her right on +X: a long bent arm, the hand gripping a crooked staff before her at chest height
    sh, el, hd = np.array([0.15, -0.1, 0.74]), np.array([0.26, -0.17, 0.63]), np.array([0.28, -0.3, 0.6])
    k.add("armR", tube([sh, el, hd], [0.05, 0.036, 0.032]), BARK, "armR", surface="leaf")
    limb_bark(k, sh, el, hd, "armR")
    k.add("handR", ell(hd + (0, -0.01, 0.01), (0.036, 0.034, 0.03)), BARK, "armR", surface="leaf")
    for j, dz in enumerate((0.02, 0.0, -0.02)):
        b = hd + (-0.02, -0.02, dz)
        k.add(f"fingerR{j}", tube([b, b + (0.02, -0.035, 0.0), b + (0.045, -0.02, -0.005)], [0.013, 0.012, 0.01]),
              BARKDK, "armR", surface="leaf")
    staff = [hd + (0.012, -0.03, 0.06), hd + (0.02, -0.03, -0.02), hd + (0.0, -0.05, -0.18), hd + (0.03, -0.04, -0.32),
             hd + (0.01, -0.06, -0.46), np.array([hd[0] + 0.03, hd[1] - 0.05, 0.016])]
    k.add("staff", outward(tube(staff, [0.024, 0.022, 0.022, 0.02, 0.02, 0.018])), BARKDK, "armR", fuse=False,
          surface="leaf")
    k.add("staffknot", outward(ell(hd + (0.014, -0.03, 0.075), (0.032, 0.03, 0.028), sub=3)), BARKDK, "armR",
          fuse=False, surface="leaf")
    # her left: a long hanging branch, twigs for fingers, a twig off the forearm
    sh, el, hd = np.array([-0.15, -0.08, 0.74]), np.array([-0.26, -0.13, 0.57]), np.array([-0.25, -0.24, 0.43])
    k.add("armL", tube([sh, el, hd], [0.05, 0.038, 0.03]), BARK, "armL", surface="leaf")
    limb_bark(k, sh, el, hd, "armL")
    for j, d in enumerate(((0.01, -0.04, -0.09), (-0.03, -0.07, -0.07), (0.04, -0.08, -0.05), (-0.05, -0.03, -0.08))):
        d = np.array(d)
        k.add(f"twig{j}", tube([hd, hd + d * 0.6, hd + d + (0, -0.01, -0.01)], [0.018, 0.013, 0.008]), BARKDK, "armL",
              surface="leaf")
    k.add("spur", tube([el + (0, 0, 0.02), el + (-0.08, 0.0, 0.07), el + (-0.12, 0.03, 0.06)], [0.022, 0.016, 0.01]),
          BARK, "armL", surface="leaf")
    k.add("spur2", tube([sh + (-0.02, 0.04, 0.02), sh + (-0.1, 0.06, 0.1), sh + (-0.15, 0.09, 0.12)],
                        [0.024, 0.017, 0.01]), BARK, "body", surface="leaf")


def eye_open(u, v):
    r = np.hypot(u, v)
    c = np.tile(srgb(SOCKET), (len(u), 1))
    c[r < 0.78] = srgb(GLOW)
    c[r < 0.5] = srgb(GLOWLT)
    return c


def cut(sign):
    def r(th):
        s = math.sin(th) - 0.45 * sign * math.cos(th)
        return min(1.0, 0.5 / s) if s > 1e-6 else 1.0
    return r


def eyes(k, state):
    lid = srgb(FACE)
    for s in (1, -1):
        d = unit(0.42 * s, -0.88, 0.12)
        t = 1.0 / math.sqrt(((d / HR) ** 2).sum())
        e = HC + HYAW @ (d * t * 0.97 * HS)
        look = eye_look(state, eye_open, lid, srgb(SOCKET), line=0.2)
        fn = look if s > 0 else (lambda u, v, g=look: g(-u, v))
        # the glower: the top edge sloping down toward the nose (the nose is at -u on +X, +u on -X)
        k.decal(e, HYAW @ d, (0.03 * HS, 0.026 * HS), fn, eps=0.004, rings=20, segs=56, outline=cut(1 if s > 0 else -1))


def mumapadura(src, out_path):
    k = Kit(src, coat="leaf")
    legs(k)
    body(k)
    hump_things(k)
    head(k)
    arms(k)
    # a downturned mouth, one dark crescent under the nose
    def mouth(u, v):
        c = np.tile(srgb(FACE), (len(u), 1))
        c[np.abs(v - (0.35 - 0.75 * u * u)) < 0.24] = srgb(SOCKET)
        return c
    k.decal(HC + HYAW @ (np.array([0, -0.078, -0.06]) * HS), HYAW @ unit(0, -1, -0.4), (0.028 * HS, 0.016 * HS), mouth, eps=0.003, rings=10,
            segs=60)
    # the dark hollow the owl sits in
    k.decal(np.array([0.09, 0.2, 0.9]), unit(0.45, 0.85, 0.2), (0.038, 0.046), HOLLOW, eps=0.003)
    k.build(voxel=0.0075, smooth=4, band=0.008, wband=0.06)
    k.eye_states(lambda state: eyes(k, state))
    k.export(out_path)


if __name__ == "__main__":
    mumapadura(*args())
