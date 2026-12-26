using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;

partial class Harness
{
    // ---------------------------------------------------------------- what the field's scenes leave behind

    // Not part of `all`, and but for `revisit` no shots: what a long session's places and rooms leave in memory and on
    // the graphics card (found 2026-12-05: nothing let a chunk's bake go that was dropped before its last upload,
    // nor a room's scene ever). The soak run can't see either, since its laps come back to the same places.
    //
    //   <out> chunks [maps]       streamed maps (forty unless said) three frames apart, as someone goes who walks
    //                             through a cave's floors without stopping, so that each is left while the chunks
    //                             beside the one in view still bake or upload; then ten seconds in Twinleaf Town. It
    //                             prints the chunk slots the renderer holds, those with no scene yet, those of them on
    //                             a map no longer drawn (which nothing would finish: there must be none), the bakes
    //                             still in main memory and the process's private memory
    //   <out> chunks rooms [n]    rooms (two hundred unless said) three frames apart, as a session's doors add up: the
    //                             rooms' scenes held (never more than WorldRenderer.RoomBudget) and what the card holds
    //   <out> chunks imported [n] the same through the rooms of the GBA and DS imports, which are streamed maps drawn
    //                             a chunk at a time: none has a scene of the whole (no room's scene is held at all)
    //   <out> chunks round [n]    the same through the open regions' rooms alone, which are modelled and finely painted
    //   <out> chunks revisit      a room shot, thirty other rooms gone through, and the room shot again as it is come
    //                             back to and a second later (rv_1 to rv_3): let go and made again, it must draw what
    //                             it drew (`diff` against a tree that keeps every room)
    //
    // CHUNKS_DETAIL=1 adds where the memory is: what the collector holds, and the graphics card's largest owners.
    public void ChunksMode()
    {
        string part = args.Length > 2 ? args[2] : "";
        int Asked(int otherwise) => args.Length > 3 && int.TryParse(args[3], out int n) ? n : otherwise;
        if (part == "revisit") Revisit();
        else if (part is "rooms" or "imported" or "round") RoomsHeld(Asked(200), imported: part == "imported", round: part == "round");
        else StreamedMaps(int.TryParse(part, out int maps) ? maps : 40);
    }

    static readonly bool ChunksDetail = Environment.GetEnvironmentVariable("CHUNKS_DETAIL") == "1";

    void StreamedMaps(int most)
    {
        var maps = MapDatabase.MapNames.Select(MapDatabase.Get).Distinct()
            .Where(m => m.IsStreamed && m.Name != "Sinnoh" && m.Width <= 384 && m.Height <= 384)
            .Select(m => (Map: m, Spot: OpenNearTheMiddle(m))).Where(m => m.Spot != null).Take(most).ToList();
        Console.WriteLine($"== chunks: {maps.Count} streamed maps, three frames in each");
        var process = System.Diagnostics.Process.GetCurrentProcess();
        At("Sinnoh", 116, 886, Direction.Up);
        Frames(120);
        long before = Told("at the start");

        int hop = 0;
        foreach (var (map, spot) in maps)
        {
            game.Place(map, spot!.Value.X, spot.Value.Y, Direction.Down);
            Frames(3);
            if (++hop % 10 == 0) Told($"after {hop} maps");
        }
        At("Sinnoh", 116, 886, Direction.Up);
        Frames(600);
        long after = Told("back in Twinleaf Town, ten seconds on");
        Console.WriteLine($"   private memory grew by {(after - before) / 1048576.0:0} MB over the run");

        long Told(string when)
        {
            var (slots, unfinished, leftBehind) = game.World.ChunkSlotCounts(game.Map);
            process.Refresh();
            long privately = process.PrivateMemorySize64;
            Console.WriteLine($"   [{when}] {slots} chunk slots, {unfinished} with no scene yet, {leftBehind} of those on a map left behind{(leftBehind > 0 ? " !!" : "")}; bakes in main memory: {MapScene.PreparedInMainMemory}; {privately / 1048576.0:0} MB private");
            if (ChunksDetail)
            {
                // Where the memory is: what the collector holds and what of it is live, and what the graphics card was given
                long committed = GC.GetGCMemoryInfo().TotalCommittedBytes;
                long managed = GC.GetTotalMemory(forceFullCollection: true);
                var gpu = GpuLedger.Game.Snapshot();
                process.Refresh();
                Console.WriteLine($"      managed: {managed / 1048576.0:0} MB live after a collection, {committed / 1048576.0:0} MB committed before it, {GC.GetTotalAllocatedBytes() / 1048576.0:0} MB allocated since the start ({GC.CollectionCount(2)} full collections); {process.PrivateMemorySize64 / 1048576.0:0} MB private after it; the graphics card holds {gpu.Bytes / 1048576.0:0} MB in {gpu.Total} things");
                Owners(gpu);
            }
            return privately;
        }
    }

    static void Owners(GpuSnapshot gpu)
    {
        foreach (var row in gpu.Rows.OrderByDescending(r => r.Bytes).Take(8))
            Console.WriteLine($"         {row.Owner} {row.Kind}: {row.Count}, {row.Bytes / 1048576.0:0} MB");
    }

    void RoomsHeld(int most, bool imported, bool round = false)
    {
        var rooms = MapDatabase.MapNames.Select(MapDatabase.Get).Distinct()
            .Where(m => !round || RoomInTheRound.Is(m)).Where(m => (imported ? m.IsStreamed && m.IsIndoors : !m.IsStreamed) && m.Width <= 64 && m.Height <= 64)
            .Select(m => (Map: m, Spot: OpenNearTheMiddle(m))).Where(m => m.Spot != null).Take(most).ToList();
        Console.WriteLine($"== chunks {(imported ? "imported" : round ? "round" : "rooms")}: {rooms.Count} rooms, three frames in each");
        // (how long a first arrival takes, by the computer's own clock: a rough figure, for a machine doing nothing else)
        var clock = new System.Diagnostics.Stopwatch();
        var process = System.Diagnostics.Process.GetCurrentProcess();
        At("Sinnoh", 116, 886, Direction.Up);
        Frames(60);
        Held("at the start");
        int hop = 0;
        foreach (var (map, spot) in rooms)
        {
            clock.Start();
            game.Place(map, spot!.Value.X, spot.Value.Y, Direction.Down);
            // A door is a warp, and on a warp the game lets go of the rigs of the place left
            game.LetGoOfThePlaceLeft();
            Frames(3);
            clock.Stop();
            if (++hop % 50 == 0) Held($"after {hop} rooms, {clock.Elapsed.TotalMilliseconds / hop:0} ms an arrival");
        }
        At("Sinnoh", 116, 886, Direction.Up);
        game.LetGoOfThePlaceLeft();
        Frames(60);
        Held("back in Twinleaf Town");

        void Held(string when)
        {
            int held = game.World.RoomScenes;
            var gpu = GpuLedger.Game.Snapshot();
            // (rooms' scenes and chunks are both the ledger's "chunk")
            long field = gpu.Rows.Where(r => r.Owner == "chunk").Sum(r => r.Bytes);
            process.Refresh();
            Console.WriteLine($"   [{when}] {held} rooms' scenes held{(held > WorldRenderer.RoomBudget ? " !!" : "")}; the card holds {field / 1048576.0:0} MB for the field's scenes, {gpu.Bytes / 1048576.0:0} MB in {gpu.Total} things in all; {process.PrivateMemorySize64 / 1048576.0:0} MB private");
            if (ChunksDetail) Owners(gpu);
        }
    }

    void Revisit()
    {
        var rooms = MapDatabase.MapNames.Select(MapDatabase.Get).Distinct()
            .Where(m => !m.IsStreamed && m.Width <= 40 && m.Height <= 40)
            .Select(m => (Map: m, Spot: OpenNearTheMiddle(m))).Where(m => m.Spot != null).Take(31).ToList();
        var (home, at) = rooms[0];
        Console.WriteLine($"== chunks revisit: {home.Name}, then {rooms.Count - 1} other rooms, then {home.Name} again");
        game.Place(home, at!.Value.X, at.Value.Y, Direction.Up);
        Frames(20);
        Shot("rv_1_first");
        foreach (var (map, spot) in rooms.Skip(1))
        {
            game.Place(map, spot!.Value.X, spot.Value.Y, Direction.Down);
            Frames(3);
        }
        game.Place(home, at.Value.X, at.Value.Y, Direction.Up);
        Frames(2);
        Shot("rv_2_again");
        Frames(60);
        Shot("rv_3_settled");
        Console.WriteLine($"   {game.World.RoomScenes} rooms' scenes held at the end");
    }

    // The open tile of a map nearest the middle of its open ground, or null where it has none
    static (int X, int Y)? OpenNearTheMiddle(Map map)
    {
        var open = new List<(int X, int Y)>();
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
                if (map.IsWalkable(x, y)) open.Add((x, y));
        if (open.Count == 0) return null;
        double cx = open.Average(t => t.X), cy = open.Average(t => t.Y);
        return open.OrderBy(t => (t.X - cx) * (t.X - cx) + (t.Y - cy) * (t.Y - cy)).First();
    }
}
