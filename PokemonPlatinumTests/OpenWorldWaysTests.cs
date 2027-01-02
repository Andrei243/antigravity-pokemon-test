using OpenWorldBake;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumTests;

/// <summary>
/// The ways of the open maps' navigation meshes, walked by the game's own body (found 2027-01-02, when the bot's whole
/// game of Galar stood before a knee-high lip of rock for good): between every place of a map that has a marker and its
/// two nearest the path the mesh gives is one the body walks to its end, past every lip, gap and drop on it.
/// </summary>
public class OpenWorldWaysTests(ITestOutputHelper output)
{
    /// <summary>The longest way walked, in metres: the long ones are made of the short ones.</summary>
    private const double Longest = 400;

    [Theory]
    [InlineData(RegionDatabase.Galar, "Galar")]
    [InlineData(RegionDatabase.Galar, "IsleOfArmor")]
    [InlineData(RegionDatabase.Galar, "CrownTundra")]
    [InlineData(RegionDatabase.Paldea, "Paldea")]
    [InlineData(RegionDatabase.Paldea, "Kitakami")]
    [InlineData(RegionDatabase.Paldea, "Terarium")]
    [InlineData(RegionDatabase.Carpathia, "Carpathia")]
    public void TheBodyWalksEveryWayTheMeshGivesBetweenNeighbouringPlaces(string region, string name)
    {
        var map = OpenRegions.Load(RegionDatabase.Get(region)!).Single(m => m.Name == name);
        var nav = map.Land!.Nav!;
        var ground = OpenGround.Of(map);
        var places = map.Markers.Where(m => nav.Nearest(m.Pos, NavPath.SnapReach) != null).ToList();
        var gone = new HashSet<(string, string)>();
        var held = new List<string>();
        foreach (var from in places)
            foreach (var to in places.Where(p => p != from).OrderBy(p => p.Pos.GroundDistanceSquared(from.Pos)).ThenBy(p => p.Name, StringComparer.Ordinal).Take(2))
            {
                if (!gone.Add((from.Name, to.Name)) || NavPath.Find(nav, from.Pos, to.Pos) is not { Length: < Longest } path) continue;
                var walk = CapsuleRoute.Walk(ground, from.Pos, path.Corners.Select((c, i) => new RouteStop(c.MetresX, c.MetresZ, $"corner {i}")).ToList(), reach: 0.12);
                if (!walk.Finished || walk.GivenUp.Count > 0)
                    held.Add($"{from.Name} to {to.Name}: {walk.Events.FirstOrDefault(e => e.Contains("held") || e.Contains("stuck")) ?? "not finished"}");
            }
        output.WriteLine($"{name}: {gone.Count} ways");
        Assert.True(gone.Count > 40, $"{gone.Count} ways");
        Assert.True(held.Count == 0, $"{held.Count} of {gone.Count} ways of {name} are not walked as the mesh has them:\n" + string.Join("\n", held));
    }

    /// <summary>
    /// The mines and the Tangle of Galar are the only ways between what lies at their two ends: the recesses their doors
    /// stand in are cut into one ridge from both sides, and Glimwood's two had met in the middle of it (found 2027-01-02).
    /// </summary>
    [Theory]
    [InlineData("glimwood_west", "glimwood_east")]
    [InlineData("stow_stadium_door", "ballonlea_stadium_door")]
    [InlineData("galar_mine_south", "galar_mine_north")]
    public void NoWayOverTheLandGoesPastAPassagesDoors(string from, string to)
    {
        var map = OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Galar)!).Single(m => m.Name == "Galar");
        Assert.Null(NavPath.Find(map.Land!.Nav!, map.Marker(from)!.Pos, map.Marker(to)!.Pos));
        Assert.Null(NavPath.Find(map.Land!.Nav!, map.Marker(to)!.Pos, map.Marker(from)!.Pos));
    }

    /// <summary>Two caves drawn apart are apart once their rock is eaten, by as much as the mesher needs (<see cref="CaveRock.Kept"/>).</summary>
    [Theory]
    [InlineData("galar")]
    [InlineData("isle_of_armor")]
    [InlineData("crown_tundra")]
    [InlineData("paldea")]
    [InlineData("kitakami")]
    [InlineData("terarium")]
    [InlineData("carpathia")]
    public void CavesDrawnApartStayApart(string folder)
    {
        var land = RegionDescription.Read(Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "world3d", folder)).Land();
        var hollows = land.Carves.Where(c => c is IHollow { Floor: > Tunnel.NoFloor }).ToList();
        for (int a = 0; a < hollows.Count; a++)
            for (int b = a + 1; b < hollows.Count; b++)
            {
                var (one, two) = (hollows[a], hollows[b]);
                const double by = 2 * CaveRock.Most;
                double x0 = Math.Max(one.Min.X, two.Min.X) - by, x1 = Math.Min(one.Max.X, two.Max.X) + by, y0 = Math.Max(one.Min.Y, two.Min.Y) - by, y1 = Math.Min(one.Max.Y, two.Max.Y) + by,
                    z0 = Math.Max(one.Min.Z, two.Min.Z) - by, z1 = Math.Min(one.Max.Z, two.Max.Z) + by;
                double drawn = double.MaxValue, eaten = double.MaxValue;
                for (double x = x0; x <= x1; x += 0.25)
                    for (double z = z0; z <= z1; z += 0.25)
                    {
                        var (height, norm) = land.Column(x, z);
                        for (double y = y0; y <= y1; y += 0.25)
                        {
                            var p = new D3(x, y, z);
                            double raw = Math.Max(one.Distance(p), two.Distance(p));
                            drawn = Math.Min(drawn, raw);
                            // (nowhere near both is nowhere they could meet)
                            if (raw > by || y > height) continue;
                            eaten = Math.Min(eaten, Math.Max(land.Hollowed(one, p, (y - height) / norm), land.Hollowed(two, p, (y - height) / norm)));
                        }
                    }
                // (each number is half the wall between them)
                if (drawn > 0.1) Assert.True(eaten * 2 > Math.Min(drawn * 2, CaveRock.Kept) - 0.1, $"{folder}: two caves {drawn * 2:0.0} m apart as drawn are {eaten * 2:0.0} m apart round {one.Min} and {two.Min}");
            }
    }
}
