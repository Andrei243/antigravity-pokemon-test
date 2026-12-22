# Cormoran, the cormorant of the delta (Carpathia No. 10155), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py), on Acvilet's frame (acvilet.py, through sibling("acvilet")):
#   blender --background --factory-startup --python sculpts/cormoran.py -- <the export's Cormoran.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10155-Cormoran.jpg) and its brief (CP-dex-3b, "155. Cormoran"): a
# dark fisher that stands with its wings hung open to dry: an oily green sheen over black; a long neck in an S, a flat head
# with a shaggy crest blown back off its nape, a burning turquoise eye slit like a cat's, a long grey bill hooked at its
# end and a bare yellow pouch under it; a breast of long wet locks; the wings lifted at the wrist to the height of the face
# and falling from there like a cloak, a shaggy tuft on the wrist, long green feathers outside, torn navy ones within; big
# webbed clawed feet and a long ragged tail. (The snag it stands on in the picture is no part of it.)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, outward, args, sibling

av = sibling("acvilet")
m, gl, Fur, Dress, look, plume, Wing, coat, hood, leg, beak, mix = av.m, av.gl, av.Fur, av.Dress, av.look, av.plume, av.Wing, av.coat, av.hood, av.leg, av.beak, av.mix
FINGER, ROUND, LEAF, UP = av.FINGER, av.ROUND, av.LEAF, av.UP

BODY, BODYDK, NECK, SHEEN, SHEENLT, SHEENHI = "#17262B", "#0F1A20", "#152429", "#1E3934", "#2A5148", "#4B8472"
QUILL, QUILL2, QUILLHI, NAVY, NAVYLT, NAVYDK = "#1A2F29", "#132321", "#2F5748", "#1A294A", "#2A406D", "#111A33"
MASK, YELLOW, YELLOWDK, SCALE = "#121C26", "#F7CE2E", "#D79F1E", "#5E9E8C"
BEAK, BEAKLT, BEAKDK, LEG, WEB, CLAW, EYE, EYELT, INK = "#5E676C", "#8A9498", "#33393E", "#4B5559", "#353E44", "#23282C", "#1FC9B8", "#9FFFEA", "#081014"
RAG = ((0, 0.5), (0.15, 0.8), (0.4, 1), (0.7, 0.92), (0.84, 0.62), (0.94, 0.26), (1, 0.02))
U = 0.00118                                                            # the picture's pixels on the model


def trunk(k):
    k.add("body", ell((0, 0.012, 0.365), (0.083, 0.088, 0.142), rot=(-14, 0, 0)), BODY, "body")
    k.add("chest", ell((0, -0.03, 0.475), (0.087, 0.08, 0.1), rot=(-8, 0, 0)), BODY, "body")
    k.add("rump", ell((0, 0.075, 0.285), (0.05, 0.062, 0.07), rot=(-24, 0, 0)), BODY, "tail")
    # the S of the neck: back off the breast, up, and forward again into the head
    k.add("neck", tube([(0, -0.035, 0.525), (0, -0.034, 0.595), (0, 0.008, 0.66), (0, 0.022, 0.725), (0, -0.02, 0.785)], [0.074, 0.058, 0.045, 0.043, 0.047]), NECK, "head")
    for s, b, y in ((1, "R", 0.014), (-1, "L", -0.026)):
        k.add(f"thigh{b}", tube([(0.042 * s, y + 0.012, 0.31), (0.052 * s, y + 0.004, 0.245), (0.055 * s, y + 0.006, 0.19)], [0.057, 0.044, 0.024]), BODY, f"leg{b}")


def head(k):
    H = m.Head((0, -0.046, 0.8), 8, 30, 1.18)
    k.add("skull", H.put(ell((0, 0.004, 0.002), (0.05, 0.07, 0.046))), NECK, "head")
    k.add("muzzle", H.put(ell((0, -0.056, -0.008), (0.03, 0.036, 0.027))), MASK, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"brow{b}", H.put(tube([(0.012 * s, -0.072, 0.014), (0.031 * s, -0.052, 0.029), (0.045 * s, -0.018, 0.031), (0.048 * s, 0.018, 0.024)], [0.0065, 0.0105, 0.0095, 0.003])), SHEEN, "head")
    k.add("pouch", H.put(tube([(0, -0.082, -0.026), (0, -0.044, -0.045), (0, -0.018, -0.07)], [0.0145, 0.0265, 0.018])), YELLOW, "head")
    beak(H, k, "beaklow", [(0, -0.056, -0.02), (0, -0.125, -0.028), (0, -0.192, -0.034)], [0.0195, 0.0125, 0.004], [(0, YELLOWDK), (0.25, BEAKLT), (1, BEAKDK)], wide=0.92)
    beak(H, k, "beak", [(0, -0.058, 0.001), (0, -0.118, -0.004), (0, -0.178, -0.012), (0, -0.218, -0.024), (0, -0.226, -0.056), (0, -0.21, -0.084)], [0.0235, 0.017, 0.014, 0.0145, 0.0085, 0.001], [(0, BEAKLT), (0.4, BEAK), (0.75, BEAK), (1, BEAKDK)], wide=0.88)
    for s in (1, -1):                                                  # the bare yellow corner of the mouth, back under the eye
        k.add(f"gape{s}", outward(H.put(tube([(0.0165 * s, -0.09, -0.018), (0.029 * s, -0.056, -0.022), (0.042 * s, -0.012, -0.02)], [0.003, 0.0105, 0.0065], seg=10, per=4))), YELLOW, "head", fuse=False, surface="shell")
        k.add(f"groove{s}", outward(H.put(tube([(0.0165 * s, -0.082, 0.011), (0.0135 * s, -0.13, 0.002), (0.0105 * s, -0.168, -0.009)], [0.0016, 0.0024, 0.0012], seg=6, per=3))), BEAKDK, "head", fuse=False, surface="shell")
    return H


def skin(H):
    def f(P, C):
        x, y, z = P.T; q = (P - H.o) @ H.M / H.s; th = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); up = q[:, 2]; hd = (z > 0.73) & (np.linalg.norm(q, axis=1) < 0.105)
        t = np.arctan2(np.abs(x), -(y - 0.02)); D = np.array(C)
        D = mix(D, SHEEN, inside(t - 1.2 - 0.08 * tri(z * 30), 0.08) * smoothstep(0.36, 0.46, z) * smoothstep(0.76, 0.66, z) * 0.75)      # the green of the breast and throat
        D = mix(D, BODYDK, smoothstep(0.34, 0.24, z) * 0.6)
        D = mix(D, SHEEN, hd * smoothstep(0.012, 0.034, up))
        mask = inside(np.abs(up - 0.004) - 0.0155 + 0.007 * np.clip(th - 0.9, 0, 1), 0.003) * inside(th - 1.35, 0.06)
        D = mix(D, MASK, hd * mask)
        # the bare throat, from under the bill down the front of the neck to a point
        a = np.abs(np.arctan2(q[:, 0], -q[:, 1] - 0.0))
        gular = inside(up + 0.02, 0.003) * inside(a - np.interp(up, [-0.105, -0.085, -0.05, -0.02], [0.0, 0.45, 0.95, 1.0]), 0.05) * (q[:, 1] < 0.0) * (up > -0.112)
        e = np.array([-math.sin(math.radians(30)), -math.cos(math.radians(30)), 0]); s = np.abs(np.arctan2(P @ np.array([e[1], -e[0], 0]), (P - (0, 0.012, 0)) @ e))
        drop = inside(s - np.interp(z, [0.655, 0.69, 0.74, 0.77], [0.0, 0.32, 0.72, 0.9]), 0.05) * (z > 0.65) * (z < 0.78) * (~(hd & (up > -0.02)))
        D = mix(D, YELLOW, np.maximum(hd * gular, drop)); return mix(D, YELLOWDK, np.maximum(hd * gular, drop) * smoothstep(0.735, 0.675, z) * 0.55)
    return f


def feathers(k, F, H):
    w = dict(ridge=0.12, flick=0.14, wild=0.45, sharp=1.0, sway=0.1)
    coat(F, "flank", [(0.27, 0.27, 0.01, -178, 178, 13, 0.055, 0.035, BODYDK, "body"), (0.325, 0.325, 0.01, -178, 178, 13, 0.06, 0.035, BODY, "body"), (0.385, 0.385, 0.0, -178, 178, 13, 0.06, 0.035, "#264144", "body")], **w)
    # the breast: long wet locks, each fall lighter than the one under it
    p = lambda a: [a * 0.7, a * 0.9, a * 1.2, a * 0.9, a * 0.7]
    coat(F, "breast", [(0.425, 0.44, -0.01, -88, 88, 7, p(0.085), 0.035, SHEEN, "body"), (0.475, 0.485, -0.01, -92, 92, 7, p(0.08), 0.035, "#24463F", "body"), (0.525, 0.53, -0.015, -92, 92, 7, p(0.075), 0.034, SHEENLT, "body"), (0.572, 0.575, -0.02, -96, 96, 7, p(0.065), 0.03, "#24463F", "head"), (0.618, 0.62, -0.015, -100, 100, 6, p(0.055), 0.026, SHEEN, "head")], **w)
    coat(F, "back", [(0.44, 0.44, 0.01, 95, 265, 7, 0.075, 0.035, BODY, "body"), (0.495, 0.495, 0.0, 95, 265, 7, 0.075, 0.035, SHEEN, "body"), (0.55, 0.55, -0.01, 95, 265, 7, 0.065, 0.032, BODY, "body"), (0.6, 0.6, -0.01, 95, 265, 6, 0.055, 0.028, SHEEN, "head"), (0.655, 0.655, 0.01, 92, 268, 6, 0.05, 0.026, "#264144", "head"), (0.71, 0.71, 0.02, 92, 268, 6, 0.045, 0.024, SHEEN, "head")], **w)
    for s, b, y in ((1, "R", 0.014), (-1, "L", -0.026)):
        for r, (z, R, col) in enumerate(((0.205, 0.028, BODYDK), (0.238, 0.043, BODY))):
            line = [np.array([0.053 * s + s * math.cos(q) * R, y + 0.006 + math.sin(q) * R, z]) for q in np.radians(np.linspace(-120, 130, 13))]
            F.tier(f"trouser{b}{r}", line, (0.05 * s, 0, -1), 6, 0.045, 0.022, col, f"leg{b}", **w)
    # the head: flat crown feathers, then the crest's long locks, thrown back and up off the nape
    hood(F, H, "crown", ((0.05, -160, 160, 8, 0.055, 0.024, 0.3, 0.7, BODY), (0.03, -140, 140, 8, 0.06, 0.024, 0.35, 0.3, SHEEN), (0.004, -110, 110, 7, 0.055, 0.022, 0.3, 0.1, "#264A46"), (-0.024, -70, 70, 5, 0.045, 0.018, 0.25, 0.0, SHEEN)), (0.05, 0.07, 0.046), **w)
    d = Dress(k, 0.0)
    G = [look([(0, BODYDK), (0.5, c), (1, e)], heart=[(0, SHEEN), (0.6, SHEENLT), (1, SHEENHI)]) for c, e in ((SHEEN, SHEENLT), ("#264A46", SHEEN))]
    for i, (r, e, h) in enumerate((((0.0, 0.012, 0.043), (0.004, 0.12, 0.092), 0.0125), ((0.012, 0.03, 0.04), (0.022, 0.158, 0.082), 0.0135), ((-0.014, 0.034, 0.038), (-0.03, 0.15, 0.056), 0.013), ((0.018, 0.05, 0.028), (0.044, 0.165, 0.034), 0.0135), ((-0.004, 0.056, 0.026), (-0.006, 0.172, 0.022), 0.0135),
                                   ((-0.022, 0.05, 0.018), (-0.052, 0.142, 0.008), 0.0125), ((0.02, 0.058, 0.01), (0.05, 0.146, -0.012), 0.0125), ((0.0, 0.066, 0.004), (0.006, 0.146, -0.034), 0.012), ((-0.014, 0.062, -0.006), (-0.034, 0.12, -0.05), 0.011), ((0.016, 0.06, -0.012), (0.034, 0.112, -0.062), 0.011))):
        r, e = np.array(r), np.array(e); M_ = (r + e) / 2 + (0, 0, 0.012)
        plume(d, f"crest{i}", "head", [H.at(*r), H.at(*M_), H.at(*e)], h * H.s, G[i % 2], H.way(1, -0.1, 0.35), LEAF, 0.014, n=5)
    for r, (z, n, a1) in enumerate(((0.752, 4, 34), (0.736, 3, 26), (0.72, 4, 26), (0.704, 3, 16), (0.689, 2, 8))):                    # small green scales on the bare throat
        for i in range(n):
            a = -27 + (2 * i / max(n - 1, 1) - 1) * a1; p_, q = gl.cast(F.tree, a, z, -0.01)
            if p_ is not None:
                e1 = unit(*np.cross((0, 0, 1.0), q))
                k.add(f"scale{r}{i}", outward(tube([p_ + e1 * u * 0.0075 + UP * (0.004 * u * u - 0.002) + q * 0.0006 for u in (-1, 0, 1)], [0.0008, 0.0019, 0.0008], seg=6, per=2)), SCALE, "head", fuse=False)


def wings(d):
    w = Wing(d, (0.07, 0.0, 0.52), U, sweep=20, lift=-5, cup=0.3, stretch=1.13)
    G = [look([(0, BODYDK), (0.3, c), (0.8, c), (1, e)], heart=[(0, BODYDK), (0.35, SHEEN), (0.6, h), (0.85, QUILL), (1, c)], shade=0.25) for c, e, h in ((QUILL, QUILL2, QUILLHI), (QUILL2, BODYDK, SHEENLT))]
    N = [look([(0, NAVYDK), (0.4, c), (0.8, c), (1, e)], heart=[(0, NAVYDK), (0.6, NAVYLT), (1, NAVYLT)], shade=0.2) for c, e in ((NAVY, NAVYLT), ("#1F2F54", NAVY))]
    # the torn navy sheet within, hung from the arm; its lengths jump from feather to feather
    for i, (a, z, L) in enumerate(((14, 6, 158), (36, -6, 200), (58, -14, 176), (78, -12, 238), (98, 0, 214), (114, 22, 262), (128, 52, 246), (140, 84, 300), (150, 112, 300))):
        w.feather(f"navy{i}", (a, z), -94 + i * 1.1, L, 44, N[i % 2], RAG, off=(i % 3 - 1) * 0.004, bow=0.03, thick=0.011, n=5)
    # the long green ones outside, from the hand almost to the ground
    for i, (a, z, q, L, wd) in enumerate(((152, 132, -96, 380, 42), (164, 146, -93, 430, 44), (176, 154, -90, 468, 46), (188, 156, -87, 492, 46), (200, 152, -84, 486, 46), (212, 142, -81, 452, 44), (224, 126, -78, 396, 42), (234, 106, -75, 326, 38))):
        w.feather(f"quill{i}", (a, z), q, L, wd, G[i % 2], RAG, off=0.012 + i * 0.0016, bow=0.055, thick=0.013, n=5)
    C = [look([(0, BODYDK), (0.45, c), (1, e)], heart=[(0, BODYDK), (0.5, SHEEN), (0.85, h), (1, h)], shade=0.25) for c, e, h in ((SHEEN, SHEENLT, SHEENHI), ("#1F3B36", SHEEN, SHEENLT))]
    w.row("covert", 8, [(148, 168, -98, 176, 40), (184, 178, -88, 214, 44), (218, 160, -78, 208, 42), (236, 130, -70, 160, 36)], C, RAG, off=0.027, faces=(1, -1), thick=0.013, bow=0.04)
    w.row("small", 7, [(146, 184, -100, 92, 38), (186, 196, -86, 116, 42), (224, 172, -72, 100, 38)], C[::-1], RAG, off=0.036, faces=(1, -1), thick=0.013, bow=0.04)
    w.row("armfall", 8, [(8, 16, -92, 70, 40), (58, 6, -88, 84, 42), (104, 40, -84, 92, 42), (138, 122, -88, 96, 38)], C[::-1], RAG, off=0.02, faces=(1, -1), thick=0.013)
    w.arm("arm", [(-26, 12), (22, 8), (64, 8), (100, 40), (126, 98), (150, 160), (186, 192), (226, 164)], [44, 34, 27, 25, 24, 25, 22, 8], SHEEN)
    for i, (a, z, q, L) in enumerate(((150, 182, 158, 58), (158, 192, 140, 66), (170, 198, 121, 62), (186, 198, 28, 66), (200, 190, 10, 64), (214, 178, -8, 54), (178, 200, 66, 40))):   # the wrist's shag, blown to both sides
        w.feather(f"shag{i}", (a - 4 + 10 * (q > 90) - 8 * (q < 40), z - 8), q, L, 24, C[i % 2], LEAF, off=0.006 * (i % 3 - 1), bow=-0.14, thick=0.02)
    for i, (a, z, q, L) in enumerate(((6, 26, 28, 58), (28, 20, 16, 58), (-12, 24, 44, 54))):                                                                        # and the shoulder's
        w.feather(f"scap{i}", (a, z), q, L, 27, C[i % 2], LEAF, off=0.006 * (i - 1), bow=-0.14, thick=0.02)


def tail(d):
    Q = [look([(0, BODYDK), (0.5, c), (1, e)], heart=[(0, BODYDK), (0.5, SHEEN), (1, c)], shade=0.2) for c, e in ((QUILL2, "#1A2C38"), ("#1A2C38", QUILL))]
    for i, (x, dx, dy, dz, L) in enumerate(((-0.036, -0.1, 0.62, -0.82, 0.27), (-0.02, 0.06, 0.72, -0.8, 0.305), (-0.004, 0.22, 0.78, -0.76, 0.33), (0.012, 0.38, 0.8, -0.72, 0.345), (0.026, 0.55, 0.8, -0.67, 0.34), (0.038, 0.73, 0.76, -0.6, 0.315), (0.044, 0.92, 0.66, -0.5, 0.27))):
        e = unit(dx, dy, dz); o = np.array([x, 0.088, 0.3])
        plume(d, f"tail{i}", "tail", [o, o + e * L * 0.5 + UP * 0.012, o + e * L], 0.031, Q[i % 2], (0.45, -0.55, 0.55), RAG, 0.014, tilt=7, n=5)
    C = look([(0, BODYDK), (0.6, SHEEN), (1, SHEENLT)])
    for i, (x, dx, dz, L) in enumerate(((-0.03, -0.1, -0.7, 0.13), (-0.006, 0.2, -0.6, 0.15), (0.018, 0.5, -0.5, 0.15), (0.036, 0.85, -0.4, 0.13))):
        e = unit(dx, 0.75, dz); o = np.array([x, 0.09, 0.325])
        plume(d, f"cover{i}", "tail", [o, o + e * L * 0.5 + UP * 0.01, o + e * L], 0.025, C, (0.35, -0.2, 0.9), RAG, 0.015)


CUT = [(-1.0, -0.3), (-0.55, 0.12), (0.0, 0.46), (0.5, 0.68), (1.0, 0.72), (0.98, 0.1), (0.78, -0.5), (0.35, -0.84), (-0.15, -0.86), (-0.62, -0.68)]


def cormoran(src, out):
    k = Kit(src, coat="fur"); d = Dress(k, 0.0)
    trunk(k); H = head(k)
    F = Fur(k, 0.0062, 4, seed=155)
    feathers(k, F, H); wings(d); tail(d)
    leg(d, "shin", "R", (0.055, 0.016, 0.215), (0.059, 0.058, 0.118), (0.066, -0.006, 0.018), [0.0175, 0.0185, 0.014, 0.0168], LEG, CLAW, L=0.112, r=0.0135, claw=0.042, turn=4, scutes=3, scute="#5E6A6E", web=WEB)
    leg(d, "shin", "L", (-0.055, -0.024, 0.215), (-0.06, 0.014, 0.118), (-0.072, -0.062, 0.018), [0.0175, 0.0185, 0.014, 0.0168], LEG, CLAW, L=0.112, r=0.0135, claw=0.042, turn=-8, scutes=3, scute="#5E6A6E", web=WEB)
    m.build(k, skin(H), voxel=0.0062, smooth=4, band=0.007, wband=0.035)
    E = av.eye_places(k, H, (0.041, -0.036, 0.007), (0.82, -0.56, 0.08))
    def eye(u, v):
        C = av.ramp(np.clip((v + 0.9) / 1.6, 0, 1), [(0, EYELT), (0.45, EYE), (1, "#0F8C8C")])
        C[(np.abs(u + 0.08) < 0.17 * np.sqrt(np.clip(1 - (v / 0.8) ** 2, 0, 1)))] = srgb(INK)
        C[np.hypot(u + 0.42, v - 0.02) < 0.16] = 1.0
        return C
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (0.0225, 0.0185), CUT, eye, NECK, INK if s in ("Open", "Fierce") else SHEENHI, rimwide=1.25, shut=1.0, line=0.18, rings=24, segs=66))
    k.export(out)


if __name__ == "__main__":
    cormoran(*args())
