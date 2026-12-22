using System.Numerics;
using PokemonPlatinumEngine.UI;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.Core;

// The pointer (plan 12 · Q6, Q7; style guide, "Shapes and components", "The pointer"). The mouse's frame is read in
// the layout's units (InputManager.ReadPointer, through the Viewport Draw keeps) and turned into the screens' own
// moves: a hover brings the cursor of whatever is open onto what lies under the pointer (its HitTest, from the
// rectangles it draws with), a click presses the Confirm action on it, a right click the Cancel action (in the field,
// the menu), the wheel the arrows up and down. So nothing a screen does is done twice: a click is the A button, and
// the keyboard owns the screen while the mouse is still.
public partial class GameEngine
{
    private readonly UiPointer pointer = new();
    private PointerFrame? pointerSet;
    private bool clickHeld;
    /// <summary>The mouse's frame as the pointer last took it, for what reads the button held itself (the loop catch's disc).</summary>
    private PointerFrame pointerNow;

    /// <summary>Where the picture stands in the window, as the last frame drawn fitted it (plan 12 · Q6).</summary>
    public Viewport Viewport { get; private set; } = Viewport.Identity;

    /// <summary>The pointer: where it stands and whether its arrow is shown.</summary>
    public UiPointer Pointer => pointer;

    /// <summary>A tool's mouse for the next frame, in place of the window's (the harness's shots point with it).</summary>
    internal void SetPointer(PointerFrame frame) => pointerSet = frame;

    private static uint Bit(GameAction action) => 1u << (int)action;

    /// <summary>
    /// One frame of the mouse: the arrow shown or hidden, the cursor of what is open brought under the pointer, and
    /// the frame's actions given the presses the mouse stands for.
    /// </summary>
    private void KeepThePointer(float dt)
    {
        var frame = InputManager.Pointer;
        if (pointerSet is { } set)
        {
            frame = set;
            pointerSet = null;
        }
        pointerNow = frame;
        var actions = InputManager.Fed ?? ActionFrame.None;
        pointer.Update(frame, actions.Pressed != 0, dt);
        if (!frame.Held) clickHeld = false;
        uint pressed = 0;
        if (frame.Any)
        {
            var target = PointableNow();
            bool onThePicture = frame.Inside || Viewport.OnThePicture(frame.At);
            int? hit = onThePicture ? target?.HitTest(frame.At) : null;
            if (hit is int over && over != UiPointer.Anywhere && (frame.Moved || frame.Click)) target!.PointAt(over);
            if (frame.Click && hit is int clicked && !target!.Press(clicked))
            {
                pressed |= Bit(GameAction.Confirm);
                clickHeld = true;
            }
            // A click on the field's ground walks there, in a region that moves in eight ways or freely (plan 30 · FM11)
            // (on a canvas of another shape the field runs on into the bars round the safe area, and is clicked there too)
            if (frame.Click && target == null && (onThePicture || frame.OnTheCanvas)) ClickOnTheField(frame.At, frame.Canvas);
            if (frame.RightClick) pressed |= Bit(RightClickAction());
            if (frame.Wheel > 0f) pressed |= Bit(GameAction.Up);
            else if (frame.Wheel < 0f) pressed |= Bit(GameAction.Down);
        }
        // The button kept down after a click is the A button kept down (a dangerous answer's hold, plan 12 · Q9)
        uint down = clickHeld ? Bit(GameAction.Confirm) : 0u;
        if ((pressed | down) != 0) InputManager.Feed(new ActionFrame(actions.Down | down | pressed, actions.Pressed | pressed) { MoveX = actions.MoveX, MoveY = actions.MoveY });
    }

    internal sealed partial class Driver
    {
        /// <summary>Hands the next frame a mouse of the tool's own (plan 12 · Q6): moved to a place, clicked or not; the game's own pointer reads it.</summary>
        public void Point(PointerFrame frame) => game.SetPointer(frame);

        /// <summary>The pointer as the game has it (where it stands, whether its arrow shows), and what it can be used on now.</summary>
        public UiPointer Pointer => game.pointer;
        public IPointable? Pointable => game.PointableNow();
    }

    /// <summary>A right click: the menu, in the field with nothing under way; the B button anywhere else.</summary>
    private GameAction RightClickAction() =>
        flow.State == GameState.Overworld && !flow.StartMenu.IsActive && !ScriptRunning && !flow.PoketchView.InHand
            ? GameAction.Menu
            : GameAction.Cancel;

    /// <summary>What the pointer can be used on now: the screen or the part of it that is open; null for nothing (the field).</summary>
    internal IPointable? PointableNow()
    {
        int sw = VirtualWidth, sh = VirtualHeight;
        if (closePrompt.IsOpen)
            return new Pointable(at => UiPointer.Hit(ModernUi.PromptButtons(sw, sh, closePrompt.Answers.Count), at),
                i => { if (i != closePrompt.Index) closePrompt.Move(i - closePrompt.Index); });
        switch (flow.State)
        {
            case GameState.Title:
                return new Pointable(flow.TitleScreen.HitTest, flow.TitleScreen.PointAt);
            case GameState.Intro:
                return new Pointable(flow.IntroScreen.HitTest, flow.IntroScreen.PointAt);
            case GameState.Overworld when flow.StartMenu.IsActive:
                return new Pointable(flow.StartMenu.HitTest, flow.StartMenu.PointAt);
            case GameState.Dialogue when flow.Choice.IsOpen:
                return new Pointable(at => ModernUi.HitRow(ModernUi.ChoiceRows(sw, sh, flow.Choice.Options, flow.Choice.Cursor), at), flow.Choice.PointAt);
            case GameState.Dialogue:
                return Pointable.ReadsOn;
            case GameState.Battle when retryPrompt.IsOpen:
                return new Pointable(at => UiPointer.Hit(ModernUi.PromptButtons(sw, sh, 2), at),
                    i => { if (i != retryPrompt.Index) retryPrompt.Move(i - retryPrompt.Index); });
            case GameState.Battle:
                return flow.Battle;
            case GameState.PartyMenu:
                return new Pointable(at => flow.PartyScreen.HitTest(at, flow.Party), i => flow.PartyScreen.PointAt(i, flow.Party));
            case GameState.BagMenu:
                return new Pointable(at => flow.BagScreen.HitTest(at, flow.Bag, flow.Party), i => flow.BagScreen.PointAt(i, flow.Bag, flow.Party), flow.BagScreen.Press);
            case GameState.Shop:
                return new Pointable(flow.ShopScreen.HitTest, flow.ShopScreen.PointAt);
            case GameState.PokedexMenu:
                return new Pointable(flow.PokedexScreen.HitTest, flow.PokedexScreen.PointAt);
            case GameState.PCStorage:
                return new Pointable(at => flow.PCScreen.HitTest(at, flow.Party.Count), i => flow.PCScreen.PointAt(i, flow.Party.Count),
                    i => flow.PCScreen.Press(i, flow.Party.Count));
            case GameState.Options:
                return new Pointable(flow.OptionsScreen.HitTest, flow.OptionsScreen.PointAt, flow.OptionsScreen.Press);
            case GameState.SaveMenu:
                return new Pointable(flow.SaveScreen.HitTest, flow.SaveScreen.PointAt);
            case GameState.FlyMap:
                return new Pointable(flow.TownMapScreen.HitTest, flow.TownMapScreen.PointAt);
            // The Book of Tales' two arrows turn its pages (plan 46 · CP12)
            case GameState.BookOfTales:
                return new Pointable(flow.BookOfTalesScreen.HitTest, flow.BookOfTalesScreen.PointAt, flow.BookOfTalesScreen.Press);
            case GameState.Notes:
                return new Pointable(flow.NotesScreen.HitTest, flow.NotesScreen.PointAt, flow.NotesScreen.Press);
            case GameState.Evolution:
                return new Pointable(flow.EvolutionScreen.HitTest, flow.EvolutionScreen.PointAt);
            // The body between kits: a click hurries it, as A does (plan 30)
            case GameState.KitCrossing:
                return Pointable.ReadsOn;
            // The loop catch (plan 44 · SD10): a click reads on past its brief and its end; the try itself reads the button held
            case GameState.Loop when flow.LoopScreen.Phase != LoopPhase.Playing:
                return Pointable.ReadsOn;
            // Toma's căluș (plan 46 · CP23): a click reads on past its brief and its end; the dance is the stick's
            case GameState.Calus when flow.CalusScreen.Phase != CalusPhase.Dancing:
                return Pointable.ReadsOn;
            // Lavinia's choir (plan 46 · CP24): a click reads on past its brief and its end; the song is the stick's
            case GameState.Choir when flow.ChoirScreen.Phase != ChoirPhase.Singing:
                return Pointable.ReadsOn;
            // The card-flip table (plan 42 · PS3)
            case GameState.Cabinet:
                return flow.MatchThreeScreen.IsActive ? flow.MatchThreeScreen
                    : flow.PinballScreen.IsActive ? flow.PinballScreen : flow.PictureLogicScreen;
            case GameState.CafeOrders:
                return flow.CafeOrdersScreen;
            case GameState.CardFlip:
                return flow.CardFlipScreen;
            // The cards of the people beaten, on the Trainer Card's last page (plan 43 · LF2)
            case GameState.TrainerCard when flow.TrainerCardScreen.OnCards:
                return new Pointable(flow.TrainerCardScreen.HitTest, flow.TrainerCardScreen.PointAt);
            // The card designer (plan 43 · LF1): its rows, the six's list and the signature's pad
            case GameState.CardDesign:
                return new Pointable(flow.CardDesignScreen.HitTest, flow.CardDesignScreen.PointAt);
            // The film desk (plan 43 · LF10): its rows, and its title's keys
            case GameState.FilmDesk:
                return flow.FilmDeskScreen;
            // The photo studio (plan 43 · LF5): its rows, the case's Seals and the stage a Seal is carried over
            case GameState.Studio:
                return new Pointable(flow.StudioScreen.HitTest, flow.StudioScreen.PointAt);
            // The care close-up (plan 35 · BN2, BN8): its tray, the hand over the picture, the play's rows and pieces
            case GameState.Care:
                return new Pointable(flow.CareScreen.HitTest, flow.CareScreen.PointAt, flow.CareScreen.Press);
            default:
                return null;
        }
    }
}
