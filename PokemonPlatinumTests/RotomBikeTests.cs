using System.IO;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Galar's Rotom Bike (plan 30's <c>RotomBike</c> mode, plan 33; rulings, "The Rotom Bike"): its rules alone, its paces
/// on the capsule, and in the whole game with no window on a test field whose movement lists the bike: the Mount key
/// gets on and off where the rules allow, the swim is the bike's alone, a walker with the kit is put on the bike at the
/// water's edge and taken off on the far shore, a fade and a script take the rider off, a save made riding wakes riding
/// where the bike may be ridden, and a save past Route 5 is owed the bike. The whole-game tests seed the dice, so they
/// run with the recordings, alone.
/// </summary>
[Collection("Recordings")]
public class RotomBikeTests
{
    private const float Frame = 1f / 60f;
    private const int T = OpenBody.TicksPerSecond;
    private static readonly OpenInput East = new(1, 0);
    private static readonly RegionMovement Galar = new() { Directions = MovementDirections.Free, Speed = MovementSpeed.Analog, Modes = new() { RegionMode.RotomBike } };

    private static BikeAsk Ask(bool mode = true, bool open = true, bool bike = true, bool kit = false, bool script = false, bool company = false,
        bool mounted = false, OpenStance stance = OpenStance.Standing) => new(mode, open, bike, kit, script, company, mounted, stance);

    [Fact]
    public void TheRulesSayWhyNotInTheirOrder()
    {
        Assert.Equal(BikeRefusal.None, BikeRules.WhyNot(Ask()));
        Assert.Equal(BikeRefusal.NotHere, BikeRules.WhyNot(Ask(mode: false, open: false, bike: false)));
        Assert.Equal(BikeRefusal.OnTheGrid, BikeRules.WhyNot(Ask(open: false, bike: false)));
        Assert.Equal(BikeRefusal.NoBike, BikeRules.WhyNot(Ask(bike: false, script: true)));
        Assert.Equal(BikeRefusal.Scripted, BikeRules.WhyNot(Ask(script: true, company: true)));
        Assert.Equal(BikeRefusal.Company, BikeRules.WhyNot(Ask(company: true)));
        Assert.Equal(BikeRefusal.Mounted, BikeRules.WhyNot(Ask(mounted: true)));
        Assert.Equal(BikeRefusal.NotOnTheGround, BikeRules.WhyNot(Ask(stance: OpenStance.Falling)));
        // On the water only with the kit
        Assert.Equal(BikeRefusal.NotOnTheGround, BikeRules.WhyNot(Ask(stance: OpenStance.Swimming)));
        Assert.Equal(BikeRefusal.None, BikeRules.WhyNot(Ask(kit: true, stance: OpenStance.Swimming)));
        // Off only on the ground
        Assert.Equal(BikeRefusal.None, BikeRules.WhyNotOff(OpenStance.Standing));
        Assert.Equal(BikeRefusal.NotOnTheGround, BikeRules.WhyNotOff(OpenStance.Swimming));
        // The water's edge puts a walker on the bike only with the kit
        Assert.False(BikeRules.RidesOntoTheWater(Ask()));
        Assert.True(BikeRules.RidesOntoTheWater(Ask(kit: true)));
        Assert.False(BikeRules.RidesOntoTheWater(Ask(kit: true, bike: false)));
    }

    private static OpenGround Floor() => new(null, new[] { OpenBox.Metres("floor", -100, -1, -100, 100, 0, 100) });

    private static int Metres(OpenBody body, OpenGround ground, OpenInput input)
    {
        for (int i = 0; i < T; i++) body.Step(ground, input);
        int x = body.Pos.X;
        for (int i = 0; i < T; i++) body.Step(ground, input);
        return body.Pos.X - x;
    }

    [Fact]
    public void TheBikeRidesFasterThanARunAndTheWalkerIsAsItWas()
    {
        var ground = Floor();
        Assert.InRange(Metres(new OpenBody(new OpenPos(0, 0, 0), OpenYaw.East), ground, East), 1_490, 1_510);
        Assert.InRange(Metres(new OpenBody(new OpenPos(0, 0, 0), OpenYaw.East), ground, East with { Run = true }), 4_490, 4_510);
        var bike = new OpenBody(new OpenPos(0, 0, 0), OpenYaw.East);
        bike.GetOnTheBike();
        Assert.InRange(Metres(bike, ground, East), 5_990, 6_010);
        bike = new OpenBody(new OpenPos(0, 0, 0), OpenYaw.East);
        bike.GetOnTheBike();
        Assert.InRange(Metres(bike, ground, East with { Run = true }), 8_490, 8_510);
        // The bike never jumps, and the mount and the bike are one at a time
        bike.Step(ground, East with { Jump = true });
        Assert.Equal(OpenStance.Standing, bike.Stance);
        bike.Mount();
        Assert.False(bike.Cycling);
        bike.GetOnTheBike();
        Assert.False(bike.Cycling);
    }

    [Fact]
    public void TheSwimIsTheBikesAloneWhereTheModeIsOffered()
    {
        var map = new OpenMap("BikeLake", "OpenTest", new[] { new OpenMarker("start", new OpenPos(-2000, 0, 0), OpenYaw.East) });
        map.Add(OpenBox.Metres("bank", -40, -1, -20, 2, -0.1, 20));
        map.Add(OpenBox.Metres("bed", 2, -4, -20, 40, -3, 20));
        map.Add(OpenWaterBox.Metres("lake", 2, -20, 40, 20, 0));
        foreach (var (cycling, grants, crosses) in new[] { (false, MovementGrants.Swim, false), (true, MovementGrants.Swim, true), (true, MovementGrants.None, false) })
        {
            var player = new OpenPlayer(new OpenPos(-2000, 0, 0), OpenYaw.East) { SwimOnTheBikeOnly = true };
            if (cycling) player.Body.GetOnTheBike();
            for (int i = 0; i < 4 * T; i++) player.Step(map, East, grants);
            Assert.Equal(crosses, player.Pos.X > 6_000);
            if (crosses) Assert.Equal(OpenStance.Swimming, player.Body.Stance);
        }
        // Without the field's flag a walker swims, as the lab's walker does
        var walker = new OpenPlayer(new OpenPos(-2000, 0, 0), OpenYaw.East);
        for (int i = 0; i < 4 * T; i++) walker.Step(map, East, MovementGrants.Swim);
        Assert.True(walker.Pos.X > 2_000);
    }

    // ------------------------------------------------------------------ in the whole game

    private static OpenMap Field()
    {
        var map = new OpenMap("BikeTestField", "OpenTest", new[] { new OpenMarker("start", new OpenPos(-10_000, 0, 0), OpenYaw.East) });
        map.Add(OpenBox.Metres("bank", -40, -1, -20, 2, -0.1, 20));
        map.Add(OpenBox.Metres("bed", 2, -4, -20, 20, -3, 20));
        // The far shore shelves up out of the water, as the bay's does
        map.Add(OpenBox.Metres("shelf", 17, -3, -20, 18.5, -0.75, 20));
        map.Add(OpenBox.Metres("beach", 18.5, -3, -20, 20, -0.42, 20));
        map.Add(OpenBox.Metres("far", 20, -1, -20, 60, -0.1, 20));
        map.Add(OpenWaterBox.Metres("bay", 2, -20, 20, 20, 0));
        return map;
    }

    private static void Frames(GameEngine engine, int frames, ActionFrame? first = null, ActionFrame? rest = null)
    {
        for (int f = 0; f < frames; f++)
        {
            InputManager.Feed(f == 0 && first != null ? first : rest ?? ActionFrame.None);
            engine.Update(Frame);
        }
        InputManager.Feed(null);
    }

    private static void GiveTheBike(GameEngine.Driver game) => game.Bag.AddItem(ItemDatabase.Get(BikeRules.Item)!, 1);

    [Fact]
    public void TheBikeIsGotOnAndOffByTheMountKeyAndCrossesTheWaterWithItsKit()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            engine.RegionMovementOverride = Galar;
            game.PlaceOpen(Field(), "start");
            Frames(engine, 2);
            var footRow = StateHash.Of(game.Flow);

            // No bike yet
            Frames(engine, 1, ActionFrame.Press(GameAction.Mount));
            Assert.False(game.OpenCycling);
            Assert.Equal(Text.Of("bike.refused.NoBike"), game.Toast.Message);

            GiveTheBike(game);
            Frames(engine, 1, ActionFrame.Press(GameAction.Mount));
            Assert.True(game.OpenCycling);
            Assert.NotEqual(footRow[1], StateHash.Of(game.Flow)[1]);
            int x0 = game.OpenPlayer!.Pos.X;
            Frames(engine, 60, rest: ActionFrame.Stick(127, 0));
            Assert.InRange(game.OpenPlayer!.Pos.X - x0, 5_900, 6_010);

            // Off by the key, and on foot the bay stops the walker even with the kit fitted
            Frames(engine, 1, ActionFrame.Press(GameAction.Mount));
            Assert.False(game.OpenCycling);
            Frames(engine, 60 * 4, rest: ActionFrame.Stick(127, 0));
            Assert.InRange(game.OpenPlayer!.Pos.X, -500, 2_100);
            Assert.False(game.OpenCycling);

            // With the kit, the walker at the edge is put on the bike, crosses, and steps off on the far shore
            game.Story.Set(OpenGrants.BikeWaterFlag);
            Frames(engine, 2, rest: ActionFrame.Stick(127, 0));
            Assert.True(game.OpenCycling);
            Assert.Equal(Text.Of("bike.onTheWater"), game.Toast.Message);
            bool swam = false, faded = false;
            for (int f = 0; f < 60 * 12 && game.OpenPlayer!.Pos.X < 24_000; f++)
            {
                Frames(engine, 1, rest: ActionFrame.Stick(127, 0));
                swam |= game.OpenPlayer!.Body.Stance == OpenStance.Swimming && game.OpenCycling;
                // A fade in the middle of the bay (a battle met there, say) takes the rider off; on the water again they are put back on
                if (!faded && game.OpenPlayer!.Pos.X > 9_000)
                {
                    faded = true;
                    game.StartTransition(GameState.Overworld);
                    Frames(engine, 120);
                    Assert.Equal(OpenStance.Swimming, game.OpenPlayer!.Body.Stance);
                    Frames(engine, 2, rest: ActionFrame.Stick(127, 0));
                    Assert.True(game.OpenCycling);
                }
            }
            Assert.True(faded);
            Assert.True(swam);
            Assert.True(game.OpenPlayer!.Pos.X >= 20_000, $"at {game.OpenPlayer!.Pos} {game.OpenPlayer!.Body.Stance} cycling {game.OpenCycling}");
            Assert.False(game.OpenCycling);
        });
    }

    [Fact]
    public void TheBicycleFromTheBagIsTheRotomBikeInAnOpenMapAndRefusedOnGalarsGrid()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            engine.RegionMovementOverride = Galar;
            GiveTheBike(game);
            var bike = ItemDatabase.Get(BikeRules.Item)!;
            game.PlaceOpen(Field(), "start");
            Frames(engine, 2);
            game.UseFieldItem(bike);
            Assert.True(game.OpenCycling);
            game.UseFieldItem(bike);
            Assert.False(game.OpenCycling);
        });
        // In a Galar game's bedroom, a grid place of the region whose bike is the Rotom Bike: no riding there
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            var bike = ItemDatabase.Get(BikeRules.Item)!;
            GiveTheBike(game);
            Assert.False(engine.InOpenField);
            game.UseFieldItem(bike);
            Assert.NotEqual(PokemonPlatinumEngine.Overworld.TravelMode.Cycling, game.Player.Mode);
            Assert.Equal(Text.Of("bike.refused.OnTheGrid"), game.Toast.Message);
        }, region: RegionDatabase.Galar);
    }

    [Fact]
    public void AFadeOrAScriptTakesTheRiderOffAndASaveWakesRidingWhereTheBikeMayBeRidden()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            engine.RegionMovementOverride = Galar;
            GiveTheBike(game);
            game.PlaceOpen(Field(), "start");
            Frames(engine, 2);
            Assert.True(game.ToggleBike());

            var save = game.BuildSave();
            Assert.True(save.OpenPlace!.Cycling);
            string written = SaveManager.Write(save);
            Assert.Contains("Cycling", written);

            game.StartTransition(GameState.Overworld);
            Assert.True(game.OpenCycling);
            Frames(engine, 120);
            Assert.False(game.OpenCycling);
            Assert.DoesNotContain("Cycling", SaveManager.Write(game.BuildSave()));

            File.WriteAllText(game.SaveFile, written);
            engine.ContinueGame();
            Assert.True(engine.InOpenField);
            Assert.True(game.OpenCycling);
            // and the field opening from black keeps them riding
            Frames(engine, 90);
            Assert.True(game.OpenCycling);

            // A script begun in the field takes the rider off, and a script refuses the bike
            Assert.True(engine.StartScript("NextHint", file: "common"));
            Frames(engine, 1);
            Assert.False(game.OpenCycling);
            Assert.Equal(BikeRefusal.Scripted, game.WhyNotBike);

            // Taken up where the movement lists no bike: on foot, and the Mount key is the mount's
            engine.RegionMovementOverride = null;
            File.WriteAllText(game.SaveFile, written);
            engine.ContinueGame();
            Assert.True(engine.InOpenField);
            Assert.False(game.OpenCycling);
            Assert.Equal(BikeRefusal.NotHere, game.WhyNotBike);
        });
    }

    [Fact]
    public void ASavePastRouteFiveOrWithTheWaterKitIsOwedTheBike()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            var bike = ItemDatabase.Get(BikeRules.Item)!;
            foreach (var (story, kit, owed) in new[] { (19, false, false), (20, false, true), (0, true, true) })
            {
                game.Bag.RemoveItem(bike, game.Bag.GetQuantity(bike));
                game.Story.Unset(GameEngine.GalarBikeFlag);
                game.Story.Unset(OpenGrants.BikeWaterFlag);
                game.Story.SetVar("VAR_GALAR_STORY", story);
                if (kit) game.Story.Set(OpenGrants.BikeWaterFlag);
                File.WriteAllText(game.SaveFile, SaveManager.Write(game.BuildSave()));
                engine.ContinueGame();
                Assert.Equal(owed ? 1 : 0, game.Bag.GetQuantity(bike));
                Assert.Equal(owed, game.Story.Has(GameEngine.GalarBikeFlag));
            }
        });
    }

    [Fact]
    public void TheBikesPiecesAreSculptedAndMeshedWithNoWindow()
    {
        var model = RotomBikeArt.Get();
        Assert.True(model.Frame.Indices.Length > 0 && model.Wheel.Indices.Length > 0 && model.Saddle.Indices.Length > 0 && model.Kit.Indices.Length > 0);
        Assert.True(model.FrameShell.Indices.Length > 0);
        // The wheel's top is its radius over its axle, and the crank sits between the axles
        var (min, max) = RotomBikeArt.WheelModel().Bounds();
        Assert.InRange(max.Y, RotomBikeArt.WheelRadius - 0.01f, RotomBikeArt.WheelRadius + 0.01f);
        Assert.InRange(RotomBikeArt.Crank.Z, RotomBikeArt.BackAxle, RotomBikeArt.FrontAxle);
    }
}
