# Radaskon (Carpathia No. 10073), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/radaskon.py -- <the export's Radaskon.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10073-Radaskon.jpg) and its brief (CP-dex-2, "73. Radaskon: the stag
# beetle"): a jousting knight of the oak woods, a stag beetle up on its hind legs in a fighter's crouch. Two great antlers of
# dark iron with bronze tines rise from a riveted helm; under its bronze brow a cream face glowers, two hooks at the mouth;
# a cream breast and belly in pairs of plates; over the back the wing cases, three plates of polished chestnut one lapping
# the next, open at their edges; iron at the shoulders and on the forearms, dark brown legs with round knee caps and flared
# greaves, clawed hands held ready, jointed feelers.
#
# Laid out on its picture by chirpet.py's Page; every limb is a piece of its own, so that no clip draws a web of skin.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

ch = sibling("chirpet")
Page, Frame, mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.Page, ch.Frame, ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

CREAM, CREAML, CREAMD, SEAM, FACE = "#EBDAAA", "#FAF1D2", "#BC9D78", "#5A3E28", "#F0E4BE"
CASE, CASED, CASEL, TRIM, LINING = "#8A4323", "#5C2A18", "#D68E58", "#A2602F", "#2E1710"
IRON, IRONL, IROND, BRONZE, BRONZEL, RIVET = "#6A5E5A", "#A5978F", "#3D3432", "#A86B3C", "#D79A5E", "#B9B2AC"
LEG, LEGL, LEGD, CLAW, INK = "#5E4031", "#98705A", "#34211A", "#2B1C16", "#1C120E"
SLOPE = 0.6


def crisp(k, least=0.02):
    """Splits each square of the built mesh along the way its colours run, so that a slanting painted line stays a line and is not combed."""
    import bmesh
    me = k.ob.data; q = np.zeros(len(me.loops) * 4); me.color_attributes[0].data.foreach_get("color", q); i = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", i); C = np.zeros((len(me.vertices), 3)); C[i] = q.reshape(-1, 4)[:, :3]; b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table()
    for f in [f for f in b.faces if len(f.verts) == 4]:
        v = list(f.verts); p, q, r, s = (C[x.index] for x in v); ac, bd = ((p - r) ** 2).sum(), ((q - s) ** 2).sum()
        if max(ac, bd) > least ** 2:
            bmesh.utils.face_split(f, *((v[0], v[2]) if ac <= bd else (v[1], v[3])))
    b.to_mesh(me); b.free()


# ==== armour =====================================================================================================================
def banded(g, colours, lit=None, glint=IRONL):
    """A limb's colours: (from joint, colour) in turn along it, a streak of light down the side that faces the upper left."""
    def f(j, V):
        c = tone(colours[0][1], len(V))
        for a, k in colours[1:]:
            c = mix(c, k, smoothstep(a - 0.03, a + 0.03, j))
        if lit is not None:
            x, y, d = g.on(V); P = np.array(lit, float); L = curve([(p[0], p[1]) for p in lit], 41); c = mix(c, glint, 0.8 * inside(line_far(np.stack([x, y], 1), L) - 5, 5) * (d < np.interp(y, [y.min(), y.max()], [d.mean()] * 2)))
        return c
    return f


class Shell:
    """The wing cases: plates laid on a dome about a leaning line of the picture (px, py, radius), each lapping the next."""
    LINE = [(450, 346, 46), (464, 362, 96), (488, 396, 142), (520, 444, 182), (568, 520, 214), (622, 606, 214), (664, 690, 204), (700, 768, 174), (728, 826, 116), (742, 856, 60)]

    def __init__(self, g):
        self.g = g; S = spline([(a, b, r) for a, b, r in self.LINE], n=161); self.C = np.array([g.at(x, y, SLOPE * (x - 475) + 34) for x, y, _ in S]); self.r = S[:, 2] * g.U; self.s = np.linspace(0, 1, 161)
        T = np.gradient(self.C, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True); b = R_ * 0.72 + B_ * 0.46 + np.array((0, 0, 0.50)); B = b - self.T * (self.T @ b)[:, None]; self.B = B / np.linalg.norm(B, axis=1, keepdims=True); self.S = np.cross(self.T, self.B); self.S *= np.sign((self.S @ -B_).sum())

    def on(self, s, h, grow=1.0):
        q = [np.stack([np.interp(s, self.s, M[:, j]) for j in range(3)], -1) for M in (self.C, self.B, self.S)]; r = np.interp(s, self.s, self.r)[..., None] * (grow[..., None] if np.ndim(grow) else grow); h = np.radians(h)[..., None]
        return q[0] + r * (np.cos(h) * q[1] + 0.93 * np.sin(h) * q[2])

    def plate(self, name, s0, s1, wide, grow, split=False, nu=34, nv=62, far=122):
        g, k = self.g, self.g.k; L = np.linalg.norm(np.diff(self.C, axis=0), axis=1).sum() * (s1 - s0) / g.U
        def grid(u, v):
            m = 1 - 0.10 * np.abs(2 * u - 1) ** 7; return s0 + (s1 - s0) * u, m * (-far + (wide + far) * v)
        def at(u, v):
            s, h = grid(u, v); return self.on(s, h, grow + 0.045 * u ** 3 - 0.05 * np.clip(1 - u * 5, 0, 1) ** 2 + (0.02 * inside(5 - np.abs(h), 4) * -1 if split else 0))
        V, F = sheet(at, nu, nv, 13 * g.U); u, v = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")); s, h = grid(u, v); r = np.interp(s, self.s, self.r) / g.U
        e = np.minimum(np.minimum(u, 1 - u) * L, np.minimum(wide - h, h + far) * np.pi / 180 * r); c = tone(CASE, len(u)); c = mix(c, CASED, 0.75 * smoothstep(0.55, 1.0, u)); c = mix(c, CASED, 0.6 * smoothstep(60, 100, np.abs(h)))
        for h0, w in ((62, 7), (22, 8), (-46, 10)):                                       # the polish: a long light on either flank
            c = mix(c, CASEL, 0.9 * inside(np.hypot((h - h0) / w, (u - 0.45) / 0.34) - 1, 0.4))
        c = mix(c, TRIM, inside(e - 15, 2.5)); c = mix(c, LINING, inside(np.abs(e - 17) - 2.2, 1.8)); c = mix(c, LINING, inside(np.abs(h) * np.pi / 180 * r - 4.5, 2.5)) if split else c
        A, C2 = V[:len(u)], V[len(u):]; mid = np.stack([np.interp(s, self.s, self.C[:, j]) for j in range(3)], 1); first = np.linalg.norm(A - mid, axis=1).mean() > np.linalg.norm(C2 - mid, axis=1).mean(); dark = tone(LINING, len(u))
        tint(k, name, outward((V, F)), np.vstack([c, dark] if first else [dark, c]), "body", surface="shell")
        for i, (a, b) in enumerate(((0.16, 0.86), (0.84, 0.86), (0.16, -1.14), (0.84, -1.14))):
            p = self.on(np.array(s0 + (s1 - s0) * a), np.array(wide * b), grow + 0.045 * a ** 3 + 0.035); k.add(f"{name}rivet{i}", ell(p, (8 * g.U,) * 3, sub=2), RIVET, "body", fuse=False, surface="metal")


# ==== the helm ===================================================================================================================
PHI = [(0, 38), (20, 55), (36, 50), (58, 56), (84, 64), (108, 64), (124, 60), (130, 74), (142, 104), (180, 112)]        # round the face from its top: how far off its middle the helm begins


def helm(F, size=1.1):
    edge = lambda p: np.interp(np.abs(p), [a for a, _ in PHI], [b for _, b in PHI])
    def ball(phi, th, r):
        d = np.stack([np.sin(th) * np.sin(phi), -np.cos(th), np.sin(th) * np.cos(phi)], -1); return d * np.array((1.0, 0.98, 0.95)) * r + np.array((0, 0.03, 0.03))
    def dome(u, v):
        p = np.pi * (2 * u - 1); a = np.radians(edge(np.degrees(p))); return ball(p, a + (np.pi * 0.995 - a) * v, size)
    nu, nv = 91, 22; V, Q = sheet(dome, nu, nv, 0.07); u, v = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")); p = 360 * u - 180
    c = tone(IRON, len(u)); P = dome(u, v); c = mix(c, IRONL, 0.95 * inside(np.hypot((P[:, 0] + 0.36) / 0.24, (P[:, 2] - 0.86) / 0.16) - 1, 0.4) * (P[:, 1] < 0.1)); c = mix(c, IROND, 0.6 * smoothstep(0.1, -0.7, P[:, 2])); c = mix(c, BRONZE, inside(np.abs(P[:, 0]) - 0.075, 0.03) * (P[:, 2] > 0) * (P[:, 1] < 0.55)); c = mix(c, IROND, inside(np.abs(np.abs(P[:, 0]) - 0.115) - 0.02, 0.02) * (P[:, 2] > 0) * (P[:, 1] < 0.55))
    F.add("helm", outward((V, Q)), IRON, fuse=False, surface="metal"); part = F.k.parts[-1]; part["tint"], part["share"] = np.vstack([c, c]), None
    def rim(u, v):
        p = np.radians(-129 + 258 * u); a = np.radians(edge(np.degrees(p)) - 3 + 13 * v); return ball(p, a, size + 0.055)
    V, Q = sheet(rim, 97, 5, 0.09); w = np.tile(np.linspace(0, 1, 5), 97); c = mix(tone(BRONZE, len(w)), BRONZEL, inside(np.abs(w - 0.5) - 0.13, 0.12)); F.add("rim", outward((V, Q)), BRONZE, fuse=False, surface="metal"); part = F.k.parts[-1]; part["tint"], part["share"] = np.vstack([c, c]), None
    for i, (a, b) in enumerate(((40, 72), (-40, 72), (92, 88), (-92, 88), (66, 104), (-66, 104))):
        F.add(f"helmrivet{i}", ell(ball(math.radians(a), math.radians(b), size + 0.05), (0.06,) * 3, sub=2), RIVET, fuse=False, surface="metal")


# ==== the antlers ================================================================================================================
NEAR = ([(424, 372, 21), (424, 330, 20), (424, 285, 24), (412, 232, 24), (394, 180, 22), (362, 128, 20), (326, 78, 13), (300, 54, 7), (276, 37, 1.5)],
        ([(410, 250, 14), (376, 246, 13), (350, 228, 9), (331, 206, 1.5)], [(434, 272, 14), (460, 258, 13), (474, 238, 9), (474, 212, 1.5)], [(398, 172, 14), (420, 154, 13), (428, 128, 9), (414, 94, 1.5)], [(362, 134, 14), (324, 136, 12), (296, 124, 8), (276, 107, 1.5)]))
FAR = ([(322, 372, 18), (290, 342, 18), (246, 326, 21), (206, 300, 22), (184, 262, 21), (172, 212, 19), (166, 158, 17), (174, 106, 12), (184, 78, 7), (197, 53, 1.5)],
       ([(208, 316, 14), (170, 312, 12), (144, 290, 9), (126, 260, 1.5)], [(246, 318, 12), (266, 308, 11), (274, 290, 8), (265, 262, 1.5)], [(180, 248, 12), (204, 240, 11), (216, 226, 7), (224, 205, 1.5)], [(170, 208, 13), (144, 190, 11), (132, 166, 8), (127, 134, 1.5)], [(168, 154, 12), (192, 150, 10), (204, 142, 7), (211, 125, 1.5)]))


def antler(g, tag, trunk, tines, d, lean, share):
    y0 = trunk[0][1]; w = lambda P: [(x, y, d + lean * (y0 - y), r * 1.28) for x, y, r in P]; n = len(trunk) - 1
    iron = lambda j, V, a, b: mix(mix(mix(tone(IRON, len(V)), IRONL, 0.45 * smoothstep(0.2, 1.0, np.sin(V[:, 2] * 31) * np.sin(V[:, 0] * 23 + 1))), BRONZE, smoothstep(a, a + 0.12, j)), BRONZEL, smoothstep(b, b + 0.8, j))
    g.rod(f"antler{tag}", w(trunk), lambda j, V: iron(j, V, n - 2.55, n - 1.4), "head", seg=12, per=5, soft=3, share=share, squash=0.8, surface="metal")
    for i, P in enumerate(tines):
        g.rod(f"tine{tag}{i}", w(P), lambda j, V: iron(j, V, 1.25, 1.9), "head", seg=10, per=5, soft=2, share=share, squash=0.8, surface="metal")


def radaskon(src, out):
    k = Kit(src, coat="shell"); U = 0.00182; g = Page(k, U, 475, 984); at = g.at; mid = lambda x: SLOPE * (x - 475); V = 6.2 * U
    # ---- the trunk: a cream egg leaning back, the gorget and the neck over it
    F = Frame(k, at(396, 440, mid(396) - 62), 97 * U, yaw=10, pitch=-3)
    F.add("head", ell((0, 0, 0), (0.98, 0.94, 0.92), sub=5), FACE); F.add("muzzle", ell((0, -0.5, -0.42), (0.72, 0.58, 0.46)), FACE)
    up = unit(*(R_ * 0.83 + np.array((0, 0, 0.55)))); B = [(462, 536, 96), (490, 572, 136), (522, 620, 158), (558, 676, 169), (590, 726, 166), (612, 764, 148), (628, 792, 114)]
    g.barrel("belly", [(x, y, mid(x) - 8, r * 0.98, r, r) for x, y, r in B], CREAM, "body", ref=up, seg=36); g.barrel("back", [(x + 46, y - 26, mid(x) + 64, r * 0.92, r * 0.94, r * 0.94) for x, y, r in B[1:]], LEGD, "body", ref=up, seg=30); g.barrel("nape", [(470, 410, mid(470) + 44, 84, 74, 80), (510, 470, mid(510) + 56, 124, 118, 120), (548, 540, mid(548) + 60, 140, 140, 140)], CASED, "body", ref=up, seg=28); g.barrel("gorget", [(424, 498, mid(424) - 18, 62, 58, 60), (446, 526, mid(446) - 14, 88, 78, 92), (470, 552, mid(470) - 2, 104, 84, 104)], IRON, "body", ref=up)
    nod = lambda P: {"head": np.full(len(P), 1.0)}
    # ---- the face: hooks at the mouth, a crease over the snout
    D_ = np.arange(-320, 120, 1.0)
    def skin_at(x, y):                                                          # how deep the muzzle's surface lies under a point of the picture
        h = F.back(np.array([at(x, y, d) for d in D_])); i = np.nonzero((((h - (0, -0.5, -0.42)) / (0.72, 0.58, 0.46)) ** 2).sum(1) < 1)[0]; return D_[i[0]] if len(i) else None
    for tag, P, d in (("R", [(388, 494, 11), (386, 512, 15), (368, 524, 13), (352, 528, 8), (339, 536, 1.5)], mid(380) - 158), ("L", [(326, 488, 11), (306, 500, 14), (294, 516, 12), (297, 530, 7), (307, 540, 1.5)], mid(300) - 98)):
        q = skin_at(P[0][0], P[0][1]); d = q + 2 if q is not None else d; g.rod(f"hook{tag}", [(x, y, d - 5 * (i > 0) - 4 * (i > 1), r) for i, (x, y, r) in enumerate(P)], lambda j, V_: mix(tone(LEGD, len(V_)), CLAW, smoothstep(2, 3.6, j)), "head", seg=11, per=5, soft=2, share=nod)
    F.patch((0.0, -0.98, -0.16), (0, -1, -0.05), (0.26, 0.09), lambda u, v: np.where(((np.abs(v - (0.5 - 0.9 * u * u)) < 0.3) & (np.abs(u) < 0.92))[:, None], srgb(CREAMD), srgb(FACE)), eps=0.004, rings=10, segs=48)
    # ---- the antlers and the feelers
    antler(g, "R", *NEAR, mid(424) - 62, 0.10, nod); antler(g, "L", *FAR, mid(322) + 2, 0.10, nod)
    for tag, L, d in (("R", [(500, 330), (520, 292), (556, 256), (604, 228), (662, 212), (708, 216), (742, 232)], 40), ("L", [(384, 330), (398, 284), (430, 238), (476, 208), (520, 198), (566, 214)], 74)):
        P = curve(L, 9); g.rod(f"feeler{tag}", [q for i in range(8) for q in ((*(P[i] + (P[i + 1] - P[i]) * 0.04), d, 6.5 - 0.35 * i), (*(P[i] + (P[i + 1] - P[i]) * 0.94), d, 10.5 - 0.75 * i))], lambda j, V_: mix(tone(LEG, len(V_)), LEGD, 0.8 * inside(np.abs(j % 2 - 1.5) - 0.3, 0.1)), "body", seg=9, per=2, soft=0)
    helm(F)
    # ---- the wing cases
    S = Shell(g); S.plate("caseC", 0.52, 0.985, 92, 0.965, split=True, nu=42, nv=56); S.plate("caseB", 0.28, 0.58, 96, 1.0, nu=32, nv=56); S.plate("caseA", 0.0, 0.325, 104, 1.03, nu=32, nv=56)
    # ---- the arms: an iron pauldron in three lames, a brown upper arm, a gauntlet with a flared elbow, a clawed hand
    hold = lambda b, w: (lambda P: {b: np.full(len(P), w), "body": np.full(len(P), 1 - w)})
    def arm(tag, bone, S0, E, W, H, d, claws, thumb, flare, spurs, big=1.0):
        s, e, w, h = (np.array(p, float) for p in (S0, E, W, H)); ds, de, dw, dh = d; hs = hold(bone, 0.8); L = lambda p, q, t: tuple(p + (q - p) * t); T = lambda a, b, t: a + (b - a) * t
        g.rod(f"upper{tag}", [(*L(s, e, 0.15), T(ds, de, 0.15), 36 * big), (*L(s, e, 0.6), T(ds, de, 0.6), 35 * big), (*L(s, e, 1.0), de, 31 * big)], banded(g, [(0, LEG), (1.72, LEGD)]), "body", seg=16, per=6, share=hs)
        g.rod(f"pauldron{tag}", [(*L(s, e, -0.38), T(ds, de, -0.38) + 4, 30 * big), (*L(s, e, -0.16), T(ds, de, -0.16), 54 * big), (*L(s, e, 0.10), T(ds, de, 0.10), 60 * big), (*L(s, e, 0.12), T(ds, de, 0.12), 52 * big), (*L(s, e, 0.34), T(ds, de, 0.34), 57 * big), (*L(s, e, 0.36), T(ds, de, 0.36), 49 * big), (*L(s, e, 0.56), T(ds, de, 0.56), 53 * big), (*L(s, e, 0.60), T(ds, de, 0.60), 42 * big)],
              lambda j, V_: mix(mix(mix(tone(IRON, len(V_)), IRONL, 0.85 * inside(np.abs(((V_ - at(*s, ds)) @ R_) / U / big + 20) - 9, 7) * inside(np.abs(j - 1.3) - 0.7, 0.3)), IROND, 0.9 * np.maximum(inside(np.abs(j - 2.75) - 0.2, 0.1), inside(np.abs(j - 4.75) - 0.2, 0.1))), BRONZE, inside(np.abs(j - 5.85) - 0.3, 0.12)), "body", seg=20, per=4, soft=0, share=hs, surface="metal")
        a = L(e, w, -0.12); g.rod(f"gauntlet{tag}", [(*a, de - 6, 34 * big), (*L(e, w, 0.0), de - 4, 47 * big), (*L(e, w, 0.42), T(de, dw, 0.42), 42 * big), (*L(e, w, 0.45), T(de, dw, 0.45), 38 * big), (*L(e, w, 0.94), T(de, dw, 0.94), 33 * big), (*L(e, w, 0.96), T(de, dw, 0.96), 38 * big), (*L(e, w, 1.10), T(de, dw, 1.1), 37 * big), (*L(e, w, 1.13), T(de, dw, 1.13), 28 * big)],
              lambda j, V_: mix(mix(mix(tone(IRON, len(V_)), IRONL, 0.85 * inside(np.abs(((V_ - at(*e, de)) @ R_ * 0.75 - (V_ - at(*e, de))[:, 2] * 0.66) / U + 14) - 7, 6) * (j > 0.8) * (j < 4.0)), BRONZE, np.maximum(inside(np.abs(j - 0.95) - 0.22, 0.1), inside(np.abs(j - 5.5) - 0.62, 0.1))), IROND, 0.9 * inside(np.abs(j - 2.5) - 0.3, 0.1)), "body", seg=18, per=4, soft=0, share=hs, surface="metal")
        f = np.array(flare, float); g.rod(f"flare{tag}", [(*L(e, f, 0.0), de, 34 * big), (*L(e, f, 0.5), de - 2, 26 * big), (*f, de, 2)], lambda j, V_: mix(tone(IRON, len(V_)), BRONZE, 0.0 * j + inside(1.7 - j, 0.1)), "body", seg=12, per=5, soft=2, share=hs, surface="metal")
        for i, (p, q) in enumerate(spurs):
            g.rod(f"spur{tag}{i}", [(*p, T(de, dw, 0.5), 13 * big), (*q, T(de, dw, 0.5), 1.5)], IRONL, "body", seg=8, per=3, soft=0, share=hs, surface="metal")
        g.rod(f"hand{tag}", [(*L(w, h, 0.0), dw, 26 * big), (*L(w, h, 0.5), T(dw, dh, 0.5), 34 * big), (*h, dh, 30 * big)], banded(g, [(0, IRON), (0.75, LEG)]), "body", seg=14, per=5, share=hs)
        for i, (p, q, z) in enumerate(list(claws) + [thumb]):
            m = (np.array(p, float) + q) / 2; g.rod(f"claw{tag}{i}", [(*p, dh - z, 15 * big), (m[0] - (q[1] - p[1]) * 0.10, m[1] + (q[0] - p[0]) * 0.10, dh - z - 6, 14 * big), (*(np.array(q) * 0.86 + m * 0.14), dh - z - 4, 8 * big), (*q, dh - z, 1.5)], lambda j, V_: mix(tone(LEG, len(V_)), CLAW, smoothstep(1.0, 1.25, j)), "body", seg=9, per=5, soft=2, share=hs)
    arm("R", "armR", (574, 498), (622, 596), (566, 676), (524, 708), (-92, -150, -186, -196), [((500, 706), (487, 744), 20), ((518, 722), (506, 756), 30), ((544, 724), (536, 758), 22)], ((512, 690), (488, 712), -6), (682, 540), (((644, 626), (684, 624)), ((618, 664), (648, 674))), big=1.1)
    arm("L", "armL", (362, 540), (300, 594), (254, 672), (250, 702), (10, -20, -44, -52), [((232, 712), (222, 744), 16), ((248, 722), (243, 758), 24), ((264, 720), (263, 756), 14)], ((272, 700), (284, 732), 0), (286, 552), (((268, 604), (232, 596)), ((250, 640), (222, 640))), big=1.0)
    # ---- the legs: a round thigh, a knee cap, a flared greave, a foot of two great claws
    def leg(tag, bone, hip, knee, ankle, foot, d, toes, back, big=1.0):
        h, n, a, f = (np.array(p, float) for p in (hip, knee, ankle, foot)); dh, dk, da, df = d; hs = hold(bone, 0.85); L = lambda p, q, t: tuple(p + (q - p) * t); T = lambda p, q, t: p + (q - p) * t
        lit = lambda c, p: (lambda j, V_: mix(c(j, V_), LEGL, 0.8 * inside(np.abs(((V_ - at(*p)) @ R_) / U + 16) - 7, 7) * ((V_ - at(*p)) @ B_ < 0)))
        g.rod(f"thigh{tag}", [(*L(h, n, -0.05), dh, 44 * big), (*L(h, n, 0.3), T(dh, dk, 0.3), 60 * big), (*L(h, n, 0.62), T(dh, dk, 0.62), 57 * big), (*L(h, n, 0.95), T(dh, dk, 0.95), 41 * big)], lit(banded(g, [(0, LEG), (2.45, LEGD)]), (*L(h, n, 0.4), dh)), "body", seg=20, per=6, soft=3, share=hs)
        p = at(*n, dk - 14); g.rod(f"knee{tag}", [(n[0], n[1] - 28 * big, dk - 18, 30 * big), (*n, dk - 28, 50 * big), (n[0], n[1] + 28 * big, dk - 18, 32 * big)], lit(lambda j, V_: mix(tone(LEG, len(V_)), LEGD, 0.9 * inside(np.minimum(j, 2 - j) - 0.30, 0.12)), (*n, dk - 14)), "body", seg=18, per=6, soft=3, share=hs)
        g.rod(f"shin{tag}", [(*L(n, a, 0.12), T(dk, da, 0.12), 40 * big), (*L(n, a, 0.32), T(dk, da, 0.32), 48 * big), (*L(n, a, 0.66), T(dk, da, 0.66), 37 * big), (*L(n, a, 0.97), T(dk, da, 0.97), 50 * big), (*L(n, a, 1.0), da, 38 * big)], lit(lambda j, V_: mix(tone(LEG, len(V_)), LEGD, 0.9 * np.maximum(inside(np.abs(j - 0.5) - 0.12, 0.08), inside(np.abs(j - 2.62) - 0.09, 0.08))), (*L(n, a, 0.5), da)), "body", seg=20, per=6, soft=1, share=hs)
        for i, (p, q) in enumerate(back):
            g.rod(f"thorn{tag}{i}", [(*p, da + 6, 14 * big), (*q, da + 10, 1.5)], LEGD, "body", seg=8, per=3, soft=0, share=hs)
        g.rod(f"foot{tag}", [(*L(a, f, -0.2), da + 14, 32 * big), (*L(a, f, 0.5), T(da, df, 0.5), 40 * big), (*f, df, 33 * big)], banded(g, [(0, LEG), (1.05, LEGD), (1.2, LEG)]), "body", seg=16, per=5, share=hs)
        for i, (p, q, z) in enumerate(toes):
            m = (np.array(p, float) + q) / 2; g.rod(f"toe{tag}{i}", [(*p, df - z * 0.4, 20 * big), (m[0], m[1] - 7, df - z * 0.7, 18 * big), (*q, df - z, 2)], lambda j, V_: mix(tone(LEG, len(V_)), CLAW, smoothstep(0.75, 1.0, j)), "body", seg=11, per=6, soft=2, share=hs)
    leg("R", "legR", (644, 716), (684, 806), (706, 912), (714, 944), (-96, -132, -104, -120), [((694, 948), (686, 984), 46), ((732, 948), (752, 984), 40), ((712, 950), (718, 985), 58)], (((740, 858), (768, 868)), ((742, 892), (768, 906))), big=1.1)
    leg("L", "legL", (440, 742), (362, 818), (398, 916), (372, 950), (18, -14, 6, -14), [((348, 954), (298, 983), 20), ((364, 960), (322, 985), 46), ((338, 950), (292, 972), 0)], (((426, 872), (452, 878)), ((430, 902), (454, 914))), big=1.04)

    M = curve([(418, 566), (430, 604), (444, 646), (460, 690), (482, 738), (512, 788), (560, 834)], 61); A = np.array(((462, 536), (650, 830)), float); D = (A[1] - A[0]) / np.linalg.norm(A[1] - A[0])
    def skin(P, C0):
        x, y, d = g.on(P); c = np.array(C0); cream = srgb(CREAM); bel = np.clip(1 - np.abs(c - cream).max(1) / 0.10, 0, 1); q = np.stack([x, y], 1); s = (q - A[0]) @ D; w = (q - A[0]) @ np.array((D[1], -D[0])); front = d < mid(x) + 60
        m = line_far(q, M); off = np.where(x > np.interp(y, M[:, 1], M[:, 0]), m, m * 1.0)
        c = mix(c, CREAMD, 0.85 * bel * smoothstep(20, 118, w + 0.25 * (d - mid(x)) + 0.35 * (s - 190))); e = s + 0.30 * np.minimum(off, 170) - 0.0006 * off * off + 14; f = (e / 54.0) % 1
        c = mix(c, CREAML, 0.8 * bel * front * inside(np.hypot((f - 0.42) / 0.2, (np.abs(off - 44)) / 30) - 1, 0.7) * smoothstep(290, 150, s)); c = mix(c, SEAM, bel * front * inside(np.minimum(f, 1 - f) * 54 - 3.4, 3.4)); c = mix(c, SEAM, 0.9 * bel * front * inside(m - 3.2, 3.4))
        iron = 1 - np.clip(np.abs(c - srgb(IRON)).max(1) / 0.05, 0, 1); hd = np.linalg.norm(F.back(P) - (0, -0.34, -0.08), axis=1) < 1.16
        v = y - 548 - 30 * np.clip(1 - np.abs(x - 420) / 58, 0, 1) - 0.10 * (x - 420) * (x > 420); g_ = (~hd) * front * inside(v, 3.0) * (y > 420); c = mix(c, IRON, g_); c = mix(c, IROND, g_ * inside(np.abs(v + 9) - 2.4, 2.2)); c = mix(c, LEGD, g_ * smoothstep(516, 508, y - 0.12 * (x - 420)))
        c = mix(c, LEGD, (~hd) * (~front) * 1.0); h = F.back(P); return mix(c, CREAMD, 0.6 * hd * smoothstep(-0.45, -0.95, h[:, 2]))
    def weigh(P, W, bone):                                                       # the whole face nods, chin and all: the neck does the stretching
        h = F.back(P); w = np.maximum(W[:, bone["head"]] / W.sum(1), inside(np.linalg.norm(h - (0, -0.22, -0.14), axis=1) - 0.98, 0.14)); X = np.zeros_like(W); X[:, bone["head"]] = w; X[:, bone["body"]] = 1 - w; return X
    k.weigh = weigh; build(k, skin, voxel=V, smooth=3, band=0.008, wband=0.04); crisp(k)
    GLOWER = [(-1.0, -0.12), (-0.5, 0.12), (0.1, 0.42), (0.7, 0.72), (1.02, 0.86), (1.06, 0.3), (0.9, -0.35), (0.5, -0.82), (-0.05, -0.96), (-0.6, -0.76), (-0.92, -0.44)]
    def look(u, v):
        c = tone("#FFFDF4", len(u)); r = np.hypot((u + 0.1) / 0.6, (v + 0.1) / 0.72); c = mix(c, "#5B3A22", inside(r - 1, 0.08)); c = mix(c, INK, inside(r - 0.52, 0.08)); c = mix(c, INK, inside(-(v - (0.17 + 0.60 * u)) , 0.05)); c[np.hypot(u - 0.12, v - 0.14) < 0.15] = srgb("#FFFFFF"); return c
    ch.eyes(k, F, (0.5, -0.86, 0.12), (0.5, -0.86, 0.1), (0.36, 0.34), GLOWER, look, FACE, INK, rim=INK, lift=0.0064, line=0.15, rimwide=1.15, shut=1.0, rings=16, segs=48); k.export(out)


if __name__ == "__main__":
    radaskon(*args())
