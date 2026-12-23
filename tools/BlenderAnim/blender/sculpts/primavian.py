# Primavian (ours, No. 2567, from Archeops) sculpted on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/primavian.py -- <the export's Primavian.glb> <out.glb>
# From its drawing: the first bird come into its own: great wings half open, yellow along the arm, red over the roots of
# long blue flight feathers, two clawed fingers at each wrist; a tan scaled snout with a toothed grin, a crown of split
# stones and behind it a burst of red quills; a taupe throat and belly between yellow flanks, a red back; plates of stone
# on the breast, the shoulders and the knees; a long tail out to +X that opens in a fan of blue, red and yellow. Kept of
# Archeops: its yellow body, blue flight feathers, red neck, claws on the wings. It hovers, as its export does: the legs
# the drawing stands on hang short and bent.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, boxy, spline, outward, sibling, args

ph = sibling("pharaurum"); Bird, ramp, cutout, tone, cast_on, eyes5, tress, lick = ph.Bird, ph.ramp, ph.cutout, ph.tone, ph.cast_on, ph.eyes5, ph.tress, ph.lick
rock = sibling("tortugarch").rock
gl = sibling("glacirune"); vane, cast, lock = gl.vane, gl.cast, gl.lock
ease_wings = sibling("ocellwing").ease_wings

YELLOW, YDEEP, YPALE = "#DDAE3A", "#A97428", "#F0CC68"
RED, RDEEP, RPALE = "#A82E2A", "#6E1E22", "#CC5038"
BLUE, BDEEP, BPALE = "#285C94", "#1B3A60", "#4F88C0"
TAUPE, SNOUT, LEG, LEG2 = "#92806A", "#B0935C", "#574A41", "#6E6054"
STONE, HORN = ("#6E6052", "#9A8A74", "#443A34"), ("#8A7860", "#B8A486", "#584C40")
CLAW = ("#38312C", "#6A6058", "#1C1816")
POINTED = ((0, 0.45, 0.45), (0.15, 0.8, 0.8), (0.4, 1, 1), (0.65, 0.95, 0.92), (0.82, 0.68, 0.64), (0.93, 0.32, 0.3), (1, 0.02, 0.02))


def feather_tone(c):
    """A feather dark at its root and along its lower vane, light on its upper one."""
    def f(t, across, side):
        q = ramp(t, [(0, c[1]), (0.3, c[0]), (0.85, c[0]), (1, c[1])]); l = np.where(across < -0.5, 0.42, 0.0)[:, None]; d = np.where(across > 0.5, 0.4, 0.0)[:, None]
        q = q * (1 - l) + srgb(c[2]) * l
        return q * (1 - d) + srgb(c[1]) * d
    return f


BLUES, REDS, YELLOWS = (feather_tone(c) for c in ((BLUE, BDEEP, BPALE), (RED, RDEEP, RPALE), (YELLOW, YDEEP, YPALE)))


class Wing(gl.Wing):
    """Glacirune's wing, its arm higher and its hand spread further, so that the flight feathers open like a sail."""
    EX = unit(0.985, 0.17, 0)
    ARM = [(-0.05, -0.06), (0.05, -0.01), (0.115, 0.055), (0.165, 0.15), (0.2, 0.225), (0.232, 0.222)]


def add_wings(b):
    w = Wing(b, (0.075, 0.01, 0.665), 0.97)
    w.quills(BLUES, POINTED, long=0.475, width=0.082, far=54.0, near=2.0, primaries=10, secondaries=6, thick=0.016)
    w.coverts((0.17, 0.235), 0.066, REDS, 12, 0.0115, POINTED, far=53, near=0, thick=0.014)
    w.coverts((0.095, 0.125), 0.056, YELLOWS, 13, 0.021, POINTED, far=72, near=-4, thick=0.014)
    w.arm(YELLOW, (0.066, 0.052, 0.042, 0.037, 0.036, 0.026))
    for i, (u, z, a) in enumerate(((0.222, 0.235, 62), (0.244, 0.21, 22))):
        q = math.radians(a); d = w.EX * math.cos(q) + w.EZ * math.sin(q) + w.n * 0.35; d = unit(*d); p = w.at(u, z, 0.006); dn = unit(*(w.n * 0.8 - w.EZ * 0.7))
        b.add(f"digit{i}", outward(tube([p - d * 0.02, p + d * 0.028, p + d * 0.052 + dn * 0.006], [0.019, 0.0165, 0.0155], seg=9, per=3)), LEG2, "wing{s}", fuse=False, mirror=True, surface="scales")
        e = p + d * 0.052 + dn * 0.006; V, F = outward(tube([e, e + d * 0.026 + dn * 0.006, e + d * 0.036 + dn * 0.026, e + d * 0.026 + dn * 0.048], [0.014, 0.013, 0.009, 0.0015], seg=8, per=3))
        b.add(f"hook{i}", (V, F), None, "wing{s}", tint=tone(V, F, CLAW), fuse=False, mirror=True, surface="shell")


NECK = [(0, -0.05, 0.655), (0, -0.105, 0.72), (0, -0.125, 0.79), (0, -0.14, 0.865)]
TAIL = [(0, 0.075, 0.51), (0.035, 0.165, 0.405), (0.1, 0.225, 0.32), (0.165, 0.255, 0.275)]


def add_body(b):
    b.add("chest", ell((0, -0.03, 0.615), (0.1, 0.104, 0.115), rot=(-24, 0, 0)), YELLOW, "body")
    b.add("hips", ell((0, 0.045, 0.505), (0.086, 0.1, 0.09), rot=(-30, 0, 0)), YELLOW, "body")
    b.add("neck", tube(NECK, [0.08, 0.064, 0.054, 0.052]), YELLOW, "head")
    b.add("tail", tube(TAIL, [0.068, 0.05, 0.036, 0.024]), RED, "tail")
    b.add("thigh", ell((0.074, 0.005, 0.445), (0.054, 0.075, 0.09), rot=(24, 6, 0)), YELLOW, "leg{s}", mirror=True)
    b.add("shank", tube([(0.08, -0.03, 0.41), (0.088, -0.072, 0.365), (0.095, -0.012, 0.3), (0.1, 0.045, 0.255), (0.102, 0.026, 0.222)], [0.05, 0.042, 0.031, 0.026, 0.026]), LEG, "leg{s}", mirror=True, surface="scales")
    wob = lambda P: 0.007 * np.sin(P[:, 2] * 85) + 0.004 * np.sin(P[:, 2] * 190 + 1)
    nk = spline(NECK, n=50); yn = lambda z: np.interp(z, nk[:, 2], nk[:, 1])
    # the red of the back, up the nape; the taupe of the throat and the belly
    def back(P):
        z = P[:, 2]; y0 = np.where(z > 0.66, yn(z) + 0.012, 0.02 + (0.66 - z) * 0.34)
        return inside(y0 + 0.35 * np.abs(P[:, 0]) + wob(P) - P[:, 1], 0.005)
    b.paint(back, RED, on=["chest", "hips", "neck"])
    def front(P):
        z = P[:, 2]; y0 = np.where(z > 0.66, yn(z) - 0.012, 0.03); w = np.interp(z, [0.4, 0.5, 0.6, 0.7, 0.8, 0.9], [0.05, 0.062, 0.058, 0.05, 0.036, 0.034])
        return inside(np.abs(P[:, 0]) - w + wob(P), 0.004) * inside(P[:, 1] - y0, 0.006)
    b.paint(front, TAUPE, on=["chest", "hips", "neck"])
    tl = spline(TAIL, n=50)
    b.paint(lambda P: inside(P[:, 2] - tl[((P[:, None] - tl[None]) ** 2).sum(2).argmin(1), 2] + 0.012 + wob(P) * 0.5, 0.005) * (P[:, 1] > 0.09), TAUPE, on=["tail"])
    b.paint(lambda P: inside(0.008 + 0.012 * np.sin(P[:, 2] * 120) - P[:, 1], 0.006) * (P[:, 2] < 0.5), RED, on=["thigh"])
    tree = b.skin(0.0085, 4)
    # a coat of short feathers on the flanks, the back and the rump
    n = 0
    for r, (z, y0, count) in enumerate(((0.69, -0.055, 14), (0.645, -0.03, 15), (0.6, -0.01, 15), (0.55, 0.02, 15), (0.505, 0.04, 14), (0.465, 0.05, 12))):
        for i in range(count):
            a = 42 + (318 - 42) * (i + 0.5 * (r % 2)) / (count - 0.5); p, nr = cast(tree, a, z + 0.008 * math.sin(i * 2.3 + r), y0)
            if p is None:
                continue
            d = np.array([0, 0.25, -1.0]); d = unit(*(d - nr * (d @ nr))); lo = min(a, 360 - a); c = RED if lo > 112 else YELLOW
            if lo > 92 and lo <= 112 and i % 2:
                c = "#C46A30"
            b.add(f"coat{n}", lock(p - d * 0.014 + nr * 0.003, d + nr * 0.1, 0.066, 0.046, 0.02, up=nr, flick=0.14), c, "body", fuse=False); n += 1
    # long feathers at the tail's root, and down along it
    for i, (t, a, L, c) in enumerate(((0.05, 60, 0.13, RED), (0.05, -60, 0.13, RED), (0.08, 20, 0.14, YELLOW), (0.08, -20, 0.14, YELLOW), (0.3, 70, 0.12, BLUE), (0.3, -70, 0.12, RED), (0.32, 0, 0.12, BLUE), (0.52, 50, 0.11, RED), (0.52, -50, 0.11, BLUE), (0.55, 5, 0.12, BLUE), (0.72, 55, 0.1, BLUE), (0.72, -45, 0.1, RED))):
        k = int(t * 49); T = unit(*(tl[min(k + 2, 49)] - tl[max(k - 2, 0)])); x = unit(*np.cross(T, (0, 0, 1.0))); u = np.cross(x, T); q = math.radians(a); nr = u * math.cos(q) + x * math.sin(q); rr = np.interp(t, [0, 0.33, 0.66, 1], [0.068, 0.05, 0.036, 0.024])
        b.add(f"trail{i}", lock(tl[k] + nr * (rr - 0.004), T + nr * 0.16, L, 0.05, 0.02, up=nr, flick=0.1), c, "tail", fuse=False)
    # stone: the breast's overlapping plates, the shoulders' crag, the knees
    j = 0
    for x, z, w in ((0.0, 0.655, 0.024), (0.034, 0.665, 0.024), (0.066, 0.652, 0.021), (0.018, 0.625, 0.026), (0.052, 0.622, 0.025), (0.08, 0.618, 0.018), (0.0, 0.592, 0.026), (0.036, 0.588, 0.025), (0.066, 0.586, 0.019), (0.019, 0.556, 0.023), (0.046, 0.553, 0.018), (0.0, 0.53, 0.018)):
        for s in ((1, -1) if x else (1,)):
            h = tree.ray_cast(Vector((x * s, -0.5, z)), Vector((0, 1, 0)))
            rock(b, f"breast{j}", np.array(h[0]), unit(*(np.array(h[1]) + np.array([0, -0.4, -0.35]))), (0, 0, -1), w, w * 1.25, 0.016, j + 3, STONE, "body", point=0.7); j += 1
    for i, (x, y, z, d, L, w) in enumerate(((0.0, 0.065, 0.705, (0, 0.7, 1), 0.085, 0.03), (0.038, 0.05, 0.71, (0.5, 0.6, 1), 0.08, 0.028), (-0.038, 0.05, 0.71, (-0.5, 0.6, 1), 0.08, 0.028), (0.018, 0.085, 0.665, (0.2, 1, 0.8), 0.08, 0.03), (-0.022, 0.09, 0.655, (-0.2, 1, 0.75), 0.075, 0.03), (0.062, 0.07, 0.675, (0.8, 0.8, 0.8), 0.06, 0.024), (-0.062, 0.07, 0.675, (-0.8, 0.8, 0.8), 0.06, 0.024), (0.0, 0.11, 0.61, (0, 1, 0.5), 0.06, 0.03), (0.03, 0.108, 0.585, (0.3, 1, 0.3), 0.045, 0.024), (-0.03, 0.11, 0.575, (-0.3, 1, 0.3), 0.045, 0.024), (0.0, 0.125, 0.545, (0, 1, 0.3), 0.04, 0.024))):
        d = unit(*d); u = unit(*np.cross(d, (0.3, 0.1, 0.9))); v = np.cross(d, u); p = np.array([x, y, z]); rs = np.random.RandomState(i)
        P = [p - d * 0.03 + (u * math.cos(q) + v * math.sin(q)) * w for q in np.linspace(0, 5.1, 6)] + [p + d * L * 0.45 + (u * math.cos(q) + v * math.sin(q)) * w * rs.uniform(0.6, 0.95) for q in np.linspace(0.4, 5.5, 5)] + [p + d * L + u * w * 0.2, p + d * L * 0.94 - u * w * 0.12]
        V, F = hull(P, merge=5); b.add(f"crag{i}", (V, F), None, "body", tint=tone(V, F, STONE), fuse=False, surface="shell")
    for i, (a, z, w) in enumerate(((58, 0.79, 0.013), (74, 0.755, 0.014), (62, 0.72, 0.015), (88, 0.805, 0.012), (92, 0.725, 0.016), (100, 0.77, 0.012))):
        for s in (1, -1):
            p, nr = cast(tree, a * s, z, float(yn(z))); rock(b, f"neckstone{i}{s}", p, nr, (0, 0, 1), w, w * 1.15, 0.009, i + 60, STONE, "head" if z > 0.74 else "body")
    for i, (x, y, z, n_, w) in enumerate(((0.084, -0.095, 0.415, (0.2, -1, 0.5), 0.026), (0.112, -0.075, 0.408, (0.9, -0.8, 0.3), 0.022), (0.06, -0.085, 0.405, (-0.6, -0.9, 0.3), 0.02), (0.088, -0.112, 0.376, (0.1, -1, 0), 0.025), (0.118, -0.088, 0.37, (0.9, -0.7, 0), 0.021), (0.092, -0.1, 0.342, (0.2, -1, -0.5), 0.02))):
        rock(b, f"knee{i}", (x, y, z), n_, (0, 0, -1), w, w * 1.2, 0.013, i + 80, STONE, "leg{s}", point=0.6, mirror=True)
    # the thigh's ragged brown cuff, then the feet: three toes let down, and the great sickle claw held up
    for i, (a, L) in enumerate(((100, 0.07), (140, 0.075), (180, 0.08), (220, 0.075), (60, 0.055), (260, 0.055))):
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0])
        b.add(f"cuff{i}", lock(np.array([0.09, -0.03, 0.372]) + o * 0.026, (o[0] * 0.25, o[1] * 0.25 + 0.15, -1), L, 0.036, 0.02, up=o), "#7C5230", "leg{s}", fuse=False, mirror=True)
    A = np.array([0.102, 0.022, 0.218])
    for i, (a, L) in enumerate(((-30, 0.085), (0, 0.1), (30, 0.087), (178, 0.05))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); P = [A, A + d * L * 0.4 - (0, 0, L * 0.22), A + d * L * 0.62 - (0, 0, L * 0.62)]
        b.add(f"toe{i}", outward(tube(P, [0.027, 0.021, 0.017], seg=9, per=3)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
        V, F = outward(tube([P[2], P[2] + d * 0.008 - (0, 0, 0.02), P[2] - d * 0.004 - (0, 0, 0.042)], [0.0155, 0.012, 0.0015], seg=7, per=3)); b.add(f"talon{i}", (V, F), None, "leg{s}", tint=tone(V, F, CLAW), fuse=False, mirror=True, surface="shell")
    V, F = outward(tube([A + (-0.024, -0.02, 0.01), A + (-0.03, -0.05, 0.032), A + (-0.032, -0.078, 0.036), A + (-0.032, -0.096, 0.012)], [0.018, 0.0165, 0.012, 0.0015], seg=8, per=3)); b.add("sickle", (V, F), None, "leg{s}", tint=tone(V, F, CLAW), fuse=False, mirror=True, surface="shell")


def add_fan(b):
    """The tail's end: a fan in one plane turned to the front camera, blue outside, red over it, yellow at its heart."""
    c = np.array(TAIL[-1]); n = unit(0.42, -0.88, 0.2); ex = unit(*np.cross((0, 0, 1.0), n)); ez = np.cross(n, ex)
    def one(tag, i, a, L, w, tones, off):
        q = math.radians(a); d, s = ex * math.cos(q) + ez * math.sin(q), ez * math.cos(q) - ex * math.sin(q); t = np.array([p[0] for p in POINTED])
        P = [c - d * 0.02 + n * off + d * L * f + s * L * 0.1 * (f - f * f) * (1 if a > 45 else -1) for f in t]
        shp, f, g, sd = vane(P, np.array([p[1] for p in POINTED]) * w / 2, np.array([p[2] for p in POINTED]) * w / 2, n, 0.015, 8)
        b.add(f"{tag}{i}", shp, None, "tail", tint=tones(f, g, sd), fuse=False)
    for i, (a, L) in enumerate(((-38, 0.19), (-24, 0.22), (-10, 0.245), (4, 0.265), (19, 0.28), (34, 0.29), (49, 0.295), (64, 0.285), (80, 0.255))):
        one("fanb", i, a, L, 0.066, BLUES, 0.0015 * (i % 3))
    for sg in (1, -1):
        for i, a in enumerate((-46, -30, -14, 2, 18, 34, 50, 66, 82)):
            one("fanr" + ("a" if sg > 0 else "b"), i, a, 0.165 + 0.02 * math.sin(i * 1.4), 0.046, REDS, sg * (0.012 + 0.0015 * (i % 2)))
        for i, a in enumerate((-38, -16, 6, 28, 50, 72)):
            one("fany" + ("a" if sg > 0 else "b"), i, a, 0.092, 0.036, YELLOWS, sg * (0.0205 + 0.0015 * (i % 2)))


H = np.array([0, -0.155, 0.9])


def add_head(b):
    """The upper head in a mesh of its own, the lower jaw in another on its bone, the quills and the stone crown loose."""
    def snout(V):
        V = boxy(2.6)(V); t = np.clip(-V[:, 1], -1, 1) * 0.5 + 0.5; V[:, 0] *= 1 - 0.42 * t; V[:, 2] *= 1 - 0.22 * t; return V
    b.add("skull", ell(H, (0.07, 0.082, 0.06)), YELLOW, "head", surface="scales")
    b.add("snout", ell(H + (0, -0.115, -0.006), (0.056, 0.115, 0.036), rot=(5, 0, 0), deform=snout), SNOUT, "head", surface="scales")
    b.add("ridge", tube([H + (0, -0.03, 0.045), H + (0, -0.11, 0.028), H + (0, -0.2, 0.008)], [0.03, 0.024, 0.02]), SNOUT, "head", surface="scales")
    b.add("orbit", ell(H + (0.045, -0.05, 0.014), (0.027, 0.044, 0.036)), "#8E7850", "head", mirror=True, surface="scales")
    b.paint(lambda P: inside(P[:, 1] - H[1] + 0.028 - 0.9 * (P[:, 2] - H[2] - 0.02), 0.006) * inside(H[2] - 0.012 - P[:, 2] - 0.5 * (P[:, 1] - H[1]), 0.006), SNOUT, on=["skull"])
    b.paint(lambda P: inside(H[2] + 0.03 - P[:, 2] - 0.3 * (P[:, 1] - H[1]), 0.008) * (P[:, 1] > H[1] - 0.01) + inside(H[1] + 0.03 - P[:, 1], 0.008), RED, on=["skull"])
    tree = b.skin(0.0062, 3)
    for s in (1, -1):
        A = cast_on(tree, (s, -0.12, 0), o=H)
        # the mouth's edge: a dark lip and white teeth hanging from it, drawn as one saw
        u0, u1 = (-0.195, -0.03); m = 9; lip = lambda t: -0.036 + 0.012 * t ** 2 - 0.012 * (1 - t) ** 3
        O = [(u0 + (u1 - u0) * t, lip(t) + 0.011) for t in np.linspace(0, 1, 8)] + [(u0 + (u1 - u0) * t, lip(t) - 0.006) for t in np.linspace(1, 0, 8)]
        b.add(f"lip{s}", cutout(A, [(x * s, z) for x, z in O], 0.002, 0.006, 0.02), "#3A2220", "head", fuse=False, surface="scales")
        for i in range(m):
            t = (i + 0.35) / m; x = u0 + (u1 - u0) * t; p = A([x * s], [lip(t) + 0.007], [0.001])[0]; r = 0.0082 - 0.002 * abs(t - 0.4)
            V, F = hull([p + np.array(q) * (s, 1, 1) for q in ((0.002, -r, 0), (0.002, r, 0), (-0.012, -r, 0), (-0.012, r, 0), (-0.003, 0, -0.0245 + 0.004 * (i % 2)))]); b.add(f"fang{s}{i}", (V, F), "#F2EAD6", "head", fuse=False, surface="shell")
        b.add(f"nare{s}", cutout(cast_on(tree, (s * 0.8, -0.35, 0.6), o=H + (0.02 * s, -0.195, 0.012)), [(-0.01, -0.003), (0.004, 0.0065), (0.01, 0.003), (0.002, -0.005)], 0.003, 0.004, 0.02), "#4A3A28", "head", fuse=False)
    # the crown of stones: a brow of plates over each eye rising to split horns
    for i, (p, d, L, w) in enumerate((((0.05, -0.07, 0.036), (0.3, -0.5, 0.7), 0.034, 0.019), ((0.06, -0.035, 0.042), (0.55, 0.0, 0.8), 0.05, 0.022), ((0.055, 0.004, 0.046), (0.55, 0.35, 0.8), 0.078, 0.024), ((0.062, 0.036, 0.024), (0.8, 0.6, 0.4), 0.06, 0.02), ((0.022, -0.05, 0.054), (0.1, -0.1, 1), 0.036, 0.02), ((0.026, -0.01, 0.058), (0.15, 0.25, 1), 0.085, 0.023))):
        p, d = H + np.array(p), unit(*d); u = unit(*np.cross(d, (0.2, 1, 0.1))); v = np.cross(d, u); rs = np.random.RandomState(i + 4)
        P = [p - d * 0.02 + (u * math.cos(q) + v * math.sin(q)) * w for q in np.linspace(0, 5.1, 6)] + [p + d * L * 0.4 + (u * math.cos(q) + v * math.sin(q)) * w * rs.uniform(0.62, 0.92) for q in np.linspace(0.4, 5.5, 5)] + [p + d * L, p + d * L * 0.93 + u * w * 0.2]
        V, F = hull(P, merge=5); b.add(f"horn{i}", (V, F), None, "head", tint=tone(V, F, HORN), fuse=False, mirror=True, surface="shell")
    for i, (y, z, w) in enumerate(((0.03, -0.03, 0.014), (0.052, -0.008, 0.013), (0.012, -0.052, 0.013), (0.045, -0.05, 0.012))):
        h = tree.ray_cast(Vector(H + (0.3, y, z)), Vector((-1, 0, 0)))
        if h[0] is not None:
            rock(b, f"jowl{i}", np.array(h[0]), np.array(h[1]), (0, 0, 1), w, w, 0.009, i + 30, STONE, "head", mirror=True)
    # the quills: rows fanned from over the crown to down the nape, spread wide enough to be a burst from any side
    n = 0
    for r, (el, L, y, z, azs) in enumerate(((56, 0.17, 0.03, 0.045, (-24, 0, 24)), (42, 0.225, 0.045, 0.04, (-38, -13, 13, 38)), (26, 0.25, 0.055, 0.03, (-48, -24, 0, 24, 48)), (9, 0.26, 0.06, 0.016, (-55, -28, 0, 28, 55)), (-9, 0.25, 0.062, 0.0, (-50, -20, 20, 50)), (-27, 0.225, 0.06, -0.018, (-42, 0, 42)), (-45, 0.19, 0.055, -0.035, (-30, 30)), (-62, 0.15, 0.05, -0.05, (0,)))):
        for i, az in enumerate(azs):
            a, e = math.radians(az), math.radians(el + 7 * math.sin(n * 2.1)); d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); p = H + (0.05 * math.sin(a), y * math.cos(a * 0.7), z)
            up = unit(*(np.array([0, 0, 1.0]) - d * d[2])); LL = L * (1 + 0.1 * math.sin(n * 1.7))
            tress(b, f"quill{n}", p, d, LL, 0.034, up, "head", tones=(RDEEP, "#B8322C", "#8E2426"), bend=0.9, flick=-0.1, thick=0.75); n += 1
    b.build(name="face", voxel=0.0062, smooth=3, band=0.005)
    # the lower jaw
    J = np.array([0, -0.135, 0.866])
    def chin(V):
        V = boxy(2.4)(V); t = np.clip(-V[:, 1], -1, 1) * 0.5 + 0.5; V[:, 0] *= 1 - 0.42 * t; V[:, 2] *= 1 - 0.25 * t; return V
    b.add("jaw", ell(J + (0, -0.1, -0.026), (0.05, 0.115, 0.021), rot=(7, 0, 0), deform=chin), YELLOW, "jaw", surface="scales")
    b.paint(lambda P: inside(P[:, 1] - J[1] + 0.09 - 1.2 * (J[2] - 0.03 - P[:, 2]), 0.02), "#C4A256")
    tj = b.skin(0.006, 3); T = cast_on(tj, (0, 0, 1), up=(0, -1, 0), o=J)
    O = [(-0.03, 0.02), (0.03, 0.02), (0.024, 0.12), (0.016, 0.19), (-0.016, 0.19), (-0.024, 0.12)]
    b.add("tongue", cutout(T, O, 0.002, 0.005, 0.03), "#7E2A30", "jaw", fuse=False)
    for s in (1, -1):
        for i in range(6):
            t = (i + 0.5) / 6; p = J + np.array([s * (0.034 - 0.014 * t), -0.05 - 0.14 * t, -0.014 - 0.004 * t])
            V, F = hull([p + np.array(q) for q in ((0.005, -0.006, 0), (0.005, 0.006, 0), (-0.005, -0.006, 0), (-0.005, 0.006, 0), (0, 0, 0.017))]); b.add(f"lowfang{s}{i}", (V, F), "#F2EAD6", "jaw", fuse=False, surface="shell")
    b.build(name="lowerjaw", voxel=0.006, smooth=3)
    p = H + (0.069, -0.056, 0.008); n_ = unit(0.86, -0.5, 0.06)
    return [(p * (s, 1, 1), n_ * (s, 1, 1)) for s in (1, -1)]


def eye(u, v):
    c = ramp(v, [(-0.6, "#F6E08C"), (0.6, "#D8A838")])
    c[(np.abs(u + 0.06) < 0.16 * np.sqrt(np.clip(1 - (v / 0.85) ** 2, 0, 1)) + 0.03)] = srgb("#1A1410")
    c[np.hypot((u - 0.2) / 0.13, (v - 0.26) / 0.15) < 1] = srgb("#FFFFFF")
    return c


def primavian(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_wings(b); add_fan(b)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.03)
    ease_wings(k, 0.6)
    places = add_head(b)
    O = [(-1.0, -0.25), (-0.6, 0.3), (0.0, 0.68), (0.6, 0.74), (1.0, 0.35), (0.8, -0.35), (0.2, -0.75), (-0.5, -0.68)]
    eyes5(b, "face", places, (0.0385, 0.034), O, eye, "#8E7850", "#3A2C1E", lw=0.17, rim="#241A14", rimwide=1.28, cut=(0.28, 0.45), shut=1.05)
    k.export(out)


if __name__ == "__main__":
    primavian(*args())
