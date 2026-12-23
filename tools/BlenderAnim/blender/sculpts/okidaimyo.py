# Okidaimyo (No. 3014 of our own, grown from Okidogi) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/okidaimyo.py -- <the export's Okidaimyo.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/3014-Okidaimyo.jpg) and its three views: Okidogi grown into a warlord,
# stooped on short bent legs with arms to its knees; a lion's mane of black and green that is its greatest mass; a snarling
# wolf's face with two tusks and burning eyes low in front of it; the toxic chain grown into a mantle of iron links slung
# twice about its shoulders, over lapped pauldrons; plates of poisoned horn on its forearms bound with cloth, plum and green
# poison in its flesh, and a great brush of a tail out to its +X side.
# To be imported: links (a chain of long links along any path, turned by turns, some 70 points a link), wound (a strip of
# cloth wound slantwise round a limb), lapped (plates that lap down any surface).
# Joints: body (0, 0, 0.504), arm (0.168, -0.021, 0.651), head (0, -0.042, 0.735), leg (0.094, 0, 0.336).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, loop, torus, srgb, inside, unit, tri, spline, frames, smoothstep, outward, sibling, args

a_ = sibling("simisylvan"); Bird, ramp, cutout, caster, ball, line, CAM = a_.Bird, a_.ramp, a_.cutout, a_.caster, a_.ball, a_.line, a_.CAM
tress = sibling("majesthound").tress
pp = sibling("pyropaladin"); hem, sheen, brush = pp.hem, pp.sheen, pp.brush
limb = sibling("duskenblade").limb
ex = sibling("excavabbit"); lit, eyes_of = ex.lit, ex.eyes_of
oval = sibling("somnarna").oval
lick = sibling("kirinine").lick
noise = sibling("galleonghast").noise
ease = sibling("aurelias").ease

SKIN, SKINLT, SKINDK = "#2C3E32", "#3D5245", "#1A2620"
FACE, FACELT, FACEDK = "#3F5246", "#566B5D", "#222E28"
BLACK = "#141B19"
MANE = [(0, "#101614"), (0.35, "#16211C"), (0.72, "#22392C"), (1, "#1B2D24")]
MANE2 = [(0, "#101513"), (0.5, "#131B18"), (0.85, "#1A2A22"), (1, "#16231C")]
PLATE, PLATELT = ("#161417", "#312D30", "#565155"), ("#1C1A1D", "#3A3639", "#625D61")
CHAIN = ("#15181A", "#36423D", "#6B8475")
CLOTH = ("#4E4433", "#857659", "#A8987A")
PLUM, PLUMDK, PLUMLT, BELLY = "#7E3B66", "#4C2440", "#9A4C80", "#5D494C"
VENOM, VENOMDK, PURPLE = "#74F048", "#3FAE34", "#7A2EA0"
IVORY, CLAW, INK, EYE_Y = "#D9CDA0", "#1A191D", "#0D100F", "#E4FF6A"
GLOW = (0.45, 0.8, 0.3)


# ==== shared ===================================================================================================================
def links(b, name, P, N, long=0.076, wide=0.05, r=0.0098, bone="body", tones=CHAIN, closed=False):
    """A chain along the places P with the way N out of what it lies on at each: long links, one flat, the next on its edge."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); pitch = long - 2.6 * r; n = max(int(round(s[-1] / pitch)), 2); at = lambda q, M: np.array([np.interp(q, s, M[:, i]) for i in range(3)])
    for i in range(n if closed else n + 1):
        q = s[-1] * i / n; c = at(q, P); d = unit(*(at(min(q + pitch * 0.5, s[-1]), P) - at(max(q - pitch * 0.5, 0), P))); o = at(q, N); o = unit(*(o - d * (o @ d))); x = np.cross(d, o)
        w = math.radians(12 if i % 2 else 78); e = x * math.cos(w) + o * math.sin(w); h, l = wide / 2 - r, long / 2 - r
        ring = [d * (l - h) * k + e * h * j * math.cos(t) + d * h * k * math.sin(t) for k, j, ts in ((1, 1, (0, 0.8, 1.57, 2.35, 3.14)), (-1, -1, (0, 0.8, 1.57, 2.35, 3.14))) for t in ts]
        V, F = loop([c + o * (0.003 if i % 2 else 0.006) + p for p in ring], r, seg=7, per=1); b.add(f"{name}{i}", (V, F), None, bone, tint=lit(V, F, tones), fuse=False, surface="metal")


def wound(b, name, at, turns, bone, tones=CLOTH, wide=0.1, lift=0.006, mirror=False):
    """Strips of cloth wound round a limb: turns is [(share along, slant, phase in degrees, how much further out)]."""
    A = np.linspace(-180, 180, 25)
    for i, (s, slant, ph, more) in enumerate(turns):
        m = s + slant * np.sin(np.radians(A + ph)); h = wide * (0.5 + 0.12 * np.sin(np.radians(2 * A + 60 * i))); V, F = hem(at, A / 1000, m - h, m + h, lift + more, 0.01, 3); b.add(f"{name}{i}", (V, F), None, bone, tint=np.clip(lit(V, F, tones) * (0.94 + 0.12 * np.sin(V[:, 2] * 260))[:, None], 0, 1), fuse=False, mirror=mirror, surface="cloth")


def lapped(b, name, at, A, rows, bone, tones=PLATE, mirror=False, thick=0.016, flare=0.016):
    """Plates that lap down a surface at(a, s, lift): rows of (from, to, lift, a's share), each tucked in above, standing off below."""
    for i, (s0, s1, l, g) in enumerate(rows):
        lean = lambda a, s, h, s0=s0, s1=s1: at(a, s, h + flare * np.clip((np.asarray(s) - s0) / (s1 - s0), 0, 1.1)); B = np.asarray(A) * g; e = 0.03 * (np.abs(np.linspace(-1, 1, len(B))) ** 4) * (s1 - s0) / 0.3
        V, F = hem(lean, B / 1000, np.full(len(B), s0), s1 - e, l, thick, 4); q = smoothstep(0.1, 0.5, noise(V, 3.5, i))[:, None]; b.add(f"{name}{i}", (V, F), None, bone, tint=np.clip(sheen(V, F, tones) * (1 - 0.3 * q), 0, 1), fuse=False, mirror=mirror, surface="shell")


def lit_line(b, at, name, pts, w, bone, colour=VENOM, lift=0.006, mirror=False, glow=GLOW, prof=(0.1, 1.0, 0.7, 0.05)):
    b.add(name, cutout(at, brush(pts, w, prof, 11), lift, 0.009, 0.02), colour, bone, fuse=False, mirror=mirror, glow=glow, surface="skin")


# ==== the body =================================================================================================================
LEGS = dict(hip=(0.082, 0.03, 0.405), knee=(0.162, -0.068, 0.232), ankle=(0.15, 0.05, 0.1), leg_r=[0.098, 0.084, 0.066, 0.05], foot=0.062, yaw=14)
S_, E_, W_ = np.array([0.235, 0.004, 0.7]), np.array([0.312, 0.022, 0.525]), np.array([0.35, -0.06, 0.372])
HC = np.array([0, -0.2, 0.842])


def add_body(b):
    e = lambda n, c, r, col=SKIN, bone="body", **kw: b.add(n, ell(c, r, **kw), col, bone)
    e("hips", (0, 0.035, 0.42), (0.132, 0.112, 0.092), BLACK); e("belly", (0, 0.004, 0.53), (0.134, 0.112, 0.115)); e("chest", (0, -0.008, 0.665), (0.196, 0.138, 0.128)); e("hump", (0, 0.085, 0.72), (0.168, 0.135, 0.14))
    b.add("pec", ell((0.072, -0.095, 0.635), (0.082, 0.05, 0.06), rot=(0, 14, 0)), SKIN, "body", mirror=True); b.add("neck", tube([(0, 0.02, 0.74), (0, -0.07, 0.79), (0, -0.14, 0.81)], [0.13, 0.115, 0.09]), BLACK, "head")
    a_.add_legs(b, LEGS, SKIN, SKIN, toes=False)
    b.paint(lambda P: smoothstep(0.02, 0.09, P[:, 1]) * (P[:, 2] > 0.5), SKINDK, on=["belly", "chest", "hump"]); b.paint(lambda P: inside(P[:, 2] - 0.475 - 0.02 * tri(np.arctan2(P[:, 0], -P[:, 1]) * 2.4), 0.006) * inside(0.36 - P[:, 2] + 0.0 * P[:, 0], 0.02), BLACK, on=["hips", "belly"])
    b.paint(lambda P: 0.5 * smoothstep(0.0, 0.12, P[:, 1]), SKINDK, on=["haunch", "thigh", "shin"])


def add_feet(b):
    P = LEGS; a = np.array(P["ankle"]); q = math.radians(P["yaw"]); f = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); s = P["foot"]; c = np.array([a[0], a[1], 0])
    for i, (t, L) in enumerate(((-0.85, 0.85), (-0.3, 1.1), (0.28, 1.1), (0.82, 0.85))):
        g = unit(*(f + e * t * 0.35)); p = c + f * s * 1.7 + e * t * s * 0.88 + (0, 0, s * 0.46); t_ = p + g * s * L * 0.72; b.add(f"toe{i}", outward(tube([p - g * s * 0.5 + (0, 0, s * 0.16), p + g * s * L * 0.4 + (0, 0, s * 0.12), t_], [s * 0.36, s * 0.4, s * 0.36], seg=12, per=4)), SKIN, "leg{s}", fuse=False, mirror=True)
        b.add(f"nail{i}", lick([t_ + g * s * 0.08 + (0, 0, s * 0.14), t_ + g * s * 0.5 + (0, 0, s * 0.1), t_ + g * s * 0.86 - (0, 0, s * 0.4)], np.array([0.27, 0.22, 0.02]) * s, e, 0.75), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_front(b, tree):
    """The poisoned flesh of its front: plum plates of muscle, their clefts, and the venom that runs between them."""
    at = a_.front_of(tree, 0.01, 0.12, 0.15); half = [(0.0, 0.445), (0.026, 0.472), (0.062, 0.484), (0.098, 0.512), (0.096, 0.542), (0.122, 0.562), (0.118, 0.594), (0.15, 0.618), (0.156, 0.66), (0.1, 0.69), (0.0, 0.7)]
    V, F = cutout(at, half + [(-u, v) for u, v in half[-2:0:-1]], 0.0045, 0.012, 0.03); b.add("flesh", (V, F), None, "body", tint=ramp(V[:, 2] + 0.05 * np.abs(V[:, 0]) + 0.006 * noise(V, 6), [(0.46, "#57484A"), (0.53, BELLY), (0.575, PLUMDK), (0.61, PLUM), (0.66, PLUM)]), fuse=False)
    for s in (1, -1):
        m = lambda P: [(s * u, v) for u, v in P]; k = lambda n, P, w: b.add(f"{n}{s}", cutout(at, brush(m(P), w, (0.2, 1, 1, 0.2), 11), 0.0066, 0.009, 0.02), PLUMDK if n != "low" else "#3E3134", "body", fuse=False)
        k("under", [(0.004, 0.592), (0.05, 0.584), (0.1, 0.598), (0.13, 0.63)], 0.0052); k("row", [(0.004, 0.553), (0.04, 0.548), (0.07, 0.557)], 0.0042); k("low", [(0.004, 0.514), (0.034, 0.509), (0.062, 0.519)], 0.0038)
        b.add(f"mid{s}", cutout(at, brush(m([(0.004, 0.6), (0.0, 0.55), (0.0, 0.48)]), 0.0032, (1, 1, 0.2), 9), 0.0068, 0.009, 0.02), PLUMDK, "body", fuse=False)
        for i, (P, w) in enumerate((([(0.085, 0.68), (0.07, 0.645), (0.085, 0.622), (0.06, 0.6)], 0.0085), ([(0.045, 0.578), (0.062, 0.566), (0.052, 0.548), (0.03, 0.535)], 0.0075), ([(0.082, 0.56), (0.066, 0.53), (0.072, 0.512), (0.05, 0.492)], 0.007))):
            lit_line(b, at, f"venom{i}{s}", m(P), w, "body", lift=0.0088)
        for i, (P, w) in enumerate((([(0.158, 0.59), (0.138, 0.568), (0.122, 0.54)], 0.0085), ([(0.146, 0.555), (0.126, 0.53), (0.112, 0.504)], 0.0075), ([(0.132, 0.522), (0.112, 0.5), (0.096, 0.478)], 0.006))):
            b.add(f"plum{i}{s}", cutout(at, brush(m(P), w, (0.1, 1, 0.8, 0.05), 11), 0.0056, 0.009, 0.02), PURPLE, "body", fuse=False)


# ==== the head =================================================================================================================
def add_head(b):
    h = lambda n, c, r, col=FACE, **kw: b.add(n, ell(HC + np.array(c), r, **kw), col, "head")
    h("skull", (0, 0.0, 0.0), (0.092, 0.088, 0.076)); h("cheek", (0, 0.004, -0.036), (0.092, 0.07, 0.056)); h("brow", (0, -0.066, 0.024), (0.07, 0.036, 0.021)); h("muzzle", (0, -0.088, -0.028), (0.056, 0.06, 0.036)); h("bridge", (0, -0.082, -0.002), (0.027, 0.056, 0.026), rot=(16, 0, 0)); h("jaw", (0, -0.078, -0.072), (0.046, 0.058, 0.026), FACEDK)
    b.paint(lambda P: 0.7 * smoothstep(HC[2] - 0.035, HC[2] - 0.07, P[:, 2]), FACEDK, on=["cheek", "skull"])


def add_face(b, tree):
    z = HC[2]; at = a_.front_of(tree, HC[1] - 0.045, 0.055, 0.15); bone = "head"
    # the snarl: a dark band round the muzzle that climbs at its corners, and the teeth in it
    up = [(0.0, z - 0.05), (0.03, z - 0.0475), (0.055, z - 0.043), (0.074, z - 0.028), (0.09, z - 0.02), (0.1, z - 0.03)]; low = [(0.092, z - 0.056), (0.07, z - 0.072), (0.04, z - 0.077), (0.0, z - 0.077)]; O = up + low
    b.add("maw", cutout(at, O + [(-u, v) for u, v in O[-2:0:-1]], 0.003, 0.01, 0.014), "#160C10", bone, fuse=False)
    n = 0
    for s in (1, -1):
        for u, v0, v1, w in ((0.0085, -0.049, -0.064, 0.0075), (0.023, -0.048, -0.0635, 0.0075), (0.0545, -0.043, -0.06, 0.007), (0.068, -0.035, -0.054, 0.007), (0.081, -0.026, -0.044, 0.006), (0.015, -0.078, -0.064, 0.0068), (0.03, -0.077, -0.063, 0.0068), (0.062, -0.074, -0.0585, 0.0068), (0.075, -0.066, -0.05, 0.0062)):
            b.add(f"tooth{n}", cutout(at, [(s * (u - w), z + v0), (s * u, z + v1), (s * (u + w), z + v0)], 0.0075, 0.009, 0.02), IVORY, bone, fuse=False, surface="shell"); n += 1
        p = at([s * 0.04], [z - 0.05], [0.0])[0]; b.add(f"fang{s}", lick([p + (0, 0.004, 0.006), p + (s * 0.002, -0.008, -0.022), p + (s * 0.003, -0.003, -0.056)], [0.0095, 0.0088, 0.0012], (1, 0, 0), 0.9), IVORY, bone, fuse=False, surface="shell")
        p = at([s * 0.05], [z - 0.076], [0.0])[0]; b.add(f"tusk{s}", lick([p + (0, 0.006, -0.004), p + (s * 0.004, -0.01, 0.018), p + (s * 0.009, -0.009, 0.05)], [0.0085, 0.0075, 0.0012], (1, 0, 0), 0.9), IVORY, bone, fuse=False, surface="shell")
        b.add(f"lip{s}", outward(tube(at([s * u for u in (0.0, 0.03, 0.055, 0.074, 0.092, 0.103)], [z + v for v in (-0.0465, -0.044, -0.039, -0.023, -0.014, -0.028)], [0.004] * 6), [0.0055, 0.0066, 0.0068, 0.0066, 0.006, 0.003], seg=8, per=4)), FACELT, bone, fuse=False)
        for i, P in enumerate(([(0.014, 0.004), (0.03, -0.004), (0.045, -0.022)], [(0.018, -0.012), (0.03, -0.018), (0.038, -0.032)])):
            line(b, at, f"snarl{i}{s}", [(s * u, z + v) for u, v in P], 0.0032, FACEDK, bone, 0.004)
        # the brow's roll, hard over the eye; the venom over it and on the cheek
        B = at([s * u for u in (0.008, 0.024, 0.046, 0.068)], [z + v for v in (0.013, 0.021, 0.036, 0.044)], [0.004, 0.007, 0.007, 0.001]); b.add(f"browroll{s}", outward(tube(B, [0.009, 0.0155, 0.015, 0.006], seg=9, per=4)), FACE, bone, fuse=False)
        for nm, P, l in (("browlit", [(0.033, 0.043), (0.039, 0.051), (0.045, 0.06)], 0.0085), ("cheeklit", [(0.086, -0.022), (0.095, -0.016), (0.103, -0.012)], 0.005)):       # unlit and small: nothing on the face may outshine the eyes
            b.add(f"{nm}{s}", cutout(at, brush([(s * u, z + v) for u, v in P], 0.0038, (0.6, 1, 0.6, 0.05), 9), l, 0.009, 0.02), "#4C8A3C", bone, fuse=False)
        # the ear: a tall point, its hollow plum
        r, d, q = HC + (0.066 * s, 0.03, 0.05), unit(0.5 * s, 0.12, 1), unit(0.35 * s, -0.9, 0.25); q = unit(*(q - d * (q @ d))); x = np.cross(q, d); (V, F), t, u, g = a_.gl.vane([r - d * 0.02, r + d * 0.03, r + d * 0.07, r + d * 0.115], np.array([0.028, 0.034, 0.022, 0.001]), np.array([0.028, 0.034, 0.022, 0.001]), q, 0.022)
        b.add(f"ear{s}", (V, F), None, bone, tint=ramp(t, [(0, FACE), (1, FACEDK)]), fuse=False); V, F = hull([r + d * p + x * w + q * h for p, w, h in ((0.012, 0.017, 0.007), (0.012, -0.017, 0.007), (0.035, 0.021, 0.008), (0.035, -0.021, 0.008), (0.095, 0, 0.004), (0.03, 0, 0.0145))]); b.add(f"earin{s}", (V, F), "#543B52", bone, fuse=False)
    V, F = ell(HC + (0, -0.15, -0.012), (0.0235, 0.018, 0.0165), sub=3); b.add("nose", (V, F), "#15171A", bone, fuse=False, surface="leather")
    for i, (x, L) in enumerate(((0.0, 0.056), (0.02, 0.038), (-0.02, 0.038))):                       # the beard
        b.add(f"beard{i}", lick([HC + (x, -0.108, -0.082), HC + (x * 1.1, -0.122, -0.1), HC + (x * 0.8, -0.112, -0.09 - L)], [0.018, 0.0165, 0.0014], (0, 1, 0.2), 0.8), FACELT if i == 0 else FACE, bone, fuse=False, surface="fur")
    # the lock on its forehead and the knot it is tied in
    c = HC + np.array([0, -0.022, 0.084]); b.add("forelock", ell(HC + (0, -0.012, 0.045), (0.054, 0.064, 0.044), sub=3), "#233A2D", bone, fuse=False, surface="hair"); b.add("tie", torus(c, (0, -0.1, 1), 0.0165, 0.0095, seg=18, rseg=8), "#5B4A60", bone, fuse=False, surface="cloth")
    for i, (x, y, L, w) in enumerate(((0.0, 0.0, 0.12, 0.024), (0.03, 0.004, 0.085, 0.018), (-0.03, 0.004, 0.085, 0.018), (0.014, 0.02, 0.1, 0.02), (-0.016, 0.02, 0.095, 0.02))):
        b.add(f"knot{i}", lick([c - (0, 0, 0.006), c + (x * 1.1, y, L * 0.35), c + (x * 0.9, y + 0.006, L * 0.7), c + (x * 1.7, y + 0.012, L)], [w * 0.6, w, w * 0.7, 0.0014], (0.1, -1, 0), 0.7), ("#2F5240", "#24402F")[i % 2], bone, fuse=False, surface="hair")


MC, MR = np.array([0, 0.04, 0.79]), np.array([0.19, 0.19, 0.205])


def add_mane(b):
    """Broad combed locks that stream from round the face up, out and back over the hump, the last of them down the back."""
    b.add("manecore", ell(MC, MR - 0.012, rot=(-12, 0, 0)), BLACK, "body"); b.add("manefront", ell((0, -0.09, 0.8), (0.128, 0.095, 0.135)), BLACK, "head"); rs = np.random.RandomState(4); n = 0
    def lock(p, o, d, L, w, bone, stops, lift=0.3, seed=0.0, flick=0.12):
        nonlocal n
        o, d = unit(*o), unit(*d); d = unit(*(d - o * (d @ o) * 0.85)); P = [p - o * 0.03, p + d * L * 0.3 + o * L * lift * 0.5, p + d * L * 0.68 + o * L * lift * 0.8, p + d * L + o * L * (lift + flick)]
        tress(b, f"mane{n}", P, [w * 0.62, w, w * 0.78, 0.0015], [w * 0.2, w * 0.24, w * 0.16, 0.0012], bone, stops=stops, ridges=2, face=o, n=10, m=10, seed=seed, deep=0.12); n += 1
    # round the face: a wheel of locks, those below it hanging as its beard and breast
    for i in range(18):
        t = 2 * math.pi * i / 18 + 0.1; u = np.array([math.sin(t), 0, math.cos(t)]); lowd = max(-u[2], 0); p = np.array([0, -0.135 - 0.05 * lowd, 0.835 - 0.02 * lowd]) + u * (0.112, 1, 0.112); d = u * (1.0 - 0.5 * lowd) + np.array([0, 0.5 - 0.5 * lowd, -0.05 - 0.6 * lowd]); lock(p, np.array([0, -1.0, 0]) + u * 0.9, d, 0.17 + 0.03 * math.sin(i * 2.3) + 0.02 * lowd - 0.045 * (abs(u[0]) > 0.75), 0.038, "head", MANE2 if i % 3 == 0 else MANE, 0.16, i, 0.12)
    for i, (x, z, L) in enumerate(((0.0, 0.71, 0.115), (0.045, 0.72, 0.09), (-0.045, 0.72, 0.09), (0.09, 0.73, 0.09), (-0.09, 0.73, 0.09), (0.022, 0.74, 0.12), (-0.022, 0.74, 0.14), (0.066, 0.76, 0.11), (-0.066, 0.76, 0.11))):       # and the fur that falls over its breast to a point
        lock(np.array([x, -0.125 - 0.035 * (z < 0.73), z]), (x * 3, -1, 0.1), (-x * 1.2, -0.05, -1), L, 0.038, "body", MANE2 if i % 2 else MANE, 0.06, i, 0.06)
    # the great mass behind: rows further and further from the face
    for r, (th, count, L, w) in enumerate(((58, 13, 0.22, 0.036), (76, 17, 0.25, 0.038), (95, 17, 0.27, 0.04), (115, 15, 0.28, 0.04), (135, 12, 0.28, 0.04), (155, 8, 0.27, 0.04))):
        for i in range(count):
            f = math.radians(-128 + 256 * (i + 0.5 * (r % 2)) / (count - 0.5)); T = math.radians(th); q = np.array([math.sin(T) * math.sin(f), -math.cos(T), math.sin(T) * math.cos(f)]); p = MC + q * MR
            d = np.array([0.55 * q[0], 1.0 - 0.012 * (th - 66), 0.5 * q[2] - 0.0165 * (th - 58) * (0.6 + 0.4 * abs(q[0]))]) ; lock(p, q, d, L * (0.88 + 0.26 * rs.rand()), w * (0.9 + 0.2 * rs.rand()), "body", MANE if (i + r) % 3 else MANE2, max(0.24 - 0.03 * r, 0.1), i + 3 * r, 0.16)
    for i, (x, z, L) in enumerate(((0.0, 0.66, 0.24), (0.06, 0.68, 0.22), (-0.06, 0.68, 0.22), (0.11, 0.71, 0.2), (-0.11, 0.71, 0.2), (0.032, 0.62, 0.22), (-0.034, 0.62, 0.22))):
        lock(np.array([x, 0.2 - abs(x) * 0.4, z]), (x * 2, 1, 0.1), (x * 0.8, 0.12, -1), L, 0.042, "body", MANE if i % 2 else MANE2, 0.1, i, 0.12)


# ==== armour, chain, cloth =====================================================================================================
PC, PR = np.array([0.23, 0.006, 0.7]), np.array([0.114, 0.128, 0.142])


def shoulder(a, s, l):
    """The pauldron's surface: a round from straight out, to the front; s down it from its crown."""
    a, t, l = np.broadcast_arrays(np.radians(np.asarray(a, float) * 1000), np.radians(78 - 108 * np.asarray(s, float)), np.asarray(l, float)); d = np.stack([np.cos(t) * np.cos(a) + 0.12, -np.cos(t) * np.sin(a), np.sin(t)], -1)
    return PC + d * (PR + l[..., None]) + np.array([0.035, 0, 0]) * np.clip(np.asarray(s, float), 0, 1)[..., None]


def add_armour(b):
    lapped(b, "pauldron", shoulder, np.linspace(-98, 98, 21), [(0.02, 0.42, 0.012, 1.0), (0.38, 0.7, 0.007, 0.9), (0.66, 1.0, 0.002, 0.8)], "body", mirror=True, thick=0.024, flare=0.03)
    for i, (P, w) in enumerate((([(0.026, 0.2), (0.034, 0.27), (0.03, 0.34)], 0.0045), ([(0.052, 0.5), (0.044, 0.57), (0.034, 0.63)], 0.0052), ([(0.02, 0.77), (0.013, 0.85), (0.018, 0.93)], 0.0046))):
        s0, s1, l0 = ((0.02, 0.42, 0.012), (0.38, 0.7, 0.007), (0.66, 1.0, 0.002))[i]; at = lambda a, s, l, s0=s0, s1=s1, l0=l0: shoulder(a, s, np.asarray(l) + l0 + 0.03 * np.clip((np.asarray(s) - s0) / (s1 - s0), 0, 1.1))
        b.add(f"padvenom{i}", cutout(at, brush(P, w, (0.2, 1, 0.7, 0.05), 9), 0.006, 0.02, 0.03), VENOM if i % 2 else VENOMDK, "body", fuse=False, mirror=True, glow=GLOW)
    h, n, a = (np.array(LEGS[q], float) for q in ("hip", "knee", "ankle")); th = limb(h + (0.012, 0, 0), n, 0.094, 0.07, 0.004); lapped(b, "cuisse", th, np.linspace(-38, 62, 11), [(0.12, 0.5, 0.006, 1.0), (0.45, 0.82, 0.01, 1.0)], "leg{s}", mirror=True, flare=0.01)
    k = n + (0.004, -0.05, 0.004); V, F = hull([k + p for p in ((0.036, 0.0, 0.052), (-0.036, 0.0, 0.052), (0.056, 0.022, 0.012), (-0.056, 0.022, 0.012), (0.044, 0.008, -0.05), (-0.044, 0.008, -0.05), (0, -0.028, 0.02), (0, -0.022, -0.03), (0.02, -0.02, 0.05), (-0.02, -0.02, 0.05), (0.0, 0.0, -0.068))]); b.add("knee", (V, F), None, "leg{s}", tint=sheen(V, F, PLATELT), fuse=False, mirror=True, surface="shell")
    sh = limb(n, a, 0.066, 0.05, 0.006); lapped(b, "greave", sh, np.linspace(-62, 62, 11), [(0.36, 1.02, 0.008, 1.0)], "leg{s}", PLATELT, mirror=True, flare=0.012); wound(b, "legcloth", sh, [(0.2, 0.05, 0, 0.0), (1.02, 0.03, 60, 0.0)], "leg{s}", wide=0.26, lift=0.004, mirror=True)


def add_chain(b, tree):
    """The mantle of links: two strands slung from shoulder to shoulder, low over the breast and up over the pauldrons, and
    an end that hangs from each."""
    from mathutils.bvhtree import BVHTree
    A = np.linspace(-1, 1, 23); sh = [cutout(shoulder, [(-0.1, 0.0), (0.1, 0.0), (0.1, 0.95), (-0.1, 0.95)], 0.03, 0.03, 0.03)]; V, F, o = [], [], 0
    for v, f in sh + [(sh[0][0] * (-1, 1, 1), [q[::-1] for q in sh[0][1]])]:
        V += v.tolist(); F += [[i + o for i in q] for q in f]; o += len(v)
    pad = BVHTree.FromPolygons(V, F)
    def sling(name, half, lift):
        L = spline([(-x, y, z) for x, y, z in half[:0:-1]] + list(half), n=90); P, N = [], []
        for q in L:
            c = np.array([q[0] * 0.55, 0.02, q[2] - 0.12]); d = unit(*(q - c)); best = None
            for t in (tree, pad):
                h = t.ray_cast(Vector(c + d * 0.6), Vector(-d))
                if h[0] is not None and (best is None or (np.array(h[0]) - c) @ d > (best[0] - c) @ d):
                    best = (np.array(h[0]), np.array(h[1]))
            r = max((best[0] - c) @ d + lift if best else 0, (q - c) @ d); P.append(c + d * r); N.append(d)
        P = np.array(P)
        for _ in range(6):
            P[1:-1] = P[1:-1] * 0.5 + (P[:-2] + P[2:]) * 0.25
        links(b, name, P, np.array(N))
    sling("chainA", [(0, -0.19, 0.592), (0.085, -0.18, 0.622), (0.165, -0.15, 0.692), (0.222, -0.1, 0.785), (0.245, -0.02, 0.855), (0.235, 0.06, 0.835), (0.19, 0.13, 0.75), (0.13, 0.17, 0.68)], 0.02)
    sling("chainB", [(0, -0.2, 0.642), (0.07, -0.19, 0.666), (0.13, -0.165, 0.735), (0.165, -0.11, 0.82), (0.19, -0.03, 0.878), (0.185, 0.05, 0.866), (0.16, 0.1, 0.8)], 0.026)
    for s in (1, -1):
        P = spline([(s * 0.135, -0.158, 0.63), (s * 0.15, -0.15, 0.57), (s * 0.158, -0.13, 0.51), (s * 0.172, -0.09, 0.475), (s * 0.186, -0.04, 0.49)], n=30); links(b, f"hang{s}", P, np.tile(unit(0.4 * s, -1, 0), (30, 1)))


def add_hips(b):
    for i in range(16):                                                                             # the black fur of its loins
        t = 2 * math.pi * i / 16; o = np.array([math.sin(t), -math.cos(t), 0.0]); front = max(math.cos(t), 0) ** 6; p = np.array([0.126 * o[0], 0.035 + 0.108 * o[1], 0.43 - 0.014 * front]); L = 0.085 + 0.03 * (i % 2) + 0.06 * front
        tress(b, f"loin{i}", [p - o * 0.02 + (0, 0, 0.02), p + o * 0.014 - (0, 0, L * 0.35), p + o * 0.012 * (1 - front) - (0, 0, L * 0.7), p + o * 0.026 * (1 - front) - (0, 0, L)], [0.022, 0.034, 0.024, 0.0014], [0.012, 0.015, 0.01, 0.0012], "body", stops=[(0, BLACK), (0.6, "#17201C"), (1, "#22342A")], ridges=2, face=o, n=9, m=12, seed=i)


TW = unit(0.74, 0.67, 0)


def add_tail(b):
    tp = lambda X, Y, off=0.0: TW * (X - 765) * 0.0025 + np.array([0.0, 0.13, (682 - Y) * 0.0018]) + np.cross(TW, (0, 0, 1.0)) * off
    core = [(745, 425), (778, 485), (808, 545), (846, 580), (884, 565), (904, 525)]; b.add("brush", outward(tube([tp(*p) for p in core], [0.04, 0.054, 0.062, 0.06, 0.044, 0.016], seg=14, per=5)), "#1B2822", "body", fuse=False, surface="fur"); L = spline([tp(*p) for p in core], n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); side = np.cross(TW, (0, 0, 1.0)); n = 0; R = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 6), [0.04, 0.054, 0.062, 0.06, 0.044, 0.02])
    for t, long in ((0.06, 0.15), (0.24, 0.165), (0.42, 0.175), (0.6, 0.18), (0.78, 0.17)):
        j = int(t * 59); up = unit(*np.cross(side, T[j])); m = 7
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (n // m % 2)) / m; o = up * math.cos(a) + side * math.sin(a); e = min(j + 16, 59); f = min(j + 26, 59); more = max(j + 26 - 59, 0) * 0.0042; p = L[j] + o * R[j] * 0.72; q = L[e] + o * R[e] * 1.12; z = L[f] + o * (R[f] * 1.25 + 0.022) + T[f] * more + T[f] * 0.012 * (i % 3)
            tress(b, f"tail{n}", [p, (p + q) / 2 + o * 0.014, q, z], [0.028, 0.044, 0.034, 0.0014], [0.008, 0.0105, 0.0075, 0.0012], "body", stops=MANE if i % 2 else MANE2, ridges=2, face=o, n=9, m=10, seed=n); n += 1


# ==== the arms, a mesh of their own ============================================================================================
def add_arms(b):
    b.add("shoulderm", ell(S_ + (-0.006, 0, 0.004), (0.1, 0.1, 0.1)), SKIN, "arm{s}", mirror=True); b.add("upper", tube([S_, S_ * 0.5 + E_ * 0.5 + (0.01, 0, 0), E_], [0.094, 0.092, 0.075], seg=20), SKIN, "arm{s}", mirror=True); b.add("fore", tube([E_, E_ * 0.55 + W_ * 0.45 + (0.008, 0, 0), W_], [0.076, 0.084, 0.06], seg=20), SKIN, "arm{s}", mirror=True)
    d = unit(*(W_ - E_)); o = unit(1, -0.25, 0.1); o = unit(*(o - d * (o @ d))); f = np.array([-0.8, -0.35, 0]); hd = unit(0.0, -0.22, -1); f = unit(*(f - hd * (f @ hd))); x = np.cross(f, hd); x = x if x[1] < 0 else -x; s = 0.066; c = W_ + hd * s * 0.95
    b.add("palm", ball(c, (s * 1.02, s * 0.72, s * 1.15), x, hd), SKIN, "arm{s}", mirror=True)

    b.paint(lambda P: (lambda Q: smoothstep(0.018, 0.045, (Q - c) @ f + 0.35 * ((Q - c) @ x)) * inside((Q - W_) @ -hd - 0.0, 0.01))(P * np.where(P[:, :1] < 0, (-1, 1, 1), (1, 1, 1))), PURPLE, on=["palm"]); b.paint(lambda P: 0.45 * smoothstep(0.02, 0.09, P[:, 1]), SKINDK, on=["upper", "shoulderm", "fore"])
    def digit(n, P, r):
        L = spline(P, per=6); V, F = outward(tube(P, np.array(r) * s, seg=11, per=5)); N = V - L[((V[:, None] - L[None]) ** 2).sum(2).argmin(1)]; q = smoothstep(0.25, 0.7, (N @ f) / (0.3 * s))[:, None] * smoothstep(1.0, 0.55, np.linalg.norm(V - P[0], axis=1) / np.linalg.norm(P[-1] - P[0]) * 0.9)[:, None]; b.add(n, (V, F), None, "arm{s}", tint=srgb(SKIN) * (1 - q) + srgb(PURPLE) * q, fuse=False, mirror=True)
        g = unit(*(P[-1] - P[-2])); b.add("claw" + n, lick([P[-1] - g * s * 0.05, P[-1] + g * s * 0.42 + f * s * 0.04, P[-1] + g * s * 0.78 + f * s * 0.28], np.array([0.27, 0.22, 0.02]) * s, x, 0.8), CLAW, "arm{s}", fuse=False, mirror=True, surface="shell")
    for i, (t, Lg) in enumerate(((-0.72, 1.35), (-0.24, 1.6), (0.24, 1.62), (0.72, 1.4))):
        p = c + x * t * s + hd * s * 0.7; Lg *= s; h = unit(*(hd + x * t * 0.25)); digit(f"digit{i}", [p - h * s * 0.25, p + h * Lg * 0.42 - f * s * 0.12, p + h * Lg * 0.8 + f * Lg * 0.16, p + h * Lg * 0.98 + f * Lg * 0.46], (0.36, 0.36, 0.325, 0.27))
    p = c + x * s * 0.62 + f * s * 0.3 - hd * s * 0.3; digit("thumb", [p, p + x * s * 0.35 + f * s * 0.75 + hd * s * 0.2, p + x * s * 0.35 + f * s * 1.05 + hd * s * 0.75, p + x * s * 0.2 + f * s * 0.98 + hd * s * 1.2], (0.42, 0.37, 0.32, 0.265))
    # three long shells of horn up the forearm, poison in the seams between them, bound with cloth
    at = limb(E_, W_, 0.078, 0.062, 0.008); a0 = math.degrees(math.atan2(o @ unit(1, 0, 0), 0.25)); y = np.cross(d, o); ln = np.linalg.norm(W_ - E_)
    for i, (w, t0, t1, wd, l) in enumerate(((-38, -0.3, 1.02, 0.042, 0.0), (44, -0.22, 1.08, 0.042, 0.0), (4, -0.52, 1.0, 0.05, 0.013))):
        r = math.radians(w); q = o * math.cos(r) + y * math.sin(r); P = [E_ + d * ln * (t0 + (t1 - t0) * h) + q * (0.078 + l + e) for h, e in ((0, 0.018), (0.22, 0.016), (0.55, 0.01), (0.85, -0.004), (1, -0.016))]; V, F = lick(P, [0.003, wd * 0.82, wd, wd * 0.78, 0.018], q, 0.42); b.add(f"horn{i}", (V, F), None, "arm{s}", tint=sheen(V, F, PLATELT if i == 2 else PLATE), fuse=False, mirror=True, surface="shell")
    for i, (w, col, gl) in enumerate(((-17, PURPLE, None), (25, VENOM, GLOW))):
        r = math.radians(w); q = o * math.cos(r) + y * math.sin(r); P = [E_ + d * ln * h + q * 0.099 for h in (0.18, 0.4, 0.62)]; b.add(f"seam{i}", lick(P, [0.002, 0.0085, 0.002], q, 0.8), col, "arm{s}", fuse=False, mirror=True, glow=gl)
    wr = limb(E_, W_, 0.098, 0.084, 0.012); wound(b, "bind", wr, [(0.42, 0.12, 100, -0.016), (0.58, -0.06, 100, -0.006), (0.84, 0.05, 80, 0.0), (0.7, 0.13, 95, 0.004)], "arm{s}", wide=0.23, lift=0.004, mirror=True)
    for i, (t, L) in enumerate(((-0.55, 0.06), (0.0, 0.075), (0.5, 0.06))):                                # venom that runs onto the back of the hand
        p = W_ + hd * 0.012 - f * s * 0.66 + x * t * s; b.add(f"ooze{i}", lick([p + f * 0.01, p + hd * L * 0.4 - f * 0.012, p + hd * L * 0.75 - f * 0.012, p + hd * L * 1.15 - f * 0.006], [0.0055, 0.0085, 0.0055, 0.002], f, 0.8), VENOM, "arm{s}", fuse=False, mirror=True, glow=GLOW)
    for i, (z, e, L) in enumerate(((0.56, (0.1, 1, 0), 0.1), (0.515, (0.5, 0.9, 0), 0.105), (0.505, (-0.35, 0.9, 0), 0.095))):
        e = unit(*e); p = E_ * (1, 1, 0) + (0, 0, z) + e * 0.06; tress(b, f"elbow{i}", [p - e * 0.02 + (0, 0, 0.03), p + e * 0.024 - (0, 0, L * 0.25), p + e * 0.03 - (0, 0, L * 0.65), p + e * 0.05 - (0, 0, L)], [0.02, 0.034, 0.024, 0.0014], [0.012, 0.015, 0.01, 0.001], "arm{s}", stops=MANE2, ridges=3, face=e, n=9, m=12, seed=i, mirror=True)


EYE = [(-1.05, -0.62), (-0.5, 0.0), (0.05, 0.36), (0.6, 0.66), (1.05, 0.72), (0.9, 0.0), (0.45, -0.6), (-0.15, -0.85), (-0.7, -0.88)]


def okidaimyo(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_head(b); torso = b.skin(0.0095); face = sibling("abyssaurus").only(b, ("skull", "cheek", "brow", "muzzle", "bridge", "jaw"), 0.006)
    add_front(b, torso); add_face(b, face); big = a_.enlarge(b, (0, -0.13, 0.8), 1.2); add_mane(b); tree = b.skin(0.01)
    add_feet(b); add_armour(b); add_chain(b, tree); add_hips(b); add_tail(b)
    b.build(voxel=0.013, smooth=4, band=0.008, wband=0.04)
    p = big(HC + np.array([0.0435, -0.075, 0.0065])); from mathutils.bvhtree import BVHTree
    Q, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(b.back(Q).tolist(), F); iris = lambda u, v: ramp(np.hypot(u * 0.9, v), [(0, "#FBFFC8"), (0.4, EYE_Y), (1, "#9CE03C")])
    eyes_of(b, skin, p, (0.38, -0.92, 0.02), (0.0365, 0.0185), EYE, [(None, iris, (0.8, 0.9, 0.3)), (oval(0.1, 0.46, (-0.05, -0.1), n=10), "#3C5418", None)], INK, brow=(0.05, 0.5), line=0.52, fine=0.016, rim=1.26, base=0.005, shut="#0B0E0D")
    add_arms(b); ob = b.build(voxel=0.0132, smooth=4, band=0.008, wband=0.04, name="arms"); ease(ob, {"arm": 0.72})
    k.export(out)


if __name__ == "__main__":
    okidaimyo(*args())
