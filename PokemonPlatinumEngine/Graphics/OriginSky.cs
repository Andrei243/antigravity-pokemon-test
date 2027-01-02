using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The sky the Hall of Origin hangs in (style guide, "The Hall of Origin"): no hour's, but the one before there were hours. The dawn
/// clouds of the summit lie about the foot of its stair and fall away as it is climbed, and behind them turns a wheel of stars.
/// Everything but the program is GPU-free and a function of the place and the field's clock.
/// </summary>
internal static class OriginSky
{
    private static Vector3 V(int r, int g, int b) => new(r / 255f, g / 255f, b / 255f);

    /// <summary>The clouds about the stair's foot: lit from above by the hall itself.</summary>
    public static readonly CloudColours Clouds = new(V(255, 234, 206), V(236, 184, 196), V(146, 112, 184), V(34, 24, 78), V(190, 140, 190), 1f);

    /// <summary>How far up out of the clouds the camera looks, by the row it looks at: nought at the stair's foot, one on the round floor.</summary>
    public static float Risen(float z)
    {
        float t = Math.Clamp((50f - z) / 15f, 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    /// <summary>How far up the stair, or over the round floor, the camera looks past whoever it follows, in tiles.</summary>
    public static float Ahead(float z)
    {
        static float Ease(float t) { t = Math.Clamp(t, 0f, 1f); return t * t * (3f - 2f * t); }
        return 1f + 2.4f * Ease((51f - z) / 8f) - 1f * Ease((34.5f - z) / 4f);
    }

    /// <summary>How brightly the hall's gold burns at a place, at a moment: a slow breath, and a wave of light that leaves the egg every seven seconds and runs out over the floor and down the stair.</summary>
    public static float Pulse(float fromHeart, double now)
    {
        float front = (float)(now % 7.0) * 5.2f, behind = front - fromHeart;
        float wave = behind is > -0.8f and < 7f ? (behind < 0f ? 1f + behind / 0.8f : MathF.Exp(-behind * 0.5f)) : 0f;
        return 0.34f + 0.12f * MathF.Sin((float)(now % 3600.0) * 0.8f - fromHeart * 0.3f) + 0.66f * wave;
    }

    /// <summary>
    /// The wheel of stars, painted a texel at a time in stepped tones: two arms wound about a core of gold, rose further out and blue
    /// at their ends, lanes of dust between them, and three depths of stars that pass one another as the camera moves.
    /// </summary>
    public const string Fragment = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
uniform sampler2D texture0;
uniform vec2 size;
uniform vec2 scroll;
uniform vec2 heart;
uniform float time;
uniform float bright;
uniform float still;
out vec4 finalColor;

float Bayer(vec2 p)
{
    ivec2 i = ivec2(mod(p, 4.0));
    int m[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
    return (float(m[i.y * 4 + i.x]) + 0.5) / 16.0;
}

vec3 Seed(vec2 p) { return texelFetch(texture0, ivec2(mod(p, 256.0)), 0).rgb; }

void main()
{
    vec2 on = floor(fragTexCoord * size);
    float grain = Bayer(on) - 0.5;
    vec2 to = (on - heart) * vec2(1.0, 1.6);
    float r = length(to), a = atan(to.y, to.x), lr = log(r / 30.0 + 1.0);
    // The deep, in four tones, and veils of colour hung in it
    vec2 far = on + scroll * 0.2;
    float dust = texture(texture0, far / 780.0 + vec2(time * 0.0005, 0.0)).r, swell = texture(texture0, far / 420.0 + 0.3).g;
    float tone = floor((dust * 1.5 - 0.25 + grain * 0.2) * 4.0) / 4.0;
    vec3 colour = mix(vec3(0.045, 0.04, 0.15), vec3(0.16, 0.10, 0.33), clamp(tone, 0.0, 1.0));
    float veil = floor(clamp((dust * 0.8 + swell * 0.55 - 0.66) * 4.0 + grain * 0.35, 0.0, 1.0) * 4.0) / 4.0;
    colour = mix(colour, mix(vec3(0.42, 0.20, 0.50), vec3(0.16, 0.30, 0.60), texture(texture0, far / 610.0 + 0.7).r), veil * 0.55);
    // The wheel: how thick its stars are here
    float turn = time * 0.045;
    float arm = 0.5 + 0.5 * cos(2.0 * a - lr * 4.6 + turn * 2.0);
    float cloud = texture(texture0, vec2(a / 6.2831853 * 2.0 - lr * 1.45 + turn / 6.2831853 * 2.0, lr * 0.42)).g;
    float fine = texture(texture0, vec2(a / 6.2831853 * 4.0 - lr * 2.9 + turn / 6.2831853 * 4.0, lr * 1.1)).r;
    float thick = (pow(arm, 1.5) * 0.92 + 0.10) * (0.25 + 0.75 * cloud + 0.45 * (fine - 0.5)) * exp(-r / 560.0) * smoothstep(0.0, 60.0, r);
    float core = exp(-r / 26.0) * 0.95 + exp(-r / 80.0) * 0.4;
    float lit = clamp((thick * 1.5 + core) * bright, 0.0, 1.25);
    float stepped = floor(lit * 9.0 + grain * 0.95 + 0.5) / 9.0;
    vec3 hue = mix(vec3(1.0, 0.95, 0.78), vec3(1.0, 0.66, 0.56), smoothstep(20.0, 110.0, r));
    hue = mix(hue, vec3(0.72, 0.42, 0.86), smoothstep(110.0, 260.0, r));
    hue = mix(hue, vec3(0.34, 0.46, 0.96), smoothstep(240.0, 460.0, r));
    // (dust lies dark along the inside of each arm)
    float lane = smoothstep(0.25, 0.7, 0.5 + 0.5 * cos(2.0 * a - lr * 4.6 + turn * 2.0 + 1.5)) * smoothstep(0.62, 0.3, cloud) * exp(-r / 300.0) * smoothstep(30.0, 90.0, r);
    colour *= 1.0 - 0.5 * lane;
    colour = 1.0 - (1.0 - colour) * (1.0 - clamp(hue * stepped, 0.0, 1.0));
    // Long rays out of the core, turning the other way
    float ray = pow(max(0.0, cos(a * 6.0 - time * 0.03)), 14.0) + 0.6 * pow(max(0.0, cos(a * 5.0 + time * 0.05 + 0.8)), 20.0);
    colour += vec3(1.0, 0.86, 0.6) * floor(ray * exp(-r / 150.0) * bright * 6.0 + grain * 0.8 + 0.5) / 6.0 * 0.26;
    // Stars, three depths of them
    for (int i = 0; i < 3; i++)
    {
        vec2 s = on + floor(scroll * (0.12 + 0.16 * float(i))) + vec2(float(i) * 83.0, float(i) * 149.0);
        vec3 seed = Seed(s);
        float twinkle = 0.62 + 0.38 * sin(time * (1.4 + seed.r * 2.0) * still + seed.r * 90.0 + seed.g * 40.0);
        vec3 shine = mix(vec3(0.72, 0.80, 1.0), vec3(1.0, 0.88, 0.72), step(0.5, fract(seed.r * 17.0)));
        if (seed.b > 0.9935) colour += shine * (seed.b > 0.9965 ? 0.95 : 0.42) * twinkle;
        // (a few have four points)
        float beside = max(max(Seed(s + vec2(1.0, 0.0)).b, Seed(s - vec2(1.0, 0.0)).b), max(Seed(s + vec2(0.0, 1.0)).b, Seed(s - vec2(0.0, 1.0)).b));
        float beyond = max(max(Seed(s + vec2(2.0, 0.0)).b, Seed(s - vec2(2.0, 0.0)).b), max(Seed(s + vec2(0.0, 2.0)).b, Seed(s - vec2(0.0, 2.0)).b));
        if (beside > 0.9992) colour += vec3(0.8, 0.84, 1.0) * 0.62 * twinkle;
        else if (beyond > 0.9992) colour += vec3(0.8, 0.84, 1.0) * 0.26 * twinkle;
    }
    // Now and then one falls
    float round = floor(time / 5.0), since = (time - round * 5.0) * still;
    vec2 from = vec2(fract(sin(round * 12.9) * 437.5), 0.05 + 0.5 * fract(sin(round * 78.2) * 967.3)) * size, way = normalize(vec2(-0.86, 0.5));
    float along = dot(on - from, way), aside = abs(dot(on - from, vec2(way.y, -way.x))), head = since * 340.0;
    if (since < 1.1 && aside < 1.0 && along < head && along > head - 70.0 && along > 0.0) colour += vec3(1.0, 0.95, 0.85) * (1.0 - (head - along) / 70.0) * (1.0 - since / 1.1);
    finalColor = vec4(colour, 1.0);
}";
}
