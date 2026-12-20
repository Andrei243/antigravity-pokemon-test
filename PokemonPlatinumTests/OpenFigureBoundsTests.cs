using System.Numerics;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The box round a live figure that the open world's scene passes over when it lies wholly outside the view
/// (<c>OpenFigureDraw.LiveBounds</c>, 2026-12-20): it must hold the whole model as drawn, outline and all, at any yaw,
/// long and flat bodies too, or a figure at the picture's edge would be cut away.
/// </summary>
public class OpenFigureBoundsTests
{
    [Theory]
    [InlineData("Onix", 8.8f)]
    [InlineData("Steelix", 9.2f)]
    [InlineData("Gyarados", 6.5f)]
    [InlineData("Wailord", 14.5f)]
    [InlineData("Seviper", 2.7f)]
    [InlineData("Dunsparce", 1.5f)]
    [InlineData("Bidoof", 0.5f)]
    [InlineData("Starly", 0.3f)]
    public void APokemonsBoxHoldsItsWholeModelAsDrawn(string species, float metres)
    {
        var model = PokemonModels.Get(species);
        var feet = new Vector3(10f, 2f, -4f);
        var figure = new OpenFigure(OpenFigureKind.Pokemon, "wild:" + species, species, feet, 0f, false, metres);
        var (min, max) = OpenFigureDraw.LiveBounds(figure, model.Height, model.Reach);
        float scale = OpenFigures.PokemonHeight(metres) / MathF.Max(0.05f, model.Height);
        foreach (var mesh in new[] { model.Mesh, model.Shell })
            foreach (var p in mesh!.Positions)
                for (int k = 0; k < 8; k++)
                {
                    // Any yaw: the box is square about the feet, so an eighth of a turn at a time is enough to show it
                    var at = Vector3.Transform(p * scale, Matrix4x4.CreateRotationY(k * MathF.PI / 4f)) + feet;
                    Assert.True(at.X >= min.X && at.X <= max.X && at.Y >= min.Y && at.Y <= max.Y && at.Z >= min.Z && at.Z <= max.Z,
                        $"{species}'s point {p} drawn at {at} is outside {min}..{max}");
                }
    }

    [Fact]
    public void AModelThatReachesFurtherThanItsHeightGrowsTheBox()
    {
        var figure = new OpenFigure(OpenFigureKind.Pokemon, "wild:long", "Long", Vector3.Zero, 0f, false, 1f);
        var (plainMin, plainMax) = OpenFigureDraw.LiveBounds(figure);
        var (longMin, longMax) = OpenFigureDraw.LiveBounds(figure, 1f, 6f);
        Assert.Equal(plainMax.Y, longMax.Y);
        Assert.True(longMax.X > plainMax.X && longMin.Z < plainMin.Z);
    }
}
