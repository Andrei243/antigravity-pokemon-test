# Flamenkick (No. 2973 of our own, grown from Flamigo) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/flamenkick.py -- <the export's Flamenkick.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2973-Flamenkick.jpg) and its three-view sheet, in the pixels of whose
# side view the places are written (px): Flamigo grown into a flamenco dancer: a tall pink bird with a proud painted eye, a
# dark crimson crest swept back like a comb, a ruffled collar of three flounces (pink, magenta, orange) round the root of its
# neck, half-open wings banded pink, red and black, red feathered cuffs at its knees, one foot planted and the other lifted
# for the stamp, and a train of feathers from rose to magenta to scarlet that sweeps the ground. The drawing's back lies under its
# folded wings; ours are spread, so the back has a mantle of its own: rows of broad short feathers from under the collar over the rump,
# pink as the shoulders, then rose, then the coral of the train they run into.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g = sibling("glacirune"); Bird, Wing, ramp = g.Bird, g.Wing, g.ramp
swell = sibling("bossquawk").swell
frill = sibling("sporemonarch").frill
tier = sibling("huggrizzle").tier
ex = sibling("excavabbit")
ease = sibling("aurelias").ease
feathers = sibling("primavian").feathers
only = sibling("abyssaurus").only

PINK, PINKLT, PINKDK = "#EC7F9F", "#F59DB4", "#C65A7E"
CREST, CRESTLT, BLACK = "#6A1530", "#8E2142", "#2B171D"
RED, SCARLET, CORAL, ORANGE = "#D81F33", "#C92A35", "#EA6157", "#E8561F"
MAGENTA, ROSE, WINE = "#A9235A", "#BE3B72", "#7A1838"
INK = "#26151B"
Q = 0.0019


def px(X, Y, x=0.0):
    return np.array([x, (732 - X) * Q, (690 - Y) * Q])


# ==== the body ===============================================================================================================
NAPE, BIG = px(768, 178), 1.36
HEAD, HR = px(797, 137), np.array([0.052, 0.066, 0.052])


def add_body(b):
    b.add("trunk", ell(px(735, 334), (0.122, 0.185, 0.126), rot=(-19, 0, 0)), PINK, "body")
    b.add("rump", tube([px(690, 345), px(655, 385)], [0.095, 0.045]), PINK, "body")
    b.add("breast", ell(px(803, 325), (0.1, 0.085, 0.105)), PINK, "body")
    b.add("neck", tube([px(812, 322), px(832, 285), px(822, 248), px(790, 213), px(767, 180), px(768, 150), px(784, 134)], [0.076, 0.06, 0.05, 0.043, 0.04, 0.0385, 0.037], seg=22), PINK, "head")
    b.add("skull", ell(HEAD, HR), PINK, "head")
    b.add("cheek", ell(px(812, 143), (0.037, 0.04, 0.034)), PINK, "head")
    # the standing leg on +X, the lifted one on the other side
    for s, bone, K in ((1, "legR", ((738, 392), (727, 440), (721, 505), (727, 600), (734, 676))), (-1, "legL", ((742, 392), (752, 440), (766, 497), (782, 552), (797, 592)))):
        x = [0.056, 0.06, 0.062, 0.064, 0.064]; P = [px(*p, s * q) for p, q in zip(K, x)]
        b.add("thigh" + bone, tube([P[0] + (0, 0, 0.02), P[0] * 0.6 + P[1] * 0.4, P[1]], [0.066, 0.054, 0.026], seg=18), PINK, bone)
        b.add("shank" + bone, outward(tube(P[1:], [0.0215, 0.0205, 0.0185, 0.0195], seg=12, per=5)), PINK, bone, fuse=False, surface="scales")
        foot(b, bone, P[-1], s)
        cuffs(b, bone, P)
    b.paint(lambda P: 0.55 * inside(P[:, 2] - 0.60 - 0.2 * P[:, 1], 0.05), PINKDK, on=["trunk", "rump", "breast", "thigh"])
    b.paint(lambda P: 0.5 * smoothstep(0.68, 0.76, P[:, 2]) * smoothstep(-0.05, 0.03, P[:, 1]), PINKLT, on=["trunk"])


def foot(b, bone, p, s):
    """Three long toes ahead and one behind; the lifted foot lets them hang."""
    down = s < 0; r = 0.0175
    for i, (a, L) in enumerate(((-30, 0.115), (2, 0.13), (32, 0.112), (178, 0.055))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0.0])
        if down:
            d = unit(d[0] * 0.55, d[1] * 0.45 - 0.06, -0.85 if i < 3 else -0.5)
            P = [p, p + d * L * 0.35 - (0, 0.012, 0), p + d * L * 0.75 - (0, 0.016, 0), p + d * L * 0.98]
        else:
            P = [p + (0, 0, 0.004), p + d * L * 0.35 - (0, 0, 0.006), p + d * L * 0.7 - (0, 0, 0.0085), p + d * L * 0.95 - (0, 0, 0.0095)]
        b.add(f"toe{bone}{i}", outward(tube(P, [r, r * 0.86, r * 0.76, r * 0.6], seg=9, per=3)), PINK, bone, fuse=False, surface="scales")
        c = P[-1]; b.add(f"claw{bone}{i}", outward(tube([c, c + d * 0.016 - (0, 0, 0.001 if not down else 0), c + d * 0.03 - (0, 0, 0.0055 if not down else 0.004)], [r * 0.52, r * 0.42, 0.0015], seg=7, per=2)), "#9C4A62", bone, fuse=False, surface="shell")


def cuffs(b, bone, P):
    """Three rounds of short red feathers over the joint."""
    L = spline(P[1:4], n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for i, (k0, k1) in enumerate(((31, 46), (21, 37), (11, 28))):
        def S(u, s, k0=k0, k1=k1):
            u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); k = np.clip(k0 + (k1 - k0) * s, 0, 59); c = np.stack([np.interp(k, np.arange(60), L[:, j]) for j in range(3)], -1); t = np.stack([np.interp(k, np.arange(60), T[:, j]) for j in range(3)], -1)
            e1 = np.array([1.0, 0, 0]); e1 = e1 - t * (t @ e1)[..., None]; e1 /= np.linalg.norm(e1, axis=-1, keepdims=True); e2 = np.cross(t, e1); a = 2 * math.pi * u; r = 0.027 + 0.0155 * np.sin(np.clip(s * 1.15, 0, 1) * math.pi * 0.62)
            return c + e1 * (np.cos(a) * r)[..., None] + e2 * (np.sin(a) * r)[..., None]
        tier(b, f"cuff{bone}{i}", S, 9, lambda u: 0 * u, lambda u: 0 * u + 1.0, bone, ("#9C1426", RED, "#EE4650"), deep=0.34, bump=0.006, thick=0.013, rise=0.004, per=5, nv=7, seed=3 * i + len(bone) + (bone == "legL"), closed=True, tilt=0, mix=0.35)


# ==== the head ===============================================================================================================
def add_head(b):
    P = [px(818, 141), px(838, 143), px(858, 155), px(867, 174), px(862, 194)]
    V, F = tube(P, np.array([0.037, 0.0345, 0.0275, 0.0185, 0.002]), seg=18, per=6); L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); t = j / (len(L) - 1); n = V - L[j]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    C = ramp(t, [(0, SCARLET), (0.5, "#D22E3A"), (0.555, BLACK), (1, "#1E1216")]); top = smoothstep(0.1, 0.5, n @ unit(0, -0.55, 0.85)) * (t < 0.53); C = C + (srgb("#EC6C62") - C) * (0.85 * top)[:, None]
    b.add("beak", outward((V * (0.8, 1, 1), F)), None, "head", tint=C, fuse=False, surface="shell")
    P = [px(818, 152), px(840, 158), px(853, 170), px(856, 184)]; V, F = tube(P, [0.027, 0.0225, 0.016, 0.004], seg=14, per=5); q = ((V[:, None] - spline(P, per=8)[None]) ** 2).sum(2).argmin(1) / 24
    b.add("lowbeak", outward((V * (0.86, 1, 1), F)), None, "head", tint=ramp(q, [(0, "#A51E2E"), (0.55, "#A51E2E"), (0.64, BLACK), (1, BLACK)]), fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(px(842, 137, 0.0215 * s), (0.003, 0.0085, 0.0028), rot=(22, 0, 0), sub=2), "#7A1524", "head", fuse=False)
    # the crest: broad blades from the brow back over the crown, black at their ends
    n = 0
    for x0, rows in ((0.0, ((818, 112, -1.0, 62), (806, 108, -0.72, 70), (793, 107, -0.45, 74), (780, 112, -0.12, 74), (770, 122, 0.25, 66), (764, 138, 0.62, 56))), (0.024, ((812, 114, -0.85, 56), (798, 110, -0.55, 66), (784, 113, -0.2, 68), (772, 124, 0.2, 62))), (-0.024, ((812, 114, -0.85, 56), (798, 110, -0.55, 66), (784, 113, -0.2, 68), (772, 124, 0.2, 62)))):
        for X, Y, dn, l in rows:
            t = np.linspace(0, 1, 13); a0, a1 = np.array([-0.35, -1.0]) if dn < -0.3 else np.array([-0.75, -0.65]), np.array([-1.0, dn + 0.35 + 0.55]); d = a0[None] * (1 - t[:, None]) + a1[None] * t[:, None]; d /= np.linalg.norm(d, axis=1, keepdims=True); c = np.cumsum(d, 0) * l / 13; c -= c[0]
            L = np.array([px(X + u, Y + 6 + w, x0 * (1 + 0.8 * k)) for (u, w), k in zip(c, t)]); h = 0.0205 * np.interp(t, [0, 0.35, 0.7, 0.9, 1], [0.7, 0.95, 1, 0.66, 0.05])
            N = np.stack([np.full(13, x0 * 22 + 0.55), -0.25 - 0 * t, 0.75 - 0.2 * t], 1)
            shp, C = swell(L, N, h, h * 0.42 + 0.0005, [(0, CREST), (0.35, CRESTLT), (0.62, CREST), (0.74, BLACK), (1, BLACK)], tipcut=0.12, comb=0.22, m=7); b.add(f"crest{n}", shp, None, "head", tint=C, fuse=False, surface="fur"); n += 1
    return b.grow(NAPE, BIG, keep=("neck",))


# ==== the collar =============================================================================================================
def add_collar(b):
    n = unit(0, -0.76, 0.65); u = np.cross(n, (1.0, 0, 0)); u = u * np.sign(u[2]); c = px(800, 287)
    for i, (r0, r1, h0, h1, cup, W, amp, stops, hem) in enumerate(((0.075, 0.202, -0.03, -0.044, 0.0, 15, 0.0135, [(0, "#A23412"), (0.6, "#DE4C18"), (1, "#E85E20")], "#EC6C28"),
                                                                 (0.07, 0.178, 0.0, 0.004, 0.01, 14, 0.0125, [(0, WINE), (0.55, MAGENTA), (1, ROSE)], "#C94C80"),
                                                                 (0.055, 0.15, 0.026, 0.052, 0.022, 13, 0.0115, [(0, "#B54E71"), (0.45, "#E27C99"), (1, "#EC92AA")], "#F0A0B5"))):
        def at(a, v, r0=r0, r1=r1, h0=h0, h1=h1, cup=cup, W=W, amp=amp, i=i):
            w = np.sin(W * a + 0.7 * i + 0.5 * np.sin(3 * a)); long = 1 + 0.13 * np.exp(-(((a + math.pi) % (2 * math.pi) - math.pi) / 0.5) ** 2)          # longest in front, where it comes to a point
            r = r0 + (r1 * long - r0) * v * (1 + 0.035 * np.cos(W * a + 1 + i) * v); h = h0 + (h1 - h0) * v + cup * v * v + amp * w * v ** 0.8 * (0.55 + 0.45 * v)
            return c + (np.sin(a) * r)[..., None] * np.array([1.0, 0, 0]) - (np.cos(a) * r)[..., None] * u + h[..., None] * n
        frill(b, f"ruff{i}", at, n, stops, hem, "body", thick=0.0105, roll=0.0062, nu=W * 14, nv=7, fold=lambda a, W=W, i=i: 0.3 * np.clip(-np.sin(W * a + 0.7 * i + 0.5 * np.sin(3 * a)), 0, 1))


# ==== the wings ==============================================================================================================
def add_wings(b):
    w = Wing(b, (0.092, -0.035, 0.735), 0.74)
    def bands(stops):
        def f(t, q, side):
            C = ramp(t + 0.05 * np.abs(q) - 0.03, stops); return C * np.where(np.abs(q) > 0.5, 0.86, 1.0)[:, None] * np.where(side < 0, 0.93, 1.0)[:, None]
        return f
    w.quills(bands([(0, PINKDK), (0.36, MAGENTA), (0.5, "#C22450"), (0.54, "#E2343F"), (0.7, "#E2343F"), (0.735, BLACK), (1, BLACK)]), long=0.56, width=0.082, far=66.0, near=-2.0, primaries=8, secondaries=6)
    w.coverts((0.24, 0.27), 0.078, bands([(0, PINKDK), (0.55, ROSE), (0.62, "#E2343F"), (1, "#EC4A4C")]), 9, 0.013, far=58.0)
    w.coverts((0.14, 0.15), 0.074, bands([(0, PINK), (0.5, PINK), (1, "#F5A3B8")]), 9, 0.024, far=48.0)
    w.arm(PINK, radii=(0.068, 0.056, 0.044, 0.039, 0.036, 0.024))


# ==== the train ==============================================================================================================
def add_train(b):
    """Feathers in rows from the rump to the ground, the last row laid first."""
    C = spline([px(672, 382, 0.0), px(634, 440, 0.006), px(612, 505, 0.016), px(594, 566, 0.034), px(556, 622, 0.062), px(498, 655, 0.1), px(425, 660, 0.15)], n=90); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = np.cross(T, (0, 0, 1.0)); A /= np.linalg.norm(A, axis=1, keepdims=True); A *= np.sign(A[:, :1]); N = np.cross(A, T); N *= np.sign(N[0, 1])
    half = lambda k: np.interp(k / 89, [0, 0.25, 0.55, 0.8, 1], [0.045, 0.1, 0.13, 0.125, 0.07])
    at = lambda k, q: np.array([np.interp(k, np.arange(90), M[:, j]) for M in (C, A, N) for j in range(3)]).reshape(3, 3)
    # its heart: a flattened body of wine red under the feathers
    from_ = np.arange(0, 84, 7); G = []
    for k in from_:
        c, a, n = at(k, 0); w = half(k) * 0.86; h = 0.03 if k > 5 else 0.036; e = np.linspace(0, 2 * math.pi, 18, endpoint=False); G.append(c - n * 0.028 + a * (np.cos(e) * w)[:, None] + n * (np.sin(e) * h)[:, None])
    G = np.array(G); G[..., 2] = np.maximum(G[..., 2], 0.012); V, F = ex.solid(G); b.add("trainheart", (V, F), WINE, "tail", fuse=False, surface="fur")
    rows = ((66, 5, 0.2, (MAGENTA, "#8E1C4C")), (57, 6, 0.21, (CORAL, SCARLET)), (47, 6, 0.21, (SCARLET, "#D83A3F")), (37, 6, 0.2, (ROSE, MAGENTA)), (27, 6, 0.2, (MAGENTA, ROSE)), (17, 5, 0.2, (CORAL, "#E0452E")), (8, 5, 0.19, ("#E0452E", CORAL)), (0, 4, 0.16, (CORAL, "#E0452E")))
    i = 0; rs = np.random.RandomState(5)
    for r, (k0, m, L, cs) in enumerate(rows):
        for under in ((1, -1) if r > 1 else (1,)):
            for j in range(m):
                q = ((j + 0.5) / m * 2 - 1) * 0.98; q += rs.uniform(-0.05, 0.05); step = L / float(np.linalg.norm(C[1:] - C[:-1], axis=1).mean()); t = np.linspace(0, 1, 13); P, M = [], []
                for f in t:
                    k = k0 + step * f * rs.uniform(1.0, 1.0); c, a, n = at(min(k, 89), 0); over = max(k - 89, 0); c = c + T[-1] * over * 0.0062
                    w = half(min(k, 89)); s = q * (1 + 0.24 * f); bulge = math.sqrt(max(1 - min(abs(s), 1) ** 2, 0)); P.append(c + a * w * s + n * under * (0.008 + 0.024 * bulge + 0.014 * f ** 2) - n * 0.028 * (under < 0) + (0, 0, 0.0)); M.append(n * under * (0.55 + 0.6 * bulge) + a * s * 0.75)
                P = np.array(P); P[:, 2] = np.maximum(P[:, 2], 0.014 + 0.003 * (j % 2)); h = 0.031 * np.interp(t, [0, 0.3, 0.7, 0.9, 1], [0.6, 0.92, 1, 0.66, 0.06]); c0, c1 = cs if j % 2 == 0 else cs[::-1]
                shp, K = swell(P, np.array(M), h, h * 0.3 + 0.0006, [(0, WINE), (0.3, c0), (0.8, c0), (1, c1)], tipcut=0.1, comb=0.2, m=7)
                b.add(f"train{i}", shp, None, "tail", tint=K, fuse=False, surface="fur"); i += 1


# ==== the mantle =============================================================================================================
def add_mantle(b):
    """Four rows laid like tiles, told by their angle from the collar's side (th) and round the back from its middle (a)."""
    skin = only(b, ("trunk", "rump", "breast"), 0.0095); c = np.array([0, 0.012, 0.672]); T = unit(0, -0.66, 0.75); N = unit(0, 0.75, 0.66); X = np.array([1.0, 0, 0])
    def row(th0, th1, wide):
        def at(u, w):
            a = np.radians((np.asarray(u, float) - 0.5) * 2 * wide); th = np.radians(th0 + (th1 - th0) * np.asarray(w, float)); a, th, w = np.broadcast_arrays(a, th, w)
            D = T * np.cos(th)[..., None] + (N * np.cos(a)[..., None] + X * np.sin(a)[..., None]) * np.sin(th)[..., None]; P = np.zeros(D.shape)
            for i in np.ndindex(a.shape):
                h = skin.ray_cast(Vector(c + D[i] * 0.5), Vector(-D[i]))[0]; P[i] = np.array(h) + D[i] * (0.001 + 0.017 * w[i])
            return P
        return at
    for i, (th0, th1, wide, m, colour, dark, light) in enumerate(((118, 172, 104, 6, CORAL, "#B93A3C", "#F08070"), (92, 134, 98, 7, ROSE, "#8E2350", "#D65F8C"), (66, 108, 96, 7, PINK, "#B9486E", PINKLT), (40, 82, 92, 7, PINK, "#B9486E", PINKLT))):
        W = [(1.0, 1.0 - 0.05 * ((j + i) % 2)) for j in range(m)]; feathers(b, f"mantle{i}", row(th0, th1, wide), W, (0.003, 0.0075, 0.0035), "body", colour, dark, light, valley=0.72, nu=9, nv=11, ridge=0.004)


def flamenkick(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); grown = add_head(b); add_collar(b); add_wings(b); add_train(b); add_mantle(b)
    tree = b.skin(0.0095)
    def weigh(P, W, bi):                                                      # the neck passes from body to head on its way up
        h = W[:, bi["head"]] * (1 - smoothstep(0.76, 0.93, P[:, 2])); W[:, bi["head"]] -= h; W[:, bi["body"]] += h; return W
    k.weigh = weigh
    b.build(voxel=0.0095, smooth=4, band=0.007, wband=0.05)
    ease(k.ob, {"tail": 0.32, "wing": 0.7})
    n = unit(0.86, -0.48, 0.16); p0 = grown(px(806, 132)); h = tree.ray_cast(Vector(p0 + n * 0.3), Vector(-n)); p = np.array(h[0])
    almond = [(-1.0, -0.38), (-0.5, 0.16), (0.1, 0.5), (0.65, 0.66), (1.0, 0.5), (0.86, -0.1), (0.4, -0.62), (-0.15, -0.76), (-0.65, -0.68)]
    disc = lambda r, c=(0, 0), e=1.5: [(c[0] + r * math.cos(t), c[1] + r * e * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    ex.eyes_of(b, tree, p, n, (0.0375, 0.026), almond, [(None, "#F6EEF0", None), (disc(0.5, (-0.1, -0.04), 1.3), "#7E3B3A", None), (disc(0.27, (-0.12, -0.04), 1.35), INK, None), (disc(0.13, (-0.26, 0.22), 1.3), "#FFFFFF", None)], INK, brow=(0.06, 0.5), line=0.27, rim=1.2,
               lashes=([(-1.15, -0.1), (-0.5, 0.52), (0.15, 0.86), (0.8, 1.02), (1.45, 1.18)], 0.0105))
    k.export(out)


if __name__ == "__main__":
    flamenkick(*args())
