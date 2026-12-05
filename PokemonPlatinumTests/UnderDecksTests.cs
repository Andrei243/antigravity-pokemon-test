using System.Numerics;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;
using Direction = PokemonPlatinumEngine.Data.Direction;

namespace PokemonPlatinumTests;

/// <summary>
/// Whoever goes under a bridge, and the ground the picture is straightened about (style guide, "Relief"; found
/// 2026-12-05 from the user's "the head goes through" and "the terrain is morphed on an upper level"). No GPU: the
/// rules as <see cref="Relief.DeckOver"/>, <see cref="DeckCut.Hides"/> and
/// <see cref="WorldRenderer.AcrossPicture"/> state them, which the programs repeat for each fragment and vertex.
/// </summary>
public class UnderDecksTests
{
    // The terrain lab's river in small: three tiles wide (4 to 6), running north to south, its bed half a tile under
    // its banks and its water drawn level with them, with a bridge two tiles up across it (rows 6 and 7), a boardwalk
    // level with the banks (rows 12 and 13), and a pier's last plank at 9,3 two tiles up over a bank the pier ends on
    private static Map River()
    {
        var map = new Map(12, 20) { Name = "River", GroundLevel = 0f };
        for (int y = 0; y < 20; y++)
            for (int x = 0; x < 12; x++)
            {
                bool river = x is >= 4 and <= 6;
                map.SetHeight(x, y, river ? -0.5f : 0f);
                if (river) map.SetGroundTile(x, y, TileType.Water, false);
            }
        for (int x = 4; x <= 6; x++)
            foreach (var (row, deck) in new[] { (6, 2f), (7, 2f), (12, 0f), (13, 0f) })
            {
                map.SetDeck(x, row, deck);
                // (the original's own word for such a tile: a bridge with water under it that can be surfed)
                map.SetBehaviour(x, row, TileBehavior.BridgeOverWater);
            }
        map.SetHeight(9, 3, 1.6f);
        map.SetDeck(9, 3, 2f);
        return map;
    }

    private const float Pitch = MapScene.OutdoorPitchDeg;
    private static readonly Vector3 Sight = FieldShaders.DeckSight(Pitch);
    // A card's top over its foot: a sprite a tile and a half tall, stretched for the steep camera
    private static readonly float Tall = 1.5f / MathF.Cos(Pitch * MathF.PI / 180f);

    [Fact]
    public void TheSightLineIsTheCamerasAndTheSunsLineTheSuns()
    {
        Assert.Equal(0f, Sight.X);
        Assert.Equal(1f / MathF.Tan(Pitch * MathF.PI / 180f), Sight.Y, 5);
        Assert.Equal(MathF.Pow(MathF.Cos(Pitch * MathF.PI / 180f), 2f), Sight.Z, 5);
        // A shadow falls away from the sun, as far as the sun is low; a figure is the pitch's cosine as tall as its card
        var sun = FieldShaders.DeckSun(new Vector3(-0.4f, 0.8f, 0.45f), Pitch);
        Assert.Equal(-0.5f, sun.X, 5);
        Assert.Equal(0.5625f, sun.Y, 5);
        Assert.Equal(MathF.Cos(Pitch * MathF.PI / 180f), sun.Z, 5);
    }

    [Fact]
    public void ASurferIsUnderABoardwalkLevelWithTheBanksAndWhoeverStandsOnItIsOnIt()
    {
        var river = River();
        // The water is drawn level with its banks, so a surfer's card stands where the planks are drawn: being in the
        // water the planks lie on is what puts them under it
        Assert.Equal(0f, Relief.At(river, 5.5f, 12.5f));
        Assert.Equal(0f, Relief.At(river, 5.5f, 15.5f));
        var under = Relief.DeckOver(river, 5.5f, 12.5f, feet: 0f, afloat: true);
        Assert.Equal(new DeckCut(4f, 7f, 12f, 14f, -Relief.Boards, 0f), under);

        // Whoever stands on those planks is drawn whole, whatever height the map walks them at: someone the map gave
        // the deck's height, and someone it gave none (a sailor on a pier, an item's ball, a player a ship has just
        // put down, whom the map's own heights have half a tile down on the river's bed): their feet are drawn where
        // the planks are, and they are not in the water
        Assert.Equal(0f, Relief.Under(river, 5.5f, 12.5f, 0f));
        Assert.Equal(0f, Relief.Under(river, 5.5f, 12.5f, river.HeightAt(5, 12)));
        Assert.Null(Relief.DeckOver(river, 5.5f, 12.5f, feet: 0f));
        // ...nor is anyone on the bank beside it
        Assert.Null(Relief.DeckOver(river, 3.5f, 12.5f, feet: 0f));
        Assert.Null(Relief.DeckOver(river, 7.5f, 12.5f, feet: 0f));

        // Under its tiles everything of them is hidden, whatever the pass's line
        foreach (float y in new[] { 0f, 0.4f, 1.5f, Tall })
            foreach (var line in new[] { Sight, Vector3.Zero, FieldShaders.DeckSun(new Vector3(-0.4f, 0.8f, 0.45f), Pitch) })
                Assert.True(under!.Value.Hides(new Vector3(5.5f, y, 12.52f), line), $"{y} by {line}");

        // Riding up to it from the south they are drawn whole: their head is over such planks, never under them, and
        // their shadow falls on the planks as on any ground
        var before = Relief.DeckOver(river, 5.5f, 14.5f, feet: 0f, afloat: true);
        Assert.Equal(under, before);
        foreach (float y in new[] { 0.2f, 1f, 2f, Tall })
        {
            Assert.False(before!.Value.Hides(new Vector3(5.5f, y, 14.52f), Sight), $"{y}");
            Assert.False(before.Value.Hides(new Vector3(5.5f, y, 14.52f), FieldShaders.DeckSun(new Vector3(0f, 0.8f, 0.6f), Pitch)), $"{y}");
        }
    }

    [Fact]
    public void AHeadGoesUnderABridgesNearEdgeBeforeTheFeetDo()
    {
        var river = River();
        var bridge = new DeckCut(4f, 7f, 6f, 8f, 2f - Relief.Boards, 0f);

        // Half a tile south of the bridge's near edge: only the card's very top is under the boards
        var near = Relief.DeckOver(river, 5.5f, 8.5f, feet: 0f, afloat: true);
        Assert.Equal(bridge, near);
        // (a deck that high is over whoever is under it, in the water or on dry ground)
        Assert.Equal(bridge, Relief.DeckOver(river, 5.5f, 8.5f, feet: 0f));
        Assert.True(bridge.Hides(new Vector3(5.5f, Tall, 8.52f), Sight));
        Assert.False(bridge.Hides(new Vector3(5.5f, 2.5f, 8.52f), Sight));
        Assert.False(bridge.Hides(new Vector3(5.5f, 1f, 8.52f), Sight));
        // A step on, almost at the edge: the whole head
        Assert.True(bridge.Hides(new Vector3(5.5f, 2.2f, 8.12f), Sight));
        Assert.False(bridge.Hides(new Vector3(5.5f, 1.8f, 8.12f), Sight));
        // What is under the boards along the sight line is what a card turned to the camera would have under them:
        // the nearer the feet, the more, and never anything below the boards' own height
        float hidden = 0f;
        for (int step = 7; step >= 0; step--)
        {
            float z = 8.02f + step * 0.2f;
            float lowest = Tall + 1f;
            for (float y = Tall; y > 0f; y -= 0.05f)
                if (bridge.Hides(new Vector3(5.5f, y, z), Sight)) lowest = y;
            float share = lowest > Tall ? 0f : (Tall - lowest) / Tall;
            Assert.True(share >= hidden, $"at {z}: {share} after {hidden}");
            Assert.True(lowest > bridge.Top);
            hidden = share;
        }
        Assert.InRange(hidden, 0.25f, 0.4f);

        // Under it: everything above the boards, in every pass
        var under = Relief.DeckOver(river, 5.5f, 7.5f, feet: 0f, afloat: true);
        Assert.Equal(bridge, under);
        Assert.True(bridge.Hides(new Vector3(5.5f, 1.95f, 7.52f), Vector3.Zero));
        Assert.False(bridge.Hides(new Vector3(5.5f, 1.85f, 7.52f), Sight));

        // Past it to the north nothing is asked (the deck itself is in front, and the depth says the rest), and two
        // tiles and more south of it the sight line through the tallest card comes down short of it
        Assert.Null(Relief.DeckOver(river, 5.5f, 5.5f, 0f, afloat: true));
        Assert.Null(Relief.DeckOver(river, 5.5f, 10.5f, 0f, afloat: true));
        var far = Relief.DeckOver(river, 5.5f, 9.4f, 0f, afloat: true);
        Assert.Equal(bridge, far);
        Assert.False(bridge.Hides(new Vector3(5.5f, Tall, 9.42f), Sight));

        // On the bank beside the river no part of a card reaches the deck's tiles
        Assert.Null(Relief.DeckOver(river, 2.5f, 8.5f, 0f));
        // A deck over ground at another level (the bank a pier ends on) is no way under for someone south of it
        Assert.Equal(2f, river.DeckAt(9, 3));
        Assert.Null(Relief.DeckOver(river, 9.5f, 4.5f, 0f));
        // ...nor for whoever stands on the pier's own plank
        Assert.Null(Relief.DeckOver(river, 9.5f, 3.5f, 2f));
    }

    [Fact]
    public void AHopOntoTheWaterOrOffItIsNotBeingInIt()
    {
        const float frame = 1f / 60f;
        var river = River();
        // Someone who walked onto the boardwalk's south row stands on its planks, and begins Surf toward the river
        // south of it by the game's own hop onto the Pokémon's back
        var player = new Player(5, 13) { Moves = FieldMoves.Surf };
        player.SetHeight(0f);
        player.Facing = Direction.Down;
        Assert.False(player.Afloat);
        Assert.True(player.StartSurf(river));
        DeckCut? Over()
        {
            float x = player.PixelX / Player.TileSize + 0.5f, z = player.PixelY / Player.TileSize + 0.5f;
            return Relief.DeckOver(river, x, z, Relief.Under(river, x, z, player.HeightOn(river)), player.Afloat);
        }
        void Step(Direction? way) => player.Advance(frame, river, way, false, _ => { }, _ => { });
        int hop = 0;
        for (; player.IsMoving && hop < 600; hop++)
        {
            // The Pokémon waits on its tile of water; the player is in the air over the planks and then over the water,
            // not in it: the planks they leave hide nothing of them (taken for a surfer, they were gone from the
            // hop's first frame until they were clear of the boardwalk)
            Assert.NotNull(player.Mount);
            Assert.False(player.Afloat);
            Assert.Null(Over());
            Step(null);
        }
        Assert.InRange(hop, 5, 120);
        Assert.Equal((5, 14, TravelMode.Surfing), (player.GridX, player.GridY, player.Mode));
        // In the water south of the boardwalk: afloat, the planks ahead found, and nothing of them hidden yet
        Assert.True(player.Afloat);
        Assert.Equal(new DeckCut(4f, 7f, 12f, 14f, -Relief.Boards, 0f), Over());
        Assert.False(Over()!.Value.Hides(new Vector3(5.5f, 1f, 14.52f), Sight));

        // A tile on in a direction: steered until the step begins, then left to end it
        void Go(Direction way)
        {
            for (int f = 0; f < 600 && !player.IsMoving; f++) Step(way);
            for (int f = 0; f < 600 && player.IsMoving; f++) Step(null);
        }
        // Under the planks: hidden
        Go(Direction.Up);
        Assert.Equal((5, 13, TravelMode.Surfing), (player.GridX, player.GridY, player.Mode));
        Assert.True(player.Afloat);
        Assert.True(Over()!.Value.Hides(new Vector3(5.5f, 1f, 13.52f), Sight));

        // Back out, and off onto the west bank from open water: on the hop off they are in the air again
        Go(Direction.Down);
        Go(Direction.Down);
        Go(Direction.Left);
        Assert.Equal((4, 15, TravelMode.Surfing), (player.GridX, player.GridY, player.Mode));
        for (int f = 0; f < 600 && !player.IsMoving; f++) Step(Direction.Left);
        int off = 0;
        for (; player.IsMoving && off < 600; off++)
        {
            Assert.NotNull(player.Mount);
            Assert.False(player.Afloat);
            Step(null);
        }
        Assert.InRange(off, 5, 120);
        Assert.Equal((3, 15, TravelMode.OnFoot), (player.GridX, player.GridY, player.Mode));
        Assert.Null(player.Mount);
        Assert.False(player.Afloat);
    }

    [Fact]
    public void TheCutIsARectangleThatIsDeckThroughout()
    {
        // A deck in the shape of an L, two tiles over level ground: a walkway along row 6 (columns 4 to 8) with a leg
        // down column 4 (rows 7 to 9). Nothing may be cut where no deck is, so the cut is the part of it they are under
        var map = new Map(12, 12) { Name = "Corner", GroundLevel = 0f };
        for (int y = 0; y < 12; y++)
            for (int x = 0; x < 12; x++)
                map.SetHeight(x, y, 0f);
        for (int x = 4; x <= 8; x++) map.SetDeck(x, 6, 2f);
        for (int y = 7; y <= 9; y++) map.SetDeck(4, y, 2f);

        // Under the walkway: its whole run, and no row of the leg, which is not as wide
        Assert.Equal(new DeckCut(4f, 9f, 6f, 7f, 2f - Relief.Boards, 0f), Relief.DeckOver(map, 6.5f, 6.5f, 0f));
        // Under the leg: its one column, up through the walkway's row
        Assert.Equal(new DeckCut(4f, 5f, 6f, 10f, 2f - Relief.Boards, 0f), Relief.DeckOver(map, 4.5f, 8.5f, 0f));
        // In the corner's hollow, a row south of the walkway and two columns east of the leg: the walkway is what
        // their head goes under, and the leg, which their card does not reach, is not part of the cut
        Assert.Equal(new DeckCut(4f, 9f, 6f, 7f, 2f - Relief.Boards, 0f), Relief.DeckOver(map, 6.5f, 7.5f, 0f));
        // Every tile of every cut is deck
        foreach (var (x, z) in new[] { (6.5f, 6.5f), (4.5f, 8.5f), (6.5f, 7.5f), (5.5f, 8.5f), (4.5f, 6.5f), (8.5f, 6.5f) })
        {
            if (Relief.DeckOver(map, x, z, 0f) is not { } cut) continue;
            for (int tz = (int)cut.Z0; tz < (int)cut.Z1; tz++)
                for (int tx = (int)cut.X0; tx < (int)cut.X1; tx++)
                    Assert.True(map.DeckAt(tx, tz) != null, $"from {x},{z}: {tx},{tz} is no deck");
        }
    }

    [Fact]
    public void WhatABridgeHidesCastsNoShadowOnItsBoards()
    {
        var bridge = new DeckCut(4f, 7f, 6f, 8f, 2f - Relief.Boards, 0f);
        // The sun in the south-west: shadows fall north-east, onto the bridge from someone south of it
        var sun = FieldShaders.DeckSun(new Vector3(-0.4f, 0.8f, 0.45f), Pitch);
        // The card's top would throw its shadow onto the planks; the figure, half as tall, could not
        Assert.True(bridge.Hides(new Vector3(5.5f, Tall, 8.52f), sun));
        // What throws its shadow past the bridge, or onto the water before it, still does
        Assert.False(bridge.Hides(new Vector3(5.5f, 2f, 9.9f), sun));
        Assert.False(bridge.Hides(new Vector3(5.5f, 1f, 8.52f), sun));
        // Under the bridge the hidden part casts none at all
        Assert.True(bridge.Hides(new Vector3(5.5f, 2.4f, 7.52f), sun));
    }

    [Fact]
    public void WhoeverFollowsStandsOnWhatTheirLeaderStandsOn()
    {
        var river = River();
        var body = new NPC { Name = "Lead", GridX = 5, GridY = 6 };
        var follower = new Follower(body, "partner");
        // The leader is on the bridge: so are they
        follower.KeepFooting(river, 2f);
        Assert.Equal(2f, body.Level);
        // The leader surfs under it: so do they
        follower.KeepFooting(river, -0.5f);
        Assert.Null(body.Level);
        follower.KeepFooting(river, 2f);
        Assert.Equal(2f, body.Level);
        // Off the bridge they are on the ground again
        (body.GridX, body.GridY) = (5, 9);
        follower.KeepFooting(river, 2f);
        Assert.Null(body.Level);

        // A height the map itself gave someone is theirs until they have been on a deck
        var raised = new NPC { Name = "Rider", GridX = 2, GridY = 2, Level = 3f };
        var behind = new Follower(raised, "partner");
        behind.KeepFooting(river, 0f);
        Assert.Equal(3f, raised.Level);
        // A map with no decks asks nothing
        var flat = new Map(4, 4);
        behind.KeepFooting(flat, 0f);
        Assert.Equal(3f, raised.Level);
    }

    // ------------------------------------------------------------------ a bridge's legs

    private static List<MapScene.DeckLeg> Legs(Map map)
    {
        var legs = new List<MapScene.DeckLeg>();
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
                MapScene.LegsOf(map, x, y, legs);
        return legs;
    }

    [Fact]
    public void ABridgeOfPlanksStandsOnLegsAndABoardwalkOnNone()
    {
        const float w = MapScene.LegTexels / 32f;
        // Across the river: two legs under the bridge's south edge, on the lines between its three columns, from the
        // water (drawn level with the banks) up to the beam; none under the boardwalk level with the banks, nor under
        // the pier's plank on its bank
        var river = River();
        for (int x = 4; x <= 6; x++)
            foreach (int y in new[] { 6, 7, 12, 13 }) river.SetGroundTile(x, y, TileType.Planks, false);
        river.SetGroundTile(9, 3, TileType.Planks, false);
        var across = Legs(river);
        Assert.Equal(new[]
        {
            new MapScene.DeckLeg(5f - 3f / 32f, 5f + 2f / 32f, 8f, 0f, 2f - MapScene.BeamDepth),
            new MapScene.DeckLeg(6f - 3f / 32f, 6f + 2f / 32f, 8f, 0f, 2f - MapScene.BeamDepth)
        }, across);

        // Along a hollow between two banks (Route 205's footbridge in small): planks two tiles up from row 2 to row 8,
        // the banks at their height north and south of the hollow. Legs beside both edges on every second line between
        // rows, just outside the planks, and none where the bridge meets its banks
        var hollow = new Map(12, 12) { Name = "Hollow", GroundLevel = 0f };
        for (int y = 0; y < 12; y++)
            for (int x = 0; x < 12; x++)
                hollow.SetHeight(x, y, y is < 2 or > 8 ? 2f : 0f);
        for (int y = 2; y <= 8; y++)
            for (int x = 4; x <= 6; x++)
            {
                hollow.SetDeck(x, y, 2f);
                hollow.SetGroundTile(x, y, TileType.Planks, false);
            }
        var along = Legs(hollow);
        Assert.Equal(6, along.Count);
        foreach (int line in new[] { 4, 6, 8 })
        {
            Assert.Contains(new MapScene.DeckLeg(4f - w, 4f, line, 0f, 2f - MapScene.BeamDepth), along);
            Assert.Contains(new MapScene.DeckLeg(7f, 7f + w, line, 0f, 2f - MapScene.BeamDepth), along);
        }
        // Every leg is five whole texels wide and stands on the texel grid
        Assert.All(across.Concat(along), leg =>
        {
            Assert.Equal(MapScene.LegTexels, (leg.X1 - leg.X0) * 32f, 3);
            Assert.Equal(MathF.Round(leg.X0 * 32f), leg.X0 * 32f, 3);
            Assert.True(leg.Top - leg.Foot >= MapScene.LegLeast - MapScene.BeamDepth);
        });

        // A leg stands on the higher of the ground on its two sides: beside a hole a tile deep west of the planks the
        // leg on the line at its south end still stands on the hollow's floor, and the one at its north end too
        hollow.SetHeight(3, 5, -1f);
        Assert.Equal(-1f, Relief.At(hollow, 3.5f, 5.5f));
        var byTheHole = Legs(hollow);
        Assert.Equal(6, byTheHole.Count);
        Assert.Contains(new MapScene.DeckLeg(4f - w, 4f, 6, 0f, 2f - MapScene.BeamDepth), byTheHole);
        hollow.SetHeight(3, 5, 0f);

        // A deck that is no planks has none (a road, a walkway of steel), nor has one in a cave
        for (int y = 2; y <= 8; y++)
            for (int x = 4; x <= 6; x++)
                hollow.SetGroundTile(x, y, TileType.Walkway, false);
        Assert.Empty(Legs(hollow));
    }

    // ------------------------------------------------------------------ the picture's anchor

    private const float Aspect = 16f / 9f;

    // The field's camera over a point of ground at a height, as WorldRenderer.BuildCamera builds it
    private static Camera3D CameraOver(float x, float z, float ground)
    {
        float pitch = Pitch * MathF.PI / 180f;
        var target = new Vector3(x, ground + 0.6f / MathF.Cos(pitch), z);
        var away = new Vector3(0f, MathF.Sin(pitch), MathF.Cos(pitch));
        return new Camera3D(target + away * MapScene.OutdoorDistance, target, Vector3.UnitY, MapScene.OutdoorFovYDeg, CameraProjection.Perspective);
    }

    private static float Across(Camera3D camera, Vector3 point, float anchor) => WorldRenderer.AcrossPicture(camera, Pitch, Aspect, point, anchor);

    // Where true perspective puts a point across the picture, worked out apart from the renderer's own arithmetic
    private static float TrueAcross(Camera3D camera, Vector3 point)
    {
        var view = Matrix4x4.CreateLookAt(camera.Position, camera.Target, camera.Up);
        var lens = Matrix4x4.CreatePerspectiveFieldOfView(camera.FovY * MathF.PI / 180f, Aspect, 1f, 200f);
        var clip = Vector4.Transform(new Vector4(point, 1f), view * lens);
        return clip.X / clip.W;
    }

    [Theory]
    [InlineData(2f)]
    [InlineData(9f)]
    [InlineData(19f)]
    public void ATileUnderThePlayerIsAsWideOnHighGroundAsOnTheLowlands(float height)
    {
        float Width(float ground, float anchor)
        {
            var camera = CameraOver(100f, 100f, ground);
            return Across(camera, new Vector3(101f, ground, 100f), anchor) - Across(camera, new Vector3(100f, ground, 100f), anchor);
        }
        float lowlands = Width(0f, 0f);
        Assert.Equal(lowlands, Width(height, height), 6);
        // Anchored at the lowlands, as it was, the same tile was narrower by the camera's distance over that distance
        // and the height times the pitch's sine: a sixth nine tiles up, more than a quarter on the League's terraces
        float squeezed = Width(height, 0f) / lowlands;
        // (the camera looks at the player's middle, six tenths of a stretched tile over their feet: the ground under
        // it is that much further along the sight line than the camera's distance)
        float depth = MapScene.OutdoorDistance + 0.6f * MathF.Tan(Pitch * MathF.PI / 180f);
        Assert.Equal(depth / (depth + height * MathF.Sin(Pitch * MathF.PI / 180f)), squeezed, 4);
        Assert.True(squeezed < 1f - height * 0.014f, $"{squeezed}");
    }

    [Fact]
    public void WhatStandsUprightIsDrawnStraightAboveTheAnchorsGroundBeneathIt()
    {
        foreach (float ground in new[] { 0f, 4f, 19f })
        {
            var camera = CameraOver(100f, 100f, ground);
            foreach (var (x, z) in new[] { (91f, 96f), (100f, 100f), (108.5f, 104f) })
            {
                float foot = Across(camera, new Vector3(x, ground, z), ground);
                // The anchor's own ground is where true perspective puts it
                Assert.Equal(TrueAcross(camera, new Vector3(x, ground, z)), foot, 5);
                // ...and everything over or under it is drawn straight above or below
                foreach (float y in new[] { ground - 6f, ground - 1f, ground + 0.5f, ground + 3f })
                    Assert.Equal(foot, Across(camera, new Vector3(x, y, z), ground), 5);

                // What is drawn without the programs is moved by hand to the same place: its own true place across the
                // picture (the anchor at its own height) is where the programs draw the point
                foreach (float y in new[] { ground - 2f, ground + 1.5f })
                {
                    float moved = WorldRenderer.Straighten(camera, Pitch, x, y, z, ground);
                    Assert.Equal(Across(camera, new Vector3(x, y, z), ground), Across(camera, new Vector3(moved, y, z), anchor: y), 5);
                }
                // At the anchor's height nothing is moved
                Assert.Equal(x, WorldRenderer.Straighten(camera, Pitch, x, ground, z, ground), 4);
            }
        }
    }

    [Fact]
    public void TheMirrorAndTheCardsShareTheAnchor()
    {
        float sin = MathF.Sin(Pitch * MathF.PI / 180f);
        // On the lowlands the numbers are what they always were, to the bit
        Assert.Equal((-sin, 2f * 3f * sin), Reflections.Straightening(Pitch, plane: 3f));
        Assert.Equal((-sin, 2f * 3f * sin), Reflections.Straightening(Pitch, plane: 3f, ground: 0f));
        Assert.Equal(0f, FieldShaders.CardBase(0f, sin));
        // The reflection of a point at height y is straightened as the point 2·plane − y is: about the same anchor
        var (mirrorSin, mirrorBase) = Reflections.Straightening(Pitch, plane: 3f, ground: 5f);
        float y = 4.25f;
        Assert.Equal((2f * 3f - y) * sin + FieldShaders.CardBase(5f, sin), y * mirrorSin + mirrorBase, 5);
    }
}
