# Tambalon, the old master of the cimbalom (Carpathia No. 10086), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tambalon.py -- <the export's Tambalon.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10086-Tambalon.jpg) and its brief (CP-dex-1-plateau.md, 86): the tortoise
# grown old and half as large again. Its cimbalom is a concert one, all of dark carved wood, its sides inlaid with a running
# vine of gold and teal leaves, and stands on a shell of wooden scutes, each with its gold scroll; brackets hang from its
# corners. On its brow stands a carved crest of scrolls. It plays with its eyes shut and a small smile. The legs are heavy
# and wrinkled like bark, the claws long; the tail has a teal wave too.
#
# The frame is tambalet.py's tortoise(), handed the measures, the colours and the pieces below. Measures are in Tambalet's
# size; tortoise() builds all of it 1.5 times as large.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, lathe, srgb, smoothstep, unit, spline, outward, sibling, eye_look, args

t = sibling("tambalet")
m, y, mix, ramp, tint, tress, met, FRONT, E = t.m, t.y, t.mix, t.ramp, t.tint, t.tress, t.met, t.FRONT, t.E

WOOD = dict(skin="#B9803F", skinl="#D09A57", skind="#8A5A2C", belly="#CDA05A", nail="#C9B28C", top="#7D5636", topl="#96704A", topd="#55371F", side="#5A3A24", sidel="#7C5535", sided="#3C2516", bridge="#4A2D1A", bridgel="#6E4A2C", rail="#8A5F34", raild="#4A2D1A",
            string="#D6D2C6", felt="#C2A98C", feltd="#8E7759", collar="#54361F", gold="#E2B04E", green="#4FA07E", scute="#6B4529", scutel="#87603B", scuted="#3F2717", crest="#8A5836", crestl="#B27C4E", crestd="#54321C")
MEASURES = dict(crest=True, claw=1.25, U=0.000835, px=540, py=945, drop=0.05, front=0.24, rear=0.205, long=0.19, edge=0.402, rise=0.05, thick=0.056, strings=7, pins=8, body=(0.182, 0.225, 0.108, 0.232),
                legs=(((0.13, -0.12, 0.22), (0.182, -0.195, 0.155), (0.182, -0.24, 0.065), (0.18, -0.255, 0.0)), ((0.135, 0.12, 0.2), (0.198, 0.165, 0.14), (0.194, 0.165, 0.06), (0.194, 0.152, 0.0))), thick_leg=(0.074, 0.072, 0.064, 0.07), head=(-0.022, -0.372, 0.4), size=1.06,
                left=((238, 300), (243, 235), (280, 152), (345, 104), (410, 99), (465, 126), (494, 180), (484, 236), (442, 280), (380, 304), (290, 328), (205, 366)), lham=(126, 428),
                right=((335, 390), (362, 335), (405, 252), (470, 186), (560, 144), (642, 136), (710, 162), (754, 216), (750, 284), (712, 340)), rham=(0.1, -0.05))


# ==== the shell under the cimbalom =================================================================================================
def dome(a, v, off=0.0, dz=0.0):
    """On the shell: a degrees round from the front (+ to the viewer's right), v from under the box (0) to the hem (1)."""
    q = math.radians(a); w = 0.86 + 0.42 * math.sin(v * math.pi / 2) ** 0.9; out = np.array([math.sin(q) * 0.262, -math.cos(q) * 0.262, 0]); lift = 0.062 * smoothstep(48, 20, np.array([abs(a)]))[0]
    n = unit(math.sin(q), -math.cos(q), 0.55); return out * w * 0.86 + np.array([0, 0, 0.385 - (0.155 - lift) * v ** 1.15 + dz]) + n * off


def scute(a0, a1, pal, hem=1.0, low=0.0):
    """One plate: a raised field in a paler rim, its lower edge drawn out to a blunt point."""
    nu, nv = 15, 11; V, C = [], []; A, R, D = srgb(pal["scute"]), srgb(pal["scutel"]), srgb(pal["scuted"])
    for j in range(nv):
        for i in range(nu):
            u, v = i / (nu - 1), j / (nv - 1); s = 1 - 0.05 * v; e = min(min(u, 1 - u) * 1.6, min(v + 0.1, 1 - v)); point = low * (1 - abs(2 * u - 1) ** 1.6) * v ** 2
            V.append(dome(a0 + (a1 - a0) * (0.5 + (u - 0.5) * s), v * hem, 0.016 * smoothstep(0.0, 0.09, np.array([e]))[0] - 0.012 * smoothstep(0.13, 0.2, np.array([e]))[0] * 0.5, -point)); C.append(D if e < 0.03 else R if e < 0.155 else A)
    n = len(V); V += [p - unit(p[0], p[1], 0.3) * 0.02 for p in V]; C += [D] * n; F = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]; F += [[q + n for q in f[::-1]] for f in F]
    rim = list(range(nu)) + [j * nu + nu - 1 for j in range(1, nv)] + [(nv - 1) * nu + i for i in range(nu - 2, -1, -1)] + [j * nu for j in range(nv - 2, 0, -1)]; F += [[q, p, p + n, q + n] for p, q in zip(rim, rim[1:] + rim[:1])]
    return outward((np.array(V), F)), np.array(C)


def add_shell(k, a, pal):
    S, C, G = [], [], []; cuts = (-158, -128, -98, -68, -40, 40, 68, 98, 128, 158, 202)
    base = [[dome(q, v, -0.012) for q in np.arange(0, 360, 10) - 180] for v in (0, 0.35, 0.7, 0.94)]; n = 36; V = np.array([p for r in base for p in r] + [(0, 0, 0.385), (0, 0, 0.26)]); F = [[r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i] for r in range(3) for i in range(n)] + [[4 * n, (i + 1) % n, i] for i in range(n)] + [[4 * n + 1, 3 * n + i, 3 * n + (i + 1) % n] for i in range(n)]
    k.add("undershell", outward((V, F)), pal["scuted"], "body", fuse=False)
    for i, (a0, a1) in enumerate(zip(cuts, cuts[1:])):
        front = a0 == -40; s, c = scute(a0 + 1.5, a1 - 1.5, pal, 1.0, 0.0 if front else 0.028); S.append(s); C.append(c)
        if front or 40 <= abs((a0 + a1) / 2) < 68 or 128 < min((a0 + a1) / 2 % 360, -(a0 + a1) / 2 % 360) < 158: continue          # a bracket hangs before those
        mid, w = (a0 + a1) / 2, (a1 - a0) / 2; h = 1 if mid % 360 < 180 else -1; q = np.linspace(0, 1, 24); g = 0.78 * (1 - 0.88 * q) * min(1, 15 / w); on = lambda u, v: dome(mid + w * u, v, 0.0165)
        P = [on(h * r * math.cos(b), 0.5 - 0.42 * r * math.sin(b)) for r, b in zip(g, 3.6 + q * 9.4)]; G.append(tress(P, 0.0064 * np.minimum(1, 0.45 + 4 * np.minimum(q, 1.12 - q)), unit(math.sin(math.radians(mid)), -math.cos(math.radians(mid)), 0.5), 0.45, seg=6, per=2)[0])
    tint(k, "scutes", m.join(S), np.vstack(C), "body"); k.add("scrolls", m.join(G), pal["gold"], "body", fuse=False)


# ==== the inlay and the brackets ===================================================================================================
def side_point(a, side, s, h, off=0.0):
    """On the box's side: side 0 front, 1 right, 2 back, 3 left; s along it from -1 to 1, h down its height from 0 to 1."""
    u, v = ((s * 0.9, -1), (1, s * 0.9), (-s * 0.9, 1), (-1, -s * 0.9))[side]; n = ((0, -1.0, 0), (1.0, 0, 0), (0, 1.0, 0), (-1.0, 0, 0))[side]; p = a.top(u, v); return p + np.array(n) * (0.0025 + off) - (0, 0, 0.007 + (a.thick - 0.016) * h)


def add_inlay(k, a, pal):
    G, L = [], []
    for side in range(4):
        n = np.array(((0, -1.0, 0), (1.0, 0, 0), (0, 1.0, 0), (-1.0, 0, 0))[side]); waves = 5 if side % 2 == 0 else 4; q = np.linspace(-1, 1, waves * 8 + 1)
        G.append(tress([side_point(a, side, s, 0.5 + 0.36 * math.sin((s + 1) * math.pi * waves / 2 * 1.0)) for s in q], [0.006] * len(q), n, 0.5, seg=6, per=2)[0])
        for i in range(waves):
            s = -1 + (i + 0.5) * 2 / waves; up = 1 if i % 2 == 0 else -1; c = side_point(a, side, s, 0.5 - 0.1 * up); e1 = unit(*(side_point(a, side, s + 0.02, 0.5) - side_point(a, side, s, 0.5))); w = np.array([0, 0, 1.0]); r = 0.0145
            d = [(c + e1 * x * r * 1.25 + w * z * r) for x, z in ((-1, -0.2 * up), (-0.2, 0.75), (1, 0.2 * up), (0.2, -0.75))]; V = np.array([p - n * 0.004 for p in d] + [c + n * 0.0045]); L.append(outward((V, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]])))
    k.add("vine", m.join(G), pal["gold"], "body", fuse=False); k.add("leaves", m.join(L), pal["green"], "body", fuse=False)
    # the brackets: a carved tongue that hangs from each corner of the box over the scutes
    for i, (u, v) in enumerate(((0.93, -0.93), (0.93, 0.93), (-0.93, 0.93), (-0.93, -0.93))):
        p = a.top(u, v, -a.thick + 0.006); o = unit(p[0], p[1], 0); s = np.cross((0, 0, 1.0), o); H = ((0.0, 0.062), (0.018, 0.064), (0.036, 0.05), (0.058, 0.043), (0.08, 0.032), (0.102, 0.03), (0.122, 0.022), (0.138, 0.0035)); V, C, nc = [], [], 9
        ang = math.degrees(math.atan2(p[0], -p[1])); far = [np.linalg.norm(dome(ang, max(0.0, min(1.0, (0.385 - p[2] + h) / 0.155)) ** (1 / 1.15))[:2]) + 0.024 - np.linalg.norm(p[:2]) for h, _ in H]; clear = lambda h, X=[h for h, _ in H], Y=[max(0.01, q) for q in far]: float(np.interp(h, X, Y))
        for layer, (dd, sh) in enumerate(((0.0, 1), (-0.02, 0.86))):
            for h, w in H:
                for j in range(nc): x = -1 + 2 * j / (nc - 1); V.append(p + s * x * w * (sh if layer else 1) + o * (clear(h) - 0.55 * x * x * w * 0.5 + dd + (0.007 if layer == 0 and abs(x) > 0.7 else 0)) - (0, 0, h)); C.append(srgb(pal["scutel"]) if layer == 0 and abs(x) > 0.7 else srgb(pal["scute"]) if layer == 0 else srgb(pal["scuted"]))
        n = len(H) * nc; F = [[r * nc + j, r * nc + j + 1, (r + 1) * nc + j + 1, (r + 1) * nc + j] for r in range(len(H) - 1) for j in range(nc - 1)]; F += [[q + n for q in f[::-1]] for f in F]; rim = list(range(nc)) + [r * nc + nc - 1 for r in range(1, len(H))] + [(len(H) - 1) * nc + j for j in range(nc - 2, -1, -1)] + [r * nc for r in range(len(H) - 2, 0, -1)]; F += [[c, b, b + n, c + n] for b, c in zip(rim, rim[1:] + rim[:1])]
        tint(k, f"bracket{i}", outward((np.array(V), F)), np.array(C), "body"); g = lambda x, h: p + s * x + o * (clear(h) + 0.0015 - 0.27 * (x * x) / 0.05) - (0, 0, h)
        S = [tress(P, [0.003, 0.0055, 0.006, 0.0058, 0.0052, 0.004], o, 0.5, seg=6, per=4)[0] for P in ([g(0.0, 0.118), g(0.004, 0.09), g(0.021, 0.066), g(0.03, 0.042), g(0.012, 0.03), g(0.008, 0.05)], [g(0.0, 0.118), g(-0.004, 0.09), g(-0.021, 0.066), g(-0.03, 0.042), g(-0.012, 0.03), g(-0.008, 0.05)])]; k.add(f"tongue{i}", m.join(S), pal["gold"], "body", fuse=False)


# ==== the crest ====================================================================================================================
def add_crest(k, a, pal):
    """A carved board stood on the brow: a broad foot with a scroll at each end, a waist, and three lobes at its head."""
    c = a.at(0, -0.046, 0.074); back = unit(0, 0.2, 1.0); f = unit(0.18, -0.95, 0.19); s = unit(*np.cross(back, f)); s = s if s[0] > 0 else -s; u = np.cross(f, s) if np.cross(f, s)[2] > 0 else -np.cross(f, s); M = np.stack([s, f, u]); W = 0.00104
    at = lambda x, z, d=0.0: c + s * (x * W) + u * (z * W) + f * d; disc = lambda x, z, r, th=0.017, sz=1.0: (lambda e_: (np.asarray(e_[0]) @ M + at(x, z), e_[1]))(ell((0, 0, 0), (r * W, th, r * W * sz)))
    lobes = [disc(-62, 14, 30), disc(62, 14, 30), disc(-36, 26, 36), disc(36, 26, 36), disc(0, 40, 48, 0.019), disc(0, 78, 42, 0.018), disc(-46, 104, 31), disc(46, 104, 31), disc(-24, 112, 34), disc(24, 112, 34), disc(0, 136, 38, 0.018), disc(0, 6, 60, 0.02, 0.5)]
    V, F = m.melt(k, lobes, 0.0076, 3); q = (V - c) @ f; C = ramp(q, [(-0.012, pal["crestd"]), (0.004, pal["crest"]), (0.016, pal["crest"])]); C = mix(C, pal["crestd"], smoothstep(0.012, 0.004, q) * 0.6)
    tint(k, "crest", (V, F), C, "head"); T = y.tree_of((V, F)); S = []
    def line(pts, r):
        P = [met(T, at(x, z, 0.08), -f)[0] for x, z in spline([(x, z, 0) for x, z in pts], per=5)[:, :2]]; P = [p for p in P if p is not None]
        if len(P) > 4: S.append(tress(P, r * np.minimum(1, 0.5 + 3 * np.minimum(np.linspace(0, 1, len(P)), 1 - np.linspace(0, 1, len(P)))), f, 0.7, seg=6, per=1)[0])
    def whorl(x, z, r, h, start): return [(x + math.cos(start + h * q * 9.0) * r * (1 - 0.82 * q), z + math.sin(start + h * q * 9.0) * r * (1 - 0.82 * q)) for q in np.linspace(0, 1, 15)]
    for h in (1, -1):
        line([(h * 8, 8), (h * 30, 2), (h * 52, -4)] + whorl(h * 62, 14, 19, h, -math.pi / 2 if h > 0 else -math.pi / 2), 0.0056); line([(h * 10, 50), (h * 20, 74), (h * 32, 88)] + whorl(h * 46, 105, 19, h, math.pi * (1.35 if h > 0 else -0.35)), 0.0056); line([(0, 30), (h * 14, 46), (h * 12, 66), (0, 84)], 0.005); line([(0, 156), (h * 14, 144), (h * 13, 124), (0, 110)], 0.005)
    k.add("carving", m.join(S), pal["crestl"], "head", fuse=False)


def dozing(pal):
    W, K = srgb(t.PAL["white"]), srgb(t.PAL["pupil"])
    def look(u, v):
        c = np.tile(W, (len(u), 1)); c[np.hypot((u + 0.08) / 0.55, v / 0.75) < 1] = K; c[np.hypot((u + 0.26) / 0.18, (v - 0.1) / 0.18) < 1] = srgb("#FFFFFF"); c[np.hypot(u, v) > 0.88] = srgb(t.PAL["ink"]); return c
    return look


def states(state, look, lid, ink):
    """Shut at rest, for it plays by ear; only when it is fierce does it look out from under the lids."""
    if state == "Fierce":
        def f(u, v): c = look(u, v); e = 0.05 + 0.34 * u; c[v > e] = lid; c[np.abs(v - e) < 0.17] = ink; return c
        return f
    if state in ("Open", "Shut"):
        d = 0.0 if state == "Open" else -0.1
        def f(u, v): c = np.tile(lid, (len(u), 1)); e = -0.05 + d - 0.36 * (1 - u * u) + 0.12 * u; c[(np.abs(u) < 0.9) & (np.abs(v - e) < 0.2)] = ink; g = 0.62 - 0.35 * u * u; c[(np.abs(u) < 0.72) & (np.abs(v - g) < 0.075)] = ink * 0.4 + lid * 0.45; return c
        return f
    return eye_look(state, look, lid, ink, line=0.17)


def more(k, a, tree, pal):
    add_shell(k, a, pal); add_inlay(k, a, pal); add_crest(k, a, pal)
    # bark-like wrinkles down the neck and the legs, and the wave on the tail
    dark = pal["skind"]; up = np.array([0, 0, 1.0])
    for s, bone in ((-1, "legL"), (1, "legR")):
        c = np.array([s * 0.182, -0.215, 0.0])
        for i, (x, z0, z1) in enumerate(((-0.036, 0.205, 0.15), (0.022, 0.215, 0.155), (-0.012, 0.075, 0.035), (0.03, 0.08, 0.042))): t.drawn(k, tree, f"wrinkle{s}{i}", [c + E * x + up * z0, c + E * (x + 0.005) + up * (z0 + z1) / 2, c + E * (x + 0.001) + up * z1], FRONT, 0.0042, dark, bone, taper=0.4)
    n = (np.array(a.head) + np.array([0, -a.body[1] * 0.9, a.body[3]])) / 2
    for i, (x, z0, z1) in enumerate(((-0.03, 0.02, -0.035), (0.0, 0.0, -0.06), (0.028, -0.01, -0.055))): t.drawn(k, tree, f"fold{i}", [n + E * x + up * z0, n + E * (x + 0.006) + up * (z0 + z1) / 2, n + E * (x + 0.014) + up * z1], FRONT, 0.0042, dark, "head", taper=0.4)
    ry, z = a.body[1], a.body[3]
    for h in (1, -1): t.drawn(k, tree, f"tailwave{h}", [(0.0, ry * 1.12, z - 0.012), (0.012, ry * 1.2, z + 0.004), (0.022, ry * 1.27, z - 0.016), (0.034, ry * 1.34, z + 0.0), (0.045, ry * 1.4, z - 0.01), (0.058, ry * 1.47, z + 0.004)], unit(0.9 * h, 0.3 * h, 0.35), 0.0056, pal["teal"], "tail")
    for p in k.parts:
        if p["name"].startswith("tailwave"): p["share"] = lambda X: {"tail": np.full(len(X), 0.4), "body": np.full(len(X), 0.6)}

    def weigh(P, W, bi):                                      # the tail swings only a little, or it comes up through the scutes
        g = W[:, bi["tail"]] * 0.6; W[:, bi["tail"]] -= g; W[:, bi["body"]] += g; return W
    k.weigh = weigh


def tambalon(src, out):
    t.tortoise(src, out, dict(measures=MEASURES, pal=WOOD, look=dozing, half=(0.027, 0.026), states=states, more=more))


if __name__ == "__main__":
    tambalon(*args())
