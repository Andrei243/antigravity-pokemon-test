using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// A battle met in an open map drawn on the land it was met on (plan 50 · IP2; rulings, "Battles on the land"): the
/// picture's alone. The battle is made as ever, on the ground its rules ask of the player's own feet, and the player's
/// body stays where it met the foe; what is new is that <see cref="Draw"/> shows it in the open renderer, the player and
/// the foe's trainer standing by their Pokémon there, instead of on a stage. <b>Nothing here is asked by
/// <see cref="Update"/> of the game, saved, hashed or recorded</b>, and only a tool turns it on (<see cref="BattlesOnTheLand"/>).
/// </summary>
public partial class GameEngine
{
    /// <summary>Whether battles met in the open maps are drawn on the land: a tool's switch until plan 50 · IP13 makes it an option.</summary>
    internal bool BattlesOnTheLand { get; set; }

    /// <summary>Where a battle's two met in an open map, and what the land made of it once it was asked.</summary>
    private sealed class LandMeeting
    {
        public required OpenMap Map { get; init; }
        public required OpenPos Player { get; init; }
        public required OpenPos Foe { get; init; }
        public required bool Afloat { get; init; }

        /// <summary>The trainer battled as they stand on the map, or null for a wild Pokémon.</summary>
        public OpenPerson? Trainer { get; init; }

        /// <summary>The battle it is of: no other is ever drawn on its ground.</summary>
        public BattleEngine? Battle { get; set; }

        /// <summary>The finder's answer, asked for once; and the ground made of it, or null where the battle has its stage.</summary>
        public BattleSearch? Search { get; set; }
        public BattleLand? Ground { get; set; }
    }

    private LandMeeting? landMeeting;

    // Whether the battle on screen was last drawn on the land: what photo mode asks, which is no part of the picture
    private bool battleShownOnLand;

    // Where the wild Pokémon the player has just touched stood, until its battle is begun
    private OpenPos? openWildStood;

    private readonly List<OpenPerson> landStanding = new();
    private readonly List<Vector3> landWalkers = new();
    private readonly OpenUnderRock landUnderRock = new();

    /// <summary>
    /// The meeting of a battle about to begin, for its picture: where the player and the foe stand now, or null where no
    /// open map knows where the foe stood (a Pokémon a script brings, one on a rod), and the battle has its stage.
    /// </summary>
    private LandMeeting? MeetingOnTheLand(OpenPos? foe, OpenPerson? trainer = null) =>
        flow.Open is { } open && foe is { } at && !flow.Hooked
            ? new LandMeeting { Map = open.Map, Player = open.Player.Pos, Foe = at, Afloat = open.Player.Body.Stance == OpenStance.Swimming, Trainer = trainer }
            : null;

    /// <summary>Who of the open map a trainer about to be battled is, or null.</summary>
    private OpenPerson? OpenPersonOf(NPC npc) =>
        flow.Open == null ? null : openNpcs.FirstOrDefault(p => ReferenceEquals(p.Value, npc)).Key;

    /// <summary>A meeting given the battle made of it (behind the dark), or taken away from a battle that has none.</summary>
    private void SetTheBattleOnTheLand(LandMeeting? meeting)
    {
        if (meeting != null) meeting.Battle = flow.Battle;
        landMeeting = meeting;
    }

    /// <summary>A battle fought again stands where the first did.</summary>
    private void SetTheBattleOnTheLandAgain(BattleEngine lost)
    {
        if (landMeeting is { } m && ReferenceEquals(m.Battle, lost)) m.Battle = flow.Battle;
    }

    /// <summary>
    /// Whether a battle can be drawn on the land (plan 50 · IP2): one Pokémon a side, in turns, nobody beside the player,
    /// nothing with a ground of its own. The rest wait for IP11 and IP12 on their stages.
    /// </summary>
    internal static bool CanStandOnTheLand(BattleEngine battle) =>
        battle.Format == BattleFormat.Single && !battle.OnTheClock && battle.Kind == BattleKind.Normal && battle.Anim.PartnerTrainer == null && !battle.Anim.Royal;

    /// <summary>
    /// The meeting of the battle on screen where it is drawn on the land, or null for its stage. The finder is asked once,
    /// the first time the battle is drawn, and the answer kept: it is a function of the map and of where the two met.
    /// </summary>
    private LandMeeting? BattleOnTheLand()
    {
        if (!BattlesOnTheLand || IsHeadless || flow.Open is not { } open || flow.Battle is not { } battle) return null;
        if (landMeeting is not { } m || !ReferenceEquals(m.Battle, battle) || !ReferenceEquals(m.Map, open.Map)) return null;
        if (m.Search != null) return m.Ground != null ? m : null;
        m.Search = new BattleSearch();
        // (a stage of its own: the sky's, a star base's)
        if (!CanStandOnTheLand(battle) || battleRenderer.Arena.Kind is BattleArena.Sky or BattleArena.StarBase) return null;
        var sun = Graphics.OpenWorld.OpenLook.Open(world.HeldHour ?? GameClock.Hour).Light.SunDirection;
        var standing = open.Map.PeopleNear(m.Player, 26 * OpenPos.PerMetre, landStanding).Where(p => p.Present && p != m.Trainer && p.Look != NPC.ItemBallType).Select(p => p.Pos).ToList();
        m.Search = BattleGround.Find(open.Map, new BattleAsk(m.Player, m.Foe, battle.PlayerPokemon.Height * battle.PlayerPokemon.Scale, battle.EnemyPokemon.Height * battle.EnemyPokemon.Scale)
        {
            Afloat = m.Afloat, FoeHasTrainer = m.Trainer != null, Standing = standing, Sun = sun.Y > 0f ? new OpenVec(sun.X, sun.Y, sun.Z) : null
        });
        if (m.Search.Place is { } place) m.Ground = new BattleLand(place, open.Map.Ground, OpenWeatherHere(open), m.Trainer is { } person ? OpenLookOf(open.Map, person) : null);
        return m.Ground != null ? m : null;
    }

    /// <summary>The battle on the land drawn into the scene target: the open field's own renderer, with the battle as its guest for the frame.</summary>
    private void RenderTheBattleOnTheLand(LandMeeting meeting)
    {
        var open = flow.Open!;
        var on = meeting.Ground!;
        var place = on.Place;
        // The player stands by their Pokémon, in the picture alone
        var feet = V(place.Trainer);
        feet.Y = on.Frame.Height(feet.X, feet.Z);
        if (place.Afloat) feet.Y -= (float)OpenBody.SwimDepth;
        float yaw = MathF.Atan2(on.Frame.Foe.X - feet.X, on.Frame.Foe.Z - feet.Z), time = (float)(FrameClock.Now % 3600.0);
        var pose = new CharacterPose { Time = time, Blink = time % 3.7f < 0.12f, Ready = true };
        var body = open.Player.Body;
        // (their mount or their bike with them, stood still: no time passes for the ride)
        bool settled = openViewSettled;
        openViewSettled = false;
        var (mount, riderRoot) = body.Mounted ? OpenMountNow(open, feet, yaw, ref pose) : (null, null);
        OpenBikeDraw? bike = null;
        if (body.Cycling && mount == null) (bike, riderRoot) = OpenBikeNow(open, feet, yaw, ref pose, riderRoot);
        openViewSettled = settled;
        var root = riderRoot ?? Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(feet);
        CharacterModels.Get(OpenPlayerLook, renderContext.Shaders);

        var picture = battleRenderer.PrepareOnTheLand(flow.Battle!, on, new LandPlayer(OpenPlayerLook, root, pose));
        var eye = new OpenVec(picture.Eye.X, picture.Eye.Y, picture.Eye.Z);
        landUnderRock.Settle(open.Map.Ground, eye);
        landWalkers.Clear();
        landWalkers.Add(feet);
        landWalkers.Add(on.Frame.Own);
        landWalkers.Add(on.Frame.Foe);
        var scene = new OpenScene(open.Map, feet, yaw, picture.Pose, OpenPlayerLook, picture.Eye, picture.Target,
            world.HeldHour ?? GameClock.Hour, picture.Weather, (float)landUnderRock.Share, FrameClock.Now, place.Afloat && mount == null && bike == null, picture.Lens,
            FiguresRoundTheBattle(open, meeting), landWalkers, mount, riderRoot, OpenBeamsNow(open), openMood.Mood, (float)openMood.Share,
            SeasonOnOpen(open.Map), bike, OpenEffectsNow(), null, OpenThingsNow());
        var renderer = OpenRendererNow;
        renderer.Layers = world.Layers;
        renderer.LayerField = open;
        renderer.Guest = battleRenderer.GuestOnTheLand;
        try
        {
            renderer.Render(scene);
        }
        finally
        {
            renderer.Guest = null;
        }
    }

    /// <summary>
    /// Who else is in the picture of a battle on the land: the map's own figures but the trainer battled, who stands by
    /// their Pokémon, whoever of the team followed the player, and whoever would stand in the middle of it (a passer-by, a
    /// wild Pokémon: IP12 has them draw back).
    /// </summary>
    private IReadOnlyList<OpenFigure> FiguresRoundTheBattle(OpenField open, LandMeeting meeting)
    {
        var place = meeting.Ground!.Place;
        string? trainer = meeting.Trainer is { } p ? "person:" + p.Key : null;
        GatherOpenFigures(open);
        openFigures.RemoveAll(f =>
        {
            if (f.Key == trainer || f.Key == "follower" && f.Kind == OpenFigureKind.Pokemon) return true;
            if (f.Key.StartsWith("person:", StringComparison.Ordinal)) return false;
            // Within the ground the battle keeps clear, or before its camera
            double along = (f.Feet.X - place.Middle.X) * place.Way.X + (f.Feet.Z - place.Middle.Z) * place.Way.Z;
            double across = (f.Feet.X - place.Middle.X) * -place.Way.Z + (f.Feet.Z - place.Middle.Z) * place.Way.X;
            return Math.Abs(across) < place.HalfWidth + 1.6 && along > -place.Length / 2 - 8 && along < place.Length / 2 + 3;
        });
        return openFigures;
    }

    /// <summary>The picture of the battle on the land composited, its flash over it; the boxes come after, as over a stage.</summary>
    private void DrawTheBattleOnTheLand()
    {
        Canvas2D.Draw((w, h) => openRenderer!.DrawToScreen(w, h));
        battleRenderer.DrawLandFlash();
    }

    internal sealed partial class Driver
    {
        /// <summary>Battles met in the open maps drawn on the land (plan 50 · IP2): off in every game, a tool's to turn on.</summary>
        public bool BattlesOnTheLand
        {
            get => game.BattlesOnTheLand;
            set => game.BattlesOnTheLand = value;
        }

        /// <summary>The ground the battle on screen is drawn on, or null on its stage; and what the finder said of it, or null where it wasn't asked.</summary>
        public BattleLand? BattleLand => game.BattleOnTheLand()?.Ground;
        public BattleSearch? BattleLandSearch => game.landMeeting is { } m && ReferenceEquals(m.Battle, game.flow.Battle) ? m.Search : null;

        /// <summary>A wild Pokémon met as one that stood at a place of the open map (plan 50 · IP2's shots), by the game's own way from there on.</summary>
        public void MeetWildAt(Pokemon wild, OpenPos at)
        {
            game.openWildStood = at;
            game.MeetWildPokemon(wild);
        }
    }
}
