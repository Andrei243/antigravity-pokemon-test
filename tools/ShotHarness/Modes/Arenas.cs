partial class Harness
{
    // ---------------------------------------------------------------- arenas (plan 04 · G8)
    public void ArenasMode()
    {
        var renderer = game.BattleRenderer;
        void Arena(string name, BattleArena kind, PokemonType? theme = null, TreeStyle trees = TreeStyle.Round, bool lakeside = false, TimeOfDay time = TimeOfDay.Day,
            BattleWeather sky = BattleWeather.None, string? summit = null)
        {
            if (!Wanted(name)) return;
            engine.Settings.TimeOfDay = time;
            engine.ApplySettings(window: false);
            game.Map = MapDatabase.Get("Sinnoh");
            renderer.SetArena(kind, theme, trees, lakeside);
            // (the summit's stage is one of four: the map of it says which)
            if (summit != null) renderer.SetArena(MapDatabase.Get(summit), 31, 30);
            var foe = new Pokemon(PokemonDatabase.Get("Shinx")!, 5, new Random(2));
            // A battle's weather (plan 25 · Y1) comes in as the battle opens, as the field's does
            var b = sky == BattleWeather.None
                ? new BattleEngine(party, foe, inventory, pokedex)
                : new BattleEngine(new BattleSetup
                {
                    PlayerParty = party, Inventory = inventory, Pokedex = pokedex, WildPokemon = new List<Pokemon> { foe },
                    Conditions = new BattleConditions { Weather = sky }
                });
            game.Battle = b;
            game.State = GameState.Battle;
            Skip(2.2); Confirm(b); Skip(1.2); Confirm(b); Skip(0.8);
            Shot(name);
        }
        Arena("a01_grass", BattleArena.Grass);
        Arena("a02_grass_pines_lake", BattleArena.Grass, null, TreeStyle.Pine, true);
        Arena("a03_forest", BattleArena.Forest);
        Arena("a04_forest_night", BattleArena.Forest, time: TimeOfDay.Night);
        Arena("a05_cave", BattleArena.Cave);
        Arena("a06_water", BattleArena.Water);
        Arena("a07_water_twilight", BattleArena.Water, time: TimeOfDay.Twilight);
        Arena("a08_snow", BattleArena.Snow);
        Arena("a09_sand", BattleArena.Sand);
        Arena("a10_indoors", BattleArena.Indoors);
        Arena("a11_indoors_night", BattleArena.Indoors, time: TimeOfDay.Night);
        Arena("a12_grass_rain", BattleArena.Grass, sky: BattleWeather.Rain);
        Arena("a13_grass_harsh_sun", BattleArena.Grass, sky: BattleWeather.Sun);
        int g = 20;
        foreach (var type in new[] { PokemonType.Rock, PokemonType.Grass, PokemonType.Fighting, PokemonType.Water, PokemonType.Ghost, PokemonType.Steel, PokemonType.Ice, PokemonType.Electric })
            Arena($"a{g++}_gym_{type.ToString().ToLowerInvariant()}", BattleArena.Gym, type);
        int l = 30;
        foreach (var type in new PokemonType?[] { PokemonType.Bug, PokemonType.Ground, PokemonType.Fire, PokemonType.Psychic, null })
            Arena($"a{l++}_league_{type?.ToString().ToLowerInvariant() ?? "champion"}", BattleArena.League, type);
        // The sea floor's own stage (plan 21 · H5, part b), whose light ignores the clock
        Arena("a40_underwater", BattleArena.Underwater);
        Arena("a41_underwater_night", BattleArena.Underwater, time: TimeOfDay.Night);
        // A sky battle's stage (plan 14 · B2), by day and after dark
        Arena("a42_sky", BattleArena.Sky);
        Arena("a43_sky_night", BattleArena.Sky, time: TimeOfDay.Night);
        // Mt. Coronet's summit, the four of them
        Arena("a44_summit", BattleArena.Summit, summit: "SpearPillar");
        Arena("a45_summit_night", BattleArena.Summit, time: TimeOfDay.Night, summit: "SpearPillar");
        Arena("a46_summit_torn", BattleArena.Summit, summit: "SpearPillarDistorted");
        Arena("a47_summit_time", BattleArena.Summit, summit: "SpearPillarDialga");
        Arena("a48_summit_space", BattleArena.Summit, summit: "SpearPillarPalkia");
        Arena("a49_origin", BattleArena.Summit, summit: "HallOfOrigin");
        // The Distortion World's, whose light ignores the clock
        Arena("a50_distortion", BattleArena.Distortion);
        // The high places of Johto and Hoenn, and the lake under the Whirl Islands
        Arena("a51_bell_tower", BattleArena.Summit, summit: "BellTower_Roof");
        Arena("a52_bell_tower_dusk", BattleArena.Summit, time: TimeOfDay.Twilight, summit: "BellTower_Roof");
        Arena("a53_sky_pillar", BattleArena.Summit, summit: "SkyPillar_Top");
        Arena("a54_mount_silver", BattleArena.Summit, summit: "MtSilverCave_Summit");
        Arena("a55_mount_silver_night", BattleArena.Summit, time: TimeOfDay.Night, summit: "MtSilverCave_Summit");
        Arena("a56_lugia_cave", BattleArena.Summit, summit: "WhirlIslands_LugiaCave");
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
    }
}
