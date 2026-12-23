using System;
using System.Collections.Generic;
using System.Linq;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>What the player picked from the start menu.</summary>
public enum StartMenuChoice { None, Pokedex, Pokemon, Bag, Trainer, Save, Options, SaveAndQuit, Quit, Pokegear, PokeNav, Boxes, Requests, Camp, Phone }

/// <summary>
/// The field's start menu, in Platinum's order (Pokédex, Pokémon, Bag, the player's card, Save, Options, then
/// closing the menu) plus an entry to leave the game, which asks first and offers to save.
/// </summary>
public class StartMenu
{
    private enum Entry { Pokedex, Pokemon, Camp, Boxes, Bag, Pokegear, PokeNav, Phone, Trainer, Requests, Save, Options, Close, Quit }

    private static readonly Entry[] Entries = Enum.GetValues<Entry>();

    /// <summary>
    /// Whether the player has a Pokédex and any Pokémon yet: as in Platinum, the menu shows those two entries only
    /// once there is something behind them (plan 02 · S4).
    /// </summary>
    public bool HasPokedex { get; set; } = true;
    public bool HasPokemon { get; set; } = true;

    /// <summary>Whether the menu has BOXES (plan 12 · Q13): the options' row is on; it still shows only once there is a Pokémon, as POKéMON does.</summary>
    public bool HasBoxes { get; set; }

    /// <summary>Whether the menu has CAMP (plan 10 · F6): while the options' FOLLOWER row is on, after POKéMON, once there is a Pokémon.</summary>
    public bool HasCamp { get; set; }

    /// <summary>Whether the Pokégear is the player's here: Johto's, once Mom has handed it over (plan 20 · J3; HeartGold's menu has it after the bag).</summary>
    public bool HasPokegear { get; set; }

    /// <summary>Whether the PokéNav is the player's here: Hoenn's, once Mr. Stone has given it (plan 21 · H2, part b; Emerald's menu has it after the bag).</summary>
    public bool HasPokeNav { get; set; }

    /// <summary>Whether the travel phone is the player's here: a region whose file says it works, once given (plan 43 · LF6; after the PokéNav's place).</summary>
    public bool HasPhone { get; set; }

    /// <summary>Whether the menu has REQUESTS (plan 12 · Q21): the options' row is on and an errand is known (or the area's checklist is on, whose THIS AREA tab is on the page); after the player's card.</summary>
    public bool HasRequests { get; set; }

    /// <summary>Whether the team stands entered in the Battle Salon: no Pokédex, no Bag, no SAVE (the original's), nor BOXES or CAMP, which are ours.</summary>
    public bool TeamEntered { get; set; }

    /// <summary>The entries the menu shows now, in order.</summary>
    private Entry[] Shown => Entries.Where(e => (!TeamEntered || e is not (Entry.Pokedex or Entry.Bag or Entry.Save or Entry.Boxes or Entry.Camp)) && (e != Entry.Pokedex || HasPokedex) && (e != Entry.Pokemon || HasPokemon) && (e != Entry.Boxes || HasBoxes && HasPokemon) && (e != Entry.Camp || HasCamp && HasPokemon) && (e != Entry.Pokegear || HasPokegear) && (e != Entry.PokeNav || HasPokeNav) && (e != Entry.Phone || HasPhone) && (e != Entry.Requests || HasRequests)).ToArray();

    /// <summary>The answers to "Quit the game?", in button order; the first (staying) is highlighted when it opens.</summary>
    public static string[] QuitAnswers => new[] { Text.Of("start.quit.keepPlaying"), Text.Of("start.quit.saveAndQuit"), Text.Of("start.quit.quit") };

    private readonly UiReveal reveal = new(0.2f, 0.12f);
    private readonly UiReveal prompt = new(0.18f, 0.1f);

    public int SelectedIndex { get; set; }
    public bool IsActive { get; private set; }

    /// <summary>True while "Quit the game?" is up.</summary>
    public bool AskingToQuit { get; private set; }
    public int QuitIndex { get; private set; }

    /// <summary>Shown on the entry that opens the Trainer Card, as in the games.</summary>
    public string PlayerName { get; set; } = "Trainer";

    public int EntryCount => Shown.Length;

    /// <summary>The line that says what to do next, in a panel under the menu's (plan 12 · Q14); empty for none. Set by the engine as the menu opens.</summary>
    public string Objective { get; set; } = "";

    /// <summary>What is left in the area underfoot, in a panel under the others (plan 12 · Q22); empty for none. Set by the engine as the menu opens.</summary>
    public string Counts { get; set; } = "";

    public void Open()
    {
        IsActive = true;
        SelectedIndex = 0;
        AskingToQuit = false;
        reveal.Open();
        AudioManager.PlaySound("menu_open");
    }

    public void Close()
    {
        IsActive = false;
        AskingToQuit = false;
        reveal.Close();
        prompt.Close();
        AudioManager.PlaySound("menu_close");
    }

    /// <summary>Puts the menu away at once, when a screen it opened takes over.</summary>
    public void Hide()
    {
        IsActive = false;
        AskingToQuit = false;
        reveal.Snap(false);
        prompt.Snap(false);
    }

    // ------------------------------------------------------------------ logic

    /// <summary>Up and down in the menu; left and right (or up and down) between the answers of the quit prompt.</summary>
    public void Move(int step)
    {
        if (!IsActive || step == 0) return;
        if (AskingToQuit) QuitIndex = Math.Clamp(QuitIndex + step, 0, QuitAnswers.Length - 1);
        else SelectedIndex = ((SelectedIndex + step) % EntryCount + EntryCount) % EntryCount;
        AudioManager.PlaySound("cursor");
    }

    /// <summary>The A button: picks the highlighted entry or answer. Returns what the game should do, if anything.</summary>
    public StartMenuChoice Confirm()
    {
        if (!IsActive) return StartMenuChoice.None;
        AudioManager.PlaySound("select");

        if (AskingToQuit)
        {
            switch (QuitIndex)
            {
                case 1: return StartMenuChoice.SaveAndQuit;
                case 2: return StartMenuChoice.Quit;
                default:
                    AskingToQuit = false;
                    prompt.Close();
                    return StartMenuChoice.None;
            }
        }

        switch (Shown[SelectedIndex])
        {
            case Entry.Pokedex: return StartMenuChoice.Pokedex;
            case Entry.Pokemon: return StartMenuChoice.Pokemon;
            case Entry.Camp: return StartMenuChoice.Camp;
            case Entry.Boxes: return StartMenuChoice.Boxes;
            case Entry.Bag: return StartMenuChoice.Bag;
            case Entry.Pokegear: return StartMenuChoice.Pokegear;
            case Entry.PokeNav: return StartMenuChoice.PokeNav;
            case Entry.Phone: return StartMenuChoice.Phone;
            case Entry.Trainer: return StartMenuChoice.Trainer;
            case Entry.Requests: return StartMenuChoice.Requests;
            case Entry.Save: return StartMenuChoice.Save;
            case Entry.Options: return StartMenuChoice.Options;
            case Entry.Quit:
                AskingToQuit = true;
                QuitIndex = 0;
                prompt.Open();
                return StartMenuChoice.None;
            default:
                Close();
                return StartMenuChoice.None;
        }
    }

    /// <summary>The B button: backs out of the quit prompt, then closes the menu.</summary>
    public void Cancel()
    {
        if (!IsActive) return;
        if (AskingToQuit)
        {
            AskingToQuit = false;
            prompt.Close();
            AudioManager.PlaySound("cancel");
        }
        else Close();
    }

    /// <summary>Moves the slide-in and slide-out along; call every frame, open or not.</summary>
    public void Animate(float dt)
    {
        reveal.Update(dt);
        prompt.Update(dt);
    }

    public StartMenuChoice Update()
    {
        if (!IsActive) return StartMenuChoice.None;

        if (InputManager.IsActionPressed(GameAction.Up)) Move(-1);
        else if (InputManager.IsActionPressed(GameAction.Down)) Move(1);
        else if (AskingToQuit && InputManager.IsActionPressed(GameAction.Left)) Move(-1);
        else if (AskingToQuit && InputManager.IsActionPressed(GameAction.Right)) Move(1);
        else if (InputManager.IsActionPressed(GameAction.Cancel) || (!AskingToQuit && InputManager.IsActionPressed(GameAction.Menu))) Cancel();
        else if (InputManager.IsActionPressed(GameAction.Confirm)) return Confirm();
        return StartMenuChoice.None;
    }

    // ------------------------------------------------------------------ the pointer (plan 12 · Q6)

    /// <summary>The entry (or, while "Quit the game?" is up, the answer) under a point; null for none.</summary>
    public int? HitTest(System.Numerics.Vector2 at)
    {
        if (!IsActive) return null;
        if (AskingToQuit) return UiPointer.Hit(ModernUi.PromptButtons(GameEngine.VirtualWidth, GameEngine.VirtualHeight, QuitAnswers.Length), at);
        return UiPointer.Hit(ModernUi.StartMenuRows(GameEngine.VirtualWidth, EntryCount), at);
    }

    /// <summary>The cursor to an entry or an answer, as the arrows would bring it there.</summary>
    public void PointAt(int index)
    {
        int now = AskingToQuit ? QuitIndex : SelectedIndex;
        if (index != now) Move(index - now);
    }

    // ------------------------------------------------------------------ drawing

    private (string Label, UiIcon Icon, Color Color) Describe(Entry entry) => entry switch
    {
        Entry.Pokedex => (Text.Of("start.pokedex"), UiIcon.Dex, ModernUi.Red),
        Entry.Pokemon => (Text.Of("start.pokemon"), UiIcon.Ball, ModernUi.Green),
        Entry.Camp => (Text.Of("start.camp"), UiIcon.Camp, new Color(214, 120, 52, 255)),
        Entry.Boxes => (Text.Of("start.boxes"), UiIcon.Boxes, new Color(86, 132, 210, 255)),
        Entry.Bag => (Text.Of("start.bag"), UiIcon.Bag, ModernUi.Gold),
        Entry.Pokegear => (Text.Of("start.pokegear"), UiIcon.Gear, new Color(40, 168, 186, 255)),
        Entry.PokeNav => (Text.Of("start.pokenav"), UiIcon.MapCard, ModernUi.NavOrange),
        Entry.Phone => (Text.Of("start.phone"), UiIcon.Phone, ModernUi.PhoneColour(null)),
        Entry.Trainer => (PlayerName.ToUpperInvariant(), UiIcon.Trainer, ModernUi.Blue),
        Entry.Requests => (Text.Of("start.requests"), UiIcon.Letter, ModernUi.RequestColour),
        Entry.Save => (Text.Of("start.save"), UiIcon.Save, new Color(126, 110, 222, 255)),
        Entry.Options => (Text.Of("start.options"), UiIcon.Options, ModernUi.Muted),
        Entry.Close => (Text.Of("start.close"), UiIcon.Close, ModernUi.Frame),
        _ => (Text.Of("start.quitGame"), UiIcon.Quit, new Color(196, 58, 84, 255))
    };

    public void Draw(int screenWidth, int screenHeight)
    {
        if (!reveal.Visible) return;
        ModernUi.DrawStartMenu(screenWidth, Shown.Select(Describe).ToList(), SelectedIndex, reveal.Shown, Objective, Counts);

        if (!prompt.Visible) return;
        ModernUi.Prompt(screenWidth, screenHeight, Text.Of("start.quit.heading"), Text.Of("start.quit.body"),
            new[] { (QuitAnswers[0], ModernUi.Blue), (QuitAnswers[1], ModernUi.Green), (QuitAnswers[2], ModernUi.Red) },
            QuitIndex, prompt.Shown);
    }
}
