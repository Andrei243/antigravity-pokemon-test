using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle.Effects;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    // ---------------------------------------------------------------- bonding, the rest (plan 35's finish)

    // Reads whatever is said and answers each question by its words until the field is free (or `until` holds), shooting
    // the first line or question that holds a word asked for
    private void BondingRead(Func<bool>? until = null, IReadOnlyDictionary<string, string>? shots = null, params string[] answers)
    {
        var taken = new HashSet<string>();
        void Look(string line)
        {
            foreach (var (word, shot) in shots ?? new Dictionary<string, string>())
                if (line.Contains(word, StringComparison.OrdinalIgnoreCase) && taken.Add(shot)) { Frames(20); Shot(shot); Console.WriteLine($"{shot}: {line}"); }
        }
        Frames(2);
        for (int i = 0; i < 3000; i++)
        {
            if (until?.Invoke() == true) return;
            if (engine.Choice.IsOpen)
            {
                Frames(20);
                Look(string.Join(" | ", engine.Choice.Options));
                int pick = Math.Max(0, engine.Choice.Options.ToList().FindIndex(o => answers.Contains(o)));
                for (int k = 0; k < pick; k++) engine.Choice.Move(1);
                engine.Choice.Confirm();
            }
            else if (game.Dialogue.IsActive && !game.Dialogue.IsQuestion)
            {
                game.Dialogue.FinishLine();
                Look(game.Dialogue.CurrentLine);
                game.Dialogue.Advance();
            }
            else if (!engine.ScriptRunning && game.State == GameState.Overworld && until == null) return;
            Frames(1);
        }
        Console.WriteLine($"  !! still going: {game.State}, script {engine.ScriptRunning}");
    }

    private Pokemon BondingTeam(params string[] species)
    {
        game.State = GameState.Overworld;
        game.LocationSign.Hide();
        game.Party.Clear();
        foreach (string s in species) game.Party.Add(new Pokemon(PokemonDatabase.Get(s)!, 18, Gender.Male, Nature.Adamant, false) { Friendship = 90 });
        game.GiveIds();
        foreach (var p in game.Party.Members) { PokemonModels.Get(p.LookName); PokemonSprites.Request(p.LookName); }
        PokemonSprites.Flush(game.RenderContext);
        return game.Party.Members[0];
    }

    private CareScreen BondingCloseUp()
    {
        game.ChooseFromStartMenu(StartMenuChoice.Camp);
        Frames(10);
        game.Camp.AskToCare();
        Frames(24);
        return game.CareCloseUp;
    }

    private void BondingLeaveCare()
    {
        for (int i = 0; i < 6 && game.State != GameState.Overworld; i++)
        {
            if (game.State == GameState.Care) game.CareCloseUp.Cancel(); else game.Camp.Cancel();
            Frames(6);
        }
    }

    // The five moods, each looked at the same moment of its breath (bn11 to bn15), and the pointer's hand (bn16)
    private void BondingMoods()
    {
        var turtwig = BondingTeam("Turtwig");
        var care = BondingCloseUp();
        int n = 11;
        foreach (var (mood, name) in new[] { (-80, "glum"), (-35, "low"), (0, "calm"), (35, "cheerful"), (85, "elated") })
        {
            game.Care.Of(turtwig).Mood = mood;
            care.Open(turtwig, game.Care, game.CareDay, night: false);
            Frames(40);
            Shot($"bn{n++}_mood_{name}");
        }
        var at = ModernUi.CareAt(care.Layout.Liked);
        game.Point(new PointerFrame(at.X, at.Y, PointerButtons.Moved | PointerButtons.Inside, 0f));
        Frames(3);
        Shot("bn16_pointer_hand");
        Console.WriteLine($"pointer: hand {care.Hand}, liked {care.Layout.Liked}");
        BondingLeaveCare();
    }

    // The treats (bn20 to bn28): the confectioner's list, the baker's question and cake, the bag's treats, one used on the
    // team, and a liked and a disliked one eaten close up
    private void BondingTreats()
    {
        var turtwig = BondingTeam("Turtwig", "Starly");
        game.Money = Math.Max(game.Money, 20000);
        var store = MapDatabase.Get("VeilstoneStoreB1F");
        void Before(string script)
        {
            var who = store.Everyone.First(p => p.Script == script);
            var (dx, dy) = who.Facing switch { Direction.Up => (0, -1), Direction.Down => (0, 1), Direction.Left => (-1, 0), _ => (1, 0) };
            int x = who.GridX + dx, y = who.GridY + dy;
            if (store.BehaviourAt(x, y) == TileBehavior.Counter) { x += dx; y += dy; }
            At("VeilstoneStoreB1F", x, y, ScriptWay((x, y), (who.GridX, who.GridY)));
            Frames(20);
            game.Interact();
        }
        Before("TreatCounter");
        BondingRead(() => game.State == GameState.Shop, null, "YES");
        game.Shop.Confirm(game.Bag, game.Money, _ => { });
        Frames(30);
        Shot("bn20_treat_counter");
        for (int i = 0; i < 6 && game.State == GameState.Shop; i++) { game.Shop.Cancel(); Frames(8); }
        BondingRead();
        game.Bag.AddItem(ItemDatabase.Get("Cheri Berry")!, 5);
        Before("TreatBaker");
        BondingRead(null, new Dictionary<string, string> { ["CAKE OF ONE"] = "bn21_baker_asks", ["your berries made"] = "bn22_baker_gives" }, "A CAKE OF ONE FLAVOUR");
        foreach (var treat in Treats.All) game.Bag.AddItem(treat, 3);

        // The bag: the treats among its items, one used on a Pokémon that likes it (Adamant: spicy)
        game.ChooseFromStartMenu(StartMenuChoice.Bag);
        Frames(20);
        var bag = game.BagScreen;
        var items = game.Bag.GetPocketItems(ItemPocket.Items);
        bag.MoveCursor(items.FindIndex(s => s.Data == Treats.Of(Flavor.Spicy, 1)), items.Count);
        Frames(20);
        Shot("bn23_bag_treats");
        bag.MoveCursor(6, items.Count);
        Frames(20);
        Shot("bn24_bag_treats_baked");
        bag.MoveCursor(-6, items.Count);
        bag.Confirm(game.Bag, game.Party, _ => { });
        Frames(10);
        bag.Confirm(game.Bag, game.Party, _ => { });
        Frames(30);
        Shot("bn25_treat_for_whom");
        Console.WriteLine($"a treat used: friendship {turtwig.Friendship}");
        InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
        engine.Update(1f / 60f);
        InputManager.Feed(null);
        Frames(20);
        Shot("bn26_treat_used");
        Console.WriteLine($"  now {turtwig.Friendship}, full {CareRules.FullnessOn(game.Care.Of(turtwig), game.CareDay)}");
        for (int i = 0; i < 6 && game.State == GameState.BagMenu; i++) { if (bag.ChoosingFor != null) bag.CancelTarget(); else bag.Cancel(); Frames(6); }
        game.State = GameState.Overworld;

        var care = BondingCloseUp();
        care.ChooseTool(CareTool.Treat);
        care.Feed(Treats.Of(Flavor.Spicy, 2)!, game.Bag);
        Frames(30);
        Shot("bn27_liked_treat");
        care.Feed(Treats.Of(Flavor.Dry, 1)!, game.Bag);
        Frames(30);
        Shot("bn28_disliked_treat");
        BondingLeaveCare();
    }

    // The follower's words and bubbles (bn30 to bn36): cheerful after a win, glum with its back turned, by a lake, in snow, at night
    private void BondingFollower()
    {
        var turtwig = BondingTeam("Turtwig");
        turtwig.Friendship = 160;
        engine.Settings.Follower = true;
        void Step(Direction way)
        {
            engine.Steering = (way, false);
            for (int f = 0; f < 30 && !game.Player.IsMoving; f++) Frames(1);
            engine.Steering = null;
            for (int f = 0; f < 90 && (game.Player.IsMoving || game.Lead?.Moving == true); f++) Frames(1);
            Frames(2);
        }
        // Speaks to it until it says the line of this key (its words go by its steps), and shoots that
        void Says(string key, string shot)
        {
            string wanted = Text.Of(key, ("name", turtwig.DisplayName), ("place", game.Map.ShownNameAt(game.Player.GridX, game.Player.GridY)));
            for (int i = 0; i < 24; i++)
            {
                Step(i % 2 == 0 ? Direction.Left : Direction.Right);
                if (game.Lead is not { } lead) { Console.WriteLine($"  !! {shot}: nobody follows"); return; }
                // (beside the player, never behind their head)
                if (lead.Who.GridY != game.Player.GridY) continue;
                game.Player.Facing = ScriptWay((game.Player.GridX, game.Player.GridY), (lead.Who.GridX, lead.Who.GridY));
                Frames(2);
                game.TalkToTheLead();
                for (int f = 0; f < 200 && !game.Dialogue.IsActive; f++) Frames(1);
                game.Dialogue.FinishLine();
                bool said = game.Dialogue.CurrentLine == wanted;
                if (said) { Frames(8); Shot(shot); Console.WriteLine($"{shot}: \"{wanted}\", bubble shown, facing {lead.Who.Facing}"); }
                BondingRead();
                if (said) return;
            }
            Console.WriteLine($"  !! {shot} never said \"{wanted}\"");
        }
        // The nearest tile to a place that holds, with open ground either side of it to step on
        void StandWhere(string map, int x, int y, Func<Map, int, int, bool> holds)
        {
            var m = MapDatabase.Get(map);
            for (int r = 0; r < 200; r++)
                for (int dy = -r; dy <= r; dy++)
                    for (int dx = -r; dx <= r; dx++)
                    {
                        if (Math.Max(Math.Abs(dx), Math.Abs(dy)) != r || !m.InBounds(x + dx - 2, y + dy) || !m.InBounds(x + dx + 2, y + dy)) continue;
                        if (!m.IsWalkable(x + dx, y + dy) || !m.IsWalkable(x + dx - 1, y + dy) || !m.IsWalkable(x + dx - 2, y + dy) || !holds(m, x + dx, y + dy) || !holds(m, x + dx - 1, y + dy)) continue;
                        At(map, x + dx, y + dy, Direction.Down);
                        Frames(90);
                        return;
                    }
            Console.WriteLine($"  !! nowhere on {map}");
        }
        bool Water(Map m, int x, int y) => m.GetGroundTile(x, y - 1) == TileType.Water;

        At("Sinnoh", 112, 887, Direction.Right);
        Frames(30);
        for (int i = 0; i < 14; i++) { Step(Direction.Left); Step(Direction.Right); }
        game.Care.Of(turtwig).Mood = 50;
        game.NoteForTheLead(LeadFollower.Moment.Won);
        Frames(10);
        Shot("bn30_bubble_after_a_win");
        Says("followerTalk.mood.Cheerful", "bn31_cheerful");
        game.Care.Of(turtwig).Mood = -80;
        Says("followerTalk.mood.Glum", "bn32_glum_turned_away");
        game.Care.Of(turtwig).Mood = 0;
        var lake = MapDatabase.Get("LakeVerity");
        StandWhere("LakeVerity", lake.Width / 2, lake.Height - 12, Water);
        Says("followerTalk.place.Water", "bn33_by_the_lake");
        var snow = SpawnLocations.All.First(s => s.Area == "snowpoint_city");
        StandWhere("Sinnoh", snow.X, snow.Y, (m, x, y) => m.GetGroundTile(x, y) is TileType.Snow && !Water(m, x, y));
        Says("followerTalk.place.Snow", "bn34_in_snow");
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        At("Sinnoh", 112, 887, Direction.Right);
        Frames(60);
        Says("followerTalk.place.Night", "bn35_at_night");
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        engine.Settings.Follower = false;
        Frames(4);
    }

    // The pasture's Pokémon spoken to (bn47 to bn51), and Kanto's and Hoenn's own PCs and pastures (bn52 to bn55)
    private void BondingMembers()
    {
        BondingTeam("Turtwig");
        string[] kinds = { "Bidoof", "Starly", "Shinx", "Budew", "Buneary", "Pachirisu" };
        for (int i = 0; i < PcBoxes.BoxSize; i++)
            game.Boxes.Boxes[0].Slots[i] = new Pokemon(PokemonDatabase.Get(kinds[i % kinds.Length])!, 8 + i % 7) { Friendship = 90 };
        game.Boxes.CurrentBox = 0;
        game.GiveIds();
        foreach (string k in kinds) PokemonModels.Request(k);
        FieldSprites.Patient = true;
        void EnterFrom(string map, int x, int y)
        {
            At(map, x, y, Direction.Up);
            Frames(30);
            game.Pasture("enter");
            for (int i = 0; i < 300 && !Pasture.IsPasture(game.Map.Name); i++) Frames(1);
            Frames(90);
        }
        // Beside a body of the herd, facing it, so that the player's head hides nothing
        bool StandBeside(NPC body)
        {
            foreach (var (dx, way) in new[] { (-1, Direction.Right), (1, Direction.Left) })
            {
                if (!game.Map.IsWalkable(body.GridX + dx, body.GridY) || game.Map.GetNpcAt(body.GridX + dx, body.GridY) != null) continue;
                game.Place(game.Map, body.GridX + dx, body.GridY, way);
                Frames(20);
                return true;
            }
            return false;
        }
        EnterFrom("JubilifePokemonCenter", 12, 4);
        var holding = game.Herd.FirstOrDefault(h => Pasture.FindOf(game.CareDay, h.Value.Id, RegionDatabase.Sinnoh) != null);
        if (holding.Value is { } finder)
        {
            game.Care.Of(finder).Mood = 40;
            StandBeside(game.Map.NPCs.Single(n => n.Id == holding.Key));
            game.Interact();
            BondingRead(null, new Dictionary<string, string> { [" looks "] = "bn47_member_mood", ["was holding"] = "bn48_member_find", ["TAKE ALONG"] = "bn49_member_asks", ["gentle pat"] = "bn50_member_petted" }, "PET");
        }
        else Console.WriteLine("  !! nobody of the box holds anything today");
        var other = game.Herd.First(h => h.Key != holding.Key);
        StandBeside(game.Map.NPCs.Single(n => n.Id == other.Key));
        game.Interact();
        BondingRead(null, new Dictionary<string, string> { ["joined"] = "bn51_member_taken_along" }, "TAKE ALONG");
        Console.WriteLine($"taken along: team {game.Party.Count}, herd {game.Herd.Count}, in the boxes {game.Boxes.All.Contains(other.Value)}");
        game.Pasture("leave");
        for (int i = 0; i < 300 && Pasture.IsPasture(game.Map.Name); i++) Frames(1);
        Frames(30);
        int n = 52;
        foreach (var (region, center) in new[] { ("kanto", "ViridianCity_PokemonCenter_1F"), ("hoenn", "OldaleTown_PokemonCenter_1F") })
        {
            var room = MapDatabase.Get(center);
            var pc = room.TileScripts.First(t => t.Value == "PC").Key;
            At(center, pc.Item1, pc.Item2 + 1, Direction.Up);
            Frames(60);
            game.Interact();
            BondingRead(() => Pasture.IsPasture(game.Map.Name), new Dictionary<string, string> { ["GO TO THE PASTURE"] = $"bn{n++}_{region}_pc" }, "GO TO THE PASTURE");
            Frames(90);
            game.Place(game.Map, 13, 12, Direction.Up);
            Frames(60);
            Shot($"bn{n++}_{region}_pasture");
            Console.WriteLine($"{region}: on {game.Map.Name}, herd {game.Herd.Count}");
            game.Pasture("leave");
            for (int i = 0; i < 300 && Pasture.IsPasture(game.Map.Name); i++) Frames(1);
            Frames(30);
        }
    }

    // The jobs at the pasture (bn60 to bn66): the board's nursery and cave, the basket and the cart, the pickers and the
    // bathers, an Egg about to hatch and hatching from the board, and the cave's finds
    private void BondingJobs()
    {
        BondingTeam("Turtwig");
        var fixedAt = WallClock.Fixed;
        FieldSprites.Patient = true;
        foreach (var job in game.JobBoard.Jobs.ToList()) game.JobBoard.Collect(job, job.Ends, new Random(1), out _);
        foreach (var box in game.Boxes.Boxes) Array.Clear(box.Slots);
        var egg = new Pokemon(PokemonDatabase.Get("Togepi")!, 1) { IsEgg = true };
        egg.EggCycles = 40;
        var away = new (Pokemon P, JobKind Kind, int Hours)[]
        {
            (egg, JobKind.Nursery, 8),
            (new Pokemon(PokemonDatabase.Get("Geodude")!, 14), JobKind.Cave, 8),
            (new Pokemon(PokemonDatabase.Get("Bidoof")!, 14), JobKind.Orchard, 8),
            (new Pokemon(PokemonDatabase.Get("Budew")!, 12), JobKind.Orchard, 8),
            (new Pokemon(PokemonDatabase.Get("Buizel")!, 14), JobKind.HotSpring, 8),
            (new Pokemon(PokemonDatabase.Get("Psyduck")!, 14), JobKind.HotSpring, 8)
        };
        foreach (var (p, kind, hours) in away)
        {
            p.Nickname ??= "";
            PokemonModels.Get(p.LookName);
            PokemonSprites.Request(p.LookName);
            game.JobBoard.Post(p, kind, hours, WallClock.UtcNow);
        }
        PokemonSprites.Flush(game.RenderContext);
        At("JubilifePokemonCenter", 12, 4, Direction.Up);
        Frames(20);
        game.Pasture("enter");
        for (int i = 0; i < 300 && !Pasture.IsPasture(game.Map.Name); i++) Frames(1);
        Frames(90);
        void Read(int x, int y, Direction way, string word, string shot)
        {
            game.Place(game.Map, x, y, way);
            Frames(40);
            game.Interact();
            BondingRead(null, new Dictionary<string, string> { [word] = shot });
        }
        Read(Pasture.BasketX - 1, Pasture.BasketY, Direction.Right, "basket", "bn60_nursery_basket");
        Read(Pasture.CartX + 1, Pasture.CartY, Direction.Left, "digging", "bn61_cave_cart");
        game.Place(game.Map, 7, 11, Direction.Up);
        Frames(40);
        Shot("bn62_pickers_and_bathers");
        WallClock.Fixed = fixedAt!.Value.AddHours(3);
        var now = WallClock.UtcNow;
        game.OpenJobs();
        Frames(20);
        Shot("bn63_board_nursery");
        game.Jobs.Move(1);
        Frames(10);
        Shot("bn64_board_cave");
        WallClock.Fixed = fixedAt.Value.AddHours(9);
        now = WallClock.UtcNow;
        game.Jobs.Confirm(now);
        Frames(20);
        Shot("bn65_cave_finds");
        game.Jobs.Confirm(now);
        Frames(6);
        while (game.JobBoard.Jobs[Math.Min(game.Jobs.Cursor, game.JobBoard.Jobs.Count - 1)].Kind != JobKind.Nursery) game.Jobs.Move(-1);
        game.Jobs.Confirm(now);
        Frames(20);
        Shot("bn66_egg_ready");
        game.Jobs.Confirm(now);
        for (int i = 0; i < 600 && game.State != GameState.Hatch; i++) Frames(1);
        Skip(3.0);
        Shot("bn67_egg_hatching");
        Console.WriteLine($"the nursery's Egg: {game.State}, {egg.EggCycles} cycles as it went in");
        for (int i = 0; i < 4000 && game.State != GameState.Overworld; i++)
        {
            InputManager.Feed(i % 30 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            engine.Update(1f / 60f);
        }
        InputManager.Feed(null);
        WallClock.Fixed = fixedAt;
        game.Pasture("leave");
        for (int i = 0; i < 300 && Pasture.IsPasture(game.Map.Name); i++) Frames(1);
        Frames(30);
    }

    // The Stroll Counter's ends (bn76 to bn79): the president's gift, the courses of every region, the PC taking the rider
    // and what it met
    private void BondingStrollEnds()
    {
        BondingTeam("Turtwig");
        if (ItemDatabase.Get(StrollCounter.Item) is { } counter && game.Bag.GetQuantity(counter) > 0) game.Bag.RemoveItem(counter, game.Bag.GetQuantity(counter));
        game.Story.Unset(StrollCounter.GivenFlag);
        game.Story.Set("SinnohHallOfFame");
        game.Story.SetBadges(RegionDatabase.Sinnoh, 0xFF);
        foreach (var app in new[] { PoketchApp.MemoPad, PoketchApp.MarkingMap, PoketchApp.LinkSearcher, PoketchApp.MoveTester }) game.Poketch.Register(app);
        var shop = MapDatabase.Get("PoketchCompany");
        var president = shop.Everyone.First(p => p.Script == "President");
        At("PoketchCompany", president.GridX - 1, president.GridY, Direction.Right);
        if (!shop.IsWalkable(president.GridX - 1, president.GridY)) At("PoketchCompany", president.GridX, president.GridY + 1, Direction.Up);
        Frames(30);
        game.Interact();
        BondingRead(null, new Dictionary<string, string> { ["newest device"] = "bn76_president", ["comes along on every step"] = "bn77_president_gift" });
        Console.WriteLine($"the counter: {game.Bag.GetQuantity(ItemDatabase.Get(StrollCounter.Item)!)} in the bag, flag {game.Story.Has(StrollCounter.GivenFlag)}");

        var save = game.Stroll;
        save.Pokemon = null;
        save.Caught.Clear();
        save.Found.Clear();
        StrollCounter.Put(save, new Pokemon(PokemonDatabase.Get("Shinx")!, 13), "kalos_heights");
        save.Course = "kalos_heights";
        save.StridesEver = 900;
        for (int i = 0; i < 20 * 120; i++) StrollCounter.Step(save);
        var entered = RegionDatabase.All.Where(r => !r.Side && !r.IsHub).Select(r => r.Id).ToHashSet();
        game.StrollScreen.Open(save, null, 1, entered.Contains, _ => null);
        game.State = GameState.StrollCounter;
        game.StrollScreen.Move(0, 1);
        game.StrollScreen.Move(0, 1);
        game.StrollScreen.Confirm();
        Frames(30);
        Shot("bn78_stroll_courses");
        game.StrollScreen.Cancel();
        game.StrollScreen.Cancel();
        Frames(6);
        game.State = GameState.Overworld;

        // What it met and found, brought to a PC
        for (uint trainer = 1; save.Caught.Count == 0 && trainer < 200; trainer++)
        {
            save.Sparks = 500;
            var meet = StrollCounter.BeginMeet(save, null, trainer)!;
            while (meet.End == StrollMeetEnd.Going) meet.Play(meet.WildHearts > 0 ? StrollMove.Strike : StrollMove.Catch);
            StrollCounter.EndMeet(save, meet, trainer, l => l, null, GameClock.Today);
        }
        save.Found.Add("Great Ball");
        At("JubilifePokemonCenter", 12, 4, Direction.Up);
        Frames(20);
        game.Interact();
        BondingRead(null, new Dictionary<string, string> { ["came back from its stroll"] = "bn79_stroll_back", ["went into the boxes too"] = "bn79b_stroll_catch_boxed" }, "STROLL COUNTER", "NO");
        Console.WriteLine($"in the boxes: {string.Join(", ", game.Boxes.All.Select(p => $"{p.Species.Name} ({p.Region})"))}");
    }

    // Playing with it (bn80 to bn89): the choice, the toss thrown, watched, in reach, caught, missed and done, the picture
    // scrambled, half done and whole
    private void BondingPlay()
    {
        var turtwig = BondingTeam("Turtwig");
        var care = BondingCloseUp();
        care.ChooseTool(CareTool.Play);
        care.Hold();
        Frames(10);
        Shot("bn80_play_choice");
        care.ConfirmPlay();
        var toss = care.Toss!;
        bool caught = false, missed = false, fell = false, reach = false;
        for (int round = 0; round < 8 && !(caught && missed && fell); round++)
        {
            for (int f = 0; f < 2400 && !care.RoundOver; f++)
            {
                if (toss.Phase == TossPhase.Ready) { care.ConfirmPlay(); Frames(12); if (round == 0 && toss.Throw == 0) Shot("bn81_toss_thrown"); }
                if (toss.InReach && !reach) { reach = true; Shot("bn82_toss_in_reach"); }
                if (toss.InReach && !caught) care.ConfirmPlay();
                if (toss.Phase == TossPhase.Told && toss.Age > 0.2f)
                {
                    if (toss.Last == TossEnd.Caught && !caught) { caught = true; Shot("bn83_toss_caught"); }
                    if (toss.Last == TossEnd.Missed && !missed) { missed = true; Shot("bn84_toss_missed"); }
                    if (toss.Last == TossEnd.ItMissed && !fell) { fell = true; Shot("bn85_toss_it_missed"); }
                }
                Frames(1);
            }
            if (round == 0) { Frames(20); Shot("bn86_toss_done"); }
            care.BeginRound(CarePlay.Toss);
            toss = care.Toss!;
        }
        Console.WriteLine($"toss: friendship {turtwig.Friendship}, mood {game.Care.Of(turtwig).Mood}, day {game.Care.Of(turtwig).PlayDay}");
        care.BeginRound(CarePlay.Picture);
        Frames(10);
        Shot("bn87_picture_mixed");
        var way = care.Puzzle!.WayHome();
        for (int i = 0; i < way.Count; i++)
        {
            care.SlidePiece(way[i]);
            Frames(2);
            if (i == Math.Max(0, way.Count - 5)) { Frames(6); Shot("bn88_picture_half_done"); }
        }
        Frames(30);
        Shot("bn89_picture_whole");
        Console.WriteLine($"picture: whole {care.Puzzle!.IsWhole} in {care.Puzzle.Moves}, friendship {turtwig.Friendship}, note \"{care.Note}\"");
        // The next day's play counts again
        int before = turtwig.Friendship;
        care.Open(turtwig, game.Care, game.CareDay + 1, night: false);
        care.BeginRound(CarePlay.Picture);
        foreach (int place in care.Puzzle!.WayHome()) care.SlidePiece(place);
        Console.WriteLine($"the next day: friendship {before} to {turtwig.Friendship}");
        BondingLeaveCare();
    }
}
