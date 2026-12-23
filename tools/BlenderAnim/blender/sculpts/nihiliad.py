# Nihiliad (No. 2793 of our own, from Nihilego) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nihiliad.py -- <the export's Nihiliad.glb> <out.glb>
#
# From its drawing: Nihilego grown into a stone-crowned medusa. Its hood is folded into a crown of three lobes of glass, blue
# at the edge, violet and teal within, a magenta core lit in the middle of each, larger in the middle one; a ridge of dark
# broken rock climbs each lobe from its foot over its top and down its back, with a cut crystal at the peak. Under it a dark
# violet stalk parts into eight tentacles that arch out and hang, studded with lit violet beads, their outer ends armoured in
# rock and crystal, each ending in long pale crystal points. No face, as its forebear has none.
# The skeleton: root, body (0, 0, 0.584) alone. The export hovers, 0.097 to 0.892.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, hull, ell, srgb, unit, spline, smoothstep, outward, sibling, args
gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
Limb = sibling("anomalorex").Limb
steady = sibling("tripluma").steady
_reg = sibling("regimonolith")
boulder, faced = _reg.boulder, _reg.faced

TEAL, BLUE, VIOLET, DEEP = "#74CDE0", "#4068B2", "#755FBC", "#26265C"
CORE, CORE2, SHEEN = "#F77CF4", "#C95AE6", "#E4F6FF"
STALK, TENT, TENT2, TIP = "#33285A", "#4C3878", "#6C5698", "#77709F"
BEAD, ROCKS = "#CF7CF2", ("#777A8C", "#4A4A58", "#2C2B38")
CRYSTAL, POINT = ("#C9B4F2", "#8E6CC8", "#5B4490"), ("#DCE4FA", "#A99CDC", "#7862B0")


def shard(p, d, L, w, tones, seed, up=(0.3, -0.8, 0.5), cut=0.72):
    """A cut crystal from p along d: a six-sided stone, widest past its middle, drawn to a point."""
    d = unit(*d); x = unit(*np.cross(d, up)); y = np.cross(d, x); rs = np.random.RandomState(seed); P = [p + d * L]
    for t, r in ((0.0, 0.62), (cut * 0.6, 1.0), (cut, 0.72)):
        P += [p + d * L * t + (x * math.cos(a) + y * math.sin(a) * 0.8) * w * r * rs.uniform(0.88, 1.1) for a in np.arange(6) * math.pi / 3 + 0.3]
    V, F = hull(P, merge=4); return (V, F), faced(V, F, tones, seed, 0.06)


class Lobe:
    """One lobe of the crown: a glass egg from its foot to its top, a degrees round it from straight ahead."""

    def __init__(self, foot, top, w, deep, look=(0, -1, 0)):
        foot, top = np.array(foot, float), np.array(top, float); self.H = np.linalg.norm(top - foot); self.w = w
        self.r = [0.2, 0.5, 0.76, 0.94, 1.0, 0.97, 0.84, 0.58, 0.05]
        self.L = Limb([foot + (top - foot) * t for t in np.linspace(0, 1, 9)], [deep * q for q in self.r], [w * q for q in self.r], look)

    def at(self, a, t, lift=0.0):
        return self.L.at(a, t, lift)

    def plane(self, a0, t0):
        """Places in metres about the point a0, t0: u round toward +X, v up."""
        return lambda u, v, l: self.L.at(a0 + np.degrees(np.asarray(u) / self.w), t0 + np.asarray(v) / self.H, l)


def add_lobe(b, name, L, core, ridge, seed, sheen=44):
    nt, na = 44, 52; V, F = L.L.solid(0.0, 1.0, nt, na)
    t = np.r_[np.repeat(np.linspace(0, 1, nt), na), 0, 1]; a = np.r_[np.tile(np.linspace(0, 2 * math.pi, na, endpoint=False), nt), 0, 0]
    # The glass: dark at its foot, violet round the core, teal and blue streaks that bow with its sides
    C = ramp(t, [(0, DEEP), (0.16, "#3A3E86"), (0.42, VIOLET), (0.72, "#5870C2"), (0.94, "#4860AC"), (1, BLUE)])
    f = 0.5 + 0.5 * np.sin(3 * a + 5.5 * t + seed) * np.sin(2.2 * math.pi * t + 0.8 * np.cos(a)); s = smoothstep(0.55, 0.85, f) * smoothstep(0.18, 0.4, t) * (1 - smoothstep(0.88, 1, t))
    C = C * (1 - 0.8 * s[:, None]) + srgb(TEAL) * 0.8 * s[:, None]
    e = np.exp(-((np.abs(np.sin(a)) - 1) / 0.05) ** 2) * smoothstep(0.1, 0.3, t); C = C * (1 - 0.55 * e[:, None]) + srgb(BLUE) * 0.55 * e[:, None]
    b.add(name, (V, F), None, "body", tint=C, fuse=False, surface="shell")
    # The core seen through it: the same lit bulb on the front and on the back, with its stalk
    for k, (a0, t0, R) in enumerate(core):
        at = L.plane(a0, t0)
        O = [(R * math.sin(q), R * math.cos(q)) for q in np.linspace(-2.6, 2.6, 26)] + [(0.32 * R, -1.45 * R), (0.5 * R, -1.95 * R), (-0.5 * R, -1.95 * R), (-0.32 * R, -1.45 * R)]
        halo = [(1.28 * u, 1.24 * v) for u, v in O]
        P, G = cutout(at, halo, 0.0022, 0.006, R * 0.4); b.add(f"{name}halo{k}", (P, G), "#A878DC", "body", fuse=False, surface="shell")
        P, G = cutout(at, O, 0.0052, 0.006, R * 0.3); c = np.array(at([0.0], [0.0], [0.005])[0]); d = np.linalg.norm(P - c, axis=1) / R
        b.add(f"{name}core{k}", (P, G), None, "body", tint=ramp(d, [(0, "#FFB4FA"), (0.45, CORE), (1.0, CORE2), (2.0, "#8A48C0")]), fuse=False, glow=(0.75, 0.25, 0.75))
        g = [(-0.42 * R + 0.24 * R * math.cos(q), 0.42 * R + 0.17 * R * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
        b.add(f"{name}glint{k}", cutout(at, g, 0.0085, 0.005, R * 0.4), "#FFF2FF", "body", fuse=False, glow="#FFF2FF")
    # A long sheen near its top on either face
    for k, a0 in enumerate((sheen, 150)):
        at = L.plane(a0, 0.8); w = L.w
        O = [(w * (-0.10 + 0.0), -0.3 * w), (-0.02 * w, -0.34 * w), (0.08 * w, 0.05 * w), (0.10 * w, 0.36 * w), (0.0, 0.3 * w), (-0.09 * w, 0.02 * w)]
        b.add(f"{name}sheen{k}", cutout(at, O, 0.003, 0.005, 0.02), SHEEN, "body", fuse=False, surface="shell")
    # The ridge of broken rock: up its front, over its top, down its back
    rs = np.random.RandomState(seed); n = 0
    for a0, t0, a1, t1, r0, r1, m in ridge:
        for i in range(m):
            q = (i + 0.5) / m; aa, tt = a0 + (a1 - a0) * q + rs.uniform(-3, 3), t0 + (t1 - t0) * q
            p = L.at([aa], [tt], [0.0])[0]; o = L.at([aa], [tt], [0.02])[0] - p; o = o / np.linalg.norm(o)
            r = (r0 + (r1 - r0) * q) * rs.uniform(0.85, 1.15); g = L.at([aa], [min(tt + 0.03, 1)], [0.0])[0] - p
            V, F = boulder((0, 0, 0), (0.85 if n % 2 else 1.0, 0.75, 1.75 if n % 3 else 1.3), seed=seed * 40 + n, n=16, jit=0.16)
            z = unit(*g) if np.linalg.norm(g) > 1e-4 else np.array([0, 0, 1.0]); x = unit(*np.cross(o, z)); y = np.cross(z, x)
            V = p + o * r * 0.35 + (V[:, :1] * x + V[:, 1:2] * y + V[:, 2:] * z) * r; V, F = outward((V, F))
            b.add(f"{name}rock{n}", (V, F), None, "body", tint=faced(V, F, ROCKS, n, 0.08), fuse=False, surface="shell"); n += 1


def tentacle(b, i, az, out, low, tail, seed):
    """One arm: az round from the front toward +X, out how far its bend stands, low its tip's height, tail how far in it hangs."""
    q = math.radians(az); e = np.array([math.sin(q), -0.74 * math.cos(q), 0]); z = np.array([0, 0, 1.0]); o = np.array([0, 0.004, 0])
    end = low + 0.07; g = 0.418 - end; pts = [o + e * 0.026 + z * 0.62, o + e * 0.05 + z * 0.55, o + e * (0.05 + 0.45 * (out - 0.05)) + z * (0.488 if out > 0.2 else 0.47), o + e * out * 0.88 + z * 0.43, o + e * out + z * (end + 0.62 * g), o + e * (out * 0.62 + tail * 0.38) + z * (end + 0.26 * g), o + e * tail + z * end]
    side = unit(-e[1], e[0], 0); w = (0.034 if out < 0.2 else 0.014) * (1 if i % 2 else -1); pts = [p + side * w * a for p, a in zip(pts, (0, 0, 0.3, 0.9, 0.7, 0, -0.75))]      # none hangs dead straight
    R = [0.03, 0.027, 0.0235, 0.0215, 0.0205, 0.0195, 0.0165]
    V, F = tube(pts, R, seg=16, per=7); L = spline(pts, n=80); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / 79
    b.add(f"arm{i}", (V, F), TENT, "body")
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, 7), R); rs = np.random.RandomState(seed)
    # Lit beads down its outer side, large and small
    for k, t in enumerate((0.14, 0.24, 0.34, 0.45, 0.55, 0.64)):
        h = int(t * 79); n = np.cross(side, T[h]); n = n * np.sign(n @ (e + z * 0.6)); a = rs.uniform(-0.75, 0.75); d = n * math.cos(a) + side * math.sin(a); s = (0.0115, 0.0068, 0.0098, 0.0062, 0.0105, 0.0065)[(k + i) % 6]
        V, F = ell((0, 0, 0), (s, s, s), sub=2); lit = V @ unit(0.2, -0.45, 0.85) / s
        b.add(f"bead{i}_{k}", (V + L[h] + d * r[h] * 0.97, F), None, "body", tint=ramp(lit, [(-1, "#8A3FC0"), (0.2, BEAD), (0.7, "#E3A6FA"), (1, "#FBE4FF")]), fuse=False, glow=(0.62, 0.2, 0.85))
    # Rock and crystal over the outer face of its last half
    for k, t in enumerate(np.linspace(0.56, 0.96, 9)):
        h = int(t * 79); n = np.cross(side, T[h]); n = n * np.sign(n @ (e + z * 0.2)); a = (0.55 if k % 2 else -0.5) * (0.4 if k in (0, 8) else 1); d = n * math.cos(a) + side * math.sin(a); p = L[h] + d * r[h] * 0.8
        s = (0.013, 0.0175, 0.021, 0.022, 0.0235, 0.0235, 0.022, 0.0205, 0.018)[k]
        if k in (3, 6):
            shp, C = shard(p + T[h] * 0.022 - d * 0.004, d * 0.5 - T[h] * 0.86, 0.068, 0.021, CRYSTAL, seed + k)
        else:
            V, F = boulder((0, 0, 0), (1, 0.85, 1.25), seed=seed * 7 + k, n=16, jit=0.12); V = p + (V[:, :1] * np.cross(T[h], d) + V[:, 1:2] * d + V[:, 2:] * T[h]) * s; shp = outward((V, F)); C = faced(*shp, ROCKS, seed + k, 0.08)
        b.add(f"crust{i}_{k}", shp, None, "body", tint=C, fuse=False, surface="shell")
    # Its end: one long point and two short ones
    p, d = L[-1] - T[-1] * 0.012, unit(*(T[-1] - z * 0.25))
    for k, (m, g, w) in enumerate(((0.0, 0.088, 0.0135), (0.42, 0.052, 0.0105), (-0.42, 0.048, 0.0105))):
        shp, C = shard(p, d + side * m, g, w, POINT, seed + 20 + k, cut=0.4); b.add(f"point{i}_{k}", shp, None, "body", tint=C, fuse=False, surface="shell")


def nihiliad(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    # The stalk the arms part from, and the collar the crown stands in
    b.add("stalk", tube([(0, 0.004, 0.515), (0, 0.004, 0.57), (0, 0.004, 0.635)], [0.05, 0.062, 0.066], seg=24), STALK, "body")
    ARMS = [(10, 0.135, 0.098, 0.1), (52, 0.25, 0.165, 0.2), (86, 0.315, 0.215, 0.262), (133, 0.24, 0.2, 0.2), (172, 0.165, 0.165, 0.13), (-140, 0.23, 0.185, 0.2), (-88, 0.315, 0.21, 0.255), (-42, 0.24, 0.138, 0.175)]
    for i, (az, r, low, tail) in enumerate(ARMS):
        tentacle(b, i, az, r, low, tail, 11 + 3 * i)
    k.paint(lambda P: smoothstep(0.56, 0.5, P[:, 2]) * 0.0 + smoothstep(0.5, 0.58, P[:, 2]), STALK, on=["arm"])
    k.paint(lambda P: 0.75 * smoothstep(0.44, 0.3, P[:, 2]), TENT2, on=["arm"])
    k.paint(lambda P: 0.7 * smoothstep(0.32, 0.2, P[:, 2]), TIP, on=["arm"])
    # The crown: the middle lobe the tallest and set back, the two beside it leaning out before it
    add_lobe(b, "mid", Lobe((-0.004, 0.014, 0.59), (-0.012, 0.03, 0.872), 0.091, 0.09), [(16, 0.5, 0.04), (200, 0.5, 0.036)],
             [(-42, 0.08, -34, 0.97, 0.011, 0.026, 14), (150, 0.98, 165, 0.12, 0.024, 0.011, 13), (60, 0.96, 45, 0.86, 0.021, 0.015, 3)], 1)
    add_lobe(b, "right", Lobe((0.022, -0.012, 0.59), (0.196, -0.036, 0.812), 0.074, 0.08), [(-14, 0.5, 0.027), (165, 0.5, 0.028)],
             [(-66, 0.06, -30, 0.97, 0.011, 0.023, 14), (60, 0.98, 100, 0.4, 0.023, 0.012, 9)], 2)
    add_lobe(b, "left", Lobe((-0.024, -0.006, 0.59), (-0.186, -0.014, 0.806), 0.073, 0.08), [(28, 0.5, 0.025), (195, 0.5, 0.028)],
             [(-14, 0.06, -40, 0.97, 0.011, 0.022, 14), (-60, 0.98, -100, 0.35, 0.022, 0.012, 9)], 3)
    # A great cut crystal at each peak
    for i, (p, d, L, w) in enumerate((((-0.02, 0.022, 0.848), (-0.1, 0, 1), 0.052, 0.021), ((0.19, -0.036, 0.79), (0.75, 0, 0.75), 0.066, 0.023), ((-0.18, -0.014, 0.782), (-0.6, 0, 0.85), 0.05, 0.02), ((0.035, 0.03, 0.835), (0.45, 0, 1), 0.04, 0.016))):
        shp, C = shard(np.array(p), d, L, w, ("#A6C4DA", "#6F84B0", "#4E4A86"), 90 + i); b.add(f"peak{i}", shp, None, "body", tint=C, fuse=False, surface="shell")
    # Small crystals hanging from the collar
    for i, a in enumerate((28, 62, 118, 160, 205, 250, 300, 338)):
        q = math.radians(a); e = np.array([math.sin(q), -math.cos(q), 0])
        shp, C = shard(np.array([0, 0.004, 0.618]) + e * 0.064, e * 0.35 - (0, 0, 1), 0.045, 0.0105, CRYSTAL, 60 + i); b.add(f"hang{i}", shp, None, "body", tint=C, fuse=False, surface="shell")
    b.build(voxel=0.0068, smooth=4, band=0.006, wband=0.03)

    # No face: the eyes are hidden, patches of the stalk's own colour
    def lay(state):
        for s in (1, -1):
            n = unit(0.3 * s, -1, 0); k.decal(steady(k, (0.02 * s, -0.056, 0.6), n, reach=0.0022), n, (0.008, 0.008), STALK, eps=0.0015, rings=12, segs=48)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    nihiliad(*args())
