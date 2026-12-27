# Majesthound (No. 2676 of our own, grown from Furfrou) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/majesthound.py -- <the export's Majesthound.glb> <out.glb>
# From its drawing and its three views, whose side is measured in its own pixels (px): a tall hound on four long bare legs
# under a cream coat never cut again. The coat is worn in layers, each one closed sheet whose hem alone parts into long
# locks (pelt): over the back and the haunches, over the shoulders and the breast to a point, round the neck, and a train
# that falls from the croup to the ground behind it. On its head, turned a little aside, a long quiet face with a brown
# nose, silken ears, and a tall pompadour: great locks in two tones (wisp) that leave the brow together, sweep up and back
# over the skull and part near their points, the lowest rolled down the nape. The tail is one more such lock, with two laid
# along it. Measured in its own height.
# `tress` is other scripts' too (sibling("majesthound").tress): it and the colours it reads stay as they are.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from sculptkit import Kit, ell, tube, srgb, unit, spline, frames, smoothstep, inside, outward, sibling, args

ex = sibling("excavabbit")
Bird, ramp, eyes_of, lick, so = ex.Bird, ex.ramp, ex.eyes_of, ex.lick, ex.so
lx = sibling("luxio")

CREAM, LIGHT, SHADE, DEEP = "#E2DBCD", "#F3F0E9", "#C7BDAC", "#ABA191"
COAT = [(0, CREAM), (0.4, "#E4DDD0"), (0.75, "#ECE8DE"), (1, LIGHT)]; COOL = [(0, CREAM), (0.4, "#D7CFBF"), (0.8, "#E3DCCF"), (1, "#EFECE3")]
FUR, FURLT, FURSH, FURDK = "#DFD4BE", "#EAE2D2", "#C2B092", "#9F8D6F"          # what this sculpt is drawn in: the light held under white, the form in the drawing's own beige
LEG, LEGSH, FACE, FACESH, NOSE, NOSEDK, INK, CLAW = "#CDC5C0", "#A59B97", "#D6C8AF", "#B2A38A", "#85756A", "#4A3D36", "#33291F", "#85786C"


# ---- what a coat is made of -------------------------------------------------------------------------------------------------
def traced(O, per=6):
    """An outline of the picture made smooth between its points: a corner written (x, y, 1) stays sharp."""
    O = [tuple(q) + (0,) * (3 - len(q)) for q in O]; at = [i for i, q in enumerate(O) if q[2]]
    if not at:
        return spline([(x, y, 0) for x, y, _ in O], per=per, closed=True)[:, :2]
    O = O[at[0]:] + O[:at[0]]; O.append(O[0]); at = [i for i, q in enumerate(O) if q[2]]; R = []
    for a, e in zip(at, at[1:]):
        L = np.array([(x, y, 0) for x, y, _ in O[a:e + 1]], float); R.append(spline(L, per=per)[:-1, :2] if len(L) > 2 else L[:1, :2])
    return np.vstack(R)


def swept(pts, w, n=22):
    """The outline of a lock along a curve: half its width at each point, nought at its tip."""
    L = spline([(x, y, 0) for x, y in pts], n=n)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1) * r
    return np.vstack([(L + N)[:-1], L[-1:], (L - N)[:-1][::-1]])


def blown(O, fine):
    """An outline filled with even triangles, and how high each point stands in a balloon of that outline (0 at its rim, 1 at
    its fullest). Gives the points, the triangles, the heights and how many points are the rim's."""
    P = np.asarray(O, float); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]); rim = []
    for i in range(len(P)):                                                  # its sides split evenly, its corners kept
        a, e = P[i], P[(i + 1) % len(P)]; m = max(int(math.ceil(np.linalg.norm(e - a) / fine)), 1); rim += [a + (e - a) * j / m for j in range(m)]
    rim = np.array(rim)
    if (rim[:, 0] * np.roll(rim[:, 1], -1) - np.roll(rim[:, 0], -1) * rim[:, 1]).sum() < 0:
        rim = rim[::-1]
    lo, hi = rim.min(0), rim.max(0); G = [(x + fine / 2 * (j % 2), y) for j, y in enumerate(np.arange(lo[1], hi[1], fine * 0.866)) for x in np.arange(lo[0], hi[0], fine)]; G = np.array(G)
    G = G[lx.in_poly(G[:, 0], G[:, 1], rim)]; far = np.min(np.linalg.norm(G[:, None] - rim[None], axis=2), axis=1); G = G[far > fine * 0.6]
    V = np.vstack([rim, G]); n = len(rim)
    vs, _, T, ids, _, _ = delaunay_2d_cdt([Vector(q) for q in V], [], [list(range(n))], 1, 1e-7)
    back = [i[0] if i else -1 for i in ids]; T = [[back[i] for i in t] for t in T if len(t) == 3]; T = [t for t in T if min(t) >= 0]
    mid = np.array([V[t].mean(0) for t in T]); ok = lx.in_poly(mid[:, 0], mid[:, 1], rim); T = [t for t, k in zip(T, ok) if k]
    N = len(V); L = np.zeros((N, N))
    for t in T:
        for a, e in zip(t, t[1:] + t[:1]):
            L[a, e] = L[e, a] = 1
    q = L[n:]; D = q.sum(1); M = np.diag(D) - q[:, n:]; f = np.linalg.solve(M, np.ones(N - n)) if N > n else np.zeros(0)
    h = np.zeros(N); h[n:] = np.sqrt(np.clip(f, 0, None) / max(f.max(), 1e-9)) if N > n else 0
    return V, T, h, n


def pillow(b, name, O, at, thick, bone, tone, fine=0.0125, back=1.0, rim=0.0022, **kw):
    """The picture's outline O blown up to a cushion, a loose piece: at(u, v, h) stands each of its points in the model, h its
    height off the cushion's own plane, to thick on one side and back of that on the other; tone(u, v, k) its colours."""
    V, T, h, n = blown(O, fine); N = len(V); P = np.vstack([at(V[:, 0], V[:, 1], h * thick + rim), at(V[:, 0], V[:, 1], -h * thick * back - rim)])
    F = T + [[N + i for i in t[::-1]] for t in T] + [[(i + 1) % n, i, N + i, N + (i + 1) % n] for i in range(n)]
    C = tone(V[:, 0], V[:, 1], h); b.add(name, outward((P, F)), None, bone, tint=np.clip(np.vstack([C, C]), 0, 1), fuse=False, **kw)


def pelt(b, name, at, locks, bone, tone, nu=13, nv=24, valley=0.8, thick=0.02, puff=0.012, flick=0.0, closed=True, start=0.0, furrow=(0.4, 0.95), rise=0.05, tip=None, **kw):
    """
    A layer of the coat as one closed sheet: at(u, w) is where it lies, u round it (0 to 1) and w down it from its root (0) to
    its hem (1). Its hem parts into locks, each (its width, how long, how far its point leans aside, -1 to 1): between two of
    them the hem is drawn up to valley, and down each the sheet swells by puff, so that a soft furrow runs up from every
    parting. tone(u, w, s, i) gives the colours: s across the lock (-1 to 1), i its number. tip: round points, as a petal's.
    """
    W = np.array([q[0] for q in locks], float); E = np.concatenate([[0], np.cumsum(W)]) / W.sum(); U, S, I, L = [], [], [], []
    G = [q[3] if len(q) > 3 else valley for q in locks]                       # how far the hem is drawn up after each
    for i, (_, l, lean, *_) in enumerate(locks):
        s = np.linspace(-1, 1, nu)[:-1 if closed or i < len(locks) - 1 else None]; x = np.where(s < lean, (s + 1) / (lean + 1), (1 - s) / (1 - lean)); x = x + 0.075 * np.sin(2 * math.pi * x) if tip is None else (1 - np.abs(s) ** tip) ** 0.9
        U.append(E[i] + (E[i + 1] - E[i]) * (s + 1) / 2); S.append(s); I.append(np.full(len(s), i)); g = np.where(s < lean, G[i - 1] if closed or i else G[i], G[i]); L.append(g + (l - g) * x)
    U, S, I, L = map(np.concatenate, (U, S, I, L)); m = len(U); v = np.linspace(0, 1, nv) ** 0.85; w = v[None] * L[:, None]; u = np.repeat((U[:, None] + start) % 1.0 if closed else U[:, None], nv, 1)
    P = at(u, w); roll = (lambda A, k: np.roll(A, k, 0)) if closed else (lambda A, k: A[np.clip(np.arange(m) - k, 0, m - 1)])
    N = np.cross(roll(P, -1) - roll(P, 1), np.gradient(P, axis=1)); r = np.linalg.norm(N, axis=2, keepdims=True); N = N / np.maximum(r, 1e-9)
    for j in range(4, -1, -1):                                               # at a root drawn together a row takes the next one's way out
        N[:, j] = np.where(r[:, j] < 2e-6, N[:, j + 1], N[:, j])
    mid = P.reshape(-1, 3).mean(0); N *= np.sign(((P - mid) * N).sum() or 1.0)
    if rise >= 1:
        N[:, 0] = (0, 0, 1.0)                                                # a layer that begins along the spine closes over it
    sw = puff * (1 - S[:, None] ** 2) * smoothstep(*furrow, v)[None] + flick * smoothstep(0.7, 1.0, v)[None] ** 1.5 * (1 - S[:, None] ** 2)
    top = P + N * (sw + thick * np.interp(v, [0, 0.1, 0.6, 1], [rise, 1, 0.8, 0.1])[None])[..., None]; low = P + N * (sw * 0.9 - 0.002)[..., None]
    V = np.vstack([top.reshape(-1, 3), low.reshape(-1, 3)]); o = m * nv; F = []; g = lambda i, j: (i % m) * nv + j
    for i in range(m if closed else m - 1):
        for j in range(nv - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [o + g(i, j), o + g(i, j + 1), o + g(i + 1, j + 1), o + g(i + 1, j)]]
        F += [[g(i, 0), o + g(i, 0), o + g(i + 1, 0), g(i + 1, 0)], [g(i, nv - 1), g(i + 1, nv - 1), o + g(i + 1, nv - 1), o + g(i, nv - 1)]]
    if not closed:
        for j in range(nv - 1):
            F += [[g(0, j), g(0, j + 1), o + g(0, j + 1), o + g(0, j)], [g(m - 1, j), o + g(m - 1, j), o + g(m - 1, j + 1), g(m - 1, j + 1)]]
    C = tone(u.ravel(), np.tile(v, m), np.repeat(S, nv), np.repeat(I, nv)); b.add(name, outward((V, F)), None, bone, tint=np.clip(np.vstack([C, C * 0.62]), 0, 1), fuse=False, **kw)


def round_(T, n=400):
    """A closed line through a table of places of the right side, front to back, and their mirrors, walked evenly by u."""
    T = [np.array(q, float) for q in T]; L = spline(T + [q * (-1, 1, 1) for q in T[::-1] if abs(q[0]) > 1e-6], per=12, closed=True); L = np.vstack([L, L[:1]])
    c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); c /= c[-1]
    return lambda u: np.stack([np.interp(np.asarray(u) % 1.0, c, L[:, i]) for i in range(3)], -1)


def cape(R, H, out=0.55, drop=1.25, sweep=0.0):
    """A layer that leaves the ring R, goes out and falls to the hem H; sweep turns its locks round toward the front."""
    def at(u, w):
        u = u - sweep * np.sin(2 * math.pi * u) * w ** 1.5; a = np.sin(np.clip(w / out, 0, 1) * math.pi / 2)[..., None] ** 0.9; r, h = R(u), H(u); P = r * (1 - a) + h * a
        P[..., 2] = r[..., 2] + (h[..., 2] - r[..., 2]) * w ** drop; return P
    return at


def coat(dark=0.0, seed=0.0, root=FURSH, fall=0.3):
    """The colours of a layer: beige where the one above it shades its root, cream, pale at the points; down one side of most
    locks one long shadow with a point, and a darker thread where two of them part."""
    def tone(u, w, s, i):
        C = ramp(w, [(0, root), (0.16, root), (0.36, FUR), (0.8, FUR), (1, FURLT)]); side = np.where(np.sin(i * 2.4 + seed) > 0, 1, -1); on = np.sin(i * 1.7 + seed) > -0.75
        k = (s * side - 0.12 - 1.2 * np.abs(w - 0.68) ** 1.5 * 2.2); k = smoothstep(0.0, 0.16, k) * on * smoothstep(fall, fall + 0.08, w); C = C * (1 - 0.85 * k[:, None]) + srgb(FURSH) * 0.85 * k[:, None]
        e = smoothstep(0.86, 1.0, np.abs(s)) * smoothstep(0.35, 0.75, w); C = C * (1 - 0.7 * e[:, None]) + srgb(FURDK) * 0.7 * e[:, None]
        return C * (1 - dark)
    return tone


def tress(b, name, pts, wide, thick, bone, stops=COAT, ridges=5, face=(0, -1, 0.2), n=30, m=30, seed=0.0, deep=0.13, tone=1.0, mirror=False):
    """A thick lock of combed hair along a curve: wide and thick half its size at each point (nought draws it to a point),
    ridges the strands that run down it, darker in the furrows between them; stops its colours along it."""
    L = spline(pts, n=n); T, A, B = frames(L, face=face); t = np.linspace(0, 1, n); f = lambda q: np.maximum(np.interp(t, np.linspace(0, 1, len(q)), q), 0.0012); w, h = f(wide), f(thick)
    a = np.linspace(0, 2 * math.pi, m, endpoint=False); p = ridges * a[None] + 0.8 * np.sin(2 * a[None] + 3 * t[:, None] + seed) + 1.6 * t[:, None] + seed; r = np.abs(np.cos(p / 2)) ** 0.8; g = 1 - deep + deep * 1.3 * r
    V, F = ex.solid(L[:, None] + A[:, None] * (np.cos(a)[None] * w[:, None] * g)[..., None] + B[:, None] * (np.sin(a)[None] * h[:, None] * g)[..., None])
    C = ramp(np.repeat(t, m), stops) * (0.86 + 0.17 * r.ravel())[:, None]; C = np.vstack([C, C[:1], C[-1:]]) * tone
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="hair", mirror=mirror)


def wisp(b, name, pts, wide, thick, bone, face, seed=0.0, shade=-0.05, n=30, m=20, ridges=3, deep=0.09, root=FURSH, dark=FURSH, mirror=False):
    """A great lock of hair in two tones along a curve, its broad side to face: wide and thick half its size at each point,
    drawn to a point where they are nought. The side it curls over is pale; along the other runs one long shadow that ends in
    a point before the lock does, so that its sweep is seen from afar."""
    L = spline(pts, n=n); T, A, B = frames(L, face=face); t = np.linspace(0, 1, n)
    def f(q):
        C = spline([(i, v, 0) for i, v in enumerate(q)], per=12); return np.maximum(np.interp(t * (len(q) - 1), C[:, 0], C[:, 1]), 0.0008)
    w, h = f(wide), f(thick); a = np.linspace(0, 2 * math.pi, m, endpoint=False); s = np.cos(a); g = 1 - deep * (0.5 - 0.5 * np.cos(2 * ridges * a[None] + seed)) * smoothstep(0.08, 0.3, t)[:, None]
    V, F = ex.solid(L[:, None] + A[:, None] * (s[None] * w[:, None] * g)[..., None] + B[:, None] * (np.sin(a)[None] * h[:, None] * g)[..., None])
    C = ramp(np.repeat(t, m), [(0, root), (0.12, root), (0.32, FUR), (0.75, FUR), (1, FURLT)]); s, r = np.tile(s, n), np.repeat(t, m)
    hi = smoothstep(0.3, 0.62, s)[:, None] * smoothstep(0.12, 0.35, r)[:, None]; C = C * (1 - hi) + srgb(FURLT) * hi
    edge = shade + 0.16 * np.sin(4.4 * r + seed); edge = edge + (-1.15 - edge) * smoothstep(0.62, 0.97, r); k = np.clip((edge - s) / (0.14 + 0.4 * smoothstep(0.5, 0.85, r)), 0, 1); k = (k * k * (3 - 2 * k))[:, None]; C = C * (1 - k) + srgb(dark) * k
    C = np.vstack([C, C[:1], C[-1:]]); b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="fur", mirror=mirror)


# ---- Majesthound ------------------------------------------------------------------------------------------------------------
px = lambda X, Y: ((324 - X) / 610, (622 - Y) / 610)                         # a place of the side view: how far back, how high
side = lambda O: [px(q[0], q[1]) + tuple(q[2:]) for q in O]
zoom = lambda O: [px(340 + q[0] / 3.46, q[1] / 3.46) + tuple(q[2:]) for q in O]      # the same, read off its head enlarged
X = 0.072
FORE = {"R": (X, -0.205, 0.0), "L": (X, -0.165, 0.0)}
HIND = {"R": (X + 0.008, 0.235, 0.0), "L": (X + 0.008, 0.13, 0.0)}


class Hound(lx.Beast):
    """The turned head of luxio.py's Beast in a body measured in its own height."""

    def out(self, V):
        return super().out(V) * self.s

    def back(self, P):
        return super().back(np.asarray(P, float) / self.s)

    def add(self, name, shape, colour, bone, tint=None, mirror=False, **kw):
        if self.M is None or isinstance(bone, str):
            return super().add(name, shape, colour, bone, tint=tint, mirror=mirror, **kw)
        V, F = shape; V = np.asarray(V, float); sides = (("R", 1), ("L", -1)) if mirror else (("R", 1),)
        for sd, s in sides:                                                  # a pair that goes with two bones, each side its own
            ex.Bird.add(self, name + sd, (V * (s, 1, 1), F if s > 0 else [f[::-1] for f in F]), colour, (bone[0], bone[1].format(s=sd), bone[2]) if isinstance(bone, tuple) else bone, tint=tint, **kw)


def add_body(b):
    U = FURSH
    b.add("chest", ell((0, -0.2, 0.5), (0.098, 0.13, 0.15)), U, "body")
    b.add("barrel", ell((0, -0.02, 0.485), (0.088, 0.2, 0.108)), U, "body")
    b.add("rump", ell((0, 0.125, 0.48), (0.094, 0.105, 0.11)), U, "body")
    b.add("neck", tube([(0, -0.15, 0.55), (0, -0.2, 0.66), (0, -0.225, 0.76)], [0.095, 0.078, 0.062]), U, "head")
    A = lambda t, s: np.array(t[s])
    b.each("foretop", lambda s: ell((X - 0.004, -0.185, 0.41), (0.046, 0.06, 0.1)), LEG, "leg{s}")
    b.each("fore", lambda s: tube([(X, -0.185, 0.4), (X, -0.178, 0.29), A(FORE, s) + (0, 0.018, 0.17), A(FORE, s) + (0, 0.012, 0.09), A(FORE, s) + (0, 0.0, 0.035)], [0.037, 0.0285, 0.0245, 0.0235, 0.024]), LEG, "leg{s}")
    b.each("thigh", lambda s: ell((X, 0.14 + 0.2 * (HIND[s][1] - 0.18), 0.41), (0.058, 0.085, 0.115), rot=(-14, 0, 0)), LEG, "hind{s}")
    b.each("hind", lambda s: tube([(X, 0.105 + 0.3 * (HIND[s][1] - 0.18), 0.36), (X + 0.004, HIND[s][1] - 0.035, 0.27), A(HIND, s) + (0, 0.046, 0.175), A(HIND, s) + (0, 0.03, 0.09), A(HIND, s) + (0, 0.006, 0.034)], [0.056, 0.039, 0.0255, 0.0235, 0.024]), LEG, "hind{s}")
    for nm, bone, T in (("paw", "leg{s}", FORE), ("hpaw", "hind{s}", HIND)):
        b.each(nm, lambda s, T=T: ell(A(T, s) + (0, -0.02, 0.022), (0.034, 0.046, 0.024)), LEG, bone)
        for i, x in enumerate((-0.0225, -0.0075, 0.0075, 0.0225)):
            t = lambda s, T=T, x=x: A(T, s) + (x, -0.054 + 20 * x * x, 0.0165)
            b.each(f"{nm}toe{i}", lambda s, t=t: ell(t(s), (0.0105, 0.022, 0.0165), sub=3), LEG, bone)
            b.each(f"{nm}claw{i}", lambda s, t=t: lick([t(s) + (0, -0.014, 0.0), t(s) + (0, -0.024, -0.004), t(s) + (0, -0.029, -0.012)], [0.0062, 0.0052, 0.001], (1, 0, 0), 0.9), CLAW, bone, fuse=False, surface="shell")
    legs = ["fore", "hind", "paw", "hpaw", "thigh"]
    b.paint(lambda P: 0.75 * smoothstep(0.22, 0.36, P[:, 2]), LEGSH, on=legs)
    b.paint(lambda P: 0.35 * inside(np.abs(P[:, 0]) - X + 0.01, 0.014) * (P[:, 2] < 0.3), LEGSH, on=legs)


def add_coat(b):
    spine = lambda y: np.interp(y, [-0.24, -0.1, 0.02, 0.1, 0.155, 0.2], [0.58, 0.61, 0.605, 0.598, 0.572, 0.53])
    # over the back and the haunches: its hem from the breast by the elbow, up at the flank, down the haunch to the hock
    H = round_([(0, -0.3, 0.345), (0.062, -0.29, 0.335), (0.112, -0.225, 0.315), (0.122, -0.13, 0.305), (0.108, -0.05, 0.325), (0.1, 0.02, 0.395), (0.112, 0.075, 0.385), (0.126, 0.13, 0.325), (0.12, 0.2, 0.27), (0.075, 0.25, 0.27), (0, 0.262, 0.32)])
    def at(u, w):
        h = H(u + 0.022 * np.sin(2 * math.pi * u) * np.clip(w - 0.3, 0, None) ** 1.3); ys = np.clip(h[..., 1] * 0.8, -0.19, 0.155); z0 = spine(ys); d = 0.5 * (z0 - h[..., 2]); q = np.clip(w / 0.5, 0, 1) * math.pi / 2; r = np.clip((w - 0.5) / 0.5, 0, None)
        a = np.sin(q) * (1 + 0.06 * np.sin(np.clip(r, 0, 1) * math.pi)); z = z0 - d * (1 - np.cos(q)) - r * (z0 - h[..., 2] - d); return np.stack([h[..., 0] * a, ys + (h[..., 1] - ys) * a, z], -1)
    rs = np.random.RandomState(5); lk = [(0.75 + 0.9 * (i % 2) + 0.3 * rs.rand(), 0.98 + 0.1 * (i % 2) + 0.06 * rs.rand(), 0.4 * (1 if i < 10 else -1)) for i in range(20)]
    def haunch(P, nb, bi):
        """The coat over a haunch goes half with the leg under it."""
        P = P / 0.806; k = 0.55 * smoothstep(0.5, 0.33, P[:, 2]) * smoothstep(0.02, 0.1, P[:, 1]); r = smoothstep(-0.05, 0.05, P[:, 0]); w = np.zeros((len(P), nb)); w[:, bi["hindR"]] = k * r; w[:, bi["hindL"]] = k * (1 - r); w[:, bi["body"]] = 1 - k; return w
    pelt(b, "coat", at, lk, haunch, coat(0, 1.0, FUR, 0.52), nu=10, nv=20, valley=0.84, puff=0.011, flick=0.014, furrow=(0.6, 0.98), rise=1.0, surface="fur")
    # over the shoulders and the breast, to one long point before
    R = round_([(0, -0.285, 0.7), (0.07, -0.215, 0.7), (0, -0.13, 0.7)]); H = round_([(0, -0.352, 0.395), (0.07, -0.335, 0.435), (0.13, -0.255, 0.44), (0.142, -0.15, 0.46), (0.122, -0.05, 0.505), (0.075, 0.02, 0.58), (0, 0.05, 0.608)])
    way = [(1.7, 1.1, 0.9), (0.9, 0.98, 0.76), (1.6, 1.12, 0.88), (0.85, 0.98, 0.74), (1.5, 1.13, 0.86), (1.0, 1.0, 0.8)]; gaps = [0.72] + [q[2] for q in way]
    lk = [(2.1, 1.2, 0.0, gaps[0])] + [(w, l, -0.6, g) for w, l, g in way] + [(1.3, 1.08, 0.0, gaps[-1])] + [(w, l, 0.6, g) for (w, l, _), g in zip(way[::-1], gaps[:-1][::-1])]; w0 = lk[0][0] / sum(q[0] for q in lk)
    pelt(b, "mantle", cape(R, H, sweep=0.08), lk, "body", coat(0, 2.0), valley=0.8, puff=0.018, flick=0.022, start=-w0 / 2, furrow=(0.45, 0.95), surface="fur")
    # round the neck
    R = round_([(0, -0.275, 0.77), (0.042, -0.225, 0.78), (0, -0.165, 0.8)]); H = round_([(0, -0.35, 0.545), (0.07, -0.312, 0.565), (0.1, -0.215, 0.575), (0.08, -0.125, 0.61), (0, -0.09, 0.64)])
    way = [(1.6, 1.1, 0.88), (0.9, 0.98, 0.74), (1.5, 1.15, 0.86), (0.9, 1.0, 0.8)]; gaps = [0.74] + [q[2] for q in way]
    lk = [(1.7, 1.18, 0.0, gaps[0])] + [(w, l, -0.55, g) for w, l, g in way] + [(1.2, 1.06, 0.0, gaps[-1])] + [(w, l, 0.55, g) for (w, l, _), g in zip(way[::-1], gaps[:-1][::-1])]; w0 = lk[0][0] / sum(q[0] for q in lk)
    def nod(P, nb, bi):
        k = smoothstep(0.56 * 0.806, 0.7 * 0.806, P[:, 2]); w = np.zeros((len(P), nb)); w[:, bi["head"]] = k; w[:, bi["body"]] = 1 - k; return w
    pelt(b, "ruff", cape(R, H, out=0.8, drop=1.1, sweep=0.065), lk, nod, coat(0, 0.4), valley=0.8, puff=0.013, flick=0.016, start=-w0 / 2, surface="fur")


def add_train(b):
    """The coat's last length: from the croup down behind the hind legs, wrapped a little forward, and out along the ground."""
    L = spline([(0, y, z) for y, z in ((0.1, 0.56), (0.18, 0.535), (0.228, 0.45), (0.256, 0.335), (0.29, 0.19), (0.345, 0.075), (0.43, 0.026), (0.52, 0.02))], n=90)[:, 1:]
    def at(u, w):
        q = u * 2 - 1; i = np.clip(w, 0, 1.15) / 1.15 * 89; y, z = (np.interp(i, np.arange(90), L[:, k]) for k in (0, 1))
        half = np.interp(w, [0, 0.15, 0.4, 0.7, 1, 1.15], [0.04, 0.095, 0.135, 0.165, 0.19, 0.19]); wrap = np.interp(w, [0, 0.2, 0.5, 0.8, 1.1], [0.02, 0.1, 0.16, 0.14, 0.05])
        x = np.sin(q * 1.35) / math.sin(1.35) * half + 0.05 * w ** 2; y = y - wrap * np.abs(q) ** 2.2; z = z - 0.05 * q ** 2 * np.interp(w, [0, 0.4, 0.8], [1, 1, 0]); return np.stack([x, y, np.maximum(z, 0.006)], -1)
    lk = [(1, 0.92, 0.3), (1.6, 1.08, 0.3), (0.9, 0.97, 0.2), (1.8, 1.13, 0.1), (0.9, 0.98, -0.1), (1.5, 1.07, -0.3), (1, 0.92, -0.3)]
    pelt(b, "train", at, lk, "body", coat(0, 3.0, FUR, 0.4), nv=28, valley=0.84, puff=0.018, furrow=(0.4, 0.9), closed=False, surface="fur")


def add_tail(b):
    """A brush that sweeps out behind, dips and rises to a point, its broad side to both of the game's cameras."""
    o, e = np.array([0.0, 0.2, 0.5]), np.array([0.8525, 0.5227, 0]); n = np.array([0.5227, -0.8525, 0]); K = 1.4 / 610; at0 = np.array([190.0, 350.0])
    def at(u, v, h):
        return o + e * ((at0[0] - u) * K)[:, None] + np.array([0, 0, 1.0]) * ((at0[1] - v) * K)[:, None] + n * h[:, None]
    lock = lambda name, P, w, seed=0.0, shade=-0.1, f=0.6: wisp(b, name, at(*np.array(P, float).T, np.zeros(len(P))), np.array(w) * K, np.array(w) * K * f, "tail", n, seed=seed, shade=shade, n=36, root=FUR)
    lock("tail", [(218, 352), (186, 408), (140, 448), (88, 460), (46, 432), (28, 384), (30, 330), (14, 286), (-20, 258)], [12, 22, 32, 41, 44, 38, 26, 13, 0], 0.0, -0.05)
    # two long locks laid along its outer side, that leave it only near their points
    lock("taila", [(150, 456), (102, 492), (52, 482), (14, 440), (-4, 396), (-28, 356)], [14, 24, 28, 25, 14, 0], 0.7, -0.35)
    lock("tailb", [(180, 420), (142, 470), (98, 500), (52, 504), (14, 484), (-22, 446)], [10, 20, 25, 22, 13, 0], 1.6, -0.35)


# the face along its muzzle, off the side view: how far (its pixels), top, bottom, half its width
LONG = [(452, 118, 168, 20), (468, 110, 174, 25.5), (484, 109.5, 175, 27), (498, 114, 175.5, 25.5), (510, 128, 176.5, 21.5), (522, 138.5, 178, 17.5), (534, 147, 179.5, 14.5), (544, 153, 180, 12), (551, 157.5, 178, 9.5), (554.5, 162, 174, 5)]
BIG = 1.22


def face_px(X, Y):
    return px(466 + (X - 466) * BIG, 150 + (Y - 150) * BIG)


def add_head(b):
    R = []; a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    for x, t, d, w in LONG:
        (y, z1), (_, z0) = face_px(x, t), face_px(x, d); c, s = np.cos(a), np.sin(a); f = np.where(s < 0, 0.86, 1.0)
        R.append(np.stack([np.sign(c) * np.abs(c) ** 0.9 * f * w * BIG / 610, np.full(28, y), (z0 + z1) / 2 + (z1 - z0) / 2 * np.sign(s) * np.abs(s) ** 0.9], 1))
    b.add("face", ex.solid(np.array(R)), FACE, "head")
    y, z = face_px(496, 128); b.add("brow", ell((0.026, y + 0.004, z + 0.012), (0.019, 0.026, 0.013), rot=(-28, 0, 0)), FACE, "head", mirror=True)
    y, z = face_px(505, 163); b.add("cheek", ell((0.025, y + 0.02, z), (0.024, 0.036, 0.026)), FACE, "head", mirror=True)
    def under(P):
        y0, z0 = face_px(530, 172); return 0.7 * inside(P[:, 2] - z0 + 0.12 * (P[:, 1] - y0), 0.006)
    b.paint(under, FACESH, on=["face", "cheek"])


def add_face(b, tree):
    y, z = face_px(552, 163.5); b.add("nose", ell((0, y + 0.004, z), (0.0205, 0.0195, 0.0175), sub=3, deform=lambda V: V * np.stack([1 + 0.2 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)), NOSE, "head", fuse=False, surface="skin")
    land = lambda x, X, Y: np.array(tree.find_nearest(Vector((x, *face_px(X, Y))))[0])
    for s in (1, -1):
        y, z = face_px(556, 165); b.add(f"nostril{s}", ell((0.0105 * s, y + 0.003, z - 0.001), (0.0052, 0.0052, 0.0042), sub=2), NOSEDK, "head", fuse=False, surface="skin")
        L = [land(x * s, X_, Y) for x, X_, Y in ((0.003, 552, 175.5), (0.012, 545, 175.5), (0.021, 533, 174), (0.03, 519, 171.5), (0.036, 506, 168.5))]
        b.add(f"mouth{s}", outward(tube(spline(L, n=16), np.interp(np.linspace(0, 1, 16), [0, 0.6, 0.9, 1], [0.0026, 0.0032, 0.0044, 0.0015]), seg=6, per=1)), "#4C3E34", "head", fuse=False, surface="skin")


def add_ears(b):
    O = traced(zoom([(478, 392, 1), (440, 352), (414, 330, 1), (416, 352), (350, 362, 1), (330, 400), (286, 438, 1), (318, 440), (268, 495), (250, 545), (262, 610), (292, 645), (318, 716, 1), (334, 690), (352, 722), (400, 770), (462, 802, 1), (452, 745), (474, 672), (488, 590), (470, 500), (456, 430)]))
    c = np.array(px(455, 180))
    def at(u, v, h):
        w = np.clip((px(0, 105)[1] - v) / 0.21, 0, 1); x = 0.052 + 0.062 * np.sin(np.clip(w * 1.15, 0, 1) * math.pi / 2) + h; return np.stack([x, u - 0.12 * (x - 0.06), v], 1)
    def tone(u, v, k):
        lo, hi = zoom([(0, 780)])[0][1], zoom([(0, 340)])[0][1]; w = (v - lo) / (hi - lo); y0, y1 = zoom([(250, 0)])[0][0], zoom([(480, 0)])[0][0]; q = (u - y0) / (y1 - y0)
        s = 0.8 * smoothstep(0.42, 0.1, q + 0.12 * np.sin(w * 9))[:, None]; C = ramp(k, [(0, "#D6CAB2"), (0.4, FUR), (1, FURLT)]); return C * (1 - s) + srgb(FURSH) * s
    pillow(b, "ear", O, at, 0.034, ("head", "ear{s}", 0.25), tone, fine=0.0088, back=0.5, mirror=True, surface="fur")


def add_plume(b):
    """The pompadour: six great locks that leave the brow together, sweep up and back over the skull and part only near their
    points, the second and the third the tallest; a pair of three more over each side of the head and one down the nape."""
    def at(P):
        return [(q[2] if len(q) > 2 else 0.0, *zoom([(500 - q[0], 400 - q[1])])[0]) for q in P]                   # (how far back of the brow, how high, how far aside)
    u = 1 / 3.46 / 610; c = at([(135, -30)])[0]; b.add("scalp", ell(c, (0.066, 0.066, 0.06)), FURSH, "head")
    lock = lambda name, P, w, th, seed, shade=0.05, **kw: wisp(b, name, at(P), np.array(w) * u, np.array(w) * u * th, "head", (1, 0, 0), seed=seed, shade=shade, root="#AD9A77", dark="#B4A17E", **kw)
    for i, (P, w) in enumerate((([(0, -40), (-50, 104), (-56, 244), (-6, 352), (54, 430), (122, 536)], [60, 94, 106, 90, 52, 0]), ([(40, -40), (12, 136), (54, 298), (154, 402), (258, 450), (356, 584)], [72, 118, 134, 116, 64, 0]),
                                ([(80, -40), (80, 124), (154, 254), (280, 318), (400, 330), (516, 440)], [72, 118, 134, 114, 62, 0]), ([(105, -45), (144, 74), (246, 158), (372, 168), (480, 134), (596, 176)], [68, 110, 124, 106, 58, 0]),
                                ([(115, -60), (192, -4), (304, 10), (408, -56), (474, -140), (580, -164)], [64, 100, 112, 96, 54, 0]), ([(115, -90), (196, -90), (288, -132), (352, -210), (396, -290), (492, -330)], [62, 94, 102, 86, 48, 0]))):
        lock(f"plume{i}", P, w, 0.56, 0.9 * i)
    for i, (P, w) in enumerate((([(24, -50, 0.026), (-8, 96, 0.044), (20, 234, 0.053), (104, 334, 0.05), (194, 386, 0.043), (274, 506, 0.03)], [52, 88, 104, 88, 50, 0]), ([(78, -50, 0.032), (90, 72, 0.054), (168, 176, 0.062), (288, 220, 0.059), (396, 222, 0.05), (506, 320, 0.036)], [56, 94, 108, 90, 50, 0]),
                                ([(100, -80, 0.034), (164, -12, 0.056), (264, 24, 0.063), (368, -10, 0.059), (446, -72, 0.049), (550, -70, 0.036)], [52, 86, 100, 84, 48, 0]), ([(106, -130, 0.03), (188, -132, 0.05), (266, -182, 0.054), (328, -256, 0.047), (420, -292, 0.034)], [54, 86, 90, 54, 0]))):
        lock(f"side{i}", P, w, 0.42, 0.9 * i + 0.4, mirror=True)


NOBLE = [(-1.25, -0.75), (-0.6, 0.12), (0.0, 0.5), (0.6, 0.55), (1.25, 0.42), (0.75, -0.4), (0.1, -0.84), (-0.65, -0.95)]


def majesthound(src, out):
    k = Kit(src, coat="fur"); b = Hound(k, 0.806)
    add_body(b); add_coat(b); add_train(b); add_tail(b)
    b.look((0, -0.2, 0.7), yaw=-33, size=1.12); add_head(b); tree = b.skin(0.0085); add_face(b, tree); add_ears(b); add_plume(b); b.ahead()
    b.build(voxel=0.009, smooth=4, band=0.006, wband=0.05)
    b.again(); y, z = face_px(499, 137)
    eyes_of(b, tree, (0.036, y, z), unit(0.93, -0.36, 0.1), (0.0262, 0.0154), NOBLE,
            [(None, "#F3EBD8", None), (so.oval(0.6, 1.1, (0.0, 0.05), n=18), lambda u, v: ramp(v, [(-0.9, "#EBCF7E"), (0.1, "#CDA648"), (0.7, "#7A5A28")]), None), (so.oval(0.27, 0.6, (0.0, 0.12), n=14), "#241A12", None), (so.oval(0.15, 0.2, (0.16, 0.2), n=10), "#FFFFFF", None)], INK, brow=(0.12, 0.45), line=0.4, rim=1.2, base=0.001, lashes=([(-1.25, -0.5), (-0.55, 0.3), (0.05, 0.62), (0.7, 0.66), (1.35, 0.6)], 0.0055))
    b.ahead(); k.export(out)


if __name__ == "__main__":
    majesthound(*args())
