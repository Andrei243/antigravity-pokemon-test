using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Buildings stand on the land: one whose box began over a slope's foot hung in the air (a log house of Brumari's, found
/// 2026-12-26), which no other check asks. Style guide, "Along the roads".
/// </summary>
[Collection("Open regions")]
public class OpenFoundationsTests
{
    /// <summary>The highest plinth a building stands on, from the lowest land under its walls to its floor, in metres.</summary>
    private const float HighestPlinth = 2.6f;

    [Theory]
    [InlineData("Paldea")]
    [InlineData("Galar")]
    [InlineData("Carpathia")]
    public void NoBuildingHangsInTheAir(string id)
    {
        var hanging = new List<string>();
        lock (OpenRegions.Reading)
            foreach (var map in OpenRegions.Load(RegionDatabase.All.Single(r => r.Id.Equals(id, StringComparison.OrdinalIgnoreCase))))
                foreach (var b in map.Buildings)
                {
                    var (floor, lowest) = PokemonPlatinumEngine.Graphics.OpenWorld.OpenBuildingKit.FootingOf(map.Ground, b, PokemonPlatinumEngine.Graphics.OpenWorld.OpenBuildingKit.PlanOf(b, map.Doors));
                    double x0 = b.Box.Min.MetresX, x1 = b.Box.Max.MetresX, z0 = b.Box.Min.MetresZ, z1 = b.Box.Max.MetresZ, foot = b.Box.Min.MetresY;
                    double worst = 0;
                    for (int i = 0; i <= 4; i++)
                        for (int k = 0; k <= 4; k++)
                        {
                            double x = x0 + (x1 - x0) * (0.02 + 0.96 * i / 4), z = z0 + (z1 - z0) * (0.02 + 0.96 * k / 4);
                            var land = map.Ground.Footing(x, z, foot + 12, foot - 40, boxes: false);
                            if (land is { } l) worst = Math.Max(worst, lowest - l.Y);
                        }
                    // (a hollow under the walls' middle that no corner sees is hidden by them, up to a metre and a half)
                    if (worst > 1.5 || floor - lowest > HighestPlinth) hanging.Add(FormattableString.Invariant($"{map.Name}: {b.Box.Name} at {(x0 + x1) / 2:0},{foot:0.0},{(z0 + z1) / 2:0}: floor {floor:0.0}, plinth {floor - lowest:0.0} m, {worst:0.0} m under it"));
                }
        Assert.True(hanging.Count == 0, $"{hanging.Count} hang:\n" + string.Join("\n", hanging));
    }
}
