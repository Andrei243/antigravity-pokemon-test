# Ielele sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ielele.py -- <the export's Ielele.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10243-Ielele.jpg) and its brief (CP-dex-6, "243. Ielele: the
# night fairies"): the Iele as one creature, three slender pale fairies joined at the hands in a ring and hovering.
# Each has pale lavender skin, bare shoulders, arms and neck above her gown, a small serene face with its eyes shut
# under dark lashes, pointed elf ears, and her own long wavy hair of mist, pale teal and lavender, falling down her
# back to below the waist and flaring a little at its ends. Her gown is narrow under the chest and flares to the hem,
# white at the top and washing into lavender and pale blue toward the hem, with soft fold lines and a ragged wispy hem
# of uneven points.
#
# The skeleton: body (0, 0, 0.466); head (0, -0.2, 0.586), head1 (0.173, 0.1, 0.586), head2 (-0.173, 0.1, 0.586). The
# ring is turned so the game's front three-quarter camera (from +X front) sees all three: one fairy before it facing
# it, the two others behind her to either side, their faces turned outward and toward it. Each fairy goes on the head
# bone nearest her. Gowns and arms are on body. The picture's swirls of sound and the brief's ring of trampled glowing
# grass (which the picture doesn't draw) are left out; the brief names no instrument.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, outward, srgb, inside, smoothstep, unit, eye_look, args

SKIN = "#C9CDEB"
GOWN, GOWN2, GOWN3, GOWN4, FOLD = "#EEEEF8", "#DCD8F4", "#C2CDF0", "#A6B8EA", "#B4BAE6"
HAIR1, HAIR2, HAIR3 = "#A9E3DD", "#C7B8EE", "#B8D6F0"
LASH, LIP = "#5C5494", "#C99CC8"

RING = 0.2
HEM, CHEST = 0.15, 0.53
HS = 1.4
HR = np.array([0.05, 0.05, 0.058]) * HS
CAM = unit(0.52, -0.85, 0)                 # toward the game's front three-quarter camera
RIGHT = unit(0.85, 0.52, 0)                # the camera's right


def fairies():
    """Each fairy: her head bone, her place on the ring, the way she faces."""
    phi = math.atan2(CAM[1], CAM[0])
    out = []
    for i, (bone, face) in enumerate((("head", CAM), ("head1", unit(*(RIGHT * 0.8 + CAM * 0.6))),
                                      ("head2", unit(*(-RIGHT * 0.8 + CAM * 0.6))))):
        a = phi + 2 * math.pi * i / 3
        out.append((bone, np.array([math.cos(a), math.sin(a), 0.0]) * RING, face))
    return out


def frame(f):
    s = np.cross(f, (0, 0, 1.0)); s /= np.linalg.norm(s)
    return f, s, np.array([0, 0, 1.0])


def gown(k, i, p, f):
    """Narrow under the chest, flaring to the hem: a fused bell, so it can take the wash and the folds."""
    ph = 1.1 * i
    top, bot = CHEST - 0.02, HEM + 0.02
    zc, zr = (top + bot) / 2, (top - bot) / 2
    def shape(V):
        V = V.copy()
        t = (V[:, 2] + 1) / 2                                   # 0 at the hem, 1 under the chest
        th = np.arctan2(V[:, 1], V[:, 0])
        rho = np.hypot(V[:, 0], V[:, 1]) + 1e-9
        w = 0.36 + 0.64 * (1 - t) ** 2.0
        w = w * (1 + 0.07 * (1 - t) * np.sin(6 * th + ph))
        w = w * np.clip((t + 0.02) / 0.12, 0, 1) ** 0.5           # closed under the hem
        V[:, 0] = V[:, 0] / rho * w; V[:, 1] = V[:, 1] / rho * w
        return V
    k.add(f"gown{i}", ell(p + (0, 0, zc), (0.105, 0.105, zr), deform=shape), GOWN, "body", surface="cloth")
    # the wash deepening toward the hem, and a few soft fold lines
    def wash(lo, hi):
        return lambda Q, p=p: inside(Q[:, 2] - hi, 0.05) * inside(np.hypot(Q[:, 0] - p[0], Q[:, 1] - p[1]) - 0.15, 0.01)
    k.paint(wash(0, 0.37), GOWN2, on=[f"gown{i}"])
    k.paint(wash(0, 0.3), GOWN3, on=[f"gown{i}"])
    k.paint(wash(0, 0.25), GOWN4, on=[f"gown{i}"])
    def folds(Q, p=p, ph=ph):
        th = np.arctan2(Q[:, 1] - p[1], Q[:, 0] - p[0])
        d = np.abs(((th * 6 + ph + 0.3 * np.sin(Q[:, 2] * 18)) / (2 * math.pi)) % 1 - 0.5)
        return inside((0.5 - d) - 0.045, 0.012) * (Q[:, 2] < 0.44) * (Q[:, 2] > HEM) \
            * inside(np.hypot(Q[:, 0] - p[0], Q[:, 1] - p[1]) - 0.15, 0.01)
    k.paint(folds, FOLD, on=[f"gown{i}"])
    # the ragged wispy hem: uneven points hanging below the bell
    rs = np.random.RandomState(20 + i)
    pts = 14
    jit = rs.rand(pts) * 0.8 + 0.3
    tilt = rs.rand(pts) * 0.6 - 0.3
    def at(u, v):
        th = 2 * math.pi * u
        s = u * pts
        frac = s - np.floor(s)
        idx = np.floor(s).astype(int) % pts
        point = (1 - np.abs(2 * np.clip(frac + tilt[idx] * (1 - np.abs(2 * frac - 1)), 0, 1) - 1)) ** 2.2 * jit[idx]
        depth = 0.015 + 0.075 * point
        r = 0.074 + 0.004 * np.sin(6 * th + ph) + (0.034 + 0.03 * point) * v ** 1.2
        z = bot + 0.08 - (0.08 + depth) * v
        return np.stack([p[0] + r * np.cos(th), p[1] + r * np.sin(th), z], axis=-1)
    k.add(f"hem{i}", outward(sheet(at, 120, 6, 0.012)), GOWN4, "body", fuse=False, surface="cloth")


def fairy(k, i, bone, p, f):
    f, s, z = frame(f)
    hc = p + (0, 0, 0.68)
    # bare shoulders, a small bodice, arms and neck above the gown
    k.add(f"chest{i}", ell(p + (0, 0, CHEST + 0.015), (0.042, 0.032, 0.05)), SKIN, "body")
    k.add(f"shoulders{i}", ell(p + (0, 0, CHEST + 0.045), (0.05, 0.03, 0.02)), SKIN, "body")
    k.add(f"bodice{i}", ell(p + (0, 0, CHEST - 0.005), (0.044, 0.034, 0.03)), GOWN, "body")
    k.add(f"neck{i}", tube([p + (0, 0, CHEST + 0.05), p + (0, 0, 0.62)], [0.018, 0.017]), SKIN, bone)
    k.add(f"skull{i}", ell(hc, HR), SKIN, bone)
    k.add(f"chin{i}", ell(hc + f * 0.03 + (0, 0, -0.042), (0.04, 0.04, 0.04)), SKIN, bone)
    # her hair: a cap over the back and top of the head with a fringe, and long wavy locks down her back
    k.add(f"cap{i}", ell(hc - f * 0.016 + (0, 0, 0.016), HR * np.array([1.06, 1.06, 1.02])), HAIR1, bone)
    k.paint(lambda Q, hc=hc, f=f: inside(hairline(Q, hc, f), 0.004) * inside(np.linalg.norm(Q - hc, axis=1) - 0.11, 0.004),
            HAIR1, on=[f"cap{i}", f"skull{i}"])
    k.paint(lambda Q, hc=hc, f=f: inside(-hairline(Q, hc, f), 0.004) * inside(np.linalg.norm(Q - hc, axis=1) - 0.11, 0.004),
            SKIN, on=[f"cap{i}", f"skull{i}"])
    for sd in (1, -1):
        e = hc + s * sd * 0.064
        k.add(f"ear{i}{sd}", hull([e + f * 0.016, e - f * 0.016, e + (0, 0, 0.018), e - (0, 0, 0.016),
                                   e - s * sd * 0.012, e + s * sd * 0.05 - f * 0.03 + (0, 0, 0.035)]), SKIN, bone,
              fuse=False, surface="skin")
    for j in range(9):
        a = (j - 4) / 4.0                           # across her back, from her right to her left
        root = hc - f * 0.05 + s * a * 0.05 + (0, 0, 0.03 - 0.02 * abs(a))
        flare = s * a * 0.05 - f * 0.03
        wave = s * 0.014 * (1 if j % 2 else -1)
        pts = [root, root - f * 0.035 + s * a * 0.02 + (0, 0, -0.06), root - f * 0.05 + wave + s * a * 0.025 + (0, 0, -0.14),
               root - f * 0.055 - wave + s * a * 0.035 + (0, 0, -0.22), root - f * 0.06 + flare + wave + (0, 0, -0.3),
               root - f * 0.07 + flare * 1.6 + (0, 0, -0.355)]
        col = HAIR2 if abs(a) < 0.3 else (HAIR3 if abs(a) < 0.6 else HAIR1)          # lavender down the middle, teal at the sides
        k.add(f"lock{i}{j}", outward(tube(pts, [0.03, 0.028, 0.025, 0.022, 0.017, 0.009], seg=16)), col, bone,
              fuse=False, surface="hair")
    gown(k, i, p, f)
    return p, f, s, hc


def hairline(Q, hc, f):
    """Below nought on the hair: the back and top of the head, a fringe over the forehead."""
    L = Q - hc
    return (L @ f) - (0.07 * np.clip(L[:, 2] / (0.04 * HS), 0, 1) - 0.022)


def arms(k, fair):
    """Each fairy's hands reach to her sisters on either side; the hands meet halfway between them."""
    for i, (p, f, s, hc) in enumerate(fair):
        for j in (i - 1, (i + 1) % 3):
            q = fair[j][0]
            m = (p + q) / 2 * 0.8
            m = np.array([m[0], m[1], CHEST - 0.03])
            to = q - p; to /= np.linalg.norm(to)
            sh = p + (0, 0, CHEST + 0.04) + to * 0.042
            el = (sh + m) / 2 + (0, 0, -0.035)
            k.add(f"arm{i}{j}", tube([sh, el, m], [0.019, 0.017, 0.016]), SKIN, "body")
    for i in range(3):
        j = (i + 1) % 3
        m = (fair[i][0] + fair[j][0]) / 2 * 0.8
        k.add(f"hands{i}", ell((m[0], m[1], CHEST - 0.03), (0.024, 0.024, 0.02)), SKIN, "body")


def lashes(u, v):
    c = np.tile(srgb(SKIN), (len(u), 1))
    line = -0.05 - 0.3 * (1 - u * u)
    c[(np.abs(u) < 0.86) & (np.abs(v - line) < 0.2)] = srgb(LASH)
    for t in (0.55, 0.78):
        lv = -0.05 - 0.3 * (1 - t * t)
        c[(np.abs(u - t) < 0.08) & (v < lv) & (v > lv - 0.38 + 0.4 * (u - t))] = srgb(LASH)
    return c


def lay_eyes(k, fair, state):
    ink, lid = srgb(LASH), srgb(SKIN)
    for i, (p, f, s, hc) in enumerate(fair):
        f, s, z = frame(f)
        for sd in (1, -1):
            d = unit(*(f * 0.86 + s * sd * 0.42 + z * 0.06))
            t = 1.0 / math.sqrt(((d / HR) ** 2).sum())
            e = hc + d * t * 0.98
            if state == "Open":
                look = lashes
            elif state == "Fierce":
                def look(u, v):
                    c = np.tile(lid, (len(u), 1))
                    c[(np.abs(u) < 0.86) & (np.abs(v - (-0.12 + 0.35 * u)) < 0.2)] = ink
                    return c
            else:
                look = eye_look(state, lashes, lid, ink, line=0.2)
            fn = look if sd > 0 else (lambda u, v, g=look: g(-u, v))
            k.decal(e, d, (0.02 * HS, 0.015 * HS), fn, eps=0.003, rings=20, segs=56, up=(0, 0, 1))


def ielele(src, out_path):
    k = Kit(src, coat="cloth")
    fair = [fairy(k, i, bone, p, f) for i, (bone, p, f) in enumerate(fairies())]
    arms(k, fair)
    for i, (p, f, s, hc) in enumerate(fair):
        d = unit(*(f + np.array([0, 0, -0.55])))
        k.decal(hc + f * 0.066 + (0, 0, -0.043), d, (0.013, 0.0065), LIP, eps=0.003)
    k.build(voxel=0.006, smooth=4, band=0.006, wband=0.04)
    k.eye_states(lambda state: lay_eyes(k, fair, state))
    k.export(out_path)


if __name__ == "__main__":
    ielele(*args())
