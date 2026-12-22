using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The player's life (plan 43): the card they design (LF1), and where the phrase picker goes back to when the designer
/// asked for the greeting.
/// </summary>
public sealed partial class GameFlow
{
    /// <summary>The Trainer Card as the player designed it (plan 43 · LF1); null for a card never designed.</summary>
    public CardDesign? CardDesign { get; set; }

    /// <summary>The cards of the people beaten (plan 43 · LF2).</summary>
    public CardAlbum CardAlbum { get; } = new();

    /// <summary>The cafés' cards (plan 43 · LF9).</summary>
    public CafeCards CafeCards { get; } = new();

    /// <summary>The café card shown over the field (plan 43 · LF9).</summary>
    public UI.CafeCardScreen CafeCardScreen { get; } = new();
    public UI.CafeOrdersScreen CafeOrdersScreen { get; } = new();

    /// <summary>The card designer (plan 43 · LF1).</summary>
    public CardDesignScreen CardDesignScreen { get; } = new();

    /// <summary>The salon's chair and the dye house's counter (plan 43 · LF3).</summary>
    public SalonScreen SalonScreen { get; } = new();

    /// <summary>The player's photo book and its screen (plan 43 · LF4).</summary>
    public PhotoBook PhotoBook { get; } = new();
    public PhotoBookScreen PhotoBookScreen { get; } = new();

    /// <summary>The photo tour's report and its ride's screen (plan 44 · SD5).</summary>
    public TourReport PhotoTour { get; } = new();
    public PhotoTourScreen PhotoTourScreen { get; } = new();

    /// <summary>The delve's record (plan 44 · SD9), the run under way and its screen (SD8), and where the player waits at the camp.</summary>
    public Models.Delve.DelveRecord DelveRecord { get; set; } = new();
    public Models.Delve.DelveRun? Delve { get; set; }
    public DelveScreen DelveScreen { get; } = new();
    public (Overworld.Map Map, int X, int Y, Data.Direction Facing)? DelveCamp { get; set; }

    /// <summary>The camp's board on a screen of its own (plan 44 · SD9).</summary>
    public DelveBoardScreen DelveBoardScreen { get; } = new();

    /// <summary>The loop catch's screen (plan 44 · SD10); a try is never saved.</summary>
    public LoopScreen LoopScreen { get; } = new();

    /// <summary>Toma's căluș on its screen (plan 46 · CP23); a dance is never saved.</summary>
    public CalusScreen CalusScreen { get; } = new();

    /// <summary>Lavinia's choir on its screen (plan 46 · CP24); a song is never saved.</summary>
    public ChoirScreen ChoirScreen { get; } = new();

    /// <summary>The photo tour's report on a screen of its own (plan 44 · SD6).</summary>
    public TourReportScreen TourReportScreen { get; } = new();

    /// <summary>The photo studio (plan 43 · LF5) and the composition it was last left on (saved as <c>SaveData.LastStudioShot</c>).</summary>
    public StudioScreen StudioScreen { get; } = new();
    public StudioShot? LastStudioShot { get; set; }

    /// <summary>
    /// Where the phrase picker goes back to (plan 43 · LF1): the field, as a script's <c>phrase</c> has it, or the card
    /// designer, whose greeting it is, which hears no answer.
    /// </summary>
    public GameState PhrasesReturn { get; set; } = GameState.Overworld;
}
