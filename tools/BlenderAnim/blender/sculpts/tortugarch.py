# Tortugarch (ours, No. 2565, from Carracosta) sculpted on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/tortugarch.py -- <the export's Tortugarch.glb> <out.glb>
# From its drawing: an ancient sea turtle on all fours, its chest held up on two great paddles of flippers, plated with
# stones and edged with stone claws; a high navy shell with three keels of rock whose spikes break its outline, and a rim
# of rock points round it; a heavy dark scaled head low before it with a hooked grey beak and a glower; a tan plastron,
# stout hind legs, a short spiked tail out to +X. Kept of Carracosta: the blue skin, the navy shell and beak, the paddles.
# The skeleton is Carracosta's upright one: the flippers hang on arm{s}, the hind legs on leg{s}, the shell on body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, srgb, inside, smoothstep, unit, boxy, spline, outward, sibling, args

ph = sibling("pharaurum"); Bird, ramp, cutout, tone, quilt, steps, cast_on, eyes5 = ph.Bird, ph.ramp, ph.cutout, ph.tone, ph.quilt, ph.steps, ph.cast_on, ph.eyes5

SKIN, SKIN2, TAN, TAN2 = "#2D4656", "#465054", "#968C74", "#6E6A5C"
SHELL = ("#1F374C", "#345164", "#0F1822")
ROCK, PALEROCK, DARKROCK = ("#5A615F", "#838A86", "#343A3B"), ("#858A80", "#B3B6A8", "#565A54"), ("#2E353D", "#4A545E", "#1B2026")
BEAK, HORN = ("#6B7473", "#9AA19D", "#3E4548"), ("#6E7470", "#9EA39C", "#444845")


def rock(b, name, p, n, up, w, h, t, seed, tones, bone, point=0.0, mirror=False, sunk=0.6):
    """A split stone lying at p, its face along n: w and h its half sizes, t how far it stands out, point how much its top
    is drawn to a point."""
    rs = np.random.RandomState(seed); n = unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n))); x = np.cross(u, n); P = []
    for a, c in ((-0.6, -1.0), (0.55, -0.95), (1.0, -0.2), (0.85 - 0.5 * point, 0.6), (0.05, 1.05 + 0.3 * point), (-0.85 + 0.5 * point, 0.6), (-1.0, -0.2)):
        a, c = a * rs.uniform(0.86, 1.12), c * rs.uniform(0.88, 1.1)
        for g, z in ((1.0, -sunk), (1.0, 0.3), (0.62, 1.0)):
            P.append(np.array(p) + x * a * w * g + u * c * h * (g if g > 0.9 else 0.66) + n * t * z)
    V, F = hull(P, merge=5); b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, mirror=mirror, surface="shell")


def fin_spike(b, name, p, d, up, L, h, w, seed, tones, bone, back=0.3):
    """A broad stone tooth of a keel: L long along d, h tall, w wide at its foot, its point drawn back."""
    rs = np.random.RandomState(seed); p, d = np.array(p, float), unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); x = np.cross(d, up); j = lambda: rs.uniform(0.88, 1.12)
    P = [p + d * L * a * j() + x * w * s * c * j() + up * h * z * j() for s in (1, -1) for a, c, z in ((-0.55, 0.7, -0.35), (0.55, 0.7, -0.35), (-0.55, 0.62, 0.06), (0.0, 0.9, 0.12), (0.55, 0.6, 0.06), (back * 0.6, 0.4, 0.55))]
    P += [p + d * L * back + up * h + x * w * 0.12, p + d * L * (back + 0.1) + up * h * 0.97 - x * w * 0.12]
    V, F = hull(P, merge=5); b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, surface="shell")


# --- the shell: a dome over an oval, its rim high over the shoulders and low behind -------------------------------------
C0, RX, RF, RB = np.array([0, 0.055]), 0.262, 0.232, 0.25


def shell_at(x, y, lift=0.0):
    x, y = np.asarray(x, float), np.asarray(y, float); dy = y - C0[1]
    r = np.clip(np.sqrt((x / RX) ** 2 + (dy / np.where(dy < 0, RF, RB)) ** 2), 0, 1)
    rim = 0.292 + 0.165 * smoothstep(0.02, -0.17, y); top = 0.578 - 0.05 * np.clip((y - 0.02) / 0.25, 0, 1) ** 1.5
    z = rim + (top - rim) * np.clip(1 - r ** 2.3, 0, 1) ** 0.62
    return np.stack([x, y, z], -1) if np.isscalar(lift) and lift == 0 else np.stack([x, y, z + lift], -1)


def shell_n(x, y):
    e = 0.004; a = shell_at(x + e, y) - shell_at(x - e, y); c = shell_at(x, y + e) - shell_at(x, y - e)
    return unit(*np.cross(a, c))


def keel(i, t):
    """The three keels: x and y at t from the front rim (0) to the back one (1)."""
    y = C0[1] - RF * 0.93 + (RF * 0.93 + RB * 0.93) * t
    dy = y - C0[1]; w = np.sqrt(max(1 - (dy / (RF if dy < 0 else RB)) ** 2, 0))
    return i * RX * 0.56 * (0.35 + 0.65 * w), y


def add_shell(b):
    th = np.linspace(0, 2 * math.pi, 73)
    def at(a, r):
        s, c = np.sin(a), np.cos(a); return shell_at(RX * r * s, C0[1] + np.where(c < 0, RF, RB) * r * c)
    # the scutes: seams across between the keels, a lighter weathered face to each
    def colour(a, r):
        x, y = RX * r * np.sin(a), C0[1] + np.where(np.cos(a) < 0, RF, RB) * r * np.cos(a)

        w = smoothstep(0.2, 1.3, np.sin(x * 70 + y * 25) + np.sin(y * 95 - x * 38 + 2))[:, None] * 0.65
        return srgb(SHELL[0]) * (1 - w) + srgb(SHELL[1]) * w
    shp, C = quilt(at, np.linspace(0, 2 * math.pi, 97), np.concatenate([[0.02], np.linspace(0.09, 1.0, 21)]), 0.02, colour)
    b.add("shell", shp, None, "body", tint=C, fuse=False, surface="shell")
    lie = lambda u, v, h: np.array([shell_at(x, y) + shell_n(x, y) * q for x, y, q in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(h, np.shape(np.ravel(u)))))])
    def seam(name, pts):
        L = spline([(*p, 0) for p in pts], n=9)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * 0.0042
        b.add(name, cutout(lie, [tuple(q) for q in np.vstack([L + N, (L - N)[::-1]])], 0.0125, 0.012, 0.03), SHELL[2], "body", fuse=False, surface="shell")
    for s in (1, -1):
        for j, (t, r) in enumerate(((0.2, -0.05), (0.36, -0.025), (0.52, 0.0), (0.68, 0.03), (0.83, 0.055))):
            x, y = keel(s, t); dy = y + r - C0[1]; w = math.sqrt(max(1 - (dy / (RF if dy < 0 else RB)) ** 2, 0)) * RX * 0.95
            seam(f"seam{s}{j}", [(x, y), ((x + w * s) / 2, y + r * 0.35), (w * s, y + r)])
            x, y = keel(s, t + 0.06); seam(f"mid{s}{j}", [(0, y - 0.012), (x / 2, y + 0.006), (x, y)])
    # the keels: rock teeth broad enough to run into one another
    for i, n, big in ((0, 7, 0.86), (1, 7, 0.86), (-1, 7, 0.86)):
        for j in range(n):
            t = (j + 0.5) / n; x, y = keel(i, t); x1, y1 = keel(i, (j + 1) / n); x0, y0 = keel(i, j / n); p = shell_at(x, y); d = shell_at(x1, y1) - shell_at(x0, y0); span = np.linalg.norm(d)
            nn = shell_n(x, y); up = unit(*(nn + np.array([0.25 * i, 0.12, 0.35])))
            h = (0.062, 0.085, 0.1, 0.086, 0.072, 0.058, 0.045)[j] if i == 0 else (0.05, 0.072, 0.082, 0.076, 0.064, 0.052, 0.042)[j]
            fin_spike(b, f"keel{i}{j}", p - nn * 0.006, d, up, span * 1.22, h * big, 0.03, 10 * j + i + 3, ROCK if (j + i) % 3 else HORN, "body", back=0.22)
    # the rim: blocks of rock, every other one drawn out to a point
    m = 24
    for j in range(m):
        a = 2 * math.pi * (j + 0.5) / m; s, c = math.sin(a), math.cos(a)
        p = shell_at(RX * 0.985 * s, C0[1] + (RF if c < 0 else RB) * 0.985 * c); o = unit(s / RX, c / 0.24, 0.0); g = np.array([o[1], -o[0], 0])
        q = shell_at(RX * 0.985 * math.sin(a + 0.1), C0[1] + (RF if math.cos(a + 0.1) < 0 else RB) * 0.985 * math.cos(a + 0.1)); g = unit(*(q - p))
        rs = np.random.RandomState(j + 5); front = c < -0.5; L = 0.043 * rs.uniform(0.95, 1.1); e = (0.05 if j % 2 else 0.03) * (0.75 if front else 1.0); up = unit(*np.cross(o, g)); up = up if up[2] > 0 else -up
        P = [p + g * L * u + o * f + up * z for u, f, z in ((-1, -0.03, -0.03), (1, -0.03, -0.03), (-1, -0.03, 0.026), (1, -0.03, 0.026), (-0.95, 0.018, -0.024), (0.95, 0.018, -0.024), (-0.9, 0.016, 0.014), (0.9, 0.016, 0.018), (0.0, 0.026, 0.02), (0.15, e, -0.01 if not front else 0.012), (-0.1, e * 0.94, -0.014 if not front else 0.006))]
        V, F = hull(P, merge=5); b.add(f"rim{j}", (V, F), None, "body", tint=tone(V, F, ROCK if j % 3 else HORN), fuse=False, surface="shell")


# --- the body -----------------------------------------------------------------------------------------------------------
FLIP = [(0.13, -0.125, 0.375), (0.215, -0.165, 0.32), (0.268, -0.195, 0.215), (0.295, -0.215, 0.11), (0.325, -0.225, 0.028)]
FN = unit(0.72, -0.62, 0.3)                                                    # the way a flipper's broad face looks
H = np.array([0, -0.298, 0.372])


def add_body(b):
    b.add("trunk", ell((0, 0.045, 0.285), (0.225, 0.235, 0.115)), SKIN, "body")
    b.add("plastron", ell((0, 0.01, 0.235), (0.195, 0.225, 0.118), rot=(-7, 0, 0)), TAN, "body", surface="shell")
    b.add("breast", ell((0, -0.13, 0.305), (0.15, 0.09, 0.1)), SKIN, "body")
    b.add("neck", tube([(0, -0.1, 0.4), (0, -0.19, 0.39), (0, -0.265, 0.365)], [0.12, 0.098, 0.082]), SKIN, "head")
    tree0 = b.skin(0.0085, 4)                                                   # the trunk alone, for the scutes
    b.add("shoulder", ell((0.15, -0.12, 0.36), (0.085, 0.085, 0.082)), SKIN, "arm{s}", mirror=True)
    b.add("flipper", blade(FLIP, [0.074, 0.076, 0.08, 0.072, 0.024], FN, 0.42), SKIN, "arm{s}", mirror=True)
    b.add("thigh", ell((0.165, 0.17, 0.2), (0.088, 0.105, 0.115), rot=(0, 8, 0)), SKIN, "leg{s}", mirror=True)
    b.add("shin", tube([(0.185, 0.165, 0.16), (0.2, 0.15, 0.085), (0.202, 0.14, 0.058)], [0.08, 0.066, 0.064]), SKIN, "leg{s}", mirror=True)
    b.add("foot", ell((0.204, 0.115, 0.034), (0.07, 0.085, 0.036), deform=boxy(2.6)), SKIN2, "leg{s}", mirror=True)
    T = [(0, 0.2, 0.26), (0.02, 0.3, 0.215), (0.075, 0.362, 0.185), (0.14, 0.388, 0.19), (0.19, 0.388, 0.215)]
    b.add("tail", tube(T, [0.08, 0.06, 0.043, 0.026, 0.008]), SKIN, "tail")
    # tan under the throat, on the flippers' inner faces and under the tail; the feet go grey
    wob = lambda P: 0.008 * np.sin(P[:, 0] * 60 + P[:, 1] * 45) + 0.006 * np.sin(P[:, 2] * 90 + 1)
    b.paint(lambda P: inside(P[:, 2] - 0.345 - 0.3 * np.clip(-P[:, 1] - 0.2, 0, 0.1) + 0.9 * np.maximum(np.abs(P[:, 0]) - 0.05, 0) + wob(P), 0.005) * (P[:, 1] < -0.12) * inside(np.abs(P[:, 0]) - 0.115, 0.006), TAN, on=["neck", "breast"])
    fl = np.array(FLIP); m = spline(fl, n=60)
    def inner(P):
        Q = P * (np.sign(P[:, :1]) * (1, 0, 0) + (0, 1, 1)); d = Q[:, None] - m[None]; i = (d ** 2).sum(2).argmin(1); s = (d[np.arange(len(P)), i]) @ FN
        return inside(s + 0.006 + wob(P), 0.005) * (Q[:, 2] < 0.33)
    b.paint(inner, "#8F8468", on=["flipper"])
    b.paint(lambda P: inside(P[:, 2] - 0.085 + wob(P) * 1.5, 0.012) * 0.9, SKIN2, on=["shin", "foot"])
    tl = spline(T, n=50)
    b.paint(lambda P: inside(P[:, 2] - tl[((P[:, None] - tl[None]) ** 2).sum(2).argmin(1), 2] + 0.006 + wob(P) * 0.5, 0.005) * (P[:, 1] > 0.24), TAN, on=["tail"])
    tree = b.skin(0.0085, 4)
    # the plastron's scutes, seen from ahead and from each side
    A = cast_on(tree0, (0, -1, -0.35), o=(0, -0.1, 0.22))
    def scute(name, at, O, seed):
        V, F = cutout(at, O, 0.006, 0.01, 0.03); c = tone(V, F, (TAN, "#C0B495", TAN2)); w = smoothstep(0.4, 1.4, np.sin(V[:, 0] * 90 + seed) + np.sin(V[:, 2] * 110 + V[:, 1] * 60))[:, None] * 0.35
        b.add(name, (V, F), None, "body", tint=c * (1 - w) + srgb("#7A7565") * w, fuse=False, surface="shell")
    for s in (1, -1):
        for i, O in enumerate(([(0.004, 0.07), (0.066, 0.06), (0.06, 0.012), (0.004, 0.006)], [(0.074, 0.058), (0.128, 0.03), (0.12, -0.012), (0.068, 0.01)], [(0.004, -0.002), (0.06, 0.004), (0.064, -0.055), (0.004, -0.062)], [(0.068, 0.002), (0.122, -0.02), (0.112, -0.06), (0.072, -0.054)])):
            scute(f"scute{s}{i}", A, [(x * s, z) for x, z in O], i)
        B = cast_on(tree0, (s, 0, -0.32), o=(0, 0.0, 0.235))
        for i, (y0, y1) in enumerate(((-0.098, -0.038), (-0.031, 0.03), (0.037, 0.098))):
            for j, (z0, z1) in enumerate(((-0.075, -0.022), (-0.016, 0.034))):
                scute(f"side{s}{i}{j}", B, [(y0 * s, z0), (y1 * s, z0), (y1 * s, z1), (y0 * s, z1)], i + j)
    # stones on the flippers' faces, claws of stone down their leading edges
    x = unit(*np.cross(FN, (0, 0, 1.0))); lead = -1 if x[1] > 0 else 1
    F0 = cast_on(tree, FN, o=m[30])
    def on_flip(t, side):
        i = int(t * 59); c = m[i]; T = unit(*(m[min(i + 2, 59)] - m[max(i - 2, 0)])); e = unit(*np.cross(FN, T)); e = e if e[1] < 0 else -e
        return c, T, e
    for j, (t, sd, w, h, tn) in enumerate(((0.27, 0.0, 0.026, 0.022, ROCK), (0.36, 0.55, 0.019, 0.018, ROCK), (0.4, -0.25, 0.03, 0.026, ROCK), (0.5, 0.38, 0.021, 0.02, PALEROCK), (0.55, -0.5, 0.019, 0.022, ROCK), (0.6, 0.02, 0.022, 0.02, PALEROCK), (0.67, 0.42, 0.017, 0.018, ROCK), (0.72, -0.28, 0.02, 0.018, ROCK), (0.79, 0.12, 0.015, 0.015, PALEROCK), (0.86, -0.15, 0.013, 0.013, ROCK), (0.21, 0.55, 0.018, 0.016, ROCK))):
        c, T, e = on_flip(t, 0); q = c + e * sd * 0.07; h_ = tree.ray_cast(ph.Vector(q + FN * 0.2), ph.Vector(-FN)); p = np.array(h_[0]); nn = np.array(h_[1])
        rock(b, f"nod{j}", p, unit(*(nn + FN)), T, w, h, 0.011, j + 40, tn, "arm{s}", mirror=True)
    for j, (t, L) in enumerate(((0.33, 0.05), (0.47, 0.06), (0.61, 0.066), (0.75, 0.062), (0.88, 0.05))):
        c, T, e = on_flip(t, 0); r = np.interp(t, [0, 0.25, 0.5, 0.75, 1], [0.074, 0.076, 0.08, 0.072, 0.024]); p = c + e * (r - 0.016); d = unit(*(e * 0.75 + T * 0.75)); z = unit(*np.cross(d, FN))
        P = [p + z * 0.018 * a + FN * 0.013 * q for a in (1, -1) for q in (1, -1)] + [p + d * L * 0.5 + z * 0.012 * a + FN * 0.01 * q for a in (1, -1) for q in (1, -1)] + [p + d * L + T * 0.008]
        V, F = hull(P, merge=5); b.add(f"edge{j}", (V, F), None, "arm{s}", tint=tone(V, F, HORN), fuse=False, mirror=True, surface="shell")
    # stones and claws on the hind legs
    for j, (p, n, w) in enumerate((((0.252, 0.13, 0.2), (1, -0.5, 0.2), 0.026), ((0.235, 0.085, 0.165), (0.8, -1, 0.1), 0.02), ((0.262, 0.165, 0.15), (1, -0.1, 0), 0.021), ((0.255, 0.125, 0.115), (1, -0.5, 0), 0.017))):
        rock(b, f"hnod{j}", p, n, (0, 0, 1), w, w * 0.9, 0.012, j + 70, ROCK, "leg{s}", mirror=True)
    for j, dx in enumerate((-0.046, -0.016, 0.016, 0.046)):
        p = np.array([0.204 + dx, 0.045 + 0.35 * abs(dx), 0.03]); d = unit(dx * 5, -1, -0.45)
        V, F = hull([p + np.array(q) for q in ((0.016, 0, 0.016), (-0.016, 0, 0.016), (0.015, 0, -0.014), (-0.015, 0, -0.014))] + [p + d * 0.052]); b.add(f"toe{j}", (V, F), None, "leg{s}", tint=tone(V, F, HORN), fuse=False, mirror=True, surface="shell")
    for j, t in enumerate((0.3, 0.45, 0.6, 0.74, 0.87)):
        i = int(t * 49); c = tl[i]; d = tl[min(i + 2, 49)] - tl[i - 2]; r = np.interp(t, [0, 0.25, 0.5, 0.75, 1], [0.08, 0.06, 0.043, 0.026, 0.008])
        fin_spike(b, f"tailspike{j}", c + (0, 0, r * 0.9), d, (0, 0, 1), 0.05 - 0.02 * t, 0.042 - 0.018 * t, 0.013, j + 90, ROCK, "tail")


def add_head(b):
    """A mesh of its own: a broad dark skull, the grey beak hooked before it, a heavy jaw."""
    def snout(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1); V[:, 0] *= 1 - 0.34 * t; V[:, 2] *= 1 - 0.12 * t; return V
    b.add("skull", ell(H, (0.098, 0.1, 0.086), deform=lambda V: snout(boxy(2.5)(V))), DARKROCK[0], "head", surface="scales")
    b.add("cheek", ell(H + (0.062, 0.0, -0.03), (0.042, 0.066, 0.045)), DARKROCK[0], "head", mirror=True, surface="scales")
    b.add("upper", ell(H + (0, -0.075, -0.004), (0.062, 0.062, 0.05), deform=snout), BEAK[0], "head", surface="shell")
    b.add("hook", tube([H + (0, -0.1, 0.026), H + (0, -0.135, 0.002), H + (0, -0.143, -0.038), H + (0, -0.136, -0.072)], [0.034, 0.031, 0.022, 0.006]), BEAK[0], "head", surface="shell")
    b.add("jaw", ell(H + (0, -0.044, -0.064), (0.064, 0.072, 0.028), deform=snout), "#525B5E", "head", surface="scales")
    tree = b.skin(0.0062, 3)
    for s in (1, -1):
        A = cast_on(tree, (s * 0.85, -0.6, 0.0), o=H)
        # the mouth's dark line under the beak, drooping behind; the lighter beak edge over it
        L = np.array([(-0.075, -0.047), (-0.04, -0.046), (-0.014, -0.036), (0.01, -0.043), (0.03, -0.062), (0.042, -0.08)]); w = np.array([0.0045, 0.0062, 0.0062, 0.0055, 0.0045, 0.002])[:, None]
        L = spline(np.c_[L, np.zeros(6)], n=16)[:, :2]; w = np.interp(np.linspace(0, 1, 16), np.linspace(0, 1, 6), w[:, 0])[:, None]
        O = [tuple(q) for q in np.vstack([L + (0, 1) * w, (L - (0, 1) * w)[::-1]]) * (s, 1)]
        b.add(f"mouth{s}", cutout(A, O, 0.003, 0.006, 0.014), "#1B2024", "head", fuse=False, surface="scales")
        b.add(f"nostril{s}", cutout(cast_on(tree, (s * 0.6, -0.8, 0.35), o=H + (0.017 * s, -0.12, 0.03)), [(-0.007, -0.003), (0.002, 0.005), (0.007, 0.004), (0.003, -0.004)], 0.003, 0.004, 0.02), "#15191C", "head", fuse=False)
        # a jagged tooth of the beak's edge
        p = A([s * -0.012], [-0.03], [0.0])[0]; V, F = hull([p + np.array(q) * (s, 1, 1) for q in ((-0.012, -0.012, 0.012), (0.014, 0.012, 0.01), (0.008, 0.0, -0.022), (0.006, -0.012, 0.012), (-0.01, 0.01, 0.01))]); b.add(f"notch{s}", (V, F), None, "head", tint=tone(V, F, BEAK), fuse=False, surface="shell")
    # scales: rows of stones over the crown and down the cheeks
    n = 0
    for z, y, xs, w in ((0.074, -0.05, (0.0, 0.034), 0.02), (0.084, -0.008, (0.018, 0.052), 0.021), (0.082, 0.036, (0.0, 0.038, 0.07), 0.021), (0.066, 0.072, (0.02, 0.056), 0.02)):
        for x in xs:
            q = H + np.array([x, y, 0.0]); h = tree.ray_cast(ph.Vector(q + np.array([x * 0.8, 0, 0.3])), ph.Vector(unit(-x * 0.8, 0, -0.3)))
            rock(b, f"scale{n}", np.array(h[0]), np.array(h[1]), (0, -1, 0.3), w, w * 1.02, 0.009, n + 11, DARKROCK if n % 3 else ("#3F474E", "#5E686F", "#262B31"), "head", mirror=x > 0.01, point=0.2); n += 1
    for y, z, w in ((0.012, 0.012, 0.02), (0.046, 0.03, 0.02), (0.05, -0.014, 0.021), (0.012, -0.03, 0.019), (0.036, -0.056, 0.019), (-0.03, -0.034, 0.013), (-0.006, -0.068, 0.013)):
        h = tree.ray_cast(ph.Vector(H + (0.35, y - 0.05, z)), ph.Vector(unit(-1, 0.14, 0)))
        rock(b, f"side{n}", np.array(h[0]), np.array(h[1]), (0, 0, 1), w, w * 0.95, 0.008, n + 11, DARKROCK if n % 2 else ("#4C545A", "#6A747A", "#2E3439"), "head", mirror=True); n += 1
    # the brow: a heavy lighter slab over each eye, falling to the beak
    V, F = hull([H + np.array(q) for q in ((0.03, -0.108, 0.034), (0.052, -0.098, 0.03), (0.098, -0.03, 0.053), (0.094, -0.012, 0.066), (0.028, -0.088, 0.054), (0.062, -0.03, 0.082), (0.05, -0.108, 0.041), (0.104, -0.036, 0.062), (0.05, -0.06, 0.03), (0.08, -0.02, 0.04))], merge=5)
    b.add("brow", (V, F), None, "head", tint=tone(V, F, ("#5F6868", "#88908C", "#3A4143")), fuse=False, mirror=True, surface="shell")
    b.build(name="face", voxel=0.0062, smooth=3, band=0.005)
    p = H + (0.071, -0.074, 0.014); n_ = unit(0.78, -0.75, 0.05)
    return [(p * (s, 1, 1), n_ * (s, 1, 1)) for s in (1, -1)]


def eye(u, v):
    c = np.tile(srgb("#DCD8BE"), (len(u), 1))
    r = np.hypot((u + 0.12) / 0.62, (v + 0.02) / 0.74); c[r < 1] = srgb("#8C8F78"); c[np.hypot((u + 0.14) / 0.34, (v + 0.02) / 0.44) < 1] = srgb("#14171A")
    c[np.hypot((u - 0.06) / 0.13, (v - 0.24) / 0.15) < 1] = srgb("#FFFFFF")
    return c


def tortugarch(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_shell(b); add_body(b)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.05)
    places = add_head(b)
    O = [(-1.0, -0.32), (-0.5, 0.16), (0.1, 0.55), (0.65, 0.8), (1.0, 0.62), (0.92, -0.05), (0.45, -0.62), (-0.2, -0.78), (-0.75, -0.62)]
    eyes5(b, "face", places, (0.0285, 0.0235), O, eye, "#30373F", "#A9B0A8", rim="#15191D", rimwide=1.2, cut=(0.22, 0.5), shut=1.05)
    k.export(out)


if __name__ == "__main__":
    tortugarch(*args())
