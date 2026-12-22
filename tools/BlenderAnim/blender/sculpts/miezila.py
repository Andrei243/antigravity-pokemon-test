# Miezila, the brother of midnight (Carpathia No. 10247), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py), on its elder brother's frame (murgila.py, through sibling("murgila")):
#   blender --background --factory-startup --python sculpts/miezila.py -- <the export's Miezila.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10247-Miezila.jpg) and its brief: a great silent ox of the
# night. All its weight is before: a deep breast, a hump at the withers, a neck as thick as its head is long; the loins
# rise and the hips are narrow. A broad head carried low, its eyes two shut lids drawn in silver with a fainter line
# beneath; horns as thick as its shins that sweep out, up and in to a ring, a slim silver crescent at rest between
# them. The mane is a curled bank of night cloud from between the horns to the loins, the tail another to the hocks.
# In the game a black beast is one black block, so its night has tones that part: ink on the head and legs, the deep sky
# with its drifts of blue and violet and its stars on the body, slate violet on the crowns of the clouds, blue light
# along the horns. The brief's ring of still, dark air is a drawn effect and is left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, smoothstep, unit, polygon, spline, sibling, args

m = sibling("murgila")
mix, ramp = m.mix, m.ramp

SKY, SKYD, BLUE, HAZE, INK, FACE, MUZZLE = "#252A47", "#1B1F36", "#3C447C", "#483E78", "#1C2036", "#282E4A", "#343A5C"
HOOF, NOSTRIL, EARIN = "#3C4470", "#0B0D18", "#4A4470"
SILVER, SILVER2, STARC = "#E4EAFA", "#A9B6D6", "#F4F6FF"
TONE = [(0, "#262A4A"), (0.5, "#2C2E55"), (1, "#363462")]
CROWN = [(0, "#4C548C"), (0.5, "#595C9A"), (1, "#6D66A8")]
SHADE = [(0, "#14172A"), (0.5, "#181A32"), (1, "#1F1E3C")]

ROWS = ((-0.375, 0.59, 0.105, 0.15, 0.13), (-0.32, 0.585, 0.155, 0.205, 0.2), (-0.22, 0.58, 0.184, 0.225, 0.245), (-0.1, 0.575, 0.183, 0.205, 0.23), (0.04, 0.575, 0.162, 0.16, 0.18),
        (0.16, 0.59, 0.146, 0.135, 0.155), (0.26, 0.6, 0.142, 0.135, 0.15), (0.33, 0.61, 0.122, 0.13, 0.13), (0.375, 0.615, 0.09, 0.105, 0.098))
SX = 0.122
FACE_ROWS = ((0.035, 0.07, 0.06, 0.044), (-0.015, 0.094, 0.095, 0.056), (-0.07, 0.096, 0.106, 0.06), (-0.125, 0.08, 0.09, 0.055), (-0.175, 0.066, 0.07, 0.05), (-0.22, 0.067, 0.062, 0.052),
             (-0.262, 0.069, 0.057, 0.05), (-0.288, 0.054, 0.044, 0.038))
HEAD = m.Head((-0.03, -0.43, 0.885), 60, 24, 1.03)
EYE, NRM, HALF = (0.089, -0.085, 0.022), (0.86, -0.42, 0.28), (0.056, 0.038)


def add_body(k):
    m.trunk(k, ROWS)
    k.add("hump", ell((0, -0.17, 0.765), (0.1, 0.15, 0.085)), SKY, "body")
    k.add("dewlap", ell((0, -0.36, 0.56), (0.05, 0.075, 0.13)), SKY, "body")
    fore, hind = m.grown(m.FORE, 1.62, 1.5), m.grown(m.HIND, 1.42, 1.38)
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"blade{b}", ell((s * 0.13, -0.21, 0.565), (0.075, 0.12, 0.19), rot=(-14, s * 6, 0)), SKY, f"leg{b}")
        k.add(f"breast{b}", ell((s * 0.075, -0.335, 0.52), (0.08, 0.07, 0.11)), SKY, "body")
        k.add(f"haunch{b}", ell((s * 0.092, 0.24, 0.565), (0.074, 0.135, 0.165), rot=(16, s * 4, 0)), SKY, f"hind{b}")
    for s, b, fy, hy in ((1, "R", -0.215, 0.215), (-1, "L", -0.3, 0.32)):
        m.shank(k, f"fore{b}", s, (-0.21, 0.48), (fy, 0.0), 0.222, 0.182, -1, SX, SX * 1.08, fore, f"leg{b}", SKY)
        m.shank(k, f"hind{b}", s, (0.22, 0.48), (hy, 0.0), 0.225, 0.205, 1, SX * 0.94, SX * 1.02, hind, f"hind{b}", SKY)
        m.cloven(k, f"hoof{b}", s * SX * 1.08, fy, 0.061, 0.06, HOOF, f"leg{b}")
        m.cloven(k, f"hhoof{b}", s * SX * 1.02, hy, 0.055, 0.057, HOOF, f"hind{b}")
    k.add("croup", ell((0, 0.29, 0.61), (0.125, 0.1, 0.135)), SKY, "body")


def add_head(k):
    H = HEAD
    k.add("neck", m.loft([((0, -0.2, 0.625), 0.15, 0.225, 0.2), ((-0.008, -0.31, 0.73), 0.126, 0.18, 0.135), ((-0.025, -0.405, 0.83), 0.1, 0.12, 0.08)], (0, 1, 0.6)), SKY, "head")
    k.add("skull", H.put(m.loft([((0, y, 0), w, lo, hi) for y, w, lo, hi in FACE_ROWS], (0, 0, 1), sq=2.5)), FACE, "head")
    k.add("poll", H.put(ell((0, 0.012, 0.038), (0.085, 0.05, 0.036))), FACE, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"jowl{b}", H.put(ell((s * 0.058, -0.05, -0.05), (0.042, 0.075, 0.06))), FACE, "head")
        k.add(f"socket{b}", H.put(ell((s * 0.074, -0.072, 0.034), (0.03, 0.052, 0.026))), FACE, "head")
        k.add(f"nostril{b}", H.put(ell((s * 0.042, -0.268, 0.018), (0.027, 0.028, 0.026))), FACE, "head")
        k.decal(H.at(s * 0.05, -0.284, 0.02), H.way(0.55 * s, -0.9, 0.2), (0.019, 0.0145), NOSTRIL, up=H.way(-0.5 * s, 0, 1), eps=0.003, rings=6, segs=36,
                outline=polygon([(u * s, v) for u, v in (((-1, 0.0), (-0.4, 0.8), (0.5, 0.8), (1, 0.1), (0.3, -0.5), (-0.5, -0.7))[::s])]))
        k.decal(H.at(s * 0.064, -0.235, -0.034), H.way(1.0 * s, -0.25, -0.12), (0.052, 0.005), NOSTRIL, up=H.way(0, 0.2, 1), eps=0.003, rings=5, segs=40)
        # ears held out level under the horns
        a = H.at(s * 0.082, 0.0, -0.005); d = H.way(s, 0, 0) * 0.165 + (0, 0, -0.035); n = unit(*(H.way(0, -1, 0) * (1, 1, 0) + (0, 0, 0.35)))
        P = [a, a + d * 0.3 + (0, 0, 0.008), a + d * 0.65 + (0, 0, 0.006), a + d]
        k.add(f"ear{b}", m.tress(P, [0.022, 0.038, 0.034, 0.003], n, 0.45, seg=14)[0], MUZZLE, "head", fuse=False)
        k.add(f"earin{b}", m.tress([p + n * 0.01 for p in (P[0] * 0.6 + P[1] * 0.4, P[1], P[2], P[2] * 0.4 + P[3] * 0.6)], [0.012, 0.023, 0.018, 0.002], n, 0.34, seg=12)[0], EARIN, "head", fuse=False)
    k.add("lip", H.put(ell((0, -0.242, -0.052), (0.05, 0.045, 0.028))), FACE, "head")
    # the horns, set on either side of the poll and turned with it, and the moon between them
    yaw = H.way(1, 0, 0); O = np.array([-0.03, -0.42, 0.9]); f = unit(*np.cross((0, 0, 1.0), yaw))
    W = [(0.055, 0.0, 0.0), (0.12, 0.002, 0.0), (0.185, 0.036, 0.004), (0.224, 0.102, 0.016), (0.216, 0.176, 0.03), (0.166, 0.236, 0.042), (0.095, 0.266, 0.048)]
    for s, b in ((1, "R"), (-1, "L")):
        P = [O + yaw * s * x + np.array([0, 0, z]) - f * w for x, z, w in W]
        shp, t, a = m.tress(P, [0.052, 0.054, 0.05, 0.043, 0.032, 0.018, 0.002], None, 1.0, seg=22, per=7)
        C = ramp(t, [(0, "#1E2340"), (0.25, "#39427A"), (0.55, "#4B569C"), (0.85, "#2E3562"), (1, "#20264A")])
        k_in = np.clip(((shp[0] - O) @ yaw) * s, 0, 1)
        C = C * (0.72 + 0.55 * smoothstep(-0.03, 0.03, (shp[0][:, 2] - 0.98) * 0.2 + (k_in - 0.17)))[:, None]                  # the outer curve in the moon's light
        m.tint(k, f"horn{b}", shp, C, "head", surface="shell")
        k.add(f"boss{b}", m.tress([P[0] - (P[1] - P[0]) * 0.25, P[0] + (P[1] - P[0]) * 0.18], [0.05, 0.061], None, 1.0, seg=20, per=4)[0], FACE, "head", fuse=False)
    c = O + np.array([0, 0, 0.17]) - f * 0.085; ex = unit(0.85, 0.5, 0); R = 0.072
    A = np.radians(np.linspace(152, 412, 27)); q = np.linspace(0, 1, 27)
    P = [c + ex * R * math.cos(a) + np.array([0, 0, R * math.sin(a)]) for a in A]
    # a crescent: its outer edge a circle, its body thickest low on the far side, drawn to two points
    fat = 0.0215 * np.sin(np.pi * np.clip(q, 0, 1)) ** 0.85 + 0.001
    P = [p - (p - c) / R * w for p, w in zip(P, fat)]
    shp, t, a = m.tress(P, fat, unit(0.5, -0.85, 0), 0.5, seg=14, per=2)
    m.tint(k, "moon", shp, ramp(np.linalg.norm(shp[0] - c, axis=1) / R, [(0.4, SILVER2), (0.75, "#CBD6EE"), (1, SILVER)]), "head", glow=SILVER, surface="metal")


def add_clouds(k):
    c = m.Cloud(9)
    c.bank([(-0.02, -0.375, 0.985), (-0.01, -0.31, 1.015), (0.01, -0.225, 1.02), (0.03, -0.13, 0.98), (0.06, -0.03, 0.915), (0.085, 0.055, 0.85)], [0.052, 0.076, 0.088, 0.084, 0.07, 0.046])
    c.bank([(-0.015, -0.27, 0.93), (0.0, -0.16, 0.915), (0.01, -0.05, 0.85)], [0.085, 0.09, 0.07], 0.0, 0.7)
    # long curls rolled over it from the crest to either side
    for s in (1, -1):
        for i, (y, z) in enumerate(((-0.33, 1.035), (-0.245, 1.06), (-0.155, 1.035), (-0.07, 0.975))):
            c.lock([(0.02 * i, y - 0.01, z), (0.02 * i + s * 0.06, y + 0.015, z - 0.005), (0.02 * i + s * 0.1, y + 0.05, z - 0.06), (0.02 * i + s * 0.092, y + 0.085, z - 0.125), (0.02 * i + s * 0.07, y + 0.115, z - 0.155)],
                   [0.034, 0.042, 0.043, 0.036, 0.02], i / 4, i / 4 + 0.25)
    for P, r in (([(0.075, 0.03, 0.88), (0.11, 0.1, 0.86), (0.15, 0.145, 0.865), (0.17, 0.165, 0.9), (0.15, 0.15, 0.93), (0.13, 0.135, 0.915)], 0.034),
                 ([(0.06, -0.05, 0.95), (0.1, 0.03, 0.955), (0.135, 0.075, 0.975), (0.14, 0.085, 1.01), (0.115, 0.065, 1.025), (0.1, 0.052, 1.005)], 0.034),
                 ([(0.09, 0.03, 0.83), (0.12, 0.1, 0.795), (0.155, 0.145, 0.785), (0.185, 0.175, 0.805), (0.185, 0.175, 0.835)], 0.028),
                 ([(-0.02, 0.0, 0.88), (-0.04, 0.07, 0.86), (-0.055, 0.11, 0.875), (-0.055, 0.12, 0.91), (-0.04, 0.1, 0.925)], 0.03),
                 ([(0.03, -0.2, 1.08), (0.06, -0.14, 1.09), (0.085, -0.11, 1.115), (0.075, -0.115, 1.14)], 0.03)):
        c.wisp(P, r)
    V, F = c.shape(k)
    def share(P):
        w = smoothstep(-0.26, -0.02, P[:, 1]) * 0.75
        return {"head": 1 - w, "body": w}
    m.tint(k, "mane", (V, F), c.colours(V, TONE, CROWN, SHADE), "head", share=share)
    t = m.tree_of((V, F))
    for i, (p, look, s) in enumerate((((-0.01, -0.35, 1.05), m.FRONT, 0.026), ((0.04, -0.2, 1.0), m.FRONT, 0.03), ((0.06, -0.03, 0.92), m.FRONT, 0.024), ((0.0, -0.25, 1.05), m.BACK, 0.03), ((0.02, -0.12, 0.98), m.BACK, 0.024), ((-0.02, -0.33, 0.95), m.BACK, 0.02))):
        m.star(k, f"mstar{i}", t, p, look, s, STARC, "head")
    rs = np.random.RandomState(3)
    for i in range(20):
        u = rs.rand(); p = np.array([-0.02 + 0.08 * u, -0.38 + 0.4 * u, 1.02 - 0.13 * u]) + rs.uniform(-0.06, 0.06, 3)
        m.star(k, f"mdot{i}", t, p, m.FRONT if i % 2 else m.BACK, rs.choice([0.0095, 0.013]), STARC, "head", dot=True)
    c = m.Cloud(12)
    S = spline([(0, 0.35, 0.69), (0.03, 0.42, 0.735), (0.09, 0.49, 0.73), (0.145, 0.535, 0.65), (0.155, 0.545, 0.54), (0.12, 0.52, 0.43), (0.125, 0.525, 0.32), (0.16, 0.55, 0.22), (0.14, 0.535, 0.14)], n=33)
    q = np.linspace(0, 1, 33); wide = np.interp(q, [0, 0.12, 0.3, 0.5, 0.65, 0.85, 1], [0.008, 0.03, 0.05, 0.052, 0.042, 0.05, 0.03])
    ex, ey = unit(0.85, 0.5, 0), unit(-0.5, 0.85, 0)
    for j in range(5):                                       # five long curls wound about one another
        th = 2 * math.pi * j / 5 + q * 2 * math.pi * 0.9
        L = S + (wide * np.cos(th))[:, None] * ex + (wide * np.sin(th))[:, None] * ey * 0.85
        e = (33, 30, 32, 29, 31)[j]
        c.lock(L[:e:2], [0.02, 0.034, 0.044, 0.05, 0.05, 0.044, 0.044, 0.046, 0.04, 0.024], 0, e / 33, ripple=0.13, waves=6)
    for P, r in (([(0.18, 0.57, 0.6), (0.23, 0.6, 0.555), (0.262, 0.615, 0.565), (0.262, 0.615, 0.6), (0.238, 0.6, 0.605)], 0.034), ([(0.17, 0.56, 0.36), (0.225, 0.595, 0.315), (0.262, 0.615, 0.325), (0.262, 0.615, 0.36)], 0.034),
                 ([(0.14, 0.54, 0.17), (0.185, 0.56, 0.115), (0.23, 0.585, 0.105), (0.258, 0.6, 0.13), (0.245, 0.59, 0.16)], 0.034), ([(0.08, 0.5, 0.35), (0.06, 0.49, 0.28), (0.075, 0.5, 0.235)], 0.03)):
        c.wisp(P, r)
    V, F = c.shape(k)
    m.tint(k, "tail", (V, F), c.colours(V, TONE, CROWN, SHADE), "tail")
    t = m.tree_of((V, F))
    for i, (p, look, s) in enumerate((((0.13, 0.52, 0.66), m.FRONT, 0.028), ((0.15, 0.54, 0.45), m.FRONT, 0.022), ((0.1, 0.5, 0.7), m.BACK, 0.028), ((0.14, 0.54, 0.5), m.BACK, 0.03), ((0.15, 0.54, 0.26), m.BACK, 0.024))):
        m.star(k, f"tstar{i}", t, p, look, s, STARC, "tail")
    for i in range(16):
        u = rs.rand(); p = np.array([0.13, 0.53, 0.7 - 0.55 * u]) + rs.uniform(-0.055, 0.055, 3)
        m.star(k, f"tdot{i}", t, p, m.FRONT if i % 2 else m.BACK, rs.choice([0.0095, 0.013]), STARC, "tail", dot=True)


def drift(P, puffs):
    """How deep a place lies in a drift of the nebula: puffs are (y, z, reach along, reach across, tilt in degrees), their
    edges ragged, the same on both flanks but for a wander that is not."""
    x, y, z = P.T; best = np.full(len(P), -1.0)
    n = 0.2 * np.sin(31 * y + 19 * z + 7 * x) + 0.14 * np.sin(53 * z - 37 * y + 11 * x + 1.0) + 0.1 * np.sin(71 * y + 43 * z)
    for cy, cz, a, b, w in puffs:
        w = math.radians(w); u, v = (y - cy) * math.cos(w) + (z - cz) * math.sin(w), (z - cz) * math.cos(w) - (y - cy) * math.sin(w)
        best = np.maximum(best, 1 - np.hypot(u / a, v / b) + n)
    return best


DRIFTS = ((-0.05, 0.62, 0.22, 0.1, 28), (0.14, 0.7, 0.16, 0.07, -12), (-0.3, 0.6, 0.08, 0.14, 20), (0.24, 0.52, 0.09, 0.12, 40), (0.36, 0.7, 0.12, 0.08, 0), (-0.27, 0.78, 0.13, 0.08, 40), (0.05, 0.5, 0.13, 0.05, 10))
HAZES = ((0.06, 0.6, 0.12, 0.07, -30), (0.28, 0.66, 0.11, 0.08, 20), (0.37, 0.58, 0.13, 0.15, 0), (-0.17, 0.54, 0.09, 0.11, 60), (-0.2, 0.72, 0.1, 0.06, 0), (-0.38, 0.52, 0.07, 0.1, 0))


def skin(P, C):
    x, y, z = P.T
    C = np.tile(srgb(SKY), (len(P), 1))
    C = mix(C, SKYD, smoothstep(0.52, 0.42, z) * 0.9)
    body = smoothstep(0.42, 0.5, z)
    d = drift(P, DRIFTS)
    C = mix(C, BLUE, smoothstep(0.0, 0.5, d) * body * 0.95)
    C = mix(C, HAZE, smoothstep(0.05, 0.55, drift(P, HAZES)) * body * 0.85)
    C = mix(C, "#5E68A8", smoothstep(0.55, 0.95, d) * body * 0.75)
    C = mix(C, INK, smoothstep(0.43, 0.3, z))
    q = (P - HEAD.o) @ HEAD.M / HEAD.s
    f = smoothstep(0.075, -0.015, q[:, 1]) * (q[:, 2] > -0.125) * (np.abs(q[:, 0]) < 0.16)
    C = mix(C, FACE, f); C = mix(C, INK, f * smoothstep(-0.02, -0.08, q[:, 2]) * 0.8)
    C = mix(C, MUZZLE, f * smoothstep(-0.19, -0.24, q[:, 1]) * smoothstep(-0.05, -0.02, q[:, 2]))
    return mix(C, "#3D4469", f * smoothstep(0.035, 0.055, q[:, 2]) * smoothstep(-0.2, -0.13, q[:, 1]) * 0.7)


def add_stars(k, tree):
    rs = np.random.RandomState(47)
    def radial(y, a):
        return np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]), (0, y, 0.6)
    big = ((0.05, 66, 0.03), (-0.17, 62, 0.024), (0.17, 88, 0.024), (-0.04, 104, 0.02), (0.02, -58, 0.03), (-0.15, -84, 0.024), (0.24, -70, 0.028), (0.14, -36, 0.02))
    for i, (y, a, s) in enumerate(big):                      # the great ones face the eye that will see them
        d, c = radial(y, a); m.star(k, f"star{i}", tree, np.array(c) + d * 0.12, m.FRONT if a > 0 else m.BACK, s, STARC, "body", lift=0.012)
    for i in range(46):
        y, a = rs.uniform(-0.3, 0.33), rs.uniform(18, 116) * (1 if i % 2 else -1)
        d, c = radial(y, a); m.star(k, f"dot{i}", tree, c, d, rs.choice([0.0075, 0.0105, 0.0135], p=[0.45, 0.35, 0.2]), STARC if i % 3 else "#B9C2F2", "body", lift=0.006, dot=True)
    for i, (x, z, s) in enumerate(((0.1, 0.6, 0.022), (0.03, 0.52, 0.012), (0.14, 0.52, 0.012), (0.17, 0.66, 0.014), (0.07, 0.47, 0.011), (-0.03, 0.47, 0.014), (0.15, 0.6, 0.011))):
        m.star(k, f"breast{i}", tree, (x, -0.2, z), unit(x * 3, -1, 0.05), s, STARC, "body", lift=0.007, dot=s < 0.016)



def miezila(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_head(k)
    add_stars(k, m.tree_of(k._fuse(0.009, 4)))
    add_clouds(k)
    m.build(k, skin=skin, voxel=0.0095, smooth=4, band=0.01, wband=0.06)

    # the eyes, never open: a lid drawn in silver and a fainter line beneath it that runs on over the cheek
    P, F, _ = k.surfaces[k.name]; tree = m.tree_of((P, F))
    SI, FA = "#F0F4FF", "#939FD2"
    LINES = {"Open": (((-0.95, 0.12), (-0.5, -0.2), (0.0, -0.28), (0.5, -0.08), (0.95, 0.38)), ((-1.0, -0.62), (-0.5, -0.72), (0.0, -0.8), (0.5, -0.55), (1.05, -0.62))),
             "Squeeze": (((-0.8, 0.0), (-0.5, 0.06), (-0.15, 0.18), (0.3, 0.36), (0.8, 0.55)), ((-0.8, -0.02), (-0.5, -0.12), (-0.15, -0.22), (0.3, -0.36), (0.75, -0.5))),
             "Fierce": (((-0.95, -0.5), (-0.4, -0.18), (0.2, 0.2), (0.9, 0.55)), ((-0.8, -0.95), (-0.3, -0.7), (0.3, -0.4), (0.95, -0.25))),
             "Smile": (((-0.9, -0.4), (-0.5, 0.0), (0.0, 0.18), (0.5, 0.05), (0.9, -0.3)), ((-0.6, -0.75), (-0.4, -0.67), (-0.1, -0.61), (0.2, -0.62), (0.6, -0.78)))}
    LINES["Shut"] = LINES["Open"]
    def eyes(state):
        top, low = LINES[state]
        fat = 0.0082
        m.brow(k, HEAD, tree, EYE, NRM, top, HALF, [0.004 if state == "Squeeze" else 0.0015] + [fat] * (len(top) - 2) + [0.0015], SI, f=0.6, lift=0.0025, name="lid")
        w = fat if state == "Squeeze" else 0.0046
        m.brow(k, HEAD, tree, EYE, NRM, low, HALF, [0.004 if state == "Squeeze" else 0.001] + [w] * (len(low) - 2) + [0.001], SI if state == "Squeeze" else FA, f=0.6, lift=0.0025, name="under")
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    miezila(*args())
