using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

partial class Harness
{
    // ---------------------------------------------------------------- bicycle (style guide, "On a bicycle")

    // The player on a bicycle (bk*; not part of "all"; BICYCLE_PART=sheets,sinnoh,road,hoenn,kalos,alola for some):
    //
    //   bk00 to bk06  the sprites large: each facing a row, the crank's eight frames; bent low; a jump; Emerald's two;
    //                 the girl, and both in an outfit
    //   bk10 to bk19  Twinleaf Town, stood and ridden the four ways, in low gear and in top gear, each close up too
    //   bk20 to bk29  Route 206: the deck of the Cycling Road, its north gate ridden through, the ground under it, a
    //                 ramp jumped, a puddle, tall grass
    //   bk30 to bk35  Hoenn: the Mach Bike and the Acro Bike, on Route 117 and on a rail of Route 119
    //   bk40 to bk49  Kalos, the grown rider stood and ridden the four ways and in top gear; bk50 on, Alola
    //
    // It prints how the player travels at each shot and whether the look comes from a file.
    public void BicycleMode()
    {
        string only = Environment.GetEnvironmentVariable("BICYCLE_PART") ?? "";
        bool Part(string name) => only.Length == 0 || only.Split(',').Contains(name);
        var me = game.Player;
        game.LocationSign.Hide();
        game.TrainersLookOnArrival = false;
        Console.WriteLine($"bicycle: {PlayerIdentity.Character} is {(CharacterModels.Get(PlayerIdentity.Character, game.RenderContext.Shaders).File != null ? "drawn from a file" : "sculpted by the kit")}");

        // The player and a little round them, wherever the picture has them (a cave's camera and a room's stand elsewhere)
        void Close(string name, int reach = 120)
        {
            var at = game.World.PlayerOnPicture * new Vector2(1920f, 1080f);
            ShotCrop(name + "_close", Math.Clamp((int)at.X - reach, 0, 1920 - 2 * reach), Math.Clamp((int)at.Y - 20 - reach, 0, 1080 - 2 * reach), reach * 2, reach * 2, 3);
        }
        void Tell(string name) => Console.WriteLine($"  {name}: {me.Mode} on the {me.Bike}{(me.FastGear ? ", top gear" : "")} at {me.GridX},{me.GridY} of {game.Map.Name}, facing {me.Facing}, hop {me.HopProgress:0.00}, height {me.HeightOn(game.Map):0.0}");
        void Both(string name) { Tell(name); Shot(name); Close(name); }
        void On(string map, int x, int y, Direction facing, BikeKind bike = BikeKind.Bicycle, bool fast = false)
        {
            me = game.Player;
            At(map, x, y, facing);
            me.Bike = bike;
            me.FastGear = fast;
            me.SetMode(TravelMode.Cycling);
            game.State = GameState.Overworld;
            game.LocationSign.Hide();
            Frames(20);
        }
        void Ride(string name, Direction way, int frames, int shots = 1, int every = 4)
        {
            game.Steering = (way, false);
            Frames(frames);
            for (int i = 0; i < shots; i++)
            {
                if (i > 0) Frames(every);
                Both(shots > 1 ? $"{name}_{i}" : name);
            }
            game.Steering = null;
            Frames(24);
        }
        var ways = new[] { Direction.Down, Direction.Right, Direction.Up, Direction.Left };

        void Sheet(string name, string type, string anim, int frames, BikeKind bike = BikeKind.Bicycle)
        {
            if (!Wanted(name)) return;
            const int z = 5;
            var rows = Raylib.GenImageColor(CharacterSprites.SpriteW * frames * z, CharacterSprites.SpriteH * 4 * z, new Color(150, 190, 130, 255));
            for (int facing = 0; facing < 4; facing++)
            {
                var row = CharacterSprites.Sheet(game.RenderContext, type, facing, Enum.Parse<SpriteAnim>(anim), frames, z, bike: bike);
                Raylib.ImageDraw(ref rows, row, new Rectangle(0, 0, row.Width, row.Height), new Rectangle(0, facing * CharacterSprites.SpriteH * z, row.Width, row.Height), Color.White);
                Raylib.UnloadImage(row);
            }
            Save(rows, name);
        }

        if (Part("sheets"))
        {
            Sheet("bk00_sheet_boy", "PLAYER", "Cycle", 8);
            Sheet("bk01_sheet_boy_low", "PLAYER", "CycleLow", 8);
            Sheet("bk02_sheet_boy_hop", "PLAYER", "CycleHop", 3);
            Sheet("bk03_sheet_girl", "DAWN", "Cycle", 8);
            Sheet("bk04_sheet_mach", "PLAYER", "CycleLow", 8, BikeKind.Mach);
            Sheet("bk05_sheet_acro", "DAWN", "Cycle", 8, BikeKind.Acro);
            Sheet("bk06_sheet_walk", "PLAYER", "Walk", 8);
            foreach (var (look, set, n) in new[] { (PlayerLook.Boy, "trail", 7), (PlayerLook.Girl, "city", 8) })
            {
                PlayerIdentity.Set(PlayerIdentity.Name, look);
                PlayerIdentity.SetOutfit(ClothingDatabase.SetsFor(look).First(s => s.Id == set).Outfit);
                Sheet($"bk0{n}_sheet_{set}", PlayerIdentity.Character, "Cycle", 8);
            }
            PlayerIdentity.Set(PlayerIdentity.Name, PlayerLook.Boy);
            PlayerIdentity.SetOutfit(null);
        }

        if (Part("sinnoh"))
        {
            for (int i = 0; i < 4; i++)
            {
                On("Sinnoh", 116, 888, ways[i]);
                Both($"bk1{i}_stood_{ways[i]}");
            }
            for (int i = 0; i < 4; i++)
            {
                On("Sinnoh", 116, 888, ways[i], fast: i % 2 == 1);
                Ride($"bk1{i + 4}_ridden_{ways[i]}", ways[i], 12, shots: 3);
            }
            var sinnoh = MapDatabase.Get("Sinnoh");
            if (Find(sinnoh, "route_201", (x, y) => sinnoh.GetGroundTile(x, y) == TileType.TallGrass && sinnoh.GetGroundTile(x, y + 1) == TileType.TallGrass && sinnoh.IsWalkable(x, y)) is { } grass)
            {
                On("Sinnoh", grass.X, grass.Y, Direction.Right);
                Both("bk19_tall_grass");
                On("Sinnoh", grass.X, grass.Y, Direction.Down);
                Both("bk19b_tall_grass_down");
            }
            engine.Settings.TimeOfDay = TimeOfDay.Night;
            engine.ApplySettings(window: false);
            On("Sinnoh", 116, 888, Direction.Right);
            Both("bk18_stood_night");
            engine.Settings.TimeOfDay = TimeOfDay.Day;
            engine.ApplySettings(window: false);
        }

        // The tile of a behaviour in an area nearest a spot, with the ground before it open
        (int X, int Y)? Find(Map map, string area, Func<int, int, bool> holds)
        {
            if (map.AreaBounds(area) is not { } b) return null;
            for (int y = b.Y; y < b.Y + b.Height; y++)
                for (int x = b.X; x < b.X + b.Width; x++)
                    if (map.AreaAt(x, y)?.Key == area && holds(x, y)) return (x, y);
            return null;
        }

        // Ridden east at the first tile that holds, from two tiles before it, shot through the jump
        void Jump(string before, string during, IEnumerable<Map> maps, Func<Map, int, int, bool> holds, BikeKind bike)
        {
            foreach (var m in maps)
                for (int y = 1; y < m.Height - 1; y++)
                    for (int x = 3; x < m.Width - 5; x++)
                    {
                        if (!holds(m, x, y)) continue;
                        game.Story.Set(FieldMoveRules.FlashFlag);
                        On(m.Name, x - 2, y, Direction.Right, bike, fast: true);
                        Both(before);
                        game.Steering = (Direction.Right, false);
                        int shot = 0;
                        for (int f = 0; f < 90 && shot < 4; f++)
                        {
                            Frames(1);
                            if (me.HopProgress > 0.12f + shot * 0.24f) Both($"{during}_{shot++}");
                        }
                        game.Steering = null;
                        Frames(20);
                        return;
                    }
            Console.WriteLine($"  !! nowhere for {during}");
        }

        if (Part("road"))
        {
            foreach (var who in MapDatabase.Get("Sinnoh").Everyone.Where(n => n.IsTrainer)) who.HasBattled = true;
            // The deck, ridden south; under it, ridden across
            var sinnoh = MapDatabase.Get("Sinnoh");
            var deck = Find(sinnoh, "route_206", (x, y) => sinnoh.DeckAt(x, y) is { } d && d - sinnoh.HeightAt(x, y) > 1.5f && sinnoh.DeckAt(x, y + 12) != null && sinnoh.DeckAt(x - 1, y) != null && sinnoh.DeckAt(x + 1, y) != null && y > 620);
            if (deck is { } d)
            {
                On("Sinnoh", d.X, d.Y, Direction.Down, fast: true);
                me.SetHeight(sinnoh.DeckAt(d.X, d.Y)!.Value);
                me.SetMode(TravelMode.Cycling);
                Frames(12);
                Both("bk20_cycling_road_stood");
                Ride("bk21_cycling_road", Direction.Down, 14, shots: 2);
            }
            else Console.WriteLine("  !! no deck on Route 206");
            // Under Route 205's footbridge, whose deck is two tiles over the grass
            On("Sinnoh", 205, 618, Direction.Right);
            Ride("bk22_under_the_bridge", Direction.Right, 4, shots: 4, every: 5);
            foreach (var (bx, way, n) in new[] { (207, Direction.Down, "a"), (207, Direction.Up, "b"), (205, Direction.Down, "c"), (205, Direction.Up, "d") })
            {
                On("Sinnoh", bx, 618, way);
                Both($"bk22{n}_under_{bx}_{way}");
            }
            // Over it
            On("Sinnoh", 207, 613, Direction.Down);
            Ride("bk23_over_the_bridge", Direction.Down, 22, shots: 2);
            // The gate house ridden through, and in at its door
            On("Route206CyclingRoadNorthGate", 7, 8, Direction.Up);
            Both("bk24_gate");
            Ride("bk25_gate_ridden", Direction.Down, 8, shots: 2);
            // A ramp jumped in top gear, wherever one with room before and past it is
            Jump("bk26_before_a_ramp", "bk27_ramp", MapDatabase.MapNames.Select(MapDatabase.Get).Where(m => m.Name != "Sinnoh"),
                (m, x, y) => m.BehaviourAt(x, y) == TileBehavior.BikeRampEast && m.IsWalkable(x - 1, y) && m.IsWalkable(x - 2, y) && m.IsWalkable(x + 3, y), BikeKind.Bicycle);
            // A ledge hopped down, seen from the front
            if (Find(sinnoh, "route_201", (x, y) => sinnoh.BehaviourAt(x, y) == TileBehavior.LedgeSouth && sinnoh.IsWalkable(x, y - 1) && sinnoh.IsWalkable(x, y + 1)) is { } ledge)
            {
                On("Sinnoh", ledge.X, ledge.Y - 1, Direction.Down);
                game.Steering = (Direction.Down, false);
                for (int f = 0, shot = 0; f < 60 && shot < 3; f++)
                {
                    Frames(1);
                    if (me.HopProgress > 0.1f + shot * 0.36f) Both($"bk27b_ledge_{shot++}");
                }
                game.Steering = null;
                Frames(20);
            }
            else Console.WriteLine("  !! no ledge on Route 201");
            // The Bicycle got on from the bag, as a player does, and off again
            At("Sinnoh", 116, 888, Direction.Right);
            game.Player.SetMode(TravelMode.OnFoot);
            var item = ItemDatabase.Get("Bicycle")!;
            game.Bag.AddItem(item, 1);
            game.UseFieldItem(item);
            Frames(6);
            Both("bk29c_got_on");
            game.UseFieldItem(item);
            Frames(6);
            Both("bk29d_got_off");
            // A puddle mirrors the rider, and water beside them
            foreach (string area in new[] { "route_212", "route_213", "pastoria_city", "route_212_south", "route_212_north" })
                if (Find(sinnoh, area, (x, y) => sinnoh.BehaviourAt(x, y) is TileBehavior.Puddle or TileBehavior.StillPuddle && sinnoh.BehaviourAt(x, y + 1) is TileBehavior.Puddle or TileBehavior.StillPuddle && sinnoh.IsWalkable(x, y)) is { } p)
                {
                    On("Sinnoh", p.X, p.Y, Direction.Right);
                    Both("bk28_puddle");
                    break;
                }
            On("Sinnoh", 116, 888, Direction.Right);
            var pond = Find(sinnoh, "twinleaf_town", (x, y) => sinnoh.IsWalkable(x, y) && sinnoh.IsDeepWater(x, y + 1) && sinnoh.IsDeepWater(x, y + 2));
            if (pond is { } w)
            {
                On("Sinnoh", w.X, w.Y, Direction.Right);
                Both("bk29_by_the_pond");
                On("Sinnoh", w.X, w.Y, Direction.Down);
                Both("bk29b_by_the_pond_down");
            }
        }

        if (Part("hoenn"))
        {
            var (map, x, y) = AreaSpot("route_117");
            foreach (var who in map.Everyone.Where(n => n.IsTrainer)) who.HasBattled = true;
            On(map.Name, x, y, Direction.Left, BikeKind.Mach);
            Both("bk30_mach_stood");
            Ride("bk31_mach_ridden", Direction.Left, 8, shots: 2);
            On(map.Name, x, y, Direction.Right, BikeKind.Acro);
            Both("bk32_acro_stood");
            Ride("bk33_acro_ridden", Direction.Right, 8, shots: 2);
            On(map.Name, x, y, Direction.Down, BikeKind.Acro);
            Both("bk34_acro_down");
            if (Find(map, "route_119", (rx, ry) => map.BehaviourAt(rx, ry) == TileBehavior.RailEastWest && map.BehaviourAt(rx + 1, ry) == TileBehavior.RailEastWest) is { } rail)
            {
                On(map.Name, rail.X, rail.Y, Direction.Right, BikeKind.Acro);
                Both("bk35_on_a_rail");
            }
            else Console.WriteLine("  !! no rail on Route 119");
        }

        void Grown(string prefix, string region, string key)
        {
            engine.NewGameRegion = region;
            engine.StartNewGame();
            game.State = GameState.Overworld;
            Frames(10);
            var (map, x, y) = AreaSpot(key);
            foreach (var who in map.Everyone.Where(n => n.IsTrainer)) who.HasBattled = true;
            Console.WriteLine($"  {region}: kit {engine.KitHere}, a script running {engine.ScriptRunning}");
            for (int i = 0; i < 4; i++)
            {
                On(map.Name, x, y, ways[i], fast: i == 1);
                Frames(20);
                Both($"{prefix}{i}_stood_{ways[i]}");
                Ride($"{prefix}{i + 4}_ridden_{ways[i]}", ways[i], 14, shots: 2);
            }
        }
        if (Part("kalos"))
        {
            Grown("bk4", RegionDatabase.Kalos, "aquacorde_town");
            // Past the live twelve: the impostor of rider and bicycle; and the girl
            FieldRigChoice.LiveCap = 0;
            foreach (var way in ways)
            {
                On(game.Map.Name, me.GridX, me.GridY, way, BikeKind.Mach);
                Both($"bk48_impostor_{way}");
            }
            FieldRigChoice.LiveCap = null;
            PlayerIdentity.Set(PlayerIdentity.Name, PlayerLook.Girl);
            foreach (var way in new[] { Direction.Right, Direction.Down })
            {
                On(game.Map.Name, me.GridX, me.GridY, way, BikeKind.Acro);
                Both($"bk49_girl_{way}");
            }
            On(game.Map.Name, me.GridX, me.GridY, Direction.Right, BikeKind.Mach);
            Ride("bk49_girl_mach", Direction.Right, 10);
            PlayerIdentity.Set(PlayerIdentity.Name, PlayerLook.Boy);
        }
        if (Part("alola")) Grown("bk5", RegionDatabase.Alola, "konikoni_city");
    }
}
