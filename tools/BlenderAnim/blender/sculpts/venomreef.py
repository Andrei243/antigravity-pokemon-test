# Venomreef (No. 2748 of our own, grown from Toxapex) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/venomreef.py -- <the export's Venomreef.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2748-Venomreef.jpg) and its three-view sheet: Toxapex grown into a
# reef. Three blistered blue domes stand on one another, two below and one above behind them, each hinged like a clam over
# a dark jaw with a rolled lip between, and out of the dark a row of slit yellow eyes looks; long crimson spines on every
# dome, barnacles, and under them all crab's legs in violet armour and tentacles with rows of suckers.
# Everything is measured in the model's own height. `Clam` is a dome and its jaw about any pole, with places on its skin.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, srgb, unit, spline, smoothstep, outward, sheet, frames, sibling, args

te = sibling("terrakhan")
Bird, ramp, cutout, lick, tone, so, states = te.Bird, te.ramp, te.cutout, te.lick, te.tone, te.so, te.states

DOME, DOMELT, DOMEDK = "#2A5576", "#437697", "#1D405C"
JAW, JAWDK, VIOLET, DEEP = "#24466A", "#1C2F4C", "#3E3158", "#0F0D15"
LIP, LIPLT = "#5F6E9C", "#8590B8"
SPINE = ("#A13A6B", "#C65C88", "#5A2549")
LEG, LEGU, TENT, UNDER, SUCK = ("#474780", "#6A70AC", "#2F2D54"), "#5B4068", "#2A5878", "#5F4468", "#9A7C9E"
BARN, BARNIN = "#93809F", "#7F6A8C"
LITE, SLIT, SHUTC = "#FFD944", "#C2391C", "#B08A34"


class Clam:
    """A dome over a jaw: c its middle, r its radius, pole where the dome looks, front where it opens. at(a, e, k): a degrees
    round the pole from the front, e degrees up from the hinge's plane toward the pole, k in radii."""

    def __init__(self, tag, c, r, pole, front, gape=15.0, squash=0.96):
        self.tag, self.c, self.r, self.gape, self.squash = tag, np.array(c, float), r, gape, squash; self.p = unit(*pole); f = np.array(front, float); self.f = unit(*(f - self.p * (f @ self.p))); self.x = np.cross(self.f, self.p)

    def at(self, a, e, k=1.0):
        a, e, k = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.radians(np.asarray(e, float)), np.asarray(k, float)); c = np.cos(e)
        return self.c + self.r * k[..., None] * ((np.sin(a) * c)[..., None] * self.x + (np.cos(a) * c)[..., None] * self.f + (np.sin(e) * self.squash)[..., None] * self.p)

    def edge(self, a, up=True):
        """How far from the hinge's plane the lip stands a degrees round: wide in front, shut behind."""
        A = np.abs((np.asarray(a, float) + 180) % 360 - 180); g = self.gape * np.interp(A, [0, 40, 80, 112, 180], [1, 0.92, 0.5, 0.12, 0.08]); return (g + 1.2 * np.sin(np.radians(a) * 5)) if up else -(g * 0.85 + 1.0 * np.sin(np.radians(a) * 4 + 1))

    def way(self, a, e):
        p = self.at(a, e, 1.0); return unit(*(self.at(a, e, 1.1) - p))

    def build(self, b, seed):
        rs = np.random.RandomState(seed); na, ne = 61, 15; a = np.linspace(0, 360, na)[:, None] + 180
        # the dark within, with the jaw and the dome over it
        b.add(self.tag + "core", ell(self.c, (self.r * 0.88,) * 3, sub=3), DEEP, "body", fuse=False)
        B = [(rs.uniform(0, 360), rs.uniform(18, 80), rs.uniform(0.1, 0.2)) for _ in range(16)]; D = np.array([self.at(q[0], q[1], 1.0) for q in B])
        def skin(up):
            v = np.linspace(0.02, 1, ne)[None]; e0 = self.edge(a, up); E = (90 - (90 - e0) * v) if up else (-90 + (90 + e0) * v); P = self.at(a, E, 1.0); K = 1.0 + 0.012 * np.sin(np.radians(a) * 7 + E / 9) * np.sin(np.radians(E) * 6) + 0.045 * smoothstep(0.86, 1.0, v)
            if not up:
                K = K - 0.035
            else:
                for q, w in zip(D, B):                                                                       # low swellings all over the dome
                    K = K + 0.035 * np.exp(-(np.linalg.norm(P - q, axis=2) / (self.r * w[2])) ** 2)
            return self.at(a, E, K), E, v
        for up, nm in ((True, "dome"), (False, "jaw")):
            G, E, v = skin(up); V, F = sheet(lambda s, t: G, na, ne, self.r * 0.07); n = na * ne; E = np.broadcast_to(E, (na, ne)); A = np.broadcast_to(a, (na, ne))
            if up:
                mot = 0.5 + 0.5 * np.sin(np.radians(A) * 5 + E / 11 + seed) * np.sin(E / 13 + 2 * np.cos(np.radians(A) * 2)); C = ramp(np.clip(0.25 + E / 120 + 0.3 * (mot - 0.5), 0, 1).ravel(), [(0, DOMEDK), (0.45, DOME), (1, DOMELT)])
            else:
                C = ramp(np.clip(-E / 75, 0, 1).ravel(), [(0, JAW), (0.35, JAWDK), (0.8, VIOLET), (1, VIOLET)])
            I = np.tile(srgb(DEEP), (n, 1)); far = lambda P: np.linalg.norm(P - self.c, axis=1).mean(); b.add(self.tag + nm, outward((V, F)), None, "body", tint=np.vstack([C, I] if far(V[:n]) > far(V[n:]) else [I, C]), fuse=False, surface="skin")
            # the lip: a roll of flesh along the edge
            q = np.linspace(0, 360, 56, endpoint=False); L = self.at(q, self.edge(q, up) + (1.5 if up else -1.5), 1.045 if up else 1.0); L = np.vstack([L, L[:1]]); R = self.r * (0.06 if up else 0.048) * (1 + 0.16 * np.sin(np.radians(np.append(q, 360)) * 9 + seed))
            V, F = tube(L, R, seg=8, per=1); b.add(self.tag + nm + "lip", outward((V, F)), None, "body", tint=tone(V, F, (LIP, LIPLT, "#434F78") if up else ("#3D5F86", "#5C82A8", "#27405F")), fuse=False, surface="skin")

    def spines(self, b, rows, seed):
        rs = np.random.RandomState(seed)
        for i, (a, e, L, w) in enumerate(rows):
            p, n = self.at(a, e, 0.97), self.way(a, e); d = unit(*(n + rs.uniform(-0.07, 0.07, 3) + np.array([0, 0, 0.08]))); x = unit(*np.cross(d, (0.3, 1, 0.2))); y = np.cross(d, x); bend = (x * rs.uniform(-0.05, 0.05) + y * rs.uniform(-0.05, 0.05)) * L
            P = [p + d * L] + [p + d * L * t + bend * math.sin(math.pi * max(t, 0)) + (x * math.cos(q) + y * math.sin(q)) * w * g for t, g in ((-0.15, 1.12), (0.02, 1.0), (0.45, 0.56)) for q in 2 * math.pi * np.arange(6) / 6 + i]
            V, F = hull(np.array(P), merge=4.0); t = np.clip((V - p) @ d / L, 0, 1)[:, None]; C = tone(V, F, SPINE) * (1.08 - 0.42 * t); b.add(f"{self.tag}spine{i}", (V, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="shell")
            b.add(f"{self.tag}root{i}", outward(ell(p + n * 0.004, np.array([1, 1, 1]) * w * 1.35, sub=1)), DOME, "body", fuse=False, surface="skin")

    def growths(self, b, cups, blisters):
        for i, (a, e, r) in enumerate(cups):
            p, n = self.at(a, e, 0.985), self.way(a, e); V, F = lathe(p, n, [(0, 0), (r, 0), (r * 0.9, r * 0.45), (r * 0.62, r * 0.95), (r * 0.42, r * 0.95), (r * 0.34, r * 0.6), (0, r * 0.55)], seg=10); h = np.clip((V - p) @ n / r, 0, 1); rad = np.linalg.norm(np.cross(V - p, n), axis=1)
            C = ramp(h, [(0, BARNIN), (0.5, BARN), (1, "#B7A2C0")]); C[(rad < r * 0.45) & (h < 0.8)] = srgb(BARNIN); b.add(f"{self.tag}cup{i}", (V, F), None, "body", tint=C, fuse=False, surface="shell")
        for i, (a, e, r) in enumerate(blisters):
            b.add(f"{self.tag}blister{i}", outward(ell(self.at(a, e, 0.995), (r,) * 3, sub=2)), ("#5A97B8", "#4C86AC", "#6D9A9E")[i % 3], "body", fuse=False, surface="skin")

    def eye(self, b, i, a, e, w, h, state, slant):
        """A slit eye in the dark: a degrees round, its size in radii; slant tilts it toward its neighbour like a scowl."""
        c, s = math.cos(math.radians(slant)), math.sin(math.radians(slant)); D = math.degrees(1.0) / 0.905
        at = lambda u, v, l: self.at(a + (np.ravel(u) * c - np.ravel(v) * s) * D, e + (np.ravel(u) * s + np.ravel(v) * c) * D, 0.905 + np.ravel(l) / self.r)
        O = [(-1.0, -0.1), (-0.55, 0.5), (0.05, 0.85), (0.6, 0.6), (1.0, 0.0), (0.55, -0.6), (0.0, -0.82), (-0.55, -0.6)]; O = [(x * w, y * h) for x, y in O]; add = lambda nm, P, l, col, glow=None: b.add(f"{self.tag}{nm}{i}", cutout(at, P, l, 0.02, 0.09), col, "body", fuse=False, **(dict(glow=glow) if glow else {}))
        if state in ("Open", "Fierce"):
            if state == "Fierce":
                O = [(x, min(y, h * 0.12 + 0.3 * x)) for x, y in O]
            add("eye", O, 0.004, LITE, (1.0, 0.8, 0.2)); k = 0.72 if state == "Open" else 0.5; add("slit", [(-0.12 * w, -0.1 * h), (0, k * h * (1 if state == "Open" else 0.2)), (0.14 * w, -0.1 * h), (0, -0.7 * h)], 0.0075, SLIT)
        else:
            L = {"Shut": [[(-w, 0.1 * h), (0, -0.4 * h), (w, 0.1 * h)]], "Smile": [[(-w, -0.3 * h), (0, 0.35 * h), (w, -0.3 * h)]], "Squeeze": [[(-w, 0.0), (0, 0.2 * h), (w, 0.6 * h)], [(-w, 0.0), (0, -0.2 * h), (w, -0.6 * h)]]}[state]
            for j, P in enumerate(L):
                add(f"lid{j}", so.stroke(P, h * 0.5), 0.004, SHUTC)


TOP = Clam("t", (0.0, 0.08, 0.685), 0.224, (0.0, 0.26, 0.96), (0, -1, 0.1), gape=16)
RIGHT = Clam("r", (0.214, -0.02, 0.418), 0.234, (0.64, 0.2, 0.74), (-0.32, -0.95, 0.2), gape=15)
LEFT = Clam("l", (-0.214, -0.02, 0.418), 0.234, (-0.64, 0.2, 0.74), (0.32, -0.95, 0.2), gape=15)
CLAMS = (TOP, RIGHT, LEFT)
# spines: degrees round the pole from the front, degrees up the dome, how long, how thick
TS = [(-62, 38, 0.13, 0.021), (-22, 34, 0.1, 0.02), (24, 36, 0.105, 0.02), (66, 34, 0.13, 0.021), (-45, 66, 0.17, 0.026), (12, 62, 0.16, 0.025), (58, 68, 0.17, 0.025), (105, 40, 0.13, 0.021), (-108, 42, 0.13, 0.021), (150, 62, 0.17, 0.026), (-140, 64, 0.16, 0.025), (150, 28, 0.12, 0.021), (-165, 36, 0.12, 0.021), (0, 87, 0.185, 0.027)]
LS = [(-50, 30, 0.09, 0.02), (-8, 36, 0.12, 0.022), (36, 28, 0.1, 0.02), (76, 26, 0.12, 0.021), (-60, 58, 0.14, 0.024), (8, 66, 0.17, 0.027), (62, 54, 0.16, 0.025), (110, 40, 0.15, 0.024), (-105, 34, 0.12, 0.021), (100, 70, 0.18, 0.027), (-120, 64, 0.15, 0.025), (165, 46, 0.15, 0.024), (-160, 30, 0.12, 0.021), (140, 20, 0.12, 0.021), (0, 88, 0.185, 0.028)]


def add_body(b):
    """What joins them: one dark mass under the two and behind the third."""
    b.add("trunk", ell((0, 0.03, 0.31), (0.25, 0.18, 0.155)), VIOLET, "body"); b.add("stem", ell((0, 0.09, 0.49), (0.18, 0.13, 0.17)), VIOLET, "body")
    b.add("hub", ell((0, 0.02, 0.19), (0.15, 0.13, 0.08)), VIOLET, "body")
    b.paint(lambda P: 0.85 * smoothstep(0.0, -0.1, P[:, 1]), JAWDK)


def limb_at(a, r, z):
    q = math.radians(a); return np.array([math.sin(q) * r, 0.02 - math.cos(q) * r, z])


def add_legs(b):
    # crab's legs in armour: a dark arm out to the knee, one great spined claw down to the ground
    for i, (a, bone, g) in enumerate(((36, "leg1", 1.12), (98, "leg3", 1.0), (-76, "leg7", 1.0))):
        o = limb_at(a, 1, 0) - limb_at(a, 0, 0); s = np.array([o[1], -o[0], 0]) * -1; K = limb_at(a, 0.35, 0.215 * g); b.add(f"thigh{i}", outward(tube([limb_at(a, 0.1, 0.215), limb_at(a, 0.24, 0.225), K - o * 0.01], [0.062, 0.056, 0.05], seg=14)), LEGU, bone, fuse=False, surface="shell")
        P = [K - o * 0.045 + (0, 0, 0.012), K + o * 0.012 + (0, 0, 0.026), K + o * 0.056 - (0, 0, 0.06 * g), K + o * 0.052 - (0, 0, 0.145 * g), limb_at(a, 0.374, 0.0)]; V, F = lick(P, np.array([0.036, 0.062, 0.066, 0.044, 0.003]) * g, s, 0.82); b.add(f"claw{i}", (V, F), None, bone, tint=tone(V, F, LEG), fuse=False, surface="shell")
        L = spline(P, n=11)
        for j, (k, c, l) in enumerate(((3, 0.0, 0.06), (5, 0.55, 0.045), (5, -0.55, 0.045), (7, 0.15, 0.036))):
            n = unit(*(o + s * c + (0, 0, 0.35))); p = L[k] + n * 0.045 * g * (1 if k < 7 else 0.8); V, F = hull(np.array([p + n * l + (0, 0, l * 0.35)] + [p - n * 0.015 + (s * math.cos(q) + np.array([0, 0, 1.0]) * math.sin(q)) * 0.019 for q in np.arange(5) * 2 * math.pi / 5])); b.add(f"thorn{i}{j}", (V, F), None, bone, tint=tone(V, F, SPINE if j == 0 else LEG), fuse=False, surface="shell")
    # tentacles that run out along the ground and curl, pale suckers beneath
    for i, (a, bone, R, w, turn) in enumerate(((-34, "leg8", [(0.08, 0.2), (0.16, 0.085), (0.27, 0.052), (0.38, 0.07), (0.425, 0.13), (0.375, 0.172), (0.325, 0.15)], 0.054, -10), (-8, "leg8", [(0.09, 0.19), (0.19, 0.075), (0.27, 0.047), (0.36, 0.045), (0.43, 0.052), (0.49, 0.085)], 0.05, -24), (12, "leg1", [(0.09, 0.19), (0.19, 0.08), (0.255, 0.05), (0.3, 0.07), (0.3, 0.12), (0.26, 0.125)], 0.05, 14),
                                             (150, "leg4", [(0.08, 0.2), (0.17, 0.08), (0.27, 0.05), (0.36, 0.055), (0.415, 0.105), (0.385, 0.155)], 0.052, 10), (-150, "leg5", [(0.08, 0.2), (0.17, 0.08), (0.27, 0.05), (0.36, 0.05), (0.43, 0.08), (0.45, 0.13), (0.41, 0.15)], 0.052, -10), (180, "leg4", [(0.08, 0.2), (0.16, 0.08), (0.24, 0.05), (0.32, 0.047), (0.38, 0.06)], 0.048, 14))):
        n = len(R); P = [limb_at(a + turn * j / (n - 1), r, z) for j, (r, z) in enumerate(R)]; L = spline(P, n=44); r = w * np.interp(np.linspace(0, 1, 44), [0, 0.3, 0.7, 1], [1.1, 0.95, 0.6, 0.2]); L[:, 2] = np.maximum(L[:, 2], r * 0.98); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); o = limb_at(a + turn / 2, 1, 0) - limb_at(a, 0, 0); s = unit(-o[1], o[0], 0)
        U = np.cross(T, s); U *= np.sign(U[14, 2]) or 1; V, F = tube(L, r, seg=14, per=1); near = np.argmin(((V[:, None] - L[None]) ** 2).sum(2), axis=1); h = ((V - L[near]) * U[near]).sum(1) / np.maximum(r[near], 1e-4)
        b.add(f"arm{i}", outward((V, F)), None, bone, tint=ramp(np.clip(h * 0.5 + 0.5, 0, 1), [(0, UNDER), (0.3, UNDER), (0.38, TENT), (0.8, "#2C6082"), (1, "#376E8F")]), fuse=False, surface="skin")
        for j, k in enumerate(range(13, 42, 4)):
            for g in (1, -1):
                q = unit(*(-U[k] * 0.62 + s * g * 0.78)); e = r[k] * 0.36
                if L[k][2] + q[2] * (r[k] + e * 0.4) < 0.0:
                    q = unit(*(s * g + (0, 0, -0.15)))
                b.add(f"sucker{i}{j}{g}", lathe(L[k] + q * r[k] * 0.93, q, [(0, 0), (e, 0), (e, e * 0.4), (e * 0.55, e * 0.45), (0, e * 0.2)], seg=8), SUCK, bone, fuse=False, surface="skin")


def venomreef(src, out):
    k = Kit(src, coat="skin"); b = Bird(k, 0.72)
    add_body(b); add_legs(b)
    for i, c in enumerate(CLAMS):
        c.build(b, 5 + i); m = 1 if c is not LEFT else -1
        c.spines(b, [(a * m, e, L, w) for a, e, L, w in (TS if c is TOP else LS)], 20 + i)
        c.growths(b, [(a * m, e, r) for a, e, r in (((-52, 21, 0.028), (-39, 27, 0.019), (64, 20, 0.024), (120, 14, 0.028), (-100, 16, 0.026)) if c is TOP else ((-30, 72, 0.026), (-70, 18, 0.024), (150, 12, 0.03), (14, -34, 0.028), (30, -46, 0.02), (-24, -52, 0.02)))],
                  [(a * m, e, r) for a, e, r in ((-12, 24, 0.012), (0, 48, 0.015), (12, 45, 0.011), (40, 50, 0.017), (48, 46, 0.012), (-70, 50, 0.016), (-78, 46, 0.012), (88, 52, 0.015), (125, 52, 0.017), (170, 48, 0.016), (-130, 40, 0.017), (52, 14, 0.014), (60, 15, 0.017), (68, 13, 0.013))])
    b.build(voxel=0.013, smooth=4, band=0.02, wband=0.05)
    def lay(state):
        for c, row in ((TOP, ((-34, 0.11, 0.085, -8), (-8, 0.16, 0.125, -10), (20, 0.16, 0.125, 10), (47, 0.11, 0.085, 8))), (RIGHT, ((-37, 0.11, 0.09, 8), (-13, 0.16, 0.12, 8), (13, 0.16, 0.12, 8), (44, 0.12, 0.09, 8))), (LEFT, ((37, 0.11, 0.09, -8), (13, 0.16, 0.12, -8), (-13, 0.16, 0.12, -8), (-44, 0.12, 0.09, -8)))):
            for i, (a, w, h, sl) in enumerate(row):
                c.eye(b, i, a, 0.5, w, h, state, sl)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    venomreef(*args())
