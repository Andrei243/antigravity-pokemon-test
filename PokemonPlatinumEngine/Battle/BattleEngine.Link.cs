using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Battle.Sim.Link;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle;

// A link battle on screen (plan 28 · I3, the screen's half): a face fed from a link client, with no rules of its own.
public partial class BattleEngine
{
    private readonly LinkScreenFeed? link;

    // The question the server asked, as the screen asks it (its places on the player's side), while it stands
    private LinkAsk? linkAsk;

    /// <summary>
    /// A link battle (plan 28 · I3): what this screen plays comes from the server through a link client, and its
    /// choices go back the same way. Nothing on this machine works a turn out: the face's own <see cref="Core"/> is a
    /// stage that holds the places and is never started, asked or answered (its log stays empty), and what may be
    /// answered is what the server said each place may (<see cref="PlaceOptions"/>).
    /// </summary>
    public bool IsLink => link != null;

    /// <summary>The lines still to be shown after the one on screen (a tool waits on a battle's last line with it).</summary>
    public int LinesToCome => steps.Count(s => s is Line) + interlude.Count(s => s is Line);

    /// <summary>The link client this screen plays, in a link battle.</summary>
    public LinkClient? LinkClient => link?.Client;

    /// <summary>
    /// The screen waits for the other player (plan 28 · I3; style guide, "Battle panels", "Waiting for the other player"):
    /// everything sent has been shown, nothing is asked of this player, and the battle isn't over.
    /// </summary>
    public bool WaitingForOther => link != null && HUD.MenuState == BattleMenuState.Waiting;

    /// <summary>The line the screen shows while it waits: "Waiting for {name}…", empty otherwise.</summary>
    public string WaitingLine => WaitingForOther ? Text.Of("linkRoom.waiting", ("player", FoeSideNames())) : "";

    /// <summary>The other side as the waiting line names it: one player, or both trainers of a battle of four (plan 13 · V21).</summary>
    private string FoeSideNames()
    {
        string first = link!.Client.Hello?.FoeName ?? "";
        return link.Client.Seats is { } seats ? BattleCore.JoinNames(new[] { first, seats.FoePartnerName }) : first;
    }

    /// <summary>
    /// A link battle's screen (plan 28 · I3): plays <paramref name="client"/>'s view as it comes and answers what the
    /// server asks through the menus. The client must have been greeted (its team and the foe's preview known) and must
    /// not answer by itself. Side B's view is turned round, so whoever chooses sees the battle from their own side.
    /// </summary>
    /// <param name="playerLook">Who stands on the player's platform (their look); the class's look when null.</param>
    /// <param name="foeLook">Who stands across the field.</param>
    /// <param name="partnerLook">Who stands beside the player in a battle of four (plan 13 · V21).</param>
    /// <param name="foePartnerLook">And beside the one across the field.</param>
    public static BattleEngine ForLink(LinkClient client, bool scene = true, string? playerLook = null, string? foeLook = null,
        string? partnerLook = null, string? foePartnerLook = null)
    {
        if (client.Hello is not { } hello) throw new System.InvalidOperationException("The room hasn't greeted this player yet");
        client.AnswersByItself = false;
        var mine = new Party();
        foreach (var p in client.Own) mine.Add(p);
        Trainer Seat(string name, IEnumerable<Pokemon> team)
        {
            var seated = new Trainer
            {
                Id = "link_" + name,
                Name = name,
                TrainerClass = LinkSetup.PlayerClass,
                Look = null,
                DoubleBattle = hello.Room.Format == BattleFormat.Double
            };
            foreach (var p in team) seated.Party.Add(p);
            return seated;
        }
        // A foe is known by its preview: its bar is drawn on its stand-in's own scale, full until the view says otherwise
        foreach (var standIn in client.FoeStandIns) standIn.CurrentHP = standIn.MaxHP;
        // A battle of four (plan 13 · V21): the foe's preview is its two trainers' one after the other, and this side's
        // second trainer stands in its second place, chosen for through the same menus as a friend's (V20)
        var seats = client.Seats;
        var foes = seats == null
            ? new List<Trainer> { Seat(hello.FoeName, client.FoeStandIns) }
            : new List<Trainer> { Seat(hello.FoeName, client.FoeStandIns.Take(seats.FoeSplit)), Seat(seats.FoePartnerName, client.FoeStandIns.Skip(seats.FoeSplit)) };
        var setup = new BattleSetup
        {
            PlayerParty = mine,
            Inventory = new Inventory(),
            Pokedex = new Pokedex(),
            Trainers = foes,
            Partner = seats == null ? null : Seat(seats.Partner.Name, client.PartnerOwn),
            FriendPartner = seats != null,
            Format = hello.Room.Format,
            // The stage is never started: it draws nothing, from these dice or the game's
            Random = new BattleRandom(0),
            Rules = Ruleset.Of(hello.Room.Rules),
            PlayerName = client.Name,
            PlayerLook = playerLook,
            Frontier = true,
            Scene = scene
        };
        var face = new BattleEngine(setup, null, new LinkScreenFeed(client));
        // The other player stands across the field in their own look, where the screen was told it
        if (foeLook != null) face.Anim.EnemyTrainer = foeLook;
        if (seats != null)
        {
            if (partnerLook != null) face.Anim.PartnerTrainer = partnerLook;
            if (foePartnerLook != null) face.Anim.EnemyTrainer2 = foePartnerLook;
        }
        return face;
    }

    /// <summary>
    /// The screen is played along unseen (plan 13 · V12: the player not at the controls of a battle at one machine):
    /// it reads no key, its lines go on by themselves, and a question waits for its own player to come to the screen.
    /// </summary>
    public bool Unseen { get; set; }

    private void UnseenFrame(float dt)
    {
        if (IsLearningMove || offerPanel) return;
        if (waitingForMessageConfirm)
        {
            ConfirmMessage();
            return;
        }
        if (messageWaitTimer > 0f)
        {
            messageWaitTimer -= dt;
            if (messageWaitTimer <= 0f) Pump();
            return;
        }
        if (HUD.MenuState == BattleMenuState.Message) Pump();
    }

    /// <summary>Takes in what the server has sent: the view's new events are played, and a question waiting is opened once they have been.</summary>
    private void PumpLink()
    {
        if (link == null) return;
        link.Client.Pump();
        // An answer the server refused: its reason said, and the same question opened again
        if (link.Client.Refusals.Count > refusalsSeen)
        {
            string reason = link.Client.Refusals[^1];
            refusalsSeen = link.Client.Refusals.Count;
            if (HUD.MenuState == BattleMenuState.Waiting && link.Standing is { } again)
            {
                linkAsk = null;
                AudioManager.PlaySound("error");
                QueueMessage(reason, () => LinkReopen(again));
                Play(new List<BattleEvent>());
                Pump();
                return;
            }
        }
        var fresh = link.TakeEvents();
        if (fresh.Count > 0)
        {
            // A question already open stands until its lines come (it can't: the server asks only after a turn's lines)
            Play(fresh);
            Pump();
            return;
        }
        // Nothing new to show: a question that came on its own opens now
        if (HUD.MenuState == BattleMenuState.Waiting && !playingTheLog) LinkLogPlayed();
    }

    /// <summary>
    /// Everything the server sent has been shown (the link's <see cref="LogPlayed"/>): the question it asks this player
    /// opens, or the screen waits for the other player, or the battle is over.
    /// </summary>
    private void LinkLogPlayed()
    {
        SyncFromView();
        if (Result != BattleResult.None) return;
        linkAsk = link!.TakeAsk() ?? (linkAsk != null && link.Standing?.Number == linkAsk.Number ? linkAsk : null);
        if (linkAsk != null) TakeTheLists(linkAsk);
        switch (linkAsk?.Request)
        {
            case ActionRequest:
                BeginChoosing();
                break;
            case ReplacementRequest replacement:
                replacing = true;
                menuSlot = replacement.Place.Slot;
                HUD.SwitchMenuIndex = 0;
                HUD.MenuState = BattleMenuState.SwitchPokemon;
                break;
            default:
                // Nothing asked of this player: the other one is choosing
                currentMessage = "";
                waitingForMessageConfirm = false;
                HUD.MenuState = BattleMenuState.Waiting;
                break;
        }
    }

    /// <summary>
    /// The player's own Pokémon take the move lists the question brings (<see cref="LinkMoveList"/>): only now, with
    /// everything before the question shown, so no list changes ahead of the line that tells of it.
    /// </summary>
    private static void TakeTheLists(LinkAsk ask)
    {
        foreach (var (pokemon, moves) in ask.Lists ?? System.Array.Empty<LinkMoveList>())
        {
            for (int i = 0; i < moves.Count; i++)
            {
                var (name, pp, ups) = moves[i];
                if (i < pokemon.Moves.Count && pokemon.Moves[i].Name == name)
                {
                    // The same move stays the one it was: only what it has left changes
                    pokemon.Moves[i].PPUps = ups;
                    pokemon.Moves[i].CurrentPP = pp;
                    continue;
                }
                var move = MoveDatabase.Create(name);
                move.PPUps = ups;
                move.CurrentPP = pp;
                if (i < pokemon.Moves.Count) pokemon.Moves[i] = move;
                else pokemon.Moves.Add(move);
            }
            if (pokemon.Moves.Count > moves.Count) pokemon.Moves.RemoveRange(moves.Count, pokemon.Moves.Count - moves.Count);
        }
    }

    // The server's refusals already said
    private int refusalsSeen;

    /// <summary>A question asked again after a refusal: opened as it was first opened.</summary>
    private void LinkReopen(LinkAsk ask)
    {
        linkAsk = ask;
        TakeTheLists(ask);
        if (ask.Request is ReplacementRequest replacement)
        {
            replacing = true;
            menuSlot = replacement.Place.Slot;
            HUD.SwitchMenuIndex = 0;
            HUD.MenuState = BattleMenuState.SwitchPokemon;
        }
        else BeginChoosing();
    }

    /// <summary>Whether the menus may act: outside a link battle always; in one, only while the server's question is open.</summary>
    private bool MayChoose => link == null || linkAsk != null;

    /// <summary>The screen's places as the view has told them: the rules' copies are no part of a link battle.</summary>
    private void SyncFromView()
    {
        foreach (var b in AllBattlers)
            Anim.Conditions.Settle(b.Place, ConditionLooks.RulesHave(b));
    }

    /// <summary>The question standing, as the screen asks it: the server's in a link battle, the rules' otherwise.</summary>
    private BattleRequest? Asking => link != null ? linkAsk?.Request : core.Request;

    /// <summary>What the server said a place of the player's may answer with; null outside a link battle.</summary>
    private PlaceOptions? OptionsFor(Place place) => linkAsk?.Options.FirstOrDefault(o => o.Place == place);

    /// <summary>The moves the place may use this turn as the server allows them.</summary>
    private List<Move> LinkUsableMoves(Battler b)
    {
        var options = OptionsFor(b.Place);
        if (options == null || b.Pokemon == null) return new List<Move>();
        return options.Moves.Where(i => i >= 0 && i < b.Pokemon.Moves.Count).Select(i => b.Pokemon.Moves[i]).ToList();
    }

    /// <summary>Why the server won't take this move; null when it will.</summary>
    private string? LinkWhyNotMove(Battler b, int index) =>
        OptionsFor(b.Place) is { } options && options.Moves.Contains(index) ? null
            : Text.Of("linkRoom.moveRefused", ("pokemon", b.Pokemon?.DisplayName ?? ""), ("move", b.Pokemon is { } p && index < p.Moves.Count ? p.Moves[index].DisplayName : ""));

    /// <summary>Why the server won't take this switch; null when it will.</summary>
    private string? LinkWhyNotSwitch(Battler b, int partyIndex) =>
        OptionsFor(b.Place) is { } options && options.Switches.Contains(partyIndex) ? null : Text.Of("linkRoom.switchRefused", ("pokemon", b.Pokemon?.DisplayName ?? ""));

    /// <summary>
    /// The screen's answer goes to the server (turned back for side B), or the match is given up where RUN was answered
    /// yes; then the screen waits for what the server sends next.
    /// </summary>
    private void SubmitToLink(IReadOnlyList<BattleChoice> answer)
    {
        AudioManager.PlaySound("select");
        if (answer.Any(c => c.Kind is ChoiceKind.Run or ChoiceKind.Forfeit)) link!.Client.Forfeit();
        else link!.Answer(answer);
        linkAsk = null;
        replacing = false;
        currentMessage = "";
        waitingForMessageConfirm = false;
        HUD.MenuState = BattleMenuState.Waiting;
        // The server may already have everything (the other player answered first): what it sent is shown at once
        PumpLink();
    }
}
