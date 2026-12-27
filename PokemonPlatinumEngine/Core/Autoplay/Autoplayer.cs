using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core.Autoplay;

/// <summary>
/// The playthrough bot and the key fuzzer at work (plan 16 · T7): a frame at a time it decides what a player would
/// press, hands the game those actions (<see cref="InputManager.Feed"/>) and its steering, runs the game's own
/// <see cref="GameEngine.Update"/>, and then checks what the frame left. It needs no window: the tests run it on a
/// headless game (plan 16 · T12) and the harness's <c>play</c> mode on the drawn one, taking a shot at every first
/// arrival.
/// <para>
/// In the field with nothing else going on it follows <see cref="Policy"/> (steps through <see cref="GameEngine.Steering"/>,
/// people and things through the game's own <c>TryInteract</c>, every way and trigger by stepping onto it, running
/// once the Running Shoes are had); a line or a question is read on with the confirm button (a question's first
/// answer); a battle's menu is answered with <see cref="BattleEngine.Suggest"/>, a fainted Pokémon replaced by the
/// first that can fight; a screen the bot has nothing to do on is confirmed, and backed out of once it has stood
/// for a while. With <c>keys</c> it is the fuzzer instead: a seeded stream of actions (<see cref="KeyFuzzer"/>) and
/// nothing decided.
/// </para>
/// <para>
/// What a frame is checked for, each a finding of <see cref="Report"/>: an exception (the run stops there), a
/// softlock (<see cref="Softlock"/>: whatever the game holds, unchanged for ten seconds of game time while input went
/// in; thirty on a screen of its own, whose scenes run long), a script gone wrong, and a value out of range (HP, PP,
/// the bag's counts, the money). A goal that is not reached within <see cref="GoalSeconds"/> fails, and one that
/// fails three times is dropped.
/// </para>
/// </summary>
internal sealed partial class Autoplayer
{
    /// <summary>How long the bot tries for one goal before it counts as failed.</summary>
    public const float GoalSeconds = 8f;

    /// <summary>How long a screen the bot has no business on is confirmed before it is backed out of too.</summary>
    public const float ScreenPatience = 8f;

    private readonly GameEngine engine;
    private readonly GameEngine.Driver game;
    private readonly IFuzzer? fuzzer;
    private readonly Softlock watch = new();
    private readonly HashSet<string> outOfRange = new(StringComparer.Ordinal);
    private int frame;
    private GameState lastState;
    private float stateSeconds;
    private string? goalKey;
    private float goalSeconds;
    private int scriptsWrong;
    private BattleEngine? battleSeen;

    /// <summary>How long a battle in real time may go on, in minutes of its clock: its ticks never stand still, so the softlock's detector can't see one that nobody will win. Two minds are done in well under one.</summary>
    private const int LongestLiveBattle = 10;

    // A battle in real time: the hands the bot has given it, the tick of its last ball, and whether it was told of as endless
    private Func<LiveBattle, Battle.Live.LiveInput>? hands;
    private int ballThrownAt;
    private bool endless;

    public AutoplayMemory Memory { get; } = new();
    public AutoplayReport Report { get; } = new();

    /// <summary>Called with a place's key the first time the run comes to it (the harness shoots it).</summary>
    public Action<string>? FirstArrival { get; set; }

    /// <summary>The run has stopped on an exception.</summary>
    public bool Stopped { get; private set; }

    /// <summary>The goal being gone for, if any.</summary>
    public Goal? Goal { get; private set; }

    public Autoplayer(GameEngine engine, int seed = 1, bool keys = false)
    {
        this.engine = engine;
        game = engine.Drive;
        fuzzer = keys ? new KeyFuzzer(seed) : null;
        lastState = game.State;
        scriptsWrong = engine.ScriptsGoneWrong.Count;
    }

    /// <summary>The run fed by a fuzzer of the caller's (plan 16 · T13: the field fuzzer), nothing decided.</summary>
    public Autoplayer(GameEngine engine, IFuzzer fuzzer) : this(engine)
    {
        this.fuzzer = fuzzer;
    }

    /// <summary>Plays frames for this many seconds of game time, or until the run stops; nothing is done once it has.</summary>
    public void Play(double seconds, float dt = 1f / 60f)
    {
        for (double t = 0; t < seconds && !Stopped && !engine.QuitRequested; t += dt) Frame(dt);
    }

    /// <summary>One frame: decided, played and checked.</summary>
    public void Frame(float dt)
    {
        if (Stopped) return;
        frame++;
        try
        {
            var input = fuzzer != null && !settling ? fuzzer.Next() : Decide(dt);
            if (fuzzer != null && !settling)
            {
                engine.Steering = null;
                // (a battle the bot was finishing is the fuzzer's own again)
                if (hands != null && game.Battle is { } mashed && mashed.LiveHands == hands) mashed.LiveHands = null;
            }
            InputManager.Feed(input);
            engine.Update(dt);
            if (Itinerary is { Taken: true } way && (engine.ScriptRunning || game.State == GameState.Battle)) way.SawScript = true;
            Report.Seconds += dt;
            Check(dt);
        }
        catch (Exception e)
        {
            Report.Exceptions.Add($"{game.State} on {game.Map?.Name} at {game.Player?.GridX},{game.Player?.GridY}: {e}");
            Stopped = true;
            Release();
        }
    }

    /// <summary>The field is the player's: nothing running, shown or open over it.</summary>
    public bool FieldIsFree => game.State == GameState.Overworld && !engine.ScriptRunning && game.Flow.TrainerApproach == null
        && game.OpenApproach == null && !game.StartMenu.IsActive && !game.Dialogue.IsActive && !engine.TipShown;

    private bool settling;

    /// <summary>
    /// Plays on as the bot plays (lines read, questions answered, battles fought, screens backed out of) until the
    /// field is the player's again, for at most this many seconds of game time; a fuzzer's run uses it to finish what
    /// it started before it is set down elsewhere (plan 16 · T13). False when the field never came back.
    /// </summary>
    public bool Settle(double seconds, float dt = 1f / 60f)
    {
        settling = true;
        try
        {
            for (double t = 0; t < seconds && !Stopped && !FieldIsFree; t += dt) Frame(dt);
        }
        finally
        {
            settling = false;
            engine.Steering = null;
        }
        return FieldIsFree;
    }

    /// <summary>Gives the keys back: no steering and nothing fed.</summary>
    public void Release()
    {
        engine.Steering = null;
        InputManager.Feed(null);
    }

    // ---------------------------------------------------------------- deciding

    private ActionFrame Decide(float dt)
    {
        var state = game.State;
        if (state != lastState)
        {
            // A screen being backed out of that gives way to another screen goes on being backed out of: begun again at
            // its A, the second could lead straight back into the first (a Pokédex entry's A opens the gallery, whose B
            // comes back to the entry), and the two were gone round for ever (the bug hunt's thirteenth pass)
            bool backingOut = IsScreen(lastState) && BackingOut(stateSeconds);
            lastState = state;
            stateSeconds = backingOut && IsScreen(state) ? ScreenPatience : 0f;
        }
        stateSeconds += dt;
        if (!game.Choice.IsOpen) question = null;

        if (state != GameState.Overworld) engine.Steering = null;
        // A trainer tip up over the field or a battle is read and put away (plan 12 · Q23)
        if (engine.TipShown)
        {
            engine.Steering = null;
            return Pulse(GameAction.Confirm);
        }
        switch (state)
        {
            case GameState.Overworld:
                // An open map's field is steered by the stick along the navigation mesh (plan 32 · OW10)
                return engine.InOpenField ? InTheOpenField(dt) : InTheField(dt);
            case GameState.Battle when game.Battle is { } battle:
                return InBattle(battle);
            case GameState.Transition:
                return ActionFrame.None;
            case GameState.Dialogue when game.Choice.IsOpen && (VaryAnswers && Itinerary is not { Finished: false } || Itinerary?.Current is { Vary: true }):
                return Answer();
            case GameState.Dialogue:
                return Pulse(GameAction.Confirm);
            case GameState.Credits or GameState.HallOfFameCeremony:
                // A timed scene of a Hall of Fame (plan 23 · Z4, the first itinerary to reach one): the button kept down
                // hurries it, as a player holds it
                return ActionFrame.Press(GameAction.Confirm);
            case GameState.StarterSelect:
                // The briefcase's question opens on NO: YES is to the right (plan 16 · T13)
                return game.StarterSelect is { ConfirmingSelection: true, AnswerYes: false } ? Pulse(GameAction.Right) : Pulse(GameAction.Confirm);
            default:
                // A screen: confirmed, and after a while backed out of: B for twelve seconds in every sixteen, since a
                // press of A and one of B taken in turns can open and shut a page's own mode for ever (the summary's
                // marks, found by the field fuzzer, plan 16 · T13)
                return BackingOut(stateSeconds) ? Pulse(GameAction.Cancel) : Pulse(GameAction.Confirm);
        }
    }

    // Whether a screen confirmed this long is in its time of being backed out of: B for twelve seconds in every sixteen
    // once the bot's patience with it is up
    private static bool BackingOut(float seconds) => seconds > ScreenPatience && (seconds - ScreenPatience) % 16f < 12f;

    // A state Decide handles as a screen (its default): not the field, a battle, a fade, a line, a timed scene or the briefcase
    private static bool IsScreen(GameState state) => state is not (GameState.Overworld or GameState.Battle or GameState.Transition
        or GameState.Dialogue or GameState.Credits or GameState.HallOfFameCeremony or GameState.StarterSelect);

    // An action pressed every sixth frame: a press needs the frames between with nothing down
    private ActionFrame Pulse(GameAction action) => frame % 6 == 0 ? ActionFrame.Press(action) : ActionFrame.None;

    /// <summary>
    /// Whether a question asked again is answered otherwise (plan 16 · T7: "the first answer, then the others on a
    /// revisit"): the first time a question is met (by its map, line and answers) its first answer, the next time its
    /// second, and so on round. Off unless asked for, and never while an itinerary is followed, whose legs count on the
    /// first answer (a nurse's yes).
    /// </summary>
    public bool VaryAnswers { get; set; }

    // How often each question has been met, and the one open now with the answer it is to have
    private readonly Dictionary<string, int> asked = new(StringComparer.Ordinal);
    private (string Key, int Target)? question;

    /// <summary>The question met and the answer given each time, in order (<c>map: line → answer</c>): the report's.</summary>
    public List<string> Answers => Report.Answers;

    private ActionFrame Answer()
    {
        var choice = game.Choice;
        string key = $"{game.Map.Name}|{game.Dialogue.CurrentLine}|{string.Join("|", choice.Options)}";
        if (question?.Key != key)
        {
            int times = asked.GetValueOrDefault(key);
            asked[key] = times + 1;
            int target = choice.Options.Count == 0 ? 0 : times % choice.Options.Count;
            question = (key, target);
            if (choice.Options.Count > 0) Answers.Add($"{game.Map.Name}: {game.Dialogue.CurrentLine} → {choice.Options[target]}");
        }
        return choice.Cursor != question.Value.Target ? Pulse(GameAction.Down) : Pulse(GameAction.Confirm);
    }

    private ActionFrame InTheField(float dt)
    {
        var player = game.Player;
        var map = game.Map;
        if (engine.ScriptRunning || game.Flow.TrainerApproach != null)
        {
            engine.Steering = null;
            return Pulse(GameAction.Confirm);
        }
        if (game.StartMenu.IsActive)
        {
            engine.Steering = null;
            return Pulse(GameAction.Cancel);
        }
        // Mid-step, or carried by ice or a moving floor: the step in hand goes on
        if (player.IsMoving || player.IsSliding || player.IsPushing) return ActionFrame.None;
        // ...and so does a warp panel's ride, spin and all (plan 23, Kalos's Gyms: Valerie's and Olympia's panels)
        if (engine.RidingAPanel) return ActionFrame.None;

        Arrived(map, player.GridX, player.GridY);
        if (Itinerary is { Finished: false } itinerary) return Follow(itinerary, dt);
        var walker = new Walker(player.Mode, player.HeightOn(map), false, player.FastGear, player.Moves, false, player.Bike);
        var team = game.Party.Members.Where(p => !p.IsEgg).ToList();
        bool low = team.Count > 0 && (team.Any(p => p.IsFainted) || team[0].CurrentHP * 3 < team[0].MaxHP);
        var plan = Policy.Next(map, player.GridX, player.GridY, walker, Memory, t => t.Variable == null || game.Story.Var(t.Variable) == t.Value, low);
        if (plan == null)
        {
            Goal = null;
            Report.Finished = true;
            engine.Steering = null;
            return ActionFrame.None;
        }
        Report.Finished = false;

        var goal = plan.Goal;
        Goal = goal;
        if (goal.Key != goalKey)
        {
            goalKey = goal.Key;
            goalSeconds = 0f;
        }
        goalSeconds += dt;
        if (goalSeconds > GoalSeconds)
        {
            if (Memory.Fail(goal.Key)) Report.Dropped.Add(goal.Key);
            goalKey = null;
            engine.Steering = null;
            return ActionFrame.None;
        }

        if (plan.Steps.Count > 0)
        {
            // The last step onto a way or a trigger takes it: noted as it is taken (a step the other way first only turns)
            if (plan.Steps.Count == 1 && goal.Kind is GoalKind.Warp or GoalKind.Trigger && player.Facing == plan.Steps[0]) Take(goal);
            Walk(plan.Steps[0], player.HasRunningShoes);
            return ActionFrame.None;
        }
        if (goal.IsStepOnto)
        {
            Take(goal);
            engine.Steering = null;
            return ActionFrame.None;
        }

        // Beside them: turn to face, then speak
        if (player.Facing != goal.Face)
        {
            engine.Steering = (goal.Face, false);
            return ActionFrame.None;
        }
        engine.Steering = null;
        Take(goal);
        game.Interact();
        return ActionFrame.None;
    }

    private void Take(Goal goal)
    {
        Memory.Complete(goal.Key);
        goalKey = null;
        switch (goal.Kind)
        {
            case GoalKind.Speak: Report.Spoken.Add(goal.Key); break;
            case GoalKind.Item: Report.Items.Add(goal.Key); break;
            case GoalKind.Obstacle: Report.Obstacles.Add(goal.Key); break;
            case GoalKind.Trigger: Report.Triggers.Add(goal.Key); break;
            case GoalKind.Warp: Report.Warps.Add(goal.Key); break;
        }
    }

    private void Arrived(Map map, int x, int y)
    {
        if (Memory.Visit(map.Name, x, y)) Report.Tiles++;
        Report.Maps.Add(map.Name);
        string place = map.IsStreamed ? map.AreaAt(x, y)?.Key is { Length: > 0 } key ? key : map.Name : map.Name;
        if (Report.Arrive(place)) FirstArrival?.Invoke(place);
    }

    /// <summary>Wild species the bot catches rather than fights down (plan 33 · GL7: the Weald's legend): a ball is thrown at the first menu, the best it has.</summary>
    public HashSet<string> CatchSpecies { get; } = new();

    private static readonly string[] BallsBestFirst = { "Master Ball", "Ultra Ball", "Great Ball", "Poké Ball" };

    private string? BallToThrow(BattleEngine battle)
    {
        if (CatchSpecies.Count == 0 || battle.IsTrainerBattle || battle.IsStaged || !CatchSpecies.Contains(battle.EnemyPokemon.Species.Name)) return null;
        foreach (var name in BallsBestFirst)
            if (ItemDatabase.Get(name) is { } item && game.Bag.GetQuantity(item) > 0) return name;
        return null;
    }

    private ActionFrame InBattle(BattleEngine battle)
    {
        if (battle.IsBattleOver) return Pulse(GameAction.Confirm);
        if (battle.OnTheClock) return OnTheClock(battle);
        if (battle.IsWaitingForConfirm) return Pulse(GameAction.Confirm);
        switch (battle.HUD.MenuState)
        {
            case BattleMenuState.Main when battle.Kind is BattleKind.Safari or BattleKind.PalPark:
                battle.SelectMainMenuOption(0);
                return ActionFrame.None;
            case BattleMenuState.Main when battle.Kind == BattleKind.CatchingLesson:
                return Pulse(GameAction.Confirm);
            case BattleMenuState.Main when BallToThrow(battle) is { } ball:
                battle.UseBagItem(ball);
                return ActionFrame.None;
            case BattleMenuState.Main:
            case BattleMenuState.Moves:
                int move = battle.Suggest();
                if (move < 0) battle.SelectMainMenuOption(0);
                else battle.SelectMove(move);
                return ActionFrame.None;
            case BattleMenuState.SelectTarget:
                battle.SelectTarget(0);
                return ActionFrame.None;
            case BattleMenuState.SwitchPokemon when battle.IsChoosingReplacement:
                var members = battle.PlayerParty.Members;
                int next = Enumerable.Range(0, members.Count)
                    .FirstOrDefault(i => !members[i].IsEgg && !members[i].IsFainted && !battle.PlayerSlots.Any(b => b.Pokemon == members[i]), -1);
                if (next >= 0) battle.SelectSwitch(next);
                return ActionFrame.None;
            case BattleMenuState.Message:
            case BattleMenuState.LearnMove:
                return Pulse(GameAction.Confirm);
            default:
                return Pulse(GameAction.Cancel);
        }
    }

    /// <summary>
    /// A battle in real time (plan 49 · LB6): the pilot plays the player's hands tick by tick. A menu somebody left open
    /// over it stops its clock, so it is backed out of first; and where the wild one is to be caught nothing is told to
    /// hurt it, and a ball goes whenever the hands are free.
    /// </summary>
    private ActionFrame OnTheClock(BattleEngine battle)
    {
        if (battle.LiveMenuUp) return Pulse(GameAction.Cancel);
        if (battle.LiveHands == null)
        {
            var pilot = new LivePilot(battle.Clock!.Record.Seed ^ 0x4C42u);
            battle.LiveHands = hands = clock => BallToThrow(battle) != null ? pilot.Play(clock) with { Move = 0, Gauge = false } : pilot.Play(clock);
            ballThrownAt = -1;
        }
        int tick = battle.Clock!.Tick;
        if (battle.LiveFighting && tick > ballThrownAt && battle.LiveHandsRefused == null && BallToThrow(battle) is { } ball
            && battle.Core.WhyNot(Battle.Sim.BattleChoice.UseItem(LiveBattle.Mine, ball)) == null)
        {
            ballThrownAt = tick;
            battle.UseBagItem(ball);
        }
        return ActionFrame.None;
    }

    // ---------------------------------------------------------------- checking

    private void Check(float dt)
    {
        var state = game.State;

        // Battles: counted as they open, their outcome as they close
        if (game.Battle is { } battle && battle != battleSeen && state == GameState.Battle)
        {
            battleSeen = battle;
            Report.Battles++;
            endless = false;
            if (battle.Clock != null) Report.BattlesInRealTime++;
            // A wild Pokémon met by touch in an open map (plan 32 · OW10: an open itinerary's leg waits for one)
            if (engine.InOpenField && !battle.IsTrainerBattle) openWildBattles++;
        }
        if (battleSeen != null && state != GameState.Battle && state != GameState.Transition)
        {
            if (battleSeen.Result is BattleResult.PlayerVictory or BattleResult.EnemyCaught) Report.BattlesWon++;
            battleSeen = null;
        }
        if (!endless && battleSeen?.Clock is { IsOver: false } clock && clock.Tick > LongestLiveBattle * 60 * LiveTimes.TicksPerSecond)
        {
            endless = true;
            Report.Softlocks.Add($"a battle in real time of over {LongestLiveBattle} minutes: {battleSeen.PlayerPokemon.Species.Name} against {battleSeen.EnemyPokemon.Species.Name}");
        }
        Report.TrainersBeaten = game.Story.DefeatedTrainers.Count;
        // A fuzzer's run decides nothing, so the places it comes to are noted here
        if (fuzzer != null && !settling && state == GameState.Overworld && game.OpenField is { } open) ArrivedOpen(open);
        else if (fuzzer != null && !settling && state == GameState.Overworld && !game.Player.IsMoving) Arrived(game.Map, game.Player.GridX, game.Player.GridY);
        if (game.ScriptNow is { } script) Report.Scripts.Add(script);

        // Scripts that went wrong, as the game noted them
        var wrong = engine.ScriptsGoneWrong;
        for (; scriptsWrong < wrong.Count; scriptsWrong++) Report.ScriptsGoneWrong.Add(wrong[scriptsWrong]);

        // Values in range
        foreach (var p in game.Party.Members)
        {
            if (p.CurrentHP < 0 || p.CurrentHP > p.MaxHP) OutOfRange($"{p.Species.Name}'s HP {p.CurrentHP} of {p.MaxHP}");
            foreach (var m in p.Moves)
                if (m.CurrentPP < 0 || m.CurrentPP > m.MaxPP) OutOfRange($"{p.Species.Name}'s {m.Data.Name} at {m.CurrentPP} PP of {m.MaxPP}");
        }
        foreach (var item in game.Bag.AllItems)
            if (item.Quantity < 0 || item.Quantity > 999) OutOfRange($"{item.Name} x{item.Quantity} in the bag");
        if (game.Money < 0 || game.Money > 999_999) OutOfRange($"money {game.Money}");

        // A softlock: whatever the game holds, standing still while input goes in
        {
            // (a Hall of Fame's ceremony and the credits play by themselves to their end, whatever is pressed: no softlock)
            bool free = state == GameState.Overworld && !engine.ScriptRunning && game.Flow.TrainerApproach == null && game.OpenApproach == null && !game.StartMenu.IsActive
                || state is GameState.Credits or GameState.HallOfFameCeremony;
            float limit = state is GameState.Overworld or GameState.Dialogue or GameState.Battle or GameState.Transition ? Softlock.Limit : 3 * Softlock.Limit;
            // Random presses get through a screen slowly: a fuzzer's run is given six times as long (plan 16 · T13)
            if (fuzzer != null) limit = 6 * Softlock.Limit;
            if (watch.Observe(Signature(), dt, watched: !free, limit))
                Report.Softlocks.Add($"{Softlock.Limit:0}+ seconds unchanged: {watch.Frozen}");
        }
    }

    private void OutOfRange(string what)
    {
        if (outOfRange.Add(what)) Report.OutOfRange.Add(what);
    }

    private string Signature()
    {
        var player = game.Player;
        var battle = game.Battle;
        var dialogue = game.Dialogue;
        // In an open map, where the player and a trainer walking up stand (plan 32 · OW10), never the field's ticks, which always run
        string open = game.OpenField is { } field ? $"{field.Map.Name} {field.Player.Pos} {game.OpenApproach?.Trainer.Pos}|" : "";
        return $"{game.State}|{open}{game.Map.Name}|{player.GridX},{player.GridY}|{player.IsMoving}|{game.Story.Revision}|{game.ScriptNow}|"
            + $"{dialogue.IsCurrentLineComplete}:{dialogue.CurrentLine}|{battle?.CurrentMessage}|{battle?.HUD.MenuState}|{battle?.Clock?.Tick}|{game.TransitionSeconds:0.0}";
    }
}
