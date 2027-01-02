using System;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.UI.Kit;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>The little map of the open regions (style guide, "Open world", "The little map"), without the card: where a place is shown on it, how much land it holds and the rims' patterns. GPU-free.</summary>
public class LittleMapTests
{
    [Fact]
    public void WhatIsAheadIsFurtherUpAndWhatIsRightIsRight()
    {
        foreach (float yaw in new[] { 0f, 1.1f, MathF.PI, -2f })
        {
            var view = new MiniMapView(new Vector3(120f, 14f, -40f), yaw, 60f);
            Vector3 At(Vector2 way, float far) => view.Feet + new Vector3(way.X, 0f, way.Y) * far;
            var self = view.On(view.Feet);
            // The player stands under the middle, on its line
            Assert.Equal(0f, self.X, 4);
            Assert.InRange(self.Y, 0.15f, 0.4f);
            Assert.True(view.On(At(view.Forward, 20f)).Y < self.Y - 0.1f);
            Assert.True(view.On(At(view.Right, 20f)).X > 0.3f);
            // A way is turned from the top clockwise: what is right of the way one looks is a quarter turn round
            Assert.Equal(0f, view.Turn(yaw), 4);
            Assert.Equal(MathF.PI / 2f, view.Turn(MathF.Atan2(view.Right.X, view.Right.Y)), 3);
        }
    }

    [Fact]
    public void AHillStandsUpButNeverOverTheWholeMap()
    {
        var view = new MiniMapView(Vector3.Zero, 0f, 60f);
        Assert.InRange(view.Shown(2f), 1.85f, 2f);
        Assert.InRange(view.Shown(-2f), -2f, -1.8f);
        Assert.InRange(view.Shown(900f), 23f, view.High + 0.01f);
        Assert.InRange(view.Shown(-900f), -view.Low - 0.01f, -14f);
        float last = float.MinValue;
        for (int h = -80; h <= 200; h += 4) { Assert.True(view.Shown(h) > last); last = view.Shown(h); }
    }

    [Fact]
    public void ItShowsMoreTheFasterOneGoesAndLessUnderRock()
    {
        float walk = MiniMapView.ReachFor(0f, false, 0f, false), run = MiniMapView.ReachFor(6f, false, 0f, false), gallop = MiniMapView.ReachFor(13f, true, 0f, false);
        Assert.Equal(58f, walk);
        Assert.True(run > walk && gallop > run);
        Assert.Equal(36f, MiniMapView.ReachFor(13f, true, 1f, false), 3);
        Assert.Equal(walk * 2.1f, MiniMapView.ReachFor(0f, false, 0f, true), 3);
    }

    [Fact]
    public void APinFurtherOffIsKeptAtTheRim()
    {
        var (at, outside) = MiniMapView.Within(new Vector2(3f, -4f), 0.86f);
        Assert.True(outside);
        Assert.Equal(0.86f, at.Length(), 4);
        Assert.Equal(-4f / 3f, at.Y / at.X, 3);
        Assert.False(MiniMapView.Within(new Vector2(0.2f, 0.3f), 0.86f).Outside);
    }

    /// <summary>Every open map's rim is a ribbon whose rows are as long as one another, every stitch a thread of its own, and no two maps' are the same.</summary>
    [Fact]
    public void EveryOpenMapHasARimOfItsOwn()
    {
        var maps = new[] { ("Carpathia", "Carpathia"), ("Paldea", "Paldea"), ("Galar", "Galar"), ("Kitakami", "Paldea"), ("Terarium", "Paldea"), ("IsleOfArmor", "Galar"), ("CrownTundra", "Galar") };
        var painted = maps.Select(m =>
        {
            var (rows, threads, _, _) = MiniMapArt.RibbonOf(m.Item1, m.Item2);
            Assert.NotEmpty(rows);
            Assert.All(rows, r => Assert.Equal(rows[0].Length, r.Length));
            foreach (char stitch in rows.SelectMany(r => r).Distinct()) Assert.True(stitch is '.' or ' ' || threads.ContainsKey(stitch), $"{m.Item1}: '{stitch}' has no thread");
            var (texels, width, height) = MiniMapArt.PaintRibbon(m.Item1, m.Item2);
            Assert.Equal(width * height, texels.Length);
            Assert.All(texels, c => Assert.Equal(255, c.A));
            return string.Join("\n", rows) + string.Join(",", threads.Values.Select(c => $"{c.R}.{c.G}.{c.B}"));
        }).ToList();
        Assert.Equal(painted.Count, painted.Distinct().Count());
    }

    /// <summary>A place no chunk was baked for is mist, never a hole.</summary>
    [Fact]
    public void WhereNothingIsBakedThereIsMist()
    {
        var page = MiniMapArt.Paint(null, 3, -2, null, null, 0f);
        Assert.All(page.Colours, c => Assert.Equal(255, c.A));
        Assert.True(page.Colours.Max(c => c.G) - page.Colours.Min(c => c.G) < 40);
    }
}
