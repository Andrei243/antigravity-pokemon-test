# Nightrill, the young nightingale (Carpathia No. 10011), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py), on Acvilet's frame (acvilet.py, through sibling("acvilet")):
#   blender --background --factory-startup --python sculpts/nightrill.py -- <the export's Nightrill.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10011-Nightrill.jpg) and its brief (CP-dex-1, "11. Nightrill"): a
# small slim songbird that leans into its song, its round head turned aside and the thin bill open with the light of the
# song in it: a pale brow and a pale ring about a dark round eye, a cream throat warm at its foot, a cream breast strewn
# with brown drops; folded wings laid in rows of feathers that run to a point past the rump; and its tail, held up behind
# it in a great open fan of nine pointed feathers, crossed by a pale band between two dark ones and, nearer the root, by
# fine lines like a stave; short feathered thighs and long thin dark legs.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

av = sibling("acvilet")
m, gl, Fur, Dress, look, plume, coat, hood, leg, beak, mix = av.m, av.gl, av.Fur, av.Dress, av.look, av.plume, av.coat, av.hood, av.leg, av.beak, av.mix
ROUND, LEAF, UP = av.ROUND, av.LEAF, av.UP

BROWN, BROWNLT, BROWNDK, CREAM, CREAMDK, GLOW = "#B4703F", "#CB8A52", "#8E5630", "#F3E4C2", "#C69F84", "#F2A65A"
RUS, RUSLT, RUSDK, TIP, BAND, PALE = "#A95530", "#C1703E", "#83401F", "#8E3A1E", "#4E2C1C", "#E2AE86"
LEG, CLAW, BEAK, BEAKLT, INK, IRIS, SPOT, SONG = "#584039", "#3C2C29", "#54474A", "#7C6C68", "#150F0D", "#4A2C1E", "#7A583E", "#FFC878"
RIGHT = np.array([0.853, 0.522, 0])                                    # across the picture of the game's front camera
U = 0.00062                                                            # the picture's pixels on the model


def trunk(k):
    k.add("body", ell((0, 0.018, 0.222), (0.076, 0.128, 0.08), rot=(-30, 0, 0)), BROWN, "body")
    k.add("chest", ell((0, -0.062, 0.262), (0.077, 0.075, 0.082)), BROWN, "body")
    k.add("rump", ell((0, 0.115, 0.205), (0.045, 0.068, 0.043), rot=(8, 0, 0)), BROWN, "tail")
    k.add("neck", tube([(0, -0.06, 0.29), (0, -0.082, 0.335), (0, -0.092, 0.372)], [0.071, 0.06, 0.053]), BROWN, "head")
    for s, b, y in ((1, "R", 0.012), (-1, "L", -0.022)):
        k.add(f"thigh{b}", tube([(0.038 * s, y + 0.012, 0.185), (0.044 * s, y + 0.012, 0.15), (0.047 * s, y + 0.016, 0.116)], [0.041, 0.03, 0.0155]), BROWN, f"leg{b}")


def head(k):
    H = m.Head((0, -0.096, 0.386), -7, 30, 1.0)
    k.add("skull", H.put(ell((0, 0.002, 0.0), (0.056, 0.063, 0.055))), BROWN, "head")
    k.add("muzzle", H.put(ell((0, -0.047, -0.008), (0.028, 0.028, 0.026))), BROWN, "head")
    beak(H, k, "beaklow", [(0, -0.044, -0.018), (0, -0.082, -0.033), (0, -0.115, -0.047)], [0.0165, 0.0105, 0.001], [(0, BEAKLT), (1, BEAK)], wide=0.95)
    beak(H, k, "beak", [(0, -0.044, -0.002), (0, -0.084, 0.003), (0, -0.126, -0.002)], [0.0205, 0.0125, 0.001], [(0, BEAKLT), (0.5, BEAK), (1, CLAW)], wide=0.85)
    k.add("mouth", outward(H.put(tube([(0, -0.036, -0.011), (0, -0.068, -0.014), (0, -0.096, -0.021)], [0.0165, 0.01, 0.002], seg=12))), SONG, "head", fuse=False, glow=SONG, surface="shell")
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((0.0125 * s, -0.073, 0.0085), (0.0024, 0.006, 0.0026), sub=2)), CLAW, "head", fuse=False, surface="shell")
    return H


def skin(H):
    def f(P, C):
        x, y, z = P.T; q = (P - H.o) @ H.M; th = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); up = q[:, 2]; hd = (z > 0.32) & (np.linalg.norm(q, axis=1) < 0.078)
        # the cream front, its edge torn, from the throat to between the legs, warm and dark at its foot
        t = np.arctan2(np.abs(x), -(y - np.interp(z, [0.2, 0.29, 0.35], [0.05, -0.02, -0.075]))); D = np.array(C)
        front = inside(t - np.interp(z, [0.14, 0.18, 0.25, 0.33], [0.5, 0.62, 0.72, 0.8]) - 0.04 * tri(z * 60), 0.03) * (~hd)
        D = mix(D, CREAM, front); D = mix(D, CREAMDK, front * smoothstep(0.205, 0.165, z + 0.12 * np.clip(y, -0.1, 0.1)))
        glow = np.exp(-((P - np.array([-0.02, -0.142, 0.302])) ** 2).sum(1) / 0.034 ** 2)
        pale = inside(up + 0.016 - 0.03 * np.clip(0.8 - th, 0, 1), 0.005) * inside(th - 1.35 - 0.1 * tri(up * 30), 0.05)
        D = mix(D, CREAM, hd * pale)
        brow = inside(np.abs(up - 0.0245 - 0.01 * np.sin(np.clip(th, 0, 1.7) * 1.6)) - 0.0072 * np.interp(th, [0.2, 0.5, 1.2, 1.7], [0.4, 1, 1, 0]), 0.0025) * inside(th - 1.7, 0.04)
        D = mix(D, "#EFD3A4", hd * brow)
        lore = inside(np.abs(up - 0.004 - 0.006 * th) - 0.005, 0.003) * inside(th - 0.6, 0.05)
        D = mix(D, BROWNDK, hd * lore * 0.85)
        return mix(D, GLOW, np.clip(glow * 1.3, 0, 0.9) * (y < 0))
    return f


def feathers(k, F, H):
    w = dict(ridge=0.1, flick=0.12, wild=0.35, sharp=0.95, sway=0.06)
    # the breast: short falls of cream over one another, and the drops that lie on them
    coat(F, "breast", [(0.19, 0.2, 0.0, -44, 44, 6, 0.024, 0.024, "#E3CBA6", "body"), (0.222, 0.232, -0.01, -48, 48, 6, 0.024, 0.024, CREAM, "body"), (0.255, 0.262, -0.02, -48, 48, 6, 0.024, 0.024, "#EEDDB8", "body"), (0.29, 0.292, -0.03, -46, 46, 6, 0.024, 0.022, CREAM, "body")], **w)
    coat(F, "throat", [(0.322, 0.325, -0.05, -52, 52, 6, 0.026, 0.02, "#F2C88E", "head")], **w)
    coat(F, "rumpfall", [(0.175, 0.178, 0.1, 100, 260, 5, 0.03, 0.022, BROWNDK, "tail"), (0.2, 0.202, 0.1, 100, 260, 5, 0.032, 0.022, BROWN, "tail"), (0.222, 0.224, 0.08, 104, 256, 5, 0.034, 0.024, BROWNLT, "tail")], **w)
    coat(F, "mantle", [(0.25, 0.25, 0.04, 116, 244, 6, 0.034, 0.028, BROWNDK, "body"), (0.285, 0.283, 0.0, 108, 252, 6, 0.034, 0.028, BROWN, "body"), (0.32, 0.318, -0.03, 104, 256, 6, 0.034, 0.026, BROWNLT, "head"), (0.35, 0.348, -0.06, 104, 256, 6, 0.03, 0.022, BROWN, "head")], **w)
    for s, b, y in ((1, "R", 0.012), (-1, "L", -0.022)):
        for r, (z, R_, col) in enumerate(((0.126, 0.018, BROWNDK), (0.146, 0.028, BROWN))):
            line = [np.array([0.045 * s + s * math.cos(q) * R_, y + 0.014 + math.sin(q) * R_, z]) for q in np.radians(np.linspace(-120, 130, 13))]
            F.tier(f"trouser{b}{r}", line, (0.05 * s, 0, -1), 6, 0.022, 0.014, col, f"leg{b}", **w)
    hood(F, H, "nape", ((0.052, -160, 160, 8, 0.03, 0.022, 0.15, 0.9, BROWN), (0.036, -140, 140, 8, 0.03, 0.022, 0.18, 0.5, BROWNLT), (0.014, -118, 118, 8, 0.03, 0.02, 0.2, 0.2, BROWN), (-0.012, -76, 76, 6, 0.027, 0.018, 0.2, 0.0, BROWNLT), (-0.034, -46, 46, 4, 0.02, 0.014, 0.15, 0.0, BROWN)), (0.056, 0.063, 0.055), **w)
    R = np.random.RandomState(11); V0, G = ell((0, 0, 0), (1, 1, 1), sub=2); V0 = np.asarray(V0)
    for r, (z, n, wide) in enumerate(((0.286, 5, 42), (0.264, 6, 44), (0.242, 6, 44), (0.219, 6, 42), (0.197, 5, 36), (0.178, 3, 20))):
        for i in range(n):
            a = (i + 0.5 + R.uniform(-0.22, 0.22)) / n * 2 * wide - wide; p, q = gl.cast(F.tree, a, z + R.uniform(-0.005, 0.005), -0.01)
            if p is not None:
                sz = R.uniform(0.0038, 0.0056); e1 = unit(*np.cross((0, 0, 1.0), q)); e2 = np.cross(q, e1)
                k.add(f"dot{r}{i}", (p + q * 0.0062 + V0[:, :1] * e1 * sz + V0[:, 1:2] * e2 * sz * 1.45 + V0[:, 2:] * q * 0.0034, G), SPOT, "body", fuse=False)


def wings(d):
    """A folded wing: a curved shield along the flank (along it 0 to 1, across it -1 the lower edge to 1 the upper), its rows
    of feathers laid over one another and running to its point."""
    L = spline([(0.062, -0.075, 0.285), (0.082, 0.0, 0.253), (0.077, 0.115, 0.203), (0.04, 0.268, 0.13)], n=101); T = np.gradient(L, axis=0); g = np.linspace(0, 1, 101)
    def at(a, b, off=0.0):
        c = np.array([np.interp(a, g, L[:, j]) for j in range(3)]); t = unit(*[np.interp(a, g, T[:, j]) for j in range(3)]); n = unit(*(np.array([1.0, 0, 0.12]) - t * (np.array([1.0, 0, 0.12]) @ t)))
        w = np.interp(a, [0, 0.12, 0.35, 0.62, 0.85, 1], [0.03, 0.05, 0.064, 0.05, 0.026, 0.006])
        return c + np.cross(n, t) * w * b + n * (off + 0.02 * (1 - b * b) * math.sin(math.pi * min(1, a * 1.3 + 0.12)))
    n = np.array([1.0, 0, 0.12])
    def lay(name, a0, b0, a1, b1, half, col, off, shape=ROUND, thick=0.009):
        P = [at(a0 + (a1 - a0) * t, b0 + (b1 - b0) * t, off + 0.002 * t) for t in np.linspace(0, 1, 6)]
        plume(d, name, "wing{s}", P, half, col, n, shape, thick, tilt=-7, mirror=True)
    d.add("wingbase", outward(tube([at(a, 0, -0.012) for a in (0.0, 0.14, 0.34, 0.55, 0.75)], [0.022, 0.037, 0.042, 0.03, 0.01], seg=16)), BROWN, "wing{s}", mirror=True, fuse=False)
    P1 = [look([(0, BROWNDK), (0.8, c), (1, e)], heart=[(0, BROWNDK), (1, "#D69A62")], shade=0.2) for c, e in (("#A4653A", BROWNLT), ("#8F552F", "#B4703F"))]
    P2 = [look([(0, BROWNDK), (0.55, c), (1, e)], heart=[(0, BROWNDK), (1, "#D99C64")], shade=0.16) for c, e in ((BROWN, "#D29660"), ("#9E6137", "#C07C48"))]
    for i in range(6):                                                  # the long ones, the lowest first
        lay(f"quill{i}", 0.3, -0.75 + 0.24 * i, 1.0 - 0.075 * i, -0.4 + 0.2 * i, 0.0145, P1[i % 2], 0.001 + 0.0022 * i, av.FINGER)
    for i in range(6):
        lay(f"second{i}", 0.2, -0.86 + 0.32 * i, 0.68 - 0.02 * i, -0.86 + 0.36 * i, 0.016, P1[(i + 1) % 2], 0.015 + 0.001 * i)
    for r, (a0, a1, off) in enumerate(((0.12, 0.5, 0.0205), (0.06, 0.36, 0.0255), (0.0, 0.23, 0.0295))):
        for i in range(5):
            b = -0.86 + 0.42 * i + 0.1 * (r % 2); lay(f"covert{r}{i}", a0, b * 0.9, a1 - 0.03 * abs(b), b, 0.0165, P2[(i + r) % 2], off + 0.0008 * (i % 2))
    d.add("shoulder", ell(at(0.09, 0.05, 0.004), (0.0235, 0.046, 0.037), rot=(-28, 0, 0)), BROWN, "wing{s}", mirror=True, fuse=False)


FAN = ((0, 0.24), (0.3, 0.52), (0.56, 0.86), (0.72, 1), (0.84, 0.84), (0.93, 0.44), (1, 0.02))


def fan(d):
    o = np.array([0.018, 0.152, 0.252]); n = unit(0.5, -0.83, 0.12)
    for i, (r, u, h) in enumerate(((-94, 196, 34), (-52, 278, 36), (12, 345, 38), (92, 384, 42), (170, 392, 46), (250, 362, 46), (312, 300, 44), (346, 214, 42), (330, 112, 36))):
        L = math.hypot(r, u); e = (RIGHT * r + UP * u) / L; b = lambda a, z: (a / L, z / L)
        bars = [(*b(284, 303), BAND), (*b(262, 281), PALE), (*b(241, 260), BAND)] + [(*b(q, q + 5), BAND) for q in (168, 183, 198)]
        bars = [(p, min(q, 0.96), c) for p, q, c in bars if p < 0.9]
        col = look([(0, RUSDK), (0.3, RUS), (0.72, RUSLT if i % 2 else "#B66436"), (0.84, TIP), (1, "#7A2F18")], bars=bars, shade=0.1)
        back = np.array([0, 0.03, 0]) - n * 0.0022 * (i - 4)
        P = [o + e * L * U * t + back * t + (RIGHT * u - UP * r) / L * L * U * 0.05 * math.sin(math.pi * t) * np.sign(r - 90) * min(1, abs(r - 90) / 150) for t in np.linspace(0, 1, 6)]
        plume(d, f"fan{i}", "tail", P, h * U, col, n, FAN, 0.0085, tilt=5, n=9)
    T = [look([(0, BROWNDK), (0.6, c), (1, RUSLT)]) for c in (RUS, BROWN)]
    for sg in (1, -1):                                                  # the tuft at its root, before and behind
        for i, (r, u) in enumerate(((-34, 84), (4, 104), (48, 116), (88, 96), (108, 62), (100, 18))):
            e = (RIGHT * r + UP * u) * U; p = o - (RIGHT * 14 + UP * 22) * U
            plume(d, f"tuft{'fb'[sg < 0]}{i}", "tail", [p, p + e * 0.55 + n * sg * 0.011, p + e + n * sg * 0.01], 0.0145, T[i % 2], n * sg, ROUND, 0.011)
    W = look([(0, CREAMDK), (0.5, CREAM), (1, "#FFF6E2")])
    for i, (r, u) in enumerate(((78, -46), (108, -30), (52, -56), (126, -8))):
        e = (RIGHT * r + UP * u) * U * 0.9; p = o + np.array([-0.012, -0.03, -0.034])
        plume(d, f"white{i}", "tail", [p, p + e * 0.6 - UP * 0.003, p + e], 0.0125, W, (0.4, -0.7, 0.5), LEAF, 0.013)


def nightrill(src, out):
    k = Kit(src, coat="fur"); d = Dress(k, 0.0)
    trunk(k); H = head(k)
    F = Fur(k, 0.0046, 4, seed=11)
    feathers(k, F, H); wings(d); fan(d)
    leg(d, "shin", "R", (0.047, 0.022, 0.134), (0.0495, 0.05, 0.079), (0.054, 0.0, 0.0105), [0.0098, 0.0108, 0.0072, 0.0084], LEG, CLAW, L=0.054, r=0.0066, claw=0.019, turn=4)
    leg(d, "shin", "L", (-0.047, -0.012, 0.134), (-0.0505, 0.014, 0.079), (-0.06, -0.042, 0.0105), [0.0098, 0.0108, 0.0072, 0.0084], LEG, CLAW, L=0.054, r=0.0066, claw=0.019, turn=-8)
    m.build(k, skin(H), voxel=0.0046, smooth=4, band=0.0055, wband=0.025)
    E = av.eye_places(k, H, (0.037, -0.04, 0.0095), (0.8, -0.58, 0.12))
    O = [(math.cos(a) * (1 + 0.1 * math.cos(a)), math.sin(a) * 0.96) for a in np.linspace(0, math.tau, 24, endpoint=False)]
    eye = av.round_eye([(0, "#7A4A30"), (0.4, IRIS), (1, INK)], INK, INK, at=(-0.05, 0.05), size=0.58, glint=((-0.3, 0.36, 0.26), (0.28, -0.4, 0.13)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (0.0185, 0.0185), O, eye, BROWN, {"Open": "#F1DCB4", "Fierce": BROWN}.get(s, INK), rimwide=1.3, shut=1.0, line=0.17, rings=20, segs=60))
    k.export(out)


if __name__ == "__main__":
    nightrill(*args())
