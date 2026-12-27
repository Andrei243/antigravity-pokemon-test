using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// The second sitting of Carpathia's caves and ridge (plan 46 · CP21 and CP22): Salina Ocnei's boat, lift and wheel as
/// functions of time, salt and ice as covers and as a cave's own air, what stands in the two caves, and the pony's tack.
/// </summary>
public class SaltMineTests
{
    private static OpenMap Land() => OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Carpathia)!).Single();

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void TheBoatLeavesOneShoreAndComesToTheOtherWithNoJump(bool west)
    {
        var (from, to) = west ? (SaltMine.East, SaltMine.West) : (SaltMine.West, SaltMine.East);
        var first = SaltMine.Crossing(0f, west);
        var last = SaltMine.Crossing(SaltMine.CrossSeconds, west);
        Assert.Equal(from, (first.X, first.Z));
        Assert.Equal(to.X, last.X, 6);
        Assert.Equal(to.Z, last.Z, 6);
        // It begins and ends as it lies moored at either shore
        foreach (var (yaw, moored) in new[] { (first.Yaw, SaltMine.Moored(!west).Yaw), (last.Yaw, SaltMine.Moored(west).Yaw) })
            Assert.Equal(0, Math.IEEERemainder(yaw - moored, Math.Tau), 6);
        var before = first;
        for (float t = 0.05f; t <= SaltMine.CrossSeconds; t += 0.05f)
        {
            var now = SaltMine.Crossing(t, west);
            double moved = Math.Sqrt((now.X - before.X) * (now.X - before.X) + (now.Z - before.Z) * (now.Z - before.Z));
            Assert.True(moved < 0.05 * 3.4, $"{t}: {moved / 0.05:0.0} m/s");
            Assert.True(Math.Abs(now.Yaw - before.Yaw) < 0.12, $"{t}: turned {now.Yaw - before.Yaw}");
            Assert.InRange(now.Stroke, 0, 1);
            before = now;
        }
    }

    [Fact]
    public void TheLiftClimbsHalfwayAndJams()
    {
        Assert.Equal(SaltMine.CageFoot, SaltMine.Cage(0f));
        double before = SaltMine.CageFoot;
        for (float t = 0.1f; t < SaltMine.ClimbSeconds; t += 0.1f)
        {
            double now = SaltMine.Cage(t);
            Assert.True(now >= before && now - before < 0.25, $"{t}: {before} to {now}");
            before = now;
        }
        Assert.Equal(SaltMine.CageStuck, SaltMine.Cage(SaltMine.LiftSeconds), 2);
        Assert.InRange((SaltMine.CageStuck - SaltMine.CageFoot) / (SaltMine.ShaftTop - SaltMine.CageFoot), 0.4, 0.6);
    }

    [Fact]
    public void EveryPieceIsHeardWithinItsOwnTime()
    {
        foreach (var piece in new[] { SetPiece.BoatWest, SetPiece.BoatEast, SetPiece.MineLift })
        {
            var cues = SetPieces.Cues(piece, 0).ToList();
            Assert.NotEmpty(cues);
            Assert.All(cues, c => Assert.InRange(c.At, 0f, SetPieces.Length(piece, 0)));
            Assert.All(cues, c => Assert.Contains(c.Sound, SoundBank.Names));
        }
        Assert.Equal(SaltMine.Strokes, SetPieces.Cues(SetPiece.BoatWest, 0).Count());
    }

    [Fact]
    public void TheBoatCrossesTheSaltLakeAndTheLiftAndTheWheelStandInTheHall()
    {
        var land = Land();
        for (float t = 6f; t < 14f; t += 0.5f)
        {
            var (x, z, _, _) = SaltMine.Crossing(t, west: true);
            Assert.Equal(SaltMine.Water, land.Ground.WaterAt(x, z)!.Value, 2);
        }
        foreach (string marker in new[] { "boat_east", "boat_west", "mine_lift", "mine_wheel" })
            Assert.Equal(SaltMine.Area, land.AreaAt(land.Markers.Single(m => m.Name == marker).Pos)?.Key);
        OpenMonument The(OpenMonumentKind kind) => land.Monuments.Single(m => m.Kind == kind && m.Place == SaltMine.Area);
        static (double X, double Z) Middle(OpenMonument m) => ((m.Box.Min.X + m.Box.Max.X) / 2000.0, (m.Box.Min.Z + m.Box.Max.Z) / 2000.0);
        Assert.Equal(SaltMine.Lift, Middle(The(OpenMonumentKind.LiftShaft)));
        Assert.Equal((SaltMine.Wheel.X, SaltMine.Wheel.Z), Middle(The(OpenMonumentKind.WheelStand)));
        // The stand's bearings are at the wheel's axle, a hand under its box's top
        Assert.Equal(SaltMine.Wheel.Y, The(OpenMonumentKind.WheelStand).Box.Max.Y / 1000.0 - 0.35, 2);
    }

    [Fact]
    public void TheMineIsSaltUnderfootAndTheIceCaveIceAndBothACavesGroundToABattle()
    {
        var land = Land();
        OpenCover? Under(double x, double y, double z) => land.Ground.CoverUnder(x, z, y + 0.6, y - 1.0);
        Assert.Equal(OpenCover.Salt, Under(-694, 64, -274));
        Assert.Equal(OpenCover.Ice, Under(-944, 34, -340));
        // The village's lane outside is no salt, nor the foundry's floor
        Assert.NotEqual(OpenCover.Salt, Under(-697, 64, -182));
        Assert.Equal(OpenCover.CaveFloor, Under(-770, 64, -316));
        foreach (var cover in new[] { OpenCover.Salt, OpenCover.Ice })
        {
            Assert.Equal(BattleTerrain.Cave, OpenBattleGround.TerrainOf(cover, false));
            var (baseColour, patch, _, _) = OpenCoverArt.ColoursOf(cover);
            foreach (var c in new[] { baseColour, patch }) Assert.True(c.R < 200 && c.G < 200 && c.B < 212, $"{cover} is near white");
        }
    }

    [Fact]
    public void ACavesOwnAirIsSeenOnlyUnderItsRock()
    {
        var open = OpenLook.Open(12f);
        foreach (string light in new[] { OpenLook.Salt, OpenLook.Ice })
        {
            Assert.True(OpenLook.IsMood(light));
            Assert.Equal(open, OpenLook.InMood(open, light, 1f));
            Assert.Equal(open, OpenLook.UnderRock(open, 0f, light, 1f));
            var under = OpenLook.UnderRock(open, 1f, light, 1f);
            Assert.True(Vector3.Distance(under.Light.SkyAmbient, OpenLook.CaveAirOf(light)!.Value.Sky) < 1e-4f);
            Assert.Equal(1f, under.LampGlow, 3);
            Assert.Equal(OpenLook.LampColour, OpenLook.LampOf(light, 0f));
        }
        // Any other cave is the cave rig's, as it was
        Assert.Equal(OpenLook.UnderRock(open, 1f), OpenLook.UnderRock(open, 1f, null, 0f));
        Assert.Equal(OpenLook.LampColour, OpenLook.LampOf(null, 1f));
    }

    [Fact]
    public void TheIceKeepsOffTheSledgesWay()
    {
        var solids = Land().Solids.Where(s => s.Name.Contains("ice")).ToList();
        Assert.NotEmpty(solids);
        foreach (var gate in SledgeRide.Gates.Where(g => g.Y < 35))
            for (double t = -1; t <= 1; t += 0.25)
            {
                double x = gate.X - gate.WayZ * gate.Half * t, z = gate.Z + gate.WayX * gate.Half * t;
                Assert.DoesNotContain(solids, s => x * 1000 > s.Min.X && x * 1000 < s.Max.X && z * 1000 > s.Min.Z && z * 1000 < s.Max.Z);
            }
    }

    [Fact]
    public void ThePonyAloneWearsTackCutFromItsOwnCoat()
    {
        Assert.True(MountTack.Wears("Hutulmare"));
        Assert.False(MountTack.Wears("Koraidon-Sprinting-Build"));
        var model = PokemonModels.Get("Hutulmare");
        var seat = MountLooks.SeatOf(model);
        var cloth = MountTack.Cloth(model.Mesh, seat);
        Assert.InRange(cloth.Mesh.TriangleCount, 100, 21845);
        Assert.Equal(cloth.Mesh.VertexCount, cloth.Shell.VertexCount);
        // Nothing of it further from the coat's own box than it stands off
        float side = model.Mesh.Positions.Max(p => MathF.Abs(p.X));
        Assert.All(cloth.Mesh.Positions, p => Assert.True(MathF.Abs(p.X) < side + 0.03f && p.Y < seat.Rest.Y + 0.08f));
    }
}
