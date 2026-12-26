# The chibi people's hair (style guide, "Characters from files"): every cut is a smooth cap over the skull and clumps
# laid on it from the crown's whorl, each a tapered blade with a ridge down its middle and a point at its end, in two
# layers: the under one darker, the over one between its clumps. Nothing is fused, so every clump keeps its edge and the
# engine's outline draws a line where one lies over another.
import math
import numpy as np
from peoplekit import B, E, T, V, P, W, SHADE, torus, unit
from sculptkit import outward, spline


class Hair:
    def __init__(s, pp, H, R, hatted, neck, deep=1.0, long=1.0):
        s.long = long; s.deep = deep                      # how much further the skull goes back and forward than to the sides
        s.pp, s.H, s.R, s.hat, s.neck, s.n = pp, H, R, hatted, neck, 0
        s.C = H + V((0, 0.02, -0.02)); s.whorl = unit(0, 0.93, -0.37)

    def dir(s, az, el): return V((math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)))

    def clump(s, pts, w, t, shade=0.0, bone="head", root=0.55, fat=0.36, swing=None, up=None, run=1.45):
        pts = [(p[0], p[1], s.C[2] + (p[2] - s.C[2]) * s.deep) for p in pts]
        """A clump through points (in the game's axes): w half its breadth, t its depth; root its share of the breadth where it starts; swing(point) how far it goes with the hair's own bone."""
        C = np.array(spline([list(p) for p in pts], n=13), float); m = len(C); u = np.linspace(0, 1, m)
        T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True) + 1e-9
        N = C - s.C; N[:, 1] *= np.clip(1 + (C[:, 1] - s.H[1]) / s.R * 0.9 + 0.35, 0.05, 1)          # away from the head; below it, away from the back
        if up is not None: N = N * 0.3 + np.asarray(up) * s.R
        N -= (N * T_).sum(1, keepdims=True) * T_; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; S = np.cross(T_, N)
        g = np.clip(u / fat, 0, 1); g = g * g * (3 - 2 * g); q = np.clip((u - fat) / (1 - fat), 0, 1); p = np.where(u < fat, root + (1 - root) * g, (1 - q ** run) ** 0.95)
        ring = [(-1, 0), (-0.66, 0.52), (-0.2, 0.94), (0.06, 1.0), (0.62, 0.6), (1, 0), (0.5, -0.45), (-0.5, -0.45)]; k = len(ring); Vs, col = [], []
        for i in range(m - 1):
            for x, h in ring:
                Vs.append(C[i] + S[i] * x * w * p[i] + N[i] * h * t * (0.35 + 0.65 * p[i])); a = np.clip(shade + 0.55 * max(0, 0.3 - u[i]) / 0.3 + (0.35 if h <= 0 else 0), 0, 1); col.append(P * (1 - a) + SHADE * a)
        Vs.append(C[-1]); col.append(P * (1 - shade) + SHADE * shade); F = [list(range(k))[::-1]]
        for i in range(m - 2): F += [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for j in range(k)]
        F += [[(m - 2) * k + j, (m - 2) * k + (j + 1) % k, (m - 1) * k] for j in range(k)]
        Vb = np.array([B(v) for v in Vs], float); shape = outward((Vb, F)); s.n += 1
        if swing is not None: bone = ("head", "hair", np.array([np.clip(swing(v), 0, 1) for v in Vs]))
        s.pp.k.add(f"clump{s.n}", shape, np.array(col), bone, fuse=False)

    def over(s, tip, w, t=0.03, lift=0.05, flick=0.04, base=1.03, start=None, low=None, **kw):
        """A clump laid over the head from the whorl (or start) to a tip (azimuth, elevation), falling on to `low` below the head when given."""
        a = s.whorl if start is None else s.dir(*start); b = s.dir(*tip); om = math.acos(np.clip(a @ b, -1, 1)); pts = []
        for u in np.linspace(0, 1, 7):
            d = (a * math.sin((1 - u) * om) + b * math.sin(u * om)) / max(math.sin(om), 1e-6)
            if s.hat and d[1] > 0.5: continue
            r = base + lift * math.sin(math.pi * min(u * 0.95, 1)) + flick * u ** 3
            if s.hat: r = min(r, 1.0 + 0.09 * np.clip((0.5 - d[1]) / 0.5, 0, 1) + (0.0 if d[1] > 0.3 else 0.02))
            pts.append(s.C + d * s.R * r)
        if low is not None: pts += [V(q) for q in low]
        if len(pts) >= 3: s.clump(pts, w * s.R, t * s.R * 3.7, **kw)

    def cap(s, k=1.0, hairline=0.52, wide=0.94, ear=-0.1, nape=-0.6, top=9.0):
        def deform(Vb):
            Vb = Vb.copy(); az = np.abs(np.arctan2(Vb[:, 0], -Vb[:, 1])); el = Vb[:, 2]
            Vb[(el > top) | ((az < wide) & (el < hairline - 0.14 * (az / wide) ** 2)) | (el < ear + (nape - ear) * np.clip((az - wide) / (math.pi - wide), 0, 1))] *= 0.72; return Vb
        s.pp.add("cap", E(s.C, (s.R * k, s.R * k * 0.97, s.R * k * s.deep), deform=deform, sub=5), P * 0.45 + SHADE * 0.55, "head", fuse=False)

    def fringe(s, spec, w=0.2, **kw):
        """The hair over the brow: each lock of the spec a broad one and two finer ones that part from it, no two of a length, all swept a little to one side, so its edge is hair's and not a row of teeth."""
        for i, (az, el, *more) in enumerate(spec):
            wide = more[0] if more else w; g = lambda k: ((i * 37 + k * 53) % 17) / 16 - 0.5; side = 0.075 * math.cos(az * 0.8)
            top = 0.98 if not s.hat else 0.52
            s.over((az + side * 1.5 + 0.06 * g(1), el - 0.03 + 0.10 * g(2)), wide * 1.28, t=0.034, start=(az * 0.42 - side * 0.8, top), base=1.0, lift=0.13, flick=0.05, fat=0.34, run=1.3, **kw)
            for k, (off, less) in enumerate(((0.75, 0.06),)):
                s.over((az + off * wide * 1.15 + side * 2.2 + 0.06 * g(3 + k), el - less + 0.16 * g(5 + k)), wide * (0.55 + 0.12 * g(7 + k)), t=0.026, start=(az * 0.42 + off * wide * 0.4, top), base=1.015, lift=0.14, flick=0.07, fat=0.32, run=1.25, shade=0.14, **kw)

    def mass(s, spec, w=0.27, shade=0.0, **kw):
        for az, el, *more in spec:
            for sd in ((1, -1) if 0.05 < az < 3.1 else (1,)): s.over((az * sd, el), more[0] if more else w, shade=shade, **kw)


SHORT = [(-1.16, -0.3, 0.17), (1.1, -0.3, 0.17), (-0.86, -0.02, 0.2), (-0.46, 0.14, 0.22), (-0.04, 0.03, 0.23), (0.4, 0.18, 0.2), (0.76, 0.0, 0.2)]


def crown(s):
    """What covers the crown: broad clumps close to the head all round the whorl, and a small tuft at it."""
    s.mass([(0.35, 0.86, 0.44), (0.95, 0.62, 0.42), (1.6, 0.34, 0.36), (2.25, 0.2, 0.36), (2.85, 0.14, 0.34)], base=1.05, lift=0.025, flick=0.05, root=0.8)
    for az, el, L in ((2.9, 1.0, 0.2), (-2.3, 1.05, 0.17)): d, e = s.dir(az, el), s.dir(az, el - 0.7); s.clump([s.C + s.whorl * s.R * 1.02, s.C + d * s.R * 1.14, s.C + (d * 0.5 + e * 0.5) * s.R * (1.12 + L)], 0.13 * s.R, 0.07 * s.R, root=0.7)


def short(s, under=True):
    """The body of most cuts: layers down the sides and the back to the nape, a fringe over the brow."""
    s.cap()
    if under: s.mass([(1.2, -0.34, 0.2), (1.62, -0.46), (2.05, -0.56), (2.5, -0.62), (2.95, -0.64)], shade=0.5, flick=0.05, lift=0.03)
    s.mass([(1.02, -0.12, 0.2), (1.42, -0.26), (1.85, -0.36, 0.3), (2.3, -0.42, 0.3), (2.72, -0.46, 0.3), (3.14, -0.44, 0.3)], flick=0.1, lift=0.06)
    if not s.hat: crown(s)


def fall(s, spec, bottom, shade=0.0, out=0.0, w=0.27, wave=0.05):
    """Long locks: over the head, then down the back to `bottom` (heads under the head's middle)."""
    for az, el, len_, *more in spec:
        for sd in ((1, -1) if 0.05 < az < 3.1 else (1,)):
            a = az * sd; d = s.dir(a, el); p0 = s.C + d * s.R * 1.07; flat = V((d[0], 0, d[2])); flat /= np.linalg.norm(flat); end = bottom * len_ * s.long
            low = [p0 + V((0, -s.R * end * k, 0)) + flat * s.R * (0.03 + out * k + wave * math.sin(k * 5 + az * 2)) * (1 if k < 0.95 else 0.7) for k in (0.33, 0.66, 1.0)]
            s.over((a, el), more[0] if more else w, low=low, shade=shade, fat=0.62, flick=0.03, swing=lambda v: (s.H[1] - v[1]) / (s.R * 1.0))


def make(cut, pp, H, R, hatted, neck, ink, deep=1.0, long=1.0):
    s = Hair(pp, H, R, hatted, neck, deep, long); d = s.dir
    if cut == "Bald":
        # What is left round a bald crown: a band of short clumps from over the ears round the back
        s.cap(1.0, hairline=1.2, wide=1.3, ear=-0.16, nape=-0.55, top=0.26)
        for shade, el, off, n in ((0.45, -0.5, 0.0, 6), (0.0, -0.32, 0.12, 6)):
            for i in range(n):
                az = 1.36 + off + (math.pi - 1.3 - off) * i / n; e = -0.12 + (el + 0.12) * min((az - 1.3) / 0.7, 1)
                for sd in (1, -1): s.over((az * sd, e), 0.24, start=((az - 0.05) * sd, 0.36), base=1.0, lift=0.07, flick=0.03, shade=shade, root=0.4)
        return False
    if cut == "Short":
        short(s); s.fringe(SHORT)
    elif cut == "Long":
        s.cap(); fall(s, [(1.55, -0.1, 0.92, 0.24), (1.95, -0.1, 1.0), (2.4, -0.1, 1.05), (2.9, -0.1, 1.1)], 1.75, shade=0.5)
        fall(s, [(1.32, 0.0, 0.62, 0.2), (1.75, 0.05, 0.86, 0.28), (2.2, 0.05, 0.95, 0.3), (2.65, 0.05, 1.0, 0.3), (3.14, 0.05, 1.02, 0.3)], 1.7, out=0.05)
        s.mass([(1.12, -0.52, 0.15)], flick=0.02, lift=0.04)
        if not hatted: crown(s)
        s.fringe([(-1.08, -0.3, 0.17), (1.08, -0.3, 0.17), (-0.86, -0.04, 0.19), (-0.55, 0.14, 0.2), (-0.2, 0.18, 0.2), (0.14, 0.14, 0.2), (0.48, 0.18, 0.2), (0.84, -0.04, 0.19)])
    elif cut == "Spiky":
        s.cap()
        s.mass([(1.2, -0.3, 0.2), (1.62, -0.42), (2.05, -0.5), (2.5, -0.56), (2.95, -0.56)], shade=0.5, flick=0.12, lift=0.03)
        for az, el, L, w in ((0.0, 1.05, 0.5, 0.3), (0.75, 0.86, 0.5, 0.28), (1.5, 0.7, 0.5, 0.3), (2.3, 0.66, 0.52, 0.3), (3.14, 0.7, 0.55, 0.3), (1.15, 0.32, 0.4, 0.26), (1.8, 0.2, 0.46, 0.28), (2.45, 0.12, 0.46, 0.28), (3.14, 0.1, 0.46, 0.28), (1.45, -0.12, 0.3, 0.22), (2.1, -0.24, 0.34, 0.24), (2.75, -0.3, 0.34, 0.24)):
            if hatted and el > 0.3: continue
            for sd in ((1, -1) if 0.05 < az < 3.1 else (1,)):
                a = az * sd; b = d(a, el); lean = d(a, el - 0.5); s.clump([s.C + d(a, el + 0.42) * R * 0.92, s.C + b * R * 1.08, s.C + (b * 0.75 + lean * 0.25) * R * (1.1 + L * 0.55), s.C + (b * 0.6 + lean * 0.4) * R * (1.08 + L)], w * R, 0.13 * R, fat=0.4, root=0.8)
        s.fringe([(-1.1, -0.2, 0.18), (1.1, -0.2, 0.18), (-0.85, 0.02, 0.2), (-0.45, 0.2, 0.22), (-0.05, 0.06, 0.22), (0.38, 0.24, 0.22), (0.8, 0.06, 0.2)])
    elif cut in ("Swept", "Bun"):
        # Combed back off a high brow: the clumps start at the hairline and run back over the head
        s.cap(1.02, hairline=0.6, wide=0.78)
        rows = ((0.0, 0.74, 3.14, 0.62), (0.34, 0.72, 2.75, 0.55), (0.7, 0.6, 2.35, 0.36), (1.02, 0.36, 2.1, 0.08), (1.22, 0.08, 1.95, -0.26), (1.3, -0.2, 1.8, -0.52))
        # Broad locks that lie over one another like a combed head's, no two alike, with a few fine ones let loose on them
        for k, (at, w, up, sh) in enumerate(((5.0, 0.24, 0.0, 0.3), (4.2, 0.27, 0.01, 0.0), (3.3, 0.27, 0.05, 0.14), (2.5, 0.28, 0.03, 0.0), (1.65, 0.27, 0.07, 0.12), (0.8, 0.28, 0.05, 0.0), (0.0, 0.2, 0.09, 0.0),
                                             (3.8, 0.075, 0.075, 0.0), (2.1, 0.08, 0.11, 0.0), (1.2, 0.07, 0.13, 0.12))):
            i = min(int(at), len(rows) - 2); q = at - i; az, el0, ea, ee = (np.array(rows[i]) * (1 - q) + np.array(rows[i + 1]) * q)
            for sd in ((1, -1) if az > 0.02 else (1,)):
                if hatted and el0 > 0.5: continue
                g = (0.5 if k % 2 else -0.4) * sd
                s.over((ea * sd + 0.05 * g, ee + 0.06 * g), w * (1 + 0.12 * g), t=0.036 if w > 0.1 else 0.02, start=(az * sd, el0 - 0.03 + 0.03 * g), lift=(0.15 if az < 0.8 else 0.07) + up, base=1.03, flick=0.05, root=0.62, fat=0.3, run=1.3, shade=sh)
        s.mass([(1.7, -0.36), (2.2, -0.5), (2.7, -0.58), (3.14, -0.56)], shade=0.45, start=None, flick=0.04, lift=0.03)
        if cut == "Bun":
            back = unit(0, -0.12, -1) if hatted else unit(0, 0.56, -0.83); K = H + back * R * 1.22; side = V((1, 0, 0)); uu = np.cross(back, side)
            pp.add("knot", E(K, (R * 0.34,) * 3), P * 0.5 + SHADE * 0.5, "head", fuse=False)
            for i in range(7):                                   # the bun wound round of clumps
                a = i * 2 * math.pi / 7; q = [K + (side * math.cos(a + x) + uu * math.sin(a + x)) * R * (0.36 - 0.14 * j / 3) + back * R * (0.0 + 0.13 * j) for j, x in enumerate((0, 0.8, 1.6, 2.4))]
                s.clump(q, 0.15 * R, 0.07 * R, up=back, root=0.7)
            pp.add("tie", torus(H + back * R * 1.02, R * 0.27, 0.02, pitch=math.atan2(back[2], back[1]), seg=20, ring=8), W, "head", fuse=False)
    elif cut == "Bowl":
        # One round fringe all about, its ends even
        s.cap(1.03, hairline=0.3, wide=1.4)
        for i in range(22):
            az = -math.pi + (i + 0.5) * 2 * math.pi / 22; el = 0.14 if abs(az) < 1.0 else 0.14 - 0.5 * min((abs(az) - 1.0) / 1.3, 1)
            s.over((az, el), 0.2, base=1.05, lift=0.07, flick=-0.02, fat=0.82, root=0.3)
    elif cut in ("Braids", "Bunches", "Ponytail"):
        if cut == "Ponytail" and not hatted:
            s.whorl = unit(0, 0.45, -0.9); s.cap(1.02)
            for az, el0 in ((0.25, 0.86), (0.7, 0.72), (1.05, 0.42), (1.3, 0.05), (1.6, -0.3), (2.1, -0.52), (2.6, -0.6), (3.14, -0.62)):
                for sd in ((1, -1) if az < 3.1 else (1,)):
                    b = s.dir(az * sd, el0); s.over((math.pi - 0.12 * sd, 0.42), 0.27, start=(az * sd, el0), base=1.02, lift=0.06, flick=0.02, root=0.75, fat=0.3)
        else: short(s)
        s.fringe([(-1.1, -0.34, 0.15), (1.1, -0.34, 0.15), (-0.86, -0.04, 0.19), (-0.55, 0.14, 0.2), (-0.2, 0.2, 0.2), (0.14, 0.14, 0.2), (0.48, 0.2, 0.2), (0.84, -0.04, 0.19)])
        if cut == "Braids": return True
        if cut == "Bunches":
            for sd in (1, -1):
                M = V((sd, 1, 1)); tie = H + V((R * 0.95, R * 0.3, -R * 0.15)) * M - H * V((0, 1, 1)) * 0; tie = H + V((R * 0.95 * sd, R * 0.3, -R * 0.15))
                for i, (dx, dz, L, sh) in enumerate(((0.34, -0.02, 1.0, 0), (0.24, 0.18, 0.86, 0), (0.2, -0.22, 0.9, 0.3), (0.44, 0.06, 0.8, 0), (0.12, 0.02, 0.8, 0.6))):
                    s.clump([tie, tie + V((R * (dx + 0.1) * sd, R * 0.16, R * dz)), tie + V((R * (dx + 0.22) * sd, -R * 0.35 * L, R * dz * 1.3)), tie + V((R * (dx + 0.1) * sd, -R * 0.95 * L, R * dz * 1.1))], 0.2 * R, 0.1 * R, shade=sh, bone="hair", root=0.5, fat=0.45, up=V((sd, 0.2, dz * 3)))
                pp.add(f"tie{sd}", torus(tie + V((R * 0.05 * sd, R * 0.03, 0)), R * 0.13, 0.022, roll=-sd * 1.25, seg=18, ring=8), W, "hair", fuse=False)
        if cut == "Ponytail":
            back = unit(0, 0.05, -1) if hatted else unit(0, 0.45, -0.9); tie = H + back * R * 1.1
            for i, (dx, L, z, sh) in enumerate(((0.0, 1.0, 0.0, 0), (0.24, 0.9, 0.05, 0), (-0.24, 0.9, 0.05, 0), (0.14, 1.06, 0.16, 0.5), (-0.14, 1.02, 0.16, 0.5))):
                s.clump([tie, tie + V((dx * R * 0.6, R * 0.06, -R * (0.34 - z))), tie + V((dx * R * 1.1, -R * 0.75 * L * s.long, -R * (0.46 - z))), tie + V((dx * R * 0.7, -R * 1.85 * L * s.long, -R * (0.16 - z)))], 0.24 * R, 0.12 * R, shade=sh, bone="hair", root=0.45, fat=0.42, up=V((dx * 2, 0.1, -1)))
            pp.add("tie", torus(tie + back * R * 0.05, R * 0.14, 0.024, pitch=math.atan2(back[2], back[1]), seg=18, ring=8), W, "hair", fuse=False)
    elif cut in ("Afro", "Curls"):
        big = cut == "Afro"; s.cap(1.02, hairline=0.42, wide=1.15); G = math.pi * (3 - math.sqrt(5)); n = 150 if big else 110; c = s.C + V((0, R * 0.12, -R * 0.12)) if big else s.C; rr = R * (1.2 if big else 1.04)
        for i in range(n):                                       # many small curls set evenly round the head, each a turned bead
            y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); v = V((math.sin(G * i) * q, y, math.cos(G * i) * q))
            if v[2] > 0.25 and y < (0.42 if not big else 0.36) or y < -0.52 or hatted and y > 0.28: continue
            z = 0.5 * ((i * 7) % 5) / 4; pp.add(f"curl{i}", E(c + v * rr, (R * (0.2 if big else 0.19),) * 2 + (R * 0.17,), sub=2), P * (1 - z * 0.6) + SHADE * z * 0.6, "head", fuse=False)
    return False
