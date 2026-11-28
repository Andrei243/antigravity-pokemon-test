# Noibat-Carpathia (plan 46's Carpathian form, the cave echo) on the skeleton and clips of the game's own export of
# the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/noibatcarpathia.py -- <the export's Noibat-Carpathia.glb> <out.glb>
# Grown from Noibat's script (sibling("noibat")), whose body it keeps whole: the same round head under two great ear
# dishes, the same ruff, hips, legs and wings. What the form changes, from its picture
# (docs/art/reference/gemini/carpathia/11714-Carpathian-Noibat.jpg) and its brief (CP-dex-5-forms.md, 252):
# - deep cave-brown fur for the lilac, a darker reddish-brown mark over the brow, a grey-brown body and legs;
# - the ears' insides ridged like the bell of a bucium horn: bands of tan and brown stepping in to a pale gold core,
#   with two raised rings of gold standing on each dish (the Sound type's instrument, seen first);
# - amber eyes; no white fang (the picture has none). The sound rings drawn round the ears are an effect: left out.
# Noivern-Carpathia is grown from Noivern's script and shares this form's ring colours by its own constants.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, outward, srgb, args, sibling

# --- the form's colours, sampled from its picture ----------------------------------------------------------------
FUR, FURLOW = "#5E4136", "#4C342C"
EARRIM = "#46302A"
BAND_OUT, BAND_DARK, BAND_LIGHT, CORE = "#B0844C", "#6A4630", "#C9A066", "#DDB070"
RIDGE = "#C08A3E"                     # the raised rings, dull gold (a glow washed them to yellow: see the report)
MARK = "#3A231E"
RUFF = "#3E3431"
LEG = "#5E534E"
CLAW = "#6E6560"
EYE, EYEINK = "#EB9F1E", "#170E0C"
MOUTH = "#2A1714"

nb = sibling("noibat")
nb.LILAC, nb.LILACLOW = FUR, FURLOW
nb.EARRIM, nb.EARRING, nb.EARCORE = EARRIM, BAND_LIGHT, CORE
nb.MARK, nb.RUFF = MARK, RUFF
nb.EYE, nb.EYEINK = EYE, EYEINK
nb.MOUTH, nb.WHITE = MOUTH, MOUTH          # the fang goes: the picture's mouth is one dark shape

# the eye: slit_eye's iris is a default frozen at import, so it is passed again
_slit = nb.slit_eye
def slit_eye(rim=0.84, slit=0.2, iris=EYE, ink=EYEINK):
    return _slit(rim, slit, iris, ink)
nb.slit_eye = slit_eye


def dish_point(centre, d, face, radii, shape, front, s, th, lift):
    """Points on the +X dish's face at a fraction s of its outline, angles th, lifted off it."""
    dd, w, n = nb.ear_frame(d, face)
    U = np.stack([s * np.cos(th), s * np.sin(th), np.sqrt(max(1 - s * s, 0.0)) * np.ones_like(th)], axis=1)
    V = nb.dished(front, shape)(U) * np.array(radii)
    return V @ np.stack([dd, w, n], axis=1).T + centre + n * lift


def ridges(k, centre, d, face, radii, shape, front):
    """Two closed rings standing on each dish's face, the bucium bell's ridges: loose, gold, glowing faintly."""
    th = np.linspace(0, 2 * math.pi * 1.06, 40)
    for j, (s, r) in enumerate(((0.47, 0.0052), (0.7, 0.0058))):
        P = dish_point(centre, d, face, radii, shape, front, s, th + math.pi, 0.0035)
        k.add(f"ridge{j}", outward(tube(P, [r] * len(P), seg=10, per=3)), RIDGE, "ear{s}", fuse=False,
              mirror=True, surface="shell")


_dish = nb.ear_dish
def ear_dish(k, name, bone, centre, d, face, radii, colour, rings, shape=None, front=0.35, sides=(1, -1)):
    """The base's dish with the bell's bands for its rings, and its ridges."""
    tear, tight = nb.tear_outline(0.62), nb.tear_outline(0.56)
    bands = [(0.86, BAND_OUT, tear, 0.0022), (0.7, BAND_DARK, tear, 0.0034), (0.6, BAND_LIGHT, tear, 0.0046),
             (0.47, BAND_DARK, tight, 0.0058), (0.36, CORE, tight, 0.007)]
    _dish(k, name, bone, centre, d, face, radii, colour, bands, shape=shape, front=front, sides=sides)
    ridges(k, np.array(centre, float), d, face, radii, shape, front)
nb.ear_dish = ear_dish


def carpathian(k):
    """Laid on the kit before the body is meshed: the legs, feet and wing claws in the picture's own greys."""
    for p in k.parts:
        if p["name"].startswith(("leg", "foot")):
            p["color"] = srgb(LEG)
        elif p["name"].startswith("wclaw"):
            p["color"] = srgb(CLAW)


_build, _laid = Kit.build, []
def build(self, *a, **kw):
    if not _laid:               # the first build is the body's; the eyes' five states build after it
        _laid.append(True)
        carpathian(self)
    return _build(self, *a, **kw)
Kit.build = build


if __name__ == "__main__":
    nb.noibat(*args())
