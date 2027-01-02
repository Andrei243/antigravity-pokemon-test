using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;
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

        /// <summary>
        /// The Pokémon of the map that is fought itself (a legendary a script wakes), the second of two trainers and whoever battles beside
        /// the player, where they stand on the map: none of them is drawn twice (plan 50 · IP12).
        /// </summary>
        public OpenPerson? Fought { get; init; }
        public OpenPerson? Second { get; init; }
        public OpenPos? Partner { get; init; }
        public string? PartnerLook { get; init; }
        public bool HasSecond { get; init; }

        /// <summary>Everybody who stands there as it begins, by the battle's places, and whether the first of the foes may call others.</summary>
        public IReadOnlyList<Pokemon> Own { get; init; } = Array.Empty<Pokemon>();
        public IReadOnlyList<Pokemon> Foes { get; init; } = Array.Empty<Pokemon>();
        public bool FoeCalls { get; init; }
        public bool Many => Own.Count > 1 || Foes.Count > 1;

        /// <summary>How many times its kind's size the foe is: one of the map's that stands there larger (a Titan).</summary>
        public double FoeSize => Fought is { Size: > 1.01 } large ? large.Size : 1;

        /// <summary>The battle it is of: no other is ever drawn on its ground.</summary>
        public BattleEngine? Battle { get; set; }

        /// <summary>The first two who meet: the land is asked for everybody before there is a battle, and the way in needs no curtain (plan 50 · IP3).</summary>
        public Pokemon? OwnShown => Own.Count > 0 ? Own[0] : null;
        public Pokemon? FoeShown => Foes.Count > 0 ? Foes[0] : null;

        /// <summary>Where the camera and the player's drawn feet were as the way in began, and whether the player was riding.</summary>
        public BattleShot? From { get; set; }
        public Vector3 Feet { get; set; }
        public bool Rode { get; set; }

        /// <summary>The mount the player got off, which waits at the edge of the battle's ground until it is over; null for none.</summary>
        public string? Mount { get; set; }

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
    /// The meeting of a battle about to begin, for its picture: where the player and the foe stand now and who stands on each side
    /// (plan 50 · IP12: several of them), or null where the battle has its stage (one on a rod, a turntable, a Battle Royal). A wild Pokémon walked
    /// into stands where it was touched, one a script wakes where it stands on the map, and one a script brings out of nowhere a few steps before the player.
    /// </summary>
    private LandMeeting? MeetingOnTheLand(BattleFormat asked, List<Pokemon> foes, Party own, Trainer? partner, OpenPerson? trainer = null, OpenPerson? second = null, int trainers = 0, RaidTerms? raid = null)
    {
        // (kept from here on, for the way in: the battle it is of is told of it behind the way's middle)
        landMeeting = null;
        if (!BattlesOnTheLand || flow.Open is not { } open || flow.Hooked) return null;
        // The format it will be fought in, as the rules will say it (the first question they answer, asked here of the same counts)
        static List<Pokemon> Able(Party? of) => of?.Members.Where(p => !p.IsFainted && !p.IsEgg).ToList() ?? new();
        var mine = Able(own);
        var format = BattleFormats.FallBack(asked, mine.Count, Able(partner?.Party).Count, partner != null, trainers, trainers > 1 ? trainers : foes.Count, trainers > 0 ? 0 : foes.Count, BattleKind.Normal, Data.Ruleset.Current, out bool stays);
        if (format is BattleFormat.Rotation or BattleFormat.Royal || mine.Count == 0 || foes.Count == 0) return null;
        // (its places filled: a partner's first beside the player's, a raid's three raiders', the place whoever answers a call will have)
        var beside = stays ? Able(partner!.Party).Take(1) : raid != null && format == BattleFormat.Raid ? raid.Allies.SelectMany(a => Able(a.Party).Take(1)) : mine.Skip(1);
        var owns = mine.Take(1).Concat(beside).Take(format.PlacesOf(BattleSide.Player)).ToList();
        var theirs = format == BattleFormat.Sos ? new List<Pokemon> { foes[0], foes[0] } : foes.Take(format.PlacesOf(BattleSide.Enemy)).ToList();

        // (a Pokémon a script has fought may stand on the map already: of its species, and near)
        var subject = trainer != null || openWildStood != null ? null : open.Map.PeopleNear(open.Player.Pos, 22 * OpenPos.PerMetre, landStanding)
            .Where(p => p.Present && p.Species is { } its && (its == foes[0].ModelName || its == foes[0].Species.Name || Models.PokemonLook.Base(its) == foes[0].ModelName))
            .OrderBy(p => Vector3.DistanceSquared(V(OpenVec.Of(p.Pos)), V(OpenVec.Of(open.Player.Pos)))).FirstOrDefault();
        var along = flow.Along is { TrainerId: { } id } && stays && id == partner!.Id ? open.Follower?.Pos : null;
        return landMeeting = new LandMeeting
        {
            Map = open.Map, Player = open.Player.Pos, Foe = trainer?.Pos ?? openWildStood ?? subject?.Pos ?? StepsAhead(open), Afloat = open.Player.Body.Stance == OpenStance.Swimming, Trainer = trainer,
            Fought = subject, Second = second, HasSecond = trainers > 1, Own = owns, Foes = theirs, FoeCalls = format == BattleFormat.Sos,
            // (one who stands nowhere on the map comes from behind the player)
            Partner = !stays ? null : along ?? PersonOfTrainer(open, partner!)?.Pos ?? StepsAhead(open, back: true), PartnerLook = stays ? InTheKitHere(Data.CharacterStyles.Default.InBattle(partner!)) : null
        };
    }

    /// <summary>Four steps before the player, on the ground they can walk to: where a Pokémon comes out of nowhere.</summary>
    private static OpenPos StepsAhead(OpenField open, bool back = false)
    {
        var at = open.Player.Pos;
        double yaw = OpenYaw.Radians(open.Player.Yaw) + (back ? 2.4 : 0);
        for (double far = 4; far > 0.9; far -= 0.75)
        {
            double x = at.MetresX + Math.Sin(yaw) * far, z = at.MetresZ + Math.Cos(yaw) * far;
            if (open.Map.Ground.Footing(x, z, at.MetresY + 1.5, at.MetresY - 1.5) is { } on) return OpenPos.FromMetres(x, on.Y, z);
        }
        return OpenPos.FromMetres(at.MetresX + Math.Sin(yaw), at.MetresY, at.MetresZ + Math.Cos(yaw));
    }

    /// <summary>Whoever of the map carries a trainer, or null.</summary>
    private OpenPerson? PersonOfTrainer(OpenField open, Trainer trainer) =>
        openNpcs.FirstOrDefault(p => p.Value.TrainerData is { } has && (ReferenceEquals(has, trainer) || has.Id == trainer.Id) && p.Key.Present && open.Map.People.Contains(p.Key)).Key;

    /// <summary>Who of the open map a trainer about to be battled is, or null.</summary>
    private OpenPerson? OpenPersonOf(NPC npc) =>
        flow.Open == null ? null : openNpcs.FirstOrDefault(p => ReferenceEquals(p.Value, npc)).Key;

    /// <summary>A meeting given the battle made of it (behind the dark), or taken away from a battle that has none.</summary>
    private void SetTheBattleOnTheLand(LandMeeting? meeting)
    {
        if (meeting != null) meeting.Battle = flow.Battle;
        landMeeting = meeting;
        LetTheBodiesLead(flow.Battle);
    }

    /// <summary>
    /// A battle drawn on the land has its moves wait for the bodies that play them (plan 50 · IP4). With the switch off, and
    /// in a game with no window, nobody is asked and nothing waits.
    /// </summary>
    private void LetTheBodiesLead(BattleEngine? battle)
    {
        if (!BattlesOnTheLand || IsHeadless || battle == null || !ReferenceEquals(landMeeting?.Battle, battle)) return;
        battle.MoveLead = shows =>
        {
            if (BattleOnTheLand() is not { Ground: { } on } || shows.OfType<MoveShown>().FirstOrDefault() is not { } move) return 0f;
            if (on.Many) return LeadAmongSeveral(battle, on, shows.OfType<MoveShown>().ToList());
            var anim = battle.Anim;
            // (whoever has just come back into sight for this very move is still where it was out of it)
            var user = anim[move.From.Side, move.From.Slot];
            GoneWay? away = (user.Away || user.BackAge is >= 0f and < 0.1f) && user.AwayMove == move.Move ? BodyMotions.WayOf(user.AwayMove) : null;
            static float Tall(Pokemon p) => (float)BattleAsk.InField(p.Height * p.Scale);
            float lead = on.Actor.Begin(move, anim.Time, Tall(anim[BattleSide.Player, 0].Shown ?? battle.PlayerPokemon), on.FoeTall ?? Tall(anim[BattleSide.Enemy, 0].Shown ?? battle.EnemyPokemon), away,
                anim[move.To.Side, move.To.Slot].BehindDoll, battle.BlowsLanding);
            return new MoveLeadTime(lead, battle.BlowsLanding > 1 ? on.Actor.LastBegun?.Between ?? 0f : 0f);
        };
    }

    // Of several: a place nobody stands in has the height it was asked for, so a lead is the same whatever the picture knows
    private static MoveLeadTime LeadAmongSeveral(BattleEngine battle, BattleLand on, List<MoveShown> shown)
    {
        var anim = battle.Anim;
        var user = anim[shown[0].From.Side, shown[0].From.Slot];
        GoneWay? away = (user.Away || user.BackAge is >= 0f and < 0.1f) && user.AwayMove == shown[0].Move ? BodyMotions.WayOf(user.AwayMove) : null;
        float Tall(Place p)
        {
            var asked = p.Side == BattleSide.Player ? on.Place.OwnTalls : on.Place.FoeTalls;
            return anim[p.Side, p.Slot].Shown is { } there ? (float)BattleAsk.InField(there.Height * there.Scale) : (float)asked[Math.Min(p.Slot, asked.Count - 1)];
        }
        float lead = on.Begin(shown, anim.Time, Tall, away, p => anim[p.Side, p.Slot].BehindDoll, battle.BlowsLanding, out var act);
        return new MoveLeadTime(lead, battle.BlowsLanding > 1 ? act?.Between ?? 0f : 0f);
    }

    /// <summary>The crowns of the trees near a place, in the world.</summary>
    private static List<Vector3> CrownsNear(OpenMap map, BattlePlace place)
    {
        var found = new List<Vector3>();
        foreach (var tree in map.Trees)
        {
            double x = tree.X / (double)OpenPos.PerMetre, z = tree.Z / (double)OpenPos.PerMetre;
            if (Math.Abs(x - place.Middle.X) > 14 || Math.Abs(z - place.Middle.Z) > 14) continue;
            double y = tree.Y is { } foot ? foot / (double)OpenPos.PerMetre : place.Height(x, z);
            found.Add(new Vector3((float)x, (float)y + 3.2f * tree.Scale, (float)z));
        }
        return found;
    }

    /// <summary>A battle fought again stands where the first did.</summary>
    private void SetTheBattleOnTheLandAgain(BattleEngine lost)
    {
        if (landMeeting is not { } m || !ReferenceEquals(m.Battle, lost)) return;
        m.Battle = flow.Battle;
        LetTheBodiesLead(flow.Battle);
    }

    /// <summary>
    /// Whether a battle can be drawn on the land (plan 50 · IP2, IP12): in turns, one or several a side; not on a turntable, in a
    /// Battle Royal's ring, in the sky, in the Safari Game or on the clock, which have a ground of their own.
    /// </summary>
    internal static bool CanStandOnTheLand(BattleEngine battle) =>
        battle.Format is BattleFormat.Single or BattleFormat.Double or BattleFormat.Horde or BattleFormat.Sos or BattleFormat.Triple or BattleFormat.Raid
        && !battle.OnTheClock && battle.Kind == BattleKind.Normal && !battle.Anim.Royal;

    /// <summary>
    /// The meeting of the battle on screen where it is drawn on the land, or null for its stage. The finder is asked once,
    /// the first time the battle is drawn, and the answer kept: it is a function of the map and of where the two met.
    /// </summary>
    private LandMeeting? BattleOnTheLand()
    {
        if (!BattlesOnTheLand || IsHeadless || flow.Open is not { } open || flow.Battle is not { } battle) return null;
        if (landMeeting is not { } m || !ReferenceEquals(m.Battle, battle) || !ReferenceEquals(m.Map, open.Map)) return null;
        // (a stage of its own: the sky's, a star base's)
        if (!CanStandOnTheLand(battle) || battleRenderer.Arena.Kind is BattleArena.Sky or BattleArena.StarBase)
        {
            (m.Search, m.Ground) = (m.Search ?? new BattleSearch(), null);
            return null;
        }
        return AskTheLand(open, m, battle.PlayerPokemon, battle.EnemyPokemon) ? m : null;
    }

    /// <summary>Asks the finder for a meeting's place, once: whether there is one.</summary>
    private bool AskTheLand(OpenField open, LandMeeting m, Pokemon own, Pokemon foe)
    {
        if (m.Search != null) return m.Ground != null;
        var sun = Graphics.OpenWorld.OpenLook.Open(OpenPictureHour).Light.SunDirection;
        var standing = open.Map.PeopleNear(m.Player, 26 * OpenPos.PerMetre, landStanding).Where(p => p.Present && p != m.Trainer && p != m.Second && p != m.Fought && p.Look != NPC.ItemBallType
            && (m.Partner is not { } aside || !p.Pos.Equals(aside))).Select(p => p.Pos).ToList();
        static double Metres(Pokemon p) => p.Height * p.Scale;
        m.Search = BattleGround.Find(open.Map, new BattleAsk(m.Player, m.Foe, m.Many ? m.Own.Max(Metres) : own.Height * own.Scale, m.Many ? m.Foes.Max(Metres) : foe.Height * foe.Scale * m.FoeSize)
        {
            OwnRow = m.Own.Count > 1 ? m.Own.Select(Metres).ToArray() : null, FoeRow = m.Foes.Count > 1 ? m.Foes.Select(Metres).ToArray() : null, FoeCalls = m.FoeCalls,
            OwnHasPartner = m.PartnerLook != null, FoeHasSecond = m.HasSecond,
            OwnMayGrow = MayGrow(flow.Bag), FoeMayGrow = m.Trainer is { } grower && NpcOf(open.Map, grower).TrainerData is { } theirs && (theirs.DynamaxBand || theirs.MegaMaxBand),
            Afloat = m.Afloat, FoeHasTrainer = m.Trainer != null, Standing = standing, Sun = sun.Y > 0f ? new OpenVec(sun.X, sun.Y, sun.Z) : null
        });
        if (m.Search.Place is { } place)
            m.Ground = new BattleLand(place, open.Map.Ground, OpenWeatherHere(open), m.Trainer is { } person ? OpenLookOf(open.Map, person) : null, CrownsNear(open.Map, place))
            {
                FoeStood = m.Trainer == null ? V(OpenVec.Of(m.Foe)) : null, TrainerStood = m.Trainer is { } them ? V(OpenVec.Of(them.Pos)) : null,
                FoeTall = m.FoeSize > 1 ? (float)BattleAsk.InField(foe.Height * foe.Scale * m.FoeSize) : null, HasPartner = m.PartnerLook != null, Partner = m.PartnerLook, PartnerStood = m.Partner is { } beside ? V(OpenVec.Of(beside)) : null,
                HasSecond = m.HasSecond, Second = m.Second is { } other ? OpenLookOf(open.Map, other) : null, SecondStood = m.Second is { } stands ? V(OpenVec.Of(stands.Pos)) : null
            };
        return m.Ground != null;
    }

    /// <summary>Whether the player has what lets a Pokémon of theirs Dynamax (plan 50 · IP11): their battles are fought where a giant has room.</summary>
    private static bool MayGrow(Inventory bag) =>
        new[] { BattleCore.DynamaxBandItem, BattleCore.MegaMaxBandItem }.Any(name => Data.ItemDatabase.Get(name) is { } band && bag.GetQuantity(band) > 0);

    // ------------------------------------------------------------------ the ways in and out (plan 50 · IP3)

    /// <summary>
    /// Whether the picture is on its way into a battle on the land or out of it with no curtain, and how far (decision 4).
    /// <b>The transition is the game's own, to the frame</b>: it takes the time it always took and runs what it always ran at
    /// its middle, and only what is drawn over it is another thing. A way with a show of its own (a band, a legendary's) keeps
    /// it; so do a loss, which closes to the dark, an evolution's scene, and every battle under REDUCE MOTION.
    /// </summary>
    private LandPassing LandWayNow()
    {
        if (!BattlesOnTheLand || IsHeadless || Accessibility.ReduceMotion || flow.Shown != GameState.Transition) return default;
        if (landMeeting is not { } m || flow.Open is not { } open || !ReferenceEquals(m.Map, open.Map)) return default;
        float shut = SceneTransition.OutSeconds(flow.Kind), whole = shut + SceneTransition.InSeconds(flow.Kind), at = flow.Closing ? flow.Clock : shut + flow.Clock;
        if (flow.After == GameState.Battle && flow.Before != GameState.Battle && (SceneTransition.IsByPlace(flow.Kind) || flow.Kind == TransitionKind.Double))
        {
            // (a Pokémon out of nowhere has nobody to be seen walking: the curtain opens on it)
            bool stands = flow.Closing ? m.Battle == null && m is { OwnShown: { } own, FoeShown: { } foe } && AskTheLand(open, m, own, foe) : m.From != null && BattleOnTheLand() != null;
            return stands ? new LandPassing(LandPassage.In, at, whole, m.From ?? default) : default;
        }
        if (flow.Before == GameState.Battle && flow.After == GameState.Overworld && flow.Kind == TransitionKind.Fade && m.Ground != null
            && m.Battle is { Result: not (BattleResult.PlayerDefeat or BattleResult.None) } fought && ReferenceEquals(fought, flow.Battle))
        {
            var (eye, target) = openCamera.Place(open.Map.Ground, DrawnFeet(open), 0);
            return new LandPassing(LandPassage.Out, at, whole, Home: new BattleShot(eye, target, openCamera.RideLens(OrbitCamera.LensFor(world.Camera.Lens))));
        }
        return default;
    }

    /// <summary>Whether the land has the way in or out this frame: no curtain is drawn over it and none of the battle's boxes.</summary>
    private bool LandHasTheWay => LandWayNow().Way != LandPassage.None;

    /// <summary>
    /// The field's picture on the way: before the battle is made, the open field's own with its camera swinging in, the
    /// player and the foe walking to their places; after it is over, the battle's still, until the camera is home. False
    /// where the field is drawn as ever.
    /// </summary>
    private bool RenderTheWayOnTheLand()
    {
        var way = LandWayNow();
        if (way.Way == LandPassage.None || landMeeting is not { Ground: { } on } m || flow.Open is not { } open) return false;
        if (way.Way == LandPassage.Out)
        {
            RenderTheBattleOnTheLand(m);
            return true;
        }
        var scene = OpenSceneNow(open);
        if (m.From == null)
        {
            m.From = new BattleShot(new OpenVec(scene.Eye.X, scene.Eye.Y, scene.Eye.Z), new OpenVec(scene.Target.X, scene.Target.Y, scene.Target.Z), scene.Lens);
            (m.Feet, m.Rode) = (scene.Feet, open.Player.Body.Mounted || open.Player.Body.Cycling);
            m.Mount = open.Player.Body.Mounted ? openMount.Target : null;
            way = way with { From = m.From.Value };
        }
        float Tall(Pokemon p) => (float)BattleAsk.InField(p.Height * p.Scale);
        var shot = BattleRenderer.LandSwing(on, way, Tall(m.OwnShown!), on.FoeTall ?? Tall(m.FoeShown!));
        // The player on their way to their place (riding, they are off their mount first), the foe or its trainer to theirs
        var pose = scene.Pose;
        var (feet, yaw) = m.Rode ? (scene.Feet, scene.Yaw) : PlayerOnTheLand(m, on, way, ref pose);
        FiguresRoundTheBattle(open, m, way.Share);
        if (m.Trainer is { } person)
            openFigures.Add(new OpenFigure(OpenFigureKind.Person, "battle:trainer", OpenLookOf(open.Map, person),
                OnTheLand(on, Vector3.Lerp(on.TrainerStood!.Value, V(on.Place.FoeTrainer), way.Share)), (float)OpenYaw.Radians(person.Yaw)));
        else
            for (int i = 0; i < (m.FoeCalls ? 1 : m.Foes.Count); i++)
            {
                var foe = m.Foes[i];
                var (stood, goes) = (BattleRenderer.LandCameFrom(on, on.FoeStood!.Value, i), on.Ranks.Spot(BattleSide.Enemy, i));
                var at = OnTheLand(on, Vector3.Lerp(stood, goes, way.Share));
                var toward = way.Share < 0.92f && Vector3.Distance(stood, goes) > 0.4f ? goes - stood : on.Frame.Own - at;
                openFigures.Add(new OpenFigure(OpenFigureKind.Pokemon, i == 0 ? "battle:foe" : "battle:foe" + i, foe.LookName, at, MathF.Atan2(toward.X, toward.Z), Height: on.FoeTall ?? foe.Height * foe.Scale));
            }
        if (m.Second is { } two && on.SecondStood is { } was)
            openFigures.Add(new OpenFigure(OpenFigureKind.Person, "battle:second", OpenLookOf(open.Map, two), OnTheLand(on, BattleRenderer.LandPasses(on, was, V(on.Place.FoeSecond), way.Share, BattleSide.Enemy)), (float)OpenYaw.Radians(two.Yaw)));
        if (on.Partner is { } helps && on.PartnerStood is { } stoodBy)
            openFigures.Add(new OpenFigure(OpenFigureKind.Person, "battle:partner", helps, OnTheLand(on, BattleRenderer.LandPasses(on, stoodBy, V(on.Place.Partner), way.Share, BattleSide.Player)), yaw));
        landWalkers.Clear();
        landWalkers.Add(feet);
        var renderer = OpenRendererNow;
        renderer.Layers = world.Layers;
        renderer.LayerField = open;
        renderer.Guest = new LandComing(on);
        try
        {
            renderer.Render(scene with { Eye = V(shot.Eye), Target = V(shot.Target), Lens = (float)shot.Lens, Feet = feet, Yaw = yaw, Pose = pose, Figures = openFigures, Walkers = landWalkers });
        }
        finally
        {
            renderer.Guest = null;
        }
        return true;
    }

    private static Vector3 OnTheLand(BattleLand on, Vector3 at)
    {
        at.Y = on.Frame.Height(at.X, at.Z);
        if (on.Place.Afloat) at.Y -= (float)OpenBody.SwimDepth;
        return at;
    }

    private GrownMotion? landMotion;
    private Vector3 landFeetWere;
    private float landClock;

    /// <summary>
    /// Where the player is drawn in a battle on the land and which way they face, their gait in <paramref name="pose"/>: by
    /// their Pokémon, but on the way in from where they stood, once it is over on the way back there, and got away from,
    /// running from it.
    /// The body the rules move has never left that spot.
    /// </summary>
    private (Vector3 Feet, float Yaw) PlayerOnTheLand(LandMeeting m, BattleLand on, in LandPassing way, ref CharacterPose pose)
    {
        var place = V(on.Place.Trainer);
        var home = V(DrawnFeet(flow.Open!));
        Vector3 at = place;
        float ran = m.Battle is { } fought ? BattleRenderer.LandRan(fought.Anim, way) : -1f;
        if (way.Way == LandPassage.In)
        {
            // (off the mount at the way's middle, and only then on their way)
            float shut = SceneTransition.OutSeconds(flow.Kind);
            float share = m.Rode ? LandWays.Smooth((way.Seconds - shut) / MathF.Max(0.01f, way.Whole - shut)) : way.Share;
            at = Vector3.Lerp(m.Feet, place, share);
        }
        // (away from the foe and past the camera; back where they stood once the picture has cut there)
        else if (ran >= 0f) at = way.HalfOut ? home : place - V(on.Place.Way) * LandWays.Ran(ran);
        else if (way.Way == LandPassage.Out) at = Vector3.Lerp(place, home, way.Share);
        var feet = OnTheLand(on, at);
        // Home, they are on the very ground they stood on
        if (Vector3.Distance(at with { Y = 0 }, home with { Y = 0 }) < 0.01f) feet = home;
        bool leaves = ran > 0f || way.Way == LandPassage.Out;
        float face = leaves ? (float)OpenYaw.Radians(flow.Open!.Player.Yaw) : MathF.Atan2(on.Frame.Foe.X - feet.X, on.Frame.Foe.Z - feet.Z);
        if (CharacterModels.TryGet(OpenPlayerLook, renderContext.Shaders) is not { Style.Kit: Data.CharacterKit.Grown } rig) return (feet, face);
        float now = (float)(FrameClock.Now % 3600.0), dt = Math.Clamp(now - landClock, 0f, 0.1f);
        landClock = now;
        if (landMotion == null || MathF.Abs(landMotion.Leg - GrownAnimation.LegsOf(rig.Skeleton).Length) > 1e-4f || Vector3.Distance(landFeetWere, feet) > 3f)
        {
            landMotion = GrownMotion.For(rig, way.Way == LandPassage.In ? (float)OpenYaw.Radians(flow.Open!.Player.Yaw) : face);
            landFeetWere = feet;
        }
        landMotion.Step(dt, FieldRigChoice.VelocityOf(landFeetWere, feet, dt, 1f), face);
        landFeetWere = feet;
        if (landMotion.WalkBlend > 0.02f || leaves || way.Way == LandPassage.In && way.Share < 0.9f)
        {
            pose.Ready = false;
            landMotion.Fill(ref pose);
        }
        return (feet, landMotion.Yaw);
    }

    /// <summary>
    /// The menu's camera turned by the player's hand (decision 6), read by the game's own window as the open camera is: the
    /// pad's right stick, and at the commands the shoulders, which the move cards have for the mask and the tale. Nothing of
    /// it is in the frame the rules are handed.
    /// </summary>
    private void TurnTheLandCameraByHand(InputFrame frame)
    {
        if (!BattlesOnTheLand || flow.State != GameState.Battle || battlePhoto != null || flow.Battle is not { } battle || battle.HUD.MenuState == BattleMenuState.Message) return;
        var stick = InputManager.ReadRightStick();
        double yaw = -stick.X * StickTurn, pitch = stick.Y * StickTip;
        if (battle.HUD.MenuState == BattleMenuState.Main)
            yaw -= ((frame.Actions.IsDown(GameAction.PageRight) ? 1 : 0) - (frame.Actions.IsDown(GameAction.PageLeft) ? 1 : 0)) * OrbitCamera.TurnRate;
        TurnTheLandCamera(yaw * frame.Dt, pitch * frame.Dt);
    }

    /// <summary>Turns the camera of the battle on the land at its menu, radians round and up; nothing on a stage or while a line is read.</summary>
    internal void TurnTheLandCamera(double yaw, double pitch)
    {
        if (yaw == 0 && pitch == 0 || flow.Battle is not { } battle || battle.HUD.MenuState == BattleMenuState.Message) return;
        BattleOnTheLand()?.Ground!.Director.Turn(yaw, pitch);
    }

    /// <summary>What the land is drawn with before there is a battle on it: nobody of the guest's own, and the undergrowth gone already from where they will stand.</summary>
    private sealed class LandComing(BattleLand on) : IOpenGuest
    {
        public LightRig Light(LightRig rig) => rig;
        public void Draw(RenderContext context, CharacterPass pass) { }
        public void Effects(RenderContext context, Camera3D camera) { }
        public bool Clears(Vector3 at) => on.IsKeptClear(at);
    }


    /// <summary>The battle on the land drawn into the scene target: the open field's own renderer, with the battle as its guest for the frame.</summary>
    private void RenderTheBattleOnTheLand(LandMeeting meeting)
    {
        var open = flow.Open!;
        var on = meeting.Ground!;
        var place = on.Place;
        var way = LandWayNow();
        // The player stands by their Pokémon, in the picture alone (a photo holds them as it holds the battle)
        float time = battlePhoto != null ? flow.Battle!.Anim.Time : (float)(FrameClock.Now % 3600.0);
        var pose = new CharacterPose { Time = time, Blink = time % 3.7f < 0.12f, Ready = true };
        var (feet, yaw) = PlayerOnTheLand(meeting, on, way, ref pose);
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

        var picture = battleRenderer.PrepareOnTheLand(flow.Battle!, on, new LandPlayer(OpenPlayerLook, root, pose), way);
        var eye = new OpenVec(picture.Eye.X, picture.Eye.Y, picture.Eye.Z);
        landUnderRock.Settle(open.Map.Ground, eye);
        landWalkers.Clear();
        landWalkers.Add(feet);
        // (the grass parts round the bodies where they are, and not where they stand when nothing moves them)
        for (int slot = 0; slot < on.Ranks.Count(BattleSide.Player) && landWalkers.Count < 8; slot++) landWalkers.Add(battleRenderer.LandFeet(BattleSide.Player, slot));
        for (int slot = 0; slot < on.Ranks.Count(BattleSide.Enemy) && landWalkers.Count < 8; slot++) landWalkers.Add(battleRenderer.LandFeet(BattleSide.Enemy, slot));
        var scene = new OpenScene(open.Map, feet, yaw, picture.Pose, OpenPlayerLook, picture.Eye, picture.Target,
            battlePhoto?.Hour ?? OpenPictureHour, picture.Weather, (float)landUnderRock.Share, FrameClock.Now, place.Afloat && mount == null && bike == null, picture.Lens,
            FiguresRoundTheBattle(open, meeting, way.Way == LandPassage.None ? 1f : way.Way == LandPassage.In ? way.Share : 1f - way.Share), landWalkers, mount, riderRoot, OpenBeamsNow(open), openMood.Mood, (float)openMood.Share,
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
    /// Who else is in the picture of a battle on the land (plan 50 · IP12; style guide, "Onlookers"): the map's own figures but whoever
    /// fights in it, who stands by their Pokémon, and whoever of the team followed the player. Passers-by and wild Pokémon draw
    /// back from the ground it is fought on, and everybody near turns to look. The picture's alone: nobody on the map has moved.
    /// </summary>
    /// <param name="share">How far they have drawn back: 0 as the two meet and as the battle is left, 1 while it lasts.</param>
    private IReadOnlyList<OpenFigure> FiguresRoundTheBattle(OpenField open, LandMeeting meeting, float share)
    {
        var on = meeting.Ground!;
        var fights = new[] { meeting.Trainer, meeting.Second, meeting.Fought }.Where(p => p != null).Select(p => "person:" + p!.Key).ToHashSet();
        GatherOpenFigures(open);
        openFigures.RemoveAll(f => fights.Contains(f.Key) || f.Key == "follower" && (f.Kind == OpenFigureKind.Pokemon || meeting.PartnerLook != null)
            || meeting.Partner is { } beside && f.Key.StartsWith("person:", StringComparison.Ordinal) && Vector3.Distance(f.Feet, V(OpenVec.Of(beside))) < 0.05f);
        // (got off at the way's middle, it goes aside from there as anybody does; afloat it swims under them)
        if (meeting is { Mount: { } mount, Battle: not null } && !OpenMounted && !on.Place.Afloat)
        {
            openFigures.Add(new OpenFigure(OpenFigureKind.Pokemon, LandOnlookers.MountKey, mount, meeting.Feet, (float)OpenYaw.Radians(open.Player.Yaw), Height: HeightOf(mount)));
        }
        for (int i = openFigures.Count - 1; i >= 0; i--)
        {
            var f = openFigures[i];
            float gone = f.Key == LandOnlookers.MountKey && LandWayNow().Way == LandPassage.In ? Math.Clamp(share * 2f - 1f, 0f, 1f) : share;
            if (LandOnlookers.Look(on.Place, f, gone, open.Map.Ground, landOnlookers) is { } stands) openFigures[i] = stands;
            else openFigures.RemoveAt(i);
        }
        return openFigures;
    }

    // Where each onlooker draws back to in the battle on screen, worked out once for where they stood
    private readonly LandOnlookers.Kept landOnlookers = new();

    /// <summary>The picture of the battle on the land composited, its flash over it; the boxes come after, as over a stage.</summary>
    private void DrawTheBattleOnTheLand()
    {
        Canvas2D.Draw((w, h) => openRenderer!.DrawToScreen(w, h));
        battleRenderer.DrawLandFlash();
    }

    internal sealed partial class Driver
    {
        /// <summary>Whether the way into the battle or out of it is drawn on the land with no curtain (plan 50 · IP3), and how far through it is, 0 to 1.</summary>
        public (bool On, float Share) LandWay => game.LandWayNow() is { Way: not LandPassage.None } way ? (true, way.Seconds / way.Whole) : (false, 0f);

        /// <summary>The camera of the battle on the land turned at its menu, as the right stick turns it (radians).</summary>
        public void TurnTheLandCamera(double yaw, double pitch) => game.TurnTheLandCamera(yaw, pitch);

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
        /// <param name="second">A second met with it, in a double.</param>
        /// <param name="horde">A horde, the first of it <paramref name="wild"/>.</param>
        /// <param name="calls">One that calls for help.</param>
        public void MeetWildAt(Pokemon wild, OpenPos at, Pokemon? second = null, IReadOnlyList<Pokemon>? horde = null, bool calls = false)
        {
            game.openWildStood = at;
            game.MeetWildPokemon(wild, second: second, horde: horde, sos: calls);
        }

        /// <summary>A wild Pokémon a script brings (plan 50 · IP12's shots), by the script's own way into a battle: on the map already, or out of nowhere.</summary>
        public void ScriptsWildBattle(Pokemon wild, BattleTerms? terms = null, TotemAura? titan = null)
        {
            if (titan != null) game.MeetWildPokemon(wild, BattleKind.Normal, cannotFlee: true, totem: titan);
            else game.MeetWildPokemon(wild, BattleKind.Normal, terms: terms);
        }
    }
}
