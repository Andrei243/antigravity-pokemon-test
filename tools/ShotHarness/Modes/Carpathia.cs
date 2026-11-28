using System.Numerics;
using OpenWorldBake;
using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    // ---------------------------------------------------------------- plan 46 · CP17, Carpathian architecture

    /// <summary>
    /// Carpathia's architecture lab (tools/OpenWorldBake/worlds/carpathia_lab) as the game knows it, baked by the harness
    /// into its out dir as the open lab is (<see cref="BuildOpenLab"/>), again only when its descriptions or places changed.
    /// </summary>
    OpenMap BuildCarpathiaLab()
    {
        string folder = RegionFolders.Find("carpathia_lab") ?? throw new DirectoryNotFoundException("no tools/OpenWorldBake/worlds/carpathia_lab");
        var description = RegionDescription.Read(folder);
        string baked = Path.Combine(outDir, "carpathialab", "baked");
        string index = Path.Combine(baked, "index.json");
        string stamp = Path.Combine(outDir, "carpathialab", "bake.stamp");
        string wanted = $"{description.Source} {PlacesHash(folder)}";
        bool fresh = File.Exists(index) && File.Exists(stamp) && File.ReadAllText(stamp) == wanted && BakedRegion.Open(baked).Index.Source == description.Source;
        if (!fresh)
        {
            var files = RegionBake.Files(description);
            RegionBake.Write(baked, files);
            File.WriteAllText(stamp, wanted);
            Console.WriteLine($"  the architecture lab baked into {baked}: {files.Count} files");
        }
        var map = OpenPlaceFiles.LoadRegion(folder, withLand: false).Single();
        map.Land = BakedRegion.Open(baked);
        game.AddOpenMap(map);
        return map;
    }

    /// <summary>A street of the lab: its name, the middle of its fronts (x), the line of its fronts and of its backs (z), and how far from it the camera stands.</summary>
    readonly record struct LabStreet(string Name, float X, float Front, float Back, float Reach, float Top);

    static readonly LabStreet[] CarpathianStreets =
    {
        new("plateau", -77, -43, -51, 24, 4),
        new("wooden", -44, -43, -52, 24, 6),
        new("monastery", -13, -43, -54, 26, 6),
        new("capital", 22, -43, -52, 26, 6),
        new("delta", -81, 15, 8, 20, 3),
        new("coast", -47, 15, 6, 28, 7),
        new("castlevillage", -13, 15, 8, 20, 4),
    };

    /// <summary>
    /// Plan 46 · CP17's mode (not part of <c>all</c>): the seven ways of building of Carpathia on the lab's streets, each
    /// from in front and from behind by day, from in front in the evening (homes lit) and late at night (cp17_&lt;street&gt;_*),
    /// and the castle on its crag from the meadow by day, in the evening and at night, its courtyard, the tunnel through the
    /// crag's foot and the cavern under it (cp17_castle_*). Each shot's camera is placed by hand; it prints what was drawn.
    /// </summary>
    public void CarpathiaMode()
    {
        var map = BuildCarpathiaLab();
        Console.WriteLine($"  the architecture lab: {map.Land!.Index.Chunks.Count} chunks, {map.Buildings.Count} buildings, {map.Markers.Count} markers");
        game.OpenWeather = null;
        foreach (var (time, word) in new[] { (TimeOfDay.Day, "day"), (TimeOfDay.Twilight, "evening"), (TimeOfDay.Night, "night") })
        {
            engine.Settings.TimeOfDay = time;
            engine.ApplySettings(window: false);
            foreach (var st in CarpathianStreets)
            {
                // The player stands before the street's west end, for the scale of a grown body against its doors
                PutInLab(map, OnLabGround(map, st.X - 6, st.Front + 5, 20, -5), 0);
                CarpathiaView($"cp17_{st.Name}_{word}_front", new Vector3(st.X, st.Top + 3, st.Front + st.Reach), new Vector3(st.X, st.Top, st.Front - 3));
                if (time == TimeOfDay.Day)
                    CarpathiaView($"cp17_{st.Name}_{word}_back", new Vector3(st.X + st.Reach * 0.55f, st.Top + 6, st.Back - st.Reach * 0.8f), new Vector3(st.X, st.Top, st.Back + 2));
            }
            // The castle on its crag from the meadow to its south-west, and its courtyard from the crag's south rim
            PutInLab(map, OnLabGround(map, 44, 4, 20, -5), 45);
            CarpathiaView($"cp17_castle_{word}_crag", new Vector3(18, 12, 30), new Vector3(66, 15, -18));
            if (time != TimeOfDay.Twilight)
            {
                PutInLab(map, OnLabGround(map, 64, -6, 30, 5), 180);
                CarpathiaView($"cp17_castle_{word}_court", new Vector3(58, 22, 0), new Vector3(66, 20, -22));
                CarpathiaView($"cp17_castle_{word}_east", new Vector3(104, 20, -2), new Vector3(68, 17, -22));
            }
        }
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        // Under the castle: the tunnel's west mouth from the meadow, the tunnel and the cavern carved under the courtyard
        PutInLab(map, OnLabGround(map, 30, -18, 6, -3), 90);
        CarpathiaView("cp17_castle_day_tunnel_mouth", new Vector3(24, 5, -10), new Vector3(48, 3, -18));
        PutInLab(map, map.Marker("tunnel_west")!.Pos, 90, 90);
        game.OpenView = null;
        CarpathiaShot("cp17_castle_day_tunnel");
        PutInLab(map, map.Marker("cavern_middle")!.Pos, 90, 60);
        game.OpenView = null;
        CarpathiaShot("cp17_castle_day_cavern");
        game.OpenView = null;
    }

    /// <summary>A shot of the lab from a camera placed by hand, settled a few frames first.</summary>
    void CarpathiaView(string name, Vector3 eye, Vector3 target)
    {
        game.OpenView = (eye, target);
        CarpathiaShot(name);
    }

    void CarpathiaShot(string name)
    {
        if (!Wanted(name)) return;
        Frames(6);
        Shot(name);
        TellOpenShot(name);
    }
}
