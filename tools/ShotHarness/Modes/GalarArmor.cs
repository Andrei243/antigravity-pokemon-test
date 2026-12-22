using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    /// <summary>
    /// The Isle of Armor's story (plan 33 · GL8, its second session; <c>GALAR_FROM=armor</c> alone, not part of <c>all</c>): the
    /// first trial's Slowpoke, the tunnel's mushrooms, a den, twigs and the weaver, the nest, the jetty walked and Zarude
    /// (<c>gj00</c> to <c>gj12</c>), the dojo with its cub, its PC, Hyde and his machine and the uniform (<c>gj20</c> to
    /// <c>gj24</c>), the two towers' halls (<c>gj30</c> to <c>gj35</c>), Kubfu's battle there, the evolution at the top
    /// (<c>gj36</c> on), and Galar's Town Map, Fly's choice and the Pokédex's AREA page with the isle (<c>gj50</c> on).
    /// </summary>
    void GalarArmor()
    {
        var isle = engine.OpenMapNamed("IsleOfArmor");
        if (isle == null) { Console.WriteLine("!! no open map called IsleOfArmor"); return; }
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        game.OpenWeather = FieldWeather.Clear;
        game.Story.Set("GalarHallOfFame");
        game.Story.SetVar("VAR_GALAR_VERSION", 1);
        game.Story.SetVar("VAR_GALAR_ARMOR", 4);
        void Stand(string shot, double x, double z, double yaw, double top = 200, double bottom = -20)
        {
            if (!Wanted(shot)) return;
            if (DryGroundNear(isle, x, z, top, bottom) is not { } at) { Console.WriteLine($"!! {shot}: no dry ground near ({x}, {z})"); return; }
            PutInLab(isle, at, yaw, yaw);
            game.LocationSign.Hide();
            Frames(40);
            Shot(shot);
            TellOpenShot(shot);
        }

        foreach (int n in new[] { 1, 2, 3 }) game.Story.Set($"FLAG_GALAR_ARMOR_SLOWPOKE_{n}A");
        Stand("gj00_slowpoke_west", -12, 79, 180);
        Stand("gj01_slowpoke_in_the_yard", -42, 100, 180);
        Stand("gj02_the_mushrooms", 104, 80, 200, 6, 0);
        Stand("gj03_a_mushroom_near", 103, 78.4, 180, 6, 0);
        Stand("gj04_twigs", 84, 9, 180);
        Stand("gj05_the_weaver", 97.5, 25, 90);
        game.Story.Set("FLAG_GALAR_ZARUDE_IN_FOREST");
        Stand("gj06_zarude", 131, -2, 90);
        Stand("gj07_the_nest", -140, 139, 315);
        Stand("gj08_the_jetty", -12, 104, 0);
        if (Wanted("gj09_on_the_jetty"))
        {
            // walked out along it: the feet on its deck, not in the sea under it
            PutInLab(isle, OnLabGround(isle, -12, 107, 200, -200), 0, 0);
            game.LocationSign.Hide();
            for (int f = 0; f < 60 * 5; f++) { InputManager.Feed(ActionFrame.Stick(0, 127)); Frames(1); }
            InputManager.Feed(null);
            Frames(20);
            Shot("gj09_on_the_jetty");
            TellOpenShot("gj09_on_the_jetty");
        }
        Stand("gj10_a_den_in_the_field", 34, 80, 180);

        // ---------------------------------------------------------------- the rooms
        void Room(string shot, string map, int x, int y, Direction facing)
        {
            if (!Wanted(shot)) return;
            At(map, x, y, facing);
            Frames(40);
            game.LocationSign.Hide();
            Frames(10);
            Shot(shot);
        }
        foreach (string flag in new[] { "FLAG_GALAR_MUSTARD_IN_DOJO", "FLAG_GALAR_KLARA_AT_DOJO", "FLAG_GALAR_KUBFU_IN_DOJO", "FLAG_GALAR_DOJO_PC" }) game.Story.Set(flag);
        Room("gj20_the_dojo_and_the_cub", "MasterDojo", 8, 9, Direction.Up);
        Room("gj21_hyde_and_his_machine", "MasterDojo", 4, 12, Direction.Left);
        Room("gj22_the_mushroom_bed", "MasterDojo", 14, 13, Direction.Up);
        if (Wanted("gj23_the_uniform"))
        {
            foreach (string id in new[] { "isle_dojo_top", "isle_dojo_trousers" }) game.Wardrobe.Give(id);
            var before = PlayerIdentity.Outfit;
            PlayerIdentity.SetOutfit(before with { Top = "isle_dojo_top", Bottoms = "isle_dojo_trousers" });
            Room("gj23_the_uniform", "MasterDojo", 8, 10, Direction.Down);
            PlayerIdentity.SetOutfit(before);
        }
        foreach (string tower in new[] { "Darkness", "Waters" })
        {
            string room = "TowerOf" + tower, prefix = tower == "Darkness" ? "gj30_darkness" : "gj31_waters";
            void Floor(int n)
            {
                for (int k = 1; k <= 5; k++) game.Story.Unset($"FLAG_GALAR_TOWER_FLOOR_{k}");
                game.Story.Set($"FLAG_GALAR_TOWER_FLOOR_{n}");
            }
            game.Story.Set($"FLAG_GALAR_ARMOR_{tower.ToUpperInvariant()}_OPEN");
            Floor(1);
            Room(prefix + "_floor1", room, 6, 11, Direction.Up);
            Floor(5);
            Room(prefix + "_top", room, 6, 8, Direction.Up);
        }

        // ---------------------------------------------------------------- the top of the tower, played
        if (Wanted("gj36_kubfu_alone") || Wanted("gj37_the_scroll") || Wanted("gj38_evolving") || Wanted("gj39_urshifu"))
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            var cub = new Pokemon(PokemonDatabase.Get("Kubfu")!, 60);
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Rillaboom")!, 66));
            game.Party.Add(cub);
            Frames(10);
            game.Story.Set("GalarHallOfFame");
            game.Story.SetVar("VAR_GALAR_VERSION", 1);
            game.Story.SetVar("VAR_GALAR_ARMOR", 10);
            game.Story.Set("FLAG_GALAR_ARMOR_WATERS_OPEN");
            game.Story.Set("FLAG_GALAR_TOWER_FLOOR_5");
            At("TowerOfWaters", 6, 5, Direction.Up);
            Frames(30);
            game.LocationSign.Hide();
            game.Interact();
            if (!engine.ScriptRunning) Console.WriteLine("  !! nobody answered at the top of the tower");
            void Read(Func<bool> until, int most)
            {
                for (int n = 0; n < most && !until(); n++)
                {
                    if (game.State == GameState.Dialogue) { InputManager.Feed(ActionFrame.Press(GameAction.Confirm)); Frames(1); InputManager.Feed(null); }
                    Frames(12);
                }
            }
            Read(() => game.State == GameState.Battle, 200);
            if (game.State != GameState.Battle) Console.WriteLine($"  !! no battle: {game.State}");
            else
            {
                ToMainMenu(game.Battle!);
                Shot("gj36_kubfu_alone");
                Console.WriteLine($"  gj36: {game.Battle!.PlayerPokemon?.DisplayName} against {game.Battle.EnemyPokemon?.DisplayName}, the bag closed: {game.Battle.BagClosed}");
                var fight = game.Battle!;
                for (int guard = 0; guard < 400 && game.State == GameState.Battle && !fight.IsBattleOver; guard++)
                {
                    if (fight.HUD.MenuState == PokemonPlatinumEngine.Battle.BattleMenuState.Main)
                    {
                        if (fight.EnemyPokemon is { } foe) { foe.CurrentHP = Math.Min(foe.CurrentHP, 1); foreach (var move in foe.Moves) move.CurrentPP = 0; }
                        if (fight.PlayerPokemon is { } mine) mine.CurrentHP = mine.MaxHP;
                        fight.SelectMainMenuOption(0);
                        fight.SelectMove(Math.Max(0, fight.PlayerPokemon!.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status)));
                    }
                    else Confirm(fight);
                    Skip(0.5);
                }
                for (int i = 0; i < 1500 && !FieldAgain() && game.State != GameState.Dialogue; i++) Frames(1);
            }
            Read(() => game.Bag.GetQuantity(ItemDatabase.Get("Scroll of Waters")!) > 0 && game.State == GameState.Dialogue, 300);
            Frames(120);
            Shot("gj37_the_scroll");
            Read(() => game.State == GameState.Evolution, 200);
            if (game.State != GameState.Evolution) Console.WriteLine($"  !! no evolution: {game.State}");
            Frames(60 * 5);
            Shot("gj38_evolving");
            for (int n = 0; n < 400 && game.State != GameState.Dialogue; n++) { InputManager.Feed(ActionFrame.Press(GameAction.Confirm)); Frames(1); InputManager.Feed(null); Frames(20); }
            Frames(120);
            Shot("gj39_urshifu");
            Console.WriteLine($"  gj39: {string.Join(", ", game.Party.Members.Select(p => p.ModelName))}; {game.Dialogue.CurrentLine}; story {game.Story.Var("VAR_GALAR_ARMOR")}, style {game.Story.Var("VAR_GALAR_ARMOR_STYLE")}");
        }

        // ---------------------------------------------------------------- the maps
        var galar = RegionDatabase.Get(RegionDatabase.Galar)!;
        foreach (var town in SpawnLocations.In(RegionDatabase.Galar)) game.Story.Set(town.ArrivalFlag);
        game.Story.Set("FLAG_GALAR_ISLE_POKEDEX");
        if (Wanted("gj50_town_map_isle") || Wanted("gj51_fly"))
        {
            PutInLab(isle, isle.Marker("armor_station_door")!.Pos, 180, 180);
            Frames(10);
            game.OpenTownMap(TownMapMode.Item);
            Frames(30);
            Shot("gj50_town_map_isle");
            Console.WriteLine($"  gj50: the player's cell {game.TownMapScreen.State?.Here}, {game.TownMapScreen.State?.Region.Region}");
            game.TownMapScreen.ToggleZoom();
            Frames(20);
            Shot("gj50b_town_map_isle_zoomed");
            game.TownMapScreen.Cancel(); Frames(4);
            game.State = GameState.Overworld;
            game.OpenTownMap(TownMapMode.Fly);
            Frames(30);
            Shot("gj51_fly");
            game.TownMapScreen.Cancel(); Frames(4);
            game.State = GameState.Overworld;
        }
        if (Wanted("gj52_area_page"))
        {
            var dex = game.Pokedex;
            dex.Enter(galar);
            dex.EnterLater(galar, game.Story.Has);
            foreach (string caught in new[] { "Slowpoke", "Buneary", "Mienfoo", "Kubfu" }) dex.RegisterCaught(PokemonDatabase.Get(caught)!.DexNumber);
            foreach (int seen in dex.SeenSpecies) PokemonSprites.Request(PokemonDatabase.GetByDex(seen)!.Name);
            PokemonSprites.Flush(game.RenderContext);
            game.State = GameState.PokedexMenu;
            var screen = game.PokedexScreen;
            screen.Open(dex, game.World.Portrait(PlayerIdentity.Character), galar);
            for (int i = 0; i < 12 && screen.Mode != "isle-of-armor"; i++) { screen.OpenSearch(); screen.Sideways(1); screen.Search(); }
            Frames(20);
            Shot("gj52_isle_pokedex");
            Console.WriteLine($"  gj52: the Pokédex lists {screen.Mode}, {screen.Rows.Count} rows, its area page draws {screen.AreaRegion.Id}");
            screen.SelectedIndex = screen.Rows.ToList().FindIndex(r => r.Species.Name == "Mienfoo");
            screen.Confirm();
            while (screen.Page != PokedexPage.Area) screen.Sideways(1);
            Frames(20);
            Shot("gj52_area_page");
            screen.Cancel();
            game.State = GameState.Overworld;
        }
        game.OpenWeather = null;
    }
}
