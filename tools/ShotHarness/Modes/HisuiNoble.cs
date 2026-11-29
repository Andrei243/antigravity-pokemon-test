using System;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

partial class Harness
{
    /// <summary>
    /// Hisui's styles, research and the Nobles (plan 23 · Z19; not part of <c>all</c>): the professor's word of Kleavor once
    /// the research has raised the rank (<c>wh19k</c>), the Grandtree Arena and its warden (<c>wh19m</c>), the Noble winding
    /// up with its line laid and charging (<c>wh20_noble_charge</c>, <c>wh20b</c>), a balm in flight (<c>wh20c</c>), the
    /// Noble stunned (<c>wh21_noble_stunned</c>), the battle its stun opens with the STYLE button armed on the move menu
    /// (<c>23f_battle_styles</c>, the agile style <c>23g</c>) and a strong move's line (<c>23h</c>), and Kleavor calmed
    /// (<c>wh22</c>). The player's dodges are placed by hand between frames; the fight is the engine's own, fed the Let's Go key.
    /// </summary>
    public void HisuiNobleMode()
    {
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        var story = game.Story;
        story.SetVar("VAR_HISUI_STORY", 9);
        story.Set("FLAG_HAS_POKEDEX");
        story.Set("FLAG_HISUI_SURVEY_CORPS");
        story.Set("FLAG_HISUI_MIRELANDS_OPEN");
        story.Set("FLAG_HISUI_CAMP_CRIMSON");
        game.Party.Members.Clear();
        var rowlet = new Pokemon(PokemonDatabase.Get("Rowlet")!, 34);
        // The moves a Rowlet learns first, mastered ten levels on (Models/Mastery.cs) and one it learns at 34, not yet
        rowlet.Moves.Clear();
        foreach (string move in new[] { "Leafage", "Tackle", "Astonish", "Leaf Blade" }) rowlet.Moves.Add(MoveDatabase.Create(move));
        game.Party.Add(rowlet);
        // Six species met and caught: the research's twelve points, rank 2
        foreach (string name in new[] { "Bidoof", "Starly", "Shinx", "Kricketot", "Ponyta", "Geodude" })
        {
            var sp = PokemonDatabase.Get(name)!;
            game.Pokedex.Research.Tell(sp, ResearchKind.Met);
            game.Pokedex.Research.Tell(sp, ResearchKind.Caught);
        }
        Console.WriteLine($"rank: {HisuiRank.Of(game.Pokedex.Research)} (score {HisuiRank.ScoreOf(game.Pokedex.Research)}); Rowlet's moves {string.Join(", ", rowlet.Moves.Select(m => m.Name))}");
        Frames(20);

        void ReadOn(string? shotAt = null, int at = -1, int most = 1500)
        {
            int line = 0;
            for (int i = 0; i < most && (engine.ScriptRunning || game.Dialogue.IsActive || game.State == GameState.Dialogue); i++)
            {
                if (engine.Choice.IsOpen) { Frames(6); engine.Choice.Confirm(); Frames(2); continue; }
                if (game.Dialogue.IsActive)
                {
                    game.Dialogue.FinishLine();
                    Frames(3);
                    if (shotAt != null && line == at) Shot(shotAt);
                    line++;
                    game.Dialogue.Advance();
                }
                Frames(2);
            }
        }

        // ---- The professor's word of the Noble, now the rank is 2
        At("ObsidianFieldlands", 45, 83, Direction.Up);
        game.LocationSign.Hide();
        Frames(10);
        game.Interact();
        Frames(4);
        ReadOn("wh19k_kleavor_word", 1);
        Console.WriteLine($"word: FLAG_HISUI_KLEAVOR_WORD {story.Has("FLAG_HISUI_KLEAVOR_WORD")}, objective {Objectives.Current(story, RegionDatabase.Hisui)?.Name}");

        // ---- The Grandtree Arena: the warden lets the player try
        At("ObsidianFieldlands", 18, 13, Direction.Up);
        game.LocationSign.Hide();
        Frames(30);
        Shot("wh19m_grandtree_arena");
        // The clearing from inside its mouth: the Grandtree behind Kleavor
        At("ObsidianFieldlands", 18, 10, Direction.Up);
        game.LocationSign.Hide();
        Frames(30);
        Shot("wh19n_grandtree_inside");
        // And from the clearing's north row, under the tree, for its crown
        At("ObsidianFieldlands", 22, 5, Direction.Up);
        game.LocationSign.Hide();
        Frames(30);
        Shot("wh19o_grandtree_crown");
        At("ObsidianFieldlands", 18, 13, Direction.Up);
        game.LocationSign.Hide();
        Frames(10);
        game.Interact();
        Frames(4);
        ReadOn();
        var fight = game.Noble;
        Console.WriteLine($"fight: {(fight == null ? "!! none began" : $"{fight.Species} at {fight.At}, clearing {fight.Arena}")}");
        if (fight == null) return;
        // The player steps into the clearing, a little aside
        var map = game.Map;
        void Stand(Vector2 at)
        {
            int x = (int)MathF.Round(at.X), y = (int)MathF.Round(at.Y);
            var d = fight.At - new Vector2(x, y);
            var facing = MathF.Abs(d.X) > MathF.Abs(d.Y) ? (d.X > 0 ? Direction.Right : Direction.Left) : (d.Y > 0 ? Direction.Down : Direction.Up);
            if (game.Player.GridX != x || game.Player.GridY != y || game.Player.Facing != facing) game.Place(map, x, y, facing);
        }
        void Press() { InputManager.Feed(ActionFrame.Press(GameAction.LetsGo)); Frames(1); InputManager.Feed(null); }
        var me = new Vector2(18, 9);
        Stand(me);
        bool shotWind = false, shotCharge = false, shotBalm = false, shotStun = false, shotStyles = false;
        float lastThrow = -9f;
        for (int frame = 0; frame < 60 * 240 && game.Noble != null; frame++)
        {
            var f = game.Noble!;
            // Step off its line while it winds up (never once a battle is asked for: the field is closing on it)
            if (f.BattleWanted || game.State != GameState.Overworld) Frames(1);
            else if (f.Phase == NoblePhase.Winding) { me = NobleFight.Dodge(f, me); Stand(me); }
            else Stand(me);
            if (!shotWind && f.Phase == NoblePhase.Winding && f.PhaseShare > 0.7f) { Shot("wh20_noble_charge"); shotWind = true; }
            if (!shotCharge && f.Phase == NoblePhase.Charging && f.PhaseShare > 0.4f) { Shot("wh20b_noble_charging"); shotCharge = true; }
            if (!shotBalm && f.Balm is { } b && f.Time > b.ThrownAt + 0.15f) { Shot("wh20c_noble_balm"); shotBalm = true; }
            if (f.BattleWanted || game.State != GameState.Overworld) { }
            else if (f.Phase == NoblePhase.Stunned)
            {
                if (!shotStun && f.PhaseShare > 0.1f) { Shot("wh21_noble_stunned"); shotStun = true; }
                if (f.PhaseShare > 0.15f) Press();
                else Frames(1);
            }
            else if (shotCharge && f.Phase is NoblePhase.Watching or NoblePhase.Recovering or NoblePhase.Winding && f.Time - lastThrow > NobleFight.ThrowGap + 0.05f && f.Balm == null)
            {
                lastThrow = f.Time;
                Press();
            }
            else Frames(1);

            if (game.State == GameState.Battle)
            {
                Console.WriteLine($"  battle: frenzy {f.Frenzy}, stunned at {f.Time:0.0}s, strikes {f.Strikes}");
                var battle = game.Battle;
                Skip(1.0);
                ToMainMenu(battle);
                if (!shotStyles)
                {
                    Shot("23e_noble_battle");
                    battle.SelectMainMenuOption(0);
                    Frames(4);
                    battle.ToggleStyle();
                    Frames(4);
                    Console.WriteLine($"  styles: offered {battle.StylesOffered}, armed {battle.StyleArmed}, moves {string.Join(", ", battle.PlayerPokemon!.Moves.Select(m => $"{m.Name}{(m.Mastered ? "*" : "")}"))}");
                    Shot("23f_battle_styles");
                    battle.ToggleStyle();
                    Frames(4);
                    Shot("23g_battle_styles_agile");
                    battle.ToggleStyle();
                    battle.ToggleStyle();
                    Frames(2);
                    int hurts = Math.Max(0, battle.PlayerPokemon.Moves.FindIndex(m => m.Mastered && m.Data.Category != MoveCategory.Status));
                    battle.SelectMove(hurts);
                    for (int i = 0; i < 30 && battle.CurrentMessage?.Contains("strength") != true; i++) { Skip(0.6); if (battle.CurrentMessage?.Contains("strength") != true) Confirm(battle); }
                    Skip(0.3);
                    Shot("23h_battle_strong_line");
                    shotStyles = true;
                }
                for (int guard = 0; guard < 400 && !battle.IsBattleOver; guard++)
                {
                    if (battle.HUD.MenuState == BattleMenuState.Main)
                    {
                        foreach (var slot in battle.Core.EnemySlots) if (slot.Pokemon is { } p) p.CurrentHP = Math.Min(p.CurrentHP, 1);
                        if (battle.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                        battle.PlayerPokemon!.CurrentHP = battle.PlayerPokemon.MaxHP;
                        battle.SelectMainMenuOption(0);
                        battle.SelectMove(Math.Max(0, battle.PlayerPokemon.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status)));
                    }
                    else Confirm(battle);
                    Skip(0.5);
                }
                for (int i = 0; i < 1500 && !FieldAgain(); i++) Frames(1);
                Frames(10);
                Console.WriteLine($"  after the battle: frenzy {game.Noble?.Frenzy}, phase {game.Noble?.Phase}");
                me = new Vector2(18, 9);
            }
            if (engine.ScriptRunning) break;
        }
        Console.WriteLine($"end: noble {(game.Noble == null ? "over" : "still on")}, script running {engine.ScriptRunning}, frenzy left {fight.Frenzy}, strikes {fight.Strikes}, balms {fight.BalmsLeft}, end {fight.End}");
        Frames(4);
        ReadOn("wh22_kleavor_calmed", 1);
        Frames(20);
        Shot("wh22b_arena_after");
        // Hisui's Town Map from the arena, the cursor on its block
        game.OpenTownMap(TownMapMode.Item);
        Frames(30);
        Shot("wh23_town_map_grandtree");
        game.State = GameState.Overworld;
        Console.WriteLine($"calmed: FLAG_HISUI_KLEAVOR_CALMED {story.Has("FLAG_HISUI_KLEAVOR_CALMED")}, Black Augurite {game.Bag.GetQuantity(ItemDatabase.Get("Black Augurite")!)}, objective {Objectives.Current(story, RegionDatabase.Hisui)?.Name}");
    }
}
