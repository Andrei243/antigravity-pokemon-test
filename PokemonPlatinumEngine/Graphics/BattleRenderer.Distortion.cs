using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>The void behind a battle in the Distortion World (style guide, "Arenas (G8)"): the field's own, its heart hung over the foe.</summary>
public sealed partial class BattleRenderer
{
    // The sky of the floor the battle was met on, and how red it is
    private (Vector3 Hue, float Red) voidSky = (Vector3.One, 0.45f);

    private void DrawVoid(float time, int wide, int high, StageLight wash)
    {
        // (half the field's texels to the picture's height, so that the whirl is as large behind a battle as it is there)
        var size = new Vector2(960f * wide / (high * 16f / 9f), 540f);
        // (the sky clears the target, its depth too, as every other does)
        Raylib.ClearBackground(new Color(30, 20, 54, 255));
        var shaders = context.Shaders;
        shaders.SetVoid(size, new Vector2(size.X * 0.62f, size.Y * 0.2f), Vector2.Zero, Core.Accessibility.ReduceMotion ? 0f : time * 1.6f, voidSky.Red, 0f, voidSky.Hue);
        Raylib.BeginShaderMode(shaders.Void);
        var noise = SceneTextures.VoidNoise;
        Raylib.DrawTexturePro(noise, new Rectangle(0, 0, noise.Width, noise.Height), new Rectangle(0, 0, wide, high), Vector2.Zero, 0f, Color.White);
        Raylib.EndShaderMode();
        if (wash.Any) Raylib.DrawRectangle(0, 0, wide, high, wash.Veil);
    }
}
