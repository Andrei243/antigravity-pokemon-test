# Vantulet, a little whirl of wind (Carpathia No. 10113), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/vantulet.py -- <the export's Vantulet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10113-Vantulet.jpg) and its brief (CP-dex-2b-mountains-more.md, "113.
# Vantulet: a little whirl of wind"): one long breath of air wound up on itself. A round head whose top runs in as a hollow
# swirl; from the back of it the air goes down one side in a broad band, comes round under the head in an open loop one can
# see through, crosses over itself, narrows and ends in a hook. Two small swirls for arms, two dark round eyes, a round
# whistling mouth, and a green leaf caught against its side.
#
# vantoroi.py takes from here (sibling): sweep (a band of air along a line), whorl (the hollow swirl), leaf, look (colours by
# the nearest point of a dense shape), and the view (at: a place given as the picture has it).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.kdtree import KDTree
from sculptkit import Kit, srgb, smoothstep, unit, spline, outward, polygon, sibling, args

w = sibling("mumapadura"); lay_eyes = sibling("pincerex").lay_eyes
m, mix, ramp, noise = w.m, w.mix, w.ramp, w.noise

LIGHT, AIR, SHADE, DEEP = "#DDEBF0", "#AFD0E2", "#7FABCB", "#5A8BB4"
LEAF, LEAFLT, LEAFDK = "#4F9238", "#79B455", "#2C5F2A"
INK, SHEEN = "#1B2233", "#6E8CA0"

RIGHT, NEAR = np.array((0.8525, 0.5227, 0.0)), np.array((0.5227, -0.8525, 0.0))          # the camera's right hand, and the way to it


class View:
    """Places read off the picture: (px, py, how far toward the camera, in the model's own measure)."""

    def __init__(self, cx, ground, scale, low): self.c, self.g, self.k, self.z = cx, ground, scale, low

    def __call__(self, x, y, near=0.0): return RIGHT * (x - self.c) * self.k + NEAR * near + np.array((0, 0, self.z + (self.g - y) * self.k))


# ==== air ============================================================================================================================
def sweep(P, N, h, t, seg=14, sq=1.6, n=60, closed=False):
    """A band of air along the line P, its flat side looking along N, h half its breadth and t half its thickness at each
    place. Gives the shape, how far along each point is and where across the band (-1 to 1, and which face: 1 the outer)."""
    k = np.array(P, float); L = spline(k, n=n); per = spline(k, per=40); e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(per, axis=0), axis=1))][::40]; o = np.linspace(0, e[-1], n)
    q = lambda v: np.interp(o, e, np.broadcast_to(np.array(v, float), (len(k),))); N = np.array(N, float); N = np.stack([q(N[:, i]) for i in range(3)], 1); H = np.maximum(q(h), 1e-4); T_ = np.maximum(q(t), 1e-4)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = N - T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); B = np.cross(T, N)
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); c, s = np.cos(a), np.sin(a); c, s = np.sign(c) * np.abs(c) ** (1.0), np.sign(s) * np.abs(s) ** (sq / 2)
    V = (L[:, None] + B[:, None] * (H[:, None] * c)[..., None] + N[:, None] * (T_[:, None] * s)[..., None]).reshape(-1, 3); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    return outward((V, F)), np.repeat(np.linspace(0, 1, n), seg), np.tile(c, n) * np.sign(1.0), np.tile(s, n)


def airy(u, c, s, up=1.0, light=LIGHT, air=AIR, shade=SHADE, deep=DEEP, lines=1.0, seed=0.0):
    """The colours of a band: pale along its upper edge, darker below, fine strokes of speed along it, its inner side deep."""
    c = c * up; C = ramp((c + 1) / 2, [(0.0, shade), (0.3, air), (0.62, air), (0.9, light), (1.0, light)])
    k = np.abs(np.sin(5.2 * c + 3.0 * u + seed)); C = mix(C, shade, smoothstep(0.32, 0.1, k) * smoothstep(0.03, 0.12, u) * smoothstep(1.0, 0.85, u) * 0.9 * lines)
    return mix(C, deep, smoothstep(0.1, -0.5, s) * 0.75)


def whorl(c, r, axis, wide=62, turns=1.9, sink=0.23, ridge=0.12, nu=84, nv=74, start=0.0, light=LIGHT, air=AIR, shade=SHADE, deep=DEEP, face=None):
    """A ball of air whose top runs in as a hollow swirl about axis: its shape, dense, and its colours."""
    c, r, t = np.array(c, float), np.array(r, float), unit(*axis); x = unit(*np.cross(t, (0, 1, 0.2))); y = np.cross(t, x); R = float(np.mean(r)); w0 = math.radians(wide); V, C = [], []
    a = np.linspace(0, 2 * math.pi, nu, endpoint=False); o = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y
    for i in range(nv):
        q = i / (nv - 1); f = 0.6
        if q < f:
            p = (q / f) ** 0.85; s = p * turns - a / (2 * math.pi) + start; e = math.sqrt(max(0.0, 1 - p ** 7)); g = np.cos(2 * math.pi * s) * min(1.0, 2.6 * p) * e
            P = o * R * math.sin(w0) * p + t * (R * math.cos(w0) - R * sink * (1 - p ** 3) + R * ridge * g[:, None]); K = ramp(0.5 + 0.5 * g, [(0, deep), (0.35, shade), (0.75, air), (1.0, light)]); K = mix(K, light, np.full(nu, smoothstep(0.86, 0.97, np.array([p]))[0]))
        else:
            th = w0 + (math.pi - w0) * (q - f) / (1 - f); P = o * R * math.sin(th) + t * R * math.cos(th); K = ramp(np.full(nu, math.degrees(th) / 180), [(wide / 180, light), (wide / 180 + 0.07, light), (wide / 180 + 0.13, air), (0.78, air), (1.0, shade)])
        V.append(c + P * (r / R)); C.append(K)
    V = np.vstack(V); F = [[i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j] for i in range(nv - 1) for j in range(nu)]
    return outward((V, F)), np.vstack(C)


def look(V, C):
    """A skin that takes for each of its points the colours of the nearest of a dense shape's."""
    K = KDTree(len(V))
    for i, v in enumerate(V.tolist()): K.insert(v, i)
    K.balance()
    def skin(P, _):
        o = np.zeros((len(P), 3))
        for i, p in enumerate(P.tolist()):
            f = K.find_n(p, 4); g = np.array([1 / (d + 1e-4) for _, _, d in f]); o[i] = (np.array([C[j] for _, j, _ in f]) * g[:, None]).sum(0) / g.sum()
        return o
    return skin


def leaf(base, tip, face, width, bend=0.15, fold=0.22, stem=0.18, thick=0.003, nv=15, nu=9, light=LEAFLT, green=LEAF, dark=LEAFDK, turn=0.0):
    """A leaf from its stalk's end to its tip, looking along face, arched by bend and folded on its rib; ribs in its green."""
    base, tip = np.array(base, float), np.array(tip, float); d = tip - base; L = np.linalg.norm(d); d = d / L; f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f)
    v = np.linspace(0, 1, nv); u = np.linspace(-1, 1, nu); g = np.maximum(np.sin(math.pi * np.clip(v, 0, 1) ** 0.82) ** 0.85, 0.02) * (1 - 0.12 * v); G, C = [], []
    for i in range(nv):
        c = base + d * L * v[i] + f * bend * L * (math.sin(math.pi * v[i]) - 0.35 * v[i] ** 2) + s * turn * L * math.sin(math.pi * v[i]); G.append(c + s * (u * g[i] * width / 2)[:, None] + f * (np.abs(u) * g[i] * width / 2 * fold)[:, None])
        k = np.tile(srgb(green), (nu, 1)); k = mix(k, light, (u > 0) * 0.55); r = np.abs(((v[i] * 4.6 - np.abs(u) * 0.9) % 1.0) - 0.5); k = mix(k, dark, smoothstep(0.16, 0.05, r) * 0.55 * (np.abs(u) > 0.1) * (np.abs(u) < 0.9)); k = mix(k, dark, smoothstep(0.2, 0.05, np.abs(u)) * 0.95); C.append(k)
    G = np.array(G); I = G - f * thick * 2 * np.clip(1.2 - np.abs(u), 0.1, 1)[None, :, None]; V = np.vstack([G.reshape(-1, 3), I.reshape(-1, 3)]); o = nu * nv; i = lambda a, b: a * nu + b; F = []
    for a in range(nv - 1):
        for b in range(nu - 1): F += [[i(a, b), i(a, b + 1), i(a + 1, b + 1), i(a + 1, b)], [o + i(a, b), o + i(a + 1, b), o + i(a + 1, b + 1), o + i(a, b + 1)]]
        F += [[i(a, 0), i(a + 1, 0), o + i(a + 1, 0), o + i(a, 0)], [i(a, nu - 1), o + i(a, nu - 1), o + i(a + 1, nu - 1), i(a + 1, nu - 1)]]
    for b in range(nu - 1): F += [[i(0, b), o + i(0, b), o + i(0, b + 1), i(0, b + 1)], [i(nv - 1, b), i(nv - 1, b + 1), o + i(nv - 1, b + 1), o + i(nv - 1, b)]]
    K = np.vstack([np.vstack(C)] * 2); K[o:] = mix(K[o:], dark, np.full(o, 0.3)); shapes = [outward((V, F))]; cols = [K]
    if stem:
        from sculptkit import tube
        S = tube([base + d * L * 0.06, base - d * L * stem * 0.5 + f * bend * L * -0.1, base - d * L * stem - f * bend * L * 0.3], [L * 0.02, L * 0.018, L * 0.024], seg=6, per=3); shapes.append(outward(S)); cols.append(np.tile(srgb(green), (len(S[0]), 1)))
    return m.join(shapes), np.vstack(cols)


def swirl(at, line, r, n=46, seg=10, up=1.0):
    """A curl of air: a round tail that thickens to its bend and rolls up; line: picture places."""
    P = [at(*p) for p in line]; k = len(P); return sweep(P, [NEAR] * k, [x * 1.0 for x in r], [x * 0.8 for x in r], seg=seg, sq=2.0, n=n)


# ==== Vantulet =======================================================================================================================
at = View(520, 867, 0.000694, 0.058)
HC, HR = at(503, 333, 0.0), (0.131, 0.126, 0.118)


def held(P):
    """What goes with the tail and what with the body: all above the loop is the body's."""
    g = smoothstep(0.17, 0.33, P[:, 2]); return {"tail": 1 - g, "body": g}


def vantulet(src, out):
    k = Kit(src, coat="leaf")
    hs, C = whorl(HC, HR, NEAR * 0.42 + RIGHT * 0.06 + np.array((0, 0, 0.93)), wide=50, sink=-0.16, ridge=0.075, turns=1.6, start=0.15); k.add("head", hs, AIR, "body")
    # the long breath: (picture's place, how near, which way its flat side looks as (right, near), half breadth)
    way = [((600, 280), -0.03, (0.5, -0.3), 0.02), ((655, 295), -0.03, (0.9, -0.2), 0.036), ((686, 380), -0.01, (1.0, 0.2), 0.052), ((694, 500), 0.02, (1.0, 0.4), 0.05), ((650, 598), 0.08, (0.6, 0.9), 0.047), ((560, 645), 0.105, (0.1, 1.0), 0.043), ((460, 635), 0.085, (-0.5, 0.9), 0.04), ((402, 585), 0.02, (-1.0, 0.2), 0.037),
           ((440, 545), -0.055, (-0.6, -0.9), 0.034), ((540, 545), -0.09, (0.1, -1.0), 0.034), ((640, 590), -0.055, (0.8, -0.7), 0.036), ((668, 640), 0.0, (1.0, 0.2), 0.036), ((615, 700), 0.045, (0.5, 0.9), 0.035), ((530, 735), 0.035, (0.0, 1.0), 0.029), ((484, 785), 0.012, (-0.2, 1.0), 0.021), ((499, 836), 0.0, (0, 1.0), 0.012), ((540, 862), 0.0, (0, 1.0), 0.005)]
    P = [at(x, y, d) for (x, y), d, _, _ in way]; N = [RIGHT * a + NEAR * b for _, _, (a, b), _ in way]; h = [q[3] for q in way]
    S, u, c, s = sweep(P, N, h, [min(0.018, x * 0.45) for x in h], n=150, seg=24); up = 1.0 if np.cross(P[6] - P[5], N[5])[2] > 0 else -1.0; k.add("breath", S, AIR, "body"); D = airy(u, c, s, up=up, seed=0.4); own = slice(8 * 24, None)
    def weigh(P, W, bi):
        q = held(P); W = np.zeros_like(W); W[:, bi["tail"]] = q["tail"]; W[:, bi["body"]] = q["body"]; return W
    k.weigh = weigh; m.build(k, look(np.vstack([hs[0], S[0][own]]), np.vstack([C, D[own]])), voxel=0.0052, smooth=2)
    # its arms, two small swirls
    for nm, line, r in (("armL", [(450, 410, 0.02), (372, 478, 0.045), (335, 496, 0.055), (287, 505, 0.06), (247, 480, 0.06), (252, 438, 0.06), (285, 432, 0.06), (297, 458, 0.06), (278, 470, 0.062)], [0.014, 0.016, 0.017, 0.0175, 0.017, 0.0155, 0.013, 0.01, 0.005]),
                        ("armR", [(550, 385, 0.05), (556, 475, 0.1), (540, 510, 0.118), (505, 522, 0.13), (469, 500, 0.135), (470, 465, 0.135), (500, 460, 0.135), (510, 484, 0.135), (494, 494, 0.137)], [0.012, 0.0155, 0.0175, 0.0175, 0.0165, 0.015, 0.0125, 0.0095, 0.005])):
        S, u, c, s = swirl(at, line, r); C = ramp((c * -1 + 1) / 2, [(0, SHADE), (0.35, AIR), (0.8, LIGHT), (1, LIGHT)]); C = mix(C, SHADE, smoothstep(0.75, 1.0, u) * 0.6); m.tint(k, nm, S, C, nm, surface="leaf", share=lambda P, nm=nm: (lambda g: {nm: g, "body": 1 - g})(smoothstep(0.105, 0.16, np.linalg.norm(P - HC, axis=1))))
    # the leaf caught in it
    S, C = leaf(at(716, 445, 0.075), at(576, 582, 0.135), NEAR * 0.8 + RIGHT * 0.55 + np.array((0, 0, 0.25)), 0.088, bend=0.1, stem=0.3); m.tint(k, "leaf", S, C, "body", surface="leaf")
    m.build(k, voxel=0.0054, name="air") if k.parts else None
    # the face: two dark ovals with a light in each, a round mouth that whistles
    place = lambda x, y: (at(x, y, 0.1), unit(*(at(x, y, 0.1) - HC)))
    E = [(place(464, 362)), (place(371, 357))]; E = [(m.steady(k, p, n, reach=0.0024), n) for p, n in E]
    def eye(a, b):
        C = np.tile(srgb(INK), (len(a), 1)); C = mix(C, SHEEN, smoothstep(0.62, 0.5, np.hypot(a / 0.9, (b + 0.62) / 0.55))); C = mix(C, INK, smoothstep(0.82, 0.92, np.hypot(a, b))); return mix(C, "#FFFFFF", smoothstep(1.08, 0.92, np.hypot((a - 0.12) / 0.36, (b - 0.42) / 0.3)))
    oval = lambda th: 1.0
    def lay(state):
        lay_eyes(k, state, E, (0.0128, 0.0205), [(math.cos(t), math.sin(t)) for t in np.linspace(0, 6.2832, 40, endpoint=False)], eye, "#CBE2EE", INK, rimwide=1.0, shut=1.2, line=0.12, rings=14, segs=48)
        p, n = place(406, 412); k.decal(p, n, (0.0092, 0.0135), lambda a, b: mix(mix(np.tile(srgb("#3B4A5C"), (len(a), 1)), "#5F7889", smoothstep(-0.1, -0.35, b)), INK, smoothstep(0.62, 0.74, np.hypot(a, b))), eps=0.0045, rings=10, segs=40)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    vantulet(*args())
