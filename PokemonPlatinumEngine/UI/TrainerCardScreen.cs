using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>
/// One region's badges as the Trainer Card shows them (plan 18 · W2): the region, the names of its badges in its own
/// order (none to eight, from its file), the ones won as a mask, and whether its Hall of Fame has been entered.
/// </summary>
public sealed record CardRegion(string Id, int Generation, IReadOnlyList<string> BadgeNames, int Badges, bool Champion = false)
{
    /// <summary>The species of the region's own Pokédex seen and caught (plan 18 · W3); null for a region whose Pokédex the player hasn't.</summary>
    public (int Seen, int Caught, int Of)? Pokedex { get; init; }

    /// <summary>The house of titles' title earned (plan 37 · FC4, Kalos's page alone), 1 to 7; 0 for none.</summary>
    public int HouseTitle { get; init; }

    /// <summary>Its badges are an island challenge's stamps (plan 23 · Z6: Alola's grand trials), and the card says so.</summary>
    public bool Stamps { get; init; }

    /// <summary>
    /// Its steps are the Z-A Royale's ranks (plan 23 · Z24: Lumiose's era): the rank held, 0 (Z) to 25 (A), the points toward
    /// the next ticket and what they must reach, and whether a ticket is in hand; null for a region of Badges.
    /// </summary>
    public (int Rank, int Points, int Threshold, bool Ticket)? Royale { get; init; }

    /// <summary>How many of the region's badges are won.</summary>
    public int Count => TitleScreen.CountBadges(Badges);

    public bool Has(int index) => (Badges & (1 << index)) != 0;
}

/// <summary>What the Trainer Card shows of the player. <see cref="Here"/> is the region the player is in, whose badges the front shows.</summary>
public sealed record TrainerCardInfo(string Name, int TrainerId, int Money, int Seen, int Caught, float PlayTimeSeconds, CardRegion Here, DateTime? Started)
{
    /// <summary>The card's score and colour (plan 06 · R12: <see cref="TrainerScore"/>, <see cref="TrainerCardRules"/>).</summary>
    public int Score { get; init; }
    public TrainerCardRules.CardColour Colour { get; init; } = TrainerCardRules.CardColour.Normal;

    /// <summary>How many of the five things that colour the card are done (its stars).</summary>
    public int Stars { get; init; }

    /// <summary>The line that says what to do next (plan 12 · Q14); empty for none, which leaves the front as it was.</summary>
    public string NextObjective { get; init; } = "";

    /// <summary>The back: when the player first entered the Hall of Fame, and their link battles and trades (none until plan 07).</summary>
    public DateTime? HallOfFameDebut { get; init; }
    public int LinkWins { get; init; }
    public int LinkLosses { get; init; }
    public int LinkTrades { get; init; }

    /// <summary>The Super Contests entered and won (plan 06 · R17b).</summary>
    public int ContestsEntered { get; init; }
    public int ContestsWon { get; init; }

    /// <summary>
    /// Every region the player has been in, in the journey's order, each a page of its own once there are two or more
    /// (plan 18 · W2, decision 1); with one, the card has its front and its back only.
    /// </summary>
    public IReadOnlyList<CardRegion> Regions { get; init; } = Array.Empty<CardRegion>();

    /// <summary>The regions that have a page: every one, once there are two or more.</summary>
    public IReadOnlyList<CardRegion> RegionPages => Regions.Count > 1 ? Regions : Array.Empty<CardRegion>();

    /// <summary>What the game has counted (plan 13 · V8); the card has its statistics page once this holds anything.</summary>
    public Models.Statistics? Counts { get; init; }

    /// <summary>The medals won (plan 13 · V9); the card has the medals' page while this is set.</summary>
    public Models.Medals? Medals { get; init; }

    /// <summary>What the medals are judged by (plan 13 · V9): the page's progress toward each.</summary>
    public Models.MedalFacts? MedalFacts { get; init; }

    /// <summary>The ways the game is played (plan 13 · V1); null for Normal, which gives the card no page for it.</summary>
    public Models.RunRules? Run { get; init; }

    /// <summary>The run's fallen under the Nuzlocke (plan 13 · V4), oldest first, as the Run page shows them; empty for none.</summary>
    public IReadOnlyList<CardFallen> Graveyard { get; init; } = Array.Empty<CardFallen>();

    /// <summary>The run has ended (plan 13 · V4): the Run page says so.</summary>
    public bool RunEnded { get; init; }

    /// <summary>How many times the journey has begun again by New Game+ (plan 13 · V11): the Run page says so; 0 for a first journey.</summary>
    public int Clears { get; init; }

    /// <summary>
    /// The Masters' Hall's titles won (plan 14 · B15), by National Pokédex number; empty for none, which gives the card
    /// no page for them.
    /// </summary>
    public IReadOnlyList<CardTitle> Titles { get; init; } = Array.Empty<CardTitle>();

    /// <summary>How many titles there are to win (a master for every species).</summary>
    public int TitlesOf { get; init; }

    /// <summary>The title won last, as the class is named ("Bidoof Master"), under the player's name on the front; empty for none.</summary>
    public string LatestTitle { get; init; } = "";

    /// <summary>The cards of the people beaten (plan 43 · LF2), by region and then by when they were won; empty for none, which gives the card no page for them.</summary>
    public IReadOnlyList<AlbumEntry> Album { get; init; } = Array.Empty<AlbumEntry>();

    /// <summary>The card as the player designed it (plan 43 · LF1); null for a card never designed, whose front is today's.</summary>
    public TrainerCardFace? Design { get; init; }

    /// <summary>
    /// The player's bust where their look is of the grown kit (plan 30, the card's grown portrait; style guide, "Live rigs
    /// in the field"), drawn on the plate in place of the field sprite; null in a chibi region, with no window, and while
    /// it is made (the plate stands empty meanwhile).
    /// </summary>
    public Texture2D? Bust { get; init; }

    /// <summary>Whether the plate shows a grown bust rather than a field sprite: the bust, made or still being made.</summary>
    public bool Grown { get; init; }
}

/// <summary>
/// The face of a designed card (plan 43 · LF1), as the engine resolves it once when the card or the designer opens: the
/// background (one of the file's, or a Fashion Case backdrop's number), the frame, the posed figure's picture (none
/// with no window or while it is made), the Pokémon shown, the greeting's words, the title under the name and the
/// signature (null for none).
/// </summary>
public sealed record TrainerCardFace(Models.CardBackground? Background, int? Backdrop, Models.CardFrame? Frame, Texture2D? Figure,
    IReadOnlyList<Pokemon> Shown, string Greeting, string Title, Models.SignaturePad? Signature);

/// <summary>
/// A card of the people beaten as the album shows it (plan 43 · LF2), resolved once when the card opens: their name,
/// their rank and region in the language chosen, the look their bust is of (in their region's kit), the team first
/// beaten, the colours of their band and what they say in battle (empty for nothing).
/// </summary>
public sealed record AlbumEntry(string Name, string Rank, string Region, string Look, IReadOnlyList<AlbumMon> Team, BattleBand Band, string Line);

/// <summary>A Pokémon of a card's team: the model its icon is of, and its species' name in the language chosen.</summary>
public sealed record AlbumMon(string Model, string Species);

/// <summary>Where the cards' page stands as it is drawn (plan 43 · LF2): the card chosen, whether it is opened, and its busts by their look and size.</summary>
public readonly record struct AlbumShown(int Cursor, bool Opened, Func<string, bool, Texture2D?>? Bust);

/// <summary>A title of the Masters' Hall as the card lists it (plan 14 · B15): its species' National Pokédex number and the title, in the language chosen.</summary>
public sealed record CardTitle(int Number, string Title);

/// <summary>A Pokémon of the run's graveyard as the card shows it: its name, its species, its level and where it fell, all in the language chosen.</summary>
public sealed record CardFallen(string Name, string Species, int Level, string Place);

/// <summary>
/// The pages of the Trainer Card (plan 18 · W2; plan 13 · V1, V13 add theirs at the end): the front, its back, and a
/// page for each region the player has been in.
/// </summary>
public enum CardPage { Front, Back, Run, Statistics, Region, Titles, Medals, Cards }

/// <summary>
/// The Trainer Card: who the player is, what they have, how long they have played and the badges they have
/// won, with their own field sprite as the portrait; its colour and stars by what they have done, and A turns it
/// over to its back (plan 06 · R12). Once the player has been in two regions, left and right go on to a page for
/// each (plan 18 · W2).
/// </summary>
public class TrainerCardScreen
{
    private const float AppearTime = 0.35f;

    /// <summary>How long turning the card over takes: it narrows to its edge, then opens on the other side.</summary>
    public const float FlipTime = 0.3f;

    private float openAge, flipAge = FlipTime;
    private Texture2D? portrait;

    // The page shown and the one it is turning from: 0 is the front, 1 the back, 2 and on the regions' pages
    private int page, from;

    public bool IsActive { get; set; }

    // The item button asked for the designer (plan 43 · LF1)
    private bool designWanted;

    /// <summary>True once, after the item button on the card: the engine opens the card designer (plan 43 · LF1).</summary>
    public bool TakeDesignRequest()
    {
        bool wanted = designWanted;
        designWanted = false;
        return wanted;
    }

    /// <summary>A tool's or a test's press of the item button on the card: the designer is asked for.</summary>
    public void AskForDesigner()
    {
        if (IsActive) designWanted = true;
    }

    /// <summary>How many regions' pages the card has (none with only one region: <see cref="TrainerCardInfo.RegionPages"/>).</summary>
    public int RegionPages { get; private set; }

    /// <summary>The page shown.</summary>
    public CardPage Page => PageOf(page);

    /// <summary>On a region's page, which of <see cref="TrainerCardInfo.RegionPages"/> it is; -1 elsewhere.</summary>
    public int RegionShown => RegionOf(page);

    // 0 is the front, 1 the back, then the run's page when the game is played some way of its own (plan 13 · V1), then
    // the Masters' Hall's titles once one is won (plan 14 · B15), then the regions'
    private int RunPageIndex => hasRun ? 2 : -1;
    private int StatsPageIndex => hasStats ? (hasRun ? 3 : 2) : -1;
    private int MedalsPageIndex => hasMedals ? 2 + (hasRun ? 1 : 0) + (hasStats ? 1 : 0) : -1;
    private int TitlesPageIndex => titles > 0 ? 2 + (hasRun ? 1 : 0) + (hasStats ? 1 : 0) + (hasMedals ? 1 : 0) : -1;
    private int FirstRegionPage => 2 + (hasRun ? 1 : 0) + (hasStats ? 1 : 0) + (hasMedals ? 1 : 0) + (titles > 0 ? 1 : 0);
    private int RegionOf(int index) => index >= FirstRegionPage && index < FirstRegionPage + RegionPages ? index - FirstRegionPage : -1;
    // The cards of the people beaten come last, after the regions' (plan 43 · LF2)
    private int CardsPageIndex => cards > 0 ? FirstRegionPage + RegionPages : -1;
    private int LastPage => FirstRegionPage - 1 + RegionPages + (cards > 0 ? 1 : 0);

    // ------------------------------------------------------------------ the cards of the people beaten (plan 43 · LF2)

    /// <summary>How many cards stand side by side on the cards' page, and how many rows of them.</summary>
    public const int CardColumns = 3, CardRows = 3;

    /// <summary>How many cards a sheet of the page holds.</summary>
    public const int CardsPerSheet = CardColumns * CardRows;

    private int cards;

    /// <summary>Whether the card has the cards' page (plan 43 · LF2): only once one is won.</summary>
    public bool HasCardsPage => cards > 0;

    /// <summary>The card chosen on the cards' page, by its place in the album.</summary>
    public int CardCursor { get; private set; }

    /// <summary>Whether the chosen card is opened large.</summary>
    public bool CardOpened { get; private set; }

    /// <summary>The sheet of nine the chosen card stands on, and how many sheets there are.</summary>
    public int Sheet => CardCursor / CardsPerSheet;
    public int Sheets => Math.Max(1, (cards + CardsPerSheet - 1) / CardsPerSheet);

    /// <summary>Whether the cards' page is the one shown.</summary>
    public bool OnCards => IsActive && Page == CardPage.Cards;

    /// <summary>Whether the cards' page is in the picture: shown, or still turning away (the card's first half of a turn).</summary>
    public bool ShowsCards => IsActive && (Page == CardPage.Cards || (flipAge < FlipTime / 2f && PageOf(from) == CardPage.Cards));

    /// <summary>
    /// The arrows on the cards' page: left and right a card, up and down a row (a sheet runs on into the next), and left
    /// on the very first card turns back to the page before. Opened large, left and right go through the cards.
    /// </summary>
    public bool MoveCard(int dx, int dy)
    {
        if (!OnCards || (CardOpened && dy != 0)) return false;
        if (!CardOpened && dx < 0 && CardCursor == 0) return Turn(-1);
        int to = CardCursor + Math.Sign(dx) + Math.Sign(dy) * CardColumns;
        // Down onto a last row that is shorter lands on its end
        if (dy > 0 && to >= cards && CardCursor / CardColumns < (cards - 1) / CardColumns) to = cards - 1;
        if (to < 0 || to >= cards || to == CardCursor) return false;
        CardCursor = to;
        AudioManager.PlaySound("cursor");
        return true;
    }

    /// <summary>The A button: on the cards' page it opens the chosen card large and puts it back; elsewhere it turns the card over.</summary>
    public void PressConfirm()
    {
        if (!IsActive) return;
        if (!OnCards)
        {
            Flip();
            return;
        }
        CardOpened = !CardOpened;
        AudioManager.PlaySound("page");
    }

    /// <summary>The B button: puts an opened card back, or else puts the Trainer Card away.</summary>
    public void PressCancel()
    {
        if (!IsActive) return;
        if (CardOpened) CardOpened = false;
        else Close();
        AudioManager.PlaySound("cancel");
    }

    /// <summary>The pointer: the card of the sheet under it, anywhere while one is opened (a click puts it back); nothing on the other pages.</summary>
    public int? HitTest(Vector2 at)
    {
        if (!OnCards) return null;
        if (CardOpened) return UiPointer.Anywhere;
        var rects = ModernUi.AlbumCells(1920, Math.Min(CardsPerSheet, cards - Sheet * CardsPerSheet));
        int? hit = UiPointer.Hit(rects, at);
        return hit is int i ? Sheet * CardsPerSheet + i : null;
    }

    /// <summary>The pointer over a card of the sheet brings the cursor onto it.</summary>
    public void PointAt(int index)
    {
        if (!OnCards || CardOpened || index < 0 || index >= cards || index == CardCursor) return;
        CardCursor = index;
        AudioManager.PlaySound("cursor");
    }

    /// <summary>Whether the card has a page for the ways the game is played (plan 13 · V1): only when they are not Normal.</summary>
    public bool HasRunPage => hasRun;
    private bool hasRun;

    /// <summary>Whether the card has the statistics page (plan 13 · V8): once anything is counted.</summary>
    public bool HasStatsPage => hasStats;
    private bool hasStats;

    /// <summary>The group of counters the statistics page shows (up and down change it).</summary>
    public int StatTab { get; private set; }

    /// <summary>Moves to the next group of counters or the one before, wrapping; false off the statistics page.</summary>
    public bool ChangeStatTab(int step)
    {
        if (Page != CardPage.Statistics || step == 0) return false;
        int groups = Enum.GetValues<StatGroup>().Length;
        StatTab = ((StatTab + Math.Sign(step)) % groups + groups) % groups;
        AudioManager.PlaySound("cursor");
        return true;
    }

    /// <summary>Whether the card has the medals' page (plan 13 · V9): once anything is counted or a medal is won.</summary>
    public bool HasMedalsPage => hasMedals;
    private bool hasMedals;

    /// <summary>The category of medals the medals' page shows (up and down change it).</summary>
    public int MedalTab { get; private set; }

    /// <summary>Moves to the next category of medals or the one before, wrapping; false off the medals' page.</summary>
    public bool ChangeMedalTab(int step)
    {
        if (Page != CardPage.Medals || step == 0) return false;
        int groups = Enum.GetValues<Models.MedalCategory>().Length;
        MedalTab = ((MedalTab + Math.Sign(step)) % groups + groups) % groups;
        AudioManager.PlaySound("cursor");
        return true;
    }

    /// <summary>Whether the card has a page of the Masters' Hall's titles (plan 14 · B15): only once one is won.</summary>
    public bool HasTitlesPage => titles > 0;
    private int titles;

    /// <summary>
    /// The first row of titles the page shows (plan 14 · B15): up and down move it a row while the page is shown, and it
    /// never runs past the last row that still fills the page.
    /// </summary>
    public int TitleRow { get; private set; }

    /// <summary>How many rows of titles the page holds at once, <see cref="TitleColumns"/> to a row; <see cref="ModernUi.CardTitleRows"/> is what its panel holds.</summary>
    public const int TitleRows = 9;

    /// <summary>How many titles stand side by side in a row of the page.</summary>
    public const int TitleColumns = 3;

    /// <summary>The last first row the page may show: the rows of titles less a page.</summary>
    public int LastTitleRow => Math.Max(0, (titles + TitleColumns - 1) / TitleColumns - TitleRows);

    /// <summary>Moves the page of titles a row down or up (plan 14 · B15); false where it is shown in full or at either end.</summary>
    public bool ScrollTitles(int step)
    {
        int to = Math.Clamp(TitleRow + Math.Sign(step), 0, LastTitleRow);
        if (to == TitleRow) return false;
        TitleRow = to;
        AudioManager.PlaySound("cursor");
        return true;
    }

    /// <summary>Whether the card is turned over to its back (A turns it, as in the original).</summary>
    public bool ShowingBack => Page == CardPage.Back;

    private CardPage PageOf(int index) =>
        index == 0 ? CardPage.Front : index == 1 ? CardPage.Back : index == RunPageIndex ? CardPage.Run
        : index == StatsPageIndex ? CardPage.Statistics : index == MedalsPageIndex ? CardPage.Medals : index == TitlesPageIndex ? CardPage.Titles
        : index == CardsPageIndex ? CardPage.Cards : CardPage.Region;

    /// <summary>Turns the card over: the front to its back and the back to its front; a region's page goes back to the front.</summary>
    public void Flip() => TurnTo(page == 0 ? 1 : 0);

    /// <summary>Goes to the next page or the one before (left and right), while there are regions' pages; false at either end.</summary>
    public bool Turn(int step)
    {
        int to = page + Math.Sign(step);
        if (LastPage <= 1 || step == 0 || to < 0 || to > LastPage) return false;
        TurnTo(to);
        return true;
    }

    private void TurnTo(int to)
    {
        CardOpened = false;
        from = page;
        page = to;
        flipAge = 0f;
        AudioManager.PlaySound("page");
    }

    /// <param name="portrait">The player's field sprite (baked outside any texture mode); none in tests.</param>
    /// <param name="regionPages">How many regions' pages the card has (<see cref="TrainerCardInfo.RegionPages"/>).</param>
    /// <param name="titles">How many of the Masters' Hall's titles are won (plan 14 · B15); the card has their page with one or more.</param>
    /// <param name="cards">How many cards of the people beaten the album holds (plan 43 · LF2); the card has their page with one or more.</param>
    public void Open(Texture2D? portrait = null, int regionPages = 0, bool hasRun = false, int titles = 0, bool hasStats = false, bool hasMedals = false, int cards = 0)
    {
        this.cards = Math.Max(0, cards);
        CardCursor = 0;
        CardOpened = false;
        IsActive = true;
        this.hasStats = hasStats;
        this.hasMedals = hasMedals;
        StatTab = MedalTab = 0;
        page = from = 0;
        openAge = 0f;
        flipAge = FlipTime;
        this.portrait = portrait;
        RegionPages = Math.Max(0, regionPages);
        this.hasRun = hasRun;
        this.titles = Math.Max(0, titles);
        TitleRow = 0;
    }

    /// <summary>Goes straight to a page the card has (a tool's way to it; false where the card has no such page).</summary>
    public bool GoTo(CardPage to)
    {
        for (int i = 0; i <= LastPage; i++)
            if (PageOf(i) == to)
            {
                if (i != page) TurnTo(i);
                return true;
            }
        return false;
    }

    public void Close() => IsActive = false;

    /// <summary>A trainer's number as the card prints it: five digits.</summary>
    public static string FormatId(int trainerId) => StreamSafe.Id((((trainerId % 100000) + 100000) % 100000).ToString("D5"));

    public void Update(float dt = 1f / 60f)
    {
        if (!IsActive) return;
        openAge += dt;
        flipAge += dt;

        if (InputManager.IsActionPressed(GameAction.Confirm)) PressConfirm();
        else if (InputManager.IsActionPressed(GameAction.Item)) AskForDesigner();
        else if (InputManager.IsActionPressed(GameAction.Cancel)) PressCancel();
        else if (InputManager.IsActionPressed(GameAction.Menu))
        {
            Close();
            AudioManager.PlaySound("cancel");
        }
        else if (OnCards)
        {
            if (InputManager.IsActionPressed(GameAction.Left)) MoveCard(-1, 0);
            else if (InputManager.IsActionPressed(GameAction.Right)) MoveCard(1, 0);
            else if (InputManager.IsActionPressed(GameAction.Up)) MoveCard(0, -1);
            else if (InputManager.IsActionPressed(GameAction.Down)) MoveCard(0, 1);
        }
        else if (InputManager.IsActionPressed(GameAction.Left)) Turn(-1);
        else if (InputManager.IsActionPressed(GameAction.Right)) Turn(1);
        else if (Page == CardPage.Statistics && InputManager.IsActionPressed(GameAction.Down)) ChangeStatTab(1);
        else if (Page == CardPage.Statistics && InputManager.IsActionPressed(GameAction.Up)) ChangeStatTab(-1);
        else if (Page == CardPage.Medals && InputManager.IsActionPressed(GameAction.Down)) ChangeMedalTab(1);
        else if (Page == CardPage.Medals && InputManager.IsActionPressed(GameAction.Up)) ChangeMedalTab(-1);
        else if (Page == CardPage.Titles && InputManager.IsActionPressed(GameAction.Down)) ScrollTitles(1);
        else if (Page == CardPage.Titles && InputManager.IsActionPressed(GameAction.Up)) ScrollTitles(-1);
    }

    /// <param name="bust">A card's bust by its look, large (opened) or small; null while there is none (a plain bust shows).</param>
    public void Draw(int screenWidth, int screenHeight, TrainerCardInfo info, Func<string, bool, Texture2D?>? bust = null)
    {
        if (!IsActive) return;
        ModernUi.DrawTrainerCard(screenWidth, screenHeight, info, portrait, Math.Clamp(openAge / AppearTime, 0f, 1f),
            new CardSide(Page, RegionShown), new CardSide(PageOf(from), RegionOf(from)), Math.Clamp(flipAge / FlipTime, 0f, 1f), TitleRow, StatTab, MedalTab,
            new AlbumShown(CardCursor, CardOpened, bust));
    }
}

/// <summary>A side of the Trainer Card being drawn: a page, and on a region's page which region.</summary>
public readonly record struct CardSide(CardPage Page, int Region = -1);
