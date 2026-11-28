using System.Numerics;
using OpenWorldBake;
using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    // ---------------------------------------------------------------- plan 46 · CP16, seasons in the open world

    /// <summary>
    /// Carpathia's seasons lab (tools/OpenWorldBake/worlds/carpathia_seasons) as the game knows it, baked by the harness
    /// into its out dir with its seasons' covers, again only when its descriptions or places changed.
    /// </summary>
    OpenMap BuildSeasonsLab()
    {
        string folder = RegionFolders.Find("carpathia_seasons") ?? throw new DirectoryNotFoundException("no tools/OpenWorldBake/worlds/carpathia_seasons");
        var description = RegionDescription.Read(folder);
        string baked = Path.Combine(outDir, "seasonslab", "baked");
        string index = Path.Combine(baked, "index.json");
        string stamp = Path.Combine(outDir, "seasonslab", "bake.stamp");
        string wanted = $"{description.Source} {PlacesHash(folder)}";
        bool fresh = File.Exists(index) && File.Exists(stamp) && File.ReadAllText(stamp) == wanted && BakedRegion.Open(baked).Index.Source == description.Source;
        if (!fresh)
        {
            var files = RegionBake.Files(description);
            RegionBake.Write(baked, files);
            File.WriteAllText(stamp, wanted);
            Console.WriteLine($"  the seasons lab baked into {baked}: {files.Count} files, {files.Keys.Count(k => k.EndsWith(".covers"))} of them a season's covers");
        }
        var map = OpenPlaceFiles.LoadRegion(folder, withLand: false).Single();
        map.Land = BakedRegion.Open(baked);
        game.AddOpenMap(map);
        return map;
    }

    /// <summary>
    /// Plan 46 · CP16's mode (not part of <c>all</c>): the seasons lab in each of the four seasons the options fix, the
    /// open map told to keep the field's season (it is no region of the data's; a region's own record decides that):
    /// the valley under the ridge from the meadow, the beech wood near with its tufts, and the ridge from over the pond,
    /// by day (os_&lt;season&gt;_*), and the valley at night in summer, autumn and winter (os_&lt;season&gt;_night_valley).
    /// It prints at each season the season the field holds, the cover under the ridge's crest, under the cottage's drift
    /// and on the meadow (as a battle there reads it), and the meadow zone's rows in its draw.
    /// </summary>
    public void OpenSeasonsMode()
    {
        var map = BuildSeasonsLab();
        Console.WriteLine($"  the seasons lab: {map.Land!.Index.Chunks.Count} chunks, seasons baked {string.Join(", ", (map.Land.Index.Seasons ?? new()).Select(s => $"{s.Key} ({s.Value.Count} chunks)"))}");
        game.OpenWeather = null;
        game.OpenSeasons = true;
        foreach (var season in Enum.GetValues<Season>())
        {
            string name = season.ToString().ToLowerInvariant();
            engine.Settings.Season = season;
            engine.Settings.TimeOfDay = TimeOfDay.Day;
            engine.ApplySettings(window: false);
            PutInLab(map, map.Marker("meadow")!.Pos, 180, 180);
            TellTheSeason(map, name);
            SeasonsView($"os_{name}_valley", new Vector3(4, 9, 54), new Vector3(-8, 9, -30));
            PutInLab(map, OnLabGround(map, 2, 8), 45, 45);
            SeasonsView($"os_{name}_wood", new Vector3(-4, 3.2f, 20), new Vector3(24, 2.5f, -8));
            SeasonsView($"os_{name}_ridge", new Vector3(36, 14, 40), new Vector3(-14, 16, -46));
            if (season != Season.Spring)
            {
                engine.Settings.TimeOfDay = TimeOfDay.Night;
                engine.ApplySettings(window: false);
                PutInLab(map, map.Marker("meadow")!.Pos, 180, 180);
                SeasonsView($"os_{name}_night_valley", new Vector3(4, 9, 54), new Vector3(-8, 9, -30));
            }
        }
        engine.Settings.Season = Season.Spring;
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        game.OpenSeasons = null;
        game.OpenView = null;
    }

    /// <summary>What the season changed of the lab, printed: the season held, the covers under three places, the zone's rows.</summary>
    void TellTheSeason(OpenMap map, string name)
    {
        var field = game.OpenField!;
        Frames(2);
        string Under(double x, double z) => map.Ground.CoverUnder(x, z, 60, -10)?.ToString() ?? "none";
        Console.WriteLine($"  {name}: the field's season {engine.SeasonHere?.ToString() ?? "none"}, the open map's {game.OpenSeasonHere?.ToString() ?? "none"}, "
            + $"its land read in {map.Land!.Season?.ToString() ?? "the year's"}; the cover on the ridge's crest {Under(0, -62)}, "
            + $"on its slope at 14 m {Under(10, -36)}, under the cottage's drift {Under(-26, -6)}, on the meadow {Under(-6, 24)}");
        if (map.ZoneAt(map.Marker("meadow")!.Pos) is { } zone)
            Console.WriteLine($"    the meadow's rows in the draw: {string.Join(", ", zone.Slots.Where(s => field.Wild.InTheDraw(s, game.OpenWeatherHere)).Select(s => s.Species))}");
        Console.WriteLine($"    the renderer's trees in {game.OpenRenderer?.Foliage.Season?.ToString() ?? "the year's look"}, the stream's covers of {game.OpenRenderer?.Stream.Season?.ToString() ?? "the year"}");
    }

    void SeasonsView(string name, Vector3 eye, Vector3 target)
    {
        game.OpenView = (eye, target);
        if (!Wanted(name)) return;
        Frames(6);
        Shot(name);
        TellOpenShot(name);
    }
}
