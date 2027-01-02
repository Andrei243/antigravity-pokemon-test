using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>Lighting setup for one scene: sun direction and colors of sunlight and of the sky/ground bounce.</summary>
internal readonly record struct SceneLighting(Vector3 SunDirection, Vector3 SunColor, Vector3 SkyAmbient, Vector3 GroundAmbient)
{
    public static SceneLighting Lerp(SceneLighting a, SceneLighting b, float t) => new(
        Vector3.Normalize(Vector3.Lerp(a.SunDirection, b.SunDirection, t)), Vector3.Lerp(a.SunColor, b.SunColor, t),
        Vector3.Lerp(a.SkyAmbient, b.SkyAmbient, t), Vector3.Lerp(a.GroundAmbient, b.GroundAmbient, t));
}

/// <summary>
/// GLSL programs for the 3D scenes. Everything is lit per pixel by one sun with soft (Poisson-disc) shadow maps,
/// a sky/ground ambient term and distance fog; vertex alpha drives wind sway for grass and leaves. The post
/// programs build the half-resolution blur, bloom and ambient-occlusion buffers and composite the frame.
/// </summary>
internal sealed class FieldShaders
{
    public const int ShadowMapSlot = 10;

    public Shader World { get; private set; }
    public Shader Depth { get; private set; }

    /// <summary>Depth alone, like <see cref="Depth"/>, but for the scene camera: foliage is laid down with it before it is shaded.</summary>
    public Shader Prepass { get; private set; }
    public Shader Character { get; private set; }
    public Shader Outline { get; private set; }

    /// <summary>Characters skinned on the GPU (see <see cref="SkinnedModel"/>): lit, shadow-map depth and outline.</summary>
    public Shader CharacterSkinned { get; private set; }
    public Shader DepthSkinned { get; private set; }
    public Shader OutlineSkinned { get; private set; }
    public Shader Water { get; private set; }
    public Shader SoftWater { get; private set; }
    public Shader Sprite { get; private set; }
    public Shader Light { get; private set; }
    /// <summary>The void the Distortion World hangs in (style guide, "The Distortion World").</summary>
    public Shader Void { get; private set; }
    /// <summary>A hole in a floor: its own colours, and a depth that lies behind everything (<see cref="Gl.DrawOverDepth"/>).</summary>
    public Shader Hole { get; private set; }
    public Shader Post { get; private set; }
    public Shader Down { get; private set; }
    public Shader Smooth { get; private set; }

    /// <summary>Copies a depth buffer into a small float target (see <see cref="RenderContext"/>).</summary>
    public Shader DepthCopy { get; private set; }
    public Shader Blur { get; private set; }
    public Shader Ssao { get; private set; }

    private Shader[] FieldPrograms => new[] { World, Depth, Prepass, Character, CharacterSkinned, Water, SoftWater, Sprite };
    private Shader[] LitPrograms => new[] { World, Character, CharacterSkinned, Water, SoftWater, Sprite };
    private Shader[] CharacterPrograms => new[] { Character, CharacterSkinned };

    // raylib's DrawMesh fills in mvp, matModel and matNormal for each mesh it draws
    private const string CommonVertex = @"#version 330
in vec3 vertexPosition;
in vec2 vertexTexCoord;
in vec3 vertexNormal;
in vec4 vertexColor;
in vec2 vertexTexCoord2;
uniform mat4 mvp;
uniform mat4 matModel;
uniform mat4 matNormal;
uniform mat4 lightVP;
uniform float time;
out vec2 fragTexCoord;
out vec4 fragColor;
out vec3 fragNormal;
out vec3 fragWorld;
out vec4 fragLight;
out vec2 fragMaterial;
out vec3 fragRest;

// The same vertex must land on exactly the same depth in every program: foliage is drawn twice (depth, then colour)
invariant gl_Position;

// Up to eight walkers (xyz = where their feet are, w = 1): grass leans away from them
uniform vec4 walkers[8];
uniform int walkerCount;

// Under the field's steep camera, perspective makes tall things lean outward toward the sides of the screen.
// upright (0..1) takes that lean out: a vertex is drawn above the point on the ground beneath it, so walls,
// sprites and lamp posts stand straight and their pixel art isn't sheared. pitchSin is the sine of the camera's pitch.
uniform float upright;
uniform float pitchSin;
// Nought but in the mirror pass (plan 09 · L10), where the depth under a vertex is its reflection's: Reflections.Straightening
uniform float uprightBase;

// How much harder than a breeze the wind blows: 0 on a calm day, 1 in a blizzard
uniform float wind;
// 1 under the options' REDUCE MOTION (plan 12 · Q9): nothing sways. Nought, as an unset uniform is, sways as ever
uniform float still;
// 1 in the grid's field in the open (style guide, ""Livelier land""), nought in every other picture: a front of wind crosses
// the land every five and a half seconds, eighteen tiles from crest to crest
uniform float fieldWind;

float WindFront(vec3 p)
{
    if (fieldWind <= 0.0 || still >= 1.0) return 0.0;
    float f = 0.5 + 0.5 * sin(p.x * 0.33 + p.z * 0.13 + 0.9 * sin(p.z * 0.23 + p.x * 0.05) - time * 1.15);
    return f * f * f * fieldWind;
}

// Vertex alpha below 1 marks geometry that sways in the wind (grass tips, leaves). Only static scenery sways,
// and scenery is drawn with an identity model matrix, so the world-space offset can be added in model space.
// Gusts cross the map from the west, one about every twelve seconds: the sway swells as one passes and the
// tips lean a little eastward.
vec3 SwayOffset(vec3 p, float weight)
{
    if (weight <= 0.0 || still >= 1.0) return vec3(0.0);
    float t = time * 1.6 + p.x * 0.63 + p.z * 0.41;
    float gust = 0.5 + 0.5 * sin(time * 0.52 - p.x * 0.11 - p.z * 0.045);
    gust *= gust;
    float strength = 0.75 + 0.6 * gust + wind * (0.6 + gust);
    return vec3(sin(t) * 0.07 * strength + 0.05 * gust * (0.5 + wind) + 0.10 * WindFront(p), 0.0, cos(t * 0.83) * 0.035 * strength) * weight;
}

// Only what sways fully (grass and flowers, not leaves) parts: pushed outward and pressed down near a walker
vec3 PartOffset(vec3 p, float weight)
{
    vec3 offset = vec3(0.0);
    float bend = smoothstep(0.7, 1.0, weight);
    if (bend <= 0.0) return offset;
    for (int i = 0; i < walkerCount; i++)
    {
        vec2 d = p.xz - walkers[i].xz;
        float k = 1.0 - smoothstep(0.2, 0.8, length(d));
        if (k <= 0.0) continue;
        vec2 away = normalize(d + vec2(0.0001, 0.0));
        offset += vec3(away.x * 0.3, -0.22, away.y * 0.18) * k * bend;
    }
    return offset;
}

void main()
{
    vec3 world = (matModel * vec4(vertexPosition, 1.0)).xyz;
    vec3 sway = SwayOffset(world, 1.0 - vertexColor.a) + PartOffset(world, 1.0 - vertexColor.a);
    vec3 n = normalize((matNormal * vec4(vertexNormal, 0.0)).xyz);
    fragTexCoord = vertexTexCoord;
    // (what sways brightens at its tips as the wind's front passes)
    fragColor = vec4(vertexColor.rgb * (1.0 + 0.30 * WindFront(world) * (1.0 - vertexColor.a)), 1.0);
    fragMaterial = vertexTexCoord2;
    fragRest = vertexPosition;
    fragNormal = n;
    fragWorld = world + sway;
    // Offsetting along the normal before projecting into light space avoids shadow acne
    fragLight = lightVP * vec4(fragWorld + n * 0.035, 1.0);
    vec4 clip = mvp * vec4(vertexPosition + sway, 1.0);
    if (upright > 0.0)
    {
        // Divide x by the depth of the point on the ground beneath the vertex instead of the vertex's own depth.
        // That depth also becomes w, so textures are interpolated to match (a wall is then an undistorted
        // rectangle on screen); y and depth keep their true projection.
        // Only in front of the camera: a vertex behind it (w under nought) whose ground lies above the ground the picture
        // is straightened about would have its w turned positive and its y and depth flipped, and a triangle reaching
        // from it across the camera's plane covered the whole picture (FieldShaders.FootDepth; found 2026-12-16)
        float foot = clip.w + (fragWorld.y * pitchSin + uprightBase) * upright;
        if (clip.w > 0.0 && foot > 0.0)
        {
            clip.yz *= foot / clip.w;
            clip.w = foot;
        }
    }
    gl_Position = clip;
}";

    private const string OutlineVertex = @"#version 330
in vec3 vertexPosition;
in vec4 vertexColor;
uniform mat4 mvp;
out vec4 fragColor;
void main()
{
    fragColor = vertexColor;
    gl_Position = mvp * vec4(vertexPosition, 1.0);
}";

    private const string OutlineFragment = @"#version 330
in vec4 fragColor;
out vec4 finalColor;
void main()
{
    finalColor = vec4(fragColor.rgb, 1.0);
}";

    // Skinning on the GPU: each bone is three rows of an affine matrix (model space to model space), up to
    // four bones per vertex. texcoord2.x carries the surface material.
    private static readonly string SkinningFunctions = @"
in vec3 vertexPosition;
in vec2 vertexTexCoord;
in vec3 vertexNormal;
in vec4 vertexColor;
in vec2 vertexTexCoord2;
in vec4 vertexBoneIndices;
in vec4 vertexBoneWeights;
uniform vec4 bones[" + (SkinnedModel.MaxBones * 3) + @"];

void Skin(out vec3 p, out vec3 n)
{
    vec4 v = vec4(vertexPosition, 1.0);
    p = vec3(0.0);
    n = vec3(0.0);
    for (int i = 0; i < 4; i++)
    {
        float w = vertexBoneWeights[i];
        if (w <= 0.0) continue;
        int b = int(vertexBoneIndices[i] + 0.5) * 3;
        vec4 r0 = bones[b], r1 = bones[b + 1], r2 = bones[b + 2];
        p += w * vec3(dot(r0, v), dot(r1, v), dot(r2, v));
        n += w * vec3(dot(r0.xyz, vertexNormal), dot(r1.xyz, vertexNormal), dot(r2.xyz, vertexNormal));
    }
}";

    private static readonly string SkinnedVertex = @"#version 330
" + SkinningFunctions + SkinnedUpright + @"
uniform mat4 mvp;
uniform mat4 matModel;
uniform mat4 matNormal;
uniform mat4 lightVP;
out vec2 fragTexCoord;
out vec4 fragColor;
out vec3 fragNormal;
out vec3 fragWorld;
out vec4 fragLight;
out vec2 fragMaterial;
out vec3 fragRest;

void main()
{
    vec3 p, n;
    Skin(p, n);
    vec3 world = (matModel * vec4(p, 1.0)).xyz;
    vec3 wn = normalize((matNormal * vec4(n, 0.0)).xyz);
    fragTexCoord = vertexTexCoord;
    fragColor = vec4(vertexColor.rgb, 1.0);
    fragMaterial = vertexTexCoord2;
    fragRest = vertexPosition;
    fragNormal = wn;
    fragWorld = world;
    fragLight = lightVP * vec4(world + wn * 0.035, 1.0);
    gl_Position = Straightened(mvp * vec4(p, 1.0), world);
}";

    // The field's straightening of upright things for a skinned model (plan 30 · FM3: the live rigs of a grown region
    // stand as the scenery does; the scenery's own vertex program says how). Nought everywhere but while the field draws
    // its people (FieldShaders.SetSkinnedStraightening), where it changes nothing
    private const string SkinnedUpright = @"
uniform float upright;
uniform float pitchSin;
uniform float uprightBase;

vec4 Straightened(vec4 clip, vec3 world)
{
    if (upright > 0.0)
    {
        // In front of the camera alone, as the scenery's program (FieldShaders.FootDepth)
        float foot = clip.w + (world.y * pitchSin + uprightBase) * upright;
        if (clip.w > 0.0 && foot > 0.0)
        {
            clip.yz *= foot / clip.w;
            clip.w = foot;
        }
    }
    return clip;
}";

    // The outline of a skinned model is the model itself pushed out along its normals, drawn with its front faces
    // culled, in the surface colour mixed toward ink
    private static readonly string SkinnedOutlineVertex = @"#version 330
" + SkinningFunctions + SkinnedUpright + @"
uniform mat4 mvp;
uniform mat4 matModel;
uniform float outlineWidth;
out vec4 fragColor;
out vec3 fragWorld;

void main()
{
    vec3 p, n;
    Skin(p, n);
    vec3 at = p + normalize(n) * outlineWidth;
    fragColor = vertexColor;
    fragWorld = (matModel * vec4(at, 1.0)).xyz;
    gl_Position = Straightened(mvp * vec4(at, 1.0), fragWorld);
}";

    private const string SkinnedOutlineFragment = @"#version 330
in vec4 fragColor;
in vec3 fragWorld;
uniform vec3 inkColor;
uniform float inkAmount;
out vec4 finalColor;
" + MirrorFunctions + DeckFunctions + @"
void main()
{
    MirrorClip(fragWorld);
    if (UnderDeck(fragWorld)) discard;
    finalColor = vec4(mix(fragColor.rgb, inkColor, inkAmount), 1.0);
}";

    // How much of the sun reaches a point. Where the shadow map can compare for itself (HARDWARE_PCF, see
    // Gl.CompareDepth) each tap is the card's own comparison of the four texels round it, filtered: one tap on
    // the low preset, four in a square on the medium, nine on the high, for an edge two, three or four texels
    // soft. That is cheaper than the other way, and it has no grain.
    // The other way, for a machine where the comparison can't be switched on: percentage-closer filtering over a
    // Poisson disc, rotated per pixel so the few taps blend into a soft penumbra instead of banding. The centre
    // and four outer taps go first: where they agree the pixel is fully lit or fully shadowed and the rest are
    // skipped, so only penumbras pay for all shadowTaps (5..16).
    private const string ShadowFunctions = @"
uniform float shadowTexel;
uniform float shadowSoftness;
uniform int shadowTaps;

#ifdef HARDWARE_PCF
uniform sampler2DShadow shadowMap;

// The taps stand exactly one texel apart: each one's ramp begins where its neighbour's ends, so together they
// make one even ramp across an edge. Further apart, the ramps would leave steps between them.
float Shadow(vec4 lightPos)
{
    vec3 p = lightPos.xyz / lightPos.w * 0.5 + 0.5;
    if (p.x <= 0.0 || p.x >= 1.0 || p.y <= 0.0 || p.y >= 1.0 || p.z >= 1.0) return 1.0;
    float depth = p.z - 0.0014;
    if (shadowTaps < 4) return texture(shadowMap, vec3(p.xy, depth));
    if (shadowTaps < 9)
    {
        float o = shadowTexel * 0.5;
        return 0.25 * (texture(shadowMap, vec3(p.x - o, p.y - o, depth)) + texture(shadowMap, vec3(p.x + o, p.y - o, depth))
                     + texture(shadowMap, vec3(p.x - o, p.y + o, depth)) + texture(shadowMap, vec3(p.x + o, p.y + o, depth)));
    }
    float lit = 0.0;
    for (int j = -1; j <= 1; j++)
        for (int i = -1; i <= 1; i++)
            lit += texture(shadowMap, vec3(p.xy + vec2(i, j) * shadowTexel, depth));
    return lit / 9.0;
}
#else
uniform sampler2D shadowMap;

const vec2 poisson[16] = vec2[](
    vec2(0.0, 0.0), vec2(-0.9420, -0.3991), vec2(0.9456, -0.7689), vec2(-0.9159, 0.4577),
    vec2(0.9748, 0.7565), vec2(-0.0942, -0.9294), vec2(0.3450, 0.2939), vec2(-0.8154, -0.8791),
    vec2(-0.3828, 0.2768), vec2(0.4432, -0.9751), vec2(0.5374, -0.4737), vec2(-0.2650, -0.4189),
    vec2(0.7920, 0.1909), vec2(-0.2419, 0.9971), vec2(-0.8141, 0.9144), vec2(0.1998, 0.7864));

float Shadow(vec4 lightPos)
{
    vec3 p = lightPos.xyz / lightPos.w * 0.5 + 0.5;
    if (p.x <= 0.0 || p.x >= 1.0 || p.y <= 0.0 || p.y >= 1.0 || p.z >= 1.0) return 1.0;
    float a = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
    mat2 rot = mat2(cos(a), sin(a), -sin(a), cos(a)) * (shadowTexel * shadowSoftness);
    float lit = 0.0;
    for (int i = 0; i < 5; i++)
        lit += (p.z - 0.0014 > texture(shadowMap, p.xy + rot * poisson[i]).r) ? 0.0 : 1.0;
    if (shadowTaps <= 5 || lit == 0.0 || lit == 5.0) return lit / 5.0;
    for (int i = 5; i < shadowTaps; i++)
        lit += (p.z - 0.0014 > texture(shadowMap, p.xy + rot * poisson[i]).r) ? 0.0 : 1.0;
    return lit / float(shadowTaps);
}
#endif";

    // Aerial perspective: colour fades toward the fog colour with distance from the camera
    private const string FogFunctions = @"
uniform vec3 viewPos;
uniform vec3 fogColor;
uniform float fogAmount;
uniform float fogNear;
uniform float fogFar;
uniform vec4 stageWash;
uniform float stageGrey;

vec3 ApplyFog(vec3 color, vec3 world)
{
    float f = smoothstep(fogNear, fogFar, length(viewPos - world)) * fogAmount;
    vec3 c = mix(color, fogColor, f);
    // A move's light over the battle's stage alone (plan 25 · Y16): nought everywhere else
    c = mix(c, vec3(dot(c, vec3(0.299, 0.587, 0.114))), stageGrey);
    return mix(c, stageWash.rgb, stageWash.a);
}";

    // The mirror pass (plan 09 · L10) draws only what stands over the water: x is 1 while it runs, y the height under
    // which nothing is drawn (the water's plane, less a hair). Nought, so nothing is cut, everywhere else
    // Where the Distortion World's floors stand up as a wall beside the player, they come apart toward the camera (GravityView):
    // x is 1 while they do, y the height they begin to at. Nought, as an unset uniform is, cuts nothing
    private const string OverheadFunctions = @"
uniform vec2 overhead;
void Overhead(vec3 p)
{
    if (overhead.x < 0.5 || p.y <= overhead.y) return;
    vec3 c = floor(p * 4.0);
    if (p.y > overhead.y + 5.0 * fract(sin(dot(c, vec3(12.9898, 78.233, 37.719))) * 43758.5453)) discard;
}";

    private const string MirrorFunctions = @"
uniform vec2 mirrorClip;
" + OverheadFunctions + @"

void MirrorClip(vec3 world)
{
    if (mirrorClip.x > 0.5 && world.y < mirrorClip.y) discard;
    Overhead(world);
}";

    // Slow, broad patches of cloud shade drifting across the sunlight
    private const string CloudFunctions = @"
uniform float cloudShade;
uniform float cloudTime;

float CloudLight(vec3 world)
{
    if (cloudShade <= 0.0) return 1.0;
    vec2 p = world.xz * 0.05 + vec2(cloudTime * 0.016, cloudTime * 0.009);
    float n = sin(p.x * 3.1 + sin(p.y * 2.3) * 1.7) * 0.5 + sin(p.y * 2.7 + sin(p.x * 1.9) * 1.3) * 0.5;
    return 1.0 - cloudShade * smoothstep(-0.2, 0.7, n);
}";

    private const string PostVertex = @"#version 330
in vec3 vertexPosition;
in vec2 vertexTexCoord;
in vec4 vertexColor;
uniform mat4 mvp;
out vec2 fragTexCoord;
out vec4 fragColor;
void main()
{
    fragTexCoord = vertexTexCoord;
    fragColor = vertexColor;
    gl_Position = mvp * vec4(vertexPosition, 1.0);
}";

    // Scenery. worldRamp blends smooth Lambert light toward a soft two-tone cel band (battle stages). Texels whose
    // alpha is below 1 are glass lit from inside after dark: alpha 0.8 for lights that burn all night, 0.6 for the
    // windows of homes (ArtSheet.PublicLight, HomeLight). Each turns into glowColor scaled by its own brightness,
    // so lit panes keep their pixel detail.
    private const string WorldFragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
in vec3 fragNormal;
in vec3 fragWorld;
in vec4 fragLight;
uniform sampler2D texture0;
uniform vec4 colDiffuse;
uniform vec3 sunDir;
uniform vec3 sunColor;
uniform vec3 skyAmbient;
uniform vec3 groundAmbient;
uniform float worldRamp;
uniform float glowPublic;
uniform float glowHome;
uniform vec3 glowColor;
out vec4 finalColor;
" + ShadowFunctions + FogFunctions + CloudFunctions + MirrorFunctions + @"
void main()
{
    MirrorClip(fragWorld);
    vec4 texel = texture(texture0, fragTexCoord);
    if (texel.a < 0.5) discard;
    vec3 albedo = texel.rgb * colDiffuse.rgb * fragColor.rgb;
    vec3 n = normalize(fragNormal);
    float ndl = dot(n, sunDir);
    // The leaves of a battle's stage are laid sixty-four sheets to the left of any other texture (SoftFoliage.Aside):
    // light comes through them whichever way they face, their shade on one another is never black, and no edge of
    // theirs is a lit window
    bool leaf = fragTexCoord.x < -48.0;
    float shadow = ndl > 0.0 || leaf ? Shadow(fragLight) : 0.0;
    vec3 ambient = mix(groundAmbient, skyAmbient, n.y * 0.5 + 0.5);
    float diffuse = mix(max(ndl, 0.0), smoothstep(0.0, 0.3, ndl) * 0.92 + max(ndl, 0.0) * 0.08, worldRamp);
    if (leaf)
    {
        diffuse = max(ndl * 0.6 + 0.4, 0.0) * 0.72 + 0.28;
        shadow = mix(0.42, 1.0, shadow);
    }
    vec3 color = albedo * (ambient + sunColor * diffuse * shadow * CloudLight(fragWorld));
    if (texel.a < 0.95 && !leaf)
    {
        float amount = texel.a > 0.7 ? glowPublic : glowHome;
        float tone = dot(texel.rgb, vec3(0.3, 0.5, 0.2));
        color = mix(color, glowColor * (0.62 + 0.5 * tone), amount);
    }
    finalColor = vec4(ApplyFog(color, fragWorld), 1.0);
}";

    // The void of the Distortion World: clouds wound round a heart a long way down, in flat steps of colour and whole texels of
    // the field. texture0 is a noise that repeats (DistortionArt.Noise); its turns about the heart are whole, so no seam shows
    private const string VoidFragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
uniform sampler2D texture0;
uniform vec2 size;
uniform vec2 heart;
uniform vec2 way;
uniform float time;
uniform float lair;
uniform vec3 hue;
uniform float turn;
out vec4 finalColor;
const vec3 steps[8] = vec3[8](
    vec3(13, 10, 27), vec3(22, 16, 43), vec3(34, 23, 62), vec3(49, 31, 83), vec3(66, 42, 104), vec3(62, 70, 128), vec3(70, 112, 152), vec3(150, 204, 208));
const vec3 red[8] = vec3[8](
    vec3(13, 8, 22), vec3(24, 12, 34), vec3(40, 16, 48), vec3(62, 20, 62), vec3(92, 26, 72), vec3(130, 38, 76), vec3(176, 66, 84), vec3(236, 170, 150));
float Hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float Cloud(vec2 p) { return texture(texture0, p).r; }
void main()
{
    vec2 p = floor(fragTexCoord * size);
    // (the whole of it turns about the picture's middle when the world does)
    if (turn != 0.0)
    {
        vec2 m = floor(size * 0.5), o = p - m;
        float c = cos(turn), s = sin(turn);
        p = floor(m + vec2(o.x * c - o.y * s, o.y * c + o.x * s));
    }
    vec2 d = (p - heart) * vec2(1.0, 1.35) / 260.0;
    float r = length(d) + 0.02, a = atan(d.y, d.x) / 6.2831853, l = log(r);
    // Two clouds wound round the heart, one faster than the other, and one that lies across them and goes with the camera
    float wound = Cloud(vec2(a * 2.0 + l * 0.62 - time * 0.006, l * 0.34 + time * 0.011));
    float inner = Cloud(vec2(a * 3.0 + l * 1.1 - time * 0.013, l * 0.6 + time * 0.02) + 0.37);
    float across = Cloud((p + way) / vec2(620.0, 400.0) + vec2(time * 0.0016, 0.0));
    float arms = 0.5 + 0.5 * sin(a * 6.2831853 * 2.0 + l * 4.2 - time * 0.07);
    float v = wound * 0.46 + inner * 0.24 + across * 0.3 - 0.1 + (arms - 0.5) * 0.16;
    v = v * (0.62 + 0.5 * exp(-r * 1.1)) + 0.34 * exp(-r * 3.4) * (1.0 + lair * 0.5);
    float rung = clamp(v * 8.6, 0.0, 7.99);
    // (the border between two steps is broken by a texel's pattern, as the field's art is)
    float speck = (mod(p.x + p.y * 2.0, 4.0) < 1.0 ? 0.16 : 0.0);
    int k = int(min(rung + speck, 7.99));
    vec3 color = mix(steps[k], red[k], lair * 0.72 + (1.0 - lair) * 0.55 * smoothstep(0.62, 0.8, across) * step(2.0, rung)) * mix(vec3(1.0), hue, 1.0 - 0.6 * lair);
    // Lights so far off that they do not move with anything, each opening and closing
    vec2 q = p + floor(way * 0.3), c = floor(q / 19.0), f = q - c * 19.0;
    vec2 o = 2.0 + floor(vec2(Hash(c), Hash(c + 7.0)) * 15.0);
    float beat = fract(time * 0.11 * (0.5 + Hash(c + 3.0)) + Hash(c + 11.0));
    if (Hash(c + 19.0) > 0.74 && beat < 0.6)
    {
        float reach = beat > 0.15 && beat < 0.4 && Hash(c + 23.0) > 0.7 ? 1.0 : 0.0;
        vec2 e = abs(f - o);
        if (e.x + e.y <= reach) color = mix(color, e.x + e.y < 0.5 ? vec3(214, 236, 244) : vec3(112, 138, 186), 0.85);
    }
    finalColor = vec4(color / 255.0, 1.0);
}";

    private const string HoleFragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
out vec4 finalColor;
void main()
{
    // (light from below along its far side, falling away in texels' steps)
    vec2 p = floor(fragTexCoord * 32.0);
    float e = min(min(p.x, 31.0 - p.x), p.y);
    vec3 c = e < 2.0 ? vec3(0.29, 0.86, 0.82) : e < 5.0 ? vec3(0.16, 0.36, 0.47) : vec3(0.07, 0.06, 0.14);
    finalColor = vec4(c, 1.0);
    gl_FragDepth = 1.0;
}";

    // HD-2D billboards: pixel-art sprites lit by the scene's sun and sky, without self-shadowing
    private const string SpriteFragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
in vec3 fragWorld;
uniform sampler2D texture0;
// The card's own tint: white for everyone (so nothing moves), the lock's grey for a locked heart walking (plan 44 · SD2)
uniform vec4 colDiffuse;
uniform vec3 sunColor;
uniform vec3 skyAmbient;
out vec4 finalColor;
" + FogFunctions + CloudFunctions + MirrorFunctions + DeckFunctions + @"
void main()
{
    MirrorClip(fragWorld);
    if (UnderDeck(fragWorld)) discard;
    vec4 texel = texture(texture0, fragTexCoord);
    if (texel.a < 0.5) discard;
    // colDiffuse's alpha is how much of the card's own colour is kept against its grey (1 for everyone)
    vec3 own = texel.rgb * fragColor.rgb * colDiffuse.rgb;
    own = mix(vec3(dot(own, vec3(0.30, 0.59, 0.11))), own, colDiffuse.a);
    vec3 color = own * (skyAmbient * 0.62 + sunColor * 0.78 * CloudLight(fragWorld));
    finalColor = vec4(ApplyFog(color, fragWorld), 1.0);
}";

    // Light added on top of the scene after dark (pools on the ground, halos round lanterns): unlit, tinted by
    // the material's colour. It shares the scenery's vertex shader so that halos stay on their straightened lamps.
    private const string LightFragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
uniform sampler2D texture0;
uniform vec4 colDiffuse;
out vec4 finalColor;
void main()
{
    vec4 texel = texture(texture0, fragTexCoord);
    finalColor = vec4(texel.rgb * fragColor.rgb * colDiffuse.rgb, texel.a * colDiffuse.a);
}";

    // Shadow pass: only depth matters, but cut-out texels must not cast shadows, and what a bridge's deck hides of
    // whoever is under it casts none on its boards (the same program lays the scenery's depth down, with no deck set)
    private const string DepthFragment = @"#version 330
in vec2 fragTexCoord;
in vec3 fragWorld;
uniform sampler2D texture0;
out vec4 finalColor;
" + DeckFunctions + OverheadFunctions + @"
void main()
{
    if (UnderDeck(fragWorld)) discard;
    Overhead(fragWorld);
    if (texture(texture0, fragTexCoord).a < 0.5) discard;
    finalColor = vec4(1.0);
}";

    // A bridge's deck over whoever is drawn (Relief.DeckOver; style guide, "Relief", "Whoever goes under a bridge goes
    // under it"): nothing of them is drawn above its boards over its own tiles; and beside those tiles nothing that a
    // line through it brings down onto the boards from above. In the scene's pass the line is the camera's sight line:
    // a head goes under the deck's near edge before the feet do, as a card turned to the camera would (the field's
    // cards stand upright and stretched instead, and so stand taller than the deck they are about to go under). In the
    // shadow pass it is the sun's: what stands that tall only by the stretch casts no shadow on the boards. Nought, as
    // an unset uniform is, cuts nothing
    private const string DeckFunctions = @"
// x0 and x1 of the deck's tiles, the height its boards hide from, and 1 while a deck is over what is drawn
uniform vec4 deckOver;
// z0 and z1 of its tiles, and the height the card's foot stands at
uniform vec4 deckSpan;
// How far east and south a point a tile over the boards is carried by the pass's line on its way down to them, and how
// much of a card's height is the figure's own along that line (nought: only the deck's own tiles are asked)
uniform vec4 deckLine;
bool UnderDeck(vec3 p)
{
    if (deckOver.w < 0.5 || p.y <= deckOver.z) return false;
    if (p.x >= deckOver.x && p.x <= deckOver.y && p.z >= deckSpan.x && p.z <= deckSpan.y) return true;
    if (deckLine.z <= 0.0) return false;
    vec2 q = p.xz - (p.y - deckOver.z) * deckLine.xy;
    return q.x >= deckOver.x && q.x <= deckOver.y && q.y >= deckSpan.x && q.y <= deckSpan.y
        && (p.y - deckSpan.z) * deckLine.z < deckOver.z - deckSpan.z;
}";

    // People alone (style guide, "People's materials"; `people`, nought for a Pokémon, whose light is as it was): what a
    // look is made of, drawn over the cel light rather than in place of it. Everything is worked out from where a point
    // stands on the body at rest, so it moves with the body, and fades out before it is finer than the picture.
    private const string PeopleFunctions = @"
uniform float people;
in vec3 fragRest;

float Hash3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float Noise3(vec3 p)
{
    vec3 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(Hash3(i), Hash3(i + vec3(1, 0, 0)), f.x), mix(Hash3(i + vec3(0, 1, 0)), Hash3(i + vec3(1, 1, 0)), f.x), f.y),
               mix(mix(Hash3(i + vec3(0, 0, 1)), Hash3(i + vec3(1, 0, 1)), f.x), mix(Hash3(i + vec3(0, 1, 1)), Hash3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// The normal of a surface raised by h, from how h changes across the picture
vec3 Raised(vec3 n, float h)
{
    vec3 px = dFdx(fragWorld), py = dFdy(fragWorld);
    vec3 r1 = cross(py, n), r2 = cross(n, px);
    float det = dot(px, r1);
    vec3 g = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2);
    return normalize(abs(det) * n - g);
}

// How fine a texel of the picture is on the body: details smaller than a few of them are left out
float Fine(float size) { return 1.0 - smoothstep(0.22, 0.6, length(fwidth(fragRest)) / size); }

// Cloth: creases, broad and shallow, and the weave seen from near
float Creases(vec3 p)
{
    float a = Noise3(p * vec3(9.0, 11.0, 9.0) + 3.7), b = Noise3(p * vec3(26.0, 9.0, 26.0) + 11.3);
    a = 1.0 - abs(2.0 * a - 1.0);
    return a * a * 0.72 + b * 0.28;
}
float Weave(vec3 p) { return sin(p.x * 1500.0 + p.z * 1500.0) * sin(p.y * 1500.0); }

// A line of width w (in the pattern's own units) at every whole number of x, as soft as the picture is coarse
float Lines(float x, float w) { float d = abs(fract(x + 0.5) - 0.5), f = max(fwidth(x), 0.0001); return smoothstep(w * 0.5 + f, w * 0.5 - f * 0.2, d) * clamp(w / max(f, w), 0.0, 1.0); }

// What a garment is woven or printed as (Fabric): x how light the thread is against the cloth's own colour (0 none),
// y how far it stands out. The cloth lies flat on whichever side of the body it covers
vec2 FabricAt(int f, vec3 p)
{
    vec3 g = abs(cross(dFdx(p), dFdy(p)));
    vec2 q = g.x > g.z * 1.25 ? p.zy : p.xy;
    if (f == 1) { float l = Lines(q.x / 0.021, 0.085) * Fine(0.012); return vec2(l * 0.26 - 0.03, 0.0); }                   // pinstripe
    if (f == 2)                                                                                                      // a check
    {
        vec2 c = q / 0.052;
        float a = smoothstep(0.24, 0.27, abs(fract(c.x) - 0.5)), b = smoothstep(0.24, 0.27, abs(fract(c.y) - 0.5));
        float fine = max(Lines(c.x, 0.05), Lines(c.y, 0.05));
        return vec2(((a + b) * 0.5 - 0.5) * -0.24 + fine * 0.26, 0.0) * Fine(0.02);
    }
    if (f == 3)                                                                                                      // a knit: columns of stitches
    {
        float k = fract(q.x / 0.0105), side = abs(k - 0.5) * 2.0;
        float row = fract(q.y / 0.0085 + side * 0.55);
        float near = Fine(0.0085);
        return vec2((sin(row * 6.2832) * 0.05 - pow(side, 6.0) * 0.16) * near, ((1.0 - side * side) * 0.0011 + sin(row * 6.2832) * 0.0003) * near);
    }
    if (f == 4) { float t = Noise3(p * vec3(420.0, 60.0, 420.0)), w = Noise3(p * 7.0); return vec2((sin((q.x + q.y) * 1900.0) * 0.05 * Fine(0.0033) + (t - 0.5) * 0.16 * Fine(0.006)) + (w - 0.5) * 0.10, 0.0); }   // denim, worn paler in places
    if (f == 5) { float t = Noise3(p * 330.0), u = Noise3(p * 170.0 + 9.0); return vec2((t - 0.5) * 0.15 * Fine(0.0065) + (smoothstep(0.55, 0.95, u) * 0.11 - 0.02) * Fine(0.01), 0.0); }  // tweed
    if (f == 6)                                                                                                      // a print: leaves crossing in a lattice, a four-pointed star between them
    {
        vec2 c = q / 0.085; c.x += 0.5 * floor(c.y); vec2 d = fract(c) - 0.5;
        vec2 r = vec2(d.x + d.y, d.x - d.y) * 0.7071;
        float leaf = min(abs(length(vec2(r.x, abs(r.y) + 0.34)) - 0.47), abs(length(vec2(r.y, abs(r.x) + 0.34)) - 0.47));
        vec2 s = abs(fract(c + 0.5) - 0.5);
        float star = pow(s.x, 0.62) + pow(s.y, 0.62), e = max(fwidth(leaf), 0.004), h = max(fwidth(star), 0.006);
        return vec2(max(smoothstep(0.026 + e, 0.026 - e, leaf), smoothstep(0.42 + h, 0.42 - h, star)) * 0.30 - 0.05, 0.0) * Fine(0.03);
    }
    // herringbone: slanting threads that turn at every column
    float col = q.x / 0.017, lean = abs(fract(col * 0.5) - 0.5) * 2.0;
    float near = Fine(0.0062);
    return vec2(sin((lean * 0.017 + q.y) / 0.0062 * 6.2832) * 0.075 * near, 0.0);
}
";

    // Characters and Pokémon: two-tone cel shading with a soft terminator, plus a rim light so they stand out.
    // shadowStrength 0 skips the shadow map (for models rendered outside a scene, e.g. sprite bakes). Each
    // surface material (SurfaceMaterials) sets how soft the terminator is, a crisp highlight band, light of its
    // own and the tint of its shade; material 0 is the plain look.
    private static readonly string CharacterFragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
in vec3 fragNormal;
in vec3 fragWorld;
in vec4 fragLight;
in vec2 fragMaterial;
uniform vec4 materialLight[" + SurfaceMaterials.Count + @"];
uniform vec4 materialShade[" + SurfaceMaterials.Count + @"];
uniform sampler2D texture0;
uniform vec4 colDiffuse;
uniform vec3 sunDir;
uniform vec3 sunColor;
uniform vec3 skyAmbient;
uniform vec3 groundAmbient;
uniform float shadowStrength;
uniform float rimStrength;
uniform vec4 flash;
out vec4 finalColor;
" + ShadowFunctions + FogFunctions + CloudFunctions + MirrorFunctions + DeckFunctions + PeopleFunctions + @"
void main()
{
    MirrorClip(fragWorld);
    if (UnderDeck(fragWorld)) discard;
    vec4 texel = texture(texture0, fragTexCoord);
    if (texel.a < 0.5) discard;
    vec3 albedo = texel.rgb * colDiffuse.rgb * fragColor.rgb;
    int m = clamp(int(fragMaterial.x + 0.5), 0, " + (SurfaceMaterials.Count - 1) + @");
    vec4 ml = materialLight[m];   // terminator width, highlight strength, highlight sharpness, own light
    vec4 ms = materialShade[m];   // shade tint, rim
    vec3 n = normalize(fragNormal);
    bool person = people > 0.5;
    float crease = 0.0;
    vec2 cloth = vec2(0.0);
    if (person && m == 2)
    {
        int fabric = int(fragMaterial.y + 0.5);
        if (fabric > 0) cloth = FabricAt(fabric, fragRest);
        float near = Fine(0.05);
        if (near > 0.0)
        {
            crease = Creases(fragRest);
            // (what is finer than a finger's breadth is a shade of the cloth and never a height: raised, a thread broke the
            // edge of the light into teeth wherever the camera came near)
            n = Raised(n, (crease * 0.011 + cloth.y) * near);
            cloth.x += Weave(fragRest) * 0.028 * Fine(0.0042);
        }
    }
    else if (person && m == 4) cloth.x = (Noise3(fragRest * 190.0) - 0.5) * 0.12 * Fine(0.0053);
    albedo = cloth.x > 0.0 ? mix(albedo, vec3(0.93, 0.93, 0.96), cloth.x) : albedo * (1.0 + cloth.x);
    float ndl = dot(n, sunDir);
    float lit = smoothstep(0.0, ml.x, ndl);
    float cast = shadowStrength > 0.0 ? mix(1.0, Shadow(fragLight), shadowStrength) : 1.0;
    // A person's light turns round the body: the cel edge kept, with a slower fall under it
    if (person && m > 0 && m < 5) lit = mix(lit, smoothstep(-0.25, 0.85, ndl), m == 3 ? 0.35 : 0.5);
    lit *= cast;
    vec3 ambient = mix(groundAmbient, skyAmbient, n.y * 0.5 + 0.5) * mix(ms.rgb, vec3(1.0), lit);
    vec3 sun = sunColor * lit * CloudLight(fragWorld);
    vec3 color = albedo * (ambient * 1.08 + sun);
    vec3 v = normalize(viewPos - fragWorld);
    if (person)
    {
        float nv = max(dot(n, v), 0.0);
        vec3 h = normalize(sunDir + v);
        float sunny = cast * smoothstep(-0.1, 0.3, ndl);
        if (m == 1)
        {
            // Skin: blood under it where the light turns to shade, a soft sheen, and a bloom at its edge
            float turn = smoothstep(-0.35, 0.05, ndl) * (1.0 - smoothstep(0.05, 0.55, ndl));
            color += albedo * vec3(0.22, 0.04, 0.015) * turn * sunColor * (0.35 + 0.65 * cast);
            color += sun * (pow(max(dot(n, h), 0.0), 14.0) * 0.10 + pow(max(dot(n, h), 0.0), 60.0) * 0.07);
            color += vec3(1.0, 0.72, 0.62) * pow(1.0 - nv, 3.5) * 0.10 * (skyAmbient + sun * 0.5);
        }
        else if (m == 2)
        {
            // Cloth: darker down in a crease, a fuzz of light at its edge
            color *= 0.90 + 0.16 * mix(0.6, crease, Fine(0.05));
            color += albedo * pow(1.0 - nv, 3.0) * 0.45 * (skyAmbient + sun * 0.4);
        }
        else if (m == 3)
        {
            // Hair: fine strands down each lock, and two lights that run across them as a ring does round a head:
            // a pale one, and a wider one of the hair's own colour a little lower
            vec3 along = normalize(vec3(0.0, -1.0, 0.0) + n * n.y + vec3(0.0001, 0.0, 0.0));
            float about = atan(fragRest.x, fragRest.z);
            float strand = Noise3(vec3(about * 46.0, fragRest.y * 5.0, 3.0)) * 0.6 + Noise3(vec3(about * 120.0, fragRest.y * 9.0, 7.0)) * 0.4;
            float fine = Fine(0.012);
            strand = mix(0.5, strand, fine);
            color *= 0.80 + 0.40 * strand;
            float shift = (strand - 0.5) * 0.34;
            float t1 = dot(normalize(along + n * (0.10 + shift)), h), t2 = dot(normalize(along + n * (-0.16 + shift)), h);
            float s1 = pow(max(1.0 - t1 * t1, 0.0), 90.0), s2 = pow(max(1.0 - t2 * t2, 0.0), 22.0);
            color += (mix(albedo, vec3(1.0), 0.6) * s1 * 0.42 + albedo * s2 * 0.38) * (sun * 0.8 + skyAmbient * 0.25) * sunny;
            color += albedo * pow(1.0 - nv, 2.5) * 0.5 * skyAmbient;
        }
        else if (m == 4) color += sun * pow(max(dot(n, h), 0.0), 9.0) * 0.12;
    }
    if (ml.y > 0.0 && !(person && m == 3))
    {
        // A toon highlight: one crisp band where the half vector meets the normal
        float spec = pow(max(dot(n, normalize(sunDir + v)), 0.0), ml.z);
        color += sun * smoothstep(0.42, 0.5, spec) * ml.y;
    }
    float rim = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 3.0);
    color += (albedo * 0.6 + vec3(0.1)) * rim * rimStrength * ms.a;
    color = mix(color, albedo * 1.15, ml.w);
    color = ApplyFog(color, fragWorld);
    finalColor = vec4(mix(color, flash.rgb, flash.a), 1.0);
}";

    // Field water as pixel art. texture0 is the mask baked by PixelGround (alpha = water surface, red = texels
    // from the shore x 4). Everything is decided per ground texel and moves in whole texels: three depth bands,
    // a line of foam lapping at the shore with a broken second line further out, drifting wave marks, and
    // sparkles in sunlight.
    private const string WaterFragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
in vec3 fragWorld;
in vec4 fragLight;
uniform sampler2D texture0;
uniform vec3 sunDir;
uniform vec3 sunColor;
uniform vec3 skyAmbient;
uniform float time;
// What stands by the water, mirrored about its plane (plan 09 · L10; the style guide on water): the
// mirror pass's target, bound as the material's second map; the mirrored camera's view and projection; x of
// mirror is 1 while the water mirrors, y the plane's height, z and w the straightening's pitch and base
// (Reflections.Straightening), which the target was drawn with
uniform sampler2D texture1;
uniform mat4 mirrorVP;
uniform vec4 mirror;
uniform float upright;
out vec4 finalColor;
" + ShadowFunctions + FogFunctions + CloudFunctions + @"
// The colours of each kind of water (Waters.WaterKind, a row to a kind): the shallows, the mid and the deep band of the
// shore, then three steps of open water (style guide, ""Seas, lakes and beaches"")
const vec3 waters[42] = vec3[42](
    vec3(116, 184, 232), vec3(76, 146, 214), vec3(58, 118, 190), vec3(58, 118, 190), vec3(58, 118, 190), vec3(58, 118, 190),
    vec3(122, 200, 230), vec3(76, 152, 214), vec3(58, 122, 194), vec3(50, 108, 180), vec3(42, 94, 162), vec3(36, 82, 146),
    vec3(140, 226, 222), vec3(84, 194, 214), vec3(58, 152, 206), vec3(48, 126, 192), vec3(40, 104, 172), vec3(34, 86, 152),
    vec3(132, 190, 204), vec3(88, 152, 182), vec3(66, 126, 164), vec3(58, 112, 152), vec3(52, 100, 140), vec3(46, 90, 128),
    vec3(168, 204, 224), vec3(120, 166, 200), vec3(92, 140, 182), vec3(80, 124, 168), vec3(70, 110, 154), vec3(62, 98, 142),
    vec3(136, 160, 138), vec3(104, 136, 124), vec3(84, 116, 112), vec3(76, 106, 106), vec3(70, 98, 100), vec3(64, 90, 94),
    vec3(104, 112, 176), vec3(66, 66, 124), vec3(44, 42, 92), vec3(38, 36, 84), vec3(33, 30, 74), vec3(28, 25, 64));
// What lies on the bed (Waters.BedColours, the same list)
const vec3 beds[29] = vec3[29](
    vec3(0, 0, 0), vec3(232, 220, 176), vec3(188, 178, 146), vec3(34, 84, 74), vec3(56, 116, 86), vec3(98, 152, 100),
    vec3(82, 86, 104), vec3(126, 130, 146), vec3(172, 176, 184), vec3(178, 70, 106), vec3(232, 112, 140), vec3(252, 170, 176),
    vec3(192, 98, 52), vec3(240, 150, 78), vec3(255, 200, 124), vec3(104, 78, 160), vec3(150, 116, 208), vec3(194, 168, 240),
    vec3(214, 78, 60), vec3(255, 150, 112), vec3(84, 64, 56), vec3(122, 94, 76), vec3(158, 128, 100), vec3(238, 240, 244),
    vec3(188, 148, 58), vec3(240, 210, 98), vec3(30, 78, 132), vec3(132, 232, 224), vec3(204, 248, 238));
const vec3 foam = vec3(236.0, 246.0, 255.0) / 255.0;
const vec3 foamThin = vec3(176.0, 218.0, 248.0) / 255.0;
const vec3 waveLight = vec3(150.0, 206.0, 246.0) / 255.0;
const vec3 waveDark = vec3(46.0, 104.0, 186.0) / 255.0;

float Hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

" + OverheadFunctions + @"
void main()
{
    Overhead(fragWorld);
    ivec2 size = textureSize(texture0, 0);
    ivec2 cell = clamp(ivec2(floor(fragTexCoord * vec2(size))), ivec2(0), size - 1);
    vec4 mask = texelFetch(texture0, cell, 0);
    float dist = mask.r * 63.75;
    vec2 t = floor(fragWorld.xz * 32.0);
    // A wave on a beach, one every seven seconds: how far through it the shore is here (the same for the water and the sand),
    // and how far up the sand it runs, in texels
    float beat = time * 0.143 + 0.16 * sin(t.x * 0.021 + 1.0) + 0.16 * sin(t.y * 0.024) + 0.05 * sin((t.x - t.y) * 0.083);
    float wave = fract(beat), reach = 7.0 + 9.0 * Hash(vec2(floor(beat), 5.0));
    if (mask.a < 0.5)
    {
        if (mask.a < 0.2) discard;
        // Up over the sand quickly, slower back, and a while with nothing but the wet it left
        float up = wave < 0.3 ? 1.0 - (1.0 - wave / 0.3) * (1.0 - wave / 0.3) : wave < 0.72 ? 1.0 - (wave - 0.3) / 0.42 * (wave - 0.3) / 0.42 : 0.0;
        float edge = floor(reach * up + (up > 0.0 ? 1.6 * sin(t.x * 0.31 + t.y * 0.27) : 0.0));
        float wet = dist < reach * (wave < 0.3 ? up : 1.0) ? 0.2 * (1.0 - smoothstep(0.7, 1.0, wave)) : 0.0;
        vec4 wash = vec4(92.0 / 255.0, 78.0 / 255.0, 62.0 / 255.0, max(wet, dist < 3.0 ? 0.16 : 0.0));
        if (dist < edge - 1.0)
        {
            // A film of clear water, thinner the further up, with a lace of froth lying on it that thins as it runs back
            wash = vec4(waters[(int(mask.g * 255.0 + 0.5) & 7) * 6] / 255.0, 0.62 - 0.3 * dist / 16.0);
            float lace = sin(t.x * 0.55 + 1.8 * sin(t.y * 0.34 + edge * 0.2)) + sin(t.y * 0.6 - edge * 0.25 + 1.8 * sin(t.x * 0.29));
            if (abs(lace) < (wave < 0.3 ? 0.3 : 0.3 * (1.0 - wave)) && dist > edge - 9.0) wash = vec4(foam, 0.75);
        }
        else if (dist <= edge && (wave < 0.34 || Hash(floor(t / 2.0) + 9.0) > (wave - 0.34) * 2.2)) wash = vec4(foam, 0.92);
        if (wash.a < 0.02) discard;
        wash.rgb *= skyAmbient + sunColor * max(sunDir.y, 0.0) * Shadow(fragLight) * CloudLight(fragWorld);
        finalColor = vec4(ApplyFog(wash.rgb, fragWorld), wash.a);
        return;
    }
    // What the mask's green and blue say (Waters.Green, Waters.Blue): the current, whether a beach is near, the kind of
    // water; how far out it is and what lies on the bed, looked at through a surface that shifts it by a texel
    int green = int(mask.g * 255.0 + 0.5), kind = min(green & 7, 6) * 6;
    bool beach = ((green >> 3) & 1) == 1;
    int out4 = int(mask.b * 255.0 + 0.5) >> 6;
    vec3 shallow = waters[kind] / 255.0, middle = waters[kind + 1] / 255.0, deep = waters[kind + 2 + out4] / 255.0;

    // Depth bands whose edges breathe by a texel
    float breathe = sin(time * 0.9 + t.x * 0.11 + t.y * 0.17) * 1.2;
    vec3 color = dist + breathe < 7.0 ? shallow : dist + breathe < 20.0 ? middle : deep;
    int lying = int(texelFetch(texture0, clamp(cell + ivec2(int(floor(1.1 * sin(time * 1.1 + t.y * 0.37) + 0.5)), 0), ivec2(0), size - 1), 0).b * 255.0 + 0.5) & 63;
    if (lying > 0 && dist > 2.5) color = mix(beds[min(lying, 28)] / 255.0, color, lying >= 26 ? 0.68 : dist < 7.0 ? 0.22 : dist < 20.0 ? 0.34 : 0.5);
    // Slow swells over the mid and the deep water, in three flat steps (style guide, ""Livelier land"")
    if (dist + breathe >= 7.0)
    {
        float swell = sin(t.x * 0.022 + 1.5 * sin(t.y * 0.017 + time * 0.13) - time * 0.35) + 0.6 * sin(t.y * 0.031 - time * 0.21 + t.x * 0.007);
        color = swell > 0.75 ? mix(color, shallow, 0.16) : swell < -0.8 ? mix(color, waveDark * 0.8, 0.22) : color;
    }
    // (What is still the band's own colour once the marks are drawn takes the reflection: the marks lie over it)
    vec3 band = color;

    // Wave marks: a light dash with dipped ends and a dark line under it, one to a cell, drifting east
    vec2 p = vec2(t.x - floor(time * 2.0), t.y);
    vec2 c = floor(p / vec2(22.0, 11.0));
    vec2 f = p - c * vec2(22.0, 11.0);
    float h1 = Hash(c), h2 = Hash(c + 17.0), h3 = Hash(c + 43.0);
    float len = 4.0 + floor(h2 * 5.0);
    vec2 o = vec2(floor(h1 * (22.0 - len)), 1.0 + floor(h3 * 7.0));
    if (h2 > 0.3 && fract(h1 + time * 0.09) < 0.72 && dist > 9.0 && f.x >= o.x && f.x < o.x + len)
    {
        float dip = (f.x == o.x || f.x == o.x + len - 1.0) ? 1.0 : 0.0;
        if (f.y == o.y + dip) color = waveLight;
        else if (f.y == o.y + dip + 1.0) color = waveDark;
    }

    // Out on the open sea a crest rises here and there, runs a few tiles toward the south and breaks: an arc of foam two
    // texels thick with a dark face before it and its froth trailing behind
    if (out4 > 0 && kind > 0 && kind <= 12)
    {
        const vec2 field = vec2(104.0, 58.0);
        vec2 wp = vec2(t.x - floor(time * 3.0), t.y);
        vec2 wc = floor(wp / field), wf = wp - wc * field;
        float w1 = Hash(wc + 301.0), w2 = Hash(wc + 307.0), w3 = Hash(wc + 311.0);
        float age = fract(time * 0.085 + w1) / 0.55;
        if (w2 < (out4 == 1 ? 0.35 : 0.62) && age < 1.0)
        {
            float half = floor((10.0 + 16.0 * w3) * sin(age * 3.1416));
            float dx = wf.x - floor(32.0 + 40.0 * w1), reachy = abs(dx) / max(half, 1.0);
            float dy = wf.y - floor(12.0 + 20.0 * w3) - floor(age * 14.0) + floor(dx * dx * 0.014 + 0.8 * sin(dx * 0.4 + w1 * 6.0));
            if (abs(dx) <= half)
            {
                float thick = reachy < 0.7 ? 2.0 : 1.0;
                if (dy <= 0.0 && dy > -thick) color = foam;
                else if (dy == 1.0) color = mix(color, waveDark * 0.8, 0.7);
                else if (dy <= -thick && dy > -thick - 5.0 * (1.0 - reachy) * min(1.0, age * 2.0) && Hash(vec2(floor(wf.x / 2.0), wf.y) + wc) > 0.45 + 0.1 * -dy) color = mix(color, foamThin, 0.6);
            }
        }
    }

    // A wave coming in on a beach: a crest that thickens and whitens as it nears the sand, which it reaches as the one before
    // has drained away
    if (beach && dist < 30.0 && wave > 0.55)
    {
        float at = 28.0 * (1.0 - wave) / 0.45 + 1.5 * sin(t.x * 0.13 + t.y * 0.11);
        float thick = 1.0 + 2.0 * smoothstep(0.55, 0.95, wave);
        if (dist >= at && dist < at + thick) color = Hash(floor(t / 3.0) + floor(beat)) > 0.55 - (wave - 0.55) * 1.6 ? foam : foamThin;
        else if (dist < at && dist >= at - 1.0) color = mix(color, waveDark, 0.45);
        else if (dist >= at + thick && dist < at + thick + 5.0 && Hash(floor(t / 2.0) + 31.0) > 0.72) color = mix(color, foamThin, 0.7);
    }
    // Crests of broken light rolling in toward the shore, one every six seconds, turning to foam as they near it
    else if (dist > 9.0 && dist < 60.0)
    {
        // (bent by a third of a tile either way: a line that kept its distance from a straight shore drew a pool's own outline)
        float bend = 6.0 * sin(t.x * 0.045 + 1.3 * sin(t.y * 0.03)) + 6.0 * sin(t.y * 0.05 + 1.1 * sin(t.x * 0.035) + 2.0);
        float roll = (dist + bend) / 26.0 + time * 0.16;
        float crest = floor(roll);
        // (two texels thick, in short lengths with gaps between, each length of its own strength)
        float piece = Hash(floor(vec2(t.x + 3.0 * crest, t.y) / 6.0) + crest);
        if ((roll - crest) * 26.0 < 2.0 && piece > 0.5) color = mix(color, dist < 24.0 ? foamThin : waveLight, piece > 0.75 ? 0.75 : 0.4);
    }
    // Light on the bed of the shallows: a net a texel thick that wanders
    else if (dist > 2.5 && dist < 8.0)
    {
        float net = sin(t.x * 0.42 + 1.7 * sin(t.y * 0.23 + time * 0.7)) + sin(t.y * 0.47 + 1.7 * sin(t.x * 0.19 - time * 0.6));
        if (abs(net) < 0.13) color = mix(color, foam, 0.45);
    }

    // Foam: a line at the shore that laps in and out, and a broken one further out
    float lap = 1.6 + sin(time * 1.3 + (t.x + t.y) * 0.09);
    float ring = 5.0 + sin(time * 0.8 + (t.x - t.y) * 0.07) * 2.0;
    if (beach) { if (dist < 1.5 && wave > 0.3) color = foamThin; }
    else if (dist < lap) color = foam;
    else if (abs(dist - ring) < 0.55 && Hash(floor(t / 3.0) + 5.0) > 0.42) color = foamThin;

    // A strong current (the style guide's water, 'Strong current'; the mask's green, its upper three bits: 1 east, 2 west,
    // 3 north, 4 south): streaks along the flow, one to a cell 16 along by 4 across, a head of foam two texels long at the
    // leading end, thin foam behind it and a last texel of wave light, running 8 texels a second in whole texels
    float flow = float(green >> 5);
    if (flow > 0.5 && dist >= lap)
    {
        vec2 q = flow < 1.5 ? vec2(t.x, t.y) : flow < 2.5 ? vec2(-t.x, t.y) : flow < 3.5 ? vec2(-t.y, t.x) : vec2(t.y, t.x);
        q.x -= floor(time * 8.0);
        vec2 qc = floor(q / vec2(16.0, 4.0));
        vec2 qf = q - qc * vec2(16.0, 4.0);
        float k1 = Hash(qc + 211.0), k2 = Hash(qc + 223.0), k3 = Hash(qc + 227.0);
        float slen = 6.0 + floor(k2 * 6.0);
        vec2 so = vec2(floor(k1 * (16.0 - slen)), floor(k3 * 3.0));
        if (Hash(qc + 229.0) > 0.2 && qf.x >= so.x && qf.x < so.x + slen)
        {
            float from = qf.x - so.x;
            if (qf.y == so.y) color = from >= slen - 2.0 ? foam : from < 1.0 ? waveLight : foamThin;
            else if (qf.y == so.y + 1.0 && from >= 1.0) color = waveDark;
        }
    }

    // The water of the Distortion World takes nothing of the sea's blue: its foam and its marks are its own violets
    if (kind == 36) color = mix(color, mix(deep, vec3(0.72, 0.74, 0.96), dot(color, vec3(0.3, 0.5, 0.2))), 0.8);

    float shadow = Shadow(fragLight);
    float sun = max(sunDir.y, 0.0) * shadow * CloudLight(fragWorld);

    // Blue water under blue moonlight would glow: after dark it is drawn darker and greyer
    const vec3 luma = vec3(0.3, 0.5, 0.2);
    float daylight = smoothstep(0.6, 0.95, dot(skyAmbient + sunColor * max(sunDir.y, 0.0), luma));
    // (a low sun's light is far redder than it is blue: the evening's water keeps its colour and takes the sky's on its swells)
    float dusk = smoothstep(1.8, 2.6, sunColor.r / max(sunColor.b, 0.05)), moon = 1.0 - max(smoothstep(0.35, 0.7, dot(skyAmbient, luma)), dusk);
    daylight = max(daylight, dusk * 0.8);

    // Sparkles: a plus sign that flashes for a moment, where the sun reaches
    vec2 sc = floor(t / 30.0);
    vec2 sf = t - sc * 30.0 - (floor(vec2(Hash(sc + 3.0), Hash(sc + 7.0)) * 24.0) + 3.0);
    float life = fract(time * 0.4 + Hash(sc + 91.0));
    if (life < 0.2 && dist > 6.0 && sun > 0.3 && daylight > 0.5)
    {
        float arm = (life > 0.05 && life < 0.14) ? 2.0 : 1.0;
        if ((sf.x == 0.0 && abs(sf.y) <= arm) || (sf.y == 0.0 && abs(sf.x) <= arm)) color = vec3(1.0);
    }

    bool plain = color == band;
    color = mix(mix(vec3(dot(color, luma)), color, 0.55) * 0.62, color, daylight);
    color *= skyAmbient + sunColor * sun;

    // The low sun's fire on the water, and the moon's silver: broad fields that wander, in them short strokes that flare and go
    if (dusk + moon > 0.05 && dist > 4.0 && shadow > 0.4)
    {
        float where = sin(t.x * 0.011 + time * 0.05 + 1.3 * sin(t.y * 0.009)) + sin(t.y * 0.017 - time * 0.04 + 1.6 * sin(t.x * 0.007));
        if (where > 0.0 && dusk > 0.05) color = mix(color, vec3(0.98, 0.52, 0.36), dusk * (where > 0.9 ? 0.26 : 0.13));
        vec2 gc = floor(t / vec2(10.0, 3.0)), gf = t - gc * vec2(10.0, 3.0);
        float flare = Hash(gc + 3.7 * floor(time * 2.4 + 9.0 * Hash(gc + 401.0)));
        if (gf.y == 1.0 && gf.x < 2.0 + floor(5.0 * Hash(gc + 409.0)) && flare > (dusk > 0.05 ? 0.93 : 0.97) - 0.13 * max(where, 0.0))
        {
            color = mix(color, dusk > 0.05 ? vec3(1.0, 0.82, 0.52) : vec3(0.60, 0.70, 0.92), dusk > 0.05 ? 0.85 * dusk : 0.75 * moon);
            plain = false;
        }
    }

    // The reflection (plan 09 · L10): in the mid and deep bands of the water at the mirror's height, one colour per
    // field texel read at its middle, each row pushed a texel east or west on a slow swell, broken into runs of six
    // that drift with the wave marks, about one in six left plain; darkened toward the band it lies in
    if (mirror.x > 0.5 && plain && dist + breathe >= 7.0 && abs(fragWorld.y - mirror.y) < 0.05)
    {
        float swell = floor(1.2 * sin(time * 1.5 + t.y * 0.9) + 0.5);
        float run = floor((t.x - floor(time * 2.0)) / 6.0);
        if (Hash(vec2(run, t.y) + 71.0) > 0.16)
        {
            vec3 at = vec3((t.x + swell + 0.5) / 32.0, mirror.y, (t.y + 0.5) / 32.0);
            vec4 m = mirrorVP * vec4(at, 1.0);
            // Straightened as the mirror pass drew it: x over the depth of the ground under the point
            float foot = m.w + (at.y * mirror.z + mirror.w) * upright;
            vec2 uv = vec2(m.x / foot, m.y / m.w) * 0.5 + 0.5;
            if (m.w > 0.0 && uv.x >= 0.0 && uv.y >= 0.0 && uv.x <= 1.0 && uv.y <= 1.0)
            {
                vec4 seen = texture(texture1, uv);
                color = mix(color, mix(seen.rgb, color, 0.35) * 0.82, seen.a * 0.7);
            }
        }
    }
    finalColor = vec4(ApplyFog(color, fragWorld), 1.0);
}";

    // Battle water, in the battles' smooth style: two drifting layers of a soft texture, rippling sun glints, a
    // sky tint at grazing angles and foam at the shore (vertex red = how close each vertex is to the shore).
    private const string SoftWaterFragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
in vec3 fragWorld;
in vec4 fragLight;
uniform sampler2D texture0;
uniform vec3 sunDir;
uniform vec3 sunColor;
uniform vec3 skyAmbient;
uniform float time;
out vec4 finalColor;
" + ShadowFunctions + FogFunctions + @"
void main()
{
    vec2 uv1 = fragWorld.xz * 0.21 + vec2(time * 0.020, time * 0.011);
    vec2 uv2 = fragWorld.xz * 0.13 + vec2(-time * 0.014, time * 0.017);
    vec3 water = (texture(texture0, uv1).rgb + texture(texture0, uv2).rgb) * 0.5;

    float w1 = sin(fragWorld.x * 1.3 + time * 1.2) * cos(fragWorld.z * 1.7 - time * 0.9);
    float w2 = sin((fragWorld.x + fragWorld.z) * 2.1 - time * 1.7);
    vec3 n = normalize(vec3(w1 * 0.12, 1.0, w2 * 0.12));
    vec3 v = normalize(viewPos - fragWorld);
    vec3 h = normalize(v + sunDir);
    float shadow = Shadow(fragLight);
    float sun = length(sunColor);
    float spec = pow(max(dot(n, h), 0.0), 90.0) * 0.9 * shadow * sun;
    float fresnel = pow(1.0 - max(dot(n, v), 0.0), 3.0);

    vec3 color = water * (skyAmbient + sunColor * 0.7 * shadow) + vec3(spec);
    color = mix(color, skyAmbient * 1.25 + sunColor * 0.25, fresnel * 0.4);

    float foam = smoothstep(0.55, 0.95, fragColor.r + (texture(texture0, fragWorld.xz * 0.6 + vec2(time * 0.04, 0.0)).g - 0.5) * 0.3);
    color = mix(color, (skyAmbient + sunColor) * 0.95, foam * 0.85);
    finalColor = vec4(ApplyFog(color, fragWorld), 1.0);
}";

    // Final composite: FXAA (single-sample presets), tilt-shift blur toward the top and bottom of the screen,
    // the wider depth-of-field blur, ambient occlusion, outlines where depth jumps (battle stages), bloom, then
    // grading and a vignette.
    private const string PostFragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
uniform sampler2D texture0;
uniform sampler2D blurTex;
uniform sampler2D bloomTex;
uniform sampler2D aoTex;
uniform sampler2D depthTex;
uniform vec2 texel;
uniform float blurStrength;
uniform float dof;
uniform float focusBand;
uniform float bloomStrength;
uniform float aoStrength;
uniform float outlineStrength;
uniform float outlineWidth;
uniform float nearPlane;
uniform float farPlane;
uniform float fxaa;
uniform float saturation;
uniform float contrast;
uniform vec3 shadowTint;
uniform vec3 highlightTint;
uniform float vignette;
uniform vec4 ripple;
uniform vec2 part;
uniform float enlarge;
out vec4 finalColor;


const vec2 taps[12] = vec2[](
    vec2(-0.326, -0.406), vec2(-0.840, -0.074), vec2(-0.696, 0.457), vec2(-0.203, 0.621),
    vec2(0.962, -0.195), vec2(0.473, -0.480), vec2(0.519, 0.767), vec2(0.185, -0.893),
    vec2(0.507, 0.064), vec2(0.896, 0.412), vec2(-0.322, -0.933), vec2(-0.792, -0.598));

const vec3 lumaWeights = vec3(0.299, 0.587, 0.114);

// FXAA in the spirit of Timothy Lottes' console version: blend along the local edge direction
vec3 Fxaa(vec2 uv)
{
    vec3 rgbNW = texture(texture0, uv + vec2(-1.0, -1.0) * texel).rgb;
    vec3 rgbNE = texture(texture0, uv + vec2(1.0, -1.0) * texel).rgb;
    vec3 rgbSW = texture(texture0, uv + vec2(-1.0, 1.0) * texel).rgb;
    vec3 rgbSE = texture(texture0, uv + vec2(1.0, 1.0) * texel).rgb;
    vec3 rgbM = texture(texture0, uv).rgb;
    float lNW = dot(rgbNW, lumaWeights), lNE = dot(rgbNE, lumaWeights);
    float lSW = dot(rgbSW, lumaWeights), lSE = dot(rgbSE, lumaWeights), lM = dot(rgbM, lumaWeights);
    float lMin = min(lM, min(min(lNW, lNE), min(lSW, lSE)));
    float lMax = max(lM, max(max(lNW, lNE), max(lSW, lSE)));
    vec2 dir = vec2(-((lNW + lNE) - (lSW + lSE)), (lNW + lSW) - (lNE + lSE));
    float reduce = max((lNW + lNE + lSW + lSE) * 0.03125, 1.0 / 128.0);
    float rcpMin = 1.0 / (min(abs(dir.x), abs(dir.y)) + reduce);
    dir = clamp(dir * rcpMin, vec2(-8.0), vec2(8.0)) * texel;
    vec3 rgbA = 0.5 * (texture(texture0, uv + dir * (1.0 / 3.0 - 0.5)).rgb + texture(texture0, uv + dir * (2.0 / 3.0 - 0.5)).rgb);
    vec3 rgbB = rgbA * 0.5 + 0.25 * (texture(texture0, uv - dir * 0.5).rgb + texture(texture0, uv + dir * 0.5).rgb);
    float lB = dot(rgbB, lumaWeights);
    return (lB < lMin || lB > lMax) ? rgbA : rgbB;
}

// The scene enlarged to a bigger picture: a cubic (Catmull-Rom's, a little keener) in nine of the card's own blends,
// which keeps a texel's edge an edge where a plain blend of four spreads it, held between the darkest and the
// brightest of the texels round it so that no edge gets a halo
vec3 Enlarge(vec2 uv)
{
    vec2 low = texel * 0.5, high = part - texel * 0.5;
    vec2 at = uv / texel;
    vec2 c = floor(at - 0.5) + 0.5;
    vec2 f = at - c;
    const float k = 0.62;
    vec2 w0 = f * (-k + f * (2.0 * k - k * f));
    vec2 w1 = 1.0 + f * f * ((k - 3.0) + (2.0 - k) * f);
    vec2 w2 = f * (k + f * ((3.0 - 2.0 * k) + (k - 2.0) * f));
    vec2 w3 = f * f * (-k + k * f);
    vec2 w12 = w1 + w2;
    vec2 p0 = clamp((c - 1.0) * texel, low, high), p12 = clamp((c + w2 / w12) * texel, low, high), p3 = clamp((c + 2.0) * texel, low, high);
    vec3 n = texture(texture0, vec2(p12.x, p0.y)).rgb, w = texture(texture0, vec2(p0.x, p12.y)).rgb;
    vec3 m = texture(texture0, p12).rgb;
    vec3 e = texture(texture0, vec2(p3.x, p12.y)).rgb, s = texture(texture0, vec2(p12.x, p3.y)).rgb;
    vec3 sum = n * w12.x * w0.y + w * w0.x * w12.y + m * w12.x * w12.y + e * w3.x * w12.y + s * w12.x * w3.y;
    float whole = w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y;
    sum /= whole;
    vec3 a = texture(texture0, clamp(c * texel, low, high)).rgb, b = texture(texture0, clamp((c + vec2(1.0, 0.0)) * texel, low, high)).rgb;
    vec3 d = texture(texture0, clamp((c + vec2(0.0, 1.0)) * texel, low, high)).rgb, g = texture(texture0, clamp((c + 1.0) * texel, low, high)).rgb;
    return clamp(sum, min(min(a, b), min(d, g)), max(max(a, b), max(d, g)));
}

float InverseDepth(vec2 uv)
{
    float z = texture(depthTex, uv).r * 2.0 - 1.0;
    return (farPlane + nearPlane - z * (farPlane - nearPlane)) / (2.0 * nearPlane * farPlane);
}

void main()
{
    // The picture's own place (0 to 1), and where that is in the scene target, whose top-left part alone holds the
    // scene at a step of dynamic resolution (plan 16 · T23); the half-size buffers hold the part whole
    vec2 uv = fragTexCoord / part;
    // A scene's ripple: each row of the field's texels pushed sideways by whole texels on a sine (SceneFx.RippleOffset)
    if (ripple.x > 0.0)
    {
        float row = floor(uv.y * ripple.w);
        uv.x = clamp(uv.x + floor(ripple.x * sin(6.2831853 * row / 24.0 + ripple.y) + 0.5) * ripple.z, 0.0, 1.0);
    }
    vec2 src = uv * part;
    vec3 color = fxaa > 0.5 ? Fxaa(src) : enlarge > 0.5 ? Enlarge(src) : texture(texture0, src).rgb;

    float band = abs(uv.y - 0.5) * 2.0;
    float edge = smoothstep(focusBand, 1.0, band);
    float radius = edge * blurStrength;
    if (radius > 0.05)
    {
        if (radius < 2.5)
        {
            // Close in, four taps on the diagonals round the middle one lie as close as the texels themselves
            // (each is the card's own blend of four), and are as wide a blur as the disc is at this radius
            vec2 o = texel * radius * 0.64;
            color = (color + texture(texture0, src + o).rgb + texture(texture0, src - o).rgb
                + texture(texture0, src + vec2(o.x, -o.y)).rgb + texture(texture0, src + vec2(-o.x, o.y)).rgb) * 0.2;
        }
        else
        {
            // Further out so few would show as doubled edges: the whole disc
            vec3 sum = color;
            for (int i = 0; i < 12; i++) sum += texture(texture0, src + taps[i] * radius * texel).rgb;
            color = sum / 13.0;
        }
    }
    if (dof > 0.0) color = mix(color, texture(blurTex, uv).rgb, edge * dof);
    if (aoStrength > 0.0) color *= mix(1.0, texture(aoTex, uv).r, aoStrength);

    // Outlines on the near side of depth steps. Inverse depth is linear across flat surfaces in screen space,
    // so its Laplacian is zero on the ground and only fires at silhouettes and creases.
    if (outlineStrength > 0.0)
    {
        vec2 o = texel * outlineWidth;
        float c = InverseDepth(src);
        float around = InverseDepth(src + vec2(o.x, 0.0)) + InverseDepth(src - vec2(o.x, 0.0))
                     + InverseDepth(src + vec2(0.0, o.y)) + InverseDepth(src - vec2(0.0, o.y));
        float rise = (4.0 * c - around) / c;
        color *= 1.0 - smoothstep(0.06, 0.2, rise) * outlineStrength;
    }

    if (bloomStrength > 0.0) color += texture(bloomTex, uv).rgb * bloomStrength;

    float luma = dot(color, lumaWeights);
    color *= mix(shadowTint, highlightTint, smoothstep(0.15, 0.85, luma));
    color = mix(vec3(luma), color, saturation);
    color = (color - 0.5) * contrast + 0.5;

    vec2 d = (uv - 0.5) * vec2(1.25, 1.0);
    color *= mix(1.0 - vignette, 1.0, smoothstep(0.85, 0.3, length(d)));
    finalColor = vec4(clamp(color, 0.0, 1.0), 1.0);
}";

    // The scene's edges smoothed at the scene's own size, before the composite enlarges it
    private const string SmoothFragment = @"#version 330
in vec2 fragTexCoord;
uniform sampler2D texture0;
uniform vec2 texel;
out vec4 finalColor;
const vec3 lumaWeights = vec3(0.299, 0.587, 0.114);

// FXAA in the spirit of Timothy Lottes' console version: blend along the local edge direction
vec3 Fxaa(vec2 uv)
{
    vec3 rgbNW = texture(texture0, uv + vec2(-1.0, -1.0) * texel).rgb;
    vec3 rgbNE = texture(texture0, uv + vec2(1.0, -1.0) * texel).rgb;
    vec3 rgbSW = texture(texture0, uv + vec2(-1.0, 1.0) * texel).rgb;
    vec3 rgbSE = texture(texture0, uv + vec2(1.0, 1.0) * texel).rgb;
    vec3 rgbM = texture(texture0, uv).rgb;
    float lNW = dot(rgbNW, lumaWeights), lNE = dot(rgbNE, lumaWeights);
    float lSW = dot(rgbSW, lumaWeights), lSE = dot(rgbSE, lumaWeights), lM = dot(rgbM, lumaWeights);
    float lMin = min(lM, min(min(lNW, lNE), min(lSW, lSE)));
    float lMax = max(lM, max(max(lNW, lNE), max(lSW, lSE)));
    vec2 dir = vec2(-((lNW + lNE) - (lSW + lSE)), (lNW + lSW) - (lNE + lSE));
    float reduce = max((lNW + lNE + lSW + lSE) * 0.03125, 1.0 / 128.0);
    float rcpMin = 1.0 / (min(abs(dir.x), abs(dir.y)) + reduce);
    dir = clamp(dir * rcpMin, vec2(-8.0), vec2(8.0)) * texel;
    vec3 rgbA = 0.5 * (texture(texture0, uv + dir * (1.0 / 3.0 - 0.5)).rgb + texture(texture0, uv + dir * (2.0 / 3.0 - 0.5)).rgb);
    vec3 rgbB = rgbA * 0.5 + 0.25 * (texture(texture0, uv - dir * 0.5).rgb + texture(texture0, uv + dir * 0.5).rgb);
    float lB = dot(rgbB, lumaWeights);
    return (lB < lMin || lB > lMax) ? rgbA : rgbB;
}

void main() { finalColor = vec4(Fxaa(fragTexCoord), 1.0); }";

    // Half-resolution chains for bloom and depth of field: one 4-tap downsample of the scene, which both start
    // from, then separable 9-tap Gaussian blurs. The glow's first blur keeps only what is brighter than a
    // threshold (threshold 1 keeps everything).
    private const string DownFragment = @"#version 330
in vec2 fragTexCoord;
uniform sampler2D texture0;
uniform vec2 texel;
out vec4 finalColor;
void main()
{
    vec3 c = texture(texture0, fragTexCoord + vec2(-texel.x, -texel.y)).rgb
           + texture(texture0, fragTexCoord + vec2(texel.x, -texel.y)).rgb
           + texture(texture0, fragTexCoord + vec2(-texel.x, texel.y)).rgb
           + texture(texture0, fragTexCoord + vec2(texel.x, texel.y)).rgb;
    finalColor = vec4(c * 0.25, 1.0);
}";

    private const string DepthCopyFragment = @"#version 330
in vec2 fragTexCoord;
uniform sampler2D texture0;
out vec4 finalColor;
void main()
{
    finalColor = vec4(texture(texture0, fragTexCoord).r, 0.0, 0.0, 1.0);
}";

    private const string BlurFragment = @"#version 330
in vec2 fragTexCoord;
uniform sampler2D texture0;
uniform vec2 direction;
uniform float threshold;
out vec4 finalColor;

vec3 Bright(vec2 uv)
{
    vec3 c = texture(texture0, uv).rgb;
    if (threshold >= 1.0) return c;
    return c * smoothstep(threshold, threshold + 0.2, max(c.r, max(c.g, c.b)));
}

void main()
{
    vec3 c = Bright(fragTexCoord) * 0.2270270270;
    c += Bright(fragTexCoord + direction * 1.3846153846) * 0.3162162162;
    c += Bright(fragTexCoord - direction * 1.3846153846) * 0.3162162162;
    c += Bright(fragTexCoord + direction * 3.2307692308) * 0.0702702703;
    c += Bright(fragTexCoord - direction * 3.2307692308) * 0.0702702703;
    finalColor = vec4(c, 1.0);
}";

    // Screen-space ambient occlusion from the depth buffer alone: view positions are rebuilt from depth, the
    // normal from the flatter pair of neighbours, and 12 samples in the normal's hemisphere are tested.
    private const string SsaoFragment = @"#version 330
in vec2 fragTexCoord;
uniform sampler2D texture0;
uniform vec2 depthTexel;
uniform float nearPlane;
uniform float farPlane;
uniform vec2 tanHalf;
uniform float radius;
out vec4 finalColor;

const vec3 kernel[12] = vec3[](
    vec3(0.10, 0.06, 0.08), vec3(-0.12, 0.10, 0.12), vec3(0.04, -0.18, 0.14), vec3(-0.22, -0.08, 0.16),
    vec3(0.28, 0.14, 0.10), vec3(-0.10, 0.34, 0.22), vec3(0.20, -0.36, 0.26), vec3(-0.44, 0.12, 0.30),
    vec3(0.50, 0.30, 0.34), vec3(-0.30, -0.58, 0.40), vec3(0.16, 0.74, 0.46), vec3(-0.78, -0.24, 0.52));

float LinearDepth(float d)
{
    float z = d * 2.0 - 1.0;
    return 2.0 * nearPlane * farPlane / (farPlane + nearPlane - z * (farPlane - nearPlane));
}

vec3 ViewPos(vec2 uv)
{
    float z = LinearDepth(texture(texture0, uv).r);
    return vec3((uv * 2.0 - 1.0) * tanHalf * z, -z);
}

void main()
{
    vec2 uv = fragTexCoord;
    if (texture(texture0, uv).r >= 0.99999) { finalColor = vec4(1.0); return; }
    vec3 p = ViewPos(uv);
    vec2 dx = vec2(depthTexel.x * 3.0, 0.0), dy = vec2(0.0, depthTexel.y * 3.0);
    vec3 pr = ViewPos(uv + dx), pl = ViewPos(uv - dx), pu = ViewPos(uv + dy), pd = ViewPos(uv - dy);
    vec3 ddx = abs(pr.z - p.z) < abs(p.z - pl.z) ? pr - p : p - pl;
    vec3 ddy = abs(pu.z - p.z) < abs(p.z - pd.z) ? pu - p : p - pd;
    vec3 n = normalize(cross(ddx, ddy));
    if (dot(n, p) > 0.0) n = -n;

    float a = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
    vec3 rnd = vec3(cos(a), sin(a), 0.0);
    vec3 t = normalize(rnd - n * dot(rnd, n));
    mat3 tbn = mat3(t, cross(n, t), n);

    float occlusion = 0.0;
    for (int i = 0; i < 12; i++)
    {
        vec3 s = p + tbn * kernel[i] * radius;
        vec2 suv = (s.xy / -s.z) / tanHalf * 0.5 + 0.5;
        if (suv.x < 0.0 || suv.x > 1.0 || suv.y < 0.0 || suv.y > 1.0) continue;
        float sceneZ = -LinearDepth(texture(texture0, suv).r);
        float range = smoothstep(0.0, 1.0, radius / max(abs(p.z - sceneZ), 1e-4));
        occlusion += (sceneZ >= s.z + 0.03 * radius) ? range : 0.0;
    }
    finalColor = vec4(vec3(1.0 - occlusion / 12.0), 1.0);
}";

    public bool Loaded { get; private set; }

    /// <summary>
    /// Whether the shadow map compares for itself (see <see cref="Gl.CompareDepth"/>): the programs that read it
    /// are compiled for one way or the other, and <see cref="ShadowMap"/> sets its texture up to match.
    /// </summary>
    public static bool HardwareShadows => Gl.Available;

    /// <summary>A program that reads the shadow map, compiled for the way this machine filters it.</summary>
    private static string Shadowed(string fragment) =>
        HardwareShadows ? fragment.Replace("#version 330", "#version 330\n#define HARDWARE_PCF") : fragment;

    public void Load()
    {
        if (Loaded) return;
        World = Gpu.ShaderFrom(CommonVertex, Shadowed(WorldFragment), "shader");
        Depth = Gpu.ShaderFrom(CommonVertex, DepthFragment, "shader");
        Prepass = Gpu.ShaderFrom(CommonVertex, DepthFragment, "shader");
        Character = Gpu.ShaderFrom(CommonVertex, Shadowed(CharacterFragment), "shader");
        Outline = Gpu.ShaderFrom(OutlineVertex, OutlineFragment, "shader");
        CharacterSkinned = Gpu.ShaderFrom(SkinnedVertex, Shadowed(CharacterFragment), "shader");
        DepthSkinned = Gpu.ShaderFrom(SkinnedVertex, DepthFragment, "shader");
        OutlineSkinned = Gpu.ShaderFrom(SkinnedOutlineVertex, SkinnedOutlineFragment, "shader");
        Water = Gpu.ShaderFrom(CommonVertex, Shadowed(WaterFragment), "shader");
        SoftWater = Gpu.ShaderFrom(CommonVertex, Shadowed(SoftWaterFragment), "shader");
        Sprite = Gpu.ShaderFrom(CommonVertex, SpriteFragment, "shader");
        Light = Gpu.ShaderFrom(CommonVertex, LightFragment, "shader");
        Post = Gpu.ShaderFrom(PostVertex, PostFragment, "shader");
        Void = Gpu.ShaderFrom(PostVertex, VoidFragment, "shader");
        Hole = Gpu.ShaderFrom(PostVertex, HoleFragment, "shader");
        Down = Gpu.ShaderFrom(PostVertex, DownFragment, "shader");
        Smooth = Gpu.ShaderFrom(PostVertex, SmoothFragment, "shader");
        DepthCopy = Gpu.ShaderFrom(PostVertex, DepthCopyFragment, "shader");
        Blur = Gpu.ShaderFrom(PostVertex, BlurFragment, "shader");
        Ssao = Gpu.ShaderFrom(PostVertex, SsaoFragment, "shader");

        foreach (var shader in new[] { World, Character, CharacterSkinned, Water, SoftWater })
        {
            Set(shader, "shadowMap", ShadowMapSlot);
        }
        foreach (var shader in CharacterPrograms)
        {
            SetV(shader, "materialLight", SurfaceMaterials.LightTable);
            SetV(shader, "materialShade", SurfaceMaterials.ShadeTable);
        }
        Set(OutlineSkinned, "inkColor", new Vector3(34 / 255f, 26 / 255f, 40 / 255f));
        Set(OutlineSkinned, "inkAmount", ArtLook.OutlineInkAmount);
        SetCharacterStyle(shadowStrength: 1f, rimStrength: 0.45f);
        SetFlash(default, 0f);
        SetGlow(0f, 0f, Vector3.Zero);
        SetShadowQuality(4, 1.8f);
        SetFog(Vector3.One, 0f, 1000f, 2000f);
        Loaded = true;
    }

    public void Unload()
    {
        if (!Loaded) return;
        foreach (var shader in new[] { World, Depth, Prepass, Character, Outline, CharacterSkinned, DepthSkinned, OutlineSkinned, Water, SoftWater, Sprite, Light, Void, Hole, Post, Down, Smooth, DepthCopy, Blur, Ssao })
        {
            Gpu.Unload(shader);
        }
        Loaded = false;
    }

    /// <summary>Animation time (wind, water); set before the shadow pass so both passes sway together.</summary>
    public void SetTime(float time)
    {
        foreach (var shader in FieldPrograms)
        {
            Set(shader, "time", time);
            Set(shader, "cloudTime", time);
        }
    }

    /// <summary>
    /// How much harder than a breeze the wind blows (0 calm, 1 a blizzard). The programs are shared, so every
    /// renderer sets it each frame: the battle has none.
    /// </summary>
    /// <param name="field">1 where the wind's front crosses the land (the grid's field in the open: style guide, "Livelier land"); nought in every other picture.</param>
    public void SetWind(float extra, float field = 0f)
    {
        foreach (var shader in FieldPrograms)
        {
            Set(shader, "wind", extra);
            Set(shader, "fieldWind", field);
            // The sway stilled under the options' REDUCE MOTION (plan 12 · Q9), set with the wind by every renderer
            Set(shader, "still", Core.Accessibility.ReduceMotion ? 1f : 0f);
        }
    }

    /// <summary>How strongly characters receive scene shadows, and how bright their rim light is.</summary>
    /// <summary>Whether what is drawn next is a person, whose skin, cloth, hair and leather have a light of their own (style guide, "People's materials"): put back to false after.</summary>
    public void SetPeople(bool on)
    {
        foreach (var shader in CharacterPrograms) Set(shader, "people", on ? 1f : 0f);
    }

    public void SetCharacterStyle(float shadowStrength, float rimStrength)
    {
        foreach (var shader in CharacterPrograms)
        {
            Set(shader, "shadowStrength", shadowStrength);
            Set(shader, "rimStrength", rimStrength);
        }
    }

    /// <summary>Per-frame lighting values shared by the scene shaders, once the sun's shadow map is rendered.</summary>
    public void SetLighting(Matrix4x4 lightViewProjection, SceneLighting light, Vector3 viewPosition, float shadowTexel)
    {
        foreach (var shader in FieldPrograms)
        {
            SetMatrix(shader, "lightVP", lightViewProjection);
            Set(shader, "sunDir", light.SunDirection);
            Set(shader, "sunColor", light.SunColor);
            Set(shader, "skyAmbient", light.SkyAmbient);
            Set(shader, "groundAmbient", light.GroundAmbient);
            Set(shader, "viewPos", viewPosition);
            Set(shader, "shadowTexel", shadowTexel);
        }
    }

    /// <summary>
    /// The light the field's people, Pokémon and things stand in, where it isn't the scenery's own (style guide,
    /// "Climates"): set after <see cref="SetLighting"/>, which every frame gives them the scenery's again.
    /// </summary>
    public void SetPeopleLight(SceneLighting light)
    {
        Set(Sprite, "sunColor", light.SunColor);
        Set(Sprite, "skyAmbient", light.SkyAmbient);
        Set(Sprite, "groundAmbient", light.GroundAmbient);
    }

    /// <summary>Distance fog: colour, strength at the far distance, and where it starts and ends (world units from the camera).</summary>
    public void SetFog(Vector3 color, float amount, float near, float far)
    {
        foreach (var shader in LitPrograms)
        {
            Set(shader, "fogColor", color);
            Set(shader, "fogAmount", amount);
            Set(shader, "fogNear", near);
            Set(shader, "fogFar", far);
        }
    }

    /// <summary>
    /// A move's light over a battle's stage (plan 25 · Y16, <see cref="StageLight"/>): what is drawn after this is
    /// drawn toward its grey and washed toward the light's colour. The battle sets it for the stage and puts it back
    /// to <see cref="StageLight.None"/> before the Pokémon; nothing else sets it, so it is nought in the field.
    /// </summary>
    public void SetStageWash(StageLight light)
    {
        var wash = new Vector4(light.Color, Math.Clamp(light.Amount, 0f, 1f));
        float grey = Math.Clamp(light.Grey, 0f, 1f);
        foreach (var shader in LitPrograms)
        {
            Set(shader, "stageWash", wash);
            Set(shader, "stageGrey", grey);
        }
    }

    private readonly Vector4[] walkerBuffer = new Vector4[8];

    /// <summary>
    /// Where the walkers' feet are, so grass and flowers lean away from them (the last eight are used, and the
    /// player comes last). Pass none outside the field.
    /// </summary>
    public void SetWalkers(IReadOnlyList<Vector3> feet)
    {
        int count = Math.Min(walkerBuffer.Length, feet.Count);
        for (int i = 0; i < count; i++) walkerBuffer[i] = new Vector4(feet[feet.Count - count + i], 1f);
        foreach (var shader in FieldPrograms)
        {
            int location = Location(shader, "walkers");
            if (location >= 0 && count > 0) Raylib.SetShaderValueV(shader, location, walkerBuffer, ShaderUniformDataType.Vec4, count);
            Set(shader, "walkerCount", count);
        }
    }

    /// <summary>
    /// How far upright things are straightened on screen (0 = true perspective, 1 = no lean at all) under a
    /// camera pitched by <paramref name="pitchDeg"/>. Only the field outdoors uses it; the shadow pass never does.
    /// </summary>
    /// <param name="ground">
    /// The drawn height the straightening is anchored at (style guide, "Relief", "The picture is straightened about the
    /// ground the camera follows"): a vertex is drawn above the point at this height beneath it, so the ground the
    /// player stands on keeps its true width on the picture however high it lies. Nought on the lowlands, where it
    /// changes nothing to the bit. Anchored at nought everywhere, as it was until 2026-12-05, a hillside nine tiles up
    /// was drawn a sixth narrower than it is deep, and the League's terraces more than a quarter.
    /// </param>
    public void SetUpright(float amount, float pitchDeg, float ground = 0f)
    {
        float sin = MathF.Sin(pitchDeg * MathF.PI / 180f);
        uprightGround = ground;
        foreach (var shader in new[] { World, Prepass, Character, Water, SoftWater, Sprite, Light })
        {
            Set(shader, "upright", amount);
            Set(shader, "pitchSin", sin);
            Set(shader, "uprightBase", CardBase(ground, sin));
        }
    }

    // The height the field's straightening is anchored at this frame (SetUpright): what the mirror pass, the water's
    // reading of the mirror and the live rigs straighten about too, so every program agrees
    private float uprightGround;

    /// <summary>
    /// Straightens only the people's and the Pokémon's cards (plan 20 · J15, part s; style guide, "Rooms"): a room keeps
    /// its perspective for its walls, but a card near the picture's edge leaned with it, and a card seen side on (a
    /// sailor facing west at the end of the S.S. Aqua's hold) read as someone falling over. <see cref="SetUpright"/> puts
    /// every program back.
    /// </summary>
    public void SetUprightCards(float amount, float pitchDeg)
    {
        cardPitchSin = MathF.Sin(pitchDeg * MathF.PI / 180f);
        cardFloor = 0f;
        foreach (var shader in new[] { Character, Sprite })
        {
            Set(shader, "upright", amount);
            Set(shader, "pitchSin", cardPitchSin);
            Set(shader, "uprightBase", 0f);
        }
    }

    // The pitch the room's cards were last straightened under, and the floor the next card stands on
    private float cardPitchSin, cardFloor;

    /// <summary>
    /// The drawn height of the floor the next card of a room stands on (style guide, "Rooms"): between two calls of
    /// <see cref="SetUprightCards"/> a card is straightened about its own floor, not about the room's lowest. A room
    /// isn't straightened, so a card on a deck ten tiles up (the Canalave Gym's) that was straightened about the floor
    /// far under it was drawn well to the side of the tile it stood on. On a floor at nought it changes nothing.
    /// </summary>
    public void SetCardFloor(float floor)
    {
        if (floor == cardFloor) return;
        cardFloor = floor;
        float b = CardBase(floor, cardPitchSin);
        Set(Character, "uprightBase", b);
        Set(Sprite, "uprightBase", b);
    }

    /// <summary>
    /// The <c>uprightBase</c> that straightens a card about a floor drawn at <paramref name="floor"/>: the vertex shader
    /// divides x by <c>w + (y · pitchSin + uprightBase) · upright</c>, which is the vertex's own depth at the floor's
    /// height with this base, so the feet stay where the room draws their tile. Nought, exactly, on a floor at nought.
    /// </summary>
    internal static float CardBase(float floor, float pitchSin) => floor == 0f ? 0f : -floor * pitchSin;

    /// <summary>
    /// The <c>w</c> the vertex programs' straightening gives a vertex of clip depth <paramref name="w"/> standing
    /// <paramref name="lift"/> (<c>y · pitchSin + uprightBase</c>) over the ground the picture is straightened about: the
    /// depth of the ground beneath it, but only for a vertex in front of the camera whose ground is in front too. Behind
    /// the camera a vertex is left as projected: made positive there, its y and depth turned over, and a triangle from it
    /// across the camera's plane covered the whole picture. Since the straightening was anchored at the ground the camera
    /// follows (2026-12-05), any ground above that is lifted, so the chunk south of the camera, which is drawn whenever
    /// the view nears it, did it on Melemele's beach below the lab a few seconds after arriving (found 2026-12-16). The
    /// programs (the scenery's and <c>SkinnedUpright</c>) are this rule written in GLSL: change them together.
    /// </summary>
    internal static float FootDepth(float w, float lift, float upright)
    {
        if (upright <= 0f) return w;
        float foot = w + lift * upright;
        return w > 0f && foot > 0f ? foot : w;
    }

    // What the mirror pass draws with (plan 09 · L10): the scenery, the sprites and the cards, and their depth
    private Shader[] MirroredPrograms => new[] { World, Prepass, Character, Sprite };

    /// <summary>
    /// Sets the programs up for the mirror pass (plan 09 · L10): straightening as the field's camera straightens the
    /// reflection of each vertex (<see cref="Reflections.Straightening"/>), and nothing drawn under the water's plane.
    /// <see cref="EndMirrorPass"/> undoes both; <see cref="SetUpright"/> undoes the first.
    /// </summary>
    public void BeginMirrorPass(float amount, float pitchDeg, float plane)
    {
        var (sin, b) = Reflections.Straightening(pitchDeg, plane, uprightGround);
        foreach (var shader in MirroredPrograms)
        {
            Set(shader, "upright", amount);
            Set(shader, "pitchSin", sin);
            Set(shader, "uprightBase", b);
            Set(shader, "mirrorClip", new Vector2(1f, plane - Reflections.Clearance));
        }
    }

    /// <summary>
    /// The deck over the next person drawn with the sprite program (<see cref="Relief.DeckOver"/>; style guide,
    /// "Relief"), or null for none: nothing of them is drawn above it over its tiles.
    /// </summary>
    public void SetDeckOver(DeckCut? deck)
    {
        var (over, span) = DeckUniforms(deck);
        // The cards' own program, and the shadow pass's: what the boards hide casts no shadow on them
        foreach (var shader in new[] { Sprite, Depth })
        {
            Set(shader, "deckOver", over);
            Set(shader, "deckSpan", span);
        }
    }

    /// <summary>
    /// The line a deck's cut goes by in the passes that follow (style guide, "Relief"): how far east and south a point a
    /// tile over a deck's boards is carried on its way down to them, and how much of a card's height is the figure's own
    /// along that line. <see cref="DeckSight"/> for the scene's pass, <see cref="DeckSun"/> for the shadow pass, nothing
    /// for the mirror, where only what stands over the deck's own tiles is hidden.
    /// </summary>
    public void SetDeckLine(Vector3 line)
    {
        foreach (var shader in new[] { Sprite, Depth, CharacterSkinned, OutlineSkinned }) Set(shader, "deckLine", new Vector4(line, 0f));
    }

    /// <summary>
    /// The scene's line under a camera pitched by <paramref name="pitchDeg"/> that looks north: a point is seen where
    /// the point 1 / tan(pitch) further north and a tile lower is, and a card turned to the camera would stand cos²
    /// of the pitch as tall as the field's upright, stretched one does.
    /// </summary>
    public static Vector3 DeckSight(float pitchDeg)
    {
        float pitch = pitchDeg * MathF.PI / 180f, cos = MathF.Cos(pitch);
        return new Vector3(0f, 1f / MathF.Tan(pitch), cos * cos);
    }

    /// <summary>
    /// The shadow pass's line: a shadow falls away from the sun, as far as the sun is low, and a figure is the cosine of
    /// the camera's pitch as tall as its stretched card (<see cref="MapScene.VerticalScaleOf"/>).
    /// </summary>
    public static Vector3 DeckSun(Vector3 sunDirection, float pitchDeg)
    {
        float low = MathF.Max(0.05f, sunDirection.Y);
        return new Vector3(sunDirection.X / low, sunDirection.Z / low, MathF.Cos(pitchDeg * MathF.PI / 180f));
    }

    private static (Vector4 Over, Vector4 Span) DeckUniforms(DeckCut? deck) => deck is { } d
        ? (new Vector4(d.X0, d.X1, d.Top, 1f), new Vector4(d.Z0, d.Z1, d.Feet, 0f))
        : (Vector4.Zero, Vector4.Zero);

    /// <summary>
    /// The deck over the next live rig of a grown region's field (plan 30, the gate's owed), on the skinned programs (the
    /// body's and the outline's), or null for none; <see cref="ClearSkinnedStraightening"/> puts it back to nought too.
    /// </summary>
    public void SetLiveDeckOver(DeckCut? deck)
    {
        var (over, span) = DeckUniforms(deck);
        foreach (var shader in new[] { CharacterSkinned, OutlineSkinned })
        {
            Set(shader, "deckOver", over);
            Set(shader, "deckSpan", span);
        }
    }

    /// <summary>Ends the mirror pass: nothing is cut off any more. Call <see cref="SetUpright"/> for the scene after it.</summary>
    public void EndMirrorPass()
    {
        foreach (var shader in MirroredPrograms) Set(shader, "mirrorClip", Vector2.Zero);
    }

    /// <summary>
    /// Straightens the skinned programs (the body's and the outline's) as the scenery's are straightened, for the live rigs
    /// of a grown region's field alone (plan 30 · FM3; style guide, "Live rigs in the field"): by <paramref name="amount"/>
    /// under a camera pitched by <paramref name="pitchDeg"/>, or in the mirror pass about the water's
    /// <paramref name="mirrorPlane"/> and cut off under it. <see cref="ClearSkinnedStraightening"/> puts both back to
    /// nought straight after, so no battle, title or studio ever draws a rig straightened.
    /// </summary>
    public void SetSkinnedStraightening(float amount, float pitchDeg, float? mirrorPlane)
    {
        float pitchSin = MathF.Sin(pitchDeg * MathF.PI / 180f);
        var (sin, b) = mirrorPlane is { } plane ? Reflections.Straightening(pitchDeg, plane, uprightGround) : (pitchSin, CardBase(uprightGround, pitchSin));
        foreach (var shader in new[] { CharacterSkinned, OutlineSkinned })
        {
            Set(shader, "upright", amount);
            Set(shader, "pitchSin", sin);
            Set(shader, "uprightBase", b);
            Set(shader, "mirrorClip", mirrorPlane is { } p ? new Vector2(1f, p - Reflections.Clearance) : Vector2.Zero);
        }
    }

    /// <summary>The skinned programs as every other drawer of a rig finds them: nothing straightened, nothing cut off.</summary>
    public void ClearSkinnedStraightening()
    {
        foreach (var shader in new[] { CharacterSkinned, OutlineSkinned })
        {
            Set(shader, "upright", 0f);
            Set(shader, "pitchSin", 0f);
            Set(shader, "uprightBase", 0f);
            Set(shader, "mirrorClip", Vector2.Zero);
            Set(shader, "deckOver", Vector4.Zero);
            Set(shader, "deckSpan", Vector4.Zero);
        }
    }

    /// <summary>
    /// What the field's water reads of the mirror (plan 09 · L10): whether it mirrors at all, the mirrored camera's
    /// view and projection, and the plane and pitch the mirror was drawn at. The target itself is the water
    /// materials' second map (<see cref="MapScene.MirrorWater"/>).
    /// </summary>
    public void SetWaterMirror(bool on, Matrix4x4 mirrorViewProjection, float plane, float pitchDeg)
    {
        var (sin, b) = Reflections.Straightening(pitchDeg, plane, uprightGround);
        Set(Water, "mirror", new Vector4(on ? 1f : 0f, plane, sin, b));
        if (on) SetMatrix(Water, "mirrorVP", mirrorViewProjection);
    }

    /// <summary>Clears the scene-only effects (fog, cloud shade, flash, grass parting, straightening) before a model is rendered on its own.</summary>
    public void SetStudio()
    {
        SetUpright(0f, 0f);
        SetFog(Vector3.One, 0f, 1000f, 2000f);
        SetCloudShade(0f);
        SetFlash(default, 0f);
        SetWalkers(Array.Empty<Vector3>());
    }

    /// <summary>How much drifting cloud shade dims the sunlight (0 for none).</summary>
    public void SetCloudShade(float amount)
    {
        foreach (var shader in new[] { World, Character, CharacterSkinned, Sprite, Water }) Set(shader, "cloudShade", amount);
    }

    /// <summary>
    /// Shadow filtering: the taps of the quality preset (1, 4 or 9 of the card's own filtered comparisons).
    /// Without the card's comparison, the same presets take 5 or 9 taps of a rotated disc
    /// <paramref name="softness"/> texels of the shadow map in radius.
    /// </summary>
    public void SetShadowQuality(int taps, float softness)
    {
        int count = HardwareShadows ? Math.Clamp(taps, 1, 9) : taps < 4 ? 5 : 9;
        foreach (var shader in new[] { World, Character, CharacterSkinned, Water, SoftWater })
        {
            Set(shader, "shadowTaps", count);
            Set(shader, "shadowSoftness", softness);
        }
    }

    /// <summary>
    /// How strongly glass marked in the art is lit from inside: lights that burn all night, the windows of homes,
    /// and the colour they turn (lamplight outdoors; in rooms, the sky seen through the window). Each renderer
    /// sets it every frame; battles pass zero.
    /// </summary>
    public void SetGlow(float publicAmount, float homeAmount, Vector3 color)
    {
        Set(World, "glowPublic", publicAmount);
        Set(World, "glowHome", homeAmount);
        Set(World, "glowColor", color);
    }

    /// <param name="ripple">A scene's ripple (<see cref="SceneFx.Ripple"/>): the rows of the picture pushed sideways by whole texels of the field, nought when none plays.</param>
    /// <param name="part">The share of the scene target the scene fills (plan 16 · T23): the whole of it unless dynamic resolution has stepped down.</param>
    public void SetPost(Vector2 texel, PostSettings post, DepthRange depth, bool fxaa, float outlineWidth, SceneRipple ripple = default, Vector2 part = default, float enlarge = 0f)
    {
        Set(Post, "enlarge", enlarge);
        Set(Post, "part", part == default ? Vector2.One : part);
        Set(Post, "ripple", new Vector4(ripple.Reach, ripple.Phase, 1f / SceneFx.RippleColumns, SceneFx.RippleRows));
        Set(Post, "texel", texel);
        Set(Post, "blurStrength", post.TiltShift);
        Set(Post, "dof", post.Dof);
        Set(Post, "focusBand", post.FocusBand);
        Set(Post, "bloomStrength", post.BloomStrength);
        Set(Post, "aoStrength", post.AoStrength);
        Set(Post, "outlineStrength", post.OutlineStrength);
        Set(Post, "outlineWidth", outlineWidth);
        Set(Post, "nearPlane", depth.Near);
        Set(Post, "farPlane", depth.Far);
        Set(Post, "fxaa", fxaa ? 1f : 0f);
        Set(Post, "saturation", post.Saturation);
        Set(Post, "contrast", post.Contrast);
        Set(Post, "shadowTint", post.ShadowTint);
        Set(Post, "highlightTint", post.HighlightTint);
        Set(Post, "vignette", post.Vignette);
    }

    /// <summary>Binds the half-resolution buffers and the scene depth for the composite; call inside its shader mode.</summary>
    public void BindPostTextures(Texture2D blur, Texture2D bloom, Texture2D ao, Texture2D depth)
    {
        Raylib.SetShaderValueTexture(Post, Location(Post, "blurTex"), blur);
        Raylib.SetShaderValueTexture(Post, Location(Post, "bloomTex"), bloom);
        Raylib.SetShaderValueTexture(Post, Location(Post, "aoTex"), ao);
        Raylib.SetShaderValueTexture(Post, Location(Post, "depthTex"), depth);
    }

    /// <summary>What the void's program is told: the picture's size in texels, where the heart of its whirl is, how far the camera has come, the time, and how near the lair it is.</summary>
    /// <param name="turn">How far the world is turned (<see cref="GravityView.Roll"/>): the void turns with it.</param>
    public void SetVoid(Vector2 size, Vector2 heart, Vector2 way, float time, float lair, float turn = 0f, Vector3? hue = null)
    {
        Set(Void, "hue", hue ?? Vector3.One);
        Set(Void, "turn", turn);
        Set(Void, "size", size);
        Set(Void, "heart", heart);
        Set(Void, "way", way);
        Set(Void, "time", time);
        Set(Void, "lair", lair);
    }

    /// <summary>From which height on the scenery comes apart toward the camera (the Distortion World turned on its side), or null for none of it.</summary>
    public void SetOverhead(float? from)
    {
        var overhead = from is { } y ? new Vector2(1f, y) : Vector2.Zero;
        foreach (var shader in new[] { World, Prepass, Water, Sprite }) Set(shader, "overhead", overhead);
    }

    public void SetSmooth(Vector2 texel) => Set(Smooth, "texel", texel);

    public void SetDown(Vector2 texel) => Set(Down, "texel", texel);

    /// <param name="threshold">Only what is brighter than this is blurred; 1 blurs everything.</param>
    public void SetBlur(Vector2 direction, float threshold)
    {
        Set(Blur, "direction", direction);
        Set(Blur, "threshold", threshold);
    }

    public void SetSsao(Vector2 depthTexel, DepthRange depth, float radius)
    {
        Set(Ssao, "depthTexel", depthTexel);
        Set(Ssao, "nearPlane", depth.Near);
        Set(Ssao, "farPlane", depth.Far);
        float tanHalf = MathF.Tan(depth.FovYDeg * MathF.PI / 360f);
        Set(Ssao, "tanHalf", new Vector2(tanHalf * depth.Aspect, tanHalf));
        Set(Ssao, "radius", radius);
    }

    /// <summary>How strongly scenery takes a cel-shaded light band (see <see cref="ArtLook.BattleRamp"/>).</summary>
    public void SetWorldRamp(float ramp) => Set(World, "worldRamp", ramp);

    /// <summary>Blends characters toward a flat colour (hit flashes, the dark silhouette of a wild Pokémon).</summary>
    public void SetFlash(Color color, float amount)
    {
        foreach (var shader in CharacterPrograms)
            Set(shader, "flash", new Vector4(color.R / 255f, color.G / 255f, color.B / 255f, amount));
    }

    /// <summary>Outline width of skinned models, in model units before the model's own scale.</summary>
    public void SetOutlineWidth(float width) => Set(OutlineSkinned, "outlineWidth", width);

    // Where each uniform of each program is. Asking the driver is a round trip that waits for it, and the
    // renderers set some two hundred uniforms a frame, so each is asked for once.
    private static readonly Dictionary<(uint Program, string Name), int> Locations = new();

    internal static int Location(Shader shader, string name)
    {
        if (!Locations.TryGetValue((shader.Id, name), out int location))
        {
#pragma warning disable RS0030 // the one place that asks the driver where a uniform is (CLAUDE.md: locations are kept)
            location = Raylib.GetShaderLocation(shader, name);
#pragma warning restore RS0030
            Locations[(shader.Id, name)] = location;
        }
        return location;
    }

    private static void Set(Shader shader, string name, float value)
    {
        int loc = Location(shader, name);
        if (loc >= 0) Raylib.SetShaderValue(shader, loc, value, ShaderUniformDataType.Float);
    }

    private static void Set(Shader shader, string name, int value)
    {
        int loc = Location(shader, name);
        if (loc >= 0) Raylib.SetShaderValue(shader, loc, value, ShaderUniformDataType.Int);
    }

    private static void Set(Shader shader, string name, Vector2 value)
    {
        int loc = Location(shader, name);
        if (loc >= 0) Raylib.SetShaderValue(shader, loc, value, ShaderUniformDataType.Vec2);
    }

    private static void Set(Shader shader, string name, Vector3 value)
    {
        int loc = Location(shader, name);
        if (loc >= 0) Raylib.SetShaderValue(shader, loc, value, ShaderUniformDataType.Vec3);
    }

    private static void Set(Shader shader, string name, Vector4 value)
    {
        int loc = Location(shader, name);
        if (loc >= 0) Raylib.SetShaderValue(shader, loc, value, ShaderUniformDataType.Vec4);
    }

    private static void SetV(Shader shader, string name, Vector4[] values)
    {
        int loc = Location(shader, name);
        if (loc >= 0) Raylib.SetShaderValueV(shader, loc, values, ShaderUniformDataType.Vec4, values.Length);
    }

    private static void SetMatrix(Shader shader, string name, Matrix4x4 value)
    {
        int loc = Location(shader, name);
        if (loc >= 0) Raylib.SetShaderValueMatrix(shader, loc, value);
    }
}

/// <summary>The camera's clip planes and field of view, for passes that read the depth buffer.</summary>
internal readonly record struct DepthRange(float Near, float Far, float FovYDeg, float Aspect);
