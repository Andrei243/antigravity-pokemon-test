using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Catching from the field (plan 23 · Z18; <c>docs/mechanics/rulings.md</c>, "Catching from the field"): where a place's
/// overlay says <c>fieldCatch</c> (Hisui's open areas), the Let's Go key, standing still, throws the ball in hand at the
/// first wild Pokémon in sight straight ahead (<see cref="FieldCatch"/> decides, <see cref="FieldThrowShow"/> is seen, the
/// field held meanwhile). One caught joins the team, or the boxes, as a battle's catch does (<see cref="KeepTheFieldCatch"/>);
/// one that broke free stays, runs or turns to fight, met then through the field's own wild battle.
/// </summary>
public partial class GameEngine
{
    private FieldThrowShow? fieldThrow;
    private FieldPokemon.Wild? fieldThrowTarget;
    private int fieldThrowCue;
    private string? lastFieldBall;
    // The Pokémon aimed at is off its map while it is inside the ball
    private bool targetInside;

    /// <summary>The throw playing now, for a tool (the harness, the tests).</summary>
    internal FieldThrowShow? FieldThrowNow => fieldThrow;

    /// <summary>What the last throw came to, for a tool.</summary>
    internal FieldThrowResult? LastFieldThrow { get; private set; }

    /// <summary>The Pokémon the last throw caught, for a tool.</summary>
    internal Pokemon? LastFieldCatch { get; private set; }

    /// <summary>Whether a ball may be thrown from the field where the player stands: a grid map whose area says so.</summary>
    internal bool FieldCatchHere => flow.Open == null && flow.Map.AreaAt(flow.Player.GridX, flow.Player.GridY) is { FieldCatch: true } && WildSeenHere;

    /// <summary>
    /// The ball in hand: the last one thrown while any is left, else the first of the bag's Poké Balls pocket in the order
    /// it is shown; never a ball only a place of its own throws (the Safari, Park and Sport Balls). Null with none.
    /// </summary>
    internal ItemData? BallInHand()
    {
        if (lastFieldBall != null && ItemDatabase.Get(lastFieldBall) is { } last && flow.Bag.GetQuantity(last) > 0) return last;
        return flow.Bag.GetPocketItems(ItemPocket.PokeBalls)
            .Select(s => s.Data)
            .FirstOrDefault(d => flow.Bag.GetQuantity(d) > 0 && FieldCatch.Throwable(d.Name));
    }

    /// <summary>The first wild Pokémon in sight straight ahead of the player and how many tiles off, stopped by anything solid or anyone else; null for none within <see cref="FieldCatch.Furthest"/>.</summary>
    internal (FieldPokemon.Wild Wild, int Distance)? WildAhead()
    {
        var (dx, dy) = FieldMovement.Delta(flow.Player.Facing);
        for (int i = 1; i <= FieldCatch.Furthest; i++)
        {
            int x = flow.Player.GridX + dx * i, y = flow.Player.GridY + dy * i;
            if (!flow.Map.InBounds(x, y)) return null;
            if (flow.Map.GetNpcAt(x, y) is { } npc) return wildInSight.Of(npc) is { } seen ? (seen, i) : null;
            if (flow.Map.IsSolid(x, y)) return null;
        }
        return null;
    }

    /// <summary>Why a ball may not be thrown at this Pokémon now (the run's rules), or null.</summary>
    private string? WhyNotThrowAt(Pokemon wild)
    {
        // The Nuzlocke's first meeting of each place is decided in a battle: here the Pokémon is met there instead
        if (flow.Run.Nuzlocke) return Text.Of("fieldCatch.nuzlocke");
        if (flow.Run.NoCatching) return Text.Of("battle.runNoCatching");
        if (!flow.Run.MayCarry(wild, flow.Story.PlayerStarter)) return Text.Of("fieldCatch.runMayNot");
        return null;
    }

    /// <summary>
    /// The Let's Go key on a grid map where a ball may be thrown: the ball in hand at the first wild Pokémon ahead. True when
    /// the key was the throw's (whether or not a ball flew), so nothing else reads it.
    /// </summary>
    private bool ThrowFromTheField()
    {
        if (!FieldCatchHere || flow.Player.IsMoving || fieldThrow != null) return false;
        if (WildAhead() is not { } ahead)
        {
            ShowNotification(Text.Of("fieldCatch.nothing"));
            return true;
        }
        if (BallInHand() is not { } ball)
        {
            ShowNotification(Text.Of("fieldCatch.noBalls"));
            return true;
        }
        if (WhyNotThrowAt(ahead.Wild.Pokemon) is { } why)
        {
            ShowNotification(why);
            return true;
        }
        Throw(ahead.Wild, ahead.Distance, ball);
        return true;
    }

    /// <summary>A ball thrown at one in sight: decided at once, then played (<see cref="KeepTheThrow"/>).</summary>
    private void Throw(FieldPokemon.Wild target, int distance, ItemData ball)
    {
        bool unaware = FieldCatch.Unaware(flow.Player.Facing, target.Body.Facing);
        var lead = flow.Party.Members.FirstOrDefault(p => !p.IsEgg && !p.IsFainted);
        var result = FieldCatch.Throw(target.Pokemon, ball, distance, unaware, target.Entry.Alpha, flow.Party.HasUsablePokemon, fieldRandom,
            BattleConditionsHere(), Ruleset.Current, lead);
        LastFieldThrow = result;
        lastFieldBall = ball.Name;
        // A ball that falls short is picked up again; any other is spent
        if (result.End != FieldThrowEnd.FellShort) flow.Bag.RemoveItem(ball);
        // The one aimed at is seen, and stops where it is
        flow.Pokedex.RegisterSeen(target.Pokemon);
        target.Walk?.Finish();
        target.Walk = null;
        target.Wait = 10f;

        var (dx, dy) = FieldMovement.Delta(flow.Player.Facing);
        float px = flow.Player.GridX + 0.5f, pz = flow.Player.GridY + 0.5f;
        // A ball short of its mark lands where its reach ends, on the line to it
        float reach = result.End == FieldThrowEnd.FellShort ? FieldCatch.ReachOf(ball.Name) : distance;
        float tx = px + dx * reach, tz = pz + dy * reach;
        // It lands a little before the Pokémon, toward the camera, so it is seen in front of it
        tz += 0.1f;
        // In tall grass it rests on the blades, or the grass in front of it would hide it (style guide, "Life")
        int landX = flow.Player.GridX + dx * (int)reach, landY = flow.Player.GridY + dy * (int)reach;
        float lift = flow.Map.InBounds(landX, landY) && flow.Map.IsTallGrass(landX, landY) ? FieldThrowShow.GrassLift : 0f;
        fieldThrow = new FieldThrowShow(result, ball.Name, new Vector3(px, Relief.At(flow.Map, px, pz), pz), new Vector3(tx, Relief.At(flow.Map, tx, tz) + lift, tz));
        fieldThrowTarget = target;
        fieldThrowCue = 0;
    }

    /// <summary>A throw on its way: the ball, its sounds, the Pokémon in the ball and out again, and what comes of it at the end. True while it holds the field.</summary>
    private bool KeepTheThrow(float dt)
    {
        world.Life.Throw = fieldThrow;
        if (fieldThrow is not { } show) return false;
        show.Advance(dt);
        var cues = show.Cues();
        while (fieldThrowCue < cues.Length && cues[fieldThrowCue].At <= show.Time) AudioManager.PlaySound(cues[fieldThrowCue++].Sound);
        if (fieldThrowTarget is { } target && show.Inside(show.Time) != targetInside)
        {
            targetInside = !targetInside;
            PutWild(target.Body, !targetInside);
        }
        if (!show.Done) return true;
        fieldThrow = null;
        world.Life.Throw = null;
        if (fieldThrowTarget is { } done) EndTheThrow(show.Result, done);
        fieldThrowTarget = null;
        return true;
    }

    /// <summary>What a throw comes to once it has been seen.</summary>
    private void EndTheThrow(FieldThrowResult result, FieldPokemon.Wild target)
    {
        if (targetInside) { PutWild(target.Body, true); targetInside = false; }
        // Whatever it does next, it now faces the thrower
        target.Body.Facing = FieldMovement.Opposite(flow.Player.Facing);
        target.Wait = 1f;
        switch (result.End)
        {
            case FieldThrowEnd.Caught:
                wildInSight.Remove(target, PutWild);
                KeepTheFieldCatch(target.Pokemon, ItemDatabase.Get(lastFieldBall!)!);
                break;
            case FieldThrowEnd.BrokeFree when result.Escape == FieldEscape.Fights:
                ShowNotification(Text.Of("fieldCatch.fights", ("name", target.Pokemon.DisplayName)));
                MeetSeen(target);
                break;
            case FieldThrowEnd.BrokeFree when result.Escape == FieldEscape.Flees:
                wildInSight.Remove(target, PutWild);
                world.Life.Fled(flow.Map, target.Body.GridX, target.Body.GridY);
                ShowNotification(Text.Of("fieldCatch.fled", ("name", target.Pokemon.DisplayName)));
                break;
            case FieldThrowEnd.BrokeFree:
                ShowNotification(Text.Of("fieldCatch.brokeFree", ("name", target.Pokemon.DisplayName)));
                break;
            default:
                ShowNotification(Text.Of("fieldCatch.fellShort"));
                break;
        }
    }

    /// <summary>
    /// A Pokémon caught from the field is the player's as a battle's catch is (<c>BattleEngine.Show</c>'s <c>Caught</c>,
    /// <c>EndBattle</c>): the Pokédex and its research, the ball and what it does, where and when it was met and the mark the
    /// moment gave it, the team or the boxes, its id, the counts, the board, the outbreak's count, the streak and an
    /// autosave. No EXP and no materials: there was no battle (rulings, "Catching from the field").
    /// </summary>
    private void KeepTheFieldCatch(Pokemon caught, ItemData ball)
    {
        bool newSpecies = !flow.Pokedex.IsCaught(caught.Species.DexNumber);
        flow.Pokedex.RegisterCaught(caught);
        flow.Pokedex.Research.Tell(caught.Species, ResearchKind.Caught);
        caught.ResetStatStages();
        caught.Ball = ball.Name;
        CatchCalculator.AfterTheCatch(caught, ball);
        caught.Met(PlaceName(), GameClock.Today);
        EncounterMarks.Give(caught, new MarkMoment(GameClock.Now, FieldWeatherHere(), false, Charms.Held(flow.Bag, Charms.Mark)));
        bool toBox = flow.Party.IsFull;
        if (toBox) flow.Boxes.Store(caught);
        else flow.Party.Add(caught);
        GiveIds();
        flow.Statistics.Count(Statistics.Encounters);
        flow.Statistics.CountBattle(BattleResult.EnemyCaught, trainer: false, newSpecies);
        flow.Statistics.Count(Statistics.FieldCatches);
        TellTheBoard(MissionEventKind.Caught, AreaKeyHere(), caught);
        CountOutbreak(caught);
        flow.CatchStreak.Caught(caught.Species.Name);
        AutosaveSoon(AutosaveMoment.Catch);
        LastFieldCatch = caught;
        ShowNotification(Text.Of(toBox ? "fieldCatch.caughtToBox" : "fieldCatch.caught", ("name", caught.DisplayName)));
    }

    /// <summary>A throw is forgotten (a new game, a warp): nothing stays in the air, and the Pokémon aimed at is seen again.</summary>
    private void ForgetTheThrow()
    {
        if (fieldThrowTarget is { } target && targetInside) PutWild(target.Body, true);
        targetInside = false;
        fieldThrow = null;
        fieldThrowTarget = null;
        world.Life.Throw = null;
    }
}
