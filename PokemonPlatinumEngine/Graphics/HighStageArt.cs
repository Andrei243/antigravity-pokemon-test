using System;
using System.Threading.Tasks;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What the platforms of a battle on a high place are laid with (style guide, "High places", "The stages"): the feathers of the
/// tower's floor, the serpent of the pillar, a ball in the ice of Mt. Silver, and the whirl of Lugia's basin. Each is one round
/// picture, a colour for every place of a disc, drawn smooth. No GPU calls.
/// </summary>
internal static class HighStageArt
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Color Mix(Color a, Color b, float t) => PixelCanvas.Mix(a, b, Math.Clamp(t, 0f, 1f));
    private static float Wave(float v) => 0.5f + 0.5f * MathF.Sin(v);

    /// <summary>The Bell Tower's great wheel of feathers.</summary>
    public static PixelCanvas Roof(int wide) => Picture(wide, (x, y) => PagodaArt.WheelAt(x * PagodaArt.WheelRadius, y * PagodaArt.WheelRadius, out var c) ? c : PagodaArt.Gold.Dark);

    /// <summary>The serpent of the sky, laid in jade round an emerald: three turns of it, its scales lying back from its head.</summary>
    public static PixelCanvas Pillar(int wide) => Picture(wide, (x, y) =>
    {
        Color sand = Rgb(222, 190, 142), deep = Rgb(150, 112, 84), jade = Rgb(38, 158, 118), light = Rgb(126, 226, 172), dark = Rgb(14, 86, 78), gold = Rgb(240, 208, 120);
        float r = MathF.Sqrt(x * x + y * y), turn = MathF.Atan2(x, -y) / MathF.Tau + 0.5f;
        if (r > 0.97f) return Mix(gold, deep, (r - 0.97f) * 20f);
        if (r > 0.90f) return turn * 36f % 1f < 0.5f ? r > 0.93f && r < 0.945f ? deep : gold : dark;
        if (r > 0.885f) return deep;
        if (r < 0.15f)
        {
            float cut = MathF.Cos((turn * 8f % 1f - 0.5f) * MathF.Tau / 8f) * r;
            return cut > 0.125f ? gold : cut > 0.06f ? turn * 8f % 2f < 1f ? light : jade : Rgb(206, 255, 226);
        }
        // (a spiral: how far out it has come after this much of a turn)
        const float pitch = 0.235f;
        float along = (r - 0.18f) / pitch - turn, coil = along - MathF.Floor(along) - 0.5f, body = MathF.Abs(coil) * 2f;
        int lap = (int)MathF.Floor(along);
        if (lap < 0 || lap > 2 || body > 0.76f)
            return Mix(sand, deep, MathF.Abs(body - 0.8f) < 0.05f ? 0.8f : 0.25f * Wave(x * 21f + y * 9f) * Wave(y * 17f));
        if (body > 0.66f) return dark;
        float run = (lap + turn) * (16f + 7f * lap) + MathF.Abs(coil) * 1.1f, scale = run - MathF.Floor(run);
        if (body < 0.13f) return scale < 0.16f ? dark : gold;
        return scale < 0.16f ? dark : Mix(jade, light, scale * (coil < 0f ? 0.9f : 0.5f));
    });

    /// <summary>A ball in the ice: whoever has waited up here longest has drawn it with a heel, over and over.</summary>
    public static PixelCanvas Silver(int wide) => Picture(wide, (x, y) =>
    {
        float r = MathF.Sqrt(x * x + y * y), lump = Wave(x * 6.1f + 1.7f * MathF.Sin(y * 4.3f)) * Wave(y * 7.7f + 1.3f * MathF.Sin(x * 5.1f));
        Color snow = Mix(Rgb(214, 226, 246), Rgb(244, 248, 255), lump), ice = Mix(Rgb(104, 164, 220), Rgb(176, 220, 246), Wave(x * 9f - y * 14f + 2f * MathF.Sin(x * 7f)) * 0.8f), line = Rgb(66, 104, 170);
        if (r > 0.93f) return snow;
        if (r > 0.86f) return Mix(line, ice, MathF.Abs(r - 0.895f) * 22f);
        float band = MathF.Abs(y);
        if (r < 0.14f) return Mix(Rgb(244, 250, 255), ice, r * 3f);
        if (r < 0.19f) return line;
        if (r < 0.27f) return ice;
        if (r < 0.32f || band < 0.05f) return line;
        // (the half away from the stair is swept to the bare ice)
        return y < 0f ? Mix(ice, Rgb(214, 96, 104), 0.34f) : snow;
    });

    /// <summary>The whirl of the basin, silver about it, on the islet's wet stone.</summary>
    public static PixelCanvas Deep(int wide) => Picture(wide, (x, y) =>
    {
        float r = MathF.Sqrt(x * x + y * y), turn = MathF.Atan2(x, -y) / MathF.Tau + 0.5f;
        Color stone = Mix(Rgb(70, 88, 132), Rgb(104, 126, 168), Wave(x * 8f + 2f * MathF.Sin(y * 5f)) * Wave(y * 9f)), silver = Rgb(206, 222, 240), shade = Rgb(34, 44, 84);
        if (r > 0.96f) return Mix(silver, shade, (r - 0.96f) * 16f);
        if (r > 0.93f) return shade;
        if (r > 0.62f)
        {
            if (r < 0.65f || r > 0.90f) return silver;
            const int n = 20;
            float f = (turn * n % 1f - 0.5f) * MathF.Tau * 0.74f / n, fan = MathF.Sqrt(f * f + (r - 0.66f) * (r - 0.66f));
            return fan < 0.03f || fan is > 0.07f and < 0.09f || fan is > 0.135f and < 0.16f ? silver : stone;
        }
        if (r > 0.585f) return shade;
        float arm = turn * 4f + 1.5f * MathF.Log(r + 0.05f);
        arm -= MathF.Floor(arm);
        Color water = Mix(Rgb(20, 74, 148), Rgb(70, 168, 226), arm < 0.5f ? arm * 2f : (1f - arm) * 1.2f);
        return arm is > 0.42f and < 0.54f ? Rgb(222, 246, 255) : r < 0.07f ? Rgb(8, 22, 60) : water;
    });

    private static PixelCanvas Picture(int wide, Func<float, float, Color> at)
    {
        var c = new PixelCanvas(wide, wide);
        Parallel.For(0, wide, y =>
        {
            for (int x = 0; x < wide; x++)
            {
                float r = 0f, g = 0f, b = 0f;
                for (int k = 0; k < 9; k++)
                {
                    var p = at((x + (k % 3 + 0.5f) / 3f) * 2f / wide - 1f, (y + (k / 3 + 0.5f) / 3f) * 2f / wide - 1f);
                    (r, g, b) = (r + p.R, g + p.G, b + p.B);
                }
                c.SetRaw(x, y, new Color((byte)(r / 9f), (byte)(g / 9f), (byte)(b / 9f), (byte)255));
            }
        });
        return c;
    }
}
