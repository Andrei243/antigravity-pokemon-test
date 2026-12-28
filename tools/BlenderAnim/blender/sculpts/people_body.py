# The grown people's bodies (style guide, "Characters from files", "Bodies"): Blender Studio's two stylised base bodies
# (base/bodies.npz: their points alone, one set of faces for both; docs/art/CREDITS.md), mixed for a build, their arms
# brought down from a T to our A-pose, fitted joint by joint to the engine's frame, and their faces calmed toward ours:
# the sockets filled for painted eyes, the nose and the lips lower. Everything here is in the game's axes.
import math, os
import bmesh, bpy
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Where the two bodies' own joints are: male, female (x across, y up; the heights of the levels)
MARKS = {k: (np.array(m, float), np.array(w, float)) for k, (m, w) in dict(
    shoulder=((0.205, 1.365), (0.145, 1.245)), elbow=((0.46, 1.345), (0.35, 1.232)), wrist=((0.665, 1.330), (0.505, 1.219)), tip=((0.894,), (0.699,)),
    hip=((0.090, 0.895), (0.085, 0.830)), knee=((0.083, 0.480), (0.078, 0.450)), ankle=((0.083, 0.085), (0.072, 0.080)),
    levels=((1.065, 1.225, 1.365, 1.425, 1.466, 1.628, 1.795), (1.040, 1.145, 1.245, 1.300, 1.335, 1.462, 1.617)),      # waist, chest, shoulder, neck's foot, chin, eyes, crown
    nose=((1.578,), (1.413,)), mouth=((1.540,), (1.382,)), eye=((0.047,), (0.050,)), armpit=((1.24,), (1.165,))).items()}


def ease(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Body:
    def __init__(s, f, R, H, EYE_Y, CROWN, man):
        """f: the engine's frame; R, H, EYE_Y, CROWN: the head as the kit has it; man: how much of the mix is the man's body (0 to 1) and of the face."""
        d = np.load(os.path.join(HERE, "base", "bodies.npz"))
        body, face = man
        s.quads = d["quads"]; s.manly = face
        M, W = (np.stack([d[k][:, 0], d[k][:, 2], -d[k][:, 1]], 1).astype(float) for k in ("male", "female"))
        s.edges()
        mark = lambda k, t: MARKS[k][0] * t + MARKS[k][1] * (1 - t)
        # Each mix is fitted by its own marks, and the two are joined in the neck
        s.V = s.fit(M * body + W * (1 - body), lambda k: mark(k, body), f)
        head, along = s.head(M * face + W * (1 - face), lambda k: mark(k, face), f, R, H, EYE_Y, CROWN)
        k = ease(0.15, 0.85, along)[:, None]
        s.V = s.V * (1 - k) + head * k
        s.N = s.normals(s.V)

    # ---- the mesh
    def edges(s):
        q = s.quads
        e = np.vstack([q[:, (i, (i + 1) % 4)] for i in range(4)])
        e = np.unique(np.sort(e[e[:, 0] != e[:, 1]], 1), axis=0)
        s.a = np.concatenate([e[:, 0], e[:, 1]]); s.b = np.concatenate([e[:, 1], e[:, 0]])

    def mean(s, P):
        n = len(P); c = np.maximum(np.bincount(s.a, minlength=n), 1)
        return np.stack([np.bincount(s.a, P[s.b, i], minlength=n) / c for i in range(P.shape[1])], 1)

    def calm(s, P, rounds):
        """Smoothed with no shrinking (Taubin): what is left is the form without its features."""
        for _ in range(rounds):
            P = P + 0.52 * (s.mean(P) - P); P = P - 0.54 * (s.mean(P) - P)
        return P

    def normals(s, P):
        q = s.quads; n = np.cross(P[q[:, 2]] - P[q[:, 0]], P[q[:, 3]] - P[q[:, 1]]); N = np.zeros_like(P)
        for i in range(4): np.add.at(N, q[:, i], n)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        return N if ((P - P.mean(0)) * N).sum() > 0 else -N

    # ---- fitting
    def fit(s, P, mark, f):
        x, y, z = P.T; side = np.where(x < 0, -1.0, 1.0); ax = np.abs(x)
        sh, el, wr, tip, hip, kn, an, lv = (mark(k) for k in ("shoulder", "elbow", "wrist", "tip", "hip", "knee", "ankle", "levels"))
        SH, EL, WR, LT, KN, AN = (np.array(f[k], float) for k in ("Shoulder", "Elbow", "Wrist", "LegTop", "Knee", "Ankle"))
        size = f["Size"] * f["Girth"]
        s.arm = ease(sh[0] - 0.045, sh[0] + 0.05, ax) * np.maximum(ease(mark("armpit")[0] - 0.03, mark("armpit")[0] + 0.03, y), ease(sh[0] + 0.06, sh[0] + 0.10, ax))
        s.leg = 1 - ease(hip[1] - 0.20, hip[1] + 0.05, y)
        # The trunk, level by level: its widths and depths are the frame's, its form the body's
        core = s.arm < 0.02
        def half(h, col, sign=0):
            near = core & (np.abs(y - h) < 0.014); v = P[near, col]
            return np.abs(v).max() if not sign else (v.max() - v.min()) / 2
        rows = [(hip[1], f["HipY"], f["PelvisW"], f["PelvisD"]), (lv[0], f["WaistY"], f["WaistW"], f["WaistD"]), (lv[1], f["ChestMidY"], f["ChestW"], f["ChestD"])]
        sx = [w / half(h, 0) for h, _, w, _ in rows]; sz = [dd / half(h, 2, 1) for h, _, _, dd in rows]
        mid = [(P[core & (np.abs(y - h) < 0.014), 2].max() + P[core & (np.abs(y - h) < 0.014), 2].min()) / 2 for h, *_ in rows]
        hs = [0, an[1], kn[1]] + [r[0] for r in rows] + [lv[2], lv[3], lv[4], lv[6]]
        ht = [0, AN[1], KN[1]] + [r[1] for r in rows] + [f["ShoulderY"], f["NeckFootY"], f["Chin"], f["Crown"]]
        Y = np.interp(y, hs, ht)
        at = [rows[0][0], rows[1][0], rows[2][0], lv[2], lv[3]]
        kx = np.interp(y, at, sx + [SH[0] / sh[0], SH[0] / sh[0]]); kz = np.interp(y, at, sz + [sz[2] * 0.96, sz[2] * 0.9]); cz = np.interp(y, at[:3], mid)
        lean = -0.022 * f["Size"] * ease(lv[1], lv[3], y)                              # the neck's foot a little behind the chest
        T = np.stack([x * kx, Y, (z - cz) * kz + lean], 1)
        # The legs, about their own axis
        g = 0.90 * size
        def slices(h, m):
            near = m & (np.abs(y - h) < 0.015) & (ax < 0.22); return (P[near, 2].max() + P[near, 2].min()) / 2
        lz = [slices(h, s.leg > 0.5) if h > 0.12 else 0.0 for h in (0.13, kn[1], hip[1] - 0.12)]
        cx = np.interp(y, [an[1], kn[1], hip[1]], [an[0], kn[0], hip[0]]); tx = np.interp(y, [an[1], kn[1], hip[1]], [AN[0], KN[0], LT[0]])
        c = np.interp(y, [0.13, kn[1], hip[1] - 0.12], lz); tz = np.interp(y, [an[1], kn[1], hip[1]], [AN[2], KN[2], LT[2]])
        foot = 1 - ease(an[1] - 0.02, an[1] + 0.05, y); long = f["FootLength"] / (P[y < 0.05, 2].max() - P[y < 0.05, 2].min())
        kk = g * (1 - foot) + min(long, 1.05 * size) * foot
        L = np.stack([side * (tx + (ax - cx) * kk), Y, tz + (z - c * (1 - foot)) * (g * (1 - foot) + long * foot)], 1)
        P2 = T * (1 - s.leg[:, None]) + L * s.leg[:, None]
        # The arms, down from the T: along the frame's own bones, up in the T outward here, so a palm that looked down looks in
        far = tip[0] - wr[0]; hand = f["HandLength"] * 1.02
        ts = np.array([sh[0] - 0.08, sh[0], el[0], wr[0], tip[0]]); u1 = (EL - SH) / np.linalg.norm(EL - SH); u2 = (WR - EL) / np.linalg.norm(WR - EL)
        low = np.array([0, 0.013 * size, 0]); pts = np.stack([SH - low * 0.6 - np.array([0.08 * SH[0] / sh[0], 0, 0]), SH - low, EL, WR, WR + u2 * hand])
        C = np.stack([np.interp(ax, ts, pts[:, i]) for i in range(3)], 1)
        bend = ease(el[0] - 0.05, el[0] + 0.05, ax)[:, None]; u = u1 * (1 - bend) + u2 * bend; drop = ease(sh[0] - 0.05, sh[0] + 0.09, ax)[:, None]; u = np.array([1.0, 0, 0]) * (1 - drop) + u * drop; u /= np.linalg.norm(u, axis=1, keepdims=True)
        out = np.stack([-u[:, 1], u[:, 0], np.zeros(len(u))], 1); out /= np.linalg.norm(out, axis=1, keepdims=True); fwd = np.cross(u, out); fwd *= np.sign(fwd[:, 2:3])
        def centre(X, col):
            near = (np.abs(ax - X) < 0.014) & (s.arm > 0.5); return (P[near, col].max() + P[near, col].min()) / 2, (P[near, col].max() - P[near, col].min()) / 2
        xs = [sh[0] + 0.07, el[0] - 0.05, el[0] + 0.05, wr[0] - 0.02]; cen = [(centre(X, 1), centre(X, 2)) for X in xs]
        a_y = np.interp(ax, xs, [q[0][0] for q in cen]); a_z = np.interp(ax, xs, [q[1][0] for q in cen])
        real = [(q[0][1] + q[1][1]) / 2 for q in cen]; want = [0.044, 0.036, 0.0345, 0.0245]
        gi = np.interp(ax, xs + [wr[0] + 0.03], [w * size / r for w, r in zip(want, real)] + [hand / far * 0.98])
        # A hand at rest: the fingers curl in toward the thigh joint by joint, the little one more than the first, and lie closer
        # together (the base's stand straight and spread, a hand held out stiff at every step)
        hz = (z - a_z) * gi; hy = (y - a_y) * gi
        t = np.clip((ax - wr[0]) / far, 0, 1.05); broad = np.abs(hz[(t > 0.35) & (t < 0.5) & (s.arm > 0.5)]).max()
        each = np.clip(1.0 - 0.38 * hz / broad, 0.6, 1.4); grid = np.linspace(0, 1.05, 85)
        turn = lambda q: np.radians(6) * ease(0.0, 0.4, q) + np.radians(66) * ease(0.44, 1.0, q)
        step = grid[1] - grid[0]; run = lambda fn: np.concatenate([[0], np.cumsum(fn(turn(grid[:-1] + step / 2))) * step])
        fingers = ease(0.42, 0.62, t); hz = hz * (1 - 0.10 * fingers)
        along = np.interp(t, grid, run(np.cos)); inward = np.interp(t, grid, run(np.sin)); th = turn(t)
        bent = 1 + (each - 1) * fingers; th = th * bent; inward = inward * bent; along = along - 0.10 * (bent - 1) * fingers
        Cb = WR + u2 * (along * hand)[:, None] - out * (inward * hand)[:, None]
        outb = out * np.cos(th)[:, None] + u2 * np.sin(th)[:, None]
        past = (t > 0)[:, None]; C = np.where(past, Cb, C); outw = np.where(past, outb, out)
        A = C + outw * hy[:, None] + fwd * hz[:, None]
        A[:, 0] *= side
        s.along_arm = ax; s.am = (sh, el, wr, tip); s.y0 = y; s.hm = (hip, kn, an, lv)
        a = s.arm[:, None]
        P2 = P2 * (1 - a) + A * a
        # The shoulder's round, where the arm came down: eased over, or the two ways a point was sent leave a corner on it
        near = (np.exp(-((ax - sh[0]) / 0.06) ** 2) * (y > mark("armpit")[0] - 0.02))[:, None]
        hips = (np.exp(-((y - hip[1] - 0.03) / 0.08) ** 2) * (s.arm < 0.02) * 0.9)[:, None]
        for _ in range(6): P2 = P2 * (1 - near) + s.mean(P2) * near
        for _ in range(10): P2 = P2 * (1 - hips) + (P2 * 0.5 + s.mean(P2) * 0.5) * hips * 1.0
        return P2

    def head(s, P, mark, f, R, H, EYE_Y, CROWN):
        lv = mark("levels"); nose, mouth, ex = mark("nose")[0], mark("mouth")[0], mark("eye")[0]
        chin, eye, crown, foot = lv[4], lv[5], lv[6], lv[3]
        x, y, z = P.T; up = y > foot - 0.05
        front = P[up & (np.abs(y - (eye + 0.03)) < 0.01), 2].max(); back = P[up, 2].min()
        bump = lambda X, Yy, rx, ry: np.exp(-((np.abs(x) - X) / rx) ** 2 - ((y - Yy) / ry) ** 2) * (z > front - 0.09)
        ears = ease(0.092, 0.104, np.abs(x)) * (np.abs(y - (eye - 0.012)) < 0.05) * (z < front - 0.06)
        s.ears = ears
        # The sockets filled first, over and over, then the features lowered over the calm face
        Q = P.copy(); S = s.calm(Q, 26); keep = 0.75 * (1 - ears) + ears
        Q = S + (Q - S) * keep[:, None]
        relief = s.face(P, mark, front)
        # The ears close to the skull and a sixth smaller
        for sd in (1, -1):
            w = ears * (x * sd > 0); c = np.array([sd * 0.100, eye - 0.012, P[(ears > 0.5) & (x * sd > 0), 2].mean()])
            Q = Q * (1 - w[:, None]) + (c + np.array([0, 0.013, 0]) + (Q - c) * np.array([0.58 - 0.14 * s.manly, 0.84, 0.80])) * w[:, None]
        x, y, z = Q.T
        wide = np.abs(P[(np.abs(y - (eye + 0.05)) < 0.012) & (ears < 0.1), 0]).max()
        hx = 0.70 * R / wide; Y = np.interp(y, [foot, chin, eye, crown], [f["NeckFootY"], f["Chin"], EYE_Y, CROWN])
        zf, zb = H[2] + 0.80 * R, H[2] - 1.0 * R; hz = (zf - zb) / (front - back)
        neck = ease(foot, chin + 0.012, y - 0.55 * np.clip(front - 0.03 - z, 0, 0.12) * 0.0)
        kx = 0.87 * f["Size"] * f["Girth"] * (1 - neck) + hx * neck
        Zh = zb + (z - back) * hz
        # The face's own relief stands before the head's: what the head has behind it (lids, a mouth's hollow) is drawn in
        gx, gy, gz, inner = relief
        i = np.clip((x - gx[0]) / (gx[1] - gx[0]), 0, len(gx) - 1.001); j = np.clip((y - gy[0]) / (gy[1] - gy[0]), 0, len(gy) - 1.001)
        i0, j0 = i.astype(int), j.astype(int); under = gz[j0, i0]; hid = inner[j0, i0] & (x > gx[0]) & (x < gx[-1]) & (y > gy[0]) & (y < gy[-1]) & (z > under - 0.05)
        Zh = np.where(hid, np.minimum(Zh, zb + (under - 0.007 * s.hold[j0, i0] - back) * hz), Zh)
        X, Yg = np.meshgrid(gx, gy); s.relief = np.stack([X * hx, np.interp(Yg, [foot, chin, eye, crown], [f["NeckFootY"], f["Chin"], EYE_Y, CROWN]), zb + (gz - back) * hz], -1); s.inner = inner
        return np.stack([x * kx, Y, Zh], 1), np.where(up, (y - (foot - 0.012)) / (chin + 0.02 - foot + 0.012), 0.0)

    def face(s, P, mark, front):
        """The face as a relief: how far forward the skin is over a grid, the sockets and the mouth filled, a small nose, soft lips."""
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
        lv = mark("levels"); chin, eye, crown = lv[4], lv[5], lv[6]; nose, mouth, ex = mark("nose")[0], mark("mouth")[0], mark("eye")[0]
        gx = np.linspace(-0.084, 0.084, 113); gy = np.arange(chin + 0.011, eye + 0.085, 0.0015); X, Y = np.meshgrid(gx, gy)
        tree = BVHTree.FromPolygons(P.tolist(), [list(dict.fromkeys(q)) for q in s.quads.tolist()])
        Z = np.array([[(lambda h: h[0].z if h[0] is not None else np.nan)(tree.ray_cast(Vector((x, y, front + 0.2)), Vector((0, 0, -1)))) for x in gx] for y in gy])
        seen = np.isfinite(Z) & (Z > front - 0.085); Z = np.where(seen, Z, front - 0.085)
        def fill(Z, m, n=1500):
            Z = Z.copy()
            for _ in range(n):
                q = np.pad(Z, 1, mode="edge"); Z = np.where(m, (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4, Z)
            return Z
        egg = lambda cx, cy, rx, ry: ((np.abs(X) - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 < 1
        Z = fill(Z, egg(ex, eye - 0.001, 0.041, 0.030))                                             # the sockets
        plain = fill(Z, egg(0, nose + 0.006, 0.030, 0.034) | egg(0, mouth, 0.047, 0.023))            # a face with neither nose nor mouth
        bump = Z - plain
        # The plain face calmed until it is one clear form (the folds of a sculpted cheek are bruises in a toon light), let
        # go toward its rim, where it must meet the head
        q = plain.copy(); rim = np.minimum(np.minimum(1 - np.abs(X) / 0.084, (Y - gy[0]) / 0.05), (gy[-1] - Y) / 0.05); soft = np.clip(rim * 5.0, 0, 1) * 0.92
        for _ in range(260): w = np.pad(q, 1, mode="edge"); q = q + (np.where(seen, (w[:-2, 1:-1] + w[2:, 1:-1] + w[1:-1, :-2] + w[1:-1, 2:]) / 4, q) - q) * soft
        plain = q
        plain = plain + 0.0065 * np.exp(-(((np.abs(X) - ex) / 0.030) ** 2) - ((Y - eye) / 0.021) ** 2)      # the round of an eye behind its lids
        slim = np.stack([np.interp(gx / 0.74, gx, row) for row in bump])
        n = np.clip((Y - (nose + mouth) / 2) / 0.006, 0, 1)
        lips = fill(bump, np.abs(Y - mouth) < 0.0035, 300)                                           # the line between the lips is painted
        Z = plain + slim * 0.62 * n + lips * 0.34 * (1 - n)
        for _ in range(5): q = np.pad(Z, 1, mode="edge"); Z = Z * 0.5 + (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 8
        inner = seen.copy()
        for _ in range(3): q = np.pad(inner, 1, constant_values=False); inner = q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:] & q[1:-1, 1:-1]
        s.hold = np.clip(np.minimum(np.minimum((1 - np.abs(X) / 0.084) * 0.084 / 0.020, (Y - gy[0]) / 0.014), (gy[-1] - Y) / 0.02), 0, 1)      # how surely the relief is the face, none at its rim
        # Where the head turns away the relief ends: a grid seen edge-on is a comb
        steep = np.abs(np.gradient(Z, axis=1)) / (gx[1] - gx[0]) > 2.6
        inner &= ~steep | (np.abs(X) < 0.05)
        s.hold = np.minimum(s.hold, np.clip((2.4 - np.abs(np.gradient(Z, axis=1)) / (gx[1] - gx[0])) / 1.0 + (np.abs(X) < 0.045), 0, 1))
        return gx, gy, Z, inner

    def mask(s, deep=0.03):
        """The face's relief as a closed solid in Blender's axes, its rim a hair under the head's skin."""
        h, w = s.inner.shape; G = s.relief.copy(); idx = -np.ones((h, w), int); idx[s.inner] = np.arange(s.inner.sum())
        P = G[s.inner]; P[:, 2] -= 0.0022 * (1 - s.hold[s.inner]); n = len(P); back = P.copy(); back[:, 2] -= deep; back[:, 0] *= 0.94
        V = np.vstack([P, back]); a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]; ok = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0)
        top = np.stack([a[ok], b[ok], c[ok], d[ok]], 1); F = top.tolist() + (top[:, ::-1] + n).tolist(); count = {}
        for q in top.tolist():
            for u, v in zip(q, q[1:] + q[:1]): count[(u, v)] = 1
        F += [[v, u, u + n, v + n] for (u, v) in count if (v, u) not in count]
        used = np.unique(np.concatenate([np.array(q) for q in F])); at = -np.ones(2 * n, int); at[used] = np.arange(len(used))
        return np.stack([V[used, 0], -V[used, 2], V[used, 1]], 1), [[int(at[i]) for i in q] for q in F]

    def whole_head(s, mask, R, EYE_Y, CHIN, NOSE_Y, MY, slim, voxel=0.0042):
        """The head and the face's relief made one skin, calmed everywhere but at the nose, the lips and the ears, the jaw drawn in by `slim`; Blender's axes."""
        me = bpy.data.meshes.new("head"); V1, F1 = s.solid(mask); V2, F2 = s.mask(); n = len(V1)
        me.from_pydata(np.vstack([V1, V2]).tolist(), [], F1 + [[i + n for i in f] for f in F2]); ob = bpy.data.objects.new("head", me); bpy.context.scene.collection.objects.link(ob)
        r = ob.modifiers.new("one", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel
        dg = bpy.context.evaluated_depsgraph_get(); got = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob)
        P = np.array([v.co for v in got.vertices], float); F = [list(p.vertices) for p in got.polygons]; bpy.data.meshes.remove(got)
        e = np.array([(q[i], q[(i + 1) % len(q)]) for q in F for i in range(len(q))]); a = np.concatenate([e[:, 0], e[:, 1]]); b = np.concatenate([e[:, 1], e[:, 0]]); c = np.maximum(np.bincount(a, minlength=len(P)), 1)
        mean = lambda Q: np.stack([np.bincount(a, Q[b, i], minlength=len(Q)) / c for i in range(3)], 1)
        x, y, z = P[:, 0], P[:, 2], -P[:, 1]; front = z > np.interp(0.5, [0, 1], [z.min(), z.max()])
        egg = lambda cx, cy, rx, ry: np.exp(-(((np.abs(x) - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** 1.5) * front
        far = np.abs(x) > 0.63 * R
        ear = ease(0.60 * R, 0.65 * R, np.abs(x)) * (np.abs(y - (EYE_Y - 0.04 * R)) < 0.42 * R) * (z < z.max() - 0.55 * R)
        keep = np.clip(egg(0, NOSE_Y + 0.05 * R, 0.17 * R, 0.24 * R) + 0.75 * egg(0, MY, 0.24 * R, 0.10 * R) + 0.80 * ear, 0, 1)
        w = ((1 - keep) ** 1.5)[:, None]
        for _ in range(150):
            P = P + 0.55 * w * (mean(P) - P); P = P - 0.555 * w * (mean(P) - P)
        # The cheeks and the jaw once more, for good: one round from the eye to the chin, their fulness given back after
        ck = w * (ease(-0.3 * R, 0.1 * R, z - (z.min() + R)) * (1 - ease(EYE_Y + 0.1 * R, EYE_Y + 0.5 * R, y)))[:, None]; was = P.copy()
        for _ in range(90): P = P + 0.5 * ck * (mean(P) - P)
        lost = was - P
        for _ in range(120): lost = lost + 0.5 * (mean(lost) - lost)
        P = P + lost * np.minimum(ck * 2, 1)
        x, y, z = P[:, 0], P[:, 2], -P[:, 1]
        t = np.clip((EYE_Y - 0.1 * R - y) / (EYE_Y - 0.1 * R - CHIN), 0, 1.1); ahead = ease(-0.35 * R, 0.25 * R, z - (z.min() + R))
        P[:, 0] = x * (1 - slim * t ** 1.4 * ahead)
        return P, F

    # ---- pieces: closed solids for the kit
    def solid(s, mask, grow=0.0):
        """The body where mask holds, closed where it was cut, its skin pushed out by `grow` (a number or one a point); Blender's axes."""
        P = s.V + s.N * (np.asarray(grow)[:, None] if np.ndim(grow) else grow)
        bm = bmesh.new(); idx = {}; q = s.quads[mask[s.quads].all(1)]
        for i in np.unique(q): idx[i] = bm.verts.new((P[i, 0], -P[i, 2], P[i, 1]))
        for row in q:
            r = list(dict.fromkeys(row.tolist()))
            if len(r) > 2: bm.faces.new([idx[i] for i in r])
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.verts.index_update(); V = np.array([v.co for v in bm.verts], float); F = [[v.index for v in fa.verts] for fa in bm.faces]
        bm.free()
        if not len(V): raise ValueError(f"nothing of the body is in this part ({int(mask.sum())} points)")
        return V, F

    def arms(s, a, b, side=1):
        """A mask down an arm: from a to b, 0 the shoulder, 1 the elbow, 2 the wrist, 3 the fingers' ends."""
        sh, el, wr, tip = s.am; X = lambda t: np.interp(t, [-1, 0, 1, 2, 3], [sh[0] - 0.08, sh[0], el[0], wr[0], tip[0] + 0.01])
        return (s.V[:, 0] * side > 0) & (s.arm > 0.35) & (s.along_arm >= X(a)) & (s.along_arm <= X(b))

    def legs(s, a, b, side=1):
        """A mask down a leg: 0 the hip, 1 the knee, 2 the ankle, 3 the ground."""
        hip, kn, an, _ = s.hm; Y = lambda t: np.interp(t, [0, 1, 2, 3], [hip[1], kn[1], an[1], -0.05])
        return (s.V[:, 0] * side > 0.0) & (s.y0 <= Y(a)) & (s.y0 >= Y(b)) & (s.arm < 0.02)

    def trunk(s, lo, hi):
        """A mask of the trunk between two heights of the fitted body, the arms left off."""
        return (s.V[:, 1] >= lo) & (s.V[:, 1] <= hi) & (s.arm < 0.6)
