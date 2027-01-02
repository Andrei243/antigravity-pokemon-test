using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>The colours of the sea of clouds at a moment: where the sun falls on it, its body, its shade, what shows deep down between, the haze the distance goes into, and how much of the stars is in the gaps.</summary>
internal readonly record struct CloudColours(Vector3 Lit, Vector3 Mid, Vector3 Shade, Vector3 Deep, Vector3 Haze, float Stars)
{
    public static CloudColours Lerp(CloudColours a, CloudColours b, float t) => new(Vector3.Lerp(a.Lit, b.Lit, t), Vector3.Lerp(a.Mid, b.Mid, t), Vector3.Lerp(a.Shade, b.Shade, t),
        Vector3.Lerp(a.Deep, b.Deep, t), Vector3.Lerp(a.Haze, b.Haze, t), a.Stars + (b.Stars - a.Stars) * t);
}

/// <summary>
/// The sky about Mt. Coronet's summit (style guide, "Spear Pillar", "The sea of clouds"): its colours by the hour and by which of the
/// four summits it is, the light it throws on the temple, its clock, and the program that paints it. Everything but the program is
/// GPU-free and a pure function of the hour and the field's clock.
/// </summary>
internal static class SummitSky
{
    private static Vector3 V(int r, int g, int b) => new(r / 255f, g / 255f, b / 255f);

    private static readonly CloudColours Night = new(V(168, 188, 240), V(112, 134, 204), V(74, 92, 166), V(20, 24, 68), V(78, 96, 170), 1f);
    private static readonly CloudColours Dawn = new(V(255, 226, 196), V(248, 180, 172), V(178, 126, 182), V(74, 70, 146), V(250, 196, 176), 0.25f);
    private static readonly CloudColours Day = new(V(226, 234, 247), V(200, 215, 240), V(160, 184, 226), V(78, 122, 190), V(186, 207, 238), 0f);
    private static readonly CloudColours Evening = new(V(255, 206, 134), V(246, 142, 104), V(166, 84, 130), V(58, 40, 104), V(255, 170, 116), 0.1f);
    private static readonly CloudColours Torn = new(V(172, 128, 210), V(112, 76, 158), V(68, 44, 108), V(20, 10, 40), V(98, 62, 138), 0.7f);
    private static readonly CloudColours Time = new(V(206, 240, 255), V(112, 170, 226), V(54, 92, 168), V(10, 22, 62), V(92, 148, 214), 0.9f);
    private static readonly CloudColours Space = new(V(255, 222, 246), V(228, 142, 204), V(138, 74, 158), V(38, 14, 64), V(214, 130, 198), 0.9f);

    private static readonly (float Hour, CloudColours Is)[] Hours =
    {
        (0f, Night), (4f, Night), (5.6f, Dawn), (7.2f, Dawn), (9f, Day), (16f, Day), (17.8f, Evening), (19.2f, Evening), (20.6f, Night), (24f, Night)
    };

    /// <summary>The colours of the sea of clouds. Giratina's tear, and the time and the space the orbs let in, have colours of their own that the hour only shades.</summary>
    public static CloudColours ColoursAt(float hour, SummitLook look)
    {
        hour = (hour % 24f + 24f) % 24f;
        var now = Night;
        for (int i = 0; i + 1 < Hours.Length; i++)
            if (hour >= Hours[i].Hour && hour <= Hours[i + 1].Hour)
            {
                float t = (hour - Hours[i].Hour) / (Hours[i + 1].Hour - Hours[i].Hour);
                now = CloudColours.Lerp(Hours[i].Is, Hours[i + 1].Is, t * t * (3f - 2f * t));
                break;
            }
        return look switch
        {
            SummitLook.Origin => OriginSky.Clouds,
            SummitLook.Torn => CloudColours.Lerp(now, Torn, 0.9f),
            SummitLook.Time => CloudColours.Lerp(now, Time, 0.82f),
            SummitLook.Space => CloudColours.Lerp(now, Space, 0.82f),
            _ => now
        };
    }

    /// <summary>
    /// The light on the temple, over the hour's: the thin air of a summit, clear to the far end, its shadows blue with the sky under
    /// it as well as over it; a dim violet where the sky is torn; time's blue and space's rose.
    /// </summary>
    /// <param name="share">How much of the look's own colour is laid on.</param>
    public static LightRig Lit(LightRig rig, SummitLook look, float share = 1f)
    {
        var light = rig.Light;
        var thin = rig with
        {
            Light = light with { SkyAmbient = light.SkyAmbient * new Vector3(0.98f, 1f, 1.03f), GroundAmbient = light.GroundAmbient * 1.15f + new Vector3(0.02f, 0.025f, 0.04f) },
            FogAmount = 0f, CloudShade = rig.CloudShade * 0.6f,
            Post = rig.Post with { BloomThreshold = MathF.Max(rig.Post.BloomThreshold, 0.9f), Vignette = rig.Post.Vignette + 0.06f, Dof = rig.Post.Dof * 0.35f, TiltShift = rig.Post.TiltShift * 0.5f, FocusBand = MathF.Min(0.9f, rig.Post.FocusBand * 1.5f) }
        };
        var (sun, sky, shadow, high, saturation, glow) = look switch
        {
            // (the day's own shadows are blue already: what is laid over them here is mostly less of the other colours)
            SummitLook.Torn => (new Vector3(0.66f, 0.54f, 0.66f), new Vector3(0.8f, 0.68f, 0.8f), new Vector3(1f, 0.88f, 1.06f), new Vector3(1.03f, 0.96f, 1.03f), 0.72f, new Vector3(0.8f, 0.42f, 1f)),
            SummitLook.Time => (new Vector3(0.74f, 0.86f, 0.94f), new Vector3(0.8f, 0.94f, 1.02f), new Vector3(0.9f, 0.98f, 1.08f), new Vector3(0.96f, 1.02f, 1.05f), 0.86f, new Vector3(0.44f, 0.8f, 1f)),
            SummitLook.Space => (new Vector3(0.94f, 0.8f, 0.86f), new Vector3(0.96f, 0.84f, 0.94f), new Vector3(1.02f, 0.9f, 1.06f), new Vector3(1.04f, 0.98f, 1.03f), 0.86f, new Vector3(1f, 0.56f, 0.88f)),
            SummitLook.Origin => (new Vector3(1.04f, 1.07f, 1.12f), new Vector3(1.0f, 1.0f, 1.08f), new Vector3(1.0f, 0.98f, 1.06f), new Vector3(1.01f, 1f, 1f), 0.96f, new Vector3(1f, 0.9f, 0.66f)),
            _ => (Vector3.One, Vector3.One, Vector3.One, Vector3.One, 1f, rig.GlowColor)
        };
        if (look == SummitLook.Whole || Summit.IsAbroad(look)) return thin;
        (sun, sky, shadow, high) = (Vector3.Lerp(Vector3.One, sun, share), Vector3.Lerp(Vector3.One, sky, share), Vector3.Lerp(Vector3.One, shadow, share), Vector3.Lerp(Vector3.One, high, share));
        saturation = 1f + (saturation - 1f) * share;
        return thin with
        {
            Light = thin.Light with { SunColor = thin.Light.SunColor * sun, SkyAmbient = thin.Light.SkyAmbient * sky },
            GlowColor = glow,
            Post = thin.Post with { ShadowTint = thin.Post.ShadowTint * shadow, HighlightTint = thin.Post.HighlightTint * high, Saturation = thin.Post.Saturation * saturation }
        };
    }

    /// <summary>
    /// The sky over the whole temple as Cyrus calls what made it (the story's scene): what time has come through lays over the hour's
    /// colours, space, and the shadow that comes for both, each from nothing to one.
    /// </summary>
    public static CloudColours Stormed(CloudColours now, float hour, Vector3 storm)
    {
        now = CloudColours.Lerp(now, ColoursAt(hour, SummitLook.Time), 0.72f * storm.X);
        now = CloudColours.Lerp(now, ColoursAt(hour, SummitLook.Space), 0.52f * storm.Y);
        return CloudColours.Lerp(now, ColoursAt(hour, SummitLook.Torn), 0.94f * storm.Z);
    }

    /// <summary>The light on the temple under that sky.</summary>
    public static LightRig Stormed(LightRig rig, SummitLook look, Vector3 storm)
    {
        var lit = Lit(rig, look);
        if (storm.X > 0f) lit = LightRig.Lerp(lit, Lit(rig, SummitLook.Time), 0.8f * storm.X);
        if (storm.Y > 0f) lit = LightRig.Lerp(lit, Lit(rig, SummitLook.Space), 0.5f * storm.Y);
        return storm.Z > 0f ? LightRig.Lerp(lit, Lit(rig, SummitLook.Torn), storm.Z) : lit;
    }

    /// <summary>The light of a battle on the summit: the same over a battle's own, under a sky in the colours of its sea of clouds.</summary>
    public static LightRig OnStage(LightRig rig, float hour, SummitLook look)
    {
        if (Summit.IsAbroad(look)) return HighSky.OnStage(rig, look);
        // (half of a summit's colour: a Pokémon is still told by its own)
        var lit = Lit(rig, look, 0.5f) with { FogAmount = rig.FogAmount * 0.6f, LampGlow = MathF.Max(rig.LampGlow, 0.45f) };
        if (look == SummitLook.Whole) return lit;
        static Color C(Vector3 v) => new((byte)(Math.Clamp(v.X, 0f, 1f) * 255f), (byte)(Math.Clamp(v.Y, 0f, 1f) * 255f), (byte)(Math.Clamp(v.Z, 0f, 1f) * 255f), (byte)255);
        // (the Hall of Origin stands in no hour: its sky is the deep before the first)
        if (look == SummitLook.Origin)
        {
            var before = new SkyColors(new Color(14, 12, 42, 255), new Color(58, 38, 108, 255), new Color(232, 168, 168, 255), new Color(120, 78, 150, 255), 1f);
            return lit with { Sky = before, Background = before.Horizon, FogColor = new Vector3(0.62f, 0.44f, 0.62f), LampGlow = MathF.Max(rig.LampGlow, 0.85f) };
        }
        var c = ColoursAt(hour, look);
        var sky = new SkyColors(C(Vector3.Lerp(c.Deep, c.Shade, 0.15f)), C(Vector3.Lerp(c.Shade, c.Deep, 0.25f)), C(c.Haze), C(c.Mid), c.Stars);
        return lit with { Sky = sky, Background = sky.Horizon, FogColor = c.Haze, LampGlow = MathF.Max(rig.LampGlow, 0.7f) };
    }

    /// <summary>
    /// The clock of a summit's air, in seconds: on Dialga's it runs, stands still for two seconds and a half, and runs back for a
    /// while before it goes on; on every other it is the field's.
    /// </summary>
    public static double Clock(SummitLook look, double now)
    {
        if (look != SummitLook.Time) return now;
        const double round = 16.0, gains = 9.0;
        double turns = Math.Floor(now / round), s = now - turns * round;
        double at = s < 9.0 ? s : s < 11.5 ? 9.0 : s < 14.5 ? 9.0 - (s - 11.5) * 2.0 : 3.0 + (s - 14.5) * 4.0;
        return turns * gains + at;
    }

    /// <summary>How far north of whoever it follows the camera looks as they come up to the temple's head, in tiles: so that the whole of the gate is seen over them.</summary>
    public static float Ahead(float z, SummitLook look = SummitLook.Whole)
    {
        if (look == SummitLook.Origin) return OriginSky.Ahead(z);
        float t = Math.Clamp((21f - z) / 9f, 0f, 1f);
        return 3.4f * t * t * (3f - 2f * t);
    }

    /// <summary>
    /// How much further north the camera looks while Dialga or Palkia stands at the altar, in tiles: as far as it may with Cyrus
    /// still over the text box. Once Giratina has come it looks down again.
    /// </summary>
    public static float LooksUp(Vector3 storm)
    {
        float t = Math.Clamp(MathF.Max(storm.X, storm.Y) * (1f - storm.Z), 0f, 1f);
        return 0.8f * t * t * (3f - 2f * t);
    }

    /// <summary>How brightly the light in the carving burns at a place, at a moment: a glow that never goes out, and a wave of it that leaves the wheel's heart every nine seconds.</summary>
    public static float Pulse(float fromHeart, double now, SummitLook look)
    {
        float every = look == SummitLook.Torn ? 5.2f : 9f, pace = look == SummitLook.Torn ? 7f : 4.4f;
        float front = (float)(now % every) * pace, behind = front - fromHeart;
        float wave = behind is > -0.6f and < 6f ? (behind < 0f ? 1f + behind / 0.6f : MathF.Exp(-behind * 0.62f)) : 0f;
        float breath = 0.5f + 0.5f * MathF.Sin((float)(now % 3600.0) * 0.9f - fromHeart * 0.35f);
        return 0.26f + 0.16f * breath + 0.72f * wave;
    }

    /// <summary>The lightning within the torn sky: two strokes close together, every few seconds, never at the same place of the round.</summary>
    public static float Lightning(double now)
    {
        const double round = 5.5;
        int turn = (int)(Math.Floor(now / round) % 100000);
        double s = now - Math.Floor(now / round) * round, first = 0.6 + 3.2 * GroundBaker.Rand01(turn, 3, 5405);
        float Stroke(double at, float most) => s >= at && s < at + 0.5 ? most * MathF.Exp((float)(at - s) * 9f) : 0f;
        return MathF.Max(Stroke(first, 0.75f), Stroke(first + 0.16, 1f));
    }

    // ------------------------------------------------------------------ the program

    /// <summary>Noise for the clouds: in red soft drifts, in green round heaps laid over one another as cloud tops are, in blue single grains; it meets itself at its edges.</summary>
    public static PixelCanvas Noise()
    {
        const int size = 256;
        var c = new PixelCanvas(size, size);
        float At(float x, float y, int cell, int salt)
        {
            float u = x / cell, v = y / cell;
            int n = size / cell, ix = (int)MathF.Floor(u), iy = (int)MathF.Floor(v);
            float fx = u - ix, fy = v - iy;
            fx = fx * fx * (3f - 2f * fx);
            fy = fy * fy * (3f - 2f * fy);
            float R(int a, int b) => GroundBaker.Rand01(a % n, b % n, salt + cell);
            float p = R(ix, iy), q = R(ix + 1, iy), r = R(ix, iy + 1), s = R(ix + 1, iy + 1);
            return p + (q - p) * fx + (r - p + (p - q - r + s) * fx) * fy;
        }
        // The highest of the round tops about a point, each in a place of its own within its cell
        float Heap(float x, float y, int cell, int salt)
        {
            int n = size / cell, ix = (int)(x / cell), iy = (int)(y / cell);
            float best = 0f;
            for (int dy = -1; dy <= 1; dy++)
                for (int dx = -1; dx <= 1; dx++)
                {
                    int a = ((ix + dx) % n + n) % n, b = ((iy + dy) % n + n) % n;
                    float px = (ix + dx + 0.15f + 0.7f * GroundBaker.Rand01(a, b, salt)) * cell, py = (iy + dy + 0.15f + 0.7f * GroundBaker.Rand01(a, b, salt + 1)) * cell;
                    float r = cell * (0.62f + 0.36f * GroundBaker.Rand01(a, b, salt + 2)), d = ((x - px) * (x - px) + (y - py) * (y - py)) / (r * r);
                    if (d < 1f) best = MathF.Max(best, MathF.Sqrt(1f - d) * r / (cell * 0.98f));
                }
            return best;
        }
        for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                float soft = 0f, share = 0.5f;
                foreach (int cell in new[] { 64, 32, 16, 8 })
                {
                    soft += At(x, y, cell, 5401) * share;
                    share *= 0.5f;
                }
                float billow = (0.56f * Heap(x, y, 64, 5501) + 0.28f * Heap(x, y, 32, 5511) + 0.16f * Heap(x, y, 16, 5521)) * 0.9375f;
                c.SetRaw(x, y, new Color((byte)Math.Clamp(soft / 0.9375f * 255f, 0f, 255f), (byte)Math.Clamp(billow / 0.9375f * 255f, 0f, 255f), (byte)(GroundBaker.Rand01(x, y, 5403) * 255f), (byte)255));
            }
        return c;
    }

    public const string Vertex = @"#version 330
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

    /// <summary>
    /// A layer of the sea of clouds, painted a texel at a time: heaps of cloud lit from the upper left in five tones, with the deep,
    /// the stars and the lights of the night between them. The far layer covers everything; the near one only where it is thick.
    /// </summary>
    public const string Fragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
uniform sampler2D texture0;
uniform vec2 size;
uniform vec2 scroll;
uniform float time;
uniform float near;
uniform float look;
uniform vec3 lit;
uniform vec3 mid;
uniform vec3 shade;
uniform vec3 deep;
uniform vec3 haze;
uniform float stars;
uniform float flash;
uniform vec2 heart;
uniform float lift;
out vec4 finalColor;

float Bayer(vec2 p)
{
    ivec2 i = ivec2(mod(p, 4.0));
    int m[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
    return (float(m[i.y * 4 + i.x]) + 0.5) / 16.0;
}

float Heaps(vec2 p, float big, float t)
{
    // Round tops heaped on wide drifts: the drifts say where it is thick, the tops how it swells there
    vec2 q = p / (256.0 * big);
    float drift = texture(texture0, q * 0.31 + vec2(t * 0.0011, 0.37)).r;
    float wide = texture(texture0, q * 0.87 + vec2(t * 0.0030, 0.11)).g;
    float small = texture(texture0, q * 2.1 + vec2(t * 0.0052, 0.61)).g;
    return wide * 0.62 + small * 0.26 + (drift - 0.5) * 0.9;
}

void main()
{
    vec2 on = floor(fragTexCoord * size);
    // The further up the picture, the further off: smaller, and paler
    float off = 1.0 - on.y / size.y;
    vec2 p = on - size * 0.5;
    if (look > 0.5 && look < 1.5)
    {
        // The torn sky is wound about the tear (laid back as the eye sees it before it is turned, so its heaps are never drawn out)
        vec2 to = (on - heart) * vec2(1.0, 1.5);
        float r = length(to), turn = 1.5 / (1.0 + r / 150.0) + time * (near > 0.5 ? 0.05 : 0.03);
        p = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * to;
    }
    // Space bends what is seen through it
    if (look > 2.5) p += vec2(9.0 * sin(p.y * 0.021 + time * 0.5), 7.0 * sin(p.x * 0.017 - time * 0.4));
    p *= 1.0 + 0.5 * off;
    p = vec2(p.x, look > 0.5 && look < 1.5 ? p.y : p.y * 1.5) + scroll;
    float big = near > 0.5 ? 1.5 : 1.0;
    float h = Heaps(p, big, time);
    vec2 sun = vec2(-4.0, -7.0) * big;
    float toward = Heaps(p + sun, big, time);
    float over = (near > 0.5 ? 0.56 : 0.3) + lift;
    float thick = h - over;
    float grain = Bayer(on) - 0.5;
    vec3 colour;
    float alpha = 1.0;
    if (thick < grain * 0.014)
    {
        if (near > 0.5) discard;
        // Between the heaps: the deep, and by night the stars, as if the sky went on beneath
        float down = clamp(-thick * 7.0, 0.0, 1.0);
        float step1 = floor(down * 4.0 + grain * 0.9 + 0.5) / 4.0;
        colour = mix(mix(shade, deep, 0.45), deep, step1);
        vec3 seed = texelFetch(texture0, ivec2(mod(on + floor(scroll), 256.0)), 0).rgb;
        if (stars > 0.0 && seed.b > 0.985)
        {
            float twinkle = 0.55 + 0.45 * sin(time * 2.0 + seed.r * 80.0);
            colour += (seed.b > 0.996 ? vec3(0.95, 0.97, 1.0) : vec3(0.4, 0.46, 0.66)) * stars * twinkle * clamp(down * 1.6, 0.0, 1.0);
        }
    }
    else
    {
        float l = (h - toward) * 4.6 + 0.44 + thick * 0.5 + grain * 0.16;
        float tone = floor(clamp(l, 0.0, 0.999) * 5.0);
        colour = tone < 1.0 ? mix(shade, deep, 0.22) : tone < 2.0 ? shade : tone < 3.0 ? mix(shade, mid, 0.62) : tone < 4.0 ? mid : lit;
        // (a lip of light where a heap ends)
        if (thick < 0.018 && l > 0.45) colour = mix(colour, lit, 0.5);
        if (near < 0.5) colour = mix(colour, haze, 0.22 + 0.34 * off);
        else colour = mix(colour, haze, 0.18 * off);
    }
    // The night's own lights, thrown on the clouds and on what lies under them alike: two slow bands
    if (stars > 0.05 && near < 0.5)
    {
        float wave = 2.4 * texture(texture0, p / 1700.0 + vec2(time * 0.0012, 0.2)).r;
        float band = 0.5 + 0.5 * sin(p.x * 0.0056 + p.y * 0.0031 + wave * 2.0 + time * 0.045);
        float band2 = 0.5 + 0.5 * sin(p.x * 0.0043 - p.y * 0.0047 + 1.7 + wave + time * 0.034);
        vec3 green = look > 0.5 ? mid : vec3(0.16, 0.66, 0.58), rose = look > 0.5 ? lit : vec3(0.5, 0.24, 0.72);
        colour += (green * pow(band, 5.0) + rose * pow(band2, 6.0)) * 0.3 * stars * (0.4 + 0.6 * clamp(h, 0.0, 1.0));
    }
    colour += vec3(0.62, 0.42, 0.9) * flash * (0.35 + 0.65 * smoothstep(0.42, 0.7, h));
    finalColor = vec4(colour, alpha);
}";
}
