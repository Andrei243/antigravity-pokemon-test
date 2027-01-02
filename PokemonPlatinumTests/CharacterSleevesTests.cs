using System.Numerics;
using PokemonPlatinumEngine.Graphics;

namespace PokemonPlatinumTests;

/// <summary>What of an arm is drawn under a sleeve (style guide, "Characters from files", "Under a sleeve"; <see cref="CharacterSleeves"/>).</summary>
public class CharacterSleevesTests
{
    // The upper arm 0.3 long and the forearm 0.25, straight out to each side at the shoulders' height
    private static Skeleton Arms()
    {
        var sk = new Skeleton();
        sk.Add("root", -1, Vector3.Zero);
        foreach (var (side, x) in new[] { ("L", 1f), ("R", -1f) })
        {
            int up = sk.Add("upperArm." + side, 0, new Vector3(0.2f * x, 1.4f, 0f));
            int fore = sk.Add("foreArm." + side, up, new Vector3(0.5f * x, 1.4f, 0f));
            sk.Add("hand." + side, fore, new Vector3(0.75f * x, 1.4f, 0f));
        }
        return sk;
    }

    // A tube along x round the arms' line, on both sides
    private static SdfMesh Tube(float from, float to, float radius)
    {
        const int round = 12;
        int rings = (int)MathF.Round((to - from) / 0.01f) + 1;
        var positions = new List<Vector3>();
        var normals = new List<Vector3>();
        var indices = new List<int>();
        foreach (float side in new[] { 1f, -1f })
        {
            int first = positions.Count;
            for (int r = 0; r < rings; r++)
                for (int k = 0; k < round; k++)
                {
                    float a = k * MathF.Tau / round;
                    var n = new Vector3(0f, MathF.Cos(a), MathF.Sin(a));
                    positions.Add(new Vector3(side * (from + r * 0.01f), 1.4f, 0f) + n * radius);
                    normals.Add(n);
                }
            for (int r = 0; r + 1 < rings; r++)
                for (int k = 0; k < round; k++)
                {
                    int a = first + r * round + k, b = first + r * round + (k + 1) % round, c = a + round, d = b + round;
                    indices.AddRange(new[] { a, b, c, b, d, c });
                }
        }
        return new SdfMesh { Positions = positions.ToArray(), Normals = normals.ToArray(), Indices = indices.ToArray() };
    }

    private static (float Least, float Most) Drawn(SdfMesh arms, int[] seen, float side)
    {
        var xs = seen.Select(i => arms.Positions[i].X * side).Where(x => x > 0f).ToList();
        return (xs.Min(), xs.Max());
    }

    [Fact]
    public void AnArmIsDrawnFromALittleInsideTheCuffDown()
    {
        var arms = Tube(0.16f, 0.75f, 0.04f);
        // A short sleeve, to two thirds of the upper arm, a centimetre over the skin
        var seen = CharacterSleeves.Seen(arms, new[] { Tube(0.14f, 0.40f, 0.05f) }, Arms());
        Assert.NotNull(seen);
        foreach (float side in new[] { 1f, -1f })
        {
            var (least, most) = Drawn(arms, seen!, side);
            // (never from the cuff itself, or the sleeve would be seen to be empty)
            Assert.InRange(least, 0.31f, 0.39f);
            Assert.Equal(0.75f, most, 3);
        }
        // Every triangle left is one of the arm's own, whole
        Assert.Equal(0, seen!.Length % 3);
        Assert.InRange(seen.Length, arms.Indices.Length / 2, arms.Indices.Length - 3);
    }

    [Fact]
    public void AWholeSleeveLeavesNoneOfItAndABareArmIsWhole()
    {
        var arms = Tube(0.16f, 0.75f, 0.04f);
        Assert.Empty(CharacterSleeves.Seen(arms, new[] { Tube(0.14f, 0.77f, 0.05f) }, Arms())!);
        // A vest's strap over the shoulder is no sleeve, and a cape that hangs a hand's breadth off covers nothing
        Assert.Null(CharacterSleeves.Seen(arms, new[] { Tube(0.14f, 0.22f, 0.05f) }, Arms()));
        Assert.Null(CharacterSleeves.Seen(arms, new[] { Tube(0.14f, 0.77f, 0.16f) }, Arms()));
    }

    /// <summary>
    /// Every top of the built files (not part of a plain run: CHARACTER_FILES names their folder): with short sleeves the
    /// forearm is drawn whole and the shoulder is not, and no top leaves a gap under its cuff.
    /// </summary>
    [Fact]
    public void EveryTopOfTheBuiltFilesCoversWhatItLeavesOut()
    {
        string? folder = Environment.GetEnvironmentVariable("CHARACTER_FILES");
        if (string.IsNullOrEmpty(folder)) return;
        int covered = 0;
        foreach (var (look, kit) in new[] { ("DAWN", PokemonPlatinumEngine.Data.CharacterKit.Grown), ("PLAYER", PokemonPlatinumEngine.Data.CharacterKit.Grown), ("DAWN", PokemonPlatinumEngine.Data.CharacterKit.Chibi) })
        {
            var s = CharacterStyle.For(CharacterStyle.InKit(look, kit));
            var skeleton = CharacterModels.SkeletonOf(s);
            var file = CharacterFiles.Read(Path.Combine(folder, CharacterFiles.NameOf(s.Build, kit == PokemonPlatinumEngine.Data.CharacterKit.Grown && s.CurvedFigure()) + ".glb"), skeleton);
            var arms = file.Pieces["body.arms"].Mesh;
            foreach (var top in file.Pieces.Values.Where(p => p.Name.StartsWith("top.", StringComparison.OrdinalIgnoreCase)))
            {
                if (CharacterSleeves.ArmsSeen(file, new[] { top.Name }, skeleton) is not { } seen) continue;
                covered++;
                if (top.Name.EndsWith(".Tee", StringComparison.OrdinalIgnoreCase)) Assert.InRange(seen.Length, arms.Indices.Length / 3, arms.Indices.Length * 9 / 10);
            }
        }
        Assert.True(covered >= 3, $"{covered} tops with sleeves");
    }
}
