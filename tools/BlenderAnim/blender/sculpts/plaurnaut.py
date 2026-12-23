# Plaurnaut, the floating reed island (Carpathia No. 10124), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/plaurnaut.py -- <the export's Plaurnaut.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10124-Plaurnaut.jpg) and its brief (CP-dex-1-plateau.md, 124): a
# plaur, one of the delta's drifting islands, grown awake. A long low hull of woven roots, thick cords plaited round its rim
# and thin ones wound under it, their torn ends hanging in the air; at its bow a broad toad's face in the wood, with mossy
# scowling brows, turquoise eyes and a wide closed mouth. On its back a garden: a pool with lily pads and lilies, banks of
# reeds and bulrushes, a crooked willow in full fall, and the birds that ride along.
#
# The island is turned some 10 degrees so that both game cameras see it at a slant, and its face looks 14 degrees back
# toward the viewer (fa), so that both eyes show. pic()
# takes a place off the picture. Plaurel (plaurel.py) is its young; nothing of its script is used here. The moss, fronds and
# drawn lines are minisaur.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, frames, outward, sibling, args

y = sibling("minisaur")
m, mix, ramp, tint, met, FRONT, E = y.m, y.mix, y.ramp, y.tint, y.met, y.FRONT, y.E

PAL = dict(root="#6B5E43", rootl="#8F7F5A", rootd="#3E3423", dark="#2C2518", face="#776A48", facel="#93845B", faced="#4C4029", ink="#221B12",
           moss="#61772C", mossl="#83983B", mossd="#3D4E1E", fern="#4E7A3A", fernd="#33552A", eye="#5CEBD4", eyel="#E4FFFA", eyed="#1FA898",
           water="#71858A", waterl="#A9BEBC", waterd="#4E5F60", pad="#7FA04A", padd="#56762F", lily="#FBDDE4", lilyd="#EE93B2", heart="#F6C34C",
           reed="#3F7038", reedl="#649446", reedd="#28502A", tail="#7A4E2C", taild="#54331C", stalk="#7E8A48", trunk="#7F6A4C", trunkd="#554530", trunkl="#A08A66",
           willow="#A3A84A", willowl="#C6C768", willowd="#75823A", beak="#E8A23C")
U, PX0, TURN = 0.00112, 540, 10.0
_t = math.radians(TURN); FWD, SIDE = np.array([-math.sin(_t), -math.cos(_t), 0]), np.array([math.cos(_t), -math.sin(_t), 0])
CAM = unit(0.52, -0.85, 0); LEN, WID = 0.5, 0.37                                         # half the raft's length and width
PROF = ((0.27, 0.0), (0.285, 0.42), (0.322, 0.7), (0.38, 0.88), (0.45, 0.975), (0.52, 1.0), (0.56, 0.965))      # (z, how wide)


def at(x, d, z):
    """x to the raft's left (the viewer's right), d toward its bow, z up."""
    return SIDE * x + FWD * d + np.array([0, 0, z])


_f = math.radians(15.0); FACE, FSIDE = FWD * math.cos(_f) + SIDE * math.sin(_f), SIDE * math.cos(_f) - FWD * math.sin(_f)


def fa(x, d, z):
    """A place on the face, which is turned toward the viewer about a place 0.22 behind the bow."""
    return FWD * 0.28 + FSIDE * x + FACE * (d - 0.28) + np.array([0, 0, z])


def rise(p):
    """The garden's ground: a low dome, so that pools and pads show to both cameras."""
    p = np.asarray(p, float); r = np.hypot(p @ SIDE / WID, p @ FWD / LEN); return 0.546 + 0.05 * (1 - np.minimum(r / 0.95, 1.0) ** 2)


def pic(px, py, depth=0.0):
    return E * (px - PX0) * U + CAM * depth + np.array([0, 0, 0.113 + (945 - py) * U + 0.17 * depth])


def hull(a, z, off=0.0):
    """On the hull: a degrees round from the bow (+ to the viewer's right), z up, off clear of it."""
    a = math.radians(a); w = np.interp(z, [p[0] for p in PROF], [p[1] for p in PROF]); s, c = math.sin(a), math.cos(a)
    n = unit(s / WID, c / LEN, 0); return at(WID * w * s + n[0] * off, LEN * w * c + n[1] * off, z - (0.6 * off if z < 0.36 else 0))


NOD, HOLD = 0.4, 0.9


def bow(P):
    """How much of a point goes with the head's bone: the bow, all of it, so that no cord parts from the
    face; under half, or the garden's edge comes down over the eyes when it nods."""
    return NOD * smoothstep(0.2, 0.42, (np.asarray(P) @ FWD)) * smoothstep(0.7, 0.6, np.asarray(P)[:, 2])


def ride(P):
    q = bow(P); return {"head": q, "body": 1 - q}


class Pile:
    """Loose shapes with a colour at each point, gathered into one piece."""
    def __init__(self): self.S, self.C = [], []
    def add(self, shape, C): self.S.append(shape); self.C.append(np.asarray(C, float))
    def put(self, k, name, bone, **kw):
        if bone == "head": kw["share"] = lambda P: {"head": np.full(len(P), NOD), "body": np.full(len(P), 1 - NOD)}
        tint(k, name, m.join(self.S), np.vstack(self.C), bone, **kw)


def cord(pile, pts, radii, pal, seg=8, per=5, shade=0.0, moss=0.0, seed=0, base="root"):
    """A root: lit along its top, dark under, a grain down it, here and there moss on its back."""
    P = spline(pts, per=per); n = len(P); q = np.linspace(0, 1, n); R = np.interp(q, np.linspace(0, 1, len(radii)), radii) * (1 + 0.06 * np.sin(q * 23 + seed))
    T, A, B = frames(P); th = np.linspace(0, 2 * math.pi, seg, endpoint=False); N = np.cos(th)[None, :, None] * A[:, None] + np.sin(th)[None, :, None] * B[:, None]
    V = np.vstack([(P[:, None] + N * R[:, None, None]).reshape(-1, 3), P[0] - T[0] * R[0] * 0.6, P[-1] + T[-1] * R[-1]]); N = np.vstack([N.reshape(-1, 3), -T[0], T[-1]])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    h = N[:, 2]; C = ramp(h, [(-0.8, pal[base + "d"]), (0.0, pal[base]), (0.85, pal[base + "l"])]); C = mix(C, pal["dark"], np.full(len(C), shade))
    if moss:
        s = np.concatenate([np.repeat(q, seg), [0, 1]]); C = mix(C, pal["moss"], smoothstep(0.25, 0.5, h) * smoothstep(1 - moss - 0.1, 1.05 - moss, 0.5 + 0.5 * np.sin(s * 11 + seed * 2.1)))
    V, F = outward((V, F)); pile.add((V, F), C)


# ==== the hull and its cords =======================================================================================================
def add_hull(k, pal):
    seg = 64; q = [(0, 0.0), (0, 0.25), (0, 0.5), (0, 0.72), (0, 0.92)] + list(PROF[::-1]); V, F = [], []
    for z, w in q[1:-1]: V += [hull(a, z) if z else (lambda p: p + (0, 0, rise(p)))(at(WID * w * math.sin(math.radians(a)), LEN * w * math.cos(math.radians(a)), 0)) for a in np.arange(seg) * 360 / seg]
    n = len(q) - 2; V += [at(0, 0, 0.596), at(0, 0, 0.268)]
    F = [[r * seg + j, r * seg + (j + 1) % seg, (r + 1) * seg + (j + 1) % seg, (r + 1) * seg + j] for r in range(n - 1) for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    k.add("hull", outward((np.array(V), F)), pal["root"], "body")
    k.add("mound", ell(pic(655, 425, -0.17) - (0, 0, 0.055), (0.12, 0.1, 0.06)), pal["moss"], "body")
    # the face: a broad toad's, flat over the mouth
    e = lambda n, x, d, z, r, c="face": k.add(n, ell(fa(x, d, z), r, rot=(0, 0, 5.0)), pal[c], "head")
    e("skull", 0, 0.4, 0.47, (0.215, 0.145, 0.095)); e("muzzle", 0, 0.475, 0.462, (0.15, 0.1, 0.05)); e("jaw", 0, 0.45, 0.392, (0.2, 0.115, 0.056)); e("snout", 0, 0.535, 0.476, (0.07, 0.05, 0.034))
    for s in (1, -1):
        e(f"cheek{s}", 0.16 * s, 0.42, 0.45, (0.065, 0.075, 0.05)); e(f"socket{s}", 0.112 * s, 0.468, 0.507, (0.055, 0.05, 0.044)); e(f"lip{s}", 0.095 * s, 0.485, 0.42, (0.095, 0.07, 0.022))


def hull_skin(pal):
    def f(P, C):
        X, D, z = P @ SIDE, P @ FWD, P[:, 2]; fx, fd = (P - FWD * 0.28) @ FSIDE, (P - FWD * 0.28) @ FACE + 0.28; a = np.arctan2(X / WID, D / LEN); r = np.hypot(X / WID, D / LEN)
        top = smoothstep(0.535, 0.545, z) * (r < 0.97)
        wood = np.tile(srgb(pal["rootd"]), (len(P), 1)); g = np.sin(a * 26 + 9 * np.sin(z * 30 + a * 2)) ; wood = mix(wood, pal["dark"], smoothstep(-0.1, 0.7, g) * 0.8); wood = mix(wood, pal["root"], smoothstep(0.6, 1.0, -g) * 0.6)
        ground = np.tile(srgb(pal["moss"]), (len(P), 1)); n = np.sin(X * 60 + 3 * np.sin(D * 41)) * np.sin(D * 55 + 2 * np.sin(X * 37)); ground = mix(ground, pal["mossl"], smoothstep(0.2, 0.8, n)); ground = mix(ground, pal["mossd"], smoothstep(0.2, 0.8, -n) * 0.45)
        face = np.tile(srgb(pal["face"]), (len(P), 1)); face = mix(face, pal["facel"], smoothstep(0.03, 0.0, np.abs(z - 0.478)) * smoothstep(0.09, 0.03, np.abs(fx)) * 0.8)
        gr = np.sin(z * 120 + 5 * np.sin(fx * 17) + 40 * np.abs(fx) * 0.6); face = mix(face, pal["faced"], smoothstep(0.7, 1.0, gr) * smoothstep(0.05, 0.12, np.abs(fx)) * 0.55)
        e = np.hypot((np.abs(fx) - 0.112) / 0.056, (z - 0.503) / 0.043); face = mix(face, pal["dark"], smoothstep(1.05, 0.72, e) * 0.9)
        face = mix(face, pal["faced"], smoothstep(0.375, 0.345, z) * 0.9); face = mix(face, pal["faced"], smoothstep(0.17, 0.215, np.abs(fx)) * 0.6)
        isf = smoothstep(0.37, 0.43, fd) * smoothstep(0.235, 0.205, np.abs(fx)) * smoothstep(0.335, 0.355, z) * smoothstep(0.575, 0.55, z)
        out = mix(wood, ground, top); return mix(out, face, isf)
    return f


def free(a, z):
    """Whether a cord may run here: not over the face."""
    a = abs((a - 11 + 180) % 360 - 180); return a > 42 or z > 0.553 + 0.0006 * a or z < 0.35


def add_cords(k, pal):
    rs = np.random.RandomState(12); L = Pile()
    # the plait of the rim: long cords that rise and sink across one another
    for i in range(19):
        a0, span = 54 + i * 47.0 % 300 + rs.uniform(-6, 6), rs.uniform(70, 135); z0, amp, ph = 0.548 - 0.105 * ((i * 0.382) % 1), rs.uniform(0.02, 0.04), rs.uniform(0, 6.28); n = 11; pts, rad = [], []
        for j in range(n):
            a = a0 + span * j / (n - 1); z = z0 + amp * math.sin(ph + j * 0.95); z = min(z, 0.575); end = min(j, n - 1 - j)
            if not free(a, z): z = max(z, 0.585)
            pts.append(hull(a, min(z, 0.56), 0.006 + 0.02 * (0.5 + 0.5 * math.sin(ph + j * 1.7 + i)) - (0.03 if end == 0 else 0)) + (0, 0, max(z - 0.56, 0)))
            rad.append((0.0165 + 0.0075 * ((i * 0.618) % 1)) * (0.62 if end == 0 else 0.9 if end == 1 else 1))
        cord(L, pts, rad, pal, seg=7, per=3, moss=0.42 if i % 3 == 0 else 0.2 if i % 3 == 1 else 0, seed=i)
    # the rim itself, all the way round, two strands
    for i, (dz, off) in enumerate(((0.0, 0.0), (0.012, -0.022))):
        n = 34; pts = [hull(j * 360 / n + 62, 0.556, off + 0.008 * math.sin(j * 1.9 + i * 3)) + (0, 0, dz + 0.009 * math.sin(j * 1.3 + i * 2.5)) for j in range(n * 1 - 9)]
        cord(L, pts, [0.012, 0.021, 0.0225, 0.019, 0.022, 0.012], pal, seg=7, per=3, moss=0.5, seed=30 + i)
    # thinner ones wound round the bilge
    for i in range(20):
        a0, span, n = i * 47.0 % 360 + rs.uniform(-8, 8), rs.uniform(60, 120) * (-1) ** i, 8; z0, z1 = rs.uniform(0.42, 0.47), rs.uniform(0.3, 0.36); pts = []
        for j in range(n):
            q = j / (n - 1); a = a0 + span * q; z = z0 + (z1 - z0) * q + 0.018 * math.sin(j * 1.4 + i)
            if not free(a, z): z = min(z, 0.343)
            pts.append(hull(a, z, 0.004 + 0.007 * math.sin(j * 1.9 + i) - (0.02 if j in (0, n - 1) else 0)))
        cord(L, pts, [0.007, 0.0125, 0.0115, 0.006], pal, seg=6, per=3, shade=0.22, seed=i)
    tint(k, "cords", m.join(L.S), np.vstack(L.C), "body", share=ride)


def add_hanging(k, pal):
    """The torn ends that hang under it: each wanders down and forks once or twice."""
    rs = np.random.RandomState(5); L = Pile()
    for i in range(31):
        a = i * 360 / 31 + rs.uniform(-4, 4); z = rs.uniform(0.33, 0.43); face = abs((a - 11 + 180) % 360 - 180) < 40
        if face: z = rs.uniform(0.32, 0.345)
        deep = 0.62 + 0.38 * math.cos(math.radians(a * 2 + 20)) ** 2; end = max(0.113, z - rs.uniform(0.16, 0.27) * deep); p = hull(a, z, -0.006); o = hull(a, 0.5, 0.03) - hull(a, 0.5); o = o / np.linalg.norm(o); s = np.cross((0, 0, 1.0), o); w = rs.uniform(0.6, 1.3) * (-1) ** i
        pts = [p, p + o * 0.022 + (0, 0, -0.025)]; n = 5
        for j in range(1, n + 1):
            q = j / n; pts.append(p + o * (0.028 - 0.03 * q * (0 if face else 1)) + s * w * (0.017 * math.sin(j * 2.1 + i) + 0.012 * q) + np.array([0, 0, -0.025 + (end + 0.025 - z) * q]))
        r = rs.uniform(0.0105, 0.0145); cord(L, pts, [r, r * 0.95, r * 0.75, r * 0.58, 0.004], pal, seg=6, per=3, seed=i, shade=0.1)
        for f, e in ((3, 1), (4, -1))[:1 + i % 2]:
            b = pts[f]; g = max(end + 0.004, 0.117); h = max(b[2] - g, 0.03) * rs.uniform(0.55, 0.95)
            cord(L, [b, b + s * e * 0.016 + o * 0.004 - (0, 0, h * 0.35), b + s * e * 0.022 - (0, 0, h * 0.7), b + s * e * 0.036 - (0, 0, h)], [r * 0.6, r * 0.5, 0.004, 0.003], pal, seg=5, per=3, seed=i, shade=0.1)
    # and a few that stand out at the bow and the stern
    for i, (a, z) in enumerate(((-40, 0.5), (-52, 0.45), (-66, 0.48), (142, 0.5), (128, 0.46), (160, 0.44), (60, 0.44), (-120, 0.46))):
        p = hull(a, z, -0.004); o = hull(a, 0.5, 0.03) - hull(a, 0.5); o = o / np.linalg.norm(o); q = 1 if a > 0 else -1; s = np.cross((0, 0, 1.0), o) * q
        cord(L, [p, p + o * 0.03, p + o * 0.052 + s * 0.01 - (0, 0, 0.012), p + o * 0.06 + s * 0.014 - (0, 0, 0.05), p + o * 0.078 + s * 0.006 - (0, 0, 0.082)], [0.011, 0.01, 0.0075, 0.0055, 0.003], pal, seg=6, per=4, seed=i)
        b = p + o * 0.052 + s * 0.01 - (0, 0, 0.012); cord(L, [b, b + o * 0.025 + (0, 0, 0.002), b + o * 0.044 - (0, 0, 0.014)], [0.007, 0.005, 0.003], pal, seg=5, per=3, seed=i)
    tint(k, "roots", m.join(L.S), np.vstack(L.C), "body", share=ride)


def add_face(k, tree, pal):
    L = Pile()
    for s in (1, -1):
        # the brow: a thick root from over the nose, out over the eye and away along the rim, and a second over it
        cord(L, [fa(s * 0.018, 0.535, 0.492), fa(s * 0.036, 0.548, 0.517), fa(s * 0.08, 0.545, 0.541), fa(s * 0.135, 0.52, 0.549), fa(s * 0.185, 0.47, 0.538), fa(s * 0.235, 0.4, 0.517), fa(s * 0.285, 0.3, 0.522), fa(s * 0.31, 0.24, 0.5)], [0.011, 0.02, 0.026, 0.026, 0.023, 0.02, 0.017, 0.01], pal, seg=9, per=5, seed=s)
        cord(L, [fa(s * 0.012, 0.5, 0.53), fa(s * 0.03, 0.505, 0.562), fa(s * 0.085, 0.49, 0.585), fa(s * 0.15, 0.455, 0.58), fa(s * 0.215, 0.39, 0.555), fa(s * 0.27, 0.3, 0.56), fa(s * 0.3, 0.2, 0.548)], [0.012, 0.019, 0.022, 0.021, 0.02, 0.017, 0.01], pal, seg=8, per=5, moss=0.4, seed=4 + s)
        # the bags of the eye, the fold from the nose round the corner of the mouth, and the root under the chin
        cord(L, [fa(s * 0.062, 0.532, 0.486), fa(s * 0.095, 0.53, 0.468), fa(s * 0.14, 0.512, 0.467), fa(s * 0.18, 0.47, 0.485)], [0.004, 0.0085, 0.0085, 0.004], pal, seg=6, per=5, seed=1, base="face")
        cord(L, [fa(s * 0.175, 0.47, 0.478), fa(s * 0.21, 0.435, 0.462), fa(s * 0.226, 0.41, 0.42), fa(s * 0.2, 0.42, 0.372), fa(s * 0.13, 0.455, 0.348), fa(s * 0.05, 0.47, 0.338)], [0.008, 0.0135, 0.0145, 0.0125, 0.0105, 0.005], pal, seg=8, per=5, seed=7 + s)
        cord(L, [fa(s * 0.24, 0.39, 0.5), fa(s * 0.262, 0.36, 0.44), fa(s * 0.245, 0.35, 0.38), fa(s * 0.19, 0.37, 0.338), fa(s * 0.13, 0.38, 0.31)], [0.012, 0.016, 0.0145, 0.012, 0.006], pal, seg=8, per=5, seed=9 + s, shade=0.1)
    tint(k, "brows", m.join(L.S), np.vstack(L.C), "head", share=ride)
    y.inked(k, tree, "mouth", [fa(x, 0.5, z) for x, z in ((-0.198, 0.455), (-0.178, 0.436), (-0.12, 0.428), (-0.05, 0.436), (0, 0.44), (0.05, 0.436), (0.12, 0.428), (0.178, 0.436), (0.198, 0.455))], FACE, 0.0062, pal["ink"], "head", share=ride)
    for s in (1, -1):
        y.inked(k, tree, f"nostril{s}", [fa(s * 0.02, 0.5, 0.482), fa(s * 0.027, 0.5, 0.476), fa(s * 0.03, 0.5, 0.468)], FACE, 0.0062, pal["ink"], "head", taper=0.7, share=ride)
    M = y.Moss(5)
    for s in (1, -1):
        for x, d, z, r in ((0.062, 0.553, 0.553, 0.02), (0.09, 0.55, 0.564, 0.025), (0.125, 0.538, 0.569, 0.026), (0.16, 0.51, 0.562, 0.023), (0.19, 0.475, 0.552, 0.018), (0.105, 0.568, 0.548, 0.018), (0.145, 0.545, 0.55, 0.018), (0.075, 0.532, 0.572, 0.018), (0.215, 0.44, 0.54, 0.014)):
            M.put(fa(x * s, d - 0.004, z - 0.006), fa(0.15 * s, 0.35, 1.0), r)
    M.lay(k, "browmoss", pal, bone="head", voxel=0.007, share=ride)


# ==== the garden ===================================================================================================================
def blade(pile, base, d, L, w, droop, pal, tone=0.5, tip=0.0):
    """A reed's blade: narrow, folded, arching over by droop toward d."""
    d = np.array(d, float); n = 7; q = np.linspace(0, 1, n); up = np.array([0, 0, 1.0]); lie = np.array([d[0], d[1], 0]); lie = lie / (np.linalg.norm(lie) + 1e-9)
    P = np.array(base, float) + np.outer(q * L * (1 - 0.35 * droop * q ** 2), up) + np.outer(L * (0.28 * np.linalg.norm(d[:2]) * q + droop * 0.62 * q ** 2.4), lie) - np.outer(L * droop * 0.55 * q ** 5, up)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = FRONT; S_ = np.cross(T, f); S_ /= np.linalg.norm(S_, axis=1, keepdims=True); N = np.cross(S_, T)
    W = w * np.minimum(1, 0.6 + 1.6 * q) * (1 - q ** 3) + 0.0006
    V = np.vstack([P - S_ * W[:, None], P + S_ * W[:, None], P + N * W[:, None] * 0.55, P - N * W[:, None] * 0.55]); o = [0, 2 * n, n, 3 * n]
    F = [[o[j] + i, o[(j + 1) % 4] + i, o[(j + 1) % 4] + i + 1, o[j] + i + 1] for i in range(n - 1) for j in range(4)] + [[o[3], o[2], o[1], o[0]], [o[0] + n - 1, o[1] + n - 1, o[2] + n - 1, o[3] + n - 1]]
    C = mix(np.tile(srgb(pal["reedd"]), (n, 1)), pal["reed"], smoothstep(0.0, 0.35, q)); C = mix(C, pal["reedl"], smoothstep(0.2, 0.9, q) * tone); C = np.vstack([C * 0.86, C * 1.1, C, C * 0.8]); pile.add(outward((V, F)), C)


def clump(k, name, c, spread_, count, high, seed, pal, bone, lean=(0, 0), wide=0.0095):
    rs = np.random.RandomState(seed); L = Pile()
    for i in range(count):
        a, r = i * 2.39996, math.sqrt((i + 0.5) / count); o = np.array([math.cos(a), math.sin(a), 0]) * r; base = c + o * np.array([spread_, spread_, 0])
        out = o * 1.0 + np.array([*lean, 0]); blade(L, base - (0, 0, 0.01), out, high * rs.uniform(0.62, 1.05) * (1 - 0.2 * r), wide * rs.uniform(0.8, 1.2), (0.12 + 0.75 * r * rs.uniform(0.2, 1.0)) * (1 if rs.uniform() < 0.6 else 0.45), pal, tone=rs.uniform(0.1, 1.0))
    L.put(k, name, bone)


def cattail(pile, base, top, lean, pal, size=1.0):
    base, top = np.array(base, float), np.array(top, float); d = unit(*(top - base + np.array(lean, float))); L = 0.05 * size; h0, h1 = top - d * L, top
    P, R = [base, base + (h0 - base) * 0.5 - np.array(lean, float) * 0.12, h0], [0.0042, 0.0038, 0.0034]; s = tube(P, R, seg=6, per=4); pile.add(outward(s), np.tile(srgb(pal["stalk"]), (len(s[0]), 1)))
    s = tube([h0 - d * 0.002, h0 + d * 0.006, h0 + d * L * 0.5, h1 - d * 0.006, h1], [0.006, 0.0122, 0.013, 0.012, 0.006], seg=10, per=2); q = (s[0] - h0) @ d / L; pile.add(outward(s), mix(np.tile(srgb(pal["tail"]), (len(q), 1)), pal["taild"], smoothstep(0.4, -0.05, q)))
    s = tube([h1 - d * 0.002, h1 + d * 0.02], [0.003, 0.0018], seg=5, per=2); pile.add(outward(s), np.tile(srgb(pal["stalk"]), (len(s[0]), 1)))


def pool(k, name, c, a, b, pal, seed=0):
    """A still pool: its rim wandering, a pale sheen across it."""
    n = 44; c = np.array(c, float); V = [c + (0, 0, 0.004)]; C = [srgb(pal["water"])]; t = np.arange(n) * 2 * math.pi / n; w = 1 + 0.07 * np.sin(3 * t + seed) + 0.05 * np.sin(5 * t + 2 * seed)
    for r, z, col in ((0.35, 0.004, "water"), (0.7, 0.004, "waterl"), (0.9, 0.0035, "water"), (1.0, 0.002, "waterd"), (1.0, -0.014, "waterd")):
        for j in range(n):
            p = c + SIDE * a * r * w[j] * math.cos(t[j]) + FWD * b * r * w[j] * math.sin(t[j]); V.append(np.array([p[0], p[1], rise(p) + z + 0.003])); g = 0.5 + 0.5 * math.sin(t[j] * 2 + seed + r * 5); C.append(srgb(pal["water"]) * (1 - g) + srgb(pal[col]) * g if col == "waterl" else srgb(pal[col]))
    V.append(np.array(c, float) - (0, 0, 0.014)); C.append(srgb(pal["waterd"])); F = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)] + [[1 + r * n + j, 1 + (r + 1) * n + j, 1 + (r + 1) * n + (j + 1) % n, 1 + r * n + (j + 1) % n] for r in range(4) for j in range(n)] + [[len(V) - 1, 1 + 4 * n + (j + 1) % n, 1 + 4 * n + j] for j in range(n)]
    tint(k, name, outward((np.array(V), F)), np.array(C), "body")


def pad(B, c, r, turn, pal):
    n = 18; t = turn + np.linspace(0.22, 2 * math.pi - 0.22, n); c = np.array(c, float); tilt = np.array([0, 0, 1.0])
    V = [c + (0, 0, 0.007)] + [c + np.array([math.cos(a), math.sin(a), 0]) * r + tilt * (0.008 + 0.0035 * math.sin(3 * a)) for a in t] + [c] + [c + np.array([math.cos(a), math.sin(a), 0]) * r * 0.97 for a in t]
    V = [p + (0, 0, rise(p) - rise(c)) for p in V]
    C = [srgb(pal["padd"])] + [srgb(pal["pad"]) * (1.12 if i % 3 else 0.86) for i in range(n)] + [srgb(pal["padd"])] * (n + 1); q = n + 1
    F = [[0, 1 + i, 2 + i] for i in range(n - 1)] + [[q, q + 2 + i, q + 1 + i] for i in range(n - 1)] + [[1 + i, q + 1 + i, q + 2 + i, 2 + i] for i in range(n - 1)] + [[0, q, q + 1, 1], [n, q + n, q, 0]]
    B.S.append(outward((np.array(V), F))); B.C.append(np.array(C))


def lily(B, c, r, pal):
    c = np.array(c, float)
    for count, tip, size, off in ((7, 0.4, 1.0, 0.0), (5, 1.1, 0.9, 0.3), (3, 2.6, 0.76, 0.1)):
        for i in range(count):
            a = 2 * math.pi * i / count + off; o = np.array([math.cos(a), math.sin(a), 0]); d = unit(*(o + np.array([0, 0, tip]))); B.leaf(c + o * r * 0.12, d, r * size, r * 0.62, pal["lily"], pal["lilyd"], face=np.array([0, 0, 1.0]) - o * 0.6, curl=0.16, fold=0.3, n=4, fat=1.25, thick=0.004)
    V, F = ell(c + (0, 0, r * 0.35), (r * 0.2, r * 0.2, r * 0.22), sub=2); B.add((V, F), pal["heart"])


def bird(k, i, c, face, colour, belly, pal, bone="body", size=1.0):
    """A small round bird sitting at c, looking along face."""
    f = unit(face[0], face[1], 0); s = np.cross((0, 0, 1.0), f); u = np.array([0, 0, 1.0]); c = np.array(c, float); z = 0.0175 * size; M = np.stack([s, f, u]); L = Pile(); col = srgb(colour)
    def e(o, r, C, sub=2):
        V, F = ell((0, 0, 0), (r[0] * z, r[1] * z, r[2] * z), sub=sub); V = V @ M + c + (s * o[0] + f * o[1] + u * o[2]) * z; L.add(outward((V, F)), C(V) if callable(C) else np.tile(srgb(C) if isinstance(C, str) else C, (len(V), 1)))
    e((0, 0, 0.95), (0.82, 1.1, 0.9), lambda V: mix(np.tile(col, (len(V), 1)), belly, smoothstep(0.1, 0.6, (V - c) @ f / z) * smoothstep(1.3, 0.8, (V - c)[:, 2] / z))); e((0, 0.62, 1.95), (0.64, 0.66, 0.62), col); e((0, 1.35, 1.9), (0.14, 0.32, 0.13), pal["beak"], 1)
    for q in (1, -1): e((0.55 * q, 0.85, 2.1), (0.13, 0.13, 0.13), pal["ink"], 1); e((0.72 * q, -0.2, 1.05), (0.2, 0.85, 0.55), col * 0.72)
    e((0, -1.35, 0.75), (0.34, 0.75, 0.16), col * 0.65); L.put(k, f"bird{i}", bone)


def dome(pile, c, r, high, hang, seed, pal):
    """One head of the willow: a round crown that falls all about in a ragged skirt of withies."""
    n = 26; rs = np.random.RandomState(seed); t = np.arange(n) * 2 * math.pi / n; hem = hang * (0.62 + 0.38 * np.abs(np.sin(t * 2.5 + seed)) + rs.uniform(-0.14, 0.14, n)); hem[1::2] *= 0.8; V, C = [], []; c = np.array(c, float)
    rows = [(0.38, -0.1, 0), (0.72, -0.38, 0), (0.94, -0.8, 0), (1.03, -1.0, 0.35), (1.05, -1.0, 0.72), (0.98, -1.0, 1.0), (0.78, -1.0, 0.72), (0.6, -0.72, 0)]
    for i, (w, z, h) in enumerate(rows):
        for j in range(n):
            g = w * r * (1 + 0.07 * (-1) ** j * (i > 0)); V.append(c + np.array([math.cos(t[j]) * g, math.sin(t[j]) * g, z * high - h * hem[j]]))
            col = mix(srgb(pal["willow"])[None], pal["willowl"], np.array([max(0, 0.95 - i * 0.24)]))[0]; col = col * (1.0 if j % 2 else 0.8) if i < 6 else srgb(pal["willowd"]) * 0.7; C.append(col)
    q = len(V); V += [c, c - (0, 0, high * 0.55)]; C += [srgb(pal["willowl"]), srgb(pal["willowd"]) * 0.7]
    F = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(rows) - 1) for j in range(n)] + [[q, j, (j + 1) % n] for j in range(n)] + [[q + 1, (len(rows) - 1) * n + (j + 1) % n, (len(rows) - 1) * n + j] for j in range(n)]
    pile.add(outward((np.array(V), F)), np.array(C))


def add_willow(k, pal):
    D = -0.17; W = Pile(); g = pic(650, 418, D); g[2] = 0.57; fork = pic(684, 298, D)
    cord(W, [g - (0, 0, 0.02), g + (0, 0, 0.012), pic(668, 355, D), pic(676, 325, D), fork], [0.034, 0.028, 0.0205, 0.0185, 0.017], pal, seg=10, per=5, base="trunk", seed=2)
    for a in range(5):
        t = a * 1.2566 + 0.4; o = np.array([math.cos(t), math.sin(t), 0]); cord(W, [g + (0, 0, 0.012), g + o * 0.03 - (0, 0, 0.002), g + o * 0.055 - (0, 0, 0.016)], [0.016, 0.011, 0.004], pal, seg=7, per=4, base="trunk")
    H = ((548, 172, 0.0, 44, 74), (622, 112, 0.05, 48, 105), (712, 92, -0.03, 62, 120), (786, 158, 0.03, 50, 105), (660, 150, -0.12, 52, 100), (735, 165, 0.1, 40, 85))          # (px, py of its top, depth, radius, fall)
    def bough(pts, r): cord(W, pts, r, pal, seg=8, per=5, base="trunk")
    bough([fork, pic(655, 262, D), pic(612, 222, D), pic(575, 196, D), pic(548, 184, D)], [0.0145, 0.012, 0.0095, 0.007, 0.004]); bough([pic(655, 262, D), pic(648, 215, D + 0.01), pic(650, 170, D + 0.03), pic(625, 128, D + 0.05)], [0.012, 0.0105, 0.008, 0.004])
    bough([pic(664, 270, D), pic(664, 200, D), pic(678, 145, D), pic(708, 106, D - 0.03)], [0.0125, 0.011, 0.0085, 0.004]); bough([fork, pic(716, 268, D), pic(742, 232, D), pic(762, 195, D + 0.02), pic(784, 172, D + 0.03)], [0.0145, 0.0125, 0.0105, 0.0075, 0.004])
    bough([pic(664, 230, D), pic(660, 200, D - 0.06), pic(660, 164, D - 0.12)], [0.0105, 0.008, 0.004]); bough([pic(730, 250, D), pic(735, 215, D + 0.05), pic(735, 180, D + 0.1)], [0.0105, 0.008, 0.004]); W.put(k, "trunk", "willow")
    L, B = Pile(), y.Bunch(); rs = np.random.RandomState(3)
    for i, (px, py, dd, r, fall) in enumerate(H):
        c = pic(px, py, D + dd); r, fall = r * U, fall * U; dome(L, c, r, r * 0.8, fall * 0.62, i + 1, pal)
        for j in range(6):
            a = 2 * math.pi * (j + 0.5 * (i % 2)) / 6 + rs.uniform(-0.2, 0.2); o = np.array([math.cos(a), math.sin(a), 0]); f = o if abs(o @ CAM) > 0.35 else CAM * (1 if o @ CAM >= 0 else -1); q = fall * rs.uniform(0.85, 1.3); e = 1.08 + 0.12 * (j % 2)
            y.frond(B, [c + o * r * 0.62 - (0, 0, r * 0.18), c + o * r * e - (0, 0, r * 0.62), c + o * r * (e + 0.06) - (0, 0, r * 0.6 + q * 0.45), c + o * r * (e + 0.02) - (0, 0, r * 0.6 + q)], 0.024, pal["willowl"] if (i + j) % 3 else pal["willow"], pal["willowd"], face=f, pairs=5, stem=0.2, r=0.0034, lean=1.3, taper=0.45, thick=0.004)
    L.put(k, "crown", "willow"); B.put(k, "withies", "willow")


def add_garden(k, tree, pal):
    up = lambda p, h=0.0: np.array([p[0], p[1], rise(p) + h]); ground = lambda px, d: up(pic(px, 480, d)); gr = lambda x, d, h=0.0: up(at(x, d, 0), h)
    pool(k, "pool", gr(0.17, 0.05), 0.15, 0.2, pal, 1); pool(k, "pool2", gr(-0.09, 0.31), 0.12, 0.06, pal, 4)
    B = y.Bunch()
    for x, d, r, t in ((0.24, 0.0, 0.04, 0.5), (0.19, 0.11, 0.043, 2.0), (0.09, -0.03, 0.036, 4.0), (0.27, 0.1, 0.028, 1.0), (0.1, 0.13, 0.034, 3.0), (0.2, -0.09, 0.034, 5.2), (0.16, 0.2, 0.026, 0.2), (-0.07, 0.34, 0.03, 1.2), (-0.14, 0.32, 0.024, 3.3)): pad(B, gr(x, d, 0.004), r * 1.12, t, pal)
    lily(B, gr(0.185, 0.05, 0.01), 0.047, pal); lily(B, gr(0.155, 0.185, 0.01), 0.035, pal); lily(B, gr(0.235, -0.08, 0.01), 0.029, pal); lily(B, gr(-0.09, 0.345, 0.01), 0.034, pal); B.put(k, "lilies", "body")
    clump(k, "reeds0", ground(432, -0.14), 0.075, 36, 0.35, 1, pal, "reedsL"); clump(k, "reeds1", ground(822, -0.09), 0.055, 25, 0.3, 2, pal, "reedsR"); clump(k, "reeds2", ground(585, -0.06), 0.045, 15, 0.22, 3, pal, "body"); clump(k, "reeds3", ground(740, -0.24), 0.05, 14, 0.2, 4, pal, "body")
    clump(k, "reeds4", ground(242, -0.05), 0.024, 8, 0.2, 5, pal, "head"); clump(k, "reeds5", ground(530, -0.3), 0.05, 14, 0.23, 6, pal, "reedsL"); clump(k, "reeds6", ground(525, 0.1), 0.02, 6, 0.09, 7, pal, "body", wide=0.0085); clump(k, "reeds7", ground(690, 0.0), 0.02, 6, 0.085, 8, pal, "body", wide=0.0085)
    for name, base, tops, bone in (("tailsL", (432, -0.14), ((385, 262, -12), (456, 272, 3), (486, 246, 8), (524, 300, 16), (330, 300, -20)), "reedsL"), ("tailsR", (822, -0.09), ((874, 300, 12), (897, 334, 18), (902, 366, 24), (800, 290, -3)), "reedsR"), ("tailsM", (590, -0.06), ((602, 330, 2), (584, 342, -2)), "body"), ("tailsB", (530, -0.3), ((505, 315, -6), (548, 296, 4)), "reedsL")):
        L = Pile(); b = ground(*base)
        for px, py, l in tops: t = pic(px, py - 8, base[1]); cattail(L, b + E * (px - base[0]) * U * 0.35, t, E * l * 0.0012, pal, 1.05)
        L.put(k, name, bone)
    # moss: banks round the pools, a cushion about the willow's foot, patches on the rim
    M = y.Moss(8); rs = np.random.RandomState(9)
    for i in range(46):
        a = rs.uniform(0, 360); w = rs.uniform(0.76, 0.93); p = at(WID * w * math.sin(math.radians(a)), LEN * w * math.cos(math.radians(a)), 0); p = up(p, 0.002); M.put(p, (0, 0, 1.0), rs.uniform(0.018, 0.032))
    for i in range(16):
        t, r = rs.uniform(0, 6.28), rs.uniform(0.03, 0.11); p, n = met(tree, pic(655, 425, -0.17) + np.array([math.cos(t) * r, math.sin(t) * r, 0.2]), (0, 0, -1.0))
        if p is not None: M.put(p, n, rs.uniform(0.02, 0.032))
    for a, z, w, h in ((52, 0.555, 13, 0.012), (75, 0.545, 9, 0.03), (108, 0.555, 12, 0.014), (134, 0.55, 7, 0.024), (-58, 0.55, 9, 0.02), (172, 0.55, 12, 0.026), (-150, 0.552, 14, 0.02), (-110, 0.55, 12, 0.026), (66, 0.45, 5, 0.018), (150, 0.47, 6, 0.016)):
        for i in range(8):
            b, zz = a + rs.uniform(-w, w), z - rs.uniform(-0.3, 1) * h; p = hull(b, min(zz, 0.558), 0.027); n = hull(b, 0.5, 0.03) - hull(b, 0.5); M.put(p + (0, 0, max(zz - 0.55, 0) + (0.012 if z > 0.5 else 0)), n * 30 + (0, 0, 0.9), rs.uniform(0.016, 0.025), sink=0.42)
    M.lay(k, "moss", pal, voxel=0.0112, share=ride)
    bird(k, 0, hull(-66, 0.556, -0.012) + (0, 0, 0.026), (0.1, -1.0), "#6FA8CC", "#A9CFE4", pal, "head"); bird(k, 1, pic(676, 297, -0.15), (0.75, -0.6), "#DC8440", "#F0B878", pal, "willow"); bird(k, 2, pic(612, 236, -0.15), (-0.9, -0.5), "#8E8BB0", "#BDB9D2", pal, "willow"); bird(k, 3, pic(786, 156, -0.14), (-0.9, -0.5), "#D9A24A", "#F0CE86", pal, "willow")
    bird(k, 4, pic(478, 352, -0.05), (-0.8, -0.6), "#D98892", "#F1BCC0", pal, "reedsL"); V, F = ell(pic(479, 366, -0.05), (0.026, 0.026, 0.015), sub=2); k.add("nest", (V, F), pal["trunkd"], "reedsL", fuse=False); bird(k, 5, pic(735, 400, -0.26), (0.5, 0.85), "#7FB08A", "#B9D8B8", pal, "body")


def lean():
    """The clips pitch the body's bone by 32 degrees in physical and the head's by 56, and an island that dips so far shows only
    its garden. So all of it (hull, face, eyes in every state, roots, garden) takes the same part HOLD of its weight from the
    root's bone, which pitches by 17: nothing parts from anything, and both eyes stay in sight. The rest pose is untouched."""
    import bpy
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.vertex_groups: continue
        G = o.vertex_groups; name = {g.index: g.name for g in G}; root = G.get("root") or G.new(name="root"); by = {}
        for v in o.data.vertices:
            w = {"head": NOD, "body": 1 - NOD} if o.name.startswith("eyes.") else {name[g.group]: g.weight for g in v.groups if g.weight > 0}; t = sum(w.values()) or 1.0
            by.setdefault(tuple(sorted((b, round(x / t * (1 - HOLD), 5)) for b, x in w.items() if b != "root")), []).append(v.index)
        for w, at_ in by.items():
            for g in G: g.remove(at_)
            for b, x in w: G[b].add(at_, x, "REPLACE")
            root.add(at_, 1 - sum(x for _, x in w), "REPLACE")


def lamp(pal):
    T, L, D, K = srgb(pal["eye"]), srgb(pal["eyel"]), srgb(pal["eyed"]), srgb(pal["ink"])
    def look(u, v):
        c = np.tile(T, (len(u), 1)); r = np.hypot(u, v); c = mix(c, D, smoothstep(0.55, 0.95, np.hypot(u - 0.1, v - 0.18)) * 0.75); c = mix(c, L, smoothstep(0.6, 0.0, np.hypot(u + 0.1, v + 0.1)) * 0.35)
        c[np.hypot((u + 0.3) / 0.24, (v - 0.36) / 0.24) < 1] = L; c[r > 0.9] = K; return c
    return look


def plaurnaut(src, out, pal=None):
    pal = dict(PAL, **(pal or {})); k = Kit(src, coat="body"); add_hull(k, pal); T = y.skin_of(k, 0.01, 3)
    add_cords(k, pal); add_hanging(k, pal); add_face(k, T, pal); add_garden(k, T, pal); add_willow(k, pal)
    def weigh(P, W, bi):
        W[:] = 0; q = bow(P); W[:, bi["head"]] = q; W[:, bi["body"]] = 1 - q; return W
    k.weigh = weigh; m.build(k, skin=hull_skin(pal), voxel=0.0128, smooth=3, band=0.01, wband=0.05)
    from sculptkit import eye_look
    look, lid, ink = lamp(pal), srgb(pal["face"]), srgb(pal["ink"]); E_ = []
    for s in (1, -1):
        n = unit(*(FACE + FSIDE * 0.3 * s + np.array([0, 0, 0.02]))); E_.append((s, n, y.steady(k, fa(0.112 * s, 0.5, 0.5), n, (0, 0, 1), reach=0.0026)))
    def lay(state):
        f = eye_look(state, look, lid, ink, line=0.17)
        for s, n, p in E_: k.decal(p, n, (0.037, 0.031), lambda u, v, s=s: f(u * s, v), eps=0.0045, rings=22, segs=72)
    k.eye_states(lay); lean(); k.export(out)


if __name__ == "__main__":
    plaurnaut(*args())
