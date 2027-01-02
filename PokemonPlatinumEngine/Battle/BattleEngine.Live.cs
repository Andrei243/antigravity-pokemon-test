using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

using LiveInput = PokemonPlatinumEngine.Battle.Live.LiveInput;

namespace PokemonPlatinumEngine.Battle;

/// <summary>
/// A battle in real time on screen (plan 49 · LB4; style guide, "A battle in real time"): the driver
/// (<see cref="LiveBattle"/>) stepped by the frame's time, and its log shown as it is written. The rules are never ahead
/// of the picture here, so an event is shown in the tick it happened, by the very cases a battle of turns shows it by
/// (<see cref="Show"/>); only what the clock does differently is this file's: a move's effect begins before its landing,
/// so that it lands with it, lines go to a feed nobody has to read on, a level asks for no press, and a move that doesn't fit is asked about once
/// the battle is over. Nothing the screen does reaches the driver but the player's hands, once a tick.
/// </summary>
public partial class BattleEngine
{
    /// <summary>How long the clock waits as the battle opens, while the balls fly and the camera comes to rest, and how long the picture stays once it is over.</summary>
    public const float LiveOpening = 2.2f, LiveClosing = 2.6f;

    /// <summary>The most ticks a slow frame plays: beyond that the battle goes slower rather than on without the player.</summary>
    public const int LiveMostTicks = 6;

    /// <summary>A Pokémon called back is drawn in within the driver's half second: its ball is there at once.</summary>
    private const float RecallFrom = BattleAnimator.RecallTime - LiveTimes.Recall / (float)LiveTimes.TicksPerSecond;

    private const float TickTime = 1f / LiveTimes.TicksPerSecond;

    private LiveBattle? clocked;

    /// <summary>It is fought on the game's own terms, which is all its file has it played again by.</summary>
    private bool clockIsTheGames;
    private float liveWaits = LiveOpening, liveOwed, liveEnded;
    private bool liveClosed;
    private LiveInput held;

    /// <summary>The effect of each side's move under way or just landed, begun before its landing; whether the rules have told what came of it.</summary>
    private readonly (LiveAct? Act, EffectCue? Cue, bool Told)[] letGo = new (LiveAct?, EffectCue?, bool)[2];
    private readonly bool[] recalling = new bool[2];
    private readonly List<(MoveWanted Wanted, int Place)> wantedAfter = new();
    private readonly HashSet<int> away = new();
    private readonly int[] sideStepUntil = new int[2];

    /// <summary>What the last ticks wrote and hasn't been shown yet: all of it is shown at once, but for what follows a ball thrown, which waits for it to come to rest.</summary>
    private readonly Queue<BattleEvent> toTell = new();
    private bool ruled;

    /// <summary>Whether each side's Pokémon is on its way back into sight, ahead of the rules, which have it back as its move lands.</summary>
    private readonly bool[] surfacing = new bool[2];

    /// <summary>What a battle in real time looks like now; null for a battle of turns.</summary>
    public LiveView? Live { get; private set; }

    /// <summary>The battle on the clock itself; null for a battle of turns.</summary>
    public LiveBattle? Clock => clocked;

    /// <summary>The turns it has taken, for whoever counts them outside the battle (a script's <c>TURNS</c>): in real time two seconds of the clock are one, as the table of times has it.</summary>
    public int TurnsTaken => clocked == null ? core.Turn : clocked.Tick / LiveTimes.ATurn;

    /// <summary>A battle in real time from its opening until its last picture: it has no menu and no line to read on.</summary>
    public bool OnTheClock => clocked != null && !liveClosed;

    /// <summary>Whether the player's gauge is any use to the team they brought: a move somebody has mastered, or a Mega Stone in its own Pokémon's hands with a Key Stone in the bag.</summary>
    public bool GaugeServes => clocked is { } c && (c.GaugeOf(LiveBattle.Mine)?.Mega != null
        || core.PlayerParty.Members.Any(p => !p.IsEgg && (p.Moves.Any(m => m.Mastered) || core.KeyStone && BattleCore.MegaFormOf(p) != null)));

    /// <summary>The player can act: the opening is over and the battle isn't, as far as anything has shown it.</summary>
    public bool LiveFighting => OnTheClock && liveWaits <= 0f && (!clocked!.IsOver || toTell.Count > 0);

    /// <summary>A ball is on its way or rocking, or somebody is Mega Evolving, and everything waits for it.</summary>
    private bool AwaitsTheBall => messageWaitTimer > 0f;

    /// <summary>A Mega Evolution that comes with the opening (a Rogue Mega's) waits until both are out, and the clock less for having waited.</summary>
    private const float MegaAfterOpening = 1f, OpeningAfterAMega = 0.8f;
    private bool megaWaited, megaIsTheFoes;

    /// <summary>Whoever plays the player's hands in place of the keys (the harness's pilot, a test's): asked once a tick.</summary>
    public Func<LiveBattle, LiveInput>? LiveHands { get; set; }

    /// <summary>The way the camera looks while the player walks by it (<see cref="CameraSteering"/>), radians; null when nobody does.</summary>
    public double? LiveStickYaw => LiveFighting && !LiveMenuUp ? Live!.Camera.Yaw : null;

    private BattleCore StartTheClock(CoreSetup rules, LiveTerms terms)
    {
        clockIsTheGames = terms == new LiveTerms();
        clocked = new LiveBattle(rules, terms.Arena, terms.Alone ? null : terms.Mind ?? new LiveMind(), terms.Times);
        return clocked.Core;
    }

    private void OpenTheClock()
    {
        Live = new LiveView(clocked!);
        HUD.MenuState = BattleMenuState.Message;
        TellTheTick();
    }

    /// <summary>A frame of a battle in real time.</summary>
    private void ClockFrame(float dt)
    {
        var view = Live!;
        // A menu open: the clock and the picture stand, and a press is the menu's
        if (LiveMenuUp)
        {
            view.Stand(dt);
            LiveMenuFrame();
            return;
        }
        Anim.Update(dt, (side, slot) => SlotsOf(side).ElementAtOrDefault(slot)?.Pokemon);
        UpdatePendingEffects(dt);
        Voice.Advance(dt);
        float shoulders = (InputManager.IsActionDown(GameAction.PageRight) ? 1f : 0f) - (InputManager.IsActionDown(GameAction.PageLeft) ? 1f : 0f);

        // A ball thrown is watched to its rest with the clock still, and what came of it is told then
        if (AwaitsTheBall)
        {
            messageWaitTimer = Math.Max(0f, messageWaitTimer - dt);
            view.WatchesTheFoe = Anim.Ball != null || megaIsTheFoes;
            view.UpClose = Anim.Ball is { } ball && ball.Age > BattleAnimator.BallArriveTime - 0.2f && ball.Age < BattleAnimator.BallSettleTime(ball.Shakes, ball.Critical) + (ball.Caught ? 9f : 0.25f);
            view.Advance(dt, liveOwed / TickTime, shoulders);
            if (!AwaitsTheBall) TellOn();
            return;
        }
        view.WatchesTheFoe = view.UpClose = Anim.Ball is { Caught: true };
        if (clocked!.IsOver)
        {
            view.Advance(dt, 1f, shoulders);
            liveEnded += dt;
            if (liveEnded >= LiveClosing || liveEnded > LiveClosing / 3f && !Watching && ConfirmPressed) CloseTheClock();
            return;
        }
        if (liveWaits > 0f)
        {
            liveWaits -= dt;
            view.Advance(dt, 0f, shoulders);
            return;
        }
        ReadTheHands();
        if (LiveMenuUp) return;
        liveOwed = Math.Min(liveOwed + dt, TickTime * LiveMostTicks);
        // (the ticks are told by a sum of frames: a hair under a tick is a tick)
        while (liveOwed >= TickTime - 1e-5f && !clocked.IsOver && !AwaitsTheBall)
        {
            liveOwed = Math.Max(0f, liveOwed - TickTime);
            var plays = LiveHands?.Invoke(clocked) ?? held;
            // (what a menu chose goes with whoever plays the rest)
            if (LiveHands != null) plays = plays with { Switch = held.Switch > 0 ? held.Switch : plays.Switch, Item = held.Item ?? plays.Item, ItemOn = held.Item != null ? held.ItemOn : plays.ItemOn, Run = plays.Run || held.Run, Calm = plays.Calm || held.Calm, Gauge = plays.Gauge || held.Gauge };
            clocked.Step(plays);
            SeeWhatTheHandsDid(plays);
            // A press is one tick's; the stick stays where it is
            held = new LiveInput { StickX = held.StickX, StickZ = held.StickZ };
            TellTheTick();
        }
        view.Advance(dt, liveOwed / TickTime, shoulders);
    }

    /// <summary>The keys of the frame, kept until the next tick takes them.</summary>
    private void ReadTheHands()
    {
        if (LiveHands != null) return;
        if (InputManager.IsActionPressed(GameAction.Menu) && OpenLiveMenu(BattleMenuState.Main)) return;
        if (InputManager.IsActionPressed(GameAction.LiveTeam) && OpenLiveMenu(BattleMenuState.SwitchPokemon)) return;
        if (InputManager.IsActionPressed(GameAction.LiveBag) && OpenLiveMenu(BattleMenuState.SelectBagPocket)) return;
        bool gauge = InputManager.IsActionPressed(GameAction.LiveGauge) && clocked!.GaugeOf(LiveBattle.Mine) != null;
        if (gauge && !clocked!.CouldArm().Any())
        {
            gauge = false;
            Live!.Refuse(Text.Of("liveBattle.gaugeNotYet"));
            AudioManager.PlaySound("error");
        }
        else if (gauge) AudioManager.PlaySound("cursor");
        var stick = InputManager.GetStick();
        int told = held.Move;
        for (int slot = 0; slot < 4; slot++) if (InputManager.IsActionPressed(GameAction.LiveMove1 + slot)) told = slot + 1;
        held = held with
        {
            StickX = (sbyte)Math.Clamp(MathF.Round(stick.X * 100f), -100f, 100f),
            StickZ = (sbyte)Math.Clamp(MathF.Round(stick.Y * 100f), -100f, 100f),
            Move = told,
            Dodge = held.Dodge || InputManager.IsActionPressed(GameAction.LiveDodge),
            Target = held.Target ^ InputManager.IsActionPressed(GameAction.LiveTarget),
            Gauge = held.Gauge ^ gauge
        };
    }

    // ---------------------------------------------------------------- the menus

    /// <summary>A menu is open over the battle, with the clock standing: the commands, the team or the bag, which are a battle of turns' own.</summary>
    public bool LiveMenuUp => OnTheClock && HUD.MenuState != BattleMenuState.Message;

    /// <summary>The menu was opened by a key of its own: backing out of it goes back to the fight, not to the commands.</summary>
    private bool menuAlone;

    /// <summary>
    /// Opens the commands (<see cref="BattleMenuState.Main"/>), the team (<see cref="BattleMenuState.SwitchPokemon"/>) or the
    /// bag (<see cref="BattleMenuState.SelectBagPocket"/>) over a battle in real time, whose clock stands while it is open.
    /// False, with a word of why, when it can't be opened now.
    /// </summary>
    public bool OpenLiveMenu(BattleMenuState menu)
    {
        if (!LiveFighting || AwaitsTheBall || LiveMenuUp) return false;
        if (menu == BattleMenuState.SelectBagPocket && WhyNotTheHands() is { } why)
        {
            Refuse(why, BattleMenuState.Message);
            return false;
        }
        menuAlone = menu != BattleMenuState.Main;
        // With nobody out the next one is what the commands are opened for
        HUD.MainMenuIndex = core.At(LiveBattle.Mine).IsActive ? 0 : 2;
        HUD.SwitchMenuIndex = 0;
        HUD.MenuState = menu;
        AudioManager.PlaySound("select");
        return true;
    }

    /// <summary>The menu put away, and the clock goes on with nothing pressed.</summary>
    private void CloseLiveMenu()
    {
        HUD.MenuState = BattleMenuState.Message;
        held = held with { StickX = 0, StickZ = 0 };
    }

    private void LiveMenuFrame()
    {
        if (HUD.MenuState == BattleMenuState.Main && (InputManager.IsActionPressed(GameAction.Cancel) || InputManager.IsActionPressed(GameAction.Menu)))
        {
            AudioManager.PlaySound("cancel");
            CloseLiveMenu();
            return;
        }
        HandleMenuInput();
        if (menuAlone && HUD.MenuState == BattleMenuState.Main) CloseLiveMenu();
    }

    /// <summary>Why nothing can be done with the hands now, bag or run; null when it can.</summary>
    private string? WhyNotTheHands() =>
        !core.At(LiveBattle.Mine).IsActive ? Text.Of("liveBattle.nobodyOut")
        // (what has just been chosen is the next tick's, and there is one pair of hands to do it)
        : clocked!.Tick < clocked.HandsFreeAt || clocked.MyBody.Calling >= 0 || held.Item != null || held.Run || held.Calm ? Text.Of("liveBattle.handsBusy")
        : null;

    /// <summary>The same, for whoever draws the commands.</summary>
    internal string? LiveHandsRefused => WhyNotTheHands();

    /// <summary>One of the four commands on the clock: back to the fight, the bag, the team, or a try at running (a loose Pokémon's calm in its place, as in a turn).</summary>
    private void SelectLiveCommand(int index)
    {
        switch (index)
        {
            case 0:
                CloseLiveMenu();
                return;
            case 2:
                HUD.MenuState = BattleMenuState.SwitchPokemon;
                HUD.SwitchMenuIndex = 0;
                return;
        }
        bool calms = index == 3 && OffersCalm;
        string? why = WhyNotTheHands() ?? (index == 3 && !calms ? IsTrainerBattle ? Text.Of("battle.noThereNoRunning") : core.WhyNot(BattleChoice.Run(LiveBattle.Mine)) : null);
        if (why != null) Refuse(why, BattleMenuState.Main);
        else if (index == 1) HUD.MenuState = BattleMenuState.SelectBagPocket;
        else CommitLive(calms ? BattleChoice.Calm(LiveBattle.Mine) : BattleChoice.Run(LiveBattle.Mine));
    }

    /// <summary>Why one of the team can't be called for now.</summary>
    private string? WhyNotCall(int member) =>
        !core.At(LiveBattle.Mine).IsActive ? core.CanSendIn(core.At(LiveBattle.Mine), member) ? null : Text.Of("battle.thatPokemonCantBe")
        : core.WhyNot(BattleChoice.Switch(LiveBattle.Mine, member)) ?? (clocked!.Tick < clocked.MyBody.SwitchReady || clocked.MyBody.Calling >= 0 ? Text.Of("liveBattle.switchSoon") : null);

    /// <summary>What a menu chose is the next tick's, and the clock goes on.</summary>
    private void CommitLive(BattleChoice choice)
    {
        held = choice.Kind switch
        {
            ChoiceKind.Switch => held with { Switch = choice.SwitchTo + 1 },
            ChoiceKind.Item => held with { Item = choice.Item, ItemOn = choice.SwitchTo + 1 },
            ChoiceKind.Calm => held with { Calm = true },
            _ => held with { Run = true }
        };
        CloseLiveMenu();
    }

    /// <summary>What refused something of the hands' is told, and a thing that wasn't used is back in the bag.</summary>
    private void SeeWhatTheHandsDid(LiveInput did)
    {
        if (did.Item == null && !did.Run || clocked!.Refusal is not { } why) return;
        if (did.Item is { } item && item == held.Item && ItemDatabase.Get(item) is { } data) PlayerInventory.AddItem(data, 1);
        Live!.Refuse(Narration.For(why, BattleSide.Player));
        AudioManager.PlaySound("error");
    }

    // ---------------------------------------------------------------- the log

    /// <summary>What a tick wrote into the log is shown at once, and what is about to land begins its effect.</summary>
    private void TellTheTick()
    {
        foreach (var happening in core.TakeLog()) toTell.Enqueue(happening);
        TellOn();
    }

    /// <summary>Shows what there is to show; a ball thrown keeps the rest back until it has come to rest.</summary>
    private void TellOn()
    {
        while (toTell.Count > 0 && !AwaitsTheBall)
        {
            // A Mega Evolution is watched with the clock standing, and one that opens the battle once both are out
            if (toTell.Peek() is Said lit && lit.Shows.OfType<MegaEvolved>().FirstOrDefault() is { } mega)
            {
                megaIsTheFoes = mega.Place.Side == BattleSide.Enemy;
                bool opens = clocked!.Tick == 0 && !megaWaited;
                messageWaitTimer = opens ? MegaAfterOpening : BattleAnimator.MegaTime;
                megaWaited = true;
                if (opens)
                {
                    liveWaits = OpeningAfterAMega;
                    break;
                }
            }
            var happening = toTell.Dequeue();
            Live!.Tell(happening);
            ruled |= !IsTheClocks(happening);
            if (happening is Said said)
            {
                Live.Say(Narration.For(said.Text, BattleSide.Player));
                showing = said;
                foreach (var shown in said.Shows) Show(shown);
                showing = null;
                foreach (var landing in said.OnImpact) Show(landing);
            }
            else Show(happening);
            // A trainer's own line goes to the feed with their name
            while (interlude.Count > 0)
                if (interlude.Dequeue() is Line line)
                {
                    Live.Say(line.Text, line.Speaker);
                    Voice.Start(line.Voice);
                }
        }
        if (AwaitsTheBall) HoldTheMoves();
        // (and the rules' own Pokémon is the Mega already: the screen's becomes it inside the light)
        if (toTell.Count > 0 || AwaitsTheBall && Anim.Ball == null) return;
        Live!.Read();
        if (ruled) SyncFromCore();
        ruled = false;
        // (the rules have a Pokémon out of sight until its move lands: seen coming down, it is in sight)
        for (int side = 0; side < 2; side++)
        {
            surfacing[side] &= core.At(new Place((BattleSide)side, 0)).IsElsewhere;
            if (surfacing[side]) Anim[(BattleSide)side, 0].Away = false;
        }
        foreach (var place in new[] { LiveBattle.Mine, LiveBattle.Foe })
        {
            LetTheMoveGo(place);
            SeeTheRecall(place);
        }
        HearTheHands();
        // The player's loss is cheered by the other side, as in a battle of turns
        if (Result == BattleResult.PlayerDefeat && Scene) Anim.Cheer(BattleSide.Enemy);
    }

    /// <summary>The clock standing for a ball, a move's effect that has set off waits too: it is begun again as the clock goes on.</summary>
    private void HoldTheMoves()
    {
        for (int side = 0; side < 2; side++)
        {
            if (letGo[side] is not { Act: { } act, Told: false } let || act.LandsAt <= clocked!.Tick) continue;
            if (let.Cue is { } cue) Anim.Drop(cue);
            Anim[(BattleSide)side, 0].AttackAge = -1f;
            letGo[side] = default;
        }
    }

    private static bool IsTheClocks(BattleEvent e) => e is Moved or WindingUp or Laid or WindUpBroken or Landed or Sim.Dodged or Cooldown or TrainerStruck;

    // ---------------------------------------------------------------- moves

    /// <summary>
    /// A move's effect, its sound and its user's strike begin a third of a second before the move lands, so that they
    /// land with it; a quicker move begins them part-way. What it comes to is known only as it lands (<see cref="SettleTheMove"/>).
    /// </summary>
    private void LetTheMoveGo(Place place)
    {
        ref var let = ref letGo[(int)place.Side];
        if (clocked!.BodyOf(place).Act is not { } act || let.Act == act) return;
        float lands = (act.LandsAt - clocked.Tick) * TickTime;
        if (lands > BattleAnimator.ImpactTime) return;
        float age = Math.Max(0f, BattleAnimator.ImpactTime - lands);
        bool aimed = act.Shape.Shape != LiveShape.Self;
        var to = aimed ? (place == LiveBattle.Mine ? LiveBattle.Foe : LiveBattle.Mine) : place;
        let = (act, null, false);
        MoveHeard(act.Move.Data.Name, act.Move.Type, place);
        if (!Scene) return;
        // Whoever went up, under or out of sight for it is seen coming back as it comes down on its mark
        if (Anim[place.Side, place.Slot].Away)
        {
            Anim.ComeBack(place.Side, place.Slot);
            surfacing[(int)place.Side] = true;
        }
        Anim.Attack(place.Side, place.Slot, act.Move.Category);
        Anim[place.Side, place.Slot].AttackAge = age;
        Anim.SubstituteAside(place.Side, place.Slot);
        var cue = Anim.Cue(new EffectCue
        {
            Kind = CueKind.Move, Move = act.Move.Data.Name, Type = act.Move.Type, Category = act.Move.Category,
            FromSide = place.Side, FromSlot = place.Slot, ToSide = to.Side, ToSlot = to.Slot, Terrain = terrain
        });
        cue.Age = age;
        let.Cue = cue;
    }

    /// <summary>The move whose effect a cue is, for whoever draws it from its shape; null for any other cue.</summary>
    internal LiveAct? LiveActOf(EffectCue cue) => letGo[0].Cue == cue ? letGo[0].Act : letGo[1].Cue == cue ? letGo[1].Act : null;

    /// <summary>The rules tell what a move that has landed came to: its effect, already playing, takes it over.</summary>
    /// <returns>Whether it was the move let go; another's (a Dancer's, a move sent back) plays as in a battle of turns.</returns>
    private bool SettleTheMove(MoveShown move)
    {
        if (lungedForResearch.Remove(move.From) && At(move.From).Pokemon is { } user) Pokedex.Research.Tell(user.Species, ResearchKind.MoveUsed, move.Move);
        ref var let = ref letGo[(int)move.From.Side];
        if (let.Act is not { } act || act.Move.Data.Name != move.Move || clocked!.Tick > act.LandsAt) return false;
        if (let.Told) return true;
        let.Told = true;
        if (let.Cue is { } cue)
        {
            // Nobody sees it go wide: it lands on the bare ground of its shape
            cue.Blocked |= move.Blocked || move.Missed;
            cue.Critical = move.Critical && !cue.Blocked;
            cue.SuperEffective = move.SuperEffective && !cue.Blocked;
        }
        if (move.Category != MoveCategory.Status && !move.Missed && !move.Blocked && move.To != move.From && Anim[move.To.Side, move.To.Slot].BehindDoll)
            Anim.SubstituteHit(move.To.Side, move.To.Slot);
        if (move.Critical && !move.Missed && !move.Blocked) Haptics.Play(Haptics.Critical);
        return true;
    }

    /// <summary>What a battle in real time shows in its own way.</summary>
    /// <returns>Whether that is all of it.</returns>
    private bool ShowOnTheClock(BattleEvent happening)
    {
        switch (happening)
        {
            case WindingUp or Laid or Moved or Cooldown:
                return true;
            case Landed landed:
                if (!landed.OnTheFoe && letGo[(int)landed.Place.Side] is { Act.Shape.Shape: not LiveShape.Self, Cue: { } empty }) empty.Blocked = true;
                return true;
            case Sim.Dodged:
                return true;
            case WindUpBroken broken:
            {
                ref var let = ref letGo[(int)broken.Place.Side];
                if (let.Cue is { } cue && let.Act is { } act && act.LandsAt >= clocked!.Tick)
                {
                    Anim.Drop(cue);
                    Anim[broken.Place.Side, broken.Place.Slot].AttackAge = -1f;
                }
                let = default;
                return true;
            }
            case TrainerStruck:
                AudioManager.PlaySound("live_trainer_hit");
                return true;
            case Lunged lunged:
                // (the strike began before the landing: LetTheMoveGo)
                if (Researching && lunged.Place.Side == BattleSide.Player) lungedForResearch.Add(lunged.Place);
                return true;
            case MoveShown move:
                return SettleTheMove(move);
            case Charging:
                // Getting ready is the wind-up's own crouch
                return true;
            case HpChanged bite when OnAMomentsLine:
                // A bite's HP lands with its line: a third of a second later a blow may have fallen, or somebody else come in
                if (At(bite.Place).Pokemon is { } bitten)
                {
                    bitten.CurrentHP = bite.Hp;
                    if (bite.Place.Side == BattleSide.Enemy && RedAt(bitten, bite.Hp)) SayABeastWord(bitten, inTheRed: true);
                }
                return true;
            case Recalled recalled when recalling[(int)recalled.Place.Side]:
                // Seen going since it was called (SeeTheRecall)
                recalling[(int)recalled.Place.Side] = false;
                return true;
            case LevelRose level:
            {
                var grown = mirror.Shown(level.Pokemon);
                if (!leveledUpPokemon.Contains(grown)) leveledUpPokemon.Add(grown);
                if (Researching) Pokedex.Research.Tell(grown.Species, ResearchKind.Leveled);
                grown.TakeStats(level.After);
                AudioManager.PlayFanfare(MusicRole.FanfareLevelUp);
                return true;
            }
            case MoveWanted wanted:
                wantedAfter.Add((wanted, wantedShown++));
                return true;
        }
        return false;
    }

    /// <summary>A Pokémon called back goes into its ball while the driver has it going, and stands there again if something held it after all.</summary>
    private void SeeTheRecall(Place place)
    {
        int side = (int)place.Side;
        bool called = clocked!.BodyOf(place).Calling >= 0 && core.At(place).IsActive;
        if (called == recalling[side]) return;
        recalling[side] = called;
        if (called)
        {
            Anim.Recall(place.Side, place.Slot);
            Anim[place.Side, place.Slot].RecallAge = RecallFrom;
            Sound("recall", place.Side);
        }
        else if (core.At(place).IsActive && At(place).Pokemon is { } stays) Anim.Appear(place.Side, stays, place.Slot);
    }

    /// <summary>A side-step's whoosh, and the tick of a move that has come back.</summary>
    private void HearTheHands()
    {
        foreach (var place in new[] { LiveBattle.Mine, LiveBattle.Foe })
        {
            int until = clocked!.BodyOf(place).DodgesUntil;
            if (until <= clocked.Tick || until <= sideStepUntil[(int)place.Side]) continue;
            sideStepUntil[(int)place.Side] = until;
            Sound("live_dodge", place.Side);
        }
        if (core.At(LiveBattle.Mine).Pokemon is not { } mine || !core.At(LiveBattle.Mine).IsActive) return;
        for (int slot = 0; slot < Math.Min(4, mine.Moves.Count); slot++)
        {
            bool isAway = clocked!.ReadyAt(mine, slot) > clocked.Tick;
            if (isAway) away.Add(slot);
            else if (away.Remove(slot) && !clocked.IsOver) AudioManager.PlaySound("live_ready");
        }
    }

    // ---------------------------------------------------------------- the end

    /// <summary>The battle's last picture is over: what is left to ask is asked as in a battle of turns, and it is over.</summary>
    private void CloseTheClock()
    {
        liveClosed = true;
        SyncFromCore();
        // (a move that doesn't fit is the player's to choose, not the watcher's)
        if (wantedAfter.Count == 0 || Watching) return;
        foreach (var (wanted, place) in wantedAfter) steps.Enqueue(new Happening(() => WantMove(wanted, place)));
        playingTheLog = true;
        HUD.MenuState = BattleMenuState.Message;
        Pump();
    }
}
