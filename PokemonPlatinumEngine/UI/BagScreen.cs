using System;
using System.Collections.Generic;
using System.Linq;
using Raylib_cs;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>What can be done with the item under the cursor.</summary>
public enum BagAction { Use, Give, Toss, Register, Deselect, Cancel, Open }

/// <summary>
/// The bag: Platinum's eight pockets as tabs, the pocket's items as a list and the chosen item beside it. The A
/// button opens what can be done with an item (USE, GIVE, TOSS, CANCEL); using or giving goes on to the party to
/// pick a Pokémon, and an item used on one move (an Ether, a PP Up) to that Pokémon's moves. A TM or an HM is
/// taught to the Pokémon picked, and a Pokémon that knows four moves already is asked which to forget, as it is
/// for a move a Rare Candy's level brings (plan 06 · R11). Its logic takes no input (<see cref="MovePocket"/>,
/// <see cref="MoveCursor"/>, <see cref="Confirm"/>, <see cref="Cancel"/>), so tests and the harness drive it. Up or
/// down kept down runs on through a pocket's list (<see cref="HeldKey"/>).
/// </summary>
public class BagScreen
{
    private const float AppearTime = 0.3f, ChoiceAppearTime = 0.35f;

    /// <summary>How many rows of a pocket show at once.</summary>
    public const int VisibleRows = 8;

    /// <summary>Platinum's pockets, in its order, and after them Carpathia's MASKS (plan 46 · CP13).</summary>
    public static readonly ItemPocket[] AllPockets =
    {
        ItemPocket.Items, ItemPocket.Medicine, ItemPocket.PokeBalls, ItemPocket.TMsAndHMs,
        ItemPocket.Berries, ItemPocket.Mail, ItemPocket.BattleItems, ItemPocket.KeyItems, ItemPocket.Masks
    };

    private static readonly ItemPocket[] PlatinumPockets = AllPockets[..^1];

    /// <summary>
    /// The bag holds a winter mask (plan 46 · CP13): the MASKS pocket shows after the key items. Set every frame by the
    /// engine, as <see cref="Sorting"/> is; with none held the bag is Platinum's eight pockets, as it always was.
    /// </summary>
    public bool ShowsMasks { get; set; }

    /// <summary>The pockets the bag shows now, in their order.</summary>
    public ItemPocket[] Pockets => ShowsMasks ? AllPockets : PlatinumPockets;

    // Each pocket remembers where its cursor was, as in the games
    private readonly int[] cursors = new int[AllPockets.Length], firsts = new int[AllPockets.Length];
    private readonly HeldKey upDown = new();
    private readonly CursorTick tick = new();
    private float openAge;

    public ItemPocket CurrentPocket { get; set; } = ItemPocket.Items;
    public bool IsActive { get; set; } = false;

    private int PocketIndex => Math.Max(0, Array.IndexOf(AllPockets, CurrentPocket));

    /// <summary>Where the open pocket stands among those shown.</summary>
    private int ShownIndex => Math.Max(0, Array.IndexOf(Pockets, CurrentPocket));

    public int SelectedIndex
    {
        get => cursors[PocketIndex];
        set => cursors[PocketIndex] = value;
    }

    /// <summary>The first row of the pocket's list that shows: it follows the cursor (<see cref="UiNav.Window"/>).</summary>
    public int FirstRow => firsts[PocketIndex];

    /// <summary>What can be done with the chosen item, while its menu is up (null otherwise), and the cursor in it.</summary>
    public IReadOnlyList<BagAction>? Actions { get; private set; }
    public int ActionIndex { get; private set; }

    // An item that goes to one Pokémon of the player's choosing waits here while they pick
    private ItemData? choosingFor;
    private bool giving;
    private float choiceAge;
    private EvolutionRequest? request;

    /// <summary>The Pokémon the cursor is on while an item waits for its target.</summary>
    public int TargetIndex { get; private set; }

    /// <summary>The item waiting for the player to pick a Pokémon (null: the bag itself is showing).</summary>
    public ItemData? ChoosingFor => choosingFor;

    /// <summary>Whether the waiting item is to be given to hold rather than used.</summary>
    public bool Giving => giving;

    /// <summary>
    /// The key item kept ready on the item button (the original's registered item, its Y button), by name; the game
    /// sets it as the bag opens and saves it.
    /// </summary>
    public string? Registered { get; set; }

    /// <summary>The Repel's steps and the flute (plan 06 · R11): the game hands its own over as the bag opens.</summary>
    public EncounterAids Aids { get; set; } = new();

    /// <summary>The player's name, for what the bag says when a Repel or a flute is used.</summary>
    public string PlayerName { get; set; } = PlayerIdentity.Name;

    // ---- throwing items away

    /// <summary>True while the bag asks how many of the chosen item to throw away, and the number chosen so far.</summary>
    public bool Tossing { get; private set; }
    public int TossCount { get; private set; } = 1;

    // ---- an item used on one move

    /// <summary>True while the item waits for one of the chosen Pokémon's moves (an Ether, a PP Up), and the cursor on them.</summary>
    public bool ChoosingMove { get; private set; }
    public int MoveIndex { get; private set; }

    // ---- a key item's list to choose from (plan 06 · R29b: the Rotom Catalog, the Zygarde Cube)

    /// <summary>The rows the item offers for the chosen Pokémon while it waits for one (null otherwise), and the cursor on them.</summary>
    public IReadOnlyList<string>? Options { get; private set; }
    public int OptionIndex { get; private set; }

    // ---- teaching a move to a Pokémon that knows four

    private readonly Queue<(Pokemon Pokemon, string Move, ItemData? Machine)> toTeach = new();
    private (Pokemon Pokemon, string Move, ItemData? Machine)? teaching;
    private Pokemon? grownByCandy;
    private EvolutionContext? candyContext;

    /// <summary>The Pokémon being taught and the move it wants, while the bag asks which move to forget (null otherwise).</summary>
    public (Pokemon Pokemon, string Move, ItemData? Machine)? Teaching => teaching;

    /// <summary>The cursor of the "forget which move?" panel: 0 to 3 a move, 4 "don't learn it".</summary>
    public int ForgetIndex { get; private set; }

    // ---- a level a Rare Candy gave

    /// <summary>
    /// The level-up panel over the team's cards (plan 08 · P5), while a Rare Candy's level is being shown: the same
    /// panel a battle shows, with the stats the Pokémon had and has. The move the level brings and its evolution
    /// wait for its two presses (<see cref="ConfirmLevelUp"/>). Null otherwise.
    /// </summary>
    public LevelUpPanel? LevelUp { get; private set; }

    // What the level taught into a free place, to tell once the panel has been read
    private string? taughtByCandy;

    // An item used in the field itself (the Bicycle, a rod, an Escape Rope), for the game to carry out once the bag closes
    private ItemData? usedInField;

    /// <summary>Hands over the item chosen to be used in the field, once: the bag has closed for it.</summary>
    public ItemData? TakeFieldUse()
    {
        var item = usedInField;
        usedInField = null;
        return item;
    }

    /// <summary>Hands over the evolution an item has just set off, once.</summary>
    public EvolutionRequest? TakeEvolution()
    {
        var taken = request;
        request = null;
        return taken;
    }

    // ---- an item chosen for a script (plan 06 · R14a: a berry to plant, a mulch to lay)

    /// <summary>What a script has asked the bag to choose (<c>berries</c>, <c>mulch</c>); null while the bag is the player's own.</summary>
    public string? PickingFor { get; private set; }

    private ItemData? picked;
    private bool pickClosed;

    /// <summary>Opens the bag on the pocket of what a script asks for: A on an item that fits chooses it and closes the bag, B closes it with nothing.</summary>
    public void OpenToPick(string what)
    {
        Open();
        PickingFor = what;
        CurrentPocket = what is "mulch" or "gift" ? ItemPocket.Items : ItemPocket.Berries;
    }

    /// <summary>
    /// Whether an item is what a script asked for: a berry that grows, a mulch, or a gift (anything that can be handed over:
    /// no key item, TM or HM, plan 21 · H11, part c's Lilycove Lady).
    /// </summary>
    public static bool Fits(string what, ItemData item) => what switch
    {
        "mulch" => Overworld.BerryPatches.MulchOf(item.Name) != Overworld.Mulch.None,
        "gift" => item.Pocket is not (ItemPocket.KeyItems or ItemPocket.TMsAndHMs or ItemPocket.Masks),
        // A meal of the care close-up (plan 35 · BN3): a berry or a treat (the treats are in the Items pocket)
        "meal" => item.Berry != null || item.Treat != null,
        _ => item.Berry != null
    };

    /// <summary>Once the bag has closed on a script's choice: true, and the item chosen (null for none). Once.</summary>
    public bool TakePick(out ItemData? item)
    {
        item = picked;
        if (!pickClosed) return false;
        pickClosed = false;
        picked = null;
        return true;
    }

    public void Open()
    {
        IsActive = true;
        PickingFor = null;
        picked = null;
        pickClosed = false;
        CurrentPocket = ItemPocket.Items;
        Array.Clear(cursors);
        Array.Clear(firsts);
        Actions = null;
        choosingFor = null;
        Tossing = false;
        ChoosingMove = false;
        Options = null;
        teaching = null;
        toTeach.Clear();
        LevelUp = null;
        taughtByCandy = null;
        openAge = 0f;
        upDown.Release();
    }

    /// <summary>Opens the bag again where it was left, pocket and cursors and all: back from the Poffin Case (plan 06 · R14c).</summary>
    public void Resume()
    {
        IsActive = true;
        Actions = null;
        openAge = AppearTime;
    }

    public void Close()
    {
        if (PickingFor != null) pickClosed = true;
        PickingFor = null;
        IsActive = false;
        Actions = null;
        choosingFor = null;
        Tossing = false;
        ChoosingMove = false;
        Options = null;
        LevelUp = null;
        taughtByCandy = null;
    }

    // ---------------------------------------------------------------- the pocket's order (plan 12 · Q13)

    /// <summary>Whether the pockets can be put in order and the shoulders jump by letter: the options' BOXES ANYWHERE row, set each frame by the engine.</summary>
    public bool Sorting { get; set; }

    /// <summary>
    /// The level the run's cap holds the player's Pokémon to now (plan 13 · V3), null for none, set each frame by the engine:
    /// a Rare Candy or an Exp. Candy refuses a Pokémon on the cap's level and says why, and is NOT ABLE on its card.
    /// </summary>
    public int? RunCap { get; set; }

    /// <summary>
    /// The moves the Zygarde Cube may teach, as the game's Cores have unlocked them (plan 23, the Cores' own moves; set each
    /// frame by the engine from <see cref="FormChanges.CubeMovesFor"/>); all five until told otherwise.
    /// </summary>
    public IReadOnlyList<string> CubeMoves { get; set; } = FormChanges.CubeMoves;

    /// <summary>Under the Nuzlocke (plan 13 · V4), set each frame by the engine: no revive is used, and the bag says why.</summary>
    public bool NoRevives { get; set; }

    /// <summary>Turns the pocket to its next order (as taken, A to Z, most first), the cursor staying on the item it was on.</summary>
    public void CycleOrder(Inventory inventory)
    {
        if (!Sorting || Actions != null || Tossing || choosingFor != null) return;
        var items = inventory.GetPocketItems(CurrentPocket);
        var kept = items.Count > 0 ? items[Math.Min(SelectedIndex, items.Count - 1)] : null;
        inventory.SetOrder(CurrentPocket, inventory.NextOrder(CurrentPocket));
        var after = inventory.GetPocketItems(CurrentPocket);
        SelectedIndex = kept == null ? 0 : Math.Max(0, after.IndexOf(kept));
        Follow(after.Count);
        AudioManager.PlaySound("page");
    }

    /// <summary>The initial a name is filed under.</summary>
    internal static char InitialOf(ItemStack stack) => stack.Data.DisplayName.Length > 0 ? char.ToUpperInvariant(stack.Data.DisplayName[0]) : ' ';

    /// <summary>
    /// A shoulder button in the list (plan 12 · Q13): in A TO Z to the first item of the next or the previous initial letter (the
    /// first of the letter it is on when it is further down), in any other order a page of rows on. Stops at either end.
    /// </summary>
    public void JumpLetter(Inventory inventory, int step)
    {
        if (!Sorting || step == 0 || Actions != null || Tossing || choosingFor != null) return;
        var items = inventory.GetPocketItems(CurrentPocket);
        if (items.Count == 0) return;
        int from = Math.Min(SelectedIndex, items.Count - 1), to = from;
        if (inventory.OrderOf(CurrentPocket) == BagOrder.Name && CurrentPocket != ItemPocket.TMsAndHMs)
        {
            char here = InitialOf(items[from]);
            if (step > 0)
            {
                while (to < items.Count - 1 && InitialOf(items[to]) == here) to++;
                if (InitialOf(items[to]) == here) to = from;
            }
            else
            {
                while (to > 0 && InitialOf(items[to - 1]) == here) to--;
                if (to == from && to > 0)
                {
                    char before = InitialOf(items[to - 1]);
                    while (to > 0 && InitialOf(items[to - 1]) == before) to--;
                }
            }
        }
        else to = Math.Clamp(from + step * VisibleRows, 0, items.Count - 1);
        if (to == from) return;
        SelectedIndex = to;
        Follow(items.Count);
        AudioManager.PlaySound("cursor");
    }

    // ---------------------------------------------------------------- moving about

    /// <summary>To the next or the previous pocket, wrapping round; each keeps its own cursor.</summary>
    public void MovePocket(int step)
    {
        if (step == 0 || Actions != null || Tossing) return;
        CurrentPocket = Pockets[UiNav.Wrap(ShownIndex, step, Pockets.Length)];
        AudioManager.PlaySound("page");
    }

    /// <summary>
    /// Up or down the pocket's list (or the item's actions while they are up), wrapping round. In the list a step
    /// that comes from a key kept down (<paramref name="held"/>) stops at either end instead.
    /// </summary>
    public void MoveCursor(int step, int count, bool held = false)
    {
        if (step == 0 || Tossing) return;
        if (Actions != null)
        {
            ActionIndex = UiNav.Wrap(ActionIndex, step, Actions.Count);
            AudioManager.PlaySound("cursor");
            return;
        }
        if (count <= 0) return;
        int from = Math.Min(SelectedIndex, count - 1);
        int next = held ? Math.Clamp(from + step, 0, count - 1) : UiNav.Wrap(from, step, count);
        if (held && next == from) return;
        SelectedIndex = next;
        Follow(count);
        if (tick.Sounds(held)) AudioManager.PlaySound("cursor");
    }

    /// <summary>Keeps the cursor inside the pocket and the list's window on the cursor.</summary>
    internal void Follow(int count)
    {
        SelectedIndex = Math.Clamp(SelectedIndex, 0, Math.Max(0, count - 1));
        firsts[PocketIndex] = UiNav.Window(firsts[PocketIndex], SelectedIndex, count, VisibleRows);
    }

    // ---------------------------------------------------------------- what an item can do

    /// <summary>
    /// Items used on one Pokémon: medicine and the berries that heal (by their use parameters, <see cref="ItemUse"/>),
    /// Rare Candies, vitamins and EV berries, what evolves a Pokémon, the Gracidea, TMs and HMs, and treats.
    /// </summary>
    public static bool CanUse(ItemData item) =>
        ItemUse.IsUsedOnPokemon(item) || Evolution.IsUsedToEvolve(item) || EffortRules.IsEffortItem(item)
        || item.FieldUse == "Gracidea" || MoveTeaching.IsMachine(item) || LaterItemUse.Handles(item) || FormChanges.Handles(item)
        || item.Treat != null;

    /// <summary>
    /// The care book and the day it is (plan 35 · BN3), set each frame by the engine: a treat used on a Pokémon of the team is a
    /// meal of its day. A bag nobody gave the book writes in one of its own.
    /// </summary>
    public CareBook Care { get; set; } = new();
    public int CareDay { get; set; }

    /// <summary>
    /// Items used in the field itself rather than on a Pokémon (plan 02 · S2), by the original's use of each: the
    /// Bicycle, the three rods, the Escape Rope, the Journal and the Vs. Seeker (plan 06 · R12), the Poké Radar and
    /// Honey (plan 06 · R13). The bag closes and the game carries them out.
    /// </summary>
    public static bool UsedInField(ItemData item) => item.FieldUse is "Bicycle" or "Itemfinder" or "OldRod" or "GoodRod" or "SuperRod" or "EscapeRope" or "Journal" or "VsSeeker" or "PokeRadar" or "Honey" or "PoffinCase" or "PokeblockCase" or "ExplorerKit" or "TownMap" or "VsRecorder" or "ApricornBox" or "DexNav" or "CraftingKit" or "BerryPots" or "PowerWatch" or "RidePager" or "StrollCounter" || IsCase(item);

    /// <summary>
    /// The Seal Case and the Fashion Case (plan 06 · R17b): the original's bag only says how many each holds
    /// (<c>ITEM_USE_FUNC_BAG_MESSAGE</c>); here they are opened like the Poffin Case, onto the Ball Capsules and onto
    /// the case's accessories and backdrops.
    /// </summary>
    public const string SealCaseItem = "Seal Case", FashionCaseItem = "Fashion Case";

    public static bool IsCase(ItemData item) => item.Name is SealCaseItem or FashionCaseItem;

    /// <summary>Items that do their work from the bag itself, on nobody: the Repels and the flutes, and Sacred Ash on the whole team.</summary>
    public static bool UsedInBag(ItemData item) => EncounterAids.IsAid(item) || ItemUse.RevivesAll(item);

    /// <summary>As in Platinum, a Pokémon can hold anything but a Key Item or a TM.</summary>
    public static bool CanGive(ItemData item) => item.Pocket is not (ItemPocket.KeyItems or ItemPocket.TMsAndHMs or ItemPocket.Masks);

    /// <summary>Whether it can be thrown away: anything but a key item, or an item the table says can't be (an HM).</summary>
    public static bool CanToss(ItemData item) => item.Pocket != ItemPocket.KeyItems && !item.CantBeTossed;

    /// <summary>Items the player aims at one Pokémon, to use or to give.</summary>
    public static bool NeedsTarget(ItemData item) => CanUse(item) || CanGive(item);

    /// <summary>What the A button offers for an item, CANCEL last: a key item that can be kept on the item button offers that too.</summary>
    public static List<BagAction> ActionsFor(ItemData item, string? registered = null)
    {
        var actions = new List<BagAction>();
        // The Poffin Case is opened, as the original's bag says (ITEM_ACTION_OPEN, plan 06 · R14c)
        if (item.FieldUse is "PoffinCase" or "PokeblockCase" || IsCase(item)) actions.Add(BagAction.Open);
        else if (CanUse(item) || UsedInField(item) || UsedInBag(item)) actions.Add(BagAction.Use);
        if (CanGive(item)) actions.Add(BagAction.Give);
        if (CanToss(item)) actions.Add(BagAction.Toss);
        if (item.CanBeRegistered && UsedInField(item)) actions.Add(registered == item.Name ? BagAction.Deselect : BagAction.Register);
        actions.Add(BagAction.Cancel);
        return actions;
    }

    /// <summary>
    /// The A button: on an item, opens what can be done with it; on one of those, does it. Using and giving
    /// both go on to the party to pick a Pokémon; throwing away asks how many.
    /// </summary>
    public void Confirm(Inventory inventory, Party party, Action<string> onNotification)
    {
        var items = inventory.GetPocketItems(CurrentPocket);
        if (items.Count == 0) return;
        Follow(items.Count);
        var item = items[SelectedIndex].Data;

        if (Tossing)
        {
            int count = Math.Clamp(TossCount, 1, inventory.GetQuantity(item));
            inventory.RemoveItem(item, count);
            Tossing = false;
            AudioManager.PlaySound("select");
            onNotification(Text.Of("bag.threwAway", ("n", count), ("item", item.DisplayName)));
            Follow(inventory.GetPocketItems(CurrentPocket).Count);
            return;
        }

        if (PickingFor is { } what)
        {
            if (!Fits(what, item))
            {
                onNotification(Text.Of("bag.cantUseThatHere"));
                AudioManager.PlaySound("error");
                return;
            }
            AudioManager.PlaySound("select");
            Close();
            picked = item;
            return;
        }

        if (Actions == null)
        {
            var actions = ActionsFor(item, Registered);
            if (actions.Count == 1)
            {
                onNotification(Text.Of("bag.cantUseHere"));
                AudioManager.PlaySound("error");
                return;
            }
            Actions = actions;
            ActionIndex = 0;
            AudioManager.PlaySound("select");
            return;
        }

        var action = Actions[Math.Clamp(ActionIndex, 0, Actions.Count - 1)];
        Actions = null;
        switch (action)
        {
            case BagAction.Cancel:
                AudioManager.PlaySound("cancel");
                return;
            case BagAction.Register or BagAction.Deselect:
                Registered = action == BagAction.Register ? item.Name : null;
                AudioManager.PlaySound("select");
                onNotification(Text.Of(action == BagAction.Register ? "bag.registered" : "bag.deselected", ("item", item.DisplayName)));
                return;
            case BagAction.Toss:
                Tossing = true;
                TossCount = 1;
                AudioManager.PlaySound("select");
                return;
            case BagAction.Open:
            case BagAction.Use when UsedInField(item):
                usedInField = item;
                AudioManager.PlaySound("select");
                Close();
                return;
            case BagAction.Use when EncounterAids.IsAid(item):
                var (said, usedUp) = Aids.Use(item, PlayerName);
                if (usedUp) inventory.RemoveItem(item, 1);
                AudioManager.PlaySound(usedUp || item.Name.EndsWith("Flute") ? "select" : "error");
                onNotification(said);
                Follow(inventory.GetPocketItems(CurrentPocket).Count);
                return;
            case BagAction.Use when ItemUse.RevivesAll(item):
                // Sacred Ash brings round the whole team at once (Party_ApplyItemEffects to each); never under the Nuzlocke
                if (NoRevives)
                {
                    onNotification(Text.Of("bag.nuzlockeNoRevive"));
                    AudioManager.PlaySound("error");
                    return;
                }
                var revived = ItemUse.ReviveAll(item, party);
                if (revived.Count == 0)
                {
                    onNotification(Text.Of("bag.noEffect"));
                    AudioManager.PlaySound("error");
                    return;
                }
                inventory.RemoveItem(item, 1);
                AudioManager.PlaySound("heal");
                onNotification(Text.Of("bag.cameRound", ("names", string.Join(", ", revived))));
                Follow(inventory.GetPocketItems(CurrentPocket).Count);
                return;
        }
        if (party.Count == 0)
        {
            onNotification(Text.Of("bag.noOneToGive"));
            return;
        }
        BeginTargetChoice(item, give: action == BagAction.Give);
    }

    /// <summary>The B button: out of a step of the item's use, out of its actions, then out of the bag.</summary>
    public void Cancel()
    {
        if (Tossing) Tossing = false;
        else if (Actions != null) Actions = null;
        else Close();
        AudioManager.PlaySound("cancel");
    }

    /// <summary>Left and right change the number to throw away by one, up and down by ten, between one and all of them.</summary>
    public void MoveToss(int dx, int dy, int have)
    {
        if (!Tossing || have <= 0) return;
        int next = Math.Clamp(TossCount + dx - dy * 10, 1, have);
        if (next == TossCount) return;
        TossCount = next;
        AudioManager.PlaySound("cursor");
    }

    /// <param name="context">What evolutions need to know (the hour, the map); just the party and the bag when left out.</param>
    public void Update(Inventory inventory, Party party, Action<string> onNotification, EvolutionContext? context = null, float dt = 1f / 60f)
    {
        if (!IsActive) return;
        openAge += dt;
        tick.Update(dt);

        // Up or down kept down runs on through a pocket's list; everything else takes presses only
        bool list = choosingFor == null && Actions == null && !Tossing;
        int dx = InputManager.Axis(GameAction.Left, GameAction.Right);
        int dy = upDown.Advance(dt, InputManager.Axis(GameAction.Up, GameAction.Down),
            list ? InputManager.Axis(GameAction.Up, GameAction.Down, held: true) : 0);
        bool confirm = InputManager.IsActionPressed(GameAction.Confirm), cancel = InputManager.IsActionPressed(GameAction.Cancel);

        if (choosingFor != null)
        {
            choiceAge += dt;
            if (LevelUp is { } panel)
            {
                // Either button reads the panel on, as either reads a battle's message on
                panel.Advance(dt);
                if (confirm || cancel) ConfirmLevelUp(onNotification);
            }
            else if (teaching != null)
            {
                if (dy != 0) MoveForget(dy);
                else if (cancel) { ForgetIndex = 4; ConfirmForget(inventory, onNotification); }
                else if (confirm) ConfirmForget(inventory, onNotification);
            }
            else if (ChoosingMove)
            {
                if (dy != 0) MoveMove(dy, party);
                else if (cancel) CancelMove();
                else if (confirm) UseOnMove(inventory, party, onNotification);
            }
            else if (Options != null)
            {
                if (dy != 0) MoveOption(dy);
                else if (cancel) CancelOption();
                else if (confirm) ChooseOption(party, onNotification);
            }
            else if (dx != 0 || dy != 0) MoveTarget(dx, dy, party.Count);
            else if (cancel) CancelTarget();
            else if (confirm) UseOnTarget(inventory, party, onNotification, context ?? new EvolutionContext { Party = party, Bag = inventory });
            return;
        }

        if (Tossing)
        {
            var items = inventory.GetPocketItems(CurrentPocket);
            if (dx != 0 || dy != 0) MoveToss(dx, dy, items.Count > 0 ? items[Math.Min(SelectedIndex, items.Count - 1)].Quantity : 0);
            else if (cancel) Cancel();
            else if (confirm) Confirm(inventory, party, onNotification);
            return;
        }

        // The page buttons turn the pocket too (plan 12 · Q5)
        // With the bag in order (plan 12 · Q13) they jump by letter instead, and the item button turns the order
        int pages = InputManager.Axis(GameAction.PageLeft, GameAction.PageRight);
        if (Sorting && InputManager.IsActionPressed(GameAction.Item)) CycleOrder(inventory);
        else if (dx != 0) MovePocket(dx);
        else if (pages != 0 && dy == 0) { if (Sorting) JumpLetter(inventory, pages); else MovePocket(pages); }
        else if (dy != 0)
        {
            int count = inventory.GetPocketItems(CurrentPocket).Count;
            for (int i = 0; i < Math.Abs(dy); i++) MoveCursor(Math.Sign(dy), count, upDown.Repeating);
        }

        // A button pressed while the list runs on still counts: it acts on the item the cursor has come to
        if (cancel) Cancel();
        else if (confirm) Confirm(inventory, party, onNotification);
    }

    // ---------------------------------------------------------------- items used on a Pokémon of the player's choosing

    /// <summary>Goes on to the party with an item: to use it if it can be used, to give it otherwise.</summary>
    public void BeginTargetChoice(ItemData item) => BeginTargetChoice(item, give: !CanUse(item));

    public void BeginTargetChoice(ItemData item, bool give)
    {
        choosingFor = item;
        giving = give;
        TargetIndex = 0;
        ChoosingMove = false;
        Options = null;
        choiceAge = 0f;
        AudioManager.PlaySound("select");
    }

    // ---------------------------------------------------------------- the pointer (plan 12 · Q6)

    /// <summary>The first index of the pocket tabs in <see cref="HitTest"/>'s answers, and of the item's actions.</summary>
    public const int TabHits = 100, ActionHits = 200;

    /// <summary>
    /// What lies under a point: a row of the pocket's list (its index), a pocket's tab (<see cref="TabHits"/> + the
    /// pocket), a row of the item's menu (<see cref="ActionHits"/> + the row), a card of the team while an item is
    /// aimed at one; anywhere while a level's panel waits. The rest (throwing away, a move to choose) is the keys'.
    /// </summary>
    public int? HitTest(System.Numerics.Vector2 at, Inventory inventory, Party party)
    {
        if (!IsActive || Tossing) return null;
        if (choosingFor != null)
        {
            if (LevelUp != null) return UiPointer.Anywhere;
            if (teaching != null || ChoosingMove || Options != null) return null;
            for (int i = 0; i < party.Count; i++)
                if (UiPointer.Inside(ModernUi.PartyCardRect(i), at)) return i;
            return null;
        }
        if (Actions != null)
            return ModernUi.HitRow(ModernUi.BagActionRows(GameEngine.VirtualWidth, Actions.Count), at) is int row ? ActionHits + row : null;
        if (UiPointer.Hit(ModernUi.TabRects(ModernUi.BagTabStrip(GameEngine.VirtualWidth), Pockets.Length), at) is int tab) return TabHits + tab;
        var items = inventory.GetPocketItems(CurrentPocket);
        return ModernUi.HitRow(ModernUi.ListRows(ModernUi.BagList(), FirstRow, VisibleRows, items.Count, 26, items.Count > VisibleRows), at);
    }

    /// <summary>A hover: the cursor onto the row, the action or the Pokémon under the pointer (a tab waits for a click).</summary>
    public void PointAt(int index, Inventory inventory, Party party)
    {
        if (choosingFor != null)
        {
            if (index < party.Count && index != TargetIndex && LevelUp == null)
            {
                TargetIndex = index;
                AudioManager.PlaySound("cursor");
            }
            return;
        }
        if (index >= ActionHits)
        {
            if (Actions != null && index - ActionHits != ActionIndex) MoveCursor(index - ActionHits - ActionIndex, 0);
            return;
        }
        if (index >= TabHits) return;
        int count = inventory.GetPocketItems(CurrentPocket).Count;
        if (index < count && index != SelectedIndex) MoveCursor(index - SelectedIndex, count);
    }

    /// <summary>A click on a pocket's tab opens the pocket, and is no Confirm; everything else a click is.</summary>
    public bool Press(int index)
    {
        if (choosingFor != null || index < TabHits || index >= ActionHits) return false;
        MovePocket(index - TabHits - ShownIndex);
        return true;
    }

    public void MoveTarget(int dx, int dy, int count)
    {
        // The cursor stays on the Pokémon whose level is being shown
        if (LevelUp != null) return;
        int next = UiNav.Grid(TargetIndex, count, 2, dx, dy);
        if (next == TargetIndex) return;
        TargetIndex = next;
        AudioManager.PlaySound("cursor");
    }

    public void CancelTarget()
    {
        // A level's panel is read to its end first: its moves and its evolution wait behind it
        if (LevelUp != null) return;
        choosingFor = null;
        ChoosingMove = false;
        AudioManager.PlaySound("cancel");
    }

    /// <summary>
    /// Uses the waiting item on the Pokémon under the cursor, or gives it to hold. An item used on one move goes on
    /// to the Pokémon's moves; a TM or an HM teaches its move, asking which to forget when there are four. An
    /// evolution it sets off is left for <see cref="TakeEvolution"/>: one from a Rare Candy's level can be stopped,
    /// one from a stone can't. Something that would have no effect stays in the bag and the choice stays open.
    /// </summary>
    public void UseOnTarget(Inventory inventory, Party party, Action<string> onNotification, EvolutionContext context)
    {
        // Nothing more is used while a level's panel waits to be read
        if (choosingFor == null || TargetIndex >= party.Count || LevelUp != null) return;
        var item = choosingFor;
        var target = party.Members[TargetIndex];

        if (giving)
        {
            // An Egg holds nothing: it is turned down and the choice stays open for another
            if (target.IsEgg)
            {
                AudioManager.PlaySound("error");
                onNotification(Text.Of("bag.eggCantHold"));
                return;
            }
            GiveToHold(item, inventory, target, onNotification);
        }
        else if (NoRevives && Nuzlocke.Revives(item))
        {
            // The Nuzlocke (plan 13 · V4): a revive brings nobody round
            onNotification(Text.Of("bag.nuzlockeNoRevive"));
            AudioManager.PlaySound("error");
            return;
        }
        else if (MoveTeaching.IsMachine(item))
        {
            // A TM or an HM: ABLE, NOT ABLE or LEARNED already (UseTMHMFromMenu)
            string move = item.TeachesMove!;
            switch (MoveTeaching.Answer(target, item))
            {
                case TeachAnswer.Learned:
                    onNotification(Text.Of("bag.knowsAlready", ("name", target.DisplayName), ("move", LocalNames.Move(move))));
                    AudioManager.PlaySound("error");
                    return;
                case TeachAnswer.NotAble:
                    onNotification(Text.Of("bag.cantLearn", ("name", target.DisplayName), ("move", LocalNames.Move(move))));
                    AudioManager.PlaySound("error");
                    return;
            }
            if (target.Moves.Count < 4)
            {
                onNotification(MoveTeaching.Learn(target, move));
                if (MoveTeaching.IsUsedUp(item)) inventory.RemoveItem(item, 1);
                AudioManager.PlayFanfare(MusicRole.FanfareLevelUp);
            }
            else
            {
                BeginTeaching(target, move, item);
                return;
            }
        }
        else if (ItemUse.NeedsMove(item))
        {
            // An Ether, a PP Up, a Leppa Berry: on to the Pokémon's moves
            if (!ItemUse.WouldHelpAnyMove(item, target, runCap: RunCap))
            {
                onNotification(Text.Of("bag.noEffect"));
                AudioManager.PlaySound("error");
                return;
            }
            ChoosingMove = true;
            MoveIndex = 0;
            AudioManager.PlaySound("select");
            return;
        }
        else if (Evolution.IsUsedToEvolve(item) && !ItemUse.IsUsedOnPokemon(item))
        {
            context.Item = item;
            var evolution = Evolution.Find(target, EvolutionTrigger.UseItem, context);
            if (evolution == null)
            {
                onNotification(Text.Of("bag.noEffect"));
                return;
            }
            inventory.RemoveItem(item, 1);
            request = new EvolutionRequest(target, evolution, Cancellable: false);
        }
        else if (item.Treat != null)
        {
            // A treat (plan 35 · BN3): eaten as in the close-up, by the care book; an Egg and a full Pokémon turn it down
            if (!Treats.Feed(Care.Of(target), target, CareDay, item))
            {
                onNotification(target.IsEgg ? Text.Of("bag.noEffect") : Text.Of("camp.note.full", ("name", target.DisplayName)));
                AudioManager.PlaySound("error");
                return;
            }
            inventory.RemoveItem(item, 1);
            var taste = Treats.TasteOf(item, target.Nature);
            onNotification(Text.Of($"care.note.ate.{taste}", ("name", target.DisplayName), ("item", item.DisplayName)));
            AudioManager.PlayCry(target, CryMode.FieldEvent);
            // (the team stays up while there is more of it, as for medicine)
            if (inventory.GetQuantity(item) > 0) return;
        }
        else if (item.FieldUse == "Gracidea")
        {
            // Shaymin takes to the sky by day (Pokemon_CanShayminSkyForm); the flower stays in the bag
            if (!FormRules.CanTakeToTheSky(target, (int)GameClock.Hour))
            {
                onNotification(Text.Of("bag.noEffect"));
                return;
            }
            target.ChangeForm("Shaymin-Sky");
            AudioManager.PlayCry(target);
            onNotification(Text.Of("bag.skyForme", ("name", target.DisplayName)));
        }
        else if (FormChanges.Handles(item))
        {
            // The later games' key items that change a form (plan 06 · R29): never used up, and the move a form brings
            // that doesn't fit is asked about as a level's is. The Rotom Catalog and the Zygarde Cube list what they
            // can do for it first (plan 06 · R29b)
            if (FormChanges.WouldHelp(item, target, party) && FormChanges.OptionsFor(item, target, CubeMoves) is { } rows)
            {
                Options = rows;
                OptionIndex = 0;
                AudioManager.PlaySound("select");
                return;
            }
            var result = FormChanges.Apply(item, target, party);
            if (!result.Applied)
            {
                onNotification(Text.Of("bag.noEffect"));
                AudioManager.PlaySound("error");
                return;
            }
            AudioManager.PlayCry(target);
            onNotification(result.Message);
            foreach (string wanted in result.Wanted) toTeach.Enqueue((target, wanted, null));
            if (NextTeaching()) return;
        }
        else if (ItemUse.IsUsedOnPokemon(item) || EffortRules.IsEffortItem(item) || LaterItemUse.Handles(item))
        {
            // Medicine, berries, vitamins and the Rare Candy, by the item table (Pokemon_ApplyItemEffects); the later
            // games' mints, Exp. Candies, capsules, patches and nectars by their own rules (plan 06 · R28b)
            var before = target.Stats();
            var result = LaterItemUse.Handles(item) ? LaterItemUse.Apply(item, target, RunCap) : ItemUse.Apply(item, target, runCap: RunCap);
            if (!result.Applied)
            {
                onNotification(result.Message);
                AudioManager.PlaySound("error");
                return;
            }
            inventory.RemoveItem(item, 1);
            if (result.NewLevel is { } level)
            {
                AudioManager.PlayFanfare(MusicRole.FanfareLevelUp);
                // The moves the level brings that don't fit are asked about one by one; the evolution waits for them
                grownByCandy = target;
                candyContext = context;
                context.Item = null;
                foreach (string wanted in result.Wanted) toTeach.Enqueue((target, wanted, null));
                // The panel first, as in a battle (plan 08 · P5): what the level added to its stats, then the stats;
                // the moves and the evolution follow its two presses. The level's line stands in the prompt under
                // the panel, and the moves it learned into a free place are told once the panel has been read, as a
                // battle tells them after it
                taughtByCandy = result.Learned.Count == 0 ? null : string.Join(" ", result.Learned.Select(m => Text.Of("bag.learned", ("name", target.DisplayName), ("move", m))));
                LevelUp = new LevelUpPanel(target, level, before, target.Stats());
                return;
            }
            onNotification(result.Message);
            AudioManager.PlaySound("heal");
            // While there is more of it, the party stays up for the next Pokémon, as in the games
            if (inventory.GetQuantity(item) > 0) return;
        }
        else
        {
            GiveToHold(item, inventory, target, onNotification);
        }
        choosingFor = null;
    }

    /// <summary>
    /// The press a level's panel waits for (plan 08 · P5): the first turns it from the gains to the new values, the
    /// second takes it down. Then the moves the level taught are told, the ones that don't fit are asked about and
    /// its evolution is set off, as they were at once before the panel was there.
    /// </summary>
    public void ConfirmLevelUp(Action<string> onNotification)
    {
        if (LevelUp is not { } panel) return;
        AudioManager.PlaySound("select");
        if (!panel.Press()) return;
        LevelUp = null;
        if (taughtByCandy != null) onNotification(taughtByCandy);
        taughtByCandy = null;
        if (NextTeaching()) return;
        CheckCandyEvolution();
        choosingFor = null;
    }

    // ---------------------------------------------------------------- a key item's list (plan 06 · R29b)

    public void MoveOption(int dy)
    {
        if (Options is not { Count: > 0 } rows) return;
        OptionIndex = UiNav.Wrap(OptionIndex, Math.Sign(dy), rows.Count);
        AudioManager.PlaySound("cursor");
    }

    public void CancelOption()
    {
        Options = null;
        AudioManager.PlaySound("cancel");
    }

    /// <summary>
    /// The row under the cursor of the Rotom Catalog's or the Zygarde Cube's list (<see cref="FormChanges.Choose"/>):
    /// a row that would change nothing says why and the list stays; otherwise the list and the choice close, and a
    /// move that doesn't fit is asked about as a level's is.
    /// </summary>
    public void ChooseOption(Party party, Action<string> onNotification)
    {
        if (Options == null || choosingFor is not { } item || TargetIndex >= party.Count) return;
        var target = party.Members[TargetIndex];
        var result = FormChanges.Choose(item, target, party, OptionIndex, CubeMoves);
        if (!result.Applied)
        {
            onNotification(result.Message);
            AudioManager.PlaySound("error");
            return;
        }
        Options = null;
        AudioManager.PlayCry(target);
        if (result.Message.Length > 0) onNotification(result.Message);
        foreach (string wanted in result.Wanted) toTeach.Enqueue((target, wanted, null));
        if (NextTeaching()) return;
        choosingFor = null;
    }

    // ---------------------------------------------------------------- the move an item is used on

    public void MoveMove(int dy, Party party)
    {
        if (!ChoosingMove || TargetIndex >= party.Count) return;
        int count = party.Members[TargetIndex].Moves.Count;
        if (count == 0) return;
        MoveIndex = UiNav.Wrap(MoveIndex, Math.Sign(dy), count);
        AudioManager.PlaySound("cursor");
    }

    public void CancelMove()
    {
        ChoosingMove = false;
        AudioManager.PlaySound("cancel");
    }

    /// <summary>Uses the waiting item on the move under the cursor; one it would do nothing for stays in the bag.</summary>
    public void UseOnMove(Inventory inventory, Party party, Action<string> onNotification)
    {
        if (!ChoosingMove || choosingFor is not { } item || TargetIndex >= party.Count) return;
        var target = party.Members[TargetIndex];
        var result = ItemUse.Apply(item, target, MoveIndex, runCap: RunCap);
        if (!result.Applied)
        {
            onNotification(result.Message);
            AudioManager.PlaySound("error");
            return;
        }
        inventory.RemoveItem(item, 1);
        AudioManager.PlaySound("heal");
        onNotification(result.Message);
        ChoosingMove = false;
        choosingFor = null;
    }

    // ---------------------------------------------------------------- a move to learn when four are known

    private void BeginTeaching(Pokemon p, string move, ItemData? machine)
    {
        teaching = (p, move, machine);
        ForgetIndex = 0;
        AudioManager.PlaySound("select");
    }

    private bool NextTeaching()
    {
        while (toTeach.Count > 0)
        {
            var next = toTeach.Dequeue();
            if (next.Pokemon.Knows(next.Move)) continue;
            BeginTeaching(next.Pokemon, next.Move, next.Machine);
            return true;
        }
        teaching = null;
        return false;
    }

    public void MoveForget(int dy)
    {
        if (teaching == null) return;
        ForgetIndex = UiNav.Wrap(ForgetIndex, Math.Sign(dy), 5);
        AudioManager.PlaySound("cursor");
    }

    /// <summary>
    /// Forgets the move under the cursor for the new one (a TM is used up, an HM isn't), or, on the last row, gives
    /// the new move up. A move an HM taught can't be forgotten here.
    /// </summary>
    public void ConfirmForget(Inventory inventory, Action<string> onNotification)
    {
        if (teaching is not var (p, move, machine)) return;
        if (ForgetIndex >= 4 || ForgetIndex >= p.Moves.Count)
        {
            onNotification(Text.Of("bag.didNotLearn", ("name", p.DisplayName), ("move", LocalNames.Move(move))));
            AudioManager.PlaySound("cancel");
        }
        else if (MoveTeaching.WhyNotForget(p, ForgetIndex) is { } why)
        {
            onNotification(why);
            AudioManager.PlaySound("error");
            return;
        }
        else
        {
            onNotification(MoveTeaching.Learn(p, move, ForgetIndex));
            if (machine != null && MoveTeaching.IsUsedUp(machine)) inventory.RemoveItem(machine, 1);
            AudioManager.PlayFanfare(MusicRole.FanfareLevelUp);
        }
        teaching = null;
        if (NextTeaching()) return;
        CheckCandyEvolution();
        choosingFor = null;
    }

    private void CheckCandyEvolution()
    {
        if (grownByCandy is { } grown && candyContext is { } context && Evolution.Find(grown, EvolutionTrigger.LevelUp, context) is { } evolution)
            request = new EvolutionRequest(grown, evolution, Cancellable: true);
        grownByCandy = null;
        candyContext = null;
    }

    /// <summary>Gives an item to a Pokémon to hold; whatever it held goes back in the bag.</summary>
    public static void GiveToHold(ItemData item, Inventory inventory, Pokemon holder, Action<string> onNotification)
    {
        inventory.RemoveItem(item, 1);
        var previous = holder.HeldItem;
        holder.HeldItem = item;
        AudioManager.PlaySound("select");
        // Giratina with the Griseous Orb and Arceus with a plate change form as they take it (plan 06 · R10)
        string changed = FormRules.ByHeldItem(holder) ? " " + Text.Of("bag.changedForm", ("name", holder.DisplayName)) : "";
        if (previous != null)
        {
            inventory.AddItem(previous, 1);
            onNotification(Text.Of("bag.swapped", ("name", holder.DisplayName), ("previous", previous.DisplayName), ("item", item.DisplayName)) + changed);
        }
        else onNotification(Text.Of("bag.given", ("name", holder.DisplayName), ("item", item.DisplayName)) + changed);
    }

    /// <summary>Whether the waiting item would do anything for a Pokémon: ABLE or NOT ABLE on its card (null: nothing to say).</summary>
    public bool? WouldWorkOn(Pokemon p, EvolutionContext probe)
    {
        if (choosingFor is not { } item || giving) return null;
        if (MoveTeaching.IsMachine(item)) return MoveTeaching.Answer(p, item) == TeachAnswer.Able;
        if (Evolution.IsUsedToEvolve(item) && !ItemUse.IsUsedOnPokemon(item))
        {
            probe.Item = item;
            return Evolution.Find(p, EvolutionTrigger.UseItem, probe) != null;
        }
        if (item.Treat is { } treat) return CareRules.WouldEat(Care.Of(p), p, CareDay, treat.Grade);
        if (item.FieldUse == "Gracidea") return FormRules.CanTakeToTheSky(p, (int)GameClock.Hour);
        if (LaterItemUse.Handles(item)) return LaterItemUse.WouldHelp(item, p, RunCap);
        if (FormChanges.Handles(item)) return FormChanges.WouldHelp(item, p, probe.Party);
        if (ItemUse.IsUsedOnPokemon(item) || EffortRules.IsEffortItem(item)) return ItemUse.WouldHelpAnyMove(item, p, runCap: RunCap);
        return null;
    }

    /// <summary>What a Pokémon's card says while an item waits for it: ABLE or NOT ABLE, and for a TM or an HM LEARNED too.</summary>
    public string? TagFor(Pokemon p, EvolutionContext probe)
    {
        if (choosingFor is { } item && !giving && MoveTeaching.IsMachine(item))
            return MoveTeaching.Answer(p, item) switch { TeachAnswer.Able => Text.Of("party.tag.able"), TeachAnswer.Learned => Text.Of("party.tag.learned"), _ => Text.Of("party.tag.notAble") };
        return WouldWorkOn(p, probe) is { } can ? Text.Of(can ? "party.tag.able" : "party.tag.notAble") : null;
    }

    public void Draw(int screenWidth, int screenHeight, Inventory inventory, Party party, EvolutionContext? context = null)
    {
        if (!IsActive) return;

        if (choosingFor != null)
        {
            // An item used on a Pokémon says who it would work on, as the games do
            var item = choosingFor;
            var probe = context ?? new EvolutionContext { Party = party, Bag = inventory };
            string prompt = giving ? Text.Of("bag.giveTo", ("item", item.DisplayName))
                : MoveTeaching.IsMachine(item) ? Text.Of("bag.teach", ("move", item.TeachesMove))
                : Options != null && TargetIndex < party.Count ? Text.Of("bag.optionsFor", ("item", item.DisplayName), ("name", party.Members[TargetIndex].DisplayName))
                : Text.Of("bag.useOn", ("item", item.DisplayName));
            if (LevelUp is { } level)
            {
                // A level's panel over the team's cards (plan 08 · P5): the prompt says the level's line and waits for a press
                ModernUi.DrawPartyChoice(screenWidth, screenHeight, party, TargetIndex, Text.Of("bag.grew", ("name", level.Pokemon.DisplayName), ("level", level.Level)),
                    _ => null, Math.Clamp(choiceAge / ChoiceAppearTime, 0f, 1f), Text.Of("shared.hints.next"), waiting: true);
                ModernUi.LevelUpOverParty(screenWidth, TargetIndex, level);
                return;
            }
            ModernUi.DrawPartyChoice(screenWidth, screenHeight, party, TargetIndex, prompt, p => TagFor(p, probe),
                Math.Clamp(choiceAge / ChoiceAppearTime, 0f, 1f), Text.Of(giving ? "shared.hints.give" : "shared.hints.use"));
            var panel = new Rectangle(screenWidth - 780, 120, 716, 760);
            if (teaching is var (p, move, _)) ModernUi.MoveChoice(panel, p, move, ForgetIndex, 1f);
            else if (ChoosingMove && TargetIndex < party.Count)
                ModernUi.MovePick(panel, party.Members[TargetIndex], MoveIndex, Text.Of("bag.useOnMove", ("item", item.DisplayName)));
            else if (Options != null) ModernUi.DrawChoices(screenWidth, screenHeight, Options, OptionIndex, 1f);
            return;
        }

        var shown = inventory.GetPocketItems(CurrentPocket);
        Follow(shown.Count);
        ModernUi.DrawBag(screenWidth, screenHeight, this, inventory, Math.Clamp(openAge / AppearTime, 0f, 1f));
        if (Tossing && shown.Count > 0)
            ModernUi.TossBox(screenWidth, screenHeight, shown[Math.Min(SelectedIndex, shown.Count - 1)].Data, TossCount);
    }
}
