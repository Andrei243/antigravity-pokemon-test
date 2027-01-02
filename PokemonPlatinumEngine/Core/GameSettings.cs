using System;
using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;
using PokemonPlatinumEngine.Core.Diagnostics;

namespace PokemonPlatinumEngine.Core;

public enum GraphicsQuality { Low, Medium, High }

/// <summary>What a graphics quality preset turns on.</summary>
/// <param name="SceneScale">3D scene resolution in layout units: 2 renders the scene at 3840x2160, 1 at 1920x1080.</param>
/// <param name="ShadowTaps">Filtered lookups of the shadow map to a pixel: 1, 4 or 9, for an edge two, three or four texels soft.</param>
/// <param name="Reflections">Whether water mirrors what stands by it (plan 09 · L10; style guide, "Water"): a pass of its own where water is in view.</param>
public readonly record struct QualityProfile(float SceneScale, bool AmbientOcclusion, bool Fxaa, int ShadowTaps, int ShadowMapSize, bool DepthOfField, bool Reflections)
{
    public static QualityProfile For(GraphicsQuality quality) => quality switch
    {
        GraphicsQuality.Low => new QualityProfile(1f, false, true, 1, 1024, false, Reflections: false),
        GraphicsQuality.Medium => new QualityProfile(1.5f, true, true, 4, 2048, true, Reflections: true),
        _ => new QualityProfile(2f, true, true, 9, 2048, true, Reflections: true)
    };
}

/// <summary>
/// What the sound comes out of: speakers or headphones as they are, the handheld's own small speakers, or one
/// channel (plan 08 · P1, Platinum's MONO: both sides of the stereo picture in each ear).
/// </summary>
public enum SpeakerMode { Stereo, Handheld, Mono }

/// <summary>
/// Platinum's Battle Style (plan 08 · P1): Shift asks, before a trainer's next Pokémon comes out, whether to switch
/// first; Set doesn't.
/// </summary>
public enum BattleStyle { Shift, Set }

/// <summary>How much faster battles, text and scenes play while Run is held (plan 08 · P2): not at all, twice or three times as fast.</summary>
public enum SpeedUp { Off, Double, Triple }

/// <summary>Whether a line that is whole goes on by itself (plan 08 · P2): never, after a long pause or after a short one.</summary>
public enum AutoAdvance { Off, Slow, Fast }

/// <summary>
/// The frame of the text box (plan 08 · P2): our own six, drawn with shapes (style guide, "Field menus and notices").
/// <see cref="Plain"/> is the box as it has always been.
/// </summary>
public enum TextFrame { Plain, DoubleRule, Wood, Stone, Glass, Ribbon }

/// <summary>How fast written lines are typed out.</summary>
public enum TextSpeed { Slow, Normal, Fast }

/// <summary>
/// A help the newest games made their default (plan 12): off or on. The middle value, as the rules of the game in
/// progress have it, is read from older settings files alone: since plan 06 · R19 every game is played by the modern
/// rules, so it means on and the settings turn it into on as they are read (plan 12 rewrites the rows that name it).
/// </summary>
public enum RulesDefault { Off, Rules, On }

/// <summary>
/// Which of the story's scenes may be skipped by holding the menu button (plan 12 · Q20): none, as Platinum has it;
/// those this game or this machine has played to their end; or any.
/// </summary>
public enum SkipScenes { Off, Seen, Any }

/// <summary>
/// The Game Boy Advance game that is "in the console's other slot" (plan 08 · P23, the DS's dual slot): none, or one of the
/// five whose species Platinum's grass swaps in for slots 8 and 9. Not <c>Foreign.GbaGame</c>, which tells which game a
/// save file was written by.
/// </summary>
public enum SlotTwoGame { None, Ruby, Sapphire, Emerald, FireRed, LeafGreen }

/// <summary>The options' MOVEMENT row (plan 30 · FM1): as the region says, or the grid's four ways everywhere.</summary>
public enum MovementChoice { AsTheRegion, FourWays }

/// <summary>The options' BATTLES row (plan 49 · LB5): as the region says, in real time in the Lumiose era; or in turns everywhere.</summary>
public enum BattlesChoice { AsTheRegion, TurnBased }

/// <summary>
/// The options' BATTLE CAMERA row (plan 45 · BC1): the battle's camera as it was before plan 45, to the bit; each
/// region filmed in its own manner (its file's <c>battleCamera</c>); or Galar's lively manner everywhere.
/// </summary>
public enum BattleCameraChoice { Classic, Region, Lively }

public static class RulesDefaults
{
    /// <summary>Whether the help is on in a game played by these rules.</summary>
    public static bool Holds(this RulesDefault value, Data.RulesPreset preset) =>
        value == RulesDefault.On || value == RulesDefault.Rules && preset == Data.RulesPreset.Modern;
}

/// <summary>Player options, kept in settings.json next to the save.</summary>
public sealed class GameSettings
{
    public const string FileName = "settings.json";

    /// <summary>
    /// The window sizes the options offer, smallest first: the first is safe mode's. 1280×800 is the Steam Deck's screen
    /// (plan 16 · T2), where the 16:9 picture is letterboxed.
    /// </summary>
    public static readonly (int Width, int Height)[] WindowSizes = { (1280, 720), (1280, 800), (1600, 900), (1920, 1080), (2560, 1440), (3840, 2160) };

    /// <summary>The size a window takes in the options when its own isn't listed.</summary>
    public static (int Width, int Height) DefaultWindow => (1920, 1080);

    public GraphicsQuality Quality { get; set; } = GraphicsQuality.High;
    public int WindowWidth { get; set; } = 1920;
    public int WindowHeight { get; set; } = 1080;
    public bool Fullscreen { get; set; }

    /// <summary>
    /// The full-screen RESOLUTION's height (rulings, "Other shapes of screen, and the resolution"): nought for NATIVE,
    /// the preset's own picture; a smaller height of the monitor's ratio caps the 3D scene at that many rows. The window
    /// itself stays the monitor's size and no display mode is changed.
    /// </summary>
    public int FullscreenHeight { get; set; }

    public bool VSync { get; set; } = true;
    public bool Muted { get; set; }

    /// <summary>How loud the music and the fanfares play, 0 to 100.</summary>
    public int MusicVolume { get; set; } = 100;

    /// <summary>How loud the sound effects play, 0 to 100.</summary>
    public int SoundVolume { get; set; } = 100;

    /// <summary>How loud the Pokémon's cries play, 0 to 100.</summary>
    public int CryVolume { get; set; } = 100;

    /// <summary>How loud the field's ambience (rain, wind, water, caves) plays, 0 to 100.</summary>
    public int AmbienceVolume { get; set; } = 100;

    /// <summary>Stereo, the handheld's speakers, or one channel.</summary>
    public SpeakerMode Speakers { get; set; } = SpeakerMode.Stereo;

    /// <summary>
    /// Platinum's Battle Scene (plan 08 · P1): on unless chosen, as Platinum has it. Off, a battle plays no lunge, no
    /// move's effect and none of the battle's other animations, and a line's hits land as it is shown
    /// (<see cref="Battle.BattleEngine.Scene"/>); the rules don't read it.
    /// </summary>
    public bool BattleScene { get; set; } = true;

    /// <summary>
    /// Platinum's Battle Style (plan 08 · P1): Shift unless chosen, as Platinum has it, so a trainer's battle offers a
    /// switch before the trainer's next Pokémon comes out (<see cref="Battle.Sim.SwitchOfferRequest"/>).
    /// </summary>
    public BattleStyle BattleStyle { get; set; } = BattleStyle.Shift;

    /// <summary>The speed-up used while Run is held (plan 08 · P2): off unless chosen.</summary>
    public SpeedUp SpeedUp { get; set; } = SpeedUp.Off;

    /// <summary>How much the speed-up multiplies the pace of battles, text and scenes by.</summary>
    public static float SpeedFactor(SpeedUp speed) => speed switch { SpeedUp.Double => 2f, SpeedUp.Triple => 3f, _ => 1f };

    /// <summary>Whether a whole line goes on by itself (plan 08 · P2): off unless chosen; a question always waits.</summary>
    public AutoAdvance AutoAdvance { get; set; } = AutoAdvance.Off;

    /// <summary>How long a whole line waits before it goes on by itself, in seconds; null when it never does.</summary>
    public static float? AutoAdvanceAfter(AutoAdvance mode) => mode switch { AutoAdvance.Slow => 2.5f, AutoAdvance.Fast => 1.2f, _ => null };

    /// <summary>Whether the player runs unless Run is held, which then walks (plan 08 · P2): off unless chosen. Needs the Running Shoes as running does.</summary>
    public bool Autorun { get; set; }

    /// <summary>The frame of the text box (plan 08 · P2): the plain one unless chosen.</summary>
    public TextFrame Frame { get; set; } = TextFrame.Plain;

    /// <summary>
    /// Whether a trainer's battle fought with the Vs. Recorder in the bag ends with "Record this battle?" (plan 08 · P10):
    /// off unless chosen, since Platinum records only its link and Frontier battles. The Hall of Fame's battles are kept
    /// without a word whatever it says.
    /// </summary>
    public bool RecordBattles { get; set; }

    /// <summary>
    /// Platinum's Button Mode (plan 12 · Q4): Normal unless chosen. Start=X and L=A are presets of the bindings
    /// (<see cref="InputBindings.For"/>); <see cref="Bindings"/> lays a player's own over the preset.
    /// </summary>
    public ButtonMode ButtonMode { get; set; } = ButtonMode.Normal;

    /// <summary>How fast the mouse turns the camera of the open regions, 1 to 10 (<see cref="GameEngine.MouseTurn"/>): 5 unless chosen.</summary>
    public int MouseCamera { get; set; } = 5;

    /// <summary>The little relief map of the open regions (style guide, "The little map"): turning with the camera unless chosen, held north up, or off.</summary>
    public MiniMapMode MiniMap { get; set; } = MiniMapMode.Turning;

    /// <summary>How far the pad's left stick must be pushed before it walks or moves a cursor, in percent (<see cref="StickDeadZones"/>): 35 unless chosen.</summary>
    public int StickDeadZone { get; set; } = 35;

    /// <summary>The stick's dead zones the options offer, in percent.</summary>
    public static readonly int[] StickDeadZones = { 10, 15, 20, 25, 30, 35, 40, 45, 50, 60 };

    /// <summary>The pad the game reads, 0 to 3 (the options say 1 to 4): the first unless chosen.</summary>
    public int GamepadIndex { get; set; }

    /// <summary>
    /// The player's own bindings, an action's name to its keys and pad buttons, laid over the Button Mode's preset
    /// (plan 12 · Q4; the Controls page of plan 12 · Q5 writes it). Empty unless the player rebinds something.
    /// </summary>
    public Dictionary<string, SavedBinding> Bindings { get; set; } = new();

    /// <summary>The options move a volume by this much.</summary>
    public const int VolumeStep = 10;

    /// <summary>The language the game speaks (plan 17 · N1): a tag of <c>Data/text/languages.json</c>, English unless chosen.</summary>
    public string Language { get; set; } = Text.English;

    /// <summary>How fast what people say is written out.</summary>
    public TextSpeed TextSpeed { get; set; } = TextSpeed.Normal;

    /// <summary>Characters a second at a text speed (style guide, "Menu screens").</summary>
    public static float CharactersPerSecond(TextSpeed speed) => speed switch
    {
        TextSpeed.Slow => 24f,
        TextSpeed.Fast => 120f,
        _ => 45f
    };

    /// <summary>
    /// Whether a damaging move's card says how it will do against a foe already seen (plan 12 · Q10): Sun and
    /// Moon's way, on unless the player turns it off. Since every game is played by the modern rules (plan 06 · R19)
    /// the row is on or off, and a file that says <see cref="RulesDefault.Rules"/> reads as on, what it gave there.
    /// </summary>
    public RulesDefault MoveHints { get => moveHints; set => moveHints = Modern(value); }
    private RulesDefault moveHints = RulesDefault.On;

    /// <summary>
    /// Whether the trainers across the field speak at the battle's turning points (plan 11 · C12): Black and White's
    /// way, on unless the player turns it off; <see cref="RulesDefault.Rules"/> reads as on, as for the move hints.
    /// </summary>
    public RulesDefault TrainerLines { get => trainerLines; set => trainerLines = Modern(value); }
    private RulesDefault trainerLines = RulesDefault.On;

    /// <summary>
    /// Whether a line says what to do next (plan 12 · Q14): on the start menu, the Trainer Card and the save's summary, and
    /// as an aside from Mom and the nurse. The newest games keep such a log, so it is on unless the player turns it off;
    /// <see cref="RulesDefault.Rules"/> reads as on, as for the move hints.
    /// </summary>
    public RulesDefault NextObjective { get => nextObjective; set => nextObjective = Modern(value); }
    private RulesDefault nextObjective = RulesDefault.On;

    /// <summary>
    /// Whether the start menu has REQUESTS (plan 12 · Q21, <see cref="Story.Requests"/>) once an errand is known, with its
    /// page, the pinned line over the field and the giver's bubble. The newest games keep such a list, so it is on unless
    /// the player turns it off; <see cref="RulesDefault.Rules"/> reads as on, as for the move hints.
    /// </summary>
    public RulesDefault Requests { get => requests; set => requests = Modern(value); }
    private RulesDefault requests = RulesDefault.On;

    /// <summary>
    /// Whether the eight moves the HMs teach are done by a helper when no Pokémon of the team knows them (plan 12 · Q18):
    /// <see cref="RulesDefault.Rules"/> unless chosen, kept as it is (not turned into on, unlike the rows above), so a
    /// game played by Platinum's rules keeps its HMs and the modern rules give the later games' helpers; either can be chosen.
    /// </summary>
    public RulesDefault FieldHelpers { get; set; } = RulesDefault.Rules;

    /// <summary>
    /// Whether a Pokémon's party menu has REMEMBER and RENAME (plan 12 · Q19): <see cref="RulesDefault.Rules"/> unless chosen,
    /// kept as it is, so a game played by Platinum's rules keeps its menu and the modern rules give Scarlet and Violet's.
    /// </summary>
    public RulesDefault PartyTools { get; set; } = RulesDefault.Rules;

    /// <summary>
    /// Whether a hidden item within three tiles glints (plan 38 · EX3, <see cref="Overworld.Glints"/>): <see cref="RulesDefault.Rules"/>
    /// unless chosen, so a game played by the modern rules shows it, as the later games show their hidden items.
    /// </summary>
    public RulesDefault ItemGlints { get; set; } = RulesDefault.Rules;

    /// <summary>
    /// Whether the start menu has BOXES, which opens the PC anywhere the map allows, and the bag can be put in order (plan 12 · Q13):
    /// <see cref="RulesDefault.Rules"/> unless chosen, kept as it is, so a game played by Platinum's rules keeps its menu and bag.
    /// </summary>
    public RulesDefault BoxesAnywhere { get; set; } = RulesDefault.Rules;

    /// <summary>
    /// Whether the game shows a trainer tip the first time it shows something (plan 12 · Q23, <see cref="Models.Tips"/>):
    /// <see cref="RulesDefault.Rules"/> unless chosen, kept as it is, so a game played by Platinum's rules shows none and the
    /// modern rules show them; either can be chosen.
    /// </summary>
    public RulesDefault Tips { get; set; } = RulesDefault.Rules;

    /// <summary>
    /// Whether the game writes itself quietly now and then (plan 12 · Q3): after a battle, a heal, a Badge, a catch and
    /// on coming to a place, into the autosave file beside the slots, never over a slot's own save. Off unless chosen,
    /// as in Platinum; a game that stopped on a crash then offers the autosave when it is continued.
    /// </summary>
    public bool Autosave { get; set; }

    /// <summary>
    /// Whether a battle lost asks TRY AGAIN or GIVE UP before the player wakes in a Pokémon Center (plan 12 · Q25): TRY
    /// AGAIN puts the team, the bag and the money back as the battle began and fights it again. Off unless chosen.
    /// </summary>
    public bool RetryBattles { get; set; }

    /// <summary>
    /// Whether the team's first Pokémon that can stand walks behind the player in the field (plan 10 · F3, as in
    /// HeartGold and SoulSilver). Off unless chosen: Platinum's field has nobody behind the player.
    /// </summary>
    public bool Follower { get; set; }

    /// <summary>
    /// Whether wild Pokémon are seen in the grass and on the water and met by touching them, in place of the grass's
    /// hidden rolls (plan 10 · F5). Off (Platinum's hidden encounters) unless chosen.
    /// </summary>
    public bool WildInSight { get; set; }

    /// <summary>
    /// How the player moves where a region lets them move in more ways than four (plan 30 · FM1, decision 6): as the
    /// region says (unless chosen), or on the grid's four ways everywhere. Nothing before Kalos moves otherwise, so the
    /// row changes nothing there.
    /// </summary>
    public MovementChoice Movement { get; set; } = MovementChoice.AsTheRegion;

    /// <summary>
    /// How battles are fought where a region fights them in real time (plan 49 · LB5, decision 10): as the region says
    /// (unless chosen), or in turns everywhere, for whoever would rather not be hurried. The row changes nothing in any
    /// region but the Lumiose era.
    /// </summary>
    public BattlesChoice Battles { get; set; } = BattlesChoice.AsTheRegion;

    /// <summary>
    /// Whose lines are spoken (plan 26 · V2): nobody's, the named cast's alone (Story only), or everyone's. Everyone's
    /// unless chosen (the user's answer of 2026-11-10, once the voices were approved); with no pack beside the game the
    /// text shows as it always did and the log says so once. Off gives back the game without voices exactly: nothing is
    /// looked up, loaded or played.
    /// </summary>
    public VoiceMode Voices { get; set; } = VoiceMode.All;

    /// <summary>The most VOICE VOLUME goes to: 200, twice the bus's level (the voices alone may be turned up past the others).</summary>
    public const int MaxVoiceVolume = 200;

    /// <summary>How loud the voices speak, 0 to 200 (plan 26 · V2): the voice bus's own volume, apart from the music's. 100 plays a take over the dipped music; 200 is 6 dB more.</summary>
    public int VoiceVolume { get; set; } = 100;

    /// <summary>Whether A at a finished line waits for its voice to end (plan 26 · V2); off, A goes on and cuts it.</summary>
    public bool LetVoicesFinish { get; set; }

    /// <summary>
    /// Whether a language with no voice pack of its own speaks the English pack's takes under its translated text (plan 26:
    /// "a language without a pack is silent, or optionally speaks English"); off unless chosen. A take is found by the
    /// line's key and the hash of its English, which are the same in every language.
    /// </summary>
    public bool EnglishVoices { get; set; }

    /// <summary>
    /// Every option back at its default (plan 12 · Q3: the options' last row, behind a question): the settings as
    /// <c>new GameSettings()</c> has them. Not the scenes this machine has seen (<see cref="ScenesSeen"/>), which are
    /// no option but a record of what was played, nor what the first run measured (plan 16 · T23), and not what a switch of the command line set for this run alone,
    /// which the run then forgets: the player has now chosen.
    /// </summary>
    public void ResetToDefaults()
    {
        var fresh = new GameSettings();
        foreach (var property in typeof(GameSettings).GetProperties())
            if (property.GetSetMethod() is { IsPublic: true } && property.Name is not (nameof(ScenesSeen) or nameof(BattleRoom) or nameof(MeasuredQuality) or nameof(MeasuredMilliseconds) or nameof(OnlineServer)))
                property.SetValue(this, property.GetValue(fresh));
        forThisRun.Clear();
    }

    /// <summary>What a row that followed the rules gives under the modern ones, the only rules a game is played by.</summary>
    private static RulesDefault Modern(RulesDefault value) => value == RulesDefault.Rules ? RulesDefault.On : value;

    /// <summary>A fixed time of day, or null to follow the clock.</summary>
    public TimeOfDay? TimeOfDay { get; set; }

    /// <summary>
    /// Whether the game waits while its window isn't the one in front (plan 16 · T3): off unless chosen, so the game
    /// runs on behind another window as it always did. On, nothing moves and the sound drops until the player is back
    /// (<see cref="GameEngine.HeldForFocus"/>).
    /// </summary>
    public bool FocusPause { get; set; }

    /// <summary>
    /// The most frames drawn a second (plan 16 · T3), one of <see cref="FrameCaps"/>: 60 unless chosen, which is what
    /// the game always asked of raylib; nought is no limit. A cap and nothing more: V-Sync is its own row.
    /// </summary>
    public int FrameCap { get; set; } = 60;

    /// <summary>The frame limits the options offer, in their order: nought is none.</summary>
    public static readonly int[] FrameCaps = { 30, 60, 120, 0 };

    /// <summary>
    /// Which scenes of the story may be skipped by holding the menu button (plan 12 · Q20): off unless chosen, so
    /// nothing is drawn and nothing can be skipped, as in Platinum.
    /// </summary>
    public SkipScenes SkipScenes { get; set; } = SkipScenes.Off;

    /// <summary>
    /// The game in the console's second slot (plan 08 · P23): with the National Pokédex, its two species take slots 8 and 9 of
    /// every grass that has them, as in Platinum's dual slot. None unless chosen, so every table is Platinum's as imported.
    /// </summary>
    public SlotTwoGame SlotTwo { get; set; } = SlotTwoGame.None;

    /// <summary>
    /// A season fixed for the regions that have seasons (plan 22 · U3: Unova alone), or null to follow the calendar
    /// as Black 2 does, a month each (<see cref="GameClock.SeasonOf"/>).
    /// </summary>
    public Season? Season { get; set; }

    /// <summary>Developer mode every run, as <c>--dev</c> is for one (plan 16 · T6, <see cref="DevMode"/>): no row of the options, written by hand.</summary>
    public bool Developer { get; set; }

    /// <summary>
    /// The scenes this machine has seen played to their end, in any game (plan 12 · Q20), each by its key
    /// (<see cref="Story.SceneSkip.Key"/>), in the order of their keys: what a second game may skip under
    /// <see cref="SkipScenes.Seen"/>. Kept whatever the row says, so that choosing it later knows what was seen.
    /// </summary>
    public List<string> ScenesSeen { get; set; } = new();

    /// <summary>
    /// The packs (plan 16 · T14), in the order they load and each on or off: a pack found and not named here loads
    /// after these, by name. Empty unless chosen; plan 16 · T15's screen changes it.
    /// </summary>
    public List<Data.PackChoice> Packs { get; set; } = new();

    /// <summary>
    /// Whether the scene is drawn smaller when a frame runs long (plan 16 · T23, <see cref="Graphics.ResolutionScale"/>):
    /// off unless chosen, and switched on by the first run's measuring only when even Low misses the budget (plan 16's
    /// decision 12). Never in force where the card can't be waited for (<c>Gl.Available</c>), nor in the harness.
    /// </summary>
    public bool DynamicResolution { get; set; }

    /// <summary>The help with a press that must come in time, today the rod's bite (plan 12 · Q24): off unless chosen.</summary>
    public TimingAssist TimingAssist { get; set; }

    /// <summary>How hard the pad trembles at a hit, a catch, a bite (plan 12 · Q24, <see cref="Haptics"/>): off unless chosen.</summary>
    public Rumble Rumble { get; set; }

    /// <summary>Every flash over the picture held to a quarter (plan 12 · Q9, <see cref="Accessibility.ReduceFlashes"/>): off unless chosen.</summary>
    public bool ReduceFlashes { get; set; }

    /// <summary>
    /// The shakes, a critical hit's punch-in, the interface's slides, depth of field, the sway and the ripples stilled
    /// (plan 12 · Q9, <see cref="Accessibility.ReduceMotion"/> and <c>BattleCamera.Motion</c>): off unless chosen.
    /// </summary>
    public bool ReduceMotion { get; set; }

    /// <summary>A medal won told by a notice and its fanfare over the field (plan 13 · V9, <see cref="Models.Medals"/>): off unless chosen; the medals are kept either way.</summary>
    public bool MedalNotices { get; set; }

    /// <summary>
    /// The run timer's corner over the field and the battle, and the splits it counts (plan 13 · V10, <see cref="Models.RunTimer"/>):
    /// off unless chosen. The timer runs and takes its splits in every game either way; with a category chosen the
    /// corner shows and <c>splits.json</c> is written beside the save at each split.
    /// </summary>
    public Models.TimerCategory RunTimer { get; set; }

    /// <summary>
    /// The streamer kit's files (plan 13 · V24, <see cref="LiveFeed"/>): off unless chosen; a file of what the run is doing
    /// beside the save for an OBS browser source, and with the third value a LiveSplit splits file as well. Nothing is
    /// sent anywhere: both are files.
    /// </summary>
    public StreamFeedMode StreamFeed { get; set; }

    /// <summary>
    /// The online server the Global Link counter connects to (plan 07 · O7): <c>wss://name.example/link</c>, or
    /// <c>ws://127.0.0.1:5080/link</c> for a server on this machine (<c>--local</c>). None unless written into
    /// <c>settings.json</c>; with none the counter's attendant says the link is down (<see cref="Online.OnlineIdentity.ServerOf"/>).
    /// No row of the options: an address is typed into the file, as the server's guide says.
    /// </summary>
    public string? OnlineServer { get; set; }

    /// <summary>
    /// Stream-safe (plan 13 · V24, <see cref="StreamSafe"/>): the trainer ID shown as dashes and the user's folder left out
    /// of the paths the log writes; off unless chosen.
    /// </summary>
    public bool StreamSafe { get; set; }

    /// <summary>
    /// A friend in the partner's place (plan 13 · V20, decision 10): off unless chosen. On, a battle beside a partner is
    /// first asked about, and a yes lets a friend choose for the partner through the battle's menus (a second pad, where
    /// one is plugged in, answering their turns).
    /// </summary>
    public bool Coop { get; set; }

    /// <summary>
    /// How battles are filmed (plan 45 · BC1, decision 1): each region in its own manner unless chosen, Galar's
    /// everywhere, or the camera as it was (Classic). REDUCE MOTION films every manner as Classic.
    /// </summary>
    public BattleCameraChoice BattleCamera { get; set; } = BattleCameraChoice.Region;

    /// <summary>
    /// TEAM CARE (plan 35 · BN2, decision 1): whether the start menu offers CAMP and its close-up whatever the FOLLOWER row
    /// says. <see cref="RulesDefault.Rules"/> unless chosen, kept as it is, so a game played by Platinum's rules keeps its menu.
    /// </summary>
    public RulesDefault Care { get; set; } = RulesDefault.Rules;

    /// <summary>
    /// The battle room's records (plan 13 · V13, V26): the furthest a gauntlet came, the longest streak and the puzzles
    /// solved. Per machine, never per save; no row of the options, and kept when the options are reset.
    /// </summary>
    public Models.BattleRoomRecords BattleRoom { get; set; } = new();

    /// <summary>Every sound effect and cry named on screen as it plays (plan 12 · Q9, <see cref="Accessibility.Captions"/>): off unless chosen.</summary>
    public bool Captions { get; set; }

    /// <summary>A dangerous answer (deleting a save, resetting the options, releasing a Pokémon) taken only after a 0.4 s hold (plan 12 · Q9, <see cref="UI.Kit.ConfirmHold"/>): off unless chosen.</summary>
    public bool HoldToConfirm { get; set; }

    /// <summary>
    /// The boxes' tools (plan 12 · Q26): SEARCH and SORT on a box's menu and SELECT on a Pokémon's, several picked up and
    /// put down together. <see cref="RulesDefault.Rules"/> unless chosen, kept as it is, so a game played by Platinum's
    /// rules keeps plan 06 · R12's PC exactly as it was.
    /// </summary>
    public RulesDefault BoxTools { get; set; } = RulesDefault.Rules;

    /// <summary>
    /// AUTO among a battle's commands (plan 12 · Q12, <see cref="Battle.BattleEngine.AutoOffered"/>): it plays the battle for
    /// the player, turn after turn, until something wants them. Off unless chosen, so the commands stand as they always did.
    /// </summary>
    public bool AutoBattle { get; set; }

    /// <summary>
    /// What is left here (plan 12 · Q22, <see cref="Models.AreaChecklist"/>): the items, trainers and species still to be had
    /// in the area underfoot, counted on the location sign and the start menu. Off unless chosen.
    /// </summary>
    public bool AreaChecklist { get; set; }

    /// <summary>
    /// The colours remapped for a player who tells fewer apart (plan 12 · Q8, <see cref="Seeing"/>), with every type pill
    /// signed and the HP bar hatched under half: Normal unless chosen.
    /// </summary>
    public ColourVision ColourVision { get; set; }

    /// <summary>The lines of the text box and the battle's message box written large (plan 12 · Q8): Normal unless chosen.</summary>
    public TextSize TextSize { get; set; }

    /// <summary>The text box and the battle's message box drawn opaque, white on black (plan 12 · Q8): off unless chosen.</summary>
    public bool HighContrast { get; set; }

    /// <summary>The preset the first run's measuring chose on this machine (plan 16 · T23), or null where nothing was measured.</summary>
    public GraphicsQuality? MeasuredQuality { get; set; }

    /// <summary>The median frame, in milliseconds, of the preset the measuring chose: what the Quality row's help tells.</summary>
    public double? MeasuredMilliseconds { get; set; }

    /// <summary>
    /// Notes a scene as seen on this machine; true when it hadn't been, which is when the options are worth writing
    /// to their file again (once for each scene, never a frame's work).
    /// </summary>
    public bool SeeScene(string key)
    {
        if (key.Length == 0) return false;
        int at = ScenesSeen.BinarySearch(key, StringComparer.Ordinal);
        if (at >= 0) return false;
        // (A file edited by hand may hold them in any order: then the search finds nothing it should, and a plain look does)
        if (ScenesSeen.Contains(key)) return false;
        ScenesSeen.Insert(~at, key);
        return true;
    }

    /// <summary>True when there was no settings file to load, so the window still has to be sized for the monitor.</summary>
    [JsonIgnore]
    public bool FirstRun { get; internal set; }

    /// <summary>
    /// The largest listed window size a monitor can show with its title bar and the taskbar. A screen of exactly
    /// 1280×800 (the Steam Deck's, plan 16 · T2) has no taskbar to leave room for and takes the whole of it.
    /// </summary>
    public static (int Width, int Height) LargestWindowFor(int monitorWidth, int monitorHeight)
    {
        if ((monitorWidth, monitorHeight) == (1280, 800)) return (1280, 800);
        var best = WindowSizes[0];
        foreach (var size in WindowSizes)
        {
            // Only 16:9 sizes stand for a desktop's monitor: the Deck's is taken above, by its own size
            if (size.Width * 9 != size.Height * 16) continue;
            if (size.Width <= monitorWidth && size.Height <= monitorHeight - 80) best = size;
        }
        return best;
    }

    private static readonly JsonSerializerOptions Json = new()
    {
        WriteIndented = true,
        Converters = { new JsonStringEnumConverter() }
    };

    /// <summary>
    /// The file these options were read from, which is where <see cref="Save()"/> writes them back; null for options
    /// nobody read from a file, which are saved beside the saves (<see cref="SavePaths.SettingsFile"/>).
    /// </summary>
    [JsonIgnore]
    public string? ReadFrom { get; private set; }

    /// <summary>The options of the running game: beside its saves (plan 12 · Q2), wherever <see cref="SavePaths.Current"/> says those are.</summary>
    public static GameSettings Load() => Load(SavePaths.Current.SettingsFile);

    public static GameSettings Load(string path)
    {
        try
        {
            if (File.Exists(path))
            {
                var read = (JsonSerializer.Deserialize<GameSettings>(File.ReadAllText(path), Json) ?? new GameSettings()).Mended();
                read.ReadFrom = path;
                return read;
            }
        }
        catch (Exception e) when (e is IOException or JsonException or UnauthorizedAccessException)
        {
            Log.Warn($"Could not read {path}: {e.Message}; using default settings.");
        }
        return new GameSettings { FirstRun = !File.Exists(path), ReadFrom = path };
    }

    /// <summary>
    /// These options with whatever a file left as <c>null</c> put right: a list or a table written as <c>null</c>
    /// (a file edited by hand) is read as null, where everything that asks it counts on one that is there.
    /// </summary>
    private GameSettings Mended()
    {
        Bindings ??= new();
        ScenesSeen ??= new();
        Packs ??= new();
        ScenesSeen.RemoveAll(key => key == null);
        Packs.RemoveAll(pack => pack == null);
        return this;
    }

    /// <summary>The file the options are written to before they take the options' place: <c>settings.json.tmp</c>.</summary>
    public static string TempOf(string path) => path + ".tmp";

    // What a switch of the command line set for this run alone, by the setting's name: the value it had before, which
    // is what the file keeps, and the value the run was given
    private readonly Dictionary<string, (object? Before, object? ThisRun)> forThisRun = new();

    /// <summary>
    /// Sets one of the settings for this run alone (plan 16 · T3: <c>--windowed</c>, <c>--fullscreen</c>,
    /// <c>--safe-mode</c>). The game runs with the value given; <see cref="Save"/> goes on writing the value the
    /// setting had before, so the next ordinary start finds the options as the player left them. Once the player
    /// changes that setting themselves it is theirs again, and saved as they set it.
    /// </summary>
    public void SetForThisRun(string setting, object value)
    {
        var property = typeof(GameSettings).GetProperty(setting) ?? throw new ArgumentException($"There is no setting '{setting}'.", nameof(setting));
        // Set twice in one run (safe mode and --windowed): what the file keeps is still the first "before"
        object? before = forThisRun.TryGetValue(setting, out var held) ? held.Before : property.GetValue(this);
        forThisRun[setting] = (before, value);
        property.SetValue(this, value);
    }

    /// <summary>The options as <c>settings.json</c> holds them: as they are, but for what a switch set for this run alone.</summary>
    public string ToFile()
    {
        var putBack = new List<(System.Reflection.PropertyInfo Property, object? ThisRun)>();
        foreach (var (setting, (before, thisRun)) in forThisRun.ToList())
        {
            var property = typeof(GameSettings).GetProperty(setting)!;
            if (!Equals(property.GetValue(this), thisRun))
            {
                // The player has changed it since: it is their choice now, for good
                forThisRun.Remove(setting);
                continue;
            }
            property.SetValue(this, before);
            putBack.Add((property, thisRun));
        }
        try
        {
            return JsonSerializer.Serialize(this, Json);
        }
        finally
        {
            foreach (var (property, thisRun) in putBack) property.SetValue(this, thisRun);
        }
    }

    /// <summary>Writes the options where they were read from; options nobody read from a file go beside the saves.</summary>
    public void Save() => Save(ReadFrom ?? SavePaths.Current.SettingsFile);

    /// <summary>
    /// Writes the options as a save is written (<see cref="SaveManager.SaveGame"/>): to a temporary file beside them,
    /// flushed to the disk, and then moved over the options, so that a crash or the power going at any moment leaves
    /// the options as they were or as they are now, never the first half of them. They are written every time a
    /// scene is first seen, and a file cut short reads as no options at all: every choice, binding and scene seen gone.
    /// </summary>
    public void Save(string path)
    {
        try
        {
            if (Path.GetDirectoryName(Path.GetFullPath(path)) is { Length: > 0 } folder) Directory.CreateDirectory(folder);
            string temp = TempOf(path);
            byte[] utf8 = new System.Text.UTF8Encoding(encoderShouldEmitUTF8Identifier: false).GetBytes(ToFile());
            using (var stream = new FileStream(temp, FileMode.Create, FileAccess.Write, FileShare.None))
            {
                stream.Write(utf8);
                stream.Flush(flushToDisk: true);
            }
            File.Move(temp, path, overwrite: true);
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException)
        {
            Log.Warn($"Could not write {path}: {e.Message}");
        }
    }

    /// <summary>The options as they are in force now: what the log and a crash report say of them.</summary>
    public string Describe()
    {
        if (ScenesSeen.Count == 0) return JsonSerializer.Serialize(this, Json);
        // (Of the scenes this machine has seen, their number is all a log or a report needs: plan 12 · Q20)
        var told = JsonSerializer.SerializeToNode(this, Json)!.AsObject();
        told[nameof(ScenesSeen)] = ScenesSeen.Count;
        return told.ToJsonString(Json);
    }

    /// <summary>The options as they are in force now, whole, as a recording keeps them (plan 16 · T19).</summary>
    public string InForce() => JsonSerializer.Serialize(this, Json);

    /// <summary>Options read back from <see cref="InForce"/>, read from no file (so they are saved beside the saves).</summary>
    public static GameSettings FromJson(string json) => (JsonSerializer.Deserialize<GameSettings>(json, Json) ?? new GameSettings()).Mended();
}
