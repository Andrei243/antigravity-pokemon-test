using PokemonPlatinumEngine.Graphics;

partial class Harness
{
    // Whoever goes under a bridge, and whoever stands on high ground (style guide, "Relief"; not part of `all`):
    //
    //   rl10 to rl13  Route 205's footbridge, two tiles over the grass the way west runs along: the player beside it,
    //                 under it (nothing of them over the planks, and no shadow of theirs on them) and walking under it
    //                 from the west, a shot every few frames of each step
    //   rl14          the same walk with the options' FOLLOWER row on: the lead goes under the planks as the player does
    //   rl17          the player over the bridge with the lead behind: it walks on the planks, not on the grass under them
    //   rl15          the terrain lab's river: a surfer rides north under the gorge's bridge, which crosses their way, a
    //                 shot every three frames from two tiles south of it to two tiles north (the head goes under the
    //                 deck's near edge before the feet do, and the Pokémon ridden with it)
    //   rl16          the lab's boardwalk, level with the banks: the surfer goes under its planks
    //   rl18          the player put down on that boardwalk with no height of their own, as a ship's arrival puts them:
    //                 drawn whole on its planks (the map walks them at the river's bed until their first step)
    //   rl20 to rl22  the highest ground of Sinnoh (the League's terraces, nineteen tiles over the lowlands), Eterna
    //                 City and Route 207's hillside: a tile under the player is as wide on the picture as on the
    //                 lowlands (it prints the width it measures on the picture beside the lowlands')
    //   rl23 to rl25  Surf begun from the lab's boardwalk by the game's own hop onto the Pokémon's back, north off its
    //                 north row and south off its south row, a shot every two frames: the player is in sight through
    //                 the whole hop (in the air over the planks, not yet in the water under them); and a surfer under
    //                 the boardwalk landing on the bank it ends on. Last in the mode, so the shots before keep their clock
    //
    // It prints where the player stands each shot, at what height, on a deck or under one, and the cut the deck makes.
    // RELIEF_ONLY=bridge|lab|high|surf runs one part. RELIEF_ONLY=survey takes no shots and prints instead every deck
    // of Sinnoh with ground under it, the highest ground by chunk, whoever any map stands on a deck's tile with the cut
    // each would be given, and each map's count of deck tiles that lie on surfed water.
    public void ReliefMode()
    {
        var sinnoh = MapDatabase.Get("Sinnoh");
        var me = game.Player;
        string only = Environment.GetEnvironmentVariable("RELIEF_ONLY") ?? "";

        if (only == "survey")
        {
            var seen = new HashSet<(int, int)>();
            var decks = new List<(int X0, int Y0, int X1, int Y1, float Over)>();
            for (int y = 0; y < sinnoh.Height; y++)
                for (int x = 0; x < sinnoh.Width; x++)
                {
                    if (sinnoh.DeckAt(x, y) == null || !seen.Add((x, y))) continue;
                    int x0 = x, y0 = y, x1 = x, y1 = y;
                    float over = 0f;
                    var open = new Stack<(int X, int Y)>();
                    open.Push((x, y));
                    while (open.Count > 0)
                    {
                        var (cx, cy) = open.Pop();
                        x0 = Math.Min(x0, cx); x1 = Math.Max(x1, cx); y0 = Math.Min(y0, cy); y1 = Math.Max(y1, cy);
                        over = Math.Max(over, sinnoh.DeckAt(cx, cy)!.Value - sinnoh.HeightAt(cx, cy));
                        foreach (var (nx, ny) in new[] { (cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1) })
                            if (sinnoh.DeckAt(nx, ny) != null && seen.Add((nx, ny))) open.Push((nx, ny));
                    }
                    decks.Add((x0, y0, x1, y1, over));
                }
            Console.WriteLine($"relief: {decks.Count} decks on the map of Sinnoh");
            foreach (var d in decks.OrderBy(d => d.Over))
                Console.WriteLine($"  a deck over {d.X0},{d.Y0} to {d.X1},{d.Y1}: at most {d.Over:0.##} over the ground, {sinnoh.AreaAt((d.X0 + d.X1) / 2, (d.Y0 + d.Y1) / 2)?.Key}");
            for (int cy = 0; cy < sinnoh.Height; cy += 32)
                for (int cx = 0; cx < sinnoh.Width; cx += 32)
                {
                    (float H, int X, int Y) best = (0.9f, 0, 0);
                    for (int y = cy; y < cy + 32; y++)
                        for (int x = cx; x < cx + 32; x++)
                            if (sinnoh.IsWalkable(x, y) && sinnoh.AreaAt(x, y) != null && sinnoh.HeightAt(x, y) - sinnoh.GroundLevel > best.H)
                                best = (sinnoh.HeightAt(x, y) - sinnoh.GroundLevel, x, y);
                    if (best.H > 4f) Console.WriteLine($"  {best.H:0.##} over the lowlands at {best.X},{best.Y}, {sinnoh.AreaAt(best.X, best.Y)?.Key}");
                }
            // Whoever a map stands on a deck's tile, on every map, and whether it gave them the deck's height: someone
            // with none is walked at whatever lies under the deck, and is drawn on the planks all the same where those
            // are level with the water (a sailor on a pier). The cut each would be given, which must be none for
            // whoever is drawn at the deck's own height.
            Console.WriteLine("relief: whoever stands on a deck's tile, on every map");
            int onDecks = 0, withNoHeight = 0, wronglyCut = 0;
            foreach (string name in MapDatabase.MapNames.OrderBy(n => n, StringComparer.Ordinal))
            {
                if (MapDatabase.TryGet(name) is not { HasDecks: true } map) continue;
                foreach (var who in map.Everyone.Where(n => map.DeckAt(n.GridX, n.GridY) != null).OrderBy(n => n.GridY).ThenBy(n => n.GridX))
                {
                    float x = who.GridX + 0.5f, z = who.GridY + 0.5f, deck = Relief.Deck(map, who.GridX, who.GridY)!.Value;
                    float floor = who.Level is { } level ? Relief.Under(map, x, z, level) : Relief.At(map, x, z);
                    var cut = Relief.DeckOver(map, x, z, floor, who.Wading > 0);
                    bool onIt = MathF.Abs(deck - floor) < Relief.UnderDeck;
                    onDecks++;
                    if (who.Level == null) withNoHeight++;
                    if (onIt && cut is { } wrong && wrong.Top < floor + 0.3f) wronglyCut++;
                    // (the Cycling Road's riders and their like, who have the deck's height and no cut, are only counted)
                    if (who.Level != null && cut == null && onIt) continue;
                    Console.WriteLine($"  {name}: {(who.IsItemBall ? "a ball" : who.IsThing ? "a thing" : who.IsPokemon ? "a Pokémon" : "someone")} {who.Key ?? who.Name} at {who.GridX},{who.GridY}, {map.AreaAt(who.GridX, who.GridY)?.Key}: the deck drawn at {deck:0.##}, they at {floor:0.##}"
                        + $" ({(who.Level is { } own ? $"the map's height for them {own - map.GroundLevel:0.##}" : $"no height of their own, walked at {map.HeightAt(who.GridX, who.GridY) - map.GroundLevel:0.##}")}"
                        + $"{(map.IsDeepWater(who.GridX, who.GridY) ? ", water under the deck" : "")}), {(onIt ? "on it" : "under it")}, cut {(cut is { } c ? c.ToString() : "none")}");
                }
            }
            Console.WriteLine($"relief: {onDecks} stand on a deck's tile, {withNoHeight} of them with no height of their own; {wronglyCut} drawn on a deck and cut at it all the same (there must be none)");
            // Where a deck lies on water that is surfed (a boardwalk level with its banks: a surfer goes under its
            // planks), map by map: the only decks whoever is afloat is told from whoever stands on them by being in the water
            Console.WriteLine("relief: decks that lie on surfed water, by map");
            foreach (string name in MapDatabase.MapNames.OrderBy(n => n, StringComparer.Ordinal))
            {
                if (MapDatabase.TryGet(name) is not { HasDecks: true } map) continue;
                int low = 0, high = 0;
                (int X, int Y) first = (-1, -1);
                for (int y = 0; y < map.Height; y++)
                    for (int x = 0; x < map.Width; x++)
                    {
                        if (Relief.Deck(map, x, y) is not { } top || !map.IsDeepWater(x, y)) continue;
                        if (top - Relief.At(map, x + 0.5f, y + 0.5f) < Relief.UnderDeck) { low++; if (first.X < 0) first = (x, y); }
                        else high++;
                    }
                if (low + high > 0) Console.WriteLine($"  {name}: {low} tiles of deck lying on surfed water{(low > 0 ? $" (the first at {first.X},{first.Y}, {map.AreaAt(first.X, first.Y)?.Key})" : "")}, {high} standing over it");
            }
            return;
        }

        // The player and a little round them at the screen's own resolution
        void Close(string name, int reach = 160) => ShotCrop(name + "_close", 960 - reach, 520 - reach, reach * 2, reach * 2, 2);
        string Where()
        {
            var map = game.Map;
            float x = me.PixelX / Player.TileSize + 0.5f, z = me.PixelY / Player.TileSize + 0.5f, stands = me.HeightOn(map);
            float feet = Relief.Under(map, x, z, stands);
            var cut = Relief.DeckOver(map, x, z, feet, afloat: me.Afloat);
            string deck = map.DeckAt(me.GridX, me.GridY) is { } d ? $"a deck at {d - map.GroundLevel:0.##} here, {(map.SurfaceAt(me.GridX, me.GridY, stands).OnDeck ? "on it" : "under it")}" : "no deck here";
            return $"at {x - 0.5f:0.00},{z - 0.5f:0.00}, standing {stands - map.GroundLevel:0.##} over the lowlands (drawn at {feet:0.##}{(me.Afloat ? ", afloat" : me.Mount != null ? ", on the hop" : "")}), {deck}, cut {(cut is { } c ? c.ToString() : "none")}";
        }
        void Stand(string name, Map map, int x, int y, Direction facing, TravelMode travel = TravelMode.OnFoot)
        {
            game.Place(map, x, y, facing);
            me.SetMode(travel);
            game.State = GameState.Overworld;
            Frames(12);
            Console.WriteLine($"  {name}: {Where()}");
            Shot(name);
            Close(name);
        }
        // A walk from where the player stands, the close-up every few frames
        void Walk(string name, Direction way, int tiles, int every, int reach = 160)
        {
            int x = me.GridX, y = me.GridY, shot = 0;
            game.Steering = (way, false);
            for (int f = 0; f < tiles * 40 && (Math.Abs(me.GridX - x) + Math.Abs(me.GridY - y) < tiles || me.IsMoving); f++)
            {
                Frames(1);
                if (f % every != every - 1) continue;
                Console.WriteLine($"  {name}_{shot:00}: {Where()}");
                Close($"{name}_{shot++:00}", reach);
            }
            game.Steering = null;
            Frames(20);
            Console.WriteLine($"  {name}: walked {way} from {x},{y} to {me.GridX},{me.GridY}");
        }

        game.LocationSign.Hide();

        // ---- Route 205's footbridge (206 to 208, 616 to 620), from the west
        if (only is "" or "bridge")
        {
            Stand("rl10_beside_the_bridge", sinnoh, 204, 618, Direction.Right);
            Stand("rl11_half_under", sinnoh, 205, 618, Direction.Right);
            Stand("rl12_under", sinnoh, 207, 618, Direction.Right);
            game.Place(sinnoh, 204, 618, Direction.Right);
            Frames(12);
            Walk("rl13_walk_under", Direction.Right, 5, 4);

            // The lead behind the player (plan 10 · F3)
            var team = game.Party;
            var kept = team.Members.ToList();
            team.Clear();
            team.Add(new Pokemon(PokemonDatabase.Get("Torterra")!, 40));
            engine.Settings.Follower = true;
            // (an item's ball lies at 204,618: the walk begins east of it)
            game.Place(sinnoh, 205, 618, Direction.Right);
            Frames(12);
            Walk("rl14_follower_under", Direction.Right, 6, 6, reach: 220);
            Console.WriteLine($"  rl14: the lead {(game.Lead is { } lead ? $"{lead.Pokemon?.DisplayName} at {lead.Who.GridX},{lead.Who.GridY}" : "walks with nobody")}");
            // ... and over the bridge behind the player: on its planks, not on the grass under them
            game.Place(sinnoh, 207, 613, Direction.Down);
            Frames(12);
            Walk("rl17_follower_over", Direction.Down, 6, 8, reach: 220);
            Console.WriteLine($"  rl17: the player {Where()}; the lead {(game.Lead is { } over ? $"at {over.Who.GridX},{over.Who.GridY}, standing {(over.Who.Level is { } level ? $"{level - sinnoh.GroundLevel:0.##} over the lowlands" : "on the ground")}" : "walks with nobody")}");
            engine.Settings.Follower = false;
            team.Clear();
            foreach (var p in kept) team.Add(p);
            game.Place(sinnoh, 204, 618, Direction.Right);
            Frames(12);
        }

        // ---- the terrain lab's river: a surfer under the gorge's bridge (22 to 24, 17 and 18, two tiles up), which
        // crosses their way, and under the boardwalk level with the banks (22 to 24, 24 and 25)
        if (only is "" or "lab")
        {
            var lab = BuildTerrainLab();
            Stand("rl15_south_of_the_bridge", lab, 23, 19, Direction.Up, TravelMode.Surfing);
            game.Place(lab, 23, 20, Direction.Up);
            me.SetMode(TravelMode.Surfing);
            Frames(12);
            Walk("rl15_surf_under", Direction.Up, 5, 3);
            game.Place(lab, 23, 27, Direction.Up);
            me.SetMode(TravelMode.Surfing);
            Frames(12);
            Walk("rl16_boardwalk", Direction.Up, 5, 4);
            me.SetMode(TravelMode.OnFoot);
            Stand("rl18_on_the_boardwalk", lab, 23, 24, Direction.Down);
        }

        // ---- high ground: how wide a tile under the player is on the picture, beside the lowlands'
        if (only is "" or "high")
        {
            float TileWidth()
            {
                float x = me.PixelX / Player.TileSize + 0.5f, z = me.PixelY / Player.TileSize + 0.5f;
                float feet = Relief.Under(game.Map, x, z, me.HeightOn(game.Map));
                return game.World.TileWidthOnPicture(new System.Numerics.Vector3(x, feet, z)) * 1920f;
            }
            Stand("rl19_lowlands", sinnoh, 116, 886, Direction.Down);
            float low = TileWidth();
            Console.WriteLine($"  rl19: a tile under the player is {low:0.00} units wide on the picture");
            foreach (var (name, x, y) in new[] { ("rl20_the_league", 837, 549), ("rl21_eterna_city", 323, 520), ("rl22_route_207", 347, 716) })
            {
                Stand(name, sinnoh, x, y, Direction.Down);
                Console.WriteLine($"  {name}: a tile under the player is {TileWidth():0.00} units wide on the picture (the lowlands' {low:0.00})");
            }
        }

        // ---- Surf begun from the lab's boardwalk and ended beside it, by the game's own hops
        if (only is "" or "surf")
        {
            var lab = BuildTerrainLab();
            // A hop from where the player stands, the close-up every other frame
            void Hop(string name, int frames)
            {
                for (int f = 0, shot = 0; f < frames; f++)
                {
                    Frames(1);
                    if (f % 2 != 1) continue;
                    Console.WriteLine($"  {name}_{shot:00}: {Where()}, saddle {me.Saddle:0.00}");
                    Close($"{name}_{shot++:00}");
                }
            }
            // Onto the planks from the west bank, as a player comes to them (on the deck, by the map's own account),
            // then turned to the water
            void OntoThePlanks(int row, Direction toTheWater)
            {
                game.Place(lab, 21, row, Direction.Right);
                me.SetMode(TravelMode.OnFoot);
                game.State = GameState.Overworld;
                Frames(12);
                game.Steering = (Direction.Right, false);
                for (int f = 0; f < 200 && (me.GridX < 23 || me.IsMoving); f++) Frames(1);
                game.Steering = (toTheWater, false);
                Frames(2);
                game.Steering = null;
                Frames(12);
            }
            OntoThePlanks(24, Direction.Up);
            Console.WriteLine($"  rl23: {Where()}, facing {me.Facing}; Surf begins: {me.StartSurf(lab)}");
            Hop("rl23_surf_north_off_the_boardwalk", 24);
            OntoThePlanks(25, Direction.Down);
            Console.WriteLine($"  rl24: {Where()}, facing {me.Facing}; Surf begins: {me.StartSurf(lab)}");
            Hop("rl24_surf_south_off_the_boardwalk", 24);
            // ...and from the river south of it north under its planks, west along under them and off onto the bank
            Walk("rl25_under_and_ashore", Direction.Up, 1, 4);
            Walk("rl25_under_and_ashore_west", Direction.Left, 2, 2);
            Console.WriteLine($"  rl25: {Where()}, {me.Mode}");
            me.SetMode(TravelMode.OnFoot);
        }
    }
}
