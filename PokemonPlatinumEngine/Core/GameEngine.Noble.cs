using System;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// A frenzied Noble's fight in the field (plan 23 · Z19; <c>docs/mechanics/rulings.md</c>, "The Nobles"): a script's
/// <c>noble "Kleavor"</c> begins it with the Noble of that species standing in the place, which becomes the fight's body
/// (<see cref="NobleFight"/> moves it, a tile and the steps between). The field stays the player's: they walk, and the
/// Let's Go key throws a balm, or, while the Noble is stunned, sends the team's first Pokémon to battle it (a staged wild
/// battle that can't be run from: no catch, no EXP). The fight is over when it is calmed, when it drives the player back,
/// when the balms are spent, or when the player leaves its clearing; the first three run the place's <c>Calmed</c> or
/// <c>DrivenBack</c>, the last puts the Noble back where it stood with a word.
/// </summary>
public partial class GameEngine
{
    /// <summary>The scripts a Noble's fight ends with, in the place's own file (<see cref="NobleFight.CalmedScript"/>).</summary>
    public const string NobleCalmedScript = NobleFight.CalmedScript, NobleDrivenBackScript = NobleFight.DrivenBackScript;

    /// <summary>The level a Noble is battled at while it is stunned, in Hisui's own levels (ours: Kleavor's, the Fieldlands' Noble), mapped by <c>LevelHere</c>.</summary>
    public const int NobleLevel = NobleFight.Level;

    /// <summary>
    /// The Pokémon a stunned Noble is battled as (plan 23 · Z20): its species, or the form its body stands as, at its own
    /// level (<see cref="NobleFight.Levels"/>, or <see cref="NobleLevel"/>), mapped by <paramref name="levelHere"/>.
    /// </summary>
    internal static Pokemon? NobleFoe(string speciesOrForm, Func<int, int> levelHere)
    {
        int level = levelHere(NobleFight.Levels.TryGetValue(speciesOrForm, out int own) ? own : NobleLevel);
        if (PokemonDatabase.Get(speciesOrForm) is { } species) return new Pokemon(species, level);
        return PokemonDatabase.SpeciesOfForm(speciesOrForm) is { } of ? Pokemon.InForm(of, speciesOrForm, level) : null;
    }

    private NobleFight? noble;
    private NPC? nobleBody;
    private string? nobleArea;
    private Overworld.Map? nobleMap;

    /// <summary>How far outside its clearing the player may go before the fight is put down, in tiles.</summary>
    public const int NobleLeash = 3;
    private (int X, int Y) nobleHome;
    private bool nobleBattle;
    private float nobleStruckSeen = -99f;

    /// <summary>The Noble's fight under way, for a tool (the harness, the tests).</summary>
    internal NobleFight? NobleNow => noble;

    /// <summary>
    /// Begins a Noble's fight (a script's <c>noble</c>): false where no Pokémon of that species stands in the player's area.
    /// The clearing it keeps within is its area's tiles near it.
    /// </summary>
    internal bool StartNoble(string species)
    {
        // One fight at a time: asked again while one is on (its warden spoken to), nothing begins afresh
        if (noble != null) return false;
        // The Noble of that species nearest the player, within a clearing's reach; its clearing is its own area
        var body = flow.Map.NPCs.Where(n => n.Species == species && Math.Abs(n.GridX - flow.Player.GridX) <= 24 && Math.Abs(n.GridY - flow.Player.GridY) <= 16)
            .OrderBy(n => Math.Abs(n.GridX - flow.Player.GridX) + Math.Abs(n.GridY - flow.Player.GridY)).FirstOrDefault();
        var area = body == null ? null : flow.Map.AreaAt(body.GridX, body.GridY);
        if (body == null || area == null) return false;
        int left = body.GridX, right = body.GridX, top = body.GridY, bottom = body.GridY;
        // Its clearing keeps a tile clear of whoever else stands there (its warden), so it never charges onto them
        var others = flow.Map.NPCs.Where(n => n != body && Math.Abs(n.GridX - body.GridX) <= 26 && Math.Abs(n.GridY - body.GridY) <= 18).ToList();
        for (int y = body.GridY - 16; y <= body.GridY + 16; y++)
            for (int x = body.GridX - 24; x <= body.GridX + 24; x++)
                if (flow.Map.InBounds(x, y) && flow.Map.AreaAt(x, y) == area && !flow.Map.IsSolid(x, y)
                    && !others.Any(n => Math.Abs(n.GridX - x) <= 1 && Math.Abs(n.GridY - y) <= 1))
                {
                    left = Math.Min(left, x); right = Math.Max(right, x);
                    top = Math.Min(top, y); bottom = Math.Max(bottom, y);
                }
        nobleBody = body;
        nobleArea = area.Key;
        nobleMap = flow.Map;
        nobleHome = (body.GridX, body.GridY);
        noble = new NobleFight(species, new Vector2(body.GridX, body.GridY), (left, top, right, bottom), fieldRandom.Next());
        nobleBattle = false;
        nobleStruckSeen = -99f;
        return true;
    }

    /// <summary>Where the player stands in the Noble's own measure: tiles, a tile's place being its whole number.</summary>
    private Vector2 PlayerAtForNoble() => new(flow.Player.PixelX / Player.TileSize, flow.Player.PixelY / Player.TileSize);

    /// <summary>
    /// A frame of the fight, while the field is the player's: the Let's Go key throws a balm, or sends the lead at a stunned
    /// Noble; the Noble's body is put where the fight has it; a battle asked for is begun; an end runs its script. True only
    /// where the frame was the fight's alone (a battle or a script begun).
    /// </summary>
    private bool KeepTheNoble(float dt)
    {
        world.Life.Noble = noble;
        if (noble is not { } fight || nobleBody is not { } body) return false;
        // The clearing left (or the map), the fight is put down: the Noble back where it stood
        var (left, top, right, bottom) = fight.Arena;
        int px = flow.Player.GridX, py = flow.Player.GridY;
        if (flow.Map != nobleMap || px < left - NobleLeash || px > right + NobleLeash || py < top - NobleLeash || py > bottom + NobleLeash)
        {
            ShowNotification(Text.Of("noble.left", ("name", body.Name)));
            ForgetTheNoble();
            return false;
        }
        bool pressed = !flow.Runner.IsRunning && InputManager.IsActionPressed(GameAction.LetsGo);
        bool stunned = fight.Phase == NoblePhase.Stunned;
        fight.Step(dt, new NobleInput(PlayerAtForNoble(), flow.Player.Facing, pressed && !stunned, pressed && stunned));
        PlaceTheNoble();
        if (fight.StruckAt > nobleStruckSeen)
        {
            nobleStruckSeen = fight.StruckAt;
            AudioManager.PlaySound("hit_normal");
            world.ShakeCamera(0.3f, 0.12f);
        }
        if (fight.BattleWanted && !nobleBattle) return BattleTheNoble();
        if (fight.End != NobleEnd.None) return EndTheNoble(fight.End);
        return false;
    }

    /// <summary>The body put on the tile the fight has it on, the steps between as its offset, facing as it faces.</summary>
    private void PlaceTheNoble()
    {
        if (noble is not { } fight || nobleBody is not { } body) return;
        int x = (int)MathF.Round(fight.At.X), y = (int)MathF.Round(fight.At.Y);
        if (body.GridX != x || body.GridY != y)
        {
            body.GridX = x;
            body.GridY = y;
        }
        body.StepOffsetX = fight.At.X - x;
        body.StepOffsetY = fight.At.Y - y;
        body.Facing = fight.Facing;
    }

    /// <summary>A stunned Noble battled: the team's first able Pokémon against it, staged (no ball, no EXP) and not to be run from.</summary>
    private bool BattleTheNoble()
    {
        if (noble is not { } fight) return false;
        // At the region's own level, mapped as a wild Pokémon's is for a Champion who crossed in (plan 18 · W4); a Hisuian
        // Noble (Lilligant, Arcanine, Electrode, Avalugg) in its form (plan 23 · Z20)
        if (!flow.Party.HasUsablePokemon || NobleFoe(fight.Species, LevelHere) is not { } foe)
        {
            fight.AfterBattle(false);
            return false;
        }
        nobleBattle = true;
        AudioManager.PlaySound("ball_throw");
        MeetWildPokemon(foe, cannotFlee: true, terms: new BattleTerms(HideLevel: true));
        return true;
    }

    /// <summary>A battle over: a Noble's fight hears whether it was won; a battle lost (the player wakes elsewhere) puts the fight down.</summary>
    private void NobleAfterBattle(BattleEngine? battle, bool isDefeat)
    {
        if (!nobleBattle || noble is not { } fight) return;
        nobleBattle = false;
        if (isDefeat)
        {
            ForgetTheNoble();
            return;
        }
        fight.AfterBattle(battle?.Result == BattleResult.PlayerVictory);
    }

    /// <summary>The fight's end: its script, the body left where the fight left it (a script hides or puts it back).</summary>
    private bool EndTheNoble(NobleEnd end)
    {
        string? area = nobleArea;
        var body = nobleBody;
        if (end == NobleEnd.Calmed && body != null && noble is { } calmed) StepOutOfTheWay(body, calmed.Arena);
        noble = null;
        world.Life.Noble = null;
        if (body != null)
        {
            body.StepOffsetX = body.StepOffsetY = 0f;
            if (end != NobleEnd.Calmed) PutTheNobleHome(body);
        }
        nobleBody = null;
        nobleArea = null;
        nobleMap = null;
        if (area == null) return false;
        return StartScript(area + "." + (end == NobleEnd.Calmed ? NobleCalmedScript : NobleDrivenBackScript), body);
    }

    /// <summary>
    /// A calmed Noble that would hide the player through the closing words walks aside first (rulings, "The Nobles"),
    /// as the script's first lines are read; where it hides nobody, or no tile aside is open, it stands where it is.
    /// </summary>
    private void StepOutOfTheWay(NPC body, (float Left, float Top, float Right, float Bottom) arena)
    {
        var spots = NobleFight.StepsAside((body.GridX, body.GridY), (flow.Player.GridX, flow.Player.GridY), arena);
        if (spots == null) return;
        foreach (var (x, y) in spots)
        {
            if (flow.Map.IsSolid(x, y) || flow.Map.NPCs.Any(n => n != body && n.GridX == x && n.GridY == y)) continue;
            body.StepOffsetX = body.StepOffsetY = 0f;
            var way = x > body.GridX ? Direction.Right : Direction.Left;
            var back = way == Direction.Right ? Direction.Left : Direction.Right;
            var steps = Enumerable.Range(0, Math.Abs(x - body.GridX)).Select(_ => new ScriptStep(way))
                .Append(new ScriptStep(back, ScriptStepKind.OnSpot));
            flow.NpcWalks.Add(new NpcWalk(body, steps, fast: false));
            return;
        }
    }

    private void PutTheNobleHome(NPC body)
    {
        body.GridX = nobleHome.X;
        body.GridY = nobleHome.Y;
        body.StepOffsetX = body.StepOffsetY = 0f;
        body.Facing = Direction.Down;
    }

    /// <summary>A fight forgotten (the clearing left, a battle lost, a new game, a warp): the Noble back where it stood.</summary>
    private void ForgetTheNoble()
    {
        if (nobleBody is { } body) PutTheNobleHome(body);
        noble = null;
        nobleBody = null;
        nobleArea = null;
        nobleMap = null;
        nobleBattle = false;
        world.Life.Noble = null;
    }

    /// <summary>The frenzy gauge, the balms and the strikes over the field while a fight is on.</summary>
    private void DrawNobleGauge()
    {
        if (noble is not { } fight || nobleBody is not { } body) return;
        PokemonPlatinumEngine.UI.ModernUi.NobleGauge(VirtualWidth, VirtualHeight, body.Name, fight.Frenzy, NobleFight.FullFrenzy, fight.BalmsLeft, fight.Strikes,
            NobleFight.StrikesToLose, fight.Phase == NoblePhase.Stunned, Text.Of(fight.Phase == NoblePhase.Stunned ? "noble.hintStunned" : "noble.hint"));
    }
}
