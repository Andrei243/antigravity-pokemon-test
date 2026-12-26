# What gives the chibi people's clothes their make (style guide, "Characters from files"): bands, collars, lapels, laces,
# pleats, pockets, all loose pieces laid on a garment already shaped, in the garment's own zones.
import math
import numpy as np
from mathutils.bvhtree import BVHTree
from peoplekit import B, E, T, V, P, A, W, K, SHADE, torus, strip, unit
from sculptkit import outward, hull


class Wear:
    def __init__(s, pp, g): s.pp, s.__dict__["g"] = pp, g; s.__dict__.update(g); s.n = 0

    def add(s, shape, zone, bone, mirror=False): s.n += 1; s.pp.add(f"make{s.n}", shape, zone, bone, fuse=False, mirror=mirror)

    def loop(s, c, rx, rz, h, t, zone, bone, tilt=None, mirror=False, seg=28, wave=0.0, n=0):
        """A band round something: rx and rz its half widths, h half its height, t half its thickness; n ribs of depth `wave` (a rib knit)."""
        V_, F = torus((0, 0, 0), 1.0, 1.0, seg=max(seg, n * 3 if n else seg), ring=8); V_ = np.array(V_, float); r = np.hypot(V_[:, 0], V_[:, 1]); a = np.arctan2(V_[:, 1], V_[:, 0]); k = r - 1; q = np.sign(V_[:, 2]) * np.abs(V_[:, 2]) ** 0.6
        rib = 1 + wave * np.cos(a * n) if n else 1.0; X = np.stack([np.cos(a) * (rx + k * t * rib), np.sin(a) * (rz + k * t * rib), q * h], 1)
        if tilt is not None:                                   # its axis along a direction (in the game's axes)
            z = V(B(unit(*tilt))); x = np.cross((0, 1.0, 0), z); x /= np.linalg.norm(x); y = np.cross(z, x); X = X[:, :1] * x + X[:, 1:2] * y + X[:, 2:] * z
        s.add(outward((X + V(B(c)), F)), zone, bone, mirror)

    def reach(s, x, y, side):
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
        z = s.reach(x, y, 1)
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

    def pleats(s, profile, sz, zone, bone, n=16, deep=0.05, hem=SHADE):
        """A skirt in box pleats: the profile (radius, height) from the hem up, the folds deepest at the hem."""
        seg = n * 6; ys = [y for _, y in profile]; rows = []; fine = []
        for (r0, y0), (r1, y1) in zip(profile, profile[1:]): fine += [(r0 + (r1 - r0) * t, y0 + (y1 - y0) * t) for t in np.linspace(0, 1, 4)[:-1]]
        fine.append(profile[-1]); fine = [(fine[0][0] - 0.012, fine[0][1] + 0.004)] + fine; C = []
        for i, (r, y) in enumerate(fine):
            f = 1 - (y - ys[0]) / (ys[-1] - ys[0]); 
            for j in range(seg):
                a = 2 * math.pi * j / seg; q = (j % 6) / 6.0; fold = (0, 0.9, 1.0, 1.0, 0.9, 0)[j % 6]; rr = r * (1 - deep * max(f, 0.15) * (1 - fold)); rows.append(B((math.sin(a) * rr, y, math.cos(a) * rr * sz))); C.append(P * (0.35 if fold == 0 else 1.0) + SHADE * (0.65 if fold == 0 else 0.0) if not (hem is not None and 1 <= i <= 1) else hem)
        m = len(fine); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)] + [[(m - 1) * seg + j for j in range(seg)], [j for j in range(seg)][::-1]]
        s.n += 1; s.pp.k.add(f"make{s.n}", outward((np.array(rows, float), F)), np.array(C), bone, fuse=False)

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
        z = s.reach(x, y, -1)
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
