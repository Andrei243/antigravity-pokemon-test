# Lupling (Carpathia No. 10055) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/lupling.py -- <the export's Lupling.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10055-Lupling.jpg) and its brief (CP-dex-2-mountains.md, 55): a
# grey wolf pup at its first howl, its head thrown up and its mouth a round O; pale muzzle, cheeks and lips, sleepy
# amber eyes under a messy fringe of white and dark hair; ears as long as its head, flung out, dark at their points and
# white within; a dark cape of fur from the nape over the shoulders and the back, its edge in points; the breast shaggy;
# short bent legs on paws a size too big; a full brush that dips and curls up to a pale end.
#
# The four wolves' frame is here; lupodac.py, pricolel.py and pricolici.py take it through sibling("lupling"): Fur (locks
# that lie on the skin and follow it, singly or in rows), limb, foot, lids and eyes, brush (a tail of locks), and spike,
# which three Tale Forms also take from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, hull, srgb, inside, smoothstep, tri, unit, spline, eye_look, polygon, outward, sibling, args

f_, mu = sibling("firlynx"), sibling("murgila")
lick, lock, Frame, steady, joined = f_.lick, f_.lock, f_.Frame, f_.steady, f_.joined
loft, mix, ramp, build = mu.loft, mu.mix, mu.ramp, mu.build

GREY, GREY2, DARK, DARK2, PALE, PALE2 = "#918E8A", "#7E7B7C", "#3F3F42", "#2E2D33", "#E2DED5", "#C9C4BC"
GREY3 = "#B4B0AA"
BELLY, NOSE, MOUTH, TONGUE, TOOTH = "#7C787C", "#26221F", "#4A2428", "#A8606A", "#F2EFE6"
AMBER, AMBER2, PUPIL, INK = "#E0862A", "#8A4310", "#1E100A", "#1A1718"


# ==== the frame of the four wolves ============================================================================================
def spike(base, d, length, w, t, side=None):
    """A solid tapering spike (a fang, a claw, a blade): a flat-faced hull, w wide and t thick at its root."""
    base = np.array(base, float)
    d = unit(*d)
    if side is None:
        side = np.cross(d, (0, 0, 1.0))
        if np.linalg.norm(side) < 1e-3:
            side = np.array([1.0, 0, 0])
    side = np.array(side, float); side = side - d * (side @ d); side /= np.linalg.norm(side)
    face = np.cross(d, side)
    pts = [base + side * w, base - side * w, base + face * t, base - face * t,
           base + d * length * 0.45 + side * w * 0.6, base + d * length * 0.45 - side * w * 0.6,
           base + d * length]
    return hull(pts)


def claw(base, d, down, L, r):
    """A curved claw: from base along d, bending toward down."""
    base, d, down = np.array(base, float), unit(*d), unit(*down)
    P = [base - d * L * 0.25, base + d * L * 0.3, base + d * L * 0.7 + down * L * 0.16, base + d * L * 0.95 + down * L * 0.5]
    return lick(P, [r, r * 0.95, r * 0.62, 0.0008], np.cross(d, down), 0.8)


class Fur:
    """Locks that lie on the skin: each walks over the surface the fused parts added so far will have, from a place near
    it along a way, flat to it, its root sunk, and only its last part lifts clear."""

    def __init__(self, k, voxel, smooth, seed=1):
        self.k, self.rs = k, np.random.RandomState(seed)
        P, F = k._fuse(voxel, smooth)
        self.tree = BVHTree.FromPolygons(P.tolist(), F)
        self.n = 0

    def near(self, p):
        q, n, _, _ = self.tree.find_nearest(Vector(p))
        return np.array(q), np.array(n)

    def path(self, p, d, L, w, flick, lift, free, sink):
        d = unit(*d); q, n = self.near(p); P = [q - n * w * sink]; last = 0.0
        for t in (0.26, 0.52, 0.78, 1.0):
            way = d - n * (d @ n) * (1 if t <= 1 - free else 0.35)
            way = unit(*(way + d * 0.12)); c = q + way * L * (t - last); last = t
            if t <= 1 - free:
                q, n2 = self.near(c); n = unit(*(n * 0.4 + n2 * 0.6)); P.append(q + n * w * lift)
            else:
                q = c; P.append(q + n * (w * lift + L * flick * ((t - 1 + free) / max(free, 1e-6)) ** 1.6))
        return P, n

    def lay(self, name, p, d, L, w, colour, bone, flick=0.1, lift=0.12, free=0.3, sink=0.45, f=0.36, shape=(0.3, 0.86, 1.0, 0.62), **kw):
        P, n = self.path(p, d, L, w, flick, lift, free, sink)
        self.k.add(name, lick(P, [w * g for g in shape] + [0.0012], n, f), colour, bone, fuse=False, **kw)

    def row(self, name, line, count, d, L, w, colours, bone, wild=0.12, stagger=0.5, both=False, ends=(0, 1), **kw):
        """count locks rooted along line (places): d, L and w one value or a list eased along it; colours taken in turn;
        wild: how far each strays in way and length. both: the other side too, strayed otherwise."""
        S = spline(line, n=61) if len(line) > 2 else np.array([np.array(line[0]) + (np.array(line[1]) - np.array(line[0])) * t for t in np.linspace(0, 1, 61)])
        ease = lambda v, t: np.array([np.interp(t, np.linspace(0, 1, len(v)), [x[i] for x in v]) for i in range(len(v[0]))]) if np.ndim(v) == 2 else (float(np.interp(t, np.linspace(0, 1, len(v)), v)) if np.ndim(v) == 1 else v)
        dd = lambda t: ease(d, t) if np.ndim(d) == 2 else np.array(d, float)
        for s in ((1, -1) if both else (1,)):
            for i in range(count):
                t = ends[0] + (ends[1] - ends[0]) * (i + self.rs.uniform(-0.2, 0.2) + 0.5) / count
                m = np.array([s, 1, 1.0]); p = np.array([np.interp(t, np.linspace(0, 1, 61), S[:, j]) for j in range(3)]) * m
                way = unit(*dd(t)) * m + self.rs.uniform(-wild, wild, 3)
                self.lay(f"{name}{'RL'[s < 0] if both else ''}{i}", p, way, ease(L, t) * (1 + self.rs.uniform(-1, 1) * wild * 1.4), ease(w, t), colours[(i + (s < 0)) % len(colours)], bone.format(s="R" if s > 0 else "L"), **kw)


    def tier(self, name, line, ways, teeth, L, root, colour, bone, w=None, lift=0.004, ridge=0.25, flick=0.1, wild=0.2, lean=0.0, thick=0.0035, m=7, per=6, sharp=1.25, sway=0.12, **kw):
        """
        A fall of fur in one piece: a shelf that starts under the skin along line (places near it) and lies over it along
        ways (one way or a list eased along the line), its lower edge in so many points. L: how far the points hang (a
        value or a list), root: how far the shelf runs before they part. Each point swells along its middle (ridge, a
        share of its width) and its end lifts by flick of its length. wild: how unlike its neighbours each may be.
        """
        rs = self.rs; n = teeth * per + 1; T = np.linspace(0, 1, n)
        S = spline(line, n=101) if len(line) > 2 else np.linspace(line[0], line[1], 101)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]); span = s[-1]; s /= span
        P0 = np.stack([np.interp(T, s, S[:, j]) for j in range(3)], 1)
        ease = lambda v: np.interp(T, np.linspace(0, 1, len(v)), v) if np.ndim(v) else np.full(n, float(v))
        W = np.array(ways, float); W = np.stack([ease(W[:, j]) for j in range(3)], 1) if W.ndim == 2 else np.tile(W, (n, 1))
        LL, RR = ease(L), ease(root); size = 1 + rs.uniform(-wild, wild, teeth + 1); at = 0.5 + lean + rs.uniform(-0.1, 0.1, teeth + 1); sw = rs.uniform(-sway, sway, (teeth + 1, 3))
        w = span / teeth; G = np.zeros((n, m, 3))
        for i in range(n):
            j = min(i // per, teeth - 1); x = i / per - j; c = at[j]
            h = (x / c if x < c else (1 - x) / (1 - c)); h = max(h, 0.0); p = h ** sharp
            d = unit(*(unit(*W[i]) + sw[j] * p)); full = RR[i] + LL[i] * size[j] * p
            q, nr = self.near(P0[i]); G[i, 0] = q - nr * thick * 1.2
            for a in range(1, m):
                v = a / (m - 1); way = unit(*(d - nr * (d @ nr) * 0.9)); q0 = q + way * full / (m - 1)
                q, n2 = self.near(q0); nr = unit(*(nr * 0.5 + n2 * 0.5)); far = max(0.0, (v * full - RR[i])) / max(LL[i], 1e-6)
                if far > 0.45:                                                            # past there it hangs free of the skin
                    q = q * 0.4 + q0 * 0.6
                G[i, a] = q + nr * (lift * min(1.0, v * 2.5) + ridge * w * h * math.sin(math.pi * min(1.0, v * 1.05)) ** 0.8 + flick * LL[i] * far ** 2)
        with np.errstate(invalid="ignore"):
            V, Q = sheet(lambda u, v: G, n, m, thick)
        lost = np.isnan(V).any(1); V[lost] = np.vstack([G.reshape(-1, 3)] * 2)[lost]                # where the shelf folds to nothing it has no side to lean to
        self.k.add(name, outward((V, Q)), colour, bone, fuse=False, **kw)

    def tiers(self, name, line, ways, *a, **kw):
        """The same on both sides of the body, each side its own."""
        for s in (1, -1):
            m = np.array([s, 1, 1.0]); W = np.array(ways, float) * m
            self.tier(name + "RL"[s < 0], [np.array(p, float) * m for p in line], W, *[x.format(s="RL"[s < 0]) if isinstance(x, str) and "{" in x else x for x in a], **kw)


def limb(k, name, s, rows, colour, bone, sq=2.0):
    """A leg or an arm as one form: rows of (x, y, z), half its width, how far ahead and how far behind; s the side."""
    k.add(name, loft([((x * s, y, z), w, a, b) for (x, y, z), w, a, b in rows], (0, 1, 0), sq=sq), colour, bone)


def foot(k, tag, c, w, l, h, colour, line, bone, yaw=0.0, claws=None, crease=0.02):
    """A wolf's paw set on the ground at c: a deep pad and four round toes, the middle two ahead, parted by dark creases."""
    a = math.radians(yaw); fw, sd = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0]); c = np.array(c, float)
    k.add(f"paw{tag}", ell(c + fw * l * 0.05 + (0, 0, h * 0.5), (w * 0.48, l * 0.47, h * 0.52), rot=(0, 0, yaw)), colour, bone)
    for i, t in enumerate((-0.35, -0.125, 0.125, 0.35)):
        q = c + sd * t * w * 0.96 + fw * l * (0.36 - 0.6 * t * t) + (0, 0, h * (0.43 - 0.22 * abs(t)))
        k.add(f"pawtoe{tag}{i}", ell(q, (w * 0.15, l * 0.24, h * 0.43), rot=(0, 0, yaw - 14 * t)), colour, bone)
        if claws:
            b = q + fw * l * 0.17 + (0, 0, -h * 0.05)
            k.add(f"claw{tag}{i}", claw(b + (0, 0, h * 0.06), fw - (0, 0, 0.12), (0, 0, -1), l * 0.19, w * 0.056), claws, bone, fuse=False, surface="shell")
    for i, t in enumerate((-0.24, 0.0, 0.24)):
        q0, q1 = (c + sd * t * w + fw * l * (e - 0.75 * t * t) for e in (0.16, 0.555))
        k.add(f"crease{tag}{i}", tube([q0 + (0, 0, h * 0.94), (q0 + q1) / 2 + fw * l * 0.075 + (0, 0, h * 0.83), q1 + fw * l * 0.02 + (0, 0, h * 0.34)], [w * crease * 0.7, w * crease * 1.3, w * crease * 0.9], seg=6, per=3), line, bone, fuse=False)


def ear(k, F, name, bone, s, root, d, L, w, tones, tip=0.72, cup=0.34, face=(0.24, -1.0, 0.0), bend=(0, 0, 0), bite=None, thick=0.09, crook=None):
    """
    One ear in the head's own measures, s its side: a cupped leaf with a fuller outer edge and a sharp point, coat behind,
    lined within, its end dark, three locks of pale hair from its inner edge. tones: coat, end, lining, hair (None: none).
    bend: how far its end falls away, as the square of the way up, or all beyond crook for a broken one. bite(t, x): how
    much of its width is left at t up it and x across (-1 its inner edge), for a torn one.
    """
    m = np.array([s, 1, 1.0]); coat, dark, lining, hair = tones
    root, d = np.array(root, float), unit(*d); fc = np.array(face, float); fc = unit(*(fc - d * (fc @ d))); ac = np.cross(d, fc); ac = ac if ac[0] > 0 else -ac
    bend = np.array(bend, float)
    out_ = lambda t: w * np.maximum(1 - t, 0) ** 0.8 * (1 + 0.42 * np.sin(np.pi * np.clip(t, 0, 1)))
    in_ = lambda t: w * 0.9 * np.maximum(1 - t, 0) ** 0.92 * (1 + 0.1 * np.sin(np.pi * np.clip(t, 0, 1)))
    fall = (lambda t: np.maximum(t, 0) ** 2) if crook is None else (lambda t: (np.sqrt((t - crook) ** 2 + 0.003) + t - crook) / (2 - 2 * crook))
    line = lambda t: root + d * (L * t)[..., None] + bend * fall(t)[..., None] * L
    def leaf(t0, t1, g, off):
        def at(u, v):
            t = t0 + (t1 - t0) * u; x = 2 * v - 1; a = np.where(x > 0, x * out_(t), x * in_(t)) * g
            if bite is not None:
                a = a * bite(t, x)
            return line(t) + ac * a[..., None] + fc * (cup * w * np.maximum(1.03 - t, 0) ** 0.8 * ((a / (w * 1.1)) ** 2 * 1.6 - 0.5) + off)[..., None]
        return at
    def put(tag, shape, colour, **kw):
        V, Q = shape; V = np.asarray(V, float)
        if s < 0:
            V, Q = V * (-1, 1, 1), [list(q)[::-1] for q in Q]
        F.add(name + tag, (V, Q), colour, bone=bone, fuse=False, **kw)
    put("", outward(sheet(leaf(-0.14, tip + 0.03, 1, 0), 13, 11, thick)), coat)
    put("end", outward(sheet(leaf(tip, 0.88, 1.04, 0), 8, 11, thick * 1.3)), dark)
    e = np.array(1.0); put("point", lick([line(e * 0.82), line(e * 0.89), line(e * 0.96), line(e * 1.05)], [w * 0.2, w * 0.2, w * 0.12, 0.004], fc, 0.42), dark)
    put("in", outward(sheet(leaf(0.0, 0.86, 0.76, thick * 0.55), 13, 9, 0.05)), lining)
    if hair:
        for i, (t, a, L2, q) in enumerate(((0.08, -0.62, 0.42, 0.42), (0.19, -0.6, 0.44, 0.3), (0.31, -0.55, 0.4, 0.16))):
            t_ = np.array(t); put(f"hair{i}", lock(line(t_) + ac * a * in_(t_) + fc * 0.09, d + ac * q, L * L2, w * 0.2, fc, flick=0.02), hair[i % len(hair)])


def lens(k, name, p, n, up, half, outline, glow, lift, bone="head"):
    """A thin loose glass over an open eye that gives its own light, which a patch cannot: outline's points sized by half."""
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    n = unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); m = len(outline); top = []
    for u, v in [(0.0, 0.0)] + [(q * u, q * v) for q in (0.5, 1.0) for u, v in outline]:
        h = tree.ray_cast(Vector(p + n * 0.3 + x * u * half[0] + y * v * half[1]), Vector(-n))[0]
        top.append((np.array(h) if h is not None else p + x * u * half[0] + y * v * half[1]) + n * lift)
    t = lift * 0.6; V = np.array(top + [q - n * t for q in top]); N = len(top); F = []
    for i in range(m):
        j = (i + 1) % m
        F += [[0, 1 + i, 1 + j], [1 + i, 1 + m + i, 1 + m + j, 1 + j], [N, N + 1 + j, N + 1 + i], [N + 1 + i, N + 1 + j, N + 1 + m + j, N + 1 + m + i], [1 + m + i, N + 1 + m + i, N + 1 + m + j, 1 + m + j]]
    k.add(name, outward((V, F)), glow, bone, fuse=False, glow=glow)


def eyes(k, F, place, normal, half, outline, look, lid, ink, rim=None, up=(0, 0, 1), lift=0.0045, line=0.17, rimwide=1.2, shut=1.08, rings=20, segs=60, glow=()):
    """Both eyes in five states on a head laid out in its Frame: place and normal the +X one's; outline (u to the back of
    the head on both sides, v up) the open eye's. rim: a dark patch a little larger, under the open and the fierce eye.
    glow: (how large, colour) for each glass that gives light over the open eye. lid: a colour, or two for an eye on the
    edge of a mask (toward the nose and below, behind and above)."""
    S = []
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); n, u = F.way(np.array(normal) * m), F.way(np.array(up) * m)
        S.append((s, steady(k, F.at(np.array(place) * m), n, u, 0.0026), n, u))
    H = (half[0] * F.g, half[1] * F.g)
    def lay(state):
        shown = state in ("Open", "Fierce")
        A, B = (eye_look(state, look, srgb(c), srgb(ink), line=line) for c in ((lid, lid) if isinstance(lid, str) else lid))
        fn = A if shown or isinstance(lid, str) else (lambda u, v: mix(A(u, v), B(u, v), smoothstep(-0.05, 0.3, u + 0.4 * v)))
        for s, p, n, u in S:
            o = polygon([(s * a, b) for a, b in outline][::s])
            if shown and rim:
                k.decal(p, n, (H[0] * rimwide, H[1] * rimwide), rim, up=u, eps=lift - 0.0018, rings=8, segs=segs, outline=o)
            h = H if shown else (H[0] * shut, H[1] * shut)
            k.decal(p, n, h, lambda a, b, s=s: fn(a * s, b), up=u, eps=lift, rings=rings, segs=segs, outline=o if shown else None)
            if state == "Open":
                for i, (g, c) in enumerate(glow):
                    lens(k, f"lens{i}{s}", p, n, u, (H[0] * g, H[1] * g), [(s * a, b) for a, b in outline[::2]], c, lift * (1.7 + 0.5 * i))
    k.eye_states(lay)


def iris(top, bottom, pupil, at=(-0.06, 0.02), size=(0.36, 0.46), glint=(-0.26, 0.3, 0.17), lash=None):
    """An open eye, u outward: the iris dark above and bright below, a round pupil, one glint, a dark line of lash along
    v = lash(u)."""
    T, B, P = srgb(top), srgb(bottom), srgb(pupil)
    def look(u, v):
        c = mix(np.tile(B, (len(u), 1)), T, smoothstep(-0.1, 0.75, v))
        c[np.hypot((u - at[0]) / size[0], (v - at[1]) / size[1]) < 1] = P
        c[np.hypot(u - glint[0], (v - glint[1]) * 0.9) < glint[2]] = (0.97, 0.96, 0.92)
        if lash is not None:
            c[v > lash(u)] = P
        return c
    return look


def brush(k, name, pts, radii, colour, bone="tail"):
    """A tail's core; the locks are laid over it by a Fur made after it."""
    k.add(name, tube(pts, radii, seg=20), colour, bone)


def brush_fur(fur, name, pts, radii, falls, bone="tail", end=None, spread=0.16, flick=0.12):
    """
    A tail's coat: falls of fur round it one over the next toward its end, and a tuft at its end. falls: (how far along,
    from, to in degrees round it (0 up, toward the right positive), points, how far they hang, colour) each; end: (points,
    length, half width, colours).
    """
    S = spline(pts, n=81); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    R = np.interp(np.linspace(0, len(radii) - 1, 81), np.arange(len(radii)), radii); A = np.zeros((81, 3)); a = unit(*np.cross(T[0], (0.0, 0.0, 1.0)))
    for i in range(81):                                                                       # a frame carried along, that never spins
        a = unit(*(a - T[i] * (a @ T[i]))); A[i] = a
    B = np.cross(A, T)
    for j, (t, a0, a1, n, L, c) in enumerate(falls):
        i = int(t * 80); th = np.radians(np.linspace(a0, a1, 13)); o = np.sin(th)[:, None] * A[i] + np.cos(th)[:, None] * B[i]
        fur.tier(f"{name}{j}", S[i] + o * R[i], T[min(i + 6, 80)] + o * spread, n, L, L * 0.3, c, bone, flick=flick, wild=0.25, lean=fur.rs.uniform(-0.1, 0.1))
    if end:
        i = 68
        for m in range(end[0]):
            th = 2 * math.pi * (m + 0.3) / end[0]; o = math.sin(th) * A[i] + math.cos(th) * B[i]
            fur.lay(f"{name}end{m}", S[i] + o * R[i] * 0.7, unit(*(S[80] - S[i] - o * R[i] * 0.35)), end[1] * (1 + fur.rs.uniform(-0.2, 0.16)), end[2], end[3][m % len(end[3])], bone, flick=0.02, free=0.75, shape=(0.6, 1.0, 0.9, 0.5))


# ==== Lupling =================================================================================================================
# Skeleton: body (0, 0, 0.2), head (0, -0.1, 0.3), ears (+-0.035, -0.095, 0.4), forelegs (+-0.05, -0.07, 0.16),
# hind legs (+-0.05, 0.09, 0.16), tail (0, 0.12, 0.22).
VOXEL, SMOOTH = 0.0046, 3
TAIL = [(0, 0.118, 0.222), (0.014, 0.158, 0.196), (0.042, 0.196, 0.176), (0.078, 0.218, 0.186), (0.1, 0.222, 0.222), (0.1, 0.212, 0.256)]
TAILR = [0.021, 0.027, 0.032, 0.031, 0.023, 0.009]


def add_body(k):
    k.add("trunk", loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in (
        (-0.112, 0.212, 0.034, 0.036, 0.036), (-0.088, 0.206, 0.055, 0.062, 0.056), (-0.048, 0.2, 0.062, 0.07, 0.061), (0.008, 0.2, 0.056, 0.061, 0.058),
        (0.058, 0.204, 0.054, 0.056, 0.057), (0.1, 0.206, 0.056, 0.056, 0.056), (0.134, 0.21, 0.042, 0.042, 0.04))], (0, 0, 1), sq=2.1, seg=28), GREY, "body")
    k.add("neck", loft([((0, -0.058, 0.222), 0.052, 0.05, 0.05), ((-0.001, -0.086, 0.262), 0.05, 0.046, 0.046), ((-0.003, -0.1, 0.305), 0.052, 0.046, 0.046)], (0, 1, 0)), GREY, "head")
    for s, side, dy in ((1, "R", 0.006), (-1, "L", -0.03)):
        limb(k, f"fore{side}", s, [((0.038, -0.062, 0.215), 0.03, 0.042, 0.046), ((0.05, -0.062, 0.168), 0.033, 0.038, 0.04), ((0.055, -0.05 + dy * 0.4, 0.125), 0.03, 0.031, 0.033),
                                   ((0.056, -0.057 + dy * 0.8, 0.085), 0.0265, 0.027, 0.026), ((0.056, -0.066 + dy, 0.05), 0.027, 0.027, 0.026), ((0.056, -0.07 + dy, 0.026), 0.027, 0.026, 0.025)], GREY, f"leg{side}")
        foot(k, f"f{side}", (0.057 * s, -0.082 + dy, 0), 0.074, 0.088, 0.04, GREY, INK, f"leg{side}", yaw=5 * s)
    for s, side, dy in ((1, "R", 0.022), (-1, "L", -0.018)):
        limb(k, f"hind{side}", s, [((0.034, 0.098, 0.212), 0.032, 0.05, 0.044), ((0.048, 0.092 + dy * 0.2, 0.168), 0.037, 0.05, 0.044), ((0.055, 0.082 + dy * 0.5, 0.124), 0.032, 0.036, 0.037),
                                   ((0.056, 0.104 + dy * 0.8, 0.086), 0.025, 0.025, 0.027), ((0.056, 0.119 + dy, 0.062), 0.0235, 0.024, 0.026), ((0.056, 0.112 + dy, 0.03), 0.0255, 0.025, 0.025)], GREY, f"hind{side}")
        foot(k, f"h{side}", (0.057 * s, 0.098 + dy, 0), 0.072, 0.084, 0.038, GREY, INK, f"hind{side}", yaw=4 * s)
    brush(k, "tail", TAIL, TAILR, GREY)


def head_frame(k):
    return Frame(k, (-0.004, -0.122, 0.348), 0.0735, yaw=-24, pitch=33, roll=-3)


def add_head(k, F):
    F.add("skull", ell((0, 0, 0), (1.0, 0.98, 0.92)), GREY)
    F.add("cheek", ell((0.5, -0.32, -0.36), (0.5, 0.58, 0.5)), GREY, both=True)
    F.add("muzzle", loft([((0, -0.4, 0.14), 0.68, 0.46, 0.46), ((0, -0.85, 0.12), 0.53, 0.36, 0.38), ((0, -1.22, 0.09), 0.42, 0.29, 0.29), ((0, -1.48, 0.08), 0.35, 0.25, 0.24)], (0, 0, 1), sq=2.2), PALE)
    F.add("lip", ell((0.17, -1.42, -0.09), (0.2, 0.26, 0.18)), PALE, both=True)
    F.add("jaw", loft([((0, -0.35, -0.62), 0.58, 0.3, 0.36), ((0, -0.78, -0.76), 0.46, 0.26, 0.26), ((0, -1.1, -0.9), 0.38, 0.23, 0.19), ((0, -1.3, -0.98), 0.31, 0.2, 0.16)], (0, 0, 1)), PALE)
    F.add("gape", ell((0, -0.94, -0.42), (0.36, 0.34, 0.42)), MOUTH)
    F.add("nose", outward(ell((0, -1.66, 0.27), (0.25, 0.14, 0.17), sub=3, deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    F.add("tongue", ell((0, -1.1, -0.68), (0.23, 0.32, 0.08), rot=(16, 0, 0), sub=3), TONGUE, fuse=False, surface="skin")
    F.add("tooth", spike((0.2, -1.27, -0.84), (0.05, -0.1, 1), 0.2, 0.065, 0.055), TOOTH, both=True, fuse=False, surface="shell")
    F.add("fang", spike((0.23, -1.42, -0.2), (0.0, -0.05, -1), 0.2, 0.065, 0.055), TOOTH, both=True, fuse=False, surface="shell")
    # ears as long as the head, flung out
    for s, side in ((1, "R"), (-1, "L")):
        ear(k, F, f"ear{side}", f"ear{side}", s, (0.56, 0.16, 0.56), (0.62, 0.04, 1), 2.15, 0.6, (GREY, DARK, GREY2, (PALE, PALE2)), tip=0.72, cup=0.34)


def add_head_fur(k, F, fur):
    # points of the cheeks lying back, pale before grey
    at = lambda L: [F.at(p) for p in L]
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); g = F.g
        fur.tier(f"ruff{side}", at(np.array([(0.88, 0.05, 0.12), (0.98, 0.1, -0.22), (0.86, 0.12, -0.6), (0.5, 0.05, -0.86), (0.1, 0.0, -0.96)]) * m), F.way(np.array((0.1, 1, -0.55)) * m), 6, 0.42 * g, 0.16 * g, GREY, "head", flick=0.16)
        fur.tier(f"cheekfur{side}", at(np.array([(0.8, -0.62, 0.0), (0.95, -0.46, -0.28), (0.88, -0.36, -0.62), (0.55, -0.36, -0.9), (0.1, -0.4, -0.94)]) * m), F.way(np.array((0.2, 1, -0.4)) * m), 6, 0.42 * g, 0.14 * g, PALE, "head", flick=0.16)
    # the fringe: dark beneath, white over it, falling forward across the brow, one lock standing
    for i, ((x, y, z), P, w, c) in enumerate((((-0.3, 0.1, 0.86), ((-0.36, -0.25, 1.1), (-0.46, -0.62, 0.92), (-0.52, -0.86, 0.62)), 0.2, DARK), ((0.32, 0.1, 0.86), ((0.4, -0.25, 1.1), (0.55, -0.6, 0.9), (0.64, -0.8, 0.6)), 0.2, DARK),
                                              ((0.02, 0.05, 0.9), ((0.02, -0.35, 1.16), (0.08, -0.82, 0.94), (0.1, -1.12, 0.6)), 0.21, DARK),
                                              ((-0.16, 0.12, 0.92), ((-0.18, -0.28, 1.24), (-0.24, -0.78, 1.08), (-0.26, -1.1, 0.72)), 0.16, PALE), ((0.18, 0.12, 0.92), ((0.24, -0.28, 1.24), (0.34, -0.74, 1.06), (0.38, -1.04, 0.66)), 0.17, PALE),
                                              ((0.44, 0.16, 0.8), ((0.56, -0.1, 1.06), (0.74, -0.42, 0.98), (0.86, -0.66, 0.72)), 0.14, PALE), ((-0.44, 0.16, 0.8), ((-0.56, -0.1, 1.06), (-0.7, -0.42, 0.98), (-0.8, -0.62, 0.74)), 0.14, PALE),
                                              ((0.02, 0.2, 0.9), ((0.06, 0.02, 1.26), (0.16, -0.24, 1.52), (0.3, -0.56, 1.62)), 0.14, PALE), ((-0.12, 0.3, 0.86), ((-0.12, 0.3, 1.2), (-0.08, 0.2, 1.5), (0.0, 0.02, 1.72)), 0.13, PALE),
                                              ((0.1, 0.36, 0.84), ((0.12, 0.42, 1.12), (0.14, 0.46, 1.3), (0.2, 0.44, 1.46)), 0.15, DARK))):
        F.add(f"fringe{i}", lick([(x, y, z), *P], [w, w * 0.95, w * 0.62, 0.01], (0, -0.45, 0.9) if i != 8 else (0.3, -1, 0.1), 0.42), c, fuse=False)


def saddle(y):
    """How low the cape's edge hangs at y: down behind the shoulder, high over the loins."""
    return np.interp(y, [-0.1, -0.075, -0.045, -0.018, 0.01, 0.05, 0.09, 0.13], [0.25, 0.222, 0.178, 0.178, 0.216, 0.226, 0.224, 0.214])


def skin(F):
    def colour(P, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        q = F.back(P); hd = inside(np.linalg.norm(q * (1, 0.62, 0.8), axis=1) - 1.32, 0.05) * (q[:, 2] > -1.4)
        body = (1 - hd)
        # the underside
        C = mix(C, BELLY, smoothstep(0.172, 0.146, z) * (z > 0.125) * (y > -0.1) * smoothstep(0.055, 0.03, x) * body)
        # the cape (its edge is the fur's), up the back of the neck and between the ears
        C = mix(C, DARK, smoothstep(0.012, 0.018, z - saddle(y)) * smoothstep(-0.066, -0.06, y - 0.2 * np.clip(0.3 - z, -0.1, 0.1)) * (y < 0.15) * body)
        C = mix(C, DARK, smoothstep(0.05, 0.0, np.abs(q[:, 0]) - np.interp(q[:, 2], [-0.9, -0.3, 0.3, 0.9], [0.85, 0.6, 0.36, 0.3]) - 0.07 * tri(q[:, 2] * 2.2)) * smoothstep(0.1, 0.2, q[:, 1]) * smoothstep(-0.09, -0.08, y) * hd)
        # the mask: the muzzle whole, over the cheeks to a ragged edge, a spot over each eye
        a = np.abs(q[:, 0]); back = -0.34 + 0.1 * tri(q[:, 2] * 1.6) + 0.28 * np.clip(-q[:, 2] - 0.2, 0, 1)
        top = np.interp(-q[:, 1], [0.3, 0.6, 0.85, 1.0, 1.12], [-0.05, 0.05, 0.15, 0.42, 1.5])
        m = smoothstep(0.05, -0.05, q[:, 1] - back) * smoothstep(0.05, -0.05, q[:, 2] - top)
        spot = smoothstep(1.12, 0.9, np.hypot((a - 0.44) / 0.2, (q[:, 2] - 0.6) / 0.12)) * (q[:, 1] < -0.4)
        C = mix(C, PALE, np.maximum(m, spot) * hd)
        # within the mouth
        inn = smoothstep(0.012, -0.012, np.linalg.norm((q - (0, -1.05, -0.4)) / (0.6, 0.42, 0.34), axis=1) - 1) * (z > 0)
        return mix(C, MOUTH, inn * hd)
    return colour


def add_fur(k):
    fur = Fur(k, VOXEL, SMOOTH, 5)
    # the cape: its edge in points down both sides, a second fall over the shoulders, a few locks lifting along the ridge
    E = [(0.056, y, float(saddle(y)) + 0.022) for y in np.linspace(-0.068, 0.128, 9)]
    fur.tiers("cape", E, [(0.1, 0.5, -1), (0.1, 0.6, -1), (0.1, 0.9, -0.8), (0.0, 1, -0.6), (0.0, 1, -0.6)], 8, [0.05, 0.062, 0.044, 0.04, 0.042], 0.02, DARK, "body", flick=0.1)
    fur.tiers("capeb", [(0.03, -0.075, 0.275), (0.05, -0.045, 0.252), (0.045, 0.0, 0.25), (0.03, 0.05, 0.256)], [(0.2, 0.6, -1), (0.1, 0.8, -0.8), (0.1, 1, -0.4)], 5, [0.045, 0.05, 0.04], 0.018, DARK2, "body", flick=0.14)
    fur.row("ridge", [(0.0, -0.045, 0.268), (0, 0.0, 0.262), (0, 0.06, 0.262), (0, 0.11, 0.252)], 6, (0, 1, 0.1), 0.055, 0.013, (DARK, DARK2), "body", flick=0.16, wild=0.14)
    back = lambda z, y, w: [(-w, y - 0.03, z - 0.004), (-w * 0.62, y - 0.006, z), (0, y, z), (w * 0.62, y - 0.006, z), (w, y - 0.03, z - 0.004)]
    fur.tier("napeb", back(0.288, -0.036, 0.052), [(-0.3, 0.7, -0.8), (0, 0.8, -0.7), (0.3, 0.7, -0.8)], 6, 0.046, 0.016, DARK, "body", flick=0.16)
    fur.tier("nape", back(0.322, -0.045, 0.05), [(-0.3, 0.7, -0.8), (0, 0.8, -0.7), (0.3, 0.7, -0.8)], 6, 0.046, 0.016, DARK, "head", flick=0.2)
    # the breast, shaggy
    front = lambda z, y, w: [(-w, y + 0.034, z + 0.006), (-w * 0.6, y + 0.01, z), (0, y, z - 0.004), (w * 0.6, y + 0.01, z), (w, y + 0.034, z + 0.006)]
    fan = [(-0.3, 0.1, -1), (0, 0.0, -1), (0.3, 0.1, -1)]
    fur.tier("breastb", front(0.198, -0.115, 0.04), fan, 5, 0.04, 0.014, GREY2, "body", flick=0.12)
    fur.tier("breast", front(0.236, -0.122, 0.055), fan, 6, 0.046, 0.016, GREY, "body", flick=0.16)
    fur.tier("throat", front(0.272, -0.135, 0.046), fan, 5, 0.044, 0.016, GREY, "head", flick=0.18)
    # tufts behind the elbows, along the belly, behind the thighs and the hocks
    for s, side, dy, hy in ((1, "R", 0.0, 0.01), (-1, "L", -0.012, -0.008)):
        fur.tier(f"elbow{side}", [(0.032 * s, -0.02 + dy, 0.142), (0.056 * s, -0.008 + dy, 0.146), (0.08 * s, -0.028 + dy, 0.142)], (0.0, 0.35, -1), 3, 0.03, 0.01, GREY, f"leg{side}", flick=0.25)
        for j, (x, yy, z) in enumerate(((0.052, 0.138, 0.16), (0.064, 0.128, 0.142), (0.042, 0.13, 0.138))):
            fur.lay(f"breech{side}{j}", (x * s, yy + hy * 0.4, z), (0.0, 0.55, -1), 0.04, 0.011, GREY, f"hind{side}", flick=0.24, free=0.5, sink=0.8, lift=0.0)
    fur.tiers("belly", [(0.044, -0.03, 0.152), (0.042, 0.02, 0.154), (0.038, 0.062, 0.162)], (0, 0.7, -1), 5, 0.024, 0.01, GREY2, "body", flick=0.05)
    # the brush: dark above over its first half, grey under it, its end lighter
    brush_fur(fur, "tuft", TAIL, TAILR, ((0.1, -130, 130, 5, 0.044, DARK), (0.3, 100, 260, 4, 0.046, GREY), (0.3, -110, 110, 5, 0.05, DARK), (0.46, 60, 300, 6, 0.048, GREY), (0.46, -75, 75, 4, 0.055, DARK),
                                        (0.62, 0, 360, 8, 0.05, GREY), (0.76, 0, 360, 7, 0.046, GREY)), end=(7, 0.06, 0.012, (GREY3, GREY)))
    return fur


EYE = f_.smooth([(-1.05, -0.4), (-0.72, 0.02), (-0.2, 0.26), (0.4, 0.28), (1.1, 0.1, 1), (0.85, -0.36), (0.4, -0.68), (-0.1, -0.76), (-0.6, -0.68)])


def lupling(src, out_path):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    add_head(k, F)
    add_head_fur(k, F, add_fur(k))
    build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.004, wband=0.03)
    eyes(k, F, (0.6, -0.8, 0.2), (0.72, -0.68, 0.22), (0.255, 0.245), EYE, iris(AMBER2, AMBER, PUPIL, at=(-0.05, -0.14), size=(0.38, 0.46), glint=(-0.3, 0.0, 0.16)), (PALE, GREY), INK, rim=INK, up=(0.0, 0, 1), line=0.15)
    k.export(out_path)


if __name__ == "__main__":
    lupling(*args())
