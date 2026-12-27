# Throjutsu (No. 2538 of our own, grown from Throh) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/throjutsu.py -- <the export's Throjutsu.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2538-Throjutsu.jpg): the judoka grown into a red ogre of a man: a
# low scowling head with two stubs of horn sunk between great shoulders, bare arms as thick as its thighs, scabbed with
# plates of hard red hide and ending in shovels of hands; a grey gi with its sleeves torn off and its hem in rags, pale
# lapels, torn pale trousers, bare feet; and what a player must see first, two black belts edged in gold, one round the
# waist and one tied across the chest.
# The frame of the two fighters grown is here: sawkendo.py takes it through sibling("throjutsu"): strap (a belt laid on
# the body, its trim crisp), sash (a hanging end, the same on both faces), ragged (a torn sleeve, hem or cuff), foot,
# hand, scowl (the head) with firm (its mouth), and brute_eyes; brute and brute_mouth, the first head, are kept as they were.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, unit, spline, frames, outward, inside, smoothstep, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady, lay_eyes, lick = gl.steady, gl.lay_eyes, sibling("kirinine").lick
Rocks = sibling("cranialith").Rocks

RED, RED_LT, RED_DK, SHADE = "#8F3137", "#A04046", "#68212A", "#40131A"
HIDE = ("#713C4C", "#9A5560", "#4F2733")                     # the plates of hard hide: their tone, lit, in shade: duller than the skin (they part in the shiny)
GI, GI_DK, PALE, PALE_DK = "#625F5A", "#45423F", "#C8C0B1", "#A39B8D"
BELT, BELT_LT, GOLD = "#1D1D1F", "#2C2C2E", "#E0AE3E"
NAIL, INK, EYE = "#BC7A72", "#1E0A0E", "#F4EBD4"


# ==== the frame of the two fighters ==========================================================================================
def strap(b, name, tree, pts, width, trim, cloth, bone="body", closed=False, lift=0.008, sunk=0.014, edge=0.18, per=9, surface="cloth", tuck=1.0):
    """A belt laid on the body along pts: each point of it brought down to the skin, its two edges in the trim's colour,
    a little proud of the cloth between them."""
    P = spline(pts, per=per, closed=closed); m = len(P)
    ends = P.copy()
    for g in range(11):                                       # down to the skin, eased along its length, and down again
        near = [tree.find_nearest(Vector(p)) for p in P]; Q = np.array([q[0][:] for q in near]); N = np.array([q[1][:] for q in near])
        if g < 10:
            P = (np.roll(Q, 1, 0) + 2 * Q + np.roll(Q, -1, 0)) / 4 if closed else np.vstack([Q[:1], (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4, Q[-1:]])
    for _ in range(6):
        N = N + 0.5 * (np.roll(N, 1, 0) + np.roll(N, -1, 0)) if closed else np.vstack([N[:1], N[1:-1] + 0.5 * (N[:-2] + N[2:]), N[-1:]])
        N /= np.linalg.norm(N, axis=1, keepdims=True)
    T = np.roll(Q, -1, 0) - np.roll(Q, 1, 0) if closed else np.gradient(Q, axis=0)
    S = np.cross(N, T); S /= np.linalg.norm(S, axis=1, keepdims=True)
    e = 1 - 2 * edge; W = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(width))), np.atleast_1d(width))
    X = [(-1, 0.45, 0), (-0.95, 1.1, 0), (-e - 0.02, 1.1, 0), (-e, 0.72, 1), (0, 0.85, 1), (e, 0.72, 1), (e + 0.02, 1.1, 0), (0.95, 1.1, 0), (1, 0.45, 0)]
    V, C = [], []; tr, cl = srgb(trim), srgb(cloth)
    for i in range(m):
        G = []
        for u, h, c in X:
            q = Q[i] + S[i] * u * W[i] / 2; q = q + N[i] * ((np.array(tree.find_nearest(Vector(q))[0]) - q) @ N[i]) * tuck
            G.append(q); V.append(q + N[i] * lift * h); C.append(cl if c else tr)
        for q in G[::-1]:
            V.append(q - N[i] * sunk); C.append(tr)
    r = 2 * len(X); F = [[i * r + j, i * r + (j + 1) % r, ((i + 1) % m) * r + (j + 1) % r, ((i + 1) % m) * r + j] for i in range(m if closed else m - 1) for j in range(r)]
    if not closed:
        F += [list(range(r))[::-1], [(m - 1) * r + j for j in range(r)]]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.array(C), fuse=False, surface=surface)


def girdle(b, name, tree, c, z, high, trim, cloth, bone="body", lift=0.008, sunk=0.016, edge=0.18, slope=0.0, least=None, n=72, surface="cloth"):
    """A belt or a brow's band drawn level round a trunk, upright and even, clear of whatever swells beneath it: slope is
    how much higher its front stands than its back, least(direction) a cloth it must lie outside of."""
    c = np.array([c[0], c[1], 0.0]); A = np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi; R = []
    D = np.stack([np.sin(A), -np.cos(A), 0 * A], 1); Z = z + slope * 0.5 * np.cos(A)
    for d, h in zip(D, Z):
        r = [0.02]
        for t in (-0.5, -0.25, 0, 0.25, 0.5):
            q = tree.ray_cast(Vector(c + d * 0.5 + np.array([0, 0, h + t * high])), Vector(-d))
            if q[0] is not None:
                r.append(float((np.array(q[0]) - c) @ d))
        R.append(max(max(r), least(d) if least else 0))
    R = np.array(R)
    for _ in range(6):
        R = np.maximum((np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4, R - 0.0015)
    e = 1 - 2 * edge; X = [(-1, 0.45, 0), (-0.95, 1.1, 0), (-e - 0.02, 1.1, 0), (-e, 0.72, 1), (0, 0.85, 1), (e, 0.72, 1), (e + 0.02, 1.1, 0), (0.95, 1.1, 0), (1, 0.45, 0)]
    V, C = [], []; tr, cl = srgb(trim), srgb(cloth); r = 2 * len(X)
    for d, h, q in zip(D, Z, R):
        V += [c + d * (q + lift * k) + np.array([0, 0, h + u * high / 2]) for u, k, _ in X]; C += [cl if t else tr for _, _, t in X]
        V += [c + d * (q - sunk) + np.array([0, 0, h + u * high / 2]) for u, _, _ in X[::-1]]; C += [tr] * len(X)
    F = [[i * r + j, i * r + (j + 1) % r, ((i + 1) % n) * r + (j + 1) % r, ((i + 1) % n) * r + j] for i in range(n) for j in range(r)]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.array(C), fuse=False, surface=surface)


def sash(b, name, pts, width, trim, cloth, bone="body", face=(0, -1, 0), thick=0.014, edge=0.18, twist=None, n=26, shut=True, surface="cloth", torn=0.0):
    """A belt's free end, or a fold of its knot: a flat band along pts, trimmed on both its faces and across its end."""
    L = spline(pts, n=n); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(width))), np.atleast_1d(width))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); cut = s[-1] - edge * W[-1] * 0.95
    st = np.array(sorted(list(s[s < cut - 0.002]) + ([cut - 0.0004, cut + 0.0004] if shut else []) + [s[-1]])); g = lambda q: np.interp(st, s, q)
    P = np.stack([g(L[:, i]) for i in range(3)], 1); W = g(W); T, A, B = frames(P, face=face); m = len(P)
    if twist is not None:
        w = np.radians(np.interp(st / s[-1], np.linspace(0, 1, len(twist)), twist))[:, None]; A, B = A * np.cos(w) + B * np.sin(w), B * np.cos(w) - A * np.sin(w)
    e = 1 - 2 * edge; X = [(-1, 0.6, 0), (-0.93, 1, 0), (-e - 0.02, 1, 0), (-e, 0.75, 1), (e, 0.75, 1), (e + 0.02, 1, 0), (0.93, 1, 0), (1, 0.6, 0)]
    tr, cl = srgb(trim), srgb(cloth); V, C = [], []
    for i in range(m):
        end = shut and st[i] > cut; slip = T[i] * torn * W[i] * (i == m - 1)
        for sgn, row in ((1, X), (-1, X[::-1])):
            for u, h, c in row:
                V.append(P[i] + A[i] * u * W[i] / 2 + B[i] * sgn * h * thick / 2 + slip * u); C.append(cl if c and not end else tr)
    r = 2 * len(X); F = [[i * r + j, i * r + (j + 1) % r, i * r + r + (j + 1) % r, i * r + r + j] for i in range(m - 1) for j in range(r)]
    F += [list(range(r))[::-1], [(m - 1) * r + j for j in range(r)]]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.array(C), fuse=False, surface=surface)


def ragged(b, name, at, teeth, deep, tones, bone, seed=0, nu=91, nv=6, thick=0.012, mirror=False, a=(0.0, 1.0), surface="cloth"):
    """Torn cloth: at(u, v) its surface, v from its whole edge to its torn one, which is bitten back by up to deep of the
    way in teeth unlike one another; tones from the whole edge to the torn."""
    rs = np.random.RandomState(seed); m = teeth * 2 + 1
    ku = np.linspace(0, 1, m); ku[1:-1] += rs.uniform(-0.28, 0.28, m - 2) / m
    kv = np.where(np.arange(m) % 2 == 0, 1.0 - 0.3 * deep * rs.rand(m), 1.0 - deep * (0.65 + 0.35 * rs.rand(m))); kv[-1] = kv[0]
    def shape(u, v):
        return at(a[0] + (a[1] - a[0]) * u, v * np.interp(u, ku, kv))
    V, F = outward(sheet(shape, nu, nv, thick)); v = np.tile(np.linspace(0, 1, nv), nu * 2)
    b.add(name, (V, F), None, bone, tint=ramp(v, tones), fuse=False, mirror=mirror, surface=surface)


def foot(b, c, r, yaw, skin, nail, toes=4, bone="leg{s}"):
    """A bare foot, broad at its toes: c the middle of its sole, r its half width, turned out by yaw degrees."""
    q = math.radians(yaw); fx, fy = np.array([math.cos(q), math.sin(q), 0]), np.array([math.sin(q), -math.cos(q), 0]); c = np.array(c, float)
    P = lambda x, y, z: c + fx * x * r + fy * y * r + np.array([0, 0, z * r])
    b.add("heel", ell(P(0, -0.35, 0.62), (0.78 * r, 0.8 * r, 0.62 * r)), skin, bone, mirror=True)
    b.add("instep", tube([P(0, -0.1, 1.15), P(0, 0.5, 0.85), P(0.02, 1.05, 0.52)], [0.72 * r, 0.7 * r, 0.52 * r]), skin, bone, mirror=True)
    b.add("ball", ell(P(0.03, 1.0, 0.42), (0.98 * r, 0.6 * r, 0.42 * r)), skin, bone, mirror=True)
    big = [(-0.62, 1.68, 0.4), (-0.02, 1.74, 0.32), (0.45, 1.62, 0.29), (0.84, 1.42, 0.26)] if toes == 4 else [(-0.56, 1.7, 0.44), (0.18, 1.74, 0.38), (0.76, 1.52, 0.33)]
    for i, (x, y, w) in enumerate(big):
        b.add(f"toe{i}", ell(P(x, y - 0.1, w * 0.95), (w * r, 0.48 * r, w * 0.95 * r), sub=3), skin, bone, mirror=True)
        b.add(f"nail{i}", ell(P(x, y + 0.2, w * 1.22), (w * 0.62 * r, 0.17 * r, 0.42 * w * r), rot=(38, 0, yaw), sub=2), nail, bone, fuse=False, mirror=True, surface="shell")


def hand(b, tag, bone, wrist, way, palm, size, skin, nail, curl=0.35, spread_=0.16, thumb=1):
    """
    A great hand from its wrist along way, its palm turned toward palm: a fused palm, four loose fingers as thick as
    sausages bent by curl, a thumb on the side thumb (1 or -1) and a nail on each.
    """
    f = unit(*way); n = np.array(palm, float); n = unit(*(n - f * (n @ f))); w = np.cross(f, n) * thumb; s = size; o = np.array(wrist, float)
    M = np.stack([w, f, n], 1); put = lambda S: outward((S[0] @ M.T, S[1]))
    V, F = put(ell((0, 0, 0), (0.5 * s, 0.52 * s, 0.33 * s), deform=boxy(2.5))); b.add(f"palm{tag}", (V + o + f * 0.42 * s, F), skin, bone)
    b.add(f"wrist{tag}", tube([o - f * 0.3 * s, o + f * 0.3 * s], [0.4 * s, 0.42 * s]), skin, bone)
    def digit(i, base, d, side, L, r, bend):
        a = unit(*(d + side)); p1 = base + a * L * 0.45; a2 = unit(*(a * math.cos(bend) + n * math.sin(bend))); p2 = p1 + a2 * L * 0.36; a3 = unit(*(a * math.cos(bend * 2.1) + n * math.sin(bend * 2.1))); p3 = p2 + a3 * L * 0.26
        b.add(f"finger{tag}{i}", outward(tube([base - a * r * 0.6, p1, p2, p3], [r, r * 1.02, r, r * 0.86], seg=12, per=4)), skin, bone, fuse=False)
        out_ = unit(*(np.cross(np.cross(a3, n), a3) * -1.0)); b.add(f"nail{tag}{i}", outward(ell(p3 + a3 * r * 0.34 + out_ * r * 0.62, (r * 0.58, r * 0.58, r * 0.4), sub=2)), nail, bone, fuse=False, surface="shell")
    for i, u in enumerate((0.72, 0.25, -0.22, -0.66)):
        digit(i, o + f * 0.82 * s + w * u * 0.52 * s, f, w * u * spread_, (0.62, 0.68, 0.64, 0.54)[i] * s, 0.158 * s, curl * 1.5)
    digit(4, o + f * 0.32 * s + w * 0.42 * s + n * 0.08 * s, f * 0.75, w * 0.85 + n * 0.3, 0.6 * s, 0.18 * s, curl * 0.8)


def brute(b, H, s, skin, light, dark, shade, jaw=1.0):
    """The scowling head, s its half width: a skull, a jaw like a shovel, a brow that hangs over the eyes on a slope to the
    nose, a broad nose and a hard mouth. The forebears' dark bar over the eyes is kept as the shade under that brow."""
    P = lambda x, y, z: H + np.array([x, y, z]) * s
    b.add("skull", ell(P(0, 0.08, 0.2), (0.95 * s, 1.06 * s, 0.92 * s)), skin, "head")
    b.add("face", ell(P(0, -0.26, -0.2), (0.86 * s, 0.76 * s, 0.7 * s), deform=boxy(2.4)), skin, "head")
    b.add("jaw", ell(P(0, -0.3, -0.66), (0.86 * s * jaw, 0.74 * s, 0.46 * s), deform=boxy(2.8)), skin, "head")
    b.add("chin", ell(P(0, -0.86, -0.84), (0.46 * s, 0.24 * s, 0.24 * s)), skin, "head")
    b.add("brow", tube([P(0.86, -0.48, 0.32), P(0.52, -0.92, 0.25), P(0.12, -1.06, 0.02)], [0.17 * s, 0.215 * s, 0.17 * s]), light, "head", mirror=True)
    b.add("cheek", ell(P(0.6, -0.68, -0.32), (0.27 * s, 0.24 * s, 0.17 * s)), skin, "head", mirror=True)
    b.add("nose", tube([P(0, -0.98, 0.02), P(0, -1.2, -0.16), P(0, -1.24, -0.28)], [0.16 * s, 0.2 * s, 0.19 * s]), light, "head")
    b.add("nostril", ell(P(0.23, -1.08, -0.3), (0.16 * s, 0.17 * s, 0.13 * s), sub=3), light, "head", mirror=True)
    b.add("lip", tube([P(-0.42, -0.92, -0.74), P(0, -1.06, -0.62), P(0.42, -0.92, -0.74)], [0.09 * s, 0.13 * s, 0.09 * s]), skin, "head")
    # the shade under the brow, sloping to the nose
    def under(Q):
        x, y, z = np.abs(Q[:, 0] - H[0]) / s, (Q[:, 1] - H[1]) / s, (Q[:, 2] - H[2]) / s
        top = 0.04 + 0.3 * np.clip(x - 0.12, 0, 0.8)
        return inside(z - top, 0.03) * inside(top - 0.36 - z + 0.12 * x, 0.05) * inside(0.14 - x, 0.03) * inside(x - 0.82, 0.05) * (y < -0.3)
    b.paint(under, shade, on=["face", "brow", "cheek", "skull", "nose"])
    # and the shade under the nose and beneath the lower lip, which draw the mouth's hard shape
    b.paint(lambda Q: 0.75 * inside(np.hypot((Q[:, 0] - H[0]) / (0.36 * s), (Q[:, 2] - H[2] + 0.405 * s) / (0.05 * s)) - 1, 0.25) * (Q[:, 1] < H[1] - 0.7 * s), shade, on=["face", "nose", "nostril", "lip"])
    b.paint(lambda Q: 0.6 * inside(np.hypot((Q[:, 0] - H[0]) / (0.4 * s), (Q[:, 2] - H[2] + 0.8 * s) / (0.05 * s)) - 1, 0.3) * (Q[:, 1] < H[1] - 0.7 * s), shade, on=["face", "jaw", "chin", "lip"])


def brute_mouth(b, H, s, ink):
    """A hard line of a mouth, down at its corners, cast on the face in short lengths."""
    P = lambda x, y, z: H + np.array([x, y, z]) * s
    b.k.decal(P(0.0, -1.1, -0.545), (0, -1, -0.05), (0.6 * s, 0.17 * s), ink, eps=0.0036, rings=10, segs=88,
              outline=arch(0.3))


def arch(t):
    """A frown's outline: a bow, thick at its middle, that holds the patch's own middle."""
    top = [(x, 0.32 - 0.8 * x * x) for x in np.linspace(-0.98, 0.98, 21)]; low = [(x, 0.32 - 0.8 * x * x - t * 2 * (1 - 0.6 * x * x)) for x in np.linspace(0.98, -0.98, 21)]
    from sculptkit import polygon
    return polygon(top + low)


BROWED = [(-1.0, -0.42), (-0.55, -0.02), (0.1, 0.42), (0.75, 0.86), (1.02, 0.72), (0.96, 0.05), (0.6, -0.62), (-0.05, -0.92), (-0.7, -0.84)]


def brute_eyes(b, H, s, white, iris, ink, lid, big=1.0):
    """Five states of the eyes under that brow: pale, a dark pupil close to the nose, the brow's slope their top edge."""
    k = b.k; E = []; CW, CI, CK = srgb(white), srgb(iris), srgb(ink)
    for q in (1, -1):
        n = unit(0.42 * q, -0.9, 0.06); E.append((steady(k, H + np.array([0.43 * q, -0.95, -0.02]) * s, n, reach=0.0022), n))
    def look(u, v):
        c = np.tile(CW, (len(u), 1)); r = np.hypot((u + 0.14) / 0.46, (v + 0.06) / 0.72)
        c[r < 1] = CI; c[r < 0.62] = CK
        return c
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.285 * s * big, 0.215 * s * big), BROWED, look, lid, ink, rimwide=1.2, shut=1.0, line=0.21 if state in ("Shut", "Smile") else 0.17, rings=24, segs=80, lift=-0.0008))


# ==== Throjutsu ==============================================================================================================
SC = 0.885                                                     # his measures below, brought to the skeleton
H, HS = np.array([0.0, -0.084, 0.738]), 0.064                  # a small head, sunk between the shoulders to its jaw


def trunk(b):
    b.add("belly", ell((0, 0.004, 0.432), (0.15, 0.122, 0.132), deform=boxy(2.4)), GI, "body")
    b.add("chest", ell((0, 0.008, 0.555), (0.184, 0.126, 0.118), deform=boxy(2.4)), GI, "body")
    b.add("back", ell((0, 0.05, 0.602), (0.168, 0.09, 0.112)), GI, "body")
    b.add("yoke", ell((0, 0.05, 0.662), (0.13, 0.076, 0.08)), GI, "body")
    b.add("shoulder", ell((0.162, 0.012, 0.63), (0.078, 0.084, 0.064), rot=(0, 14, 0)), GI, "body", mirror=True)
    b.add("hips", ell((0, 0.008, 0.315), (0.134, 0.108, 0.076)), PALE, "body")


def skirt_at(a, z, lift=0.0):
    """The gi's skirt: a turns round it from straight ahead (0 to 1 is once round), z its height."""
    q = 2 * math.pi * np.asarray(a, float); g = np.clip(0.402 - np.asarray(z, float), 0, 1)
    return np.stack([np.sin(q) * (0.15 + 0.22 * g + lift), 0.004 - np.cos(q) * (0.125 + 0.25 * g + lift), z + 0 * q], -1)


def add_legs(b):
    b.add("thigh", tube([(0.076, 0.008, 0.3), (0.104, -0.014, 0.205), (0.11, -0.002, 0.13)], [0.08, 0.076, 0.064]), PALE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.112, 0.0, 0.145), (0.116, 0.004, 0.066)], [0.05, 0.046]), RED, "leg{s}", mirror=True)
    b.paint(lambda P: inside(P[:, 2] - 0.126, 0.004), RED, on=["thigh", "shin"])
    foot(b, (0.122, -0.008, 0.0), 0.06, 16, RED, NAIL)
    def cuff(u, v):
        q = 2 * math.pi * u + 3.0; z = 0.152 - 0.072 * v; r = 0.0685 + 0.008 * v
        return np.stack([0.111 + r * np.cos(q), -0.002 + 1.02 * r * np.sin(q), z], -1)
    ragged(b, "cuff", cuff, 7, 0.5, [(0, PALE), (0.55, PALE), (1, PALE_DK)], "leg{s}", seed=5, nu=71, nv=4, mirror=True, a=(-0.006, 1.006))


ARM = {1: dict(E=(0.284, 0.012, 0.458), F=(0.304, -0.012, 0.385), W=(0.3, -0.052, 0.3), way=(-0.08, -0.3, -1), palm=(-0.9, 0.1, 0.1), curl=0.42),
       -1: dict(E=(0.28, 0.004, 0.462), F=(0.286, -0.06, 0.408), W=(0.268, -0.128, 0.372), way=(0.5, -0.85, -0.05), palm=(-0.85, -0.5, 0.12), curl=0.42)}


def add_arms(b):
    """The arms, a mesh of their own, with their scabs of hide."""
    for s, J in ARM.items():
        m = np.array([s, 1, 1.0]); bone, side = ("armR", "R") if s > 0 else ("armL", "L"); E, Fo, W = (np.array(J[q]) * m for q in "EFW")
        b.add("delt" + side, ell(np.array((0.24, 0.004, 0.6)) * m, (0.077, 0.09, 0.086), rot=(0, 22 * s, 0)), RED, bone)
        b.add("upper" + side, tube([np.array((0.248, 0.006, 0.58)) * m, np.array((0.268, 0.008, 0.518)) * m, E], [0.079, 0.077, 0.062]), RED, bone)
        b.add("fore" + side, tube([E, Fo, Fo * 0.35 + W * 0.65, W], [0.06, 0.076, 0.062, 0.05]), RED, bone)
        hand(b, side, bone, W, np.array(J["way"]) * m, np.array(J["palm"]) * m, 0.112, RED, NAIL, curl=J["curl"])
    b.paint(lambda P: 0.55 * inside(P[:, 2] - 0.476, 0.03) * inside(0.424 - P[:, 2], 0.03) * inside(np.abs(P[:, 0]) - 0.272, 0.02), RED_DK, on=["upper", "fore"])
    rocks = Rocks(b, b.skin(0.0084, 3), 11)
    up = (0.2, 0, 1)
    for i, (p, a, c, h) in enumerate((((0.292, -0.087, 0.65), 0.029, 0.031, 0.014), ((0.32, -0.03, 0.603), 0.024, 0.026, 0.013), ((0.264, -0.104, 0.592), 0.019, 0.02, 0.011), ((0.31, 0.046, 0.634), 0.027, 0.029, 0.014),
                                      ((0.32, 0.04, 0.564), 0.02, 0.022, 0.012), ((0.262, 0.104, 0.607), 0.022, 0.024, 0.013))):
        rocks.slab(p, up, a, c, h, HIDE, "arm{s}", mirror=True, name="scab")
    for s, J in ARM.items():
        m = np.array([s, 1, 1.0]); bone = "armR" if s > 0 else "armL"; E, Fo, W = (np.array(J[q]) * m for q in "EFW"); d = unit(*(E - W)); o = unit(s, 0, 0) - d * (d[0] * s); o = unit(*o); x = np.cross(d, o)
        for t, a, r, w, l, h, tip, tilt in ((0.98, 0.05, 0.078, 0.029, 0.047, 0.022, 0.6, 0.3), (0.72, -0.5, 0.084, 0.025, 0.034, 0.017, 0.35, 0.12), (0.7, 0.62, 0.084, 0.022, 0.031, 0.016, 0.3, 0.1),
                                            (0.48, 0.05, 0.084, 0.025, 0.034, 0.018, 0.4, 0.15), (0.34, -0.72, 0.078, 0.018, 0.023, 0.012, 0.0, 0.0), (0.22, 0.55, 0.072, 0.019, 0.025, 0.013, 0.0, 0.0)):
            rocks.slab(W + (E - W) * t + (o * math.cos(a) + x * math.sin(a)) * r, d, w, l, h, HIDE, bone, tip=tip, tilt=tilt, name="plate")


def scowl(b, H, s, skin, light, shade, jaw=1.0):
    """The head of the two as they are now, after brute's (jaw: how wide its jaw is beside Throjutsu's): a longer, heavier jaw as wide as the skull, a square chin thrust out, a thick lower lip; no
    shade is painted about the mouth, which is a line alone (brute's, small, read as a moustache)."""
    P = lambda x, y, z: H + np.array([x, y, z]) * s
    b.add("skull", ell(P(0, 0.08, 0.2), (0.95 * s, 1.06 * s, 0.92 * s), deform=boxy(2.2)), skin, "head")
    b.add("face", ell(P(0, -0.26, -0.24), (0.9 * s, 0.78 * s, 0.74 * s), deform=boxy(2.5)), skin, "head")
    b.add("jaw", ell(P(0, -0.26, -0.78), (1.05 * jaw * s, 0.82 * s, 0.5 * s), deform=boxy(3.0)), skin, "head")
    b.add("chin", ell(P(0, -0.82, -1.02), (0.56 * s, 0.32 * s, 0.26 * s), deform=boxy(2.4)), skin, "head")
    b.add("brow", tube([P(0.88, -0.48, 0.34), P(0.52, -0.94, 0.27), P(0.12, -1.08, 0.04)], [0.19 * s, 0.24 * s, 0.19 * s]), light, "head", mirror=True)
    b.add("cheek", ell(P(0.6, -0.7, -0.32), (0.27 * s, 0.24 * s, 0.17 * s)), skin, "head", mirror=True)
    b.add("nose", tube([P(0, -0.98, 0.04), P(0, -1.24, -0.12), P(0, -1.32, -0.24)], [0.18 * s, 0.24 * s, 0.25 * s]), light, "head")
    b.add("nostril", ell(P(0.29, -1.12, -0.27), (0.2 * s, 0.22 * s, 0.16 * s), sub=3), light, "head", mirror=True)
    b.add("jawend", ell(P(0.7 * jaw, -0.46, -0.92), (0.36 * s, 0.4 * s, 0.32 * s)), skin, "head", mirror=True)
    b.add("lip", tube([P(-0.56, -0.86, -0.86), P(-0.3, -1.02, -0.73), P(0, -1.07, -0.7), P(0.3, -1.02, -0.73), P(0.56, -0.86, -0.86)], np.array([0.07, 0.11, 0.125, 0.11, 0.07]) * s), skin, "head")
    def under(Q):
        x, y, z = np.abs(Q[:, 0] - H[0]) / s, (Q[:, 1] - H[1]) / s, (Q[:, 2] - H[2]) / s
        top = 0.04 + 0.3 * np.clip(x - 0.12, 0, 0.8)
        return 0.85 * inside(z - top, 0.03) * inside(top - 0.3 - z + 0.12 * x, 0.05) * inside(0.2 - x, 0.04) * inside(x - 0.72, 0.05) * (y < -0.3)
    b.paint(under, shade, on=["face", "brow", "cheek", "skull", "nose"])


def add_head(b):
    s = HS; P = lambda x, y, z: H + np.array([x, y, z]) * s
    b.add("neck", tube([(0, 0.02, 0.6), (0, -0.004, 0.665), (0, -0.042, 0.72)], [0.114, 0.103, 0.085]), RED, "head")
    scowl(b, H, s, RED, RED_LT, SHADE)
    # the ears, small and pointed
    b.add("ear", ell(P(1.03, 0.02, 0.0), (0.1 * s, 0.2 * s, 0.32 * s), rot=(-18, 0, 20), sub=3), RED_LT, "head", mirror=True)
    # a stub of horn at each temple out of a scab of hide
    b.add("horn", lick([P(0.66, -0.18, 0.68), P(0.84, -0.18, 0.9), P(0.94, -0.15, 1.08), P(0.98, -0.12, 1.27)], [0.33 * s, 0.31 * s, 0.21 * s, 0.012 * s], (0.3, -1, 0), 0.85), RED_LT, "head", fuse=False, mirror=True, surface="shell")


FROWN = ((-0.66, -0.82), (-0.5, -0.7), (-0.22, -0.635), (0.0, -0.62), (0.22, -0.635), (0.5, -0.7), (0.66, -0.82))


def firm(b, tree, H, s, ink, crease, mouth=FROWN, wide=0.052):
    """The mouth on that head: one clean line, firm and drawn down at both its corners; the nose's foot and the folds beside it, in
    the skin's shade."""
    a_ = sibling("simisylvan"); at = a_.front_of(tree, H[1] - 0.1 * s, 0.95 * s, 0.08)
    a_.line(b, at, "mouth", [(x * s, H[2] + z * s) for x, z in mouth], wide * s, ink, "head", 0.0045, 0.008, n=20)
    a_.line(b, at, "nosefoot", [(x * s, H[2] + z * s) for x, z in ((-0.42, -0.3), (-0.26, -0.45), (0.0, -0.5), (0.26, -0.45), (0.42, -0.3))], 0.027 * s, crease, "head", 0.0032, 0.008, n=16)
    for q in (1, -1):
        a_.line(b, at, f"fold{q}", [(q * x * s, H[2] + z * s) for x, z in ((0.5, -0.22), (0.66, -0.4), (0.74, -0.62))], 0.024 * s, crease, "head", 0.003, 0.008, n=12)


def brow_plates(b, tree):
    s = HS; rocks = Rocks(b, tree, 4); P = lambda x, y, z: H + np.array([x, y, z]) * s
    for p, a, c, h in ((P(0.66, -0.62, 0.72), 0.018, 0.015, 0.011), (P(0.93, -0.3, 0.52), 0.015, 0.015, 0.01), (P(0.96, -0.3, -0.7), 0.014, 0.018, 0.009)):
        rocks.slab(p, (0.2, 0.2, 1), a, c, h, HIDE, "head", mirror=True, name="crown")


def add_cloth(b, tree):
    # the skirt of the gi, in rags, and the lapel's end on it
    ragged(b, "skirt", lambda u, v: skirt_at(u + 0.5, 0.414 - 0.165 * v), 13, 0.3, [(0, GI), (0.6, GI), (1, GI_DK)], "body", seed=2, nu=131, nv=7, thick=0.013)
    # the lapels: down from the shoulder, across the breast and under the belt; the other tucked under it
    L = [(0.02, -0.2, 0.385), (-0.006, -0.2, 0.43), (0.012, -0.2, 0.487), (0.056, -0.18, 0.565), (0.1, -0.12, 0.65), (0.112, 0.0, 0.73), (0.07, 0.085, 0.76), (0, 0.105, 0.765), (-0.07, 0.085, 0.76), (-0.112, 0.0, 0.73), (-0.1, -0.12, 0.65), (-0.058, -0.18, 0.565), (-0.018, -0.2, 0.505)]
    strap(b, "lapel", tree, [(-0.03 + x, y, z) if z < 0.53 else (x, y, z) for x, y, z in L], 0.037, PALE_DK, PALE, edge=0.1, lift=0.008)
    hang = [(-0.042, 0.33), (-0.052, 0.27), (-0.06, 0.212)]
    b.add("lapelend", outward(sheet(lambda u, v: skirt_at(np.arcsin(np.clip((np.interp(v, [0, 0.5, 1], [q[0] for q in hang]) + (u - 0.5) * 0.036) / 0.162, -1, 1)) / (2 * math.pi), 0.402 - 0.145 * v - 0.006 * u, 0.007), 5, 9, 0.013)), PALE, "body", fuse=False, surface="cloth")
    # the torn armholes standing off the shoulders
    def hole(u, v):
        q = math.radians(-35) + math.radians(250) * u; r = 0.0965 + 0.013 * v
        c = np.array([0.176, 0.006, 0.594]); out_ = 0.014 + 0.05 * v
        return np.stack([c[0] + out_ + 0.03 * np.sin(q) * v, c[1] - 0.98 * r * np.cos(q), c[2] + r * np.sin(q) - 0.012 * v], -1)
    ragged(b, "armhole", hole, 7, 0.62, [(0, GI), (0.6, GI), (1, GI_DK)], "body", seed=9, nu=71, nv=5, thick=0.013, mirror=True)


def add_belts(b, tree):
    # the belt across the chest: over the +X shoulder and down to the other hip, all the way round; a second length from
    # the knot to the +X side
    KN = np.array([0.024, -0.134, 0.556])
    A = [(0.024, -0.2, 0.556), (-0.055, -0.2, 0.512), (-0.14, -0.12, 0.468), (-0.2, 0.0, 0.45), (-0.14, 0.15, 0.475), (-0.03, 0.2, 0.555), (0.065, 0.18, 0.64), (0.13, 0.08, 0.715), (0.138, -0.04, 0.7), (0.1, -0.15, 0.645)]
    strap(b, "chestbelt", tree, A, 0.056, GOLD, BELT, closed=True, lift=0.0165, sunk=0.012)
    B = [(0.024, -0.2, 0.556), (0.085, -0.18, 0.512), (0.16, -0.1, 0.474), (0.2, 0.01, 0.458), (0.14, 0.14, 0.48), (0.03, 0.2, 0.53)]
    strap(b, "sidebelt", tree, B, 0.054, GOLD, BELT, lift=0.0135, sunk=0.012)
    girdle(b, "belt", tree, (0, 0.004), 0.385, 0.056, GOLD, BELT, lift=0.012, least=lambda d: 1 / math.hypot(d[0] / 0.166, d[1] / 0.146))
    f = (0.12, -1, 0.1)
    def knot(tag, K, w):
        b.add(f"knot{tag}", outward(ell(K + (0, 0.004, 0), (0.5 * w, 0.36 * w, 0.46 * w), sub=3)), BELT, "body", fuse=False, surface="cloth")
        K2 = np.array(K)
        sash(b, f"fold{tag}a", [K2 + np.array(q) * w for q in ((-0.62, 0.1, 0.42), (-0.3, -0.36, 0.3), (0.12, -0.46, 0.0), (0.42, -0.24, -0.4), (0.5, 0.1, -0.62))], [0.62 * w, 0.72 * w, 0.72 * w, 0.6 * w, 0.4 * w], GOLD, BELT, face=f, shut=False, n=16, edge=0.17)
        sash(b, f"fold{tag}b", [K2 + np.array(q) * w for q in ((0.6, 0.12, 0.38), (0.32, -0.2, 0.42), (-0.05, -0.3, 0.42), (-0.42, -0.1, 0.1))], [0.4 * w, 0.52 * w, 0.52 * w, 0.4 * w], GOLD, BELT_LT, face=f, shut=False, n=14, edge=0.18)
    knot("chest", KN + (0, -0.016, 0), 0.068)
    sash(b, "chestend", [KN + (0.004, -0.014, -0.014), KN + (0.012, -0.03, -0.056), KN + (0.016, -0.03, -0.112)], [0.038, 0.045, 0.049], GOLD, BELT, face=f)
    W = np.array([-0.012, -0.147, 0.385]); knot("waist", W, 0.071)
    sash(b, "endlong", [W + (0.012, -0.004, -0.012), W + (0.038, -0.03, -0.068), W + (0.054, -0.044, -0.142), W + (0.058, -0.044, -0.218)], [0.043, 0.05, 0.054, 0.058], GOLD, BELT, face=(0.25, -1, 0.1))
    sash(b, "endshort", [W + (-0.01, -0.004, -0.012), W + (-0.03, -0.03, -0.062), W + (-0.038, -0.042, -0.125), W + (-0.036, -0.042, -0.184)], [0.042, 0.048, 0.052, 0.055], GOLD, BELT, face=(-0.05, -1, 0.1))


def throjutsu(src, out):
    k = Kit(src, coat="skin")
    b = Bird(k, SC)
    trunk(b); tree = b.skin(0.0084, 6); add_legs(b); add_head(b)
    # the bare breast between the lapels, two slabs of muscle parted by a shade
    b.paint(lambda P: inside(np.abs(P[:, 0] + 0.004) - np.interp(P[:, 2], [0.51, 0.59, 0.66], [0.012, 0.056, 0.1]), 0.004) * inside(0.51 - P[:, 2], 0.004) * (P[:, 1] < 0.0) * (P[:, 2] < 0.66), RED)
    b.paint(lambda P: 0.7 * inside(np.abs(P[:, 0] + 0.004) - 0.005, 0.006) * inside(P[:, 2] - 0.605, 0.02) * (P[:, 1] < -0.05), RED_DK, on=["chest"])
    b.paint(lambda P: 0.5 * inside(P[:, 2] - 0.655, 0.012) * inside(0.61 - P[:, 2], 0.02) * (P[:, 1] < -0.03), RED_DK, on=["neck"])
    head = b.skin(0.0074, 3); brow_plates(b, head); firm(b, head, H, HS, "#35101A", "#742831"); add_cloth(b, tree); add_belts(b, tree)
    b.build(voxel=0.0074, smooth=3, band=0.007, wband=0.035)
    brute_eyes(b, H * SC, HS * SC, EYE, "#8C8478", INK, "#84303A", big=1.06)
    add_arms(b)
    b.build(voxel=0.0088, smooth=3, band=0.006, name="arms")
    k.export(out)


if __name__ == "__main__":
    throjutsu(*args())
