# Munkiregent (No. 3015 of our own, grown from Munkidori) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/munkiregent.py -- <the export's Munkiregent.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/3015-Munkiregent.jpg) and its three views: Munkidori out of its hood and
# upright, a lean black ape with a plum face, magenta eyes and a crown of horn that grows from its brow, a mantle of fur over
# its shoulders whose points burn green, as the fur does at its elbows, wrists and ankles, a collar of rings in green and
# plum, and behind it the long tail that parts in two, a green flame at either end.
# On the frame of the three apes (simisylvan.py) in its own measures. The skeleton has one arm bone (armR), as Munkidori's
# had: the -X arm is on the body. Places are written in the model's metres (U turns them into the frame's).
# To be imported: ring_chain (linked rings round any loop, broad to the camera), nailed (the apes' hand and foot with nails).
# Joints: body (0, 0, 0.396), armR (0.077, -0.029, 0.506), head (0, 0, 0.594), tail (0, 0.058, 0.242), leg (0.038, 0, 0.132).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, torus, polygon, srgb, inside, unit, tri, on_ell, spline, smoothstep, outward, sibling, args

a_ = sibling("simisylvan"); Bird, ramp, cutout, caster, tress, line, ball, CAM = a_.Bird, a_.ramp, a_.cutout, a_.caster, a_.tress, a_.line, a_.ball, a_.CAM
tier = sibling("huggrizzle").tier
flame = sibling("pyropaladin").fire
eyes_of = sibling("excavabbit").eyes_of
oval = sibling("somnarna").oval
lick = sibling("kirinine").lick
brush = sibling("pyropaladin").brush

COAT, COAT2, COAT3 = "#2D2A36", "#1E1B26", "#403A4C"
MANE = ("#221A2B", "#392C46", "#54416A")
SKIN, SKINLT, SKINDK, HORN, HORNLT, HOLE = "#6E6174", "#8A7B90", "#463A50", "#4C3D5A", "#604F70", "#292131"
PLUM, BELLY = "#665073", "#5E4870"
GREEN, GREENDK, NAIL = "#5CE552", "#2F8F3A", "#6CE660"
RINGG, RINGP = ("#3F9E62", "#6FE094"), ("#6A3796", "#9A58CC")
FIRE = ((0, "#B8FF9E"), (0.3, "#82F56C"), (0.65, "#54E04A"), (1, "#33B83C")); GLOW = (0.3, 0.7, 0.3)
INK, MAGENTA = "#17101E", "#E224F2"
SCALE = 0.9
WHOLE = 0.92                                                    # the frame's metres, drawn in: its shoulder then stands on the arm's joint
U = lambda *p: np.array(p, float) / SCALE

P_ = dict(
    hips=(U(0, 0.022, 0.372), U(0.067, 0.06, 0.056)), waist=[U(0, 0.02, 0.38), U(0, 0.01, 0.44), U(0, 0.0, 0.5)], waist_r=U(0.062, 0.053, 0.066),
    chest=(U(0, -0.004, 0.545), U(0.088, 0.068, 0.075)), neck=[U(0, -0.004, 0.6), U(0, -0.022, 0.65), U(0, -0.03, 0.69)], neck_r=U(0.054, 0.05, 0.05),
    S=U(0.106, 0.002, 0.57), E=U(0.158, 0.03, 0.415), W=U(0.172, -0.05, 0.25), arm_r=U(0.04, 0.038, 0.037, 0.038, 0.03),
    hand=(0.02, -0.3, -1), hand_size=0.0335 / SCALE,
    hip=U(0.05, 0.014, 0.365), knee=U(0.09, -0.046, 0.222), ankle=U(0.106, 0.026, 0.085), leg_r=U(0.056, 0.046, 0.039, 0.0285), foot=0.041 / SCALE, yaw=24,
)
H, HR = np.array([0, -0.05, 0.846]), np.array([0.1, 0.1, 0.1])


# ==== shared ===================================================================================================================
def nailed(b, P, footcol, handcol, nail, face=(-1, 0.25, 0), curl=0.45):
    """Nails for the apes' feet; and the hand of their frame, longer in the finger, with nails: the hand's parts are given back
    as a function, to be called when the arms are built."""
    a = np.array(P["ankle"], float); q = math.radians(P["yaw"]); f = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); s = P["foot"]; c = np.array([a[0], a[1], 0])
    for i, (t, L, w) in enumerate(((-0.82, 1.05, 0.31), (-0.3, 1.45, 0.27), (0.16, 1.45, 0.26), (0.56, 1.3, 0.25), (0.88, 1.0, 0.23))):
        g = unit(*(f + e * t * 0.42)); p = c + f * s * 1.85 + e * t * s * 0.82 + (0, 0, s * 0.42)
        if i == 0:
            p = p - f * s * 0.6; g = unit(*(f - e * 0.95))
        t_ = p + g * s * L - (0, 0, s * 0.12); b.add(f"toe{i}", outward(tube([p - g * s * 0.3, p + g * s * L * 0.55 + (0, 0, s * 0.1), t_], [s * w, s * w * 1.02, s * w * 0.88], seg=10, per=3)), footcol, "leg{s}", fuse=False, mirror=True)
        b.add(f"toenail{i}", lick([t_ - g * s * 0.05 + (0, 0, s * 0.07), t_ + g * s * 0.28 + (0, 0, s * 0.03), t_ + g * s * 0.55 - (0, 0, s * 0.18)], np.array([0.24, 0.2, 0.02]) * s, (0, 0, 1), 0.8), nail, "leg{s}", fuse=False, mirror=True, surface="shell")
    def hand():
        W, d, size = np.array(P["W"], float), unit(*P["hand"]), P["hand_size"]; n = np.array(face, float); n = unit(*(n - d * (n @ d))); x = np.cross(n, d); x = x if x[1] < 0 else -x; c = W + d * size * 0.95
        b.add("palm", ball(c, (size * 0.95, size * 0.62, size * 1.15), x, d), handcol, "arm{s}", mirror=True)
        def digit(nm, L, r):
            b.add(nm, outward(tube(L, np.array(r) * size, seg=9, per=3)), handcol, "arm{s}", fuse=False, mirror=True); g = unit(*(L[-1] - L[-2])); b.add("n" + nm, lick([L[-1] - g * size * 0.05 - n * size * 0.06, L[-1] + g * size * 0.28 - n * size * 0.04, L[-1] + g * size * 0.58 + n * size * 0.05], np.array([0.21, 0.17, 0.02]) * size, n, 0.8), nail, "arm{s}", fuse=False, mirror=True, surface="shell")
        for i, (t, L) in enumerate(((-0.72, 1.55), (-0.24, 1.85), (0.24, 1.9), (0.7, 1.62))):
            p = c + x * t * size + d * size * 0.75; L *= size; g = unit(*(d + x * t * 0.2)); digit(f"digit{i}", [p - g * size * 0.2, p + g * L * 0.45 - n * size * 0.05, p + g * L * 0.8 + n * L * curl * 0.28, p + g * L * 0.97 + n * L * curl * 0.75], (0.275, 0.27, 0.245, 0.2))
        p = c + x * size * 0.72 - d * size * 0.2; digit("thumb", [p, p + x * size * 0.6 + d * size * 0.45, p + x * size * 0.6 + d * size * 1.25 + n * size * 0.15], (0.31, 0.28, 0.215))
    return hand


def ring_chain(b, name, C, out, R, r, tones, bone, bar=1.0):
    """Rings along a closed loop of places C, each broad to the way out(i) gives, in two colourings by turns, a slim link
    lying across from one to the next."""
    n = len(C)
    for i in range(n):
        o = unit(*out(i)); V, F = torus(C[i], o, R, r, seg=20, rseg=8); t = ramp(((V - C[i]) @ np.array([0.2, -0.3, 0.9])) / (R + r), [(-0.8, tones[i % 2][0]), (0.5, tones[i % 2][1])]); b.add(f"{name}{i}", (V, F), None, bone, tint=t, fuse=False, surface="metal")
        j = (i + 1) % n; d = unit(*(C[j] - C[i])); m = (C[i] + C[j]) / 2; h = unit(*(o + unit(*out(j)))); w = (np.linalg.norm(C[j] - C[i]) / 2 - R) + r * 2.6; V, F = outward(tube([m - d * w + h * r * 0.3, m + h * r * 1.5, m + d * w + h * r * 0.3], [r * 0.95 * bar] * 3, seg=8, per=3)); b.add(f"{name}bar{i}", (V, F), tones[(i // 2) % 2][1], bone, fuse=False, surface="metal")


# ==== the head =================================================================================================================
def add_head(b):
    b.add("head", ell(H, HR), COAT, "head"); b.add("jowl", ell(H + (0, -0.02, -0.045), (0.088, 0.078, 0.062)), COAT, "head"); b.add("nape", ell(H + (0, 0.05, 0.01), (0.09, 0.075, 0.098)), COAT, "head")
    b.add("shock", ell(H + (0, 0.022, 0.032), (0.101, 0.1, 0.092)), COAT, "head")
    b.add("brow", ell(H + (0, -0.066, 0.044), (0.07, 0.036, 0.021)), SKIN, "head"); b.add("muzzle", ell(H + (0, -0.1, -0.052), (0.052, 0.05, 0.043)), SKINLT, "head")
    b.add("nose", tube([H + (0, -0.098, 0.014), H + (0, -0.128, -0.018), H + (0, -0.136, -0.028)], [0.0135, 0.0165, 0.0195], seg=12), SKIN, "head"); b.add("ear", ell((0.132, -0.03, H[2] + 0.012), (0.017, 0.045, 0.056), rot=(0, 12, -40)), PLUM, "head", mirror=True)


def add_face(b, tree):
    at = a_.front_of(tree, H[1] + 0.01, 0.1); z = H[2]; st = dict(fuse=False)
    half = [(0.0, 0.016), (0.014, 0.036), (0.04, 0.05), (0.068, 0.044), (0.086, 0.018), (0.082, -0.014), (0.064, -0.034), (0.058, -0.064), (0.048, -0.088), (0.026, -0.102), (0.0, -0.105)]
    O = spline([(x, z + v, 0) for x, v in half], per=4)[:, :2].tolist(); b.add("mask", cutout(at, O + [(-x, v) for x, v in O[-2:0:-1]], 0.0035, 0.012, 0.016), SKIN, "head", **st)
    line(b, at, "mouth", [(-0.043, z - 0.062), (-0.02, z - 0.069), (0.004, z - 0.069), (0.032, z - 0.06), (0.052, z - 0.04)], 0.0042, INK, "head", 0.0075); line(b, at, "dimple", [(0.046, z - 0.034), (0.054, z - 0.038), (0.058, z - 0.048)], 0.0028, INK, "head", 0.0075)
    line(b, at, "lip", [(-0.012, z - 0.083), (0.0, z - 0.085), (0.014, z - 0.083)], 0.0024, SKINDK, "head", 0.0068)
    for s in (1, -1):
        b.add(f"nostril{s}", cutout(at, [(s * u, z + v) for u, v in ((0.004, -0.04), (0.011, -0.033), (0.018, -0.037), (0.011, -0.0435))], 0.0075, 0.01, 0.01), INK, "head", **st); line(b, at, f"crease{s}", [(s * 0.027, z - 0.016), (s * 0.043, z - 0.03), (s * 0.055, z - 0.05)], 0.0026, SKINDK, "head", 0.0068)
        # the hollow the eye lies in, and the lit ridge over it that comes down to the nose
        b.add(f"hollow{s}", cutout(at, [(s * x, z + v) for x, v in spline([(p[0], p[1], 0) for p in ((0.012, -0.004), (0.03, 0.018), (0.055, 0.03), (0.075, 0.022), (0.075, -0.002), (0.055, -0.021), (0.03, -0.021))], per=4, closed=True)[:, :2]], 0.0062, 0.01, 0.014), SKINDK, "head", **st)
        n = np.array([s * 0.74, -0.67, 0.0]); side = np.array([0.67 * s, 0.74, 0]); c = np.array([s * 0.134, -0.03, z + 0.012]); ear = caster(tree, lambda u, v, n=unit(*n), side=unit(*side), c=c: (c + side * u + np.array([0, 0, v]) + n * 0.07, -n))
        b.add(f"earin{s}", cutout(ear, [(0.027 * math.cos(t) + 0.004, 0.037 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.003, 0.008, 0.014), SKINDK, "head", **st); line(b, ear, f"earfold{s}", [(s * 0 - 0.008, 0.02), (0.012, 0.012), (0.012, -0.006), (-0.004, -0.02)], 0.0046, HORN, "head", 0.0062)


def shield(u, v, l):
    """The plane the horn crown stands in: it follows the brow round and leaves it upward, leaning back a little."""
    u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); h = v - H[2] - 0.03; y = H[1] - 0.004 - np.sqrt(np.clip(0.112 ** 2 - (u * 0.9) ** 2, 1e-5, None)) + 0.32 * np.clip(h, 0, 1) - 0.0 * h
    return np.stack([u, y - l * 0.95, v + l * 0.3], -1)


def add_crown(b):
    """The horn on its brow: flames to either side of an open diamond."""
    k, q = 0.00122, lambda P: [((X - 318) * k, H[2] + 0.018 + (200 - Y) * k) for X, Y in P]
    half = [(318, 206), (330, 190), (350, 176), (384, 184), (402, 168), (404, 136), (390, 156), (366, 167), (374, 148), (360, 126), (361, 146), (347, 162), (336, 168), (331, 160), (338, 138), (328, 112), (318, 92)]
    O = q(half) + [(-u, v) for u, v in q(half)[-2:0:-1]]; V, F = cutout(shield, O, 0.009, 0.022, 0.018); b.add("crown", (V, F), None, "head", tint=ramp((V[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2]), [(0, HORN), (0.55, HORNLT), (1, "#7A698C")]), fuse=False, surface="shell")
    d = [(318, 160), (325, 142), (318, 118), (311, 142)]; b.add("diamond", cutout(shield, q(d), 0.0112, 0.008, 0.02), HOLE, "head", fuse=False)
    for s in (1, -1):
        b.add(f"vein{s}", cutout(shield, [(s * u, v) for u, v in brush(q([(326, 194), (346, 183), (376, 178), (394, 168)]), 0.0032, (0.3, 1, 1, 0.2), 11)], 0.0108, 0.006, 0.02), "#46365A", "head", fuse=False)


def add_hair(b):
    """The shock of hair: broad points that rise off the crown and lean back, two of them green at each side; cheeks and nape."""
    n = 0; dark, burnt = (COAT, COAT, COAT3), (COAT, COAT, GREEN); C = H + (0, 0.022, 0.03)
    for r, (el, count, L, w) in enumerate(((84, 3, 0.066, 0.055), (62, 7, 0.072, 0.052), (38, 9, 0.08, 0.05), (14, 7, 0.08, 0.05))):       # slim points in uneven lengths, combed up and back
        for i in range(count):
            a = math.radians((-118 + 236 * (i + 0.5) / count if el > 70 or el < 50 else -140 + 280 * (i + 0.5) / count)); e = math.radians(el); q = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); p = C + q * (0.101, 0.1, 0.098)
            k = 0.5 + 0.72 * abs(math.sin(i * 2.3 + r * 1.7)) ** 1.3; d = q * 0.75 + np.array([0.12 * math.sin(i * 3.1 + r), 0.55, 0.75 - 0.35 * r]); green = (r == 2 and i in (1, 7)) or (r == 1 and i in (0, 6)) or (r == 3 and i == 3)
            P = [p - q * 0.03, p + unit(*d) * L * k * 0.45, p + unit(*(d + (0, -0.1, 0.5))) * L * k * 1.15]; V, F = lick(P, [w * 0.56, w * 0.46, 0.0016], q, 0.75); t = np.clip(((V - P[0]) @ unit(*(P[2] - P[0]))) / np.linalg.norm(P[2] - P[0]), 0, 1); b.add(f"spike{r}{i}", (V, F), None, "head", tint=ramp(t, [(0, COAT), (0.62, COAT), (0.95, GREEN)] if green else [(0, COAT), (0.7, COAT), (1, COAT3)]), fuse=False)
    for x, y, L, w, dx in ((0.004, -0.058, 0.1, 0.062, 0.12), (0.04, -0.054, 0.076, 0.05, 0.4), (-0.036, -0.056, 0.08, 0.05, -0.32), (0.07, -0.036, 0.07, 0.046, 0.7), (-0.068, -0.036, 0.07, 0.046, -0.7)):       # the forelock behind the horn
        z = C[2] + 0.07; P = [np.array([x, y + 0.02, z - 0.02]), np.array([x + dx * L * 0.3, y + 0.03, z + L * 0.42]), np.array([x + dx * L * 0.85, y + 0.022, z + L])]; b.add(f"fore{n}", lick(P, [w * 0.6, w * 0.46, 0.0016], (0.2, -1, 0.2), 0.7), COAT, "head", fuse=False); n += 1
    for s in (1, -1):
        for a, z, L, d, t in ((74, -0.03, 0.075, (0.75, 0.05, -0.5), burnt), (68, -0.056, 0.085, (0.7, -0.02, -0.6), burnt), (58, -0.078, 0.07, (0.5, -0.08, -0.8), burnt), (96, -0.05, 0.08, (0.6, 0.4, -0.6), dark), (118, -0.05, 0.085, (0.4, 0.75, -0.7), dark)):
            q = math.radians(a); p = H + np.array([s * 0.088 * math.sin(q), 0.01 - 0.09 * math.cos(q), z]); o = np.array([s * math.sin(q), -math.cos(q), 0.1]); tress(b, f"cheek{n}", p - o * 0.018, np.array(d) * (s, 1, 1) + o * 0.16, L, 0.044, o, "head", tones=t, bend=0.4, flick=0.03, thick=0.6); n += 1
    for r, (z, count) in enumerate(((0.03, 5), (-0.02, 5), (-0.06, 4))):
        for i in range(count):
            a = math.radians(-60 + 120 * (i + 0.5) / count); o = np.array([math.sin(a), math.cos(a), 0.1]); p = H + np.array([0.09 * math.sin(a), 0.05 + 0.074 * math.cos(a), z]); tress(b, f"nape{r}{i}", p - o * 0.01, (0.25 * math.sin(a), 0.3, -1), 0.09, 0.055, o, "head", tones=dark, bend=0.6, flick=0.08, thick=0.45)
    for i, (x, L) in enumerate(((0.0, 0.062), (0.017, 0.044), (-0.017, 0.044))):
        tress(b, f"beard{i}", H + (x, -0.088, -0.094), (x * 8, -0.12, -1), L, 0.034, (0, -1, 0.1), "head", tones=(COAT2, COAT, COAT3), bend=0.3, flick=0.03, thick=0.7)


# ==== the mantle ===============================================================================================================
def mantle(u, s, out=0.0):
    u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); a = (u - 0.5) * 2 * math.pi; q = np.array([0, 0.18, 0.4, 0.65, 1.0, 1.4]); f = lambda v: np.interp(s, q, np.array(v) / SCALE)
    z, x, y, c = f([0.665, 0.642, 0.606, 0.553, 0.47, 0.385]), f([0.052, 0.092, 0.132, 0.142, 0.115, 0.085]) + out, f([0.05, 0.07, 0.088, 0.093, 0.085, 0.068]) + out, f([-0.012, -0.006, 0.0, 0.0, 0.0, 0.004])
    return np.stack([x * np.sin(a), c - y * np.cos(a), z - 0.02 * np.abs(np.sin(a)) ** 3 * np.clip(s - 0.4, 0, 1)], -1)


def add_mantle(b):
    c = lambda v: (lambda u: v + 0 * u); a = lambda u: np.abs(np.cos((u - 0.5) * 2 * math.pi)); front = lambda u: np.clip(np.cos((u - 0.5) * 2 * math.pi), 0, 1)
    tier(b, "mane0", mantle, 15, c(0.1), lambda u: 0.72 + 0.5 * a(u) ** 2.2 + 0.14 * np.clip(-np.cos((u - 0.5) * 2 * math.pi), 0, 1), "body", MANE, deep=0.24, bump=0.013, thick=0.02, per=7, nv=11, seed=3, closed=True, sway=0.4, mix=0.3, tilt=0)
    tier(b, "mane1", lambda u, s: mantle(u, s, 0.011), 13, c(0.0), lambda u: 0.5 + 0.42 * a(u) ** 2, "body", MANE, deep=0.36, bump=0.012, thick=0.018, per=7, nv=8, seed=8, closed=True, sway=0.5, mix=0.35, tilt=0)
    # the points that burn: two great ones off each shoulder and what breaks out beside them
    st = (MANE[1], MANE[1], GREEN)
    for s in (1, -1):
        for i, (deg, h, d, L, w, f) in enumerate(((82, 0.4, (1, -0.15, -0.55), 0.185, 0.105, 0.26), (106, 0.46, (0.95, 0.35, -0.75), 0.165, 0.09, 0.2), (58, 0.5, (0.75, -0.55, -0.8), 0.15, 0.085, 0.2), (84, 0.6, (0.6, -0.1, -1), 0.14, 0.085, 0.16), (128, 0.45, (0.7, 0.6, -0.6), 0.12, 0.06, 0.12), (100, 0.2, (0.9, 0.3, 0.0), 0.1, 0.05, 0.12), (140, 0.12, (0.6, 0.8, 0.1), 0.1, 0.05, 0.12))):
            p = mantle(0.5 + s * deg / 360, h, 0.012); o = unit(p[0], p[1] * 0.7, 0.35 / SCALE * 0.4); tress(b, f"burn{i}{s}", p - o * 0.012, np.array(d) * (s, 1, 1), L, w, o + np.array([0, 0, 0.5]), "body", tones=st if i < 5 else MANE, bend=0.7, flick=f, thick=0.4)


def add_belly(b, tree):
    at = a_.front_of(tree, 0.012, 0.075, 0.12); half = [U(0.0, 0.335), U(0.026, 0.345), U(0.044, 0.37), U(0.045, 0.41), U(0.04, 0.45), U(0.05, 0.5)]; O = spline([(x, z, 0) for x, z in half], per=4)[:, :2].tolist()
    b.add("bellymark", cutout(at, O + [(-x, z) for x, z in O[:0:-1]], 0.004, 0.012, 0.018), BELLY, "body", fuse=False); line(b, at, "midline", [U(0.0, 0.4), U(0.001, 0.43), U(0.0, 0.46)], 0.003, "#46345A", "body", 0.006)


def add_collar(b):
    n = 12; A = np.linspace(0, 2 * math.pi, n, endpoint=False); C = [U(0.105 * math.sin(a), -0.012 - (0.112 if math.cos(a) > 0 else 0.092) * math.cos(a), 0.655 - 0.055 * math.cos(a) - 0.01 * math.cos(a) ** 2) for a in A]
    ring_chain(b, "ring", C, lambda i: (math.sin(A[i]), -math.cos(A[i]), 0.35), 0.0225 / SCALE, 0.0068 / SCALE, (RINGG, RINGP), "body", 1.05)


# ==== the tail =================================================================================================================
TW = unit(0.72, 0.69, 0)
tp = lambda X, Y: (TW * (X - 735) * 0.00125 * (1.0 + 0.55 * min(max((X - 735) / 80, 0), 1)) + np.array([0.0, 0.056, (735 - Y) * 0.00125])) / SCALE


def add_tail(b):
    kw = dict(fuse=False); T = lambda n, L, r: b.add(n, outward(tube(L, np.array(r) / SCALE, seg=14, per=6)), COAT, "tail", **kw)
    stem = [(722, 405), (742, 445), (768, 505), (806, 555), (846, 577), (886, 562), (910, 520), (912, 478), (897, 432), (876, 388), (866, 362)]; T("stem", [tp(*p) for p in stem], [0.022, 0.022, 0.021, 0.0205, 0.0205, 0.0205, 0.0205, 0.0205, 0.0205, 0.0205, 0.0195])
    A = [(880, 396), (858, 352), (836, 300), (829, 250), (842, 205), (862, 175)]; B = [(880, 396), (877, 345), (882, 292), (898, 250), (922, 218), (948, 198)]; T("prongA", [tp(*p) for p in A], [0.018, 0.018, 0.0175, 0.017, 0.0165, 0.018]); T("prongB", [tp(*p) for p in B], [0.018, 0.018, 0.0175, 0.017, 0.0165, 0.018])
    side = np.cross(TW, (0, 0, 1.0)); fc = unit(*(side * (1 if side[1] < 0 else -1)))
    for m, (q, d) in enumerate((((862, 175), (0.62, 0.78)), ((948, 198), (0.72, 0.7)))):
        o, d_ = tp(*q), unit(*(TW * d[0] + np.array([0, 0, d[1]]))); x = unit(*np.cross(d_, fc)); x = x if x[2] > 0 else -x; g = lambda u, v, e=0.0: o + d_ * u + x * v + fc * e
        F = lambda n, P, w, **k_: flame(b, f"fire{m}{n}", [o + (p - o) * 1.3 for p in P], w * 1.3, "tail", fc, stops=FIRE, edges=("#6BEA5C", "#46D044", "#2EA838"), glow=GLOW, flat=0.5, **k_)
        F("a", [g(-0.03, 0.0), g(0.02, -0.004), g(0.075, 0.004), g(0.125, 0.034), g(0.15, 0.085)], 0.046); F("b", [g(-0.02, 0.012), g(0.022, 0.03), g(0.05, 0.05), g(0.066, 0.085)], 0.022); F("c", [g(-0.02, -0.014), g(0.03, -0.03), g(0.07, -0.032), g(0.108, -0.014)], 0.023); F("d", [g(-0.035, 0.008), g(-0.012, 0.028), g(0.006, 0.05)], 0.014)
        for i, (v, L) in enumerate(((0.0, 0.082), (0.017, 0.05), (-0.016, 0.052))):                                      # the coat runs up into the flame in points
            for e in (1, -1):
                b.add(f"wick{m}{i}{e}", lick([g(-0.03, v * 0.5, 0), g(0.0, v * 1.2, 0.02 * e), g(L * 0.7, v * 1.6, 0.031 * e), g(L * 1.2, v * 1.9 + 0.006, 0.0285 * e)], np.array([0.016, 0.015, 0.0085, 0.001]), fc, 0.7), COAT, "tail", **kw)


# ==== all of it ================================================================================================================
EYE = [(-1.05, -0.5), (-0.6, 0.08), (0.0, 0.46), (0.55, 0.72), (1.08, 0.78), (0.92, 0.1), (0.5, -0.55), (-0.1, -0.82), (-0.65, -0.8)]


def munkiregent(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, SCALE * WHOLE); P = P_
    a_.add_trunk(b, P, COAT); a_.add_legs(b, P, COAT, PLUM, toes=False); hand = nailed(b, P, PLUM, PLUM, NAIL); add_head(b)
    n, a = np.array(P["knee"]), np.array(P["ankle"]); g_ = lambda Q, A, B: np.clip(((Q * np.where(Q[:, :1] < 0, (-1, 1, 1), (1, 1, 1)) - A) @ (B - A)) / ((B - A) @ (B - A)), -1, 2)
    b.paint(lambda Q: smoothstep(0.62, 1.0, g_(Q, n, a)) * (Q[:, 2] < 0.2), GREEN, on=["shin", "heel"]); b.paint(lambda Q: inside(-a_.ragged(Q, n, a, 1.12, 7, 0.014), 0.004) * (Q[:, 2] < 0.12), PLUM, on=["shin", "heel", "sole"])

    tree = b.skin(0.0072); add_face(b, tree); add_crown(b); add_hair(b); add_belly(b, tree); add_mantle(b); add_collar(b); add_tail(b)
    burnt = ("#43B844", GREEN, "#7CF26E")
    for i, (dx, dy, dz, d, L) in enumerate(((0.014, 0.028, 0.026, (0.2, 0.42, -1), 0.066), (0.029, 0.006, 0.02, (0.45, 0.1, -1), 0.058))):
        tress(b, f"anklefur{i}", a + (dx, dy, dz), d, L, 0.036, (dx, dy, 0.012), "leg{s}", tones=burnt, bend=0.3, flick=0.04, mirror=True, thick=0.45)
    tress(b, "calf", n * 0.6 + a * 0.4 + (0.006, 0.03, 0.02), (0.1, 0.35, -1), 0.06, 0.05, (0.1, 1, 0.2), "leg{s}", tones=(COAT, COAT, COAT), mirror=True, thick=0.5)
    big = a_.enlarge(b, (0, -0.03, 0.73), 1.09); parts = [(p["name"], len(p["V"]), np.array(p["V"])) for p in k.parts if not p["fuse"]]
    def weigh(Q, W, bi):                                         # the legs' joints lie at the shins: the haunch stays with the hips, the knee and what is under it swing
        f = 1 - smoothstep(0.19 * WHOLE, 0.34 * WHOLE, Q[:, 2])
        for s in "LR":
            w = W[:, bi["leg" + s]].copy(); W[:, bi["leg" + s]] = w * f; W[:, bi["body"]] += w * (1 - f)
        return W
    k.weigh = weigh; ob = b.build(voxel=0.0072, smooth=4, band=0.005, wband=0.024)
    # the tail's root goes with the hips and the rest of it by under half with the tail's bone (whole, its flames cross the face)
    at = len(k.surfaces[k.name][0]); T, B = ob.vertex_groups["tail"], ob.vertex_groups["body"]
    for nm, m, V in parts:
        if nm == "stem":
            for i, q in enumerate(V):
                w = 0.42 * float(smoothstep(0.0, 0.16 * WHOLE, math.hypot(q[1] - 0.05 * WHOLE, q[0]))); T.add([at + i], w, "REPLACE"); B.add([at + i], 1 - w, "REPLACE")
        elif nm.startswith(("prong", "fire", "wick")):
            T.add(list(range(at, at + m)), 0.42, "REPLACE"); B.add(list(range(at, at + m)), 0.58, "REPLACE")
        at += m
    from mathutils.bvhtree import BVHTree
    Q, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(b.back(Q).tolist(), F); p = big(H + np.array([0.0465, -0.1, 0.005]))
    iris = lambda u, v: ramp(0.5 + 0.5 * v + 0.12 * u, [(0, "#FF6BFF"), (0.45, MAGENTA), (1, "#9A14B4")])
    eyes_of(b, skin, p, (0.36, -0.93, 0.04), (0.0325, 0.0215), EYE, [(None, iris, "#F050F0"), (oval(0.13, 0.66, (0.08, 0.0), n=12), INK, None), (oval(0.16, 0.19, (-0.2, 0.3), n=10), "#FFFFFF", None)], INK, brow=(0.2, 0.55), line=0.34, fine=0.011, rim=1.24, base=0.0072)
    # the arms, a mesh of their own, green from the wrist up into the dark; there is no bone but the +X arm's
    a_r, S, E, W = P["arm_r"], P["S"], P["E"], P["W"]
    b.add("shoulder", ell(S + (-0.008, 0, 0), (a_r[0] * 1.1, a_r[0] * 1.1, a_r[0] * 1.15)), COAT, "arm{s}", mirror=True); b.add("arm", tube(a_.arm_line(P), a_r, seg=18), COAT, "arm{s}", mirror=True); hand()
    b.paint(lambda Q: smoothstep(0.55, 0.9, g_(Q, E, W)) * (Q[:, 2] < E[2]), GREEN, on=["arm", "palm"]); b.paint(lambda Q: inside(-a_.ragged(Q, E, W, 1.0, 6, 0.016), 0.004), PLUM, on=["arm", "palm"])
    d = unit(*(W - E)); o = unit(1, 0.3, 0.1); o = unit(*(o - d * (o @ d))); x = np.cross(d, o)
    for i, (t, L) in enumerate(((-0.5, 0.06), (0.6, 0.056))):
        e = o * math.cos(t) + x * math.sin(t); tress(b, f"cuff{i}", W - d * 0.026 + e * 0.025, d + e * 0.14, L, 0.036, e, "arm{s}", tones=(GREENDK if i % 2 else "#43B844", GREEN, "#7CF26E"), bend=0.3, flick=0.03, mirror=True, thick=0.4)
    for i, (t, e, L, w) in enumerate(((0.16, (0.55, 0.85, 0.1), 0.15, 0.044), (0.24, (0.95, 0.4, 0.1), 0.125, 0.04), (0.1, (0.1, 1, 0.1), 0.115, 0.04), (0.36, (0.75, 0.7, 0.0), 0.12, 0.04), (0.34, (0.3, 1, 0.0), 0.11, 0.038))):
        e = unit(*e); tress(b, f"elbow{i}", E + (W - E) * t + e * 0.026, -d * 0.9 + e * 0.24 + np.array([0, 0, 0.3]), L, w, e, "arm{s}", tones=(COAT, "#3FA044", "#74F066"), bend=0.3, flick=0.02, mirror=True, thick=0.45)
    for p in k.parts:
        if p["bone"] == "armL":
            p["bone"] = "body"
    b.build(voxel=0.0072, smooth=4, band=0.006, wband=0.024, name="arms")
    k.export(out)


if __name__ == "__main__":
    munkiregent(*args())
