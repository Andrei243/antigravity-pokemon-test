using PokemonPlatinumEngine.Graphics;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// A canvas keeps the part each texel was drawn in only once a second part begins (2026-12-05): until then every texel
/// is of part 0, and a ground, a mask or a sheet, which never begins one, carries no second array of its size. The
/// outline pass must draw what it drew when every canvas had the array from the start.
/// </summary>
public class PixelCanvasTests
{
    private static readonly Color Red = new(200, 40, 40, 255), Blue = new(40, 60, 200, 255);

    [Fact]
    public void WithOnePartTheOutlinePassDrawsTheRimAndNoSeam()
    {
        var c = new PixelCanvas(12, 8);
        c.Rect(2, 2, 4, 4, Red);
        c.Rect(5, 2, 4, 4, Blue);    // lies over the red's last column, in the same part
        c.OutlinePass();
        // The rim round the two, in the neighbour's darkened colour
        Assert.Equal(PixelCanvas.Outline(Red), c.Get(1, 3));
        Assert.Equal(PixelCanvas.Outline(Blue), c.Get(9, 3));
        // Nothing inside is touched: with one part nothing lies over anything
        Assert.Equal(Red, c.Get(4, 3));
        Assert.Equal(Blue, c.Get(5, 3));
    }

    [Fact]
    public void ASecondPartDrawsASeamOnThePartUnderIt()
    {
        var c = new PixelCanvas(12, 8);
        c.Rect(2, 2, 4, 4, Red);
        c.Part();
        c.Rect(5, 2, 4, 4, Blue);
        c.OutlinePass();
        // The red texel beside the blue belongs to the earlier part: it is the seam
        Assert.NotEqual(Red, c.Get(4, 3));
        Assert.Equal(PixelCanvas.Mix(Red, new Color(22, 18, 38, 255), 0.55f), c.Get(4, 3));
        // ... and the blue over it is whole, as is the red a texel further in
        Assert.Equal(Blue, c.Get(5, 3));
        Assert.Equal(Red, c.Get(3, 3));
        // Without the seams asked for, none is drawn
        var plain = new PixelCanvas(12, 8);
        plain.Rect(2, 2, 4, 4, Red);
        plain.Part();
        plain.Rect(5, 2, 4, 4, Blue);
        plain.OutlinePass(innerSeams: false);
        Assert.Equal(Red, plain.Get(4, 3));
    }

    [Fact]
    public void WhatWasDrawnBeforeTheFirstPartIsOfTheFirstPart()
    {
        // The array is made as the second part begins: what was drawn before it must read as part 0, so the seam
        // falls on it and not on what comes after
        var c = new PixelCanvas(12, 8);
        c.Rect(2, 2, 7, 4, Red);
        c.Part();
        c.Rect(4, 3, 2, 2, Blue);
        c.OutlinePass();
        Assert.NotEqual(Red, c.Get(3, 3));     // red beside the blue laid over it
        Assert.Equal(Blue, c.Get(4, 3));
    }

    [Fact]
    public void AMirroredCanvasKeepsItsPartsOnTheirTexels()
    {
        var c = new PixelCanvas(12, 8);
        c.Rect(2, 2, 4, 4, Red);
        c.Part();
        c.Rect(5, 2, 4, 4, Blue);
        c.MirrorHorizontal();
        c.OutlinePass();
        // Mirrored, the blue is on the left (columns 3 to 6) and the red's seam texel on column 7
        Assert.Equal(Blue, c.Get(6, 3));
        Assert.Equal(PixelCanvas.Mix(Red, new Color(22, 18, 38, 255), 0.55f), c.Get(7, 3));

        // A canvas of one part mirrors with nothing to carry
        var one = new PixelCanvas(4, 1);
        one.Set(0, 0, Red);
        one.MirrorHorizontal();
        Assert.Equal(Red, one.Get(3, 0));
        Assert.Equal(default, one.Get(0, 0));
    }
}
