# Crumbledrake (No. 2842 of our own, grown from Appletun) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/crumbledrake.py -- <the export's Crumbledrake.glb> <out.glb>
#
# From its drawing: Appletun baked through: the green gone from it, a cream drake on four short pillars of legs, its neck risen from the
# ground to carry a big sleepy head with heavy lids, worried brows, a wavering lip and two ears like glazed leaves of pastry; on its
# back the red apple shell, open above as a bowl and cracked, the baked apple glowing amber in the cracks, and heaped over its rim a
# crust of golden crumble in lumps (the new feature); a short plait of pastry for a tail; a scrap of apple skin on each shin.
# Appletun's joints a tenth larger: body, head at the neck's root, tail, four legs. The neck and head go with the head's bone.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, cord, facets, srgb, inside, unit, spline, smoothstep, on_ell, outward, sibling, args
Bird, ramp = sibling("glacirune").Bird, sibling("glacirune").ramp
cutout = sibling("totemsight").cutout
le = sibling("lelenui")
brush, smooth, lit_eyes = le.brush, le.smooth, le.lit_eyes
side = sibling("voltcourser").side
lick = sibling("kirinine").lick

CREAM, BIB, SHADE, CLAW, INK = "#D8CCAC", "#E1DAC5", "#B59C7C", "#DFD5BC", "#3A2A20"
CRUST, CRUSTLT, CRUSTDK, GLAZE, GLAZEDK = "#C98B42", "#DDA658", "#8A5526", "#CE9348", "#99622B"
RED, REDLT, REDDK, AMBER, AMBERLT = "#A5332D", "#B94238", "#6E1E20", "#E08A2E", "#F6B24E"

# ---- the shell: a bowl, wider above, its lower edge cut deepest at the sides ---------------------------------------------------------
SC, SX, SY = np.array([0.0, 0.034]), 0.238, 0.25
TOP = 0.452


def bowl(u, z, l=0.0):
    """The bowl's wall: u metres round from the front toward +X (a turn is 1.5 long), z the height, l out of it."""
    u, z, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float), np.asarray(l, float)); a = u / 1.5 * 2 * math.pi
    f = np.interp(z, [0.1, 0.17, 0.24, 0.32, 0.4, 0.48], [0.5, 0.68, 0.84, 0.94, 0.99, 1.01]); n = np.stack([np.sin(a) / SX, -np.cos(a) / SY], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); d = np.interp(z, [0.15, 0.3, 0.4], [0.62, 0.3, 0.05])
    return np.stack([SC[0] + SX * f * np.sin(a) + n[..., 0] * l * (1 - d * 0.4), SC[1] - SY * f * np.cos(a) + n[..., 1] * l * (1 - d * 0.4), z - l * d], -1)


def low(u):
    """The bowl's lower edge."""
    a = np.asarray(u, float) / 1.5 * 2 * math.pi
    return np.interp(np.abs(np.angle(np.exp(1j * a))), [0, 0.7, 1.2, 1.7, 2.3, math.pi], [0.34, 0.25, 0.185, 0.185, 0.225, 0.235])


def add_shell(b):
    """The baked apple first, glowing, then the skin over it in broken plates with gaps between."""
    n, m = 72, 12; U = np.linspace(0, 1.5, n, endpoint=False); V = []
    for l in (0.004, -0.02):
        for i in range(m):
            t = i / (m - 1); V.append(bowl(U, low(U) + 0.012 + (TOP + 0.012 - low(U) - 0.012) * t, l))
    V = np.vstack(V); at = lambda s, i, j: (s * m + i) * n + j % n
    F = [[at(0, i, j), at(0, i, j + 1), at(0, i + 1, j + 1), at(0, i + 1, j)] for i in range(m - 1) for j in range(n)] + [[at(1, i, j), at(1, i + 1, j), at(1, i + 1, j + 1), at(1, i, j + 1)] for i in range(m - 1) for j in range(n)]
    F += [[at(0, 0, j), at(1, 0, j), at(1, 0, j + 1), at(0, 0, j + 1)] for j in range(n)] + [[at(0, m - 1, j), at(0, m - 1, j + 1), at(1, m - 1, j + 1), at(1, m - 1, j)] for j in range(n)]
    b.add("baked", outward((V, F)), None, "body", tint=ramp(V[:, 2] + 0.012 * np.sin(40 * V[:, 1] + 30 * V[:, 0]), [(0.2, "#C4651F"), (0.32, AMBER), (0.42, AMBERLT)]), fuse=False, glow=AMBERLT, surface="skin")
    rs = np.random.RandomState(7); K = 11; g = 0.0062
    X = np.array([1.5 * (i + 0.5) / K + rs.uniform(-0.016, 0.016) for i in range(K)]); M = [rs.uniform(0.46, 0.62) for _ in range(K)]
    wide = {1: 0.021, 3: 0.026, 6: 0.017, 8: 0.015}                                             # the gaps that stand wide open, two of them on the side the camera sees
    n_ = [0]
    def plate(P, tone):
        P = [np.array(p, float) for p in P]; V, F = cutout(bowl, P, 0.0175, 0.02, 0.03); t = ramp((V[:, 2] - 0.2) / 0.25, [(0, "#8A2826"), (0.5, RED), (1, REDLT)]) * tone
        b.add(f"plate{n_[0]}", (V, F), None, "body", tint=np.clip(t, 0, 1), fuse=False, surface="shell"); n_[0] += 1
    def crack(P, w):
        b.add(f"crack{n_[0]}", cutout(bowl, brush(P, w, 9), 0.0186, 0.004, 0.02), REDDK, "body", fuse=False, surface="shell"); n_[0] += 1
    def jag(p, q, k, amp, seed):
        """A broken edge from p to q, its corners the same whichever of the two plates asks."""
        r = np.random.RandomState(seed); p, q = np.array(p), np.array(q); e = unit(q[0] - p[0], q[1] - p[1], 0)[:2]; w = np.array([-e[1], e[0]])
        return [p + (q - p) * i / k + w * amp * r.uniform(-1, 1) * (0 < i < k) for i in range(k + 1)]
    for i in range(K):
        a, c = X[i], X[(i + 1) % K] + (1.5 if i == K - 1 else 0); ga, gc = max(g, wide.get(i, 0)), max(g, wide.get((i + 1) % K, 0)); A = jag((a, TOP), (a, float(low(a))), 5, 0.021, 20 + i); C = jag((c, TOP), (c, float(low(c))), 5, 0.021, 20 + (i + 1) % K)
        G = lambda w, j: max(w * (1.35, 1.0, 0.55, 0.3, 0.2, 0.2)[j], g * 0.75); lf = [p + (G(ga, j), 0) for j, p in enumerate(A)]; rt = [p - (G(gc, j), 0) for j, p in enumerate(C)]
        top = [(a + ga * 1.35 + (c - a - (ga + gc) * 1.35) * t, TOP - 0.006 - h) for t, h in ((0.12, rs.uniform(0, 0.02)), (0.36, rs.uniform(0, 0.012)), (0.6, rs.uniform(0.004, 0.026)), (0.86, rs.uniform(0, 0.016)))]
        bot = [(c - (c - a) * t, float(low(c - (c - a) * t)) + h) for t, h in ((0.25, 0.004), (0.5, -0.006), (0.75, 0.005))]
        if i % 2 == 0:                                                              # split across, the halves a little apart
            h = M[i]; za, zc = A[0][1] + (A[5][1] - A[0][1]) * h, C[0][1] + (C[5][1] - C[0][1]) * (1.05 - h); S = jag((a + ga, za), (c - gc, zc), 4, 0.016, 60 + i); up = [p + (0, g * 0.8) for p in S]; dn = [p - (0, g * 0.8) for p in S]
            cut = lambda L, z, above: [p for p in L if (p[1] > z + 0.012) == above and abs(p[1] - z) > 0.012]
            plate(top + cut(rt, zc, True) + up[::-1] + cut(lf, za, True)[::-1], rs.uniform(0.92, 1.12)); plate(dn + cut(rt, zc, False) + bot + cut(lf, za, False)[::-1], rs.uniform(0.86, 1.04))
        else:
            plate(top + rt + bot + lf[::-1], rs.uniform(0.92, 1.1)); m_ = (a + c) / 2; crack([(m_ - 0.045, TOP - 0.05), (m_ - 0.02, TOP - 0.075), (m_ - 0.026, TOP - 0.11), (m_ + 0.012, TOP - 0.135)], 0.006); crack([(m_ + 0.05, TOP - 0.2), (m_ + 0.026, TOP - 0.17), (m_ + 0.012, TOP - 0.135)], 0.006)


def add_crumble(b):
    """The crust: a dome as high as half its width, rough all over with lumps of every size, spilling over the bowl's rim."""
    rs = np.random.RandomState(11); c, r = np.array([SC[0], SC[1], 0.43]), np.array([SX - 0.004, SY - 0.004, 0.182]); b.add("dome", ell(c, r, sub=5), CRUST, "body"); L = []
    for i in range(34):                                                             # over the rim: uneven tongues of crust
        a = 2 * math.pi * (i + rs.uniform(-0.3, 0.3)) / 34; s = rs.uniform(0.75, 1.35); p = np.array([SC[0] + (SX + 0.004) * math.sin(a), SC[1] - (SY + 0.004) * math.cos(a), 0.446 + rs.uniform(-0.012, 0.012)]); L.append((p, np.array([0.026, 0.026, 0.021]) * s))
    n = 0
    while n < 58:                                                                   # the lumps, large ones first
        q = n / 58; R = 0.044 * (1 - q) ** 1.2 + 0.0135; a, h = rs.uniform(0, 2 * math.pi), rs.uniform(0.14, 1.0); w = math.sqrt(1 - h * h); p = c + r * (w * math.sin(a), -w * math.cos(a), h)
        if all(np.linalg.norm(p - o) > 0.92 * R + 0.62 * k[0] for o, k in L):
            L.append((p - (0, 0, R * 0.12), np.array([R * rs.uniform(0.95, 1.25), R * rs.uniform(0.85, 1.1), R * rs.uniform(0.62, 0.8)]))); n += 1
        else:
            R *= 0.97; n += 0.12 if False else 0; rs.uniform()
    for i, (p, k) in enumerate(L):
        b.add(f"lump{i}", ell(p, k, rot=(rs.uniform(-20, 20), rs.uniform(-20, 20), rs.uniform(0, 180)), deform=facets(11, 0.8, 100 + i, depth=(0.8, 0.98)), sub=3), CRUSTLT if i % 3 else CRUST, "body")
    P0, R0 = np.array([p for p, _ in L]), np.array([k.max() for _, k in L])
    def near(P):
        return (np.linalg.norm(P[:, None] - P0[None], axis=2) - R0[None]).min(1)
    b.paint(lambda P: 0.75 * inside(np.abs(near(P) - 0.0015) - 0.0035, 0.005), "#9A6229"); b.paint(lambda P: 0.55 * smoothstep(0.0, 0.03, (P[:, 2] - c[2]) / 1.0 - 0.182 * np.sqrt(np.clip(1 - (P[:, 0] / r[0]) ** 2 - ((P[:, 1] - c[1]) / r[1]) ** 2, 0, 1)) - 0.008), "#ECC07A")
    b.paint(lambda P: 0.55 * smoothstep(0.455, 0.43, P[:, 2]), "#A86C2E"); b.paint(lambda P: 0.35 * smoothstep(0.35, 0.8, np.sin(37 * P[:, 0] + 3 * np.sin(29 * P[:, 1])) * np.sin(33 * P[:, 1] + 1.3 + 2 * np.sin(23 * P[:, 0]))), "#B0702E")
    b.build(voxel=0.0097, smooth=2, band=0.006, wband=0.05, name="crumble")


def add_body(b):
    b.add("barrel", ell((0, 0.03, 0.275), (0.172, 0.245, 0.158)), CREAM, "body"); b.add("chest", ell((0, -0.17, 0.275), (0.142, 0.13, 0.142)), CREAM, "body"); b.add("rump", ell((0, 0.17, 0.27), (0.15, 0.115, 0.135)), CREAM, "body")
    N = [((0, -0.2, 0.29), 0.128), ((0, -0.262, 0.4), 0.1), ((0, -0.286, 0.5), 0.078), ((0, -0.276, 0.6), 0.068), ((0, -0.268, 0.68), 0.068)]; b.add("neck", tube([p for p, _ in N], [r for _, r in N], seg=26), CREAM, "head")
    for nm, bone, y, x, top in (("fore", "leg{s}", -0.152, 0.136, 0.262), ("hind", "hind{s}", 0.152, 0.138, 0.255)):
        b.add(nm + "mass", ell((x - 0.012, y + 0.004, top), (0.072, 0.09, 0.105)), CREAM, bone, mirror=True)
        b.add(nm, tube([(x, y, 0.21), (x + 0.006, y - 0.008, 0.12), (x + 0.008, y - 0.012, 0.068)], [0.077, 0.0655, 0.066], seg=22), CREAM, bone, mirror=True); b.add(nm + "foot", ell((x + 0.008, y - 0.026, 0.034), (0.071, 0.083, 0.038)), CREAM, bone, mirror=True)
        for i, q in enumerate((-0.042, 0.0, 0.042)):
            p = np.array([x + 0.008 + q, y - 0.099 + 0.34 * abs(q) * 0.6, 0.0215]); b.add(f"{nm}toe{i}", ell(p, (0.019, 0.026, 0.0215), sub=3), CLAW, bone, fuse=False, mirror=True, surface="shell")
    # The pale front: from the chin down the neck and breast, its edge a clean line
    bib = lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.12, 0.2, 0.3, 0.42, 0.55, 0.66], [0.09, 0.105, 0.108, 0.072, 0.045, 0.04]), 0.004) * smoothstep(-0.2, -0.23, P[:, 1] + 0.25 * np.maximum(P[:, 2] - 0.3, 0))
    b.paint(bib, BIB, on=["neck", "chest"]); b.paint(lambda P: 0.45 * smoothstep(0.19, 0.12, P[:, 2]), SHADE, on=["barrel", "rump"])


def add_cuffs(b, tree):
    """A scrap of apple skin on each shin, three-pointed, its edge baked gold."""
    T = [(-0.05, 0.03), (-0.027, 0.018), (0.0, 0.062), (0.027, 0.016), (0.052, 0.028), (0.045, -0.018), (0.02, -0.045), (-0.02, -0.045), (-0.045, -0.018)]
    for bone, y, x, z in (("leg", -0.162, 0.143, 0.118), ("hind", 0.142, 0.145, 0.122)):
        for s, nm in ((1, "R"), (-1, "L")):
            d = unit(-0.5 * s, 0.86, 0.0); e = np.array([d[1], -d[0], 0]); c = np.array([x * s, y, z])
            def at(u, v, l):
                P = []
                for a, w, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                    o = c + e * a + (0, 0, w); q = tree.ray_cast(tuple(o - d * 0.105), tuple(d), 0.13); p = np.array(q[0]) if q[0] is not None else o - d * 0.03; P.append(p - d * h)
                return np.array(P)
            b.add(f"cuffrim{bone}{nm}", cutout(at, [(u * 1.0, v * 1.0) for u, v in T], 0.0095, 0.014, 0.014), GLAZE, bone + nm, fuse=False, surface="shell"); V, F = cutout(at, [(u * 0.84, v * 0.84 - 0.001) for u, v in T], 0.0125, 0.012, 0.014)
            b.add(f"cuff{bone}{nm}", (V, F), None, bone + nm, tint=ramp((V[:, 2] - z) / 0.05, [(-1, "#8A2826"), (0.2, "#AE3D33"), (1, "#BE4F42")]), fuse=False, surface="shell")


HC = np.array([0.0, -0.296, 0.733])


def add_head(b):
    h = lambda x, y, z: HC + np.array([x, y, z])
    b.add("skull", ell(h(0, 0.004, 0.012), (0.091, 0.096, 0.086)), CREAM, "head"); V, F = tube([h(0, -0.05, -0.022), h(0, -0.1, -0.034), h(0, -0.136, -0.036)], [0.066, 0.056, 0.047], seg=22); b.add("snout", (V * (1.18, 1, 1), F), CREAM, "head")
    b.add("jaw", tube([h(0, -0.02, -0.06), h(0, -0.075, -0.07), h(0, -0.118, -0.068)], [0.054, 0.043, 0.033], seg=20), CREAM, "head"); b.add("jowl", ell(h(0.062, -0.042, -0.045), (0.032, 0.042, 0.026)), CREAM, "head", mirror=True)
    b.add("browf", tube([h(0.024, -0.082, 0.083), h(0.05, -0.079, 0.075), h(0.081, -0.052, 0.049)], [0.013, 0.0155, 0.01], seg=14), CREAM, "head", mirror=True)
    b.add("nostril", ell(h(0.0235, -0.178, -0.021), (0.0058, 0.004, 0.0085), rot=(0, 34, 0), sub=3), "#7A6248", "head", fuse=False, mirror=True, surface="skin")
    # The ears: long leaves of glazed pastry that hang and flick out at the end
    o = h(0.074, 0.026, 0.05); L = spline([(0, 0, 0), (0.03, 0.006, -0.03), (0.041, 0.01, -0.09), (0.047, 0.012, -0.145), (0.064, 0.012, -0.196)], n=26) + o; n = unit(0.86, -0.42, 0.12)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = np.interp(np.linspace(0, 1, 26), [0, 0.12, 0.4, 0.65, 0.85, 1], [0.022, 0.044, 0.055, 0.047, 0.026, 0.004]); cu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    def ear(u, v, l):
        """u across, in shares of the ear's half width; v along it in metres."""
        u, v, l = (np.asarray(q, float) for q in (u, v, l)); i = np.interp(v, cu, np.arange(26)); f = lambda A: np.stack([np.interp(i, np.arange(26), A[:, j]) for j in range(3)], -1); p, t = f(L), f(T); t /= np.linalg.norm(t, axis=-1, keepdims=True); m = n - t * (t @ n)[..., None]; m /= np.linalg.norm(m, axis=-1, keepdims=True); s = np.cross(m, t)
        w = np.interp(i, np.arange(26), W); return p + s * (u * w)[..., None] + m * (l - 0.016 * u * u + 0.0035 * np.sin(5 * u + 26 * v))[..., None]
    E = [(-1, v) for v in np.linspace(0, cu[-1], 14)] + [(1, v) for v in np.linspace(cu[-1], 0, 14)]; E = [(u * (1 + 0.09 * math.sin(75 * v + 2 * u)), v) for u, v in E]
    V, F = cutout(lambda u, v, l: ear(u * 25, v, l), [(u / 25, v) for u, v in E], 0.0085, 0.017, 0.024); q = np.array([np.argmin(((L - p) ** 2).sum(1)) for p in V]) / 25.0; x = np.array([(p - L[int(k * 25)]) @ np.cross(n, T[int(k * 25)]) for p, k in zip(V, q)]) / 0.05
    c = ramp(q, [(0, GLAZEDK), (0.18, GLAZE), (0.55, "#D9A257"), (0.85, GLAZE), (1, "#A9702F")]) * (1 - 0.16 * smoothstep(0.5, 1.0, np.abs(x)))[:, None]; b.add("ear", (V, F), None, "head", tint=c, fuse=False, mirror=True, surface="skin")
    for i, P in enumerate(([(0.0, 0.02), (0.1, 0.07), (0.0, 0.13), (0.05, 0.19)], [(-0.05, 0.05), (-0.45, 0.085), (-0.5, 0.125)], [(0.2, 0.06), (0.55, 0.095), (0.5, 0.14)])):
        b.add(f"earline{i}", cutout(lambda u, v, l: ear(u * 25, v, l), [(u / 25, v) for u, v in [(x * 1.0, y) for x, y in [(p[0], p[1]) for p in [(a * 25, c_) for a, c_ in brush([(u / 25, v) for u, v in P], 0.0052, 10)]]]], 0.0098, 0.004, 0.02), GLAZEDK, "head", fuse=False, mirror=True, surface="skin")


def add_face(b, tree):
    """The wavering lip, curled up at its corner; the lower lip pale."""
    h = lambda P: [(HC[1] + y, HC[2] + z) for y, z in P]; at = side(tree); f = side(tree, (0, 1.0, 0), swap=True)
    M = [(-0.158, -0.063), (-0.146, -0.067), (-0.128, -0.061), (-0.108, -0.0665), (-0.082, -0.061), (-0.056, -0.05), (-0.038, -0.029), (-0.014, -0.026), (-0.004, -0.042), (-0.016, -0.062)]
    b.add("lipline", cutout(at, h(brush(M, 0.0072, 34)), 0.0032, 0.008, 0.009), "#6A4C34", "head", fuse=False, mirror=True)
    b.add("lipfront", cutout(f, [(x, HC[2] + z) for x, z in brush([(-0.042, -0.0645), (-0.022, -0.069), (0, -0.061), (0.022, -0.069), (0.042, -0.0645)], [0.0072] * 3, 13)], 0.0032, 0.008, 0.009), "#6A4C34", "head", fuse=False)


def add_tail(b):
    """A plait of three strands of pastry, its ends sprung apart like a sheaf."""
    P = [(0.0, 0.225, 0.235), (0.03, 0.285, 0.205), (0.085, 0.345, 0.215), (0.14, 0.39, 0.265)]
    for i, (V, F) in enumerate(cord(P, [0.062, 0.062, 0.052, 0.036], strands=3, turns=1.9, seg=14, per=10)):
        t = np.clip((V[:, 1] - 0.22) / 0.18, 0, 1); b.add(f"plait{i}", outward((V, F)), None, "tail", tint=ramp(t + 0.12 * np.sin(60 * V[:, 0] + 50 * V[:, 2] + i), [(0, GLAZEDK), (0.3, GLAZE), (0.8, "#DFAE66"), (1, "#E6BA74")]) * (1.0, 0.72, 1.18)[i], fuse=False, surface="skin")
    for i, (d, L) in enumerate((((0.1, 0.25, 1), 0.12), ((0.75, 0.35, 0.75), 0.115), ((-0.45, 0.45, 0.8), 0.09))):
        p, d = np.array((0.138, 0.388, 0.262)), unit(*d); V, F = lick([p - d * 0.02, p + d * L * 0.4, p + d * L * 0.75 + (0.006, 0, 0), p + d * L], [0.022, 0.031, 0.021, 0.002], (0.5, -0.85, 0.2), 0.62); b.add(f"sheaf{i}", (V, F), None, "tail", tint=ramp((V - p) @ d / L, [(0, GLAZEDK), (0.3, GLAZE), (0.75, "#E3B46C"), (1, "#B67C36")]), fuse=False, surface="skin")
    b.add("tailroot", ell((0, 0.235, 0.24), (0.066, 0.05, 0.062)), GLAZE, "tail", fuse=False, surface="skin")


EYE = [(-1.0, 0.2), (-0.4, 0.27), (0.3, 0.16), (1.02, -0.14), (0.94, -0.42), (0.66, -0.78), (0.15, -1.0), (-0.4, -0.96), (-0.84, -0.52)]


def look(u, v):
    """Half asleep: a dark round iris cut by the lid, white under and beside it."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = np.tile(srgb("#EFEBE0"), (len(u), 1))
    for m, d in ((np.hypot(u / 0.47, (v - 0.04) / 0.66), "#3E362E"), (np.hypot(u / 0.26, (v - 0.0) / 0.4), "#16130F"), (np.hypot((u + 0.18) / 0.15, (v + 0.1) / 0.17), "#FFFFFF")):
        w = smoothstep(1.12, 0.9, m)[:, None]; c = c * (1 - w) + srgb(d) * w
    return c


def crumbledrake(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); add_head(b); tree = b.skin(0.0078, 4); add_face(b, tree); add_cuffs(b, tree); add_shell(b); add_tail(b)
    b.build(voxel=0.0092, smooth=5, band=0.006, wband=0.07)
    d = unit(0.6, -0.8, 0.2); p, _ = on_ell(HC + (0, 0.004, 0.012), (0.091, 0.096, 0.086), d)
    # The heavy lid is part of the face in every state
    lit_eyes(b, p, unit(0.6, -0.8, 0.04), (0.0305, 0.029), EYE, look, INK, rim="#5A4230", rimwide=1.13, cut=(0.1, 0.35), thick=0.13)
    add_crumble(b)
    k.export(out)


if __name__ == "__main__":
    crumbledrake(*args())
