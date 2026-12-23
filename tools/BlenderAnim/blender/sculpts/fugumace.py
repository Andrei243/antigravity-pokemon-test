# Fugumace (No. 2211 of our own, grown from Qwilfish) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fugumace.py -- <the export's Fugumace.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2211-Fugumace.jpg): Qwilfish's puffer twice as large and always half
# puffed, drawn out behind into a stalk: deep teal over its crown and back, sea green down its cheeks and flanks, a pale
# belly, the borders between them running like water. Round its middle a purple band of thick broken blocks, the flanges
# of a mace. Long spikes curve back from its crown and back, short ones bristle under it, all purple at their points. The
# cross eyes stand in dark rings under two heavy green brows, the pout has sunk to a frown over bulging cheeks; two small
# fins with purple edges and a broad fan of a tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, hull, lathe, ring_band, srgb, inside, unit, polygon, spline, outward, sibling, args

Bird = sibling("glacirune").Bird                       # the kit with a colour for each point of a loose piece
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

TEAL, GREEN, BELLY, BROW = "#23748A", "#70BCA6", "#CDE8E4", "#86CDB4"
BAND, FLANGE, FLANGE_DARK, TIP = "#5B3F7C", "#9A3FA8", "#7B3796", "#93309F"
FIN, FIN_DARK, INK, IRIS, WHITE = "#2A8494", "#1B5A72", "#182430", "#5E7C88", "#EEF6F6"
MAW, LIP = "#4A2B52", "#A6D8CC"

C = np.array([0.0, 0.0, 0.255])
Y = [-0.212, -0.205, -0.185, -0.145, -0.09, -0.03, 0.03, 0.09, 0.145, 0.195, 0.24, 0.285]      # its outline, from the mouth back
R = [0.0, 0.052, 0.098, 0.142, 0.173, 0.189, 0.19, 0.176, 0.146, 0.102, 0.062, 0.042]
_L = spline([(y, r, 0) for y, r in zip(Y, R)], per=6)


def at(phi, y, lift=0.0):
    """A place on the body: phi in degrees round it, 0 at the top and 90 at +X, y how far back; and its normal."""
    r = np.interp(y, _L[:, 0], _L[:, 1]); dr = (np.interp(y + 0.008, _L[:, 0], _L[:, 1]) - np.interp(y - 0.008, _L[:, 0], _L[:, 1])) / 0.016
    a = math.radians(phi); u = np.array([math.sin(a), 0, math.cos(a)])
    n = unit(*(u - np.array([0, dr, 0])))
    return C + u * r * np.array([1.04, 1, 1]) + np.array([0, y, 0]) + n * lift, n


def tones(P):
    """How far each point lies over the border of the back's teal and over the belly's (in metres), both borders wavy."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2] - C[2]
    s = np.arctan2(np.abs(x), 1e-3 + np.abs(z)) + 0.0
    wave = 0.016 * np.sin(y * 46 + 1.0) + 0.011 * np.sin(y * 95 + s * 3 + (x > 0) * 1.3)
    front = 0.092 + 0.02 * np.cos(x * 40) * (np.abs(x) < 0.12)                               # over the brows, lower between them
    back = np.interp(y, [0.0, 0.08, 0.15, 0.2, 0.26], [0.075, 0.05, 0.015, -0.02, -0.06])
    teal = z - np.where(y < 0, front + 0.35 * wave, back + wave)
    pale = z - np.interp(y, [-0.22, -0.14, -0.05, 0.05, 0.15, 0.22, 0.27], [-0.012, -0.05, -0.082, -0.095, -0.07, -0.04, -0.08]) - 0.3 * wave
    return teal, pale


def skin(p):
    t, b = tones(np.array(p)[None])
    return TEAL if t[0] > 0 else BELLY if b[0] < 0 else GREEN


def add_body(b):
    b.add("body", lathe(C, (0, 1, 0), [(max(r, 0) * 1.0, y) for y, r in _L[:, :2]][:-1] + [(0.04, 0.285), (0, 0.286)], seg=64), GREEN, "body")
    b.k.parts[-1]["V"] = (b.k.parts[-1]["V"] - C) * np.array([1.04, 1, 1]) + C
    b.add("cheek", ell(at(106, -0.128)[0] - (0.012, -0.012, 0), (0.062, 0.058, 0.055)), GREEN, "body", mirror=True)
    b.add("snout", ell(C + (0, -0.194, 0.006), (0.07, 0.034, 0.045)), GREEN, "body")
    b.add("lip", tube([C + p for p in ((-0.07, -0.193, -0.034), (-0.043, -0.221, 0.008), (0, -0.233, 0.03), (0.043, -0.221, 0.008), (0.07, -0.193, -0.034))], [0.009, 0.0125, 0.014, 0.0125, 0.009]), LIP, "body")
    b.add("chin", tube([C + p for p in ((-0.045, -0.2, -0.045), (0, -0.216, -0.028), (0.045, -0.2, -0.045))], [0.01, 0.0125, 0.01]), LIP, "body")
    # the brows: heavy rolls coming down over the eyes to the nose
    P = [at(*p)[0] for p in ((60, -0.118), (45, -0.128), (32, -0.156), (24, -0.186))]
    b.add("brow", tube([P[0] + (0, 0, 0.01), P[1] + (0.003, 0, 0.012), P[2] + (0.004, -0.006, -0.012), P[3] + (0.002, -0.006, -0.03)], [0.016, 0.027, 0.025, 0.015]), BROW, "body", mirror=True)
    # the borders, over everything but the brows and the lips
    skinned = ["body", "cheek", "snout"]
    b.paint(lambda P: inside(-tones(P)[0], 0.004), TEAL, on=skinned)
    b.paint(lambda P: inside(tones(P)[1], 0.004), BELLY, on=skinned)
    for phi, y, r in ((18, 0.12, 0.024), (40, 0.165, 0.017), (-24, 0.1, 0.02), (-42, 0.15, 0.024), (-12, 0.17, 0.014), (62, 0.2, 0.013)):
        p = at(phi, y)[0]
        b.paint(lambda P, p=p, r=r: inside(np.linalg.norm((P - p) * (1, 0.75, 1), axis=1) - r, 0.004), GREEN, on=["body"])


def add_mace(b):
    """The band round its middle and the broken blocks that stand on it."""
    y0 = 0.005; r = 0.196
    V, F = ring_band(C + (0, y0, 0), (0, 1, 0), lambda v: r + 0.006 * np.sin(np.pi * v), 0.052, thick=0.018)
    b.add("band", ((V - C) * (1.04, 1, 1) + C, F), BAND, "body", fuse=False, surface="shell")
    rs = np.random.RandomState(2211); n = 18
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        u, t = np.array([math.sin(a) * 1.02, 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]); y = np.array([0, 1.0, 0])
        o = C + (0, y0, 0) + u * r; h = 0.056 * rs.uniform(0.92, 1.08); P = []
        for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            P.append(o + t * s * 0.028 + y * q * 0.027 - u * 0.004)
            P.append(o + t * (s * 0.0145 * rs.uniform(0.75, 1.2) + rs.uniform(-0.003, 0.003)) + y * q * 0.015 * rs.uniform(0.8, 1.2) + u * (h - rs.uniform(0, 0.012)))
        b.add(f"flange{i}", hull(P, merge=1), FLANGE if i % 3 else FLANGE_DARK, "body", fuse=False, surface="metal")


# round the body, how far back, how long, how thick; the long ones curve back
SPIKES = [(8, -0.115, 0.082, 0.0165), (-20, -0.105, 0.088, 0.0165), (36, -0.08, 0.084, 0.0165), (-46, -0.075, 0.08, 0.016), (-3, -0.05, 0.05, 0.013), (62, -0.06, 0.045, 0.012), (-68, -0.06, 0.045, 0.012),
          (-12, 0.065, 0.094, 0.018), (20, 0.07, 0.094, 0.018), (-36, 0.08, 0.082, 0.017), (48, 0.085, 0.082, 0.017), (3, 0.115, 0.086, 0.017), (30, 0.125, 0.075, 0.016), (-26, 0.135, 0.078, 0.016),
          (8, 0.17, 0.068, 0.015), (-58, 0.13, 0.066, 0.015), (66, 0.13, 0.066, 0.015), (-10, 0.215, 0.05, 0.012), (24, 0.21, 0.05, 0.012),
          (86, 0.075, 0.056, 0.014), (-84, 0.075, 0.056, 0.014), (92, 0.14, 0.058, 0.014), (-90, 0.145, 0.058, 0.014), (108, 0.1, 0.056, 0.014), (-108, 0.1, 0.056, 0.014),
          (128, 0.075, 0.064, 0.015), (-128, 0.075, 0.064, 0.015), (120, 0.16, 0.06, 0.014), (-122, 0.16, 0.06, 0.014), (150, 0.085, 0.062, 0.015), (-150, 0.085, 0.062, 0.015), (178, 0.09, 0.06, 0.015),
          (143, 0.155, 0.058, 0.014), (-160, 0.15, 0.058, 0.014), (168, 0.19, 0.05, 0.013)]
UNDER = [(180, -0.12, 0.034, 0.0095), (160, -0.1, 0.038, 0.01), (-160, -0.1, 0.038, 0.01), (142, -0.115, 0.034, 0.0095), (-142, -0.115, 0.034, 0.0095), (126, -0.075, 0.036, 0.01), (-126, -0.075, 0.036, 0.01),
         (170, -0.16, 0.028, 0.0085), (-152, -0.16, 0.028, 0.0085), (175, -0.06, 0.04, 0.011), (148, -0.055, 0.04, 0.011), (-150, -0.055, 0.04, 0.011)]


def add_spikes(b):
    for i, (phi, y, L, r) in enumerate(SPIKES + UNDER):
        p, n = at(phi, y); under = i >= len(SPIKES)
        back = np.array([0, 1.0, 0]) * (0.35 if y > 0 else 0.12) if not under else np.array([0, 0.1, 0])
        d = unit(*(n + back)); bend = unit(*(back + (0, 0.25, 0)))
        P = [p - n * 0.014, p + d * L * 0.4, p + d * L * 0.75 + bend * L * 0.06, p + d * L + bend * L * 0.2]
        V, F = tube(P, [r * 1.12, r * 0.74, r * 0.4, 0.0014], seg=9, per=3)
        t = np.clip(((V - p) @ d) / L, 0, 1)
        w = np.clip((t - (0.42 if under else 0.38)) / 0.24, 0, 1)[:, None]
        base = BELLY if skin(p) == BELLY and under else FIN if tones(p[None])[0][0] > -0.05 else GREEN
        b.add(f"spike{i}", outward((V, F)), None, "body", tint=srgb(base) * (1 - w) + srgb(TIP) * w, fuse=False, surface="shell")


def fan(b, name, bone, o, d, up, L, h0, h1, thick=0.013, pleats=7, bulge=0.2, mirror=False, base=FIN, dark=FIN_DARK, rim=0.86):
    """A pleated fin: from o along d, h0 half high at its root and h1 at its end, its edge a purple rim."""
    o, d = np.array(o, float), unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); n = np.cross(d, up)
    U = np.array([0, 0.18, 0.36, 0.54, 0.7, rim - 0.012, rim + 0.012, 0.95, 1.0]); nv = pleats * 6 + 1
    def surf(u, v):
        u = np.interp(u, np.linspace(0, 1, len(U)), U); s = 2 * v - 1
        half = h0 + (h1 - h0) * np.sin(np.clip(u, 0, 1) * np.pi / 2) ** 1.15
        out_ = L * u * (1 - bulge * s * s * u) - 0.05 * L * u ** 6 * (np.cos(pleats * 2 * np.pi * v) < -0.86)
        fold = 0.004 * np.cos(pleats * 2 * np.pi * v) * np.clip(u * 2, 0, 1)
        return o + out_[..., None] * d + (s * half)[..., None] * up + fold[..., None] * n
    V, F = sheet(surf, len(U), nv, thick)
    u, v = np.meshgrid(U, np.linspace(0, 1, nv), indexing="ij")
    groove = np.clip((-np.cos(pleats * 2 * np.pi * v) - 0.35) * 1.8, 0, 1) * (u > 0.1)
    Cc = srgb(base)[None, None] * (1 - groove[..., None]) + srgb(dark)[None, None] * groove[..., None]
    Cc = np.where((u > rim)[..., None], srgb(TIP)[None, None], Cc).reshape(-1, 3)
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([Cc, Cc]), fuse=False, mirror=mirror, surface="skin")


def fugumace(src, out):
    k = Kit(src, coat="scales")
    b = Bird(k)
    add_body(b)
    add_mace(b)
    add_spikes(b)
    d = unit(0.55, 0.83, 0.0)                                       # the tail's plane: back and out to +X
    b.add("stalk", tube([C + (0, 0.25, 0), C + (0.004, 0.29, 0), C + (0.02, 0.325, 0)], [0.05, 0.04, 0.034]), TEAL, "tail")
    fan(b, "tail", "tail", C + (0.008, 0.302, 0), d, (0, 0, 1), 0.15, 0.036, 0.122, thick=0.016, pleats=8)
    p, n = at(97, -0.075)
    b.add("finroot", ell(p, (0.024, 0.028, 0.026)), GREEN, "body", mirror=True)
    fan(b, "fin", "body", p + n * 0.006, unit(0.86, 0.42, 0.05), (0, 0, 1), 0.085, 0.02, 0.054, thick=0.011, pleats=4, mirror=True, base=GREEN, dark="#3E9490")

    # --- the frown, open a little ---
    k.decal(C + (0, -0.236, -0.003), (0, -1, -0.05), (0.05, 0.028), MAW, eps=0.004, rings=12, segs=72,
            outline=polygon([(-1, -0.95), (-0.62, 0.05), (0, 0.62), (0.62, 0.05), (1, -0.95), (0.5, -0.62), (0, -0.4), (-0.5, -0.62)]))
    # --- the dark rings under the eyes, there whatever the eye does ---
    ep, en = at(63, -0.142)
    en = unit(*(en + (0, -0.25, 0)))
    CG, CI = srgb(GREEN), srgb("#22404C")
    def bags(u, v):
        r = np.hypot(u, v); w = inside(r - 0.68, 0.02) + inside(np.abs(r - 0.87) - 0.06, 0.02) * inside(v + 0.05 * 0, 0.08)
        return CG * (1 - np.clip(w, 0, 1))[:, None] + CI * np.clip(w, 0, 1)[:, None]
    for s in (1, -1):
        k.decal(ep * (s, 1, 1) + (0, 0, -0.004), en * (s, 1, 1), (0.062, 0.066), bags if s > 0 else (lambda u, v: bags(-u, v)), eps=0.0026, rings=48, segs=96,
                outline=lambda t: 1.0 if math.sin(t) < 0 else 1 - 0.45 * math.sin(t))
    b.build(voxel=0.0056, smooth=4, band=0.006, wband=0.04)

    CW, CR, CB, CK = srgb(WHITE), srgb(IRIS), srgb("#A9C4C8"), srgb(INK)
    EYE = [(-1.0, -0.2), (-0.4, 0.12), (0.3, 0.5), (0.8, 0.76), (1.0, 0.42), (1.0, -0.3), (0.62, -0.84), (0.0, -1.0), (-0.62, -0.84), (-1.0, -0.36)]
    def look(u, v):
        c = np.tile(CW, (len(u), 1)); q = np.hypot(u + 0.1, (v + 0.14) * 0.95)
        c[q < 0.6] = CB
        c[q < 0.52] = CR
        c[q < 0.33] = CK
        c[np.hypot(u + 0.3, v - 0.12) < 0.15] = (1, 1, 1)
        return c
    E = [(steady(k, ep * (s, 1, 1), en * (s, 1, 1), reach=0.0022), en * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.041, 0.04), EYE, look, GREEN, INK, rimwide=1.14, shut=1.08, line=0.16, rings=20, segs=72, lift=-0.0018))
    k.export(out)


if __name__ == "__main__":
    fugumace(*args())
