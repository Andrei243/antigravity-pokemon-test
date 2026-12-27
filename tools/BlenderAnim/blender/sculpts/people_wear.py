# What gives the chibi people's clothes their make (style guide, "Characters from files"): bands, collars, lapels, laces,
# pleats, pockets, all loose pieces laid on a garment already shaped, in the garment's own zones.
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from peoplekit import B, Box, E, T, V, P, A, W, K, SHADE, torus, lathe, strip, unit, smoothstep
from sculptkit import outward, hull, boxy


TRUNK = ("hips", "spine", "chest", "skirt")          # the bones the cloth of a trunk is shared between


class Wear:
    def __init__(s, pp, g): s.pp, s.__dict__["g"] = pp, g; s.__dict__.update(g); s.n = 0

    def add(s, shape, zone, bone, mirror=False):
        """
        A loose piece of the garment. One sewn on the trunk (a pocket, a button, a lapel, a hem) goes as the cloth right under
        it does, never with one bone alone: a coat's pockets stood off it by a hand's breadth in every stride of a run.
        """
        s.n += 1
        if bone in TRUNK and any(p["fuse"] and not p["carve"] and p["bone"] in TRUNK for p in s.pp.k.parts): was, bone = bone, "laid"
        else: was = bone
        s.pp.add(f"make{s.n}", shape, zone, bone, fuse=False, mirror=mirror)
        for p in s.pp.k.parts[-2 if mirror else -1:]: p["was"] = was

    def loop(s, c, rx, rz, h, t, zone, bone, tilt=None, mirror=False, seg=28, wave=0.0, n=0):
        """A band round something: rx and rz its half widths, h half its height, t half its thickness; n ribs of depth `wave` (a rib knit)."""
        V_, F = torus((0, 0, 0), 1.0, 1.0, seg=max(seg, n * 3 if n else seg), ring=8); V_ = np.array(V_, float); r = np.hypot(V_[:, 0], V_[:, 1]); a = np.arctan2(V_[:, 1], V_[:, 0]); k = r - 1; q = np.sign(V_[:, 2]) * np.abs(V_[:, 2]) ** 0.6
        rib = 1 + wave * np.cos(a * n) if n else 1.0; X = np.stack([np.cos(a) * (rx + k * t * rib), np.sin(a) * (rz + k * t * rib), q * h], 1)
        if tilt is not None:                                   # its axis along a direction (in the game's axes)
            z = V(B(unit(*tilt))); x = np.cross((0, 1.0, 0), z); x /= np.linalg.norm(x); y = np.cross(z, x); X = X[:, :1] * x + X[:, 1:2] * y + X[:, 2:] * z
        s.add(outward((X + V(B(c)), F)), zone, bone, mirror)

    def depth(s, x, y, side):
        """How far the parts so far stand to the front (side 1) or the back (-1) at a place, measured by a ray at each, or None where none is met."""
        found = []
        for p in s.pp.k.parts:
            if p["carve"]: continue
            tree = p.get("tree")
            if tree is None: tree = p["tree"] = BVHTree.FromPolygons([tuple(v) for v in np.asarray(p["V"], float)], [list(map(int, f)) for f in p["F"]])
            hit = tree.ray_cast((x, -side * 3.0, y), (0, side, 0))[0]
            if hit is not None: found.append(-hit[1] * side)
        return max(found) * side if found else None

    def front(s, x, y, on=None, half=0.012):
        """How far forward the clothes stand at a place."""
        z = s.depth(x, y, 1)
        if z is not None: return max(z, 0.0)
        z = 0.0
        for p in s.pp.k.parts:
            if p["carve"]: continue
            Q = np.asarray(p["V"]); m = (np.abs(Q[:, 0] - x) < half + 0.012) & (np.abs(Q[:, 2] - y) < 0.022)
            if m.any(): z = max(z, float((-Q[m, 1]).max()))
        return z

    def plate(s, pts, thick, zone, bone, lift=0.003, mirror=False):
        """A flat piece on the front, its outline given as (x, y): a flap, a lapel, a pocket."""
        c = np.mean(pts, axis=0); fine = []
        for a, b in zip(pts, pts[1:] + pts[:1]): fine += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 5)[:-1]]
        inner = [(c[0] + (x - c[0]) * 0.55, c[1] + (y - c[1]) * 0.55) for x, y in fine]; rows = []
        for ring, up in ((fine, lift - 0.012), (fine, lift + thick * 0.7), (inner, lift + thick)): rows.append([B((x, y, s.front(x, y) + up)) for x, y in ring])
        rows.append([B((c[0], c[1], s.front(*c) + lift + thick))]); n = len(fine); Vs = sum(rows, []); F = [[r * n + j, r * n + (j + 1) % n, (r + 1) * n + (j + 1) % n, (r + 1) * n + j] for r in (0, 1) for j in range(n)] + [[2 * n + j, 2 * n + (j + 1) % n, 3 * n] for j in range(n)] + [list(range(n))[::-1]]
        s.add(outward((np.array(Vs, float), F)), zone, bone, mirror)

    # ---- what the garments ask for
    def hand(s):
        PALM, WR, EL = s.PALM, s.WR, s.EL; d = unit(*(WR - EL)); inn = unit(*(V((-1, -0.35, 0)) - d * (V((-1, -0.35, 0)) @ d))); fwd = V((0, 0, 1.0)); k = 0.92 + 0.08 * s.ADULT; pp = s.pp
        pp.add("palm", E(PALM - d * 0.006, (0.025 * k, 0.034 * k, 0.034 * k), roll=math.atan2(d[0], -d[1])), P, "hand.{s}", mirror=True); pp.add("wrist", T([WR - d * 0.012, PALM - d * 0.01], [s.AR * 0.66, s.AR * 0.6]), P, "hand.{s}", mirror=True)
        for i, (z, L) in enumerate(((0.0245, 0.036), (0.0085, 0.043), (-0.0085, 0.041), (-0.0235, 0.033))):
            a = PALM + d * 0.016 * k + fwd * z * k; pp.add(f"finger{i}", T([a, a + d * L * 0.62 * k + inn * 0.004, a + d * L * 0.9 * k + inn * 0.017 * k], [0.0118 * k, 0.0112 * k, 0.0094 * k], seg=10), P, "hand.{s}", mirror=True)
        a = PALM - d * 0.012 + fwd * 0.026 * k + inn * 0.008; pp.add("thumb", T([a, a + fwd * 0.014 + d * 0.014 + inn * 0.006, a + fwd * 0.014 + d * 0.032 + inn * 0.012], [0.0135 * k, 0.0118 * k, 0.0096 * k], seg=10), P, "hand.{s}", mirror=True)

    def cuff(s, r, h=0.011, t=0.006, at=0.86, zone=SHADE, n=0): c = s.EL + (s.WR - s.EL) * at; s.loop(c, r, r, h, t, zone, "foreArm.{s}", tilt=s.WR - s.EL, mirror=True, wave=0.22 if n else 0, n=n, seg=22)

    def hem(s, y, extra=0.0, h=0.014, t=0.006, zone=SHADE, bone="hips", n=0): s.loop((0, y, 0.002), s.TW * 0.975 + s.OFF + extra, (s.TD + s.OFF) * 0.975 + extra * 0.9, h, t, zone, bone, wave=0.22 if n else 0, n=n)

    def neckband(s, zone, r=0.062, h=0.008, t=0.0075, y=-0.012, z=0.002): s.loop((0, s.NECK + y, z), r * 1.12, r, h, t, zone, "spine", tilt=(0, 1, 0.14))

    def pockets(s, x, y, w, h, bone, zone=SHADE): s.plate([(x - w, y + h), (x + w, y + h * 1.25), (x + w, y - h * 0.9), (x - w, y - h)], 0.006, zone, bone, mirror=True)

    def stitched_sneaker(s):
        ax = s.AN[0]; pp = s.pp
        def last(Vb):
            Vb = Vb.copy(); y = -Vb[:, 1]; Vb[:, 2] = np.where(Vb[:, 2] > 0, Vb[:, 2] * (1 - 0.42 * np.clip(y, 0, 1) ** 1.4), np.maximum(Vb[:, 2], -0.7)); Vb[:, 0] *= 1 + 0.1 * np.clip(y, 0, 1) - 0.12 * np.clip(-y, 0, 1); return Vb
        s.add(E((ax, 0.043, 0.030), (0.052, 0.052, 0.094), deform=last, sub=4), P, "foot.{s}", True)
        s.add(E((ax, 0.030, 0.088), (0.0485, 0.027, 0.042), deform=last, sub=3), A, "foot.{s}", True)                      # the toe cap
        def flat(Vb): Vb = Vb.copy(); Vb[:, 2] = np.clip(Vb[:, 2] * 1.6, -0.8, 0.8); Vb[:, 0] *= 1 + 0.08 * np.clip(-Vb[:, 1], 0, 1); return Vb
        s.add(E((ax, 0.0135, 0.031), (0.0555, 0.0165, 0.1), deform=flat, sub=4), A, "foot.{s}", True)
        s.loop((ax, 0.074, -0.004), s.LR * 0.74, s.LR * 0.84, 0.011, 0.009, SHADE, "foot.{s}", tilt=(0, 1, 0.2), mirror=True, seg=20)
        for i, (z, y) in enumerate(((0.062, 0.0705), (0.046, 0.0795), (0.031, 0.0875))): s.add(T([(ax - 0.02, y - 0.006, z), (ax, y + 0.002, z + 0.003), (ax + 0.02, y - 0.006, z)], [0.0042] * 3, seg=6, per=3), W, "foot.{s}", True)
        s.add(E((ax, 0.056, -0.056), (0.013, 0.02, 0.009), sub=3), SHADE, "foot.{s}", True)

    def waisted(s, sz, waist, f):
        """How deep a skirt is for its breadth at a share `f` of the way down it, and where its middle is: the waist's own at the waistband, the skirt's from a fifth of the way down."""
        if waist is None: return sz, 0.0
        t = 1 - float(smoothstep(0.0, 0.2, f)); return sz + (waist[0] - sz) * t, waist[1] * t

    def pleats(s, profile, sz, zone, bone, n=16, deep=0.05, hem=SHADE, waist=None):
        """A skirt in box pleats: the profile (radius, height) from the hem up, the folds deepest at the hem; waist: its depth to its breadth at the waistband, and how far forward its middle is there."""
        seg = n * 6; ys = [y for _, y in profile]; rows = []; fine = []
        for (r0, y0), (r1, y1) in zip(profile, profile[1:]): fine += [(r0 + (r1 - r0) * t, y0 + (y1 - y0) * t) for t in np.linspace(0, 1, 4)[:-1]]
        fine.append(profile[-1]); fine = [(fine[0][0] - 0.012, fine[0][1] + 0.004)] + fine; C = []
        for i, (r, y) in enumerate(fine):
            f = 1 - (y - ys[0]) / (ys[-1] - ys[0]); dz, zz = s.waisted(sz, waist, f)
            for j in range(seg):
                a = 2 * math.pi * j / seg; q = (j % 6) / 6.0; fold = (0, 0.9, 1.0, 1.0, 0.9, 0)[j % 6]; rr = r * (1 - deep * max(f, 0.15) * (1 - fold)); rows.append(B((math.sin(a) * rr, y, math.cos(a) * rr * dz + zz))); C.append(P * (0.35 if fold == 0 else 1.0) + SHADE * (0.65 if fold == 0 else 0.0) if not (hem is not None and 1 <= i <= 1) else hem)
        m = len(fine); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)] + [[(m - 1) * seg + j for j in range(seg)], [j for j in range(seg)][::-1]]
        s.n += 1; s.pp.k.add(f"make{s.n}", outward((np.array(rows, float), F)), np.array(C), bone, fuse=False)

    # ---- the bags on a strap and the long skirt (plan 47 · WD4; style guide, "The bags and the long skirt")
    def under(s, *lay):
        """What a strap lies on: the shapes each of these lays down, taken off the piece again."""
        at = len(s.pp.k.parts)
        for fn in lay: fn()
        s.trees = [BVHTree.FromPolygons(np.asarray(p["V"], float).tolist(), p["F"]) for p in s.pp.k.parts[at:]]
        del s.pp.k.parts[at:]

    def reach(s, c, d):
        """How far out from a point within the clothes their surface is, along a direction (the game's axes)."""
        o, v, far = Vector(B(c)), Vector(B(d)).normalized(), 0.0
        for t in s.trees:
            hit = t.ray_cast(o + v, -v)
            if hit[0] is not None: far = max(far, 1.0 - hit[3])
        return far

    def round(s, high, low, off, n=64):
        """
        A band drawn tight round the body in the plane through two places of the front view (its highest and its lowest) and
        the way to the front: its points, and the way out at each. It lies on what stands out and spans what lies between, and
        goes no lower than its lowest place, which is put outside the clothes there.
        """
        if low[0] > 0.05: low = (max(low[0], s.reach((0, low[1], 0), (1, 0, 0)) + 0.004), low[1])
        c = (V((*high, 0)) + V((*low, 0))) / 2; d = V(unit(*(V((*low, 0)) - V((*high, 0))))); z = V((0, 0, 1.0))
        ang = np.linspace(0, 2 * math.pi, 180, endpoint=False)
        Q = np.array([(math.cos(a), math.sin(a)) for a in ang]) * np.array([s.reach(c, d * math.cos(a) + z * math.sin(a)) for a in ang])[:, None]
        if low[0] > 0.05: Q[:, 0] = np.minimum(Q[:, 0], np.linalg.norm(V(low) - V(high)) / 2)
        # Tight: the hull of the section, and its points at even steps along it
        order = sorted(map(tuple, Q))
        def chain(pts):
            h = []
            for p in pts:
                while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
                h.append(p)
            return h[:-1]
        H = np.array(chain(order) + chain(order[::-1])); L = np.append(0, np.cumsum(np.linalg.norm(np.roll(H, -1, 0) - H, axis=1))); H2 = np.vstack([H, H[:1]])
        U = np.stack([np.interp(np.linspace(0, L[-1], n, endpoint=False), L, H2[:, i]) for i in (0, 1)], 1)
        for _ in range(3): U = (np.roll(U, 1, 0) + 2 * U + np.roll(U, -1, 0)) / 4
        t = np.roll(U, -1, 0) - np.roll(U, 1, 0); N = np.stack([t[:, 1], -t[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
        U = U + N * off
        return [c + d * u + z * v for u, v in U], [d * u + z * v for u, v in N], np.cross(d, z)

    def tape(s, pts, out, across, wide, thick, zone, bone, side=0.0):
        """A flat band closed round the points of round(), `wide` half across, pushed aside in its own plane by `side`."""
        seg, rows = 10, []
        for p, o in zip(pts, out):
            for a in np.linspace(0, 2 * math.pi, seg, endpoint=False):
                cs, sn = math.cos(a), math.sin(a); rows.append(B(p + across * (side + np.sign(cs) * abs(cs) ** 0.6 * wide) + o * (np.sign(sn) * abs(sn) ** 0.6 * thick)))
        n = len(pts); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) % n * seg + (j + 1) % seg, (i + 1) % n * seg + j] for i in range(n) for j in range(seg)]
        s.add(outward((np.array(rows, float), F)), zone, bone)

    def webbing(s, pts, wide, thick, zone, bone, low, high, off=0.0):
        """
        An open strap of webbing through points (drawn on the side of +X and mirrored): flat, `wide` half across at each of
        them, lying on what is worn wherever it runs between two heights, its flat side to the body all the way round.
        """
        P0 = [V(p) for p in pts]; P1 = [P0[0] * 2 - P0[1]] + P0 + [P0[-1] * 2 - P0[-2]]; Q, Wd = [], []
        for i in range(len(P0) - 1):
            a, b, c, d = P1[i:i + 4]
            for t in np.linspace(0, 1, 7, endpoint=i == len(P0) - 2):
                Q.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); Wd.append(wide[i] * (1 - t) + wide[i + 1] * t)
        Q = np.array(Q); N = np.zeros_like(Q)
        for i, p in enumerate(Q):
            flat_ = V((p[0], 0, p[2])); far = np.linalg.norm(flat_)
            if low < p[1] < high and far > 1e-4:
                n = flat_ / far; Q[i] = V((0, p[1], 0)) + n * (s.reach((0, p[1], 0), n) + thick * 1.3 + off * smoothstep(low + 0.03, low + 0.07, p[1]))
        for _ in range(2): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        for i, p in enumerate(Q):
            up = smoothstep(high - 0.05, high + 0.02, p[1]); o = V((p[0] * 0.8, 0, p[2] * 1.0)); o = o / max(np.linalg.norm(o), 1e-6) * (1 - up) + V((0.25, 1.0, p[2] * 6.0)) * up
            t = Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]; t = t / np.linalg.norm(t); o = o - t * o.dot(t); N[i] = o / np.linalg.norm(o)
        for _ in range(3): N[1:-1] = (N[:-2] + 2 * N[1:-1] + N[2:]) / 4
        seg, rows = 10, []
        for i, p in enumerate(Q):
            t = Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]; t = t / np.linalg.norm(t); o = N[i] - t * N[i].dot(t); o = o / np.linalg.norm(o); x = np.cross(o, t)
            for a in np.linspace(0, 2 * math.pi, seg, endpoint=False):
                cs, sn = math.cos(a), math.sin(a); rows.append(B(p + x * (np.sign(cs) * abs(cs) ** 0.55 * Wd[i]) + o * (np.sign(sn) * abs(sn) ** 0.55 * thick)))
        n = len(Q); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [list(range(seg)), [(n - 1) * seg + j for j in range(seg)][::-1]]
        s.add(outward((np.array(rows, float), F)), zone, bone, True)

    def hung(s, turn, y, tall, thick):
        """Where a bag hangs against the hips: its middle at a height and a turn round from the front, clear of what is worn over all its height, and a way to lay boxes on it."""
        n = V((math.sin(turn), 0, math.cos(turn))); far = max(s.reach((0, h, 0), n) for h in np.linspace(y - tall * 0.4, y + tall, 5)); c = V((0, y, 0)) + n * (far + thick); r = V((math.cos(turn), 0, -math.sin(turn)))
        def box(at, half, zone, bone, m=4, deform=None):
            q = c + r * at[0] + V((0, at[1], 0)) + n * at[2]
            s.add(Box(q, half, yaw=turn, n=m) if deform is None else E(q, half, yaw=turn, deform=deform), zone, bone)
        return box

    def along(s, up, down, high, low):
        """Weights that go from one bone below to another above, between two heights."""
        def w(Pb, nb, bi):
            t = smoothstep(low, high, Pb[:, 2]); X = np.zeros((len(Pb), nb)); X[:, bi[down]] = 1 - t; X[:, bi[up]] += t; return X
        return w

    def shoulder_bag(s, neck, hip, y, k, up="spine", low="hips", turn=2.4):
        pts, out, across = s.round((-neck[0], neck[1]), hip, 0.004 * k)
        s.tape(pts, out, across, 0.0125 * k, 0.0045 * k, A, s.along(up, low, s.CHEST, hip[1]))
        b = s.hung(turn, y, 0.05 * k, 0.027 * k)
        b((0, -0.004 * k, 0), (0.068 * k, 0.05 * k, 0.025 * k), P, low); b((0, 0.021 * k, 0.003 * k), (0.071 * k, 0.03 * k, 0.027 * k), P, low); b((0, -0.006 * k, 0.0045 * k), (0.0715 * k, 0.0055 * k, 0.027 * k), SHADE, low)
        b((0, -0.004 * k, 0.031 * k), (0.012 * k, 0.017 * k, 0.005 * k), A, low); b((0, -0.013 * k, 0.034 * k), (0.015 * k, 0.009 * k, 0.005 * k), W * 0.86, low)

    def waist_bag(s, y, k, bone="spine", turn=0.32):
        pts, out, across = s.round((-0.02, y), (0.02, y), 0.004 * k)
        s.tape(pts, out, across, 0.012 * k, 0.0045 * k, A, bone)
        b = s.hung(turn, y - 0.004 * k, 0.03 * k, 0.018 * k)
        def pouch(Vb): Vb = Vb.copy(); Vb[:, 0] = np.sign(Vb[:, 0]) * np.abs(Vb[:, 0]) ** 0.8; Vb[:, 0] *= 1 - 0.16 * np.clip(-Vb[:, 2], 0, 1); return Vb
        b((0, -0.004 * k, 0), (0.064 * k, 0.036 * k, 0.028 * k), P, bone, deform=pouch); b((0, -0.013 * k, 0.012 * k), (0.045 * k, 0.019 * k, 0.021 * k), SHADE, bone, deform=pouch)
        b((0, 0.013 * k, 0.0205 * k), (0.043 * k, 0.0035 * k, 0.005 * k), A, bone); b((0.038 * k, 0.007 * k, 0.022 * k), (0.0045 * k, 0.009 * k, 0.004 * k), W * 0.86, bone)
        q = s.hung(math.pi, y, 0.01 * k, 0.006 * k); q((0, 0, 0), (0.017 * k, 0.0145 * k, 0.005 * k), W * 0.86, bone)

    def tote(s, neck, hip, y, k, up="spine", low="hips", turn=2.4):
        pts, out, across = s.round(neck, hip, 0.004 * k)
        for side in (1, -1): s.tape(pts, out, across, 0.0062 * k, 0.0045 * k, A, s.along(up, low, s.CHEST, hip[1]), side=side * 0.0125 * k)
        b = s.hung(turn, y, 0.075 * k, 0.03 * k)
        def sack(Vb):
            # Squared, flat above and below, narrower at its foot
            Vb = np.sign(Vb) * np.abs(Vb) ** 0.45; Vb /= np.abs(Vb).max(0); Vb[:, 0] *= 1 - 0.14 * (0.5 - 0.5 * Vb[:, 2]); Vb[:, 1] *= 1 - 0.1 * np.clip(Vb[:, 2], 0, 1); return Vb
        b((0, 0, 0), (0.07 * k, 0.076 * k, 0.029 * k), P, low, deform=sack)
        b((0, -0.056 * k, 0), (0.0635 * k, 0.021 * k, 0.0305 * k), A, low); b((0, 0.067 * k, 0), (0.0715 * k, 0.0075 * k, 0.029 * k), SHADE, low)
        b((0, 0.0735 * k, 0), (0.06 * k, 0.0035 * k, 0.018 * k), P * 0.3, low)

    def long_skirt(s, profile, sz, top_y, n=14, deep=0.035, over=None, waist=None):
        """
        A skirt to the ankles in soft folds: its profile (radius, height) from the hem up. Above the knee its cloth goes with the
        thighs and below it with the shins, the left half with the left leg; about the hips it is the skirt's own, and over them (top_y) the hips', or its top would swing out through a shirt.
        Under a coat (over: how much of the coat goes with the thigh at a depth z) all above the knee goes as the coat does.
        """
        seg = n * 6; fine = []
        for (r0, y0), (r1, y1) in zip(profile, profile[1:]): fine += [(r0 + (r1 - r0) * t, y0 + (y1 - y0) * t) for t in np.linspace(0, 1, 7)[:-1]]
        fine.append(profile[-1]); fine = [(fine[0][0] - 0.012, fine[0][1] + 0.004)] + fine; rows, C = [], []
        lo, hi = profile[0][1], profile[-1][1]
        for i, (r, y) in enumerate(fine):
            f = 1 - (y - lo) / (hi - lo); dz, zz = s.waisted(sz, waist, f)
            for j in range(seg):
                a = 2 * math.pi * j / seg; fold = 0.5 + 0.5 * math.cos(a * n); rr = r * (1 - deep * min(1.0, 1.6 * f) * (1 - fold)); rows.append(B((math.sin(a) * rr, y, math.cos(a) * rr * dz + zz)))
                q = 0.5 * (1 - fold) ** 2 * min(1.0, 2 * f); C.append(SHADE if y < lo + 0.012 * (hi - lo) / 0.36 else P * (1 - q) + SHADE * q)
        m = len(fine); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)] + [[(m - 1) * seg + j for j in range(seg)], [j for j in range(seg)][::-1]]
        KN, LT = s.KN, s.LT; wide = LT[0] * 0.8
        def weights(Pb, nb, bi):
            x, y = Pb[:, 0], Pb[:, 2]; X = np.zeros((len(Pb), nb)); legs = 0.88 * (1 - smoothstep(LT[1] - 0.35 * (LT[1] - KN[1]), top_y, y)); left = smoothstep(-wide, wide, x); shin = 0.85 * (1 - smoothstep(KN[1] - 0.3 * (LT[1] - KN[1]), KN[1] + 0.3 * (LT[1] - KN[1]), y))
            if over is not None:
                low = 1 - smoothstep(KN[1] - 0.45 * (LT[1] - KN[1]), KN[1] + 0.05 * (LT[1] - KN[1]), y); legs = over(-Pb[:, 1]) * (1 - low) + 0.7 * low; shin = 0.85 * low
            high = smoothstep(top_y - 0.05 * (LT[1] - KN[1]), top_y + 0.12 * (LT[1] - KN[1]), y)
            X[:, bi["skirt"]] = (1 - legs) * (1 - high); X[:, bi["hips"]] = (1 - legs) * high
            for side, share in (("L", left), ("R", 1 - left)): X[:, bi["thigh." + side]] += legs * share * (1 - shin); X[:, bi["shin." + side]] += legs * share * shin
            return X
        s.n += 1; s.pp.k.add(f"make{s.n}", outward((np.array(rows, float), F)), np.array(C), weights, fuse=False)

    def grown_shoe(s):
        """A trainer over a grown foot (heel and instep on the foot, the front on the toes): a sole, a cap, a padded collar and laces."""
        SZ, AN, BALL = s.SZ, s.AN, s.BALL; k = SZ
        def flat(Vb): Vb = Vb.copy(); Vb[:, 2] = np.clip(Vb[:, 2] * 1.6, -0.8, 0.8); return Vb
        s.add(E((AN[0], 0.0145 * k, (AN[2] + BALL[2]) / 2 - 0.022 * k), (0.047 * k, 0.0165 * k, (BALL[2] - AN[2]) / 2 + 0.066 * k), deform=flat, sub=4), A, "foot.{s}", True)
        s.add(E((BALL[0], 0.0145 * k, BALL[2] + 0.02 * k), (0.0515 * k, 0.0168 * k, 0.061 * k), deform=flat, sub=4), A, "toe.{s}", True)
        s.add(E((BALL[0], 0.024 * k, BALL[2] + 0.046 * k), (0.042 * k, 0.0215 * k, 0.034 * k), sub=4), A, "toe.{s}", True)
        s.loop((AN[0], 0.078 * k, AN[2] - 0.004 * k), 0.04 * k, 0.046 * k, 0.011 * k, 0.009 * k, SHADE, "foot.{s}", tilt=(0, 1, 0.22), mirror=True, seg=20)
        a, b = V((AN[0], 0.088 * k, AN[2] + 0.034 * k)), V((AN[0], 0.066 * k, BALL[2] - 0.012 * k))
        for i in range(4): c = a + (b - a) * (i / 3); s.add(T([c + V((-0.021 * k, -0.007 * k, 0)), c + V((0, 0.0015 * k, 0.003 * k)), c + V((0.021 * k, -0.007 * k, 0))], [0.0036 * k] * 3, seg=6, per=3), W, "foot.{s}", True)

    def button(s, x, y, r, bone, zone=SHADE):
        """A button sewn flat on the front, with a dished middle."""
        z = s.front(x, y); s.add(E((x, y, z + r * 0.12), (r, r, r * 0.42), sub=3), zone, bone); s.add(E((x, y, z + r * 0.42), (r * 0.52, r * 0.52, r * 0.2), sub=2), K * 0.5 + zone * 0.5, bone)

    def flap(s, x, y, w, h, bone, pocket=0.0, zone=P):
        """A pocket's flap that hangs from y, a side each, on a pocket laid under it."""
        if pocket: s.plate([(x - w * 0.94, y - 0.004), (x + w * 0.94, y - 0.004), (x + w * 0.94, y - pocket * 0.86), (x + w * 0.7, y - pocket), (x - w * 0.7, y - pocket), (x - w * 0.94, y - pocket * 0.86)], 0.004, zone, bone, lift=0.002, mirror=True)
        s.plate([(x - w, y), (x + w, y + 0.003), (x + w, y - h * 0.8), (x + w * 0.8, y - h), (x - w * 0.8, y - h * 1.04), (x - w, y - h * 0.84)], 0.0055, SHADE, bone, lift=0.005, mirror=True)

    def welt(s, x, y, w, h, bone):
        """A breast pocket's edge, on the left alone."""
        s.plate([(x - w, y - h * 0.4), (x + w, y + h * 0.9), (x + w, y - h * 1.1), (x - w, y - h * 2.2)], 0.004, SHADE, bone, lift=0.003)

    def seam(s, pts, bone=None, mirror=True, r=0.0016, back=False):
        """A sewn line over the garment through places (x, y), laid on it as thin patches once it is fused (a thread of its own had an outline three times its breadth)."""
        side = -1.0 if back else 1.0
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / 0.022))
            for i in range(n):
                x, y = a[0] + (b[0] - a[0]) * (i + 0.5) / n, a[1] + (b[1] - a[1]) * (i + 0.5) / n; up = ((b[0] - a[0]) / L, (b[1] - a[1]) / L, 0)
                nrm = unit(x * 3.2, 0.0, side); s.pp.decal((x + nrm[0] * 0.5, y, nrm[2] * 0.5), tuple(nrm), (r, L / n * 0.54), SHADE, up=up, mirror=mirror and abs(x) > 1e-6, rings=2, segs=8, eps=0.0016)

    def behind(s, x, y):
        z = s.depth(x, y, -1)
        if z is not None: return min(z, 0.0)
        z = 0.0
        for p in s.pp.k.parts:
            if p["carve"]: continue
            Q = np.asarray(p["V"]); m = (np.abs(Q[:, 0] - x) < 0.024) & (np.abs(Q[:, 2] - y) < 0.022)
            if m.any(): z = min(z, float((-Q[m, 1]).min()))
        return z

    def back_seam(s, top, low, r=0.0013):
        s.seam([(0.0, top), (0.0, low)], mirror=False, back=True)

    def half_belt(s, y, wide):
        """A coat's half belt across the small of the back, a button at each end."""
        xs = np.linspace(-wide * 0.55, wide * 0.55, 9); k = s.SZ
        s.add(T([(x, y, s.behind(x, y) + 0.001 * k) for x in xs], [0.0095 * k] * 9, seg=10, per=2), SHADE, "spine")
        for sd in (1, -1): s.add(E((sd * wide * 0.5, y, s.behind(wide * 0.5, y) - 0.0005 * k), (0.007 * k, 0.007 * k, 0.004 * k), sub=2), K * 0.5 + SHADE * 0.5, "spine")

    def sleeve_buttons(s, r):
        """Three small buttons up the outer side of each cuff."""
        d = unit(*(s.WR - s.EL)); out = unit(*(V((1.0, 0.3, -0.25)) - d * (V((1.0, 0.3, -0.25)) @ d))); k = s.SZ
        for t in (0.86, 0.80, 0.74): s.add(E(s.EL + (s.WR - s.EL) * t + out * (r + 0.004 * k), (0.0055 * k,) * 3, sub=2), K * 0.5 + SHADE * 0.5, "foreArm.{s}", True)

    def collar_points(s, long, zone=P):
        """A shirt's or a jacket's collar turned down to two points."""
        N, k = s.NECK, s.SZ
        s.plate([(0.006 * k, N + 0.004 * k), (0.052 * k, N + 0.006 * k), (0.060 * k, N - 0.02 * k), (0.047 * k, N - long * 0.86), (0.036 * k, N - long * 0.74)], 0.0085 * k, zone, "chest", lift=0.012 * k, mirror=True)

    def trouser_make(s, y, wide, deep):
        """What makes trousers of two tubes: a belt's loops and buckle, the fly, slanting side pockets, two pockets behind, a crease down each leg's seam."""
        k = s.SZ
        for a in (0.62, 1.35, 2.3): s.add(E((math.sin(a) * (wide + 0.003 * k), y, math.cos(a) * (deep + 0.004 * k)), (0.0045 * k, 0.017 * k, 0.0045 * k), yaw=a, sub=2), P, "hips", True)
        z = deep + 0.0082 * k; b = [(-0.021, 0.0145), (0.021, 0.0145), (0.021, -0.0145), (-0.021, -0.0145), (-0.021, 0.0145)]
        s.add(T([(u * k, y + v * k, z) for u, v in b], [0.0026 * k] * 5, seg=6, per=1), W * 0.85, "hips")
        s.seam([(0.004 * k, y - 0.016 * k), (0.004 * k, y - 0.07 * k), (0.0, y - 0.088 * k)], "hips", mirror=False)
        s.seam([(wide * 0.52, y - 0.016 * k), (wide * 0.66, y - 0.05 * k), (wide * 0.80, y - 0.066 * k)], "hips", r=0.0018)
        for sd in (1, -1):
            x = wide * 0.46; s.add(T([(sd * (x - 0.026 * k), y - 0.045 * k, s.behind(x - 0.026 * k, y - 0.045 * k)), (sd * (x + 0.026 * k), y - 0.045 * k, s.behind(x + 0.026 * k, y - 0.045 * k))], [0.0034 * k] * 2, seg=6, per=3), SHADE, "hips")

    def lapels(s, low, zone=SHADE, wide=0.052, bone="spine"):
        """A coat's collar turned down into two lapels, from the neck to where it closes."""
        N = s.NECK; s.plate([(0.012, low), (0.03, low + 0.012), (wide + 0.012, N - 0.066), (wide - 0.008, N - 0.058), (wide + 0.004, N - 0.03), (0.034, N - 0.006), (0.022, N - 0.03)], 0.012, zone, bone, lift=0.014, mirror=True)
        s.loop((0, N - 0.004, -0.004), 0.071, 0.064, 0.015, 0.009, zone, bone, tilt=(0, 1, 0.3))

    def rucksack(s, by, k, shoulder, low, bone="chest"):
        """
        A traveller's rucksack for a grown back (what the camera behind a player sees all day): a body wider at its foot, a lid
        with piping and two leather straps buckled over it, a front pocket with its zip, side pockets with a bottle in one, a
        rolled mat under it, a loop on top and a charm; its shoulder straps lie on whatever is worn under them, at `shoulder`
        (across, up) and round the ribs at the height `low`.
        """
        from peoplekit import Box
        back = V((0, 0, -1)); z0 = -max(s.reach((0, h, 0), back) for h in np.linspace(by - 0.09 * k, by + 0.10 * k, 5)) - 0.058 * k
        at = lambda x, y, z: (x * k, by + y * k, z0 - z * k); box = lambda c, h, n=4, **q: Box(at(*c), tuple(x * k for x in h), n=n, **q)
        def sack(Vb): Vb = boxy(3.6)(Vb).copy(); u = Vb[:, 2]; Vb[:, 0] *= 1 - 0.10 * u; Vb[:, 1] *= 1 - 0.14 * u; return Vb
        leather, steel = SHADE * 0.55 + A * 0.0, W * 0.8
        s.add(E(at(0, 0, 0), (0.118 * k, 0.140 * k, 0.062 * k), deform=sack, sub=4), P, "bag")
        s.add(box((0, 0.098, 0.004), (0.114, 0.048, 0.068), 3.4), A, "bag"); s.add(box((0, 0.056, 0.006), (0.1175, 0.0075, 0.0715), 5), leather, "bag")          # the lid and its piping
        s.add(box((0, -0.070, 0.058), (0.076, 0.054, 0.024), 3.6), P, "bag"); s.add(box((0, -0.036, 0.0775), (0.058, 0.0045, 0.006), 6), leather, "bag")            # the pocket and its zip
        s.add(box((0.05, -0.036, 0.085), (0.0055, 0.013, 0.004), 5), steel, "bag")
        for x in (1, -1):
            s.add(T([at(x * 0.062, 0.140, 0.020), at(x * 0.062, 0.118, 0.066), at(x * 0.062, 0.07, 0.0785), at(x * 0.062, 0.005, 0.072)], [0.0085 * k] * 4, seg=8, per=4), leather, "bag")
            s.add(box((x * 0.062, 0.022, 0.0785), (0.0145, 0.012, 0.0055), 6), steel, "bag"); s.add(box((x * 0.062, 0.022, 0.082), (0.008, 0.006, 0.0045), 6), leather, "bag")
            s.add(box((x * 0.121, -0.070, -0.002), (0.024, 0.050, 0.040), 3.2), SHADE, "bag")
        s.add(lathe(at(0.127, -0.05, -0.002), [(0.0, -0.03 * k), (0.019 * k, -0.03 * k), (0.020 * k, 0.045 * k), (0.012 * k, 0.062 * k), (0.012 * k, 0.082 * k), (0.0, 0.084 * k)], seg=12), W, "bag")   # the bottle
        s.add(T([at(-0.112, -0.160, 0.006), at(0, -0.160, 0.010), at(0.112, -0.160, 0.006)], [0.031 * k] * 3, seg=14, per=2), A, "bag")                                   # the mat, its rolled ends and its two ties
        for x in (1, -1):
            s.add(T([at(x * 0.110, -0.160, 0.006), at(x * 0.117, -0.160, 0.006)], [0.021 * k] * 2, seg=12, per=1), W, "bag")
            s.add(torus(at(x * 0.062, -0.160, 0.009), 0.0325 * k, 0.0045 * k, roll=math.pi / 2, seg=16, ring=6), leather, "bag")
        s.add(T([at(-0.024, 0.138, -0.022), at(0, 0.172, -0.024), at(0.024, 0.138, -0.022)], [0.0075 * k] * 3, seg=8, per=5), leather, "bag")
        s.add(T([at(-0.062, 0.012, 0.086), at(-0.066, -0.012, 0.090)], [0.0028 * k] * 2, seg=6, per=1), leather, "bag"); s.add(E(at(-0.066, -0.026, 0.092), (0.0135 * k,) * 3, sub=2), W, "bag")
        # The shoulder straps: over the shoulder, down the chest and round the ribs, on what is worn there
        def skin(turn, y, out=0.004): n = V((math.sin(turn), 0, math.cos(turn))); return tuple(V((0, y, 0)) + n * (s.reach((0, y, 0), n) + out * k))
        sx, sy = shoulder; pts = [at(0.05, 0.105, -0.035), (sx * 0.92, sy - 0.004 * k, -s.TD * 0.55), (sx, sy + 0.006 * k, 0.0), skin(0.78, sy - 0.075 * k), skin(0.70, (sy + low) / 2), skin(1.05, low + 0.035 * k), skin(1.60, low + 0.006 * k), skin(2.25, low), at(0.085, -0.100, -0.030)]
        s.webbing(pts, [w * k for w in (0.015, 0.019, 0.021, 0.021, 0.019, 0.0125, 0.0095, 0.0095, 0.0095)], 0.0042 * k, leather, bone, low + 0.01 * k, sy - 0.03 * k, 0.008 * k)      # (over a coat's lapels)
        # (a buckle where the padded part ends, on the strap)
        n = V((math.sin(0.74), 0, math.cos(0.74))); y = low + (sy - low) * 0.44; r = s.reach((0, y, 0), n) + 0.019 * k
        s.add(Box(tuple(V((0, y, 0)) + n * r), (0.0165 * k, 0.0095 * k, 0.004 * k), yaw=0.74, n=5), steel, bone, True)

    def backpack(s, by=None, z=None, k=1.0, straps=None, bone="spine"):
        by = s.WAIST + (s.CHEST - s.WAIST) * 0.6 if by is None else by; z = -s.TD - 0.05 if z is None else z; O = V((0, by, z)); Box = __import__("peoplekit").Box
        at = lambda c: tuple(O + (V(c) - O) * k); box = lambda c, h, n=4: Box(at(c), tuple(x * k for x in h), n=n)
        s.add(box((0, by, z), (0.086, 0.098, 0.05)), P, "bag"); s.add(box((0, by + 0.058, z - 0.01), (0.089, 0.046, 0.055)), A, "bag")                                  # the body and its lid
        s.add(box((0, by - 0.042, z - 0.046), (0.056, 0.04, 0.02)), P, "bag"); s.add(box((0, by - 0.012, z - 0.054), (0.058, 0.013, 0.017)), SHADE, "bag")            # a pocket with a flap
        s.add(E(at((0.09, by - 0.034, z)), (0.021 * k, 0.042 * k, 0.032 * k), sub=3), SHADE, "bag", True); s.add(T([at((-0.022, by + 0.1, z)), at((0, by + 0.124, z)), at((0.022, by + 0.1, z))], [0.0075 * k] * 3, seg=8, per=4), SHADE, "bag")
        s.add(box((0, by + 0.012, z - 0.066), (0.011, 0.034, 0.006)), W, "bag"); s.add(box((0, by - 0.012, z - 0.074), (0.016, 0.011, 0.005)), K * 0 + W * 0.7, "bag")
        if straps is not None: s.pp.add("strap", T(straps, [0.0125 * k, 0.0145 * k, 0.0145 * k, 0.0135 * k, 0.011 * k, 0.0095 * k, 0.0095 * k], seg=10, per=4), P, bone, fuse=False, mirror=True); return
        N, C, WA, TD = s.NECK, s.CHEST, s.WAIST, s.TD
        pts = [(0.066, N - 0.02, -TD * 0.95), (0.074, N + 0.014, 0.0), (0.076, N - 0.03, TD * 0.75), (0.08, C - 0.0, TD + 0.014), (0.088, WA + 0.016, TD * 0.72), (0.098, WA + 0.006, 0.0), (0.075, WA + 0.0, -TD * 0.95)]
        s.pp.add("strap", T(pts, [0.0125, 0.0145, 0.0145, 0.0135, 0.011, 0.0095, 0.0095], seg=10, per=4), P, "spine", fuse=False, mirror=True)
        s.add(box((0.0795, C + 0.002, TD + 0.026), (0.0175, 0.008, 0.005)), W, "spine", True)
