# Borealeon (No. 2471 of our own, grown from Glaceon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/borealeon.py -- <the export's Borealeon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2471-Borealeon.jpg): Glaceon grown into the polar night: its coat
# ice blue under a saddle of deep teal that runs down the nape and to a point on each shoulder, the diamonds of its fur
# become a collar of crystals about the breast and withers, the locks that hung by its ears become long pendants of cut
# ice, two to an ear, and an aurora, green running into blue, that rises off its back and streams away for its tail.
# One of the family of the eight: naiadeon.py's frame and eyes, dryadeon.py's ear and painted sheets. What a later lot
# may take: crystal (a hexagonal ice crystal whose faces each have a tone) and light (a lofted streamer of light, its
# colours flowing along it, the same on both faces).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, slab, frames, srgb, inside, smoothstep, unit, on_ell, spline, tri, polygon, outward, sibling, args

n8 = sibling("naiadeon")
dry = sibling("dryadeon")
Bird, ramp, lick, cutout, ear, seen = dry.Bird, dry.ramp, dry.lick, dry.cutout, dry.ear, dry.seen

COAT, UNDER, TEAL, TEAL2, BAND = "#C2E4EC", "#93C3D6", "#1D8099", "#176579", "#1C5669"
ICE = ("#D6F2FB", "#98D0EC", "#6CAAD8", "#4A82B8")
PANE, PANE2, RIMICE = "#8CCBE8", "#C4EDF7", "#DDF6FA"
INK, NOSE, LID, SHADOW = "#12283C", "#2F4C62", "#A4D2DE", "#86C6CE"
LIGHTS = ("#6CA9D6", "#72C6D2", "#84E2BE", "#B4F8C8")

F = n8.Frame(leg_x=0.055, fore_y=-0.096, hind_y=0.153, back=0.36, belly=0.184, girth=0.074, head=(0, -0.196, 0.497), size=0.9, stout=0.78, snout=(1.08, 0.82, 0.98))
CAM = unit(0.52, -0.85, 0.17)
EYE_D = (0.6, -0.79, 0.07)


# ==== ice and light ===========================================================================================================
def crystal(b, name, p, d, n, L, w, bone, seed=0, thick=0.8, peak=0.62, mirror=False, tones=ICE, root=0.62, sink=0.18):
    """A crystal from p along d, L long: six-sided, w wide at its shoulder (peak of the way along), narrower at its root,
    its point off the middle; each face has a tone of its own, lightest where it looks along n and up."""
    p, d = np.array(p, float), unit(*d); n = np.array(n, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n); rs = np.random.RandomState(seed); P = []
    p = p - d * L * sink; L = L * (1 + sink)
    for t, g in ((0.0, root), (peak, 1.0)):
        for i in range(6):
            a = math.pi / 3 * (i + 0.5); j = 1 + rs.uniform(-0.1, 0.1)
            P.append(p + d * L * (t + (rs.uniform(-0.07, 0.07) if t else 0)) + (x * math.cos(a) + n * math.sin(a) * thick) * w / 2 * g * j)
    P.append(p + d * L + (x * rs.uniform(-0.12, 0.12) + n * rs.uniform(-0.05, 0.1)) * w)
    V, Fc = hull(P, merge=1); C = np.zeros((len(V), 3))
    for i, f in enumerate(Fc):
        m = sum(np.cross(V[f[q]] - V[f[0]], V[f[q + 1]] - V[f[0]]) for q in range(1, len(f) - 1)); m = m / max(np.linalg.norm(m), 1e-12)
        l = 0.5 * (m @ n) + 0.35 * m[2] + 0.2 * (m @ x) + rs.uniform(-0.18, 0.18)
        C[f] = ramp([0.5 - 0.55 * l], [(0, tones[0]), (0.33, tones[1]), (0.72, tones[2]), (1, tones[3])])[0]
        far = (V[f] - p) @ d / L; C[f] = np.clip(C[f] * (0.93 + 0.14 * far)[:, None], 0, 1)
    b.add(name, (V, Fc), None, bone, tint=C, fuse=False, mirror=mirror, surface="shell")


def light(b, name, pts, wide, bone, tones=LIGHTS, thick=0.3, face=CAM, seed=0.0, n=46, na=26, streaks=2.2, most=0.03):
    """A streamer of light: a soft lens lofted along pts, wide its half width there, whose colours flow along it in long
    streaks from blue at its edges to pale green within. It lights itself."""
    L = spline(pts, n=n); T, A, B = frames(L, face=face); t = np.linspace(0, 1, n); w = np.maximum(np.interp(t, np.linspace(0, 1, len(wide)), wide), 0.0008)
    a = np.linspace(0, 2 * math.pi, na, endpoint=False); h = np.minimum(w * thick, most)
    V = (L[:, None] + A[:, None] * (np.cos(a)[None] * w[:, None])[..., None] + B[:, None] * (np.sin(a)[None] * h[:, None])[..., None]).reshape(-1, 3)
    Fc = [[i * na + j, i * na + (j + 1) % na, i * na + na + (j + 1) % na, i * na + na + j] for i in range(n - 1) for j in range(na)]
    Fc += [list(range(na))[::-1], [(n - 1) * na + j for j in range(na)]]
    u = np.tile(np.cos(a), n); s = np.repeat(t, na)
    side = np.tile(np.sin(a), n)                                                        # its two faces are not each other's mirror
    q = np.sin(streaks * math.pi * (u + 0.42 * np.sin(4.6 * s + seed) + 0.2 * np.sin(10.5 * s + 2 * seed + 0.8 * side)) + seed) + 0.75 * np.sin(1.3 * math.pi * u - 6.3 * s + 1.7 * seed) + 0.45 * np.sin(13 * s + 4.0 * u + seed)
    q = np.clip(0.5 + 0.27 * q - 0.4 * np.abs(u) ** 5, 0, 1)
    b.add(name, outward((V, Fc)), None, bone, tint=ramp(q, [(0, tones[0]), (0.34, tones[1]), (0.68, tones[2]), (1, tones[3])]), glow=(0.3, 0.6, 0.45), fuse=False, surface="skin")


# ==== the body =================================================================================================================
LOW = [(-0.2, 0.5), (-0.165, 0.33), (-0.142, 0.262), (-0.122, 0.235), (-0.112, 0.212), (-0.098, 0.178), (-0.082, 0.232), (-0.068, 0.25), (-0.064, 0.24), (-0.044, 0.272), (-0.036, 0.264), (0.0, 0.298),
       (0.008, 0.288), (0.045, 0.312), (0.1, 0.32), (0.128, 0.31), (0.14, 0.298), (0.146, 0.312), (0.178, 0.296), (0.19, 0.27), (0.2, 0.3), (0.26, 0.32)]


def add_coat(b):
    k = b.k; body = ["chest", "middle", "rump", "neck", "shoulder", "thigh", "leg"]
    k.paint(lambda P: 0.8 * inside(P[:, 2] - F.belly - 0.03, 0.025) * inside(np.abs(P[:, 0]) - 0.07, 0.01) * (P[:, 1] > -0.12), UNDER, on=["middle", "chest"])
    nape = lambda P: P[:, 1] + 0.075 + 0.66 * (P[:, 2] - 0.31)                          # behind the neck's own line
    k.paint(lambda P: inside(np.interp(P[:, 1], *zip(*LOW)) - P[:, 2], 0.0045) * inside(P[:, 2] - 0.375, 0.004) * inside(-0.128 - P[:, 1], 0.006), TEAL, on=body)
    k.paint(lambda P: inside(-nape(P) - 0.003 + 0.006 * tri(P[:, 2] * 16), 0.005) * (P[:, 2] > 0.355) * inside(P[:, 2] - 0.512 + 0.9 * np.abs(P[:, 0]) - 0.01 * tri(P[:, 0] * 22), 0.005), TEAL, on=["neck", "chest", "head"])
    turn = lambda P: np.arctan2(P[:, 1] - np.where(P[:, 1] > 0.03, F.hind_y + 0.02, F.fore_y), np.abs(P[:, 0]) - F.leg_x) / (2 * math.pi)
    k.paint(lambda P: inside(P[:, 2] - 0.094 - 0.017 * tri(turn(P) * 4 + 0.35), 0.005) * inside(0.046 - P[:, 2], 0.0045), BAND, on=["leg", "paw", "hind", "hpaw"])
    for bone_y, dx in ((F.fore_y - 0.03, 0.0), (F.hind_y - 0.0, 0.0)):
        for n, z in (((0.5, -0.86, 0), 0.134),):
            k.decal((F.leg_x + 0.004 + 0.02 * n[0], bone_y + (0.02 if bone_y > 0 else 0.028) + 0.02 * n[1], z), unit(*n), (0.0085, 0.0155), BAND, eps=0.003, rings=5, segs=32, outline=polygon([(1, 0), (0, 1), (-1, 0), (0, -1)]), mirror=True)


def add_collar(b, tree):
    """The collar: crystals that fan from a line which climbs from the breast to the withers, and one great one in front."""
    rows = [(20, 0.318, 0.066, 0.036, 1.0, 0.0), (38, 0.33, 0.092, 0.041, 0.85, 0.15), (56, 0.342, 0.112, 0.046, 0.72, 0.4), (75, 0.352, 0.142, 0.053, 0.62, 0.75), (98, 0.362, 0.128, 0.05, 0.68, 0.95), (124, 0.372, 0.1, 0.043, 0.9, 1.0),
            (30, 0.292, 0.062, 0.034, -0.12, 0.05), (48, 0.3, 0.08, 0.037, 0.02, 0.2), (66, 0.31, 0.1, 0.041, 0.1, 0.5), (86, 0.324, 0.1, 0.039, 0.2, 0.9), (108, 0.338, 0.085, 0.036, 0.25, 1.1),
            (17, 0.27, 0.052, 0.029, -0.85, 0.0), (40, 0.275, 0.058, 0.029, -0.6, 0.15), (60, 0.285, 0.062, 0.03, -0.35, 0.45)]
    for i, (a, z, L, w, up, back) in enumerate(rows):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); y0 = -0.085
        h = tree.ray_cast(Vector(np.array([0, y0, z]) + d * 0.4), Vector(-d)); p, m = np.array(h[0]), unit(h[1][0], h[1][1], 0.0)
        side = np.array([-m[1], m[0], 0]); side = side * np.sign(side[1] + 1e-9)
        for s in (1, -1):
            c = np.array([s, 1, 1.0])
            way = m * (0.8 if up > 0.5 else 1.0) + np.array([0, 0, up]) + side * back * 0.62
            crystal(b, f"ice{i}{s}", p * c, way * c, (m * 0.5 + np.array([0, -0.3, 0.45 if up < 0.5 else 0.1])) * c, L, w, "body", seed=20 + i, thick=0.75)
    h = tree.ray_cast(Vector((0, -0.6, 0.3)), Vector((0, 1, 0))); p = np.array(h[0])
    crystal(b, "iceheart", p + (0, -0.006, -0.05), (0, -0.22, 1), (0, -1, 0.1), 0.098, 0.056, "body", seed=71, peak=0.6, root=0.16, thick=0.6, sink=0.0)
    for s in (1, -1):
        crystal(b, f"icedrop{s}", tree.ray_cast(Vector((0.028 * s, -0.6, 0.247)), Vector((0, 1, 0)))[0], (0.12 * s, -0.1, -1), (0, -1, 0), 0.036, 0.02, "body", seed=80 + s, peak=0.45, root=0.3, sink=0.3)


def add_aurora(b):
    # off the withers: a high streamer and a lower one, that leave the back and drift to its right
    light(b, "auroraA", [(0.0, -0.035, 0.372), (0.002, 0.005, 0.412), (0.012, 0.06, 0.462), (0.032, 0.115, 0.478), (0.056, 0.165, 0.452), (0.083, 0.215, 0.44), (0.112, 0.262, 0.424), (0.128, 0.292, 0.372)], [0.01, 0.032, 0.041, 0.043, 0.036, 0.032, 0.02, 0.001], "body", seed=0.4, thick=0.2)
    light(b, "auroraA2", [(0.03, 0.12, 0.462), (0.052, 0.17, 0.425), (0.08, 0.215, 0.405), (0.115, 0.255, 0.4), (0.145, 0.29, 0.415)], [0.012, 0.02, 0.018, 0.011, 0.0008], "body", seed=3.3, thick=0.25, n=24, na=16)
    light(b, "auroraB", [(0.0, -0.02, 0.35), (0.002, 0.03, 0.372), (0.008, 0.085, 0.392), (0.02, 0.135, 0.388), (0.045, 0.18, 0.365), (0.078, 0.225, 0.36), (0.112, 0.265, 0.33)], [0.01, 0.03, 0.036, 0.036, 0.032, 0.02, 0.001], "body", seed=2.1, thick=0.25, tones=("#5794C6", "#66B2D2", "#79DDBE", "#ABF6C8"))
    # the tail: all of it light, thick as the haunch where it leaves it, falling, and curling up at its end
    B_, Z = unit(0.62, 0.78, 0), np.array([0, 0, 1.0]); at = lambda a, z, o=0.0: np.array([0, 0.158, 0]) + B_ * a + Z * z + np.cross(B_, Z) * o
    S = [(-0.03, 0.335), (0.06, 0.33), (0.125, 0.265), (0.155, 0.19), (0.215, 0.135), (0.285, 0.15), (0.318, 0.225), (0.33, 0.3), (0.355, 0.375)]
    light(b, "tail", [at(*p) for p in S], [0.022, 0.046, 0.062, 0.066, 0.062, 0.056, 0.044, 0.025, 0.001], "tail", seed=1.2, thick=0.42, n=74, na=40, streaks=2.4, most=0.028)
    # streams that part from it and break its outline
    for i, (P, w, sd) in enumerate((([(0.07, 0.29), (0.085, 0.2), (0.075, 0.13), (0.1, 0.07)], 0.022, 0.2), ([(0.09, 0.27), (0.12, 0.17), (0.18, 0.1), (0.265, 0.085)], 0.024, 1.0), ([(0.17, 0.13), (0.245, 0.093), (0.315, 0.1), (0.355, 0.135)], 0.021, 2.4),
                                    ([(0.27, 0.13), (0.335, 0.165), (0.365, 0.225), (0.385, 0.245)], 0.021, 3.0), ([(0.31, 0.2), (0.355, 0.25), (0.37, 0.3), (0.4, 0.318)], 0.018, 0.7), ([(0.3, 0.19), (0.282, 0.24), (0.29, 0.285), (0.275, 0.325)], 0.017, 1.7),
                                    ([(0.05, 0.345), (0.12, 0.33), (0.165, 0.27), (0.2, 0.235), (0.245, 0.235)], 0.02, 2.8))):
        for o in (0.012, -0.012):
            light(b, f"stream{i}{'a' if o > 0 else 'b'}", [at(*p, o * 1.3) for p in P], [0.006, w, w * 0.72, 0.0008] if len(P) < 5 else [0.004, w * 0.9, w, w * 0.6, 0.0008], "tail", seed=sd, thick=0.45, n=22, na=14, streaks=1.5)


# ==== the head =================================================================================================================
def pendant(b, name, p, L, w, bone="ear{s}", face=(0.42, -0.9, 0.0)):
    """A long cut pendant of ice hung from p: a diamond, a framed pane with a chip within, two small drops, and a spike."""
    n = unit(*face); x = np.cross((0, 0, 1.0), n); z = np.array([0, 0, 1.0]); p = np.array(p, float)
    dia = lambda c, a, h, t, col, tag: b.add(name + tag, outward(hull([c + x * a, c - x * a, c + z * h, c - z * h, c + n * t, c - n * t], merge=1)), col, bone, fuse=False, mirror=True, surface="shell")
    dia(p - z * 0.013, w * 0.32, 0.016, w * 0.22, ICE[0], "top")
    c = p - z * (0.024 + L * 0.29); h = L * 0.29; c0 = c - n * 0.0
    O = lambda a, g: [(a, g - a * 0.9), (0, g), (-a, g - a * 0.9), (-a, -g + a * 0.9), (0, -g), (a, -g + a * 0.9)]
    b.add(name + "frame", outward(slab(O(w / 2, h), c0, x, z, 0.0125)), RIMICE, bone, fuse=False, mirror=True, surface="shell")
    V, Fc = outward(slab(O(w / 2 * 0.66, h * 0.88), c0, x, z, 0.0165)); t = np.clip(((V - c0) @ z) / h * 0.5 + 0.5, 0, 1)
    b.add(name + "pane", (V, Fc), None, bone, tint=ramp(t, [(0, "#5FA9D4"), (0.55, PANE), (1, PANE2)]), fuse=False, mirror=True, surface="shell")
    b.add(name + "glint", outward(slab([(-w * 0.3, -0.018), (w * 0.3, 0.004), (w * 0.3, 0.018), (-w * 0.3, -0.004)], c0 - z * h * 0.12, x, z, 0.0185)), "#E6FAFD", bone, fuse=False, mirror=True, surface="shell")
    e = c - z * h
    for s in (1, -1):
        dia(e + x * w * 0.44 * s + z * 0.002, w * 0.15, 0.0115, 0.0045, ICE[1], f"drop{s}")
    dia(e - z * L * 0.15, w * 0.24, L * 0.15, w * 0.17, ICE[0], "spike")


def add_head(b, tree):
    k, f, s = b.k, F, F.size; at = f.at
    k.add("nose", ell(at(0, -0.175, -0.018), (0.0165 * s, 0.0115 * s, 0.0125 * s), sub=3), NOSE, "head", fuse=False, surface="skin")
    n8.add_mouth(k, f, INK, wide=0.04, z=-0.052, smile=0.5)
    k.paint(lambda P: 0.7 * inside(P[:, 2] - f.H[2] + 0.052 * s, 0.01) * (P[:, 1] < f.H[1] + 0.02), UNDER, on=["head", "cheek", "muzzle"])
    # ears: a broad point, teal within, torn at the tip
    b.add("earroot", ell(at(0.055, 0.008, 0.05), (0.036, 0.024, 0.03)), COAT, "ear{s}", mirror=True)
    E = [at(0.052, 0.004, 0.04), at(0.082, 0.008, 0.09), at(0.112, 0.014, 0.135), at(0.137, 0.018, 0.182)]
    lin = lambda c, n: np.tile(srgb(c), (n, 1))
    def front(a, t):
        C = lin(COAT, len(a)); q = np.interp(t, [0, 0.2, 0.5, 0.8, 0.92], [0.76, 0.76, 0.7, 0.5, 0.0]); m = (np.abs(a) < q + 0.07 * tri(t * 7)) & (t < 0.9)
        C[m] = (ramp(t, [(0, TEAL2), (0.5, TEAL), (1, "#2C93AB")]))[m]; return C
    ear(b, E, [(0, 0.031), (0.16, 0.04), (0.4, 0.037), (0.65, 0.0245), (0.86, 0.0115), (1, 0.0045)], (0.34, -1, 0.1), 0.42, front, lambda a, t: ramp(t, [(0, COAT), (1, "#A9D6E2")]), thick=0.0105)
    for i, (d, L, x, z) in enumerate(((( 0.4, -0.1, 1), 0.042, 0.066, 0.07), ((1, 0.15, 0.5), 0.034, 0.092, 0.052), ((1, 0.2, -0.1), 0.036, 0.096, 0.02), ((1, 0.25, -0.6), 0.034, 0.093, -0.01))):
        p = at(x, -0.012, z); d = unit(*d)
        k.add(f"wisp{i}", lick([p - d * 0.01, p + d * L * 0.5, p + d * L], [0.0145, 0.0115, 0.0012], (0.4, -1, 0), 0.5), COAT, "ear{s}" if i < 2 else "head", fuse=False, mirror=True, surface="fur")
    # the brow's cut stones, and the points that crown it
    g = seen(tree, at(0, -0.08, 0.045), (0, -0.8, 0.6)); up = np.array([0, 0.6, 0.8]); out = np.array([0, -0.8, 0.6])
    def gem(nm, u, v, w, h, m, col):
        c = g(np.array([u]), np.array([v]), np.array([0.0]))[0]; x = np.array([1.0, 0, 0])
        V, Fc = hull([c + x * w, c - x * w, c + up * h, c - up * h, c + out * 0.009 + up * h * 0.1, c - out * 0.008], merge=1)
        C = np.concatenate([np.tile(srgb(ICE[j]), (len(q), 1)) for j, q in zip((0, 1, 2, 3, 1, 2, 0, 3), Fc)]); b.add(nm, (V, Fc), None, "head", tint=C, fuse=False, mirror=m, surface="shell")
    gem("browstone", 0.0, -0.004, 0.0155, 0.026, False, ICE[1])
    gem("sidestone", 0.031, -0.006, 0.0085, 0.0145, True, ICE[1])
    for i, (x, y, z, L, w, d) in enumerate(((0.021, -0.055, 0.074, 0.032, 0.016, (0.12, -0.12, 1)), (0.043, -0.035, 0.074, 0.043, 0.02, (0.25, 0.0, 1)))):
        crystal(b, f"crown{i}", at(x, y, z), d, (0.2, -1, 0.1), L, w, "head", seed=90 + i, mirror=True)
    pendant(b, "pendA", at(0.142, -0.002, 0.118), 0.165, 0.031)
    pendant(b, "pendB", at(0.103, -0.02, 0.052), 0.175, 0.033, bone="head")


def look(u, v):
    """An ice-blue eye: paler low in it, a slit, one glint."""
    C = np.tile(srgb("#4C86B8"), (len(u), 1))
    C[v < -0.18 + 0.2 * u * u] = srgb("#93C8E4")
    C[np.hypot(u / 0.98, (v + 0.02) / 0.92) > 0.86] = srgb("#1F4468")
    C[np.hypot(u / 0.2, (v - 0.02) / 0.66) < 1] = srgb("#0C1B30")
    C[np.hypot((u + 0.3) / 0.19, (v - 0.32) / 0.21) < 1] = (1, 1, 1)
    return C


def borealeon(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    n8.add_trunk(k, F, COAT)
    n8.add_paws(k, F, COAT, NOSE, claws=False)
    n8.add_head(k, F, COAT)
    add_coat(b)
    tree = b.skin(0.0062)
    dry.toes(b, tree, F, "#4F8298")
    add_collar(b, tree)
    add_aurora(b)
    add_head(b, tree)
    b.build(voxel=0.0062, smooth=4, band=0.006, wband=0.04)
    def shade(state):
        """The soft teal over each open eye, drawn out to a wing."""
        if state in ("Open", "Fierce"):
            k.decal(on_ell(F.H, F.HR, EYE_D)[0] + np.array((0.004, 0, 0.004)), unit(*EYE_D), (0.047 * F.size, 0.036 * F.size), SHADOW, eps=0.0022, rings=10, segs=60, mirror=True, mirror_outline=True, outline=polygon(n8.ALMOND))
    n8.family_eyes(k, F, look, COAT, INK, half=(0.034, 0.0275), d=EYE_D, rimwide=1.2, line=0.15, also=shade)
    k.export(out)


if __name__ == "__main__":
    borealeon(*args())
