using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The screens' logic (plan 16 · T11c): the menus, the text box and the field's notices, each a screen whose logic
/// takes no window, held by the flow and drawn by the engine. The screens that render figures of their own offscreen
/// (the title, the introduction, the evolution scene, the wardrobe, plan 16 · T11f) make their pictures only when the
/// engine asks them to render, so they are made and steered here with no window too. A frame of actions reaches them
/// all through <see cref="Act"/>.
/// </summary>
public sealed partial class GameFlow
{
    public StartMenu StartMenu { get; } = new();
    public PartyScreen PartyScreen { get; } = new();
    public BagScreen BagScreen { get; } = new();
    public PokedexScreen PokedexScreen { get; } = new();
    public TrainerCardScreen TrainerCardScreen { get; } = new();
    public StarterSelectScreen StarterSelectScreen { get; } = new();
    public ShopScreen ShopScreen { get; } = new();
    public PCScreen PCScreen { get; } = new();
    public OptionsScreen OptionsScreen { get; } = new();
    public SaveScreen SaveScreen { get; } = new();
    public TownMapScreen TownMapScreen { get; } = new();

    /// <summary>A flight over a region from Fly's choice (plan 38 · EX7).</summary>
    public SoarScreen SoarScreen { get; } = new();

    /// <summary>The place of the day landed on last and its map, laid from the day's seed (plan 38 · EX7, part b); not saved.</summary>
    public Overworld.Map? SkyPlaceMap { get; set; }
    public Overworld.SkyPlace? SkyPlaceShown { get; set; }

    /// <summary>The title, made afresh with the slots as the game starts and after a save is deleted.</summary>
    public TitleScreen TitleScreen { get; set; } = new(null);
    public IntroScreen IntroScreen { get; } = new();
    public EvolutionScreen EvolutionScreen { get; } = new();
    public WardrobeScreen WardrobeScreen { get; } = new();

    /// <summary>The screens of the game's other corners (plan 16 · T11g): each made its pictures, if any, only when drawn.</summary>
    public HallOfFameScreen HallOfFameScreen { get; } = new();
    public JournalScreen JournalScreen { get; } = new();

    /// <summary>The Book of Tales (plan 46 · CP11).</summary>
    public BookOfTalesScreen BookOfTalesScreen { get; } = new();
    public NotesScreen NotesScreen { get; } = new();
    public ReplayListScreen ReplayListScreen { get; } = new();
    /// <summary>The film desk (plan 43 · LF10), and where a film watched goes back to: the Vs. Recorder's list or the desk.</summary>
    public FilmDeskScreen FilmDeskScreen { get; } = new();
    public GameState FilmReturn { get; set; } = GameState.ReplayList;
    public MigrateScreen MigrateScreen { get; } = new();
    /// <summary>The title's HOME (plan 12 · Q28, Q29).</summary>
    public HomeScreen HomeScreen { get; } = new();
    /// <summary>The jukebox (plan 12 · Q15), and where it goes back to.</summary>
    public JukeboxScreen JukeboxScreen { get; } = new();
    /// <summary>The start menu's REQUESTS (plan 12 · Q21).</summary>
    public RequestsScreen RequestsScreen { get; } = new();
    /// <summary>A PC's Poké Jobs board (plan 15 · E3).</summary>
    public JobsScreen JobsScreen { get; } = new();
    public CampScreen CampScreen { get; } = new();
    public CareScreen CareScreen { get; } = new();
    public GameState JukeboxReturn { get; set; } = GameState.Title;
    /// <summary>The gallery (plan 12 · Q30), and where it goes back to: the title or the Pokédex.</summary>
    public GalleryScreen GalleryScreen { get; } = new();
    public GameState GalleryReturn { get; set; } = GameState.Title;
    /// <summary>The title's BATTLE ROOM and its team builder (plan 13 · V13, V26).</summary>
    public BattleRoomScreen BattleRoomScreen { get; } = new();
    public TeamBuilderScreen TeamBuilderScreen { get; } = new();
    public FriendsScreen FriendsScreen { get; } = new();
    /// <summary>The title's CREDITS (plan 16 · T1): whose work is in the game.</summary>
    public TitleCreditsScreen TitleCreditsScreen { get; } = new();
    /// <summary>The first start's page of options (plan 16 · T24).</summary>
    public FirstStartScreen FirstStartScreen { get; } = new();
    public HatchScreen HatchScreen { get; } = new();
    /// <summary>A locked heart opening (plan 44 · SD2).</summary>
    public HeartOpeningScreen HeartOpeningScreen { get; } = new();
    /// <summary>The body between kits, at a crossing between a chibi region and a grown one (plan 30).</summary>
    public KitCrossingScreen KitCrossingScreen { get; } = new();
    public HallOfFameCeremony Ceremony { get; } = new();
    public CreditsScreen Credits { get; } = new();
    public SealCaseScreen SealCaseScreen { get; } = new();
    public SealShopScreen SealShopScreen { get; } = new();
    public FashionCaseScreen FashionCaseScreen { get; } = new();
    public ApricornBoxScreen ApricornBoxScreen { get; } = new();
    public CraftingScreen CraftingScreen { get; } = new();
    public GiftBoxScreen GiftBoxScreen { get; } = new();
    public DressingRoomScreen DressingRoomScreen { get; } = new();
    public StageShowScreen StageShowScreen { get; } = new();
    public CardFlipScreen CardFlipScreen { get; } = new();
    public MatchThreeScreen MatchThreeScreen { get; } = new();
    public PictureLogicScreen PictureLogicScreen { get; } = new();
    public PinballScreen PinballScreen { get; } = new();
    public TradeBoardScreen TradeBoardScreen { get; } = new();
    public PowersScreen PowersScreen { get; } = new();
    public StrollCounterScreen StrollScreen { get; } = new();
    public MissionBoardScreen MissionBoardScreen { get; } = new();
    public TrainingScreen TrainingScreen { get; } = new();
    public PhotoAlbumScreen PhotoAlbumScreen { get; } = new();
    public GlobalLinkScreen GlobalLinkScreen { get; } = new();
    public PoffinCookingScreen PoffinCookingScreen { get; } = new();
    public PoffinCaseScreen PoffinCaseScreen { get; } = new();
    /// <summary>A Hoenn contest, the Pokéblock Case and the Berry Blender (plan 21 · H11).</summary>
    public AppealScreen AppealScreen { get; } = new();
    public PokeblockCaseScreen PokeblockCaseScreen { get; } = new();
    public BlenderScreen BlenderScreen { get; } = new();
    public PokegearScreen PokegearScreen { get; } = new();
    public PokeNavScreen PokeNavScreen { get; } = new();
    public PhoneScreen PhoneScreen { get; } = new();
    public AlphPuzzleScreen AlphPuzzleScreen { get; } = new();
    /// <summary>The Bug-Catching Contest's board of results (plan 15 · E5).</summary>
    public BugContestResultsScreen BugContestResultsScreen { get; } = new();
    /// <summary>The Pokéathlon's courses, team and events (plan 15 · E6).</summary>
    public AthlonScreen AthlonScreen { get; } = new();
    /// <summary>Trick surfing off a beach (plan 42 · PS7).</summary>
    public RideScreen RideScreen { get; } = new();
    public PhraseScreen PhraseScreen { get; } = new();
    public RivalNamingScreen RivalNamingScreen { get; } = new();
    /// <summary>The keyboard for a Pokémon's name (plan 12 · Q19).</summary>
    public NicknameScreen NicknameScreen { get; } = new();
    public SuperContestScreen SuperContestScreen { get; } = new();
    public SlotMachineScreen SlotMachineScreen { get; } = new();
    public ReelMachineScreen ReelMachineScreen { get; } = new();
    public RouletteScreen RouletteScreen { get; } = new();
    public MiningScreen MiningScreen { get; } = new();
    public UndergroundScreen UndergroundScreen { get; } = new();
    public DecorationScreen DecorationScreen { get; } = new();
    public FrontierRecordsScreen FrontierRecordsScreen { get; } = new();
    public FactoryScreen FactoryScreen { get; } = new();
    public HallBoardScreen HallBoardScreen { get; } = new();
    public CastleScreen CastleScreen { get; } = new();
    public ArcadeBoardScreen ArcadeBoardScreen { get; } = new();
    public BracketScreen BracketScreen { get; } = new();
    public TournamentScreen TournamentScreen { get; } = new();
    public PoketchView PoketchView { get; } = new();

    /// <summary>A question's answers, shown beside the text box once the question is written out.</summary>
    public ChoiceBox Choice { get; } = new();

    /// <summary>The text box; a tool may hand the game another.</summary>
    public DialogueManager Dialogue { get; set; } = new();

    /// <summary>The place's name as the player comes into it.</summary>
    public LocationSign LocationSign { get; } = new();

    /// <summary>A line over the field that goes by itself ("Game saved.").</summary>
    public Toast Toast { get; } = new();

    /// <summary>The notice of a medal won (plan 13 · V9), with the options' MEDAL NOTICES row on.</summary>
    public MedalNotice MedalNotice { get; } = new();

    /// <summary>
    /// Hands this thread's reads the frame's actions in place of the keys (<see cref="InputManager.Feed"/>), for a
    /// game steered with no window: the screens, the field and the battle read them as they read the keys. Null gives
    /// the keys back.
    /// </summary>
    public void Act(ActionFrame? actions) => InputManager.Feed(actions);
}
