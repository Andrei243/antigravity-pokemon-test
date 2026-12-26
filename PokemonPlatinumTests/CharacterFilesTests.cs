using System;
using System.IO;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Graphics;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>Characters read from files made in Blender (plan 47, route b; style guide, "Characters from files").</summary>
public class CharacterFilesTests
{
    private static string FramesPath => Path.Combine(Repository.Root, "tools", "BlenderAnim", "blender", "people_frames.json");

    [Fact]
    public void TheFramesBlenderBuildsOnAreTheEnginesOwn()
    {
        string made = CharacterModels.FramesJson();
        string? old = File.Exists(FramesPath) ? File.ReadAllText(FramesPath).Replace("\r\n", "\n") : null;
        if (old == made) return;
        if (Golden.GoldenFile.Accepting)
        {
            File.WriteAllText(FramesPath, made);
            return;
        }
        Assert.Fail($"{FramesPath} is not the frames the engine has today: run with GOLDEN=accept, then build the characters' files again.");
    }

    [Fact]
    public void AZoneIsFilledWithItsColour()
    {
        var palette = (Primary: new Color(200, 40, 40, 255), Accent: new Color(40, 200, 40, 255), Stripe: new Color(40, 40, 200, 255), Third: new Color(90, 80, 70, 255));
        Assert.Equal(palette.Primary, CharacterFiles.Fill(new Vector3(1, 0, 0), palette));
        Assert.Equal(palette.Accent, CharacterFiles.Fill(new Vector3(0, 1, 0), palette));
        Assert.Equal(new Color(250, 250, 252, 255), CharacterFiles.Fill(new Vector3(0, 0, 1), palette));
        Assert.Equal(new Color(34, 26, 40, 255), CharacterFiles.Fill(new Vector3(0, 0, 0), palette));
        // Two channels full together are the paired zones: the stripe, the primary's shade, the third colour
        Assert.Equal(palette.Stripe, CharacterFiles.Fill(new Vector3(0, 1, 1), palette));
        Assert.Equal(MeshBuilder.Scale(palette.Primary, 0.72f), CharacterFiles.Fill(new Vector3(1, 1, 0), palette));
        Assert.Equal(palette.Third, CharacterFiles.Fill(new Vector3(1, 0, 1), palette));
        // Half way between the primary and the stripe is half of each
        var half = CharacterFiles.Fill(new Vector3(0.5f, 0.5f, 0.5f), palette);
        Assert.InRange(half.R, 119, 121);
        Assert.InRange(half.B, 119, 121);
        // A fifth of the way from the primary into the stripe is a fifth of the stripe, never the shade
        var fifth = CharacterFiles.Fill(new Vector3(0.8f, 0.2f, 0.2f), palette);
        Assert.InRange(fifth.R, 167, 169);
        Assert.InRange(fifth.B, 71, 73);
        // And a fifth of the way into the shade is the shade's
        Assert.InRange(CharacterFiles.Fill(new Vector3(1f, 0.2f, 0f), palette).R, 188, 190);
    }

    [Fact]
    public void AStripeIsThePrimaryColourOnALookWithoutStripes()
    {
        var plain = new CharacterStyle { Stripes = false };
        var striped = new CharacterStyle { Stripes = true };
        Assert.Equal(plain.Top, CharacterFiles.Palette("top", plain).Stripe);
        Assert.Equal(striped.Accent, CharacterFiles.Palette("top", striped).Stripe);
    }

    [Fact]
    public void EveryLookAsksForPiecesInTheSlotsTheFormatHas()
    {
        string[] slots = { "body", "hair", "face", "hat", "top", "bottoms", "shoes", "bag", "extra", "held" };
        foreach (string name in PokemonPlatinumEngine.Data.CharacterStyles.Default.Names)
        {
            var (body, clothes, held) = CharacterFiles.Wanted(CharacterStyle.For(name));
            foreach (string piece in body.Concat(clothes).Concat(held))
                Assert.Contains(piece.Split('.')[0], slots);
        }
        foreach (string piece in CharacterFiles.EveryFacePiece()) Assert.StartsWith("face.", piece);
    }

    [Fact]
    public void WithNoFileALookIsSculptedAsBefore()
    {
        // The tests' folders hold no characters: the reader answers with nothing and the kits sculpt
        var skeleton = new Skeleton();
        Assert.Null(CharacterFiles.For(BodyBuild.Kid, false, skeleton));
    }

    [Fact]
    public void APieceIsReadOntoTheEnginesBonesByName()
    {
        // A triangle skinned to "head" and "hair", in a file whose joints come in another order than the engine's
        var asset = new GltfAsset();
        asset.Nodes.Add(new GltfNode { Name = "hair" });
        asset.Nodes.Add(new GltfNode { Name = "head" });
        asset.Nodes.Add(new GltfNode { Name = "hat.Cap", Mesh = 0, Skin = 0 });
        asset.Nodes[2].Extras["colours"] = "zones";
        asset.Nodes[2].Extras["tint"] = "hat";
        asset.Nodes[2].Extras["hides"] = "hair.top, torso";
        asset.Skins.Add(new GltfSkin { Joints = new[] { 0, 1 } });
        var mesh = new GltfMesh();
        mesh.Primitives.Add(new GltfPrimitive
        {
            Positions = new[] { new Vector3(0, 1, 0), new Vector3(0.1f, 1, 0), new Vector3(0, 1.1f, 0) },
            Normals = new[] { Vector3.UnitZ, Vector3.UnitZ, Vector3.UnitZ },
            Colors = new[] { new Vector4(1, 0, 0, 1), new Vector4(0, 1, 0, 1), new Vector4(0, 0, 1, 1) },
            Joints = new[] { 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0 },
            Weights = new[] { 0.25f, 0.75f, 0, 0, 1f, 0, 0, 0, 1f, 0, 0, 0 },
            Indices = new[] { 0, 1, 2 }
        });
        asset.Meshes.Add(mesh);
        asset.Order = new[] { 0, 1, 2 };

        var skeleton = new Skeleton();
        skeleton.Add("root", -1, Vector3.Zero);
        skeleton.Add("head", 0, Vector3.UnitY);
        skeleton.Add("hair", 1, Vector3.UnitY);
        var file = CharacterFiles.Read(asset, skeleton);
        var piece = file.Pieces["hat.Cap"];
        Assert.True(piece.Zones);
        Assert.Equal("hat", piece.Tint);
        Assert.Equal(new[] { "hair.top", "torso" }, piece.Hides);
        Assert.Equal(0.25f, piece.Mesh.WeightOf(0, 2), 3);
        Assert.Equal(0.75f, piece.Mesh.WeightOf(0, 1), 3);
        Assert.Equal(1f, piece.Mesh.WeightOf(1, 1), 3);

        var style = new CharacterStyle { HatColor = new Color(10, 20, 30, 255), HatBand = new Color(200, 210, 220, 255) };
        var made = CharacterFiles.Assemble(file, new[] { "hat.Cap", "hat.Missing?" }, style)!;
        Assert.Equal(style.HatColor, made.Colors[0]);
        Assert.Equal(style.HatBand, made.Colors[1]);
        Assert.Equal(new[] { "body.torso", "hair.top" }, CharacterFiles.HiddenBy(file, new[] { "hat.Cap" }).OrderBy(n => n).ToArray());
    }

    [Fact]
    public void ACutUnderAHatIsThePlainCutWhereTheFileHasNoneOfItsOwn()
    {
        var file = new CharacterFile();
        file.Pieces["hair.Afro"] = new CharacterPiece { Name = "hair.Afro" };
        file.Pieces["hair.Short"] = new CharacterPiece { Name = "hair.Short" };
        file.Pieces["hair.Short.hat"] = new CharacterPiece { Name = "hair.Short.hat" };
        Assert.Equal("hair.Afro", CharacterFiles.Find(file, "hair.Afro.hat")!.Name);
        Assert.Equal("hair.Short.hat", CharacterFiles.Find(file, "hair.Short.hat")!.Name);
        Assert.Null(CharacterFiles.Find(file, "hair.Long.hat"));
        // A hat that leaves the crown bare leaves the cut as it is
        Assert.Contains("hair.Long", CharacterFiles.Wanted(new CharacterStyle { Hair = HairCut.Long, Hat = Headwear.Bow }).Body);
        Assert.Contains("hair.Long.hat", CharacterFiles.Wanted(new CharacterStyle { Hair = HairCut.Long, Hat = Headwear.Beret }).Body);
    }

    [Fact]
    public void AFaceIsItsEyesBrowsAndMouthForThePose()
    {
        Assert.Equal(new[] { "face.eyes.open", "face.brows.Happy", "face.mouth.Happy" }, CharacterFiles.FacePieces(Expression.Happy, false, false));
        Assert.Equal(new[] { "face.eyes.shut", "face.lashes.shut", "face.brows.Sad", "face.mouth.open" }, CharacterFiles.FacePieces(Expression.Sad, true, true, lashes: true));
        Assert.Contains("face.eyes.wide", CharacterFiles.FacePieces(Expression.Surprised, false, false));
        // 3 eyes, 3 lashes, 5 brows, 5 mouths and the open mouth
        Assert.Equal(17, CharacterFiles.EveryFacePiece().Count());
    }

    [Fact]
    public void ALookMissingAPieceIsNamedSoItIsSculptedInstead()
    {
        var file = new CharacterFile();
        foreach (string name in CharacterFiles.EveryFacePiece().Concat(CharacterFiles.BodyParts.Select(p => "body." + p))
                     .Concat(new[] { "hair.Short", "top.Shirt", "bottoms.Trousers", "shoes.Shoes" }))
            file.Pieces[name] = new CharacterPiece { Name = name };
        Assert.Empty(CharacterFiles.Missing(file, new CharacterStyle()));
        Assert.Equal(new[] { "hat.Fedora", "top.Coat", "extra.Scarf" }, CharacterFiles.Missing(file, new CharacterStyle { Hat = Headwear.Fedora, Coat = true, Scarf = true }));
    }

    // ------------------------------------------------------------------ the wardrobe (plan 47 · WD2)

    private static readonly string[] Players = { "PLAYER", "DAWN" };

    /// <summary>The pieces the two Blender scripts write, each with the body's parts it hides.</summary>
    private static System.Collections.Generic.Dictionary<string, string[]> PiecesOf(string script)
    {
        string text = File.ReadAllText(Path.Combine(Repository.Root, "tools", "BlenderAnim", "blender", "sculpts", script));
        var pieces = new System.Collections.Generic.Dictionary<string, string[]>();
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(text, "^ *piece\\(\"([^\"]+)\", *\"[^\"]*\"(?:, *\"([^\"]*)\")?", System.Text.RegularExpressions.RegexOptions.Multiline))
            pieces[m.Groups[1].Value] = m.Groups[2].Value.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        // The hats are written in a loop over their list
        string hats = System.Text.RegularExpressions.Regex.Match(text, "^HATS = \\[(.*)\\]", System.Text.RegularExpressions.RegexOptions.Multiline).Groups[1].Value;
        foreach (string hat in hats.Split(',')) pieces["hat." + hat.Trim().Trim('"')] = Array.Empty<string>();
        return pieces;
    }

    [Fact]
    public void EveryGarmentIsAPieceBothScriptsMake()
    {
        foreach (string script in new[] { "people_chibi.py", "people_grown.py" })
        {
            var made = PiecesOf(script);
            foreach (var g in PokemonPlatinumEngine.Data.ClothingDatabase.All.Concat(Proposed))
                if (CharacterFiles.PieceOf(g) is { } piece) Assert.True(made.ContainsKey(piece), $"{script} makes no {piece} for {g.Id}");
                else Assert.True(g.IsNothing, g.Id);
            // And everything else an outfit on either player may ask for
            foreach (string look in Players)
                foreach (var g in PokemonPlatinumEngine.Data.ClothingDatabase.All.Concat(Proposed))
                    foreach (string piece in CharacterFiles.Wanted(Worn(look, g.Id)).Clothes)
                        Assert.True(made.ContainsKey(piece.TrimEnd('?')), $"{script} makes no {piece} for {look} in {g.Id}");
            foreach (var (piece, hides) in made)
                foreach (string part in hides) Assert.True(CharacterFiles.BodyParts.Contains(part), $"{script}: {piece} hides {part}, which is no part of the body");
        }
    }

    [Fact]
    public void ATieHangsFromAShirtAndNeverUnderAScarfOrThroughAJacket()
    {
        foreach (string script in new[] { "people_chibi.py", "people_grown.py" })
            Assert.All(new[] { "hat.FlatCap", "extra.Tie" }, piece => Assert.True(PiecesOf(script).ContainsKey(piece), $"{script} makes no {piece}"));
        foreach (string look in Players)
        {
            // In place of the collar, on the shirt or the short-sleeved one; the boy's jacket is put off for it
            var shirt = Worn(look, "spring_term_shirt");
            Assert.False(shirt.Jacket);
            var pieces = CharacterFiles.Wanted(shirt).Clothes;
            Assert.Contains("top.Shirt", pieces);
            Assert.Contains("extra.Tie", pieces);
            Assert.DoesNotContain("extra.Collar?", pieces);
            Assert.Contains("top.Tee", CharacterFiles.Wanted(Worn(look, "summer_term_shirt")).Clothes);
            // Another top puts it away again, and the look's own is as it was
            Assert.DoesNotContain("extra.Tie", CharacterFiles.Wanted(Worn(look, "regatta_shirt")).Clothes);
            Assert.False(CharacterStyle.For(look).Tie);
            // Every cut has its own piece under a flat cap: it covers the crown
            Assert.Contains("hat.FlatCap", CharacterFiles.Wanted(Worn(look, "peat_cap")).Clothes);
            Assert.True(CharacterFiles.CoversCrown(Headwear.FlatCap));
        }
        Assert.DoesNotContain("extra.Tie", CharacterFiles.Wanted(new CharacterStyle { Tie = true, Scarf = true }).Clothes);
    }

    [Theory]
    [InlineData("PLAYER", CharacterKitOf.Chibi)]
    [InlineData("DAWN", CharacterKitOf.Chibi)]
    [InlineData("PLAYER", CharacterKitOf.Grown)]
    [InlineData("DAWN", CharacterKitOf.Grown)]
    public void TheKitsHangATieDownTheMiddleOfTheShirtsFront(string look, CharacterKitOf kit)
    {
        string type = CharacterStyle.InKit(PokemonPlatinumEngine.Core.Outfit.Dress(look, PokemonPlatinumEngine.Core.Outfit.Own with { Top = "spring_term_shirt", Bag = "no_bag" }),
            kit == CharacterKitOf.Grown ? PokemonPlatinumEngine.Data.CharacterKit.Grown : PokemonPlatinumEngine.Data.CharacterKit.Chibi);
        var rig = CharacterModels.Build(type);
        var mesh = rig.Clothes!;
        static bool Near(Color a, Color b) => Math.Abs(a.R - b.R) + Math.Abs(a.G - b.G) + Math.Abs(a.B - b.B) < 40;
        var tie = Enumerable.Range(0, mesh.VertexCount).Where(v => Near(mesh.Colors[v], rig.Style.Accent)).Select(v => mesh.Positions[v]).ToList();
        Assert.True(tie.Count > 60, $"{type}: only {tie.Count} vertices of the tie show");
        Assert.All(tie, p => Assert.True(MathF.Abs(p.X) < 0.04f && p.Z > 0.05f, $"{type}: a point of the tie at {p}"));
        // One length from the collar to near the hem, seen all the way: no stretch of it sinks into the shirt
        float high = tie.Max(p => p.Y), low = tie.Min(p => p.Y);
        Assert.True(high - low > 0.1f, $"{type}: a tie {high - low:0.000} long");
        for (float y = low + 0.01f; y < high - 0.01f; y += 0.012f)
            Assert.True(tie.Any(p => MathF.Abs(p.Y - y) < 0.009f), $"{type}: the tie is lost in the shirt at {y:0.000}");
    }

    [Theory]
    [InlineData("snowpoint_hoodie", "top.Hoodie,extra.Hood,extra.Cords")]
    [InlineData("coronet_parka", "top.ShortCoat,extra.Hood,extra.Zip")]
    [InlineData("noir_jacket", "top.ShortCoat,extra.Collar?,extra.ShortButtons")]
    [InlineData("contest_coat", "top.Coat,extra.Collar?,extra.Buttons")]
    [InlineData("pine_vest", "top.Shirt,extra.Collar?,extra.Vest")]
    [InlineData("maple_robe", "top.Robe,extra.Collar?")]
    [InlineData("fuchsia_jacket", "top.Jacket,extra.Collar?")]
    [InlineData("marsh_boots", "shoes.Boots")]
    public void ANewShapeIsTheSamePiecesOnBothPlayers(string id, string expected)
    {
        var garment = PokemonPlatinumEngine.Data.ClothingDatabase.Get(id)!;
        foreach (string look in Players)
        {
            var worn = Worn(look, id);
            var clothes = CharacterFiles.Wanted(worn).Clothes;
            foreach (string piece in expected.Split(',')) Assert.Contains(piece, clothes);
            if (garment.Slot == PokemonPlatinumEngine.Core.ClothingSlot.Top)
            {
                // One top, one thing at its neck, and nothing of the look's own on it: no jacket, no other coat's buttons
                Assert.Single(clothes, p => p.StartsWith("top."));
                Assert.Single(clothes, p => p is "extra.Collar?" or "extra.Hood" or "extra.Scarf" or "extra.Tie");
                Assert.Equal(garment.Jacket, worn.Jacket);
                foreach (string piece in new[] { "extra.Buttons", "extra.ShortButtons", "extra.Zip", "extra.Cords", "extra.Front?", "extra.Vest" })
                    if (!expected.Contains(piece)) Assert.DoesNotContain(piece, clothes);
            }
            // Boots are worn in place of the shoes; another pair, or another top, puts the shape away again
            Assert.Equal(garment.Boots ? 0 : 1, clothes.Count(p => p == "shoes.Shoes"));
            var plain = Worn(look, id, garment.Boots ? "red_sneakers" : "sunny_tee");
            Assert.False(plain.Boots || plain.Hood || plain.ShortCoat || plain.Robe || plain.Vest != null);
        }
    }

    [Fact]
    public void AVestIsTheGarmentsColourOverAShirtInItsAccent()
    {
        var garment = PokemonPlatinumEngine.Data.ClothingDatabase.Get("pine_vest")!;
        var (r, g, b) = PokemonPlatinumEngine.Data.Garment.Rgb(garment.Color!);
        var (r2, g2, b2) = PokemonPlatinumEngine.Data.Garment.Rgb(garment.Accent!);
        var worn = Worn("PLAYER", "pine_vest");
        Assert.Equal(new Color(r, g, b, (byte)255), worn.Vest);
        Assert.Equal(new Color(r2, g2, b2, (byte)255), worn.Top);
    }

    /// <summary>
    /// What the sculpting kits make of a hood and of a pair of boots: the hood's roll and pouch stand out behind the
    /// shoulders and are no part of the head; a shaft goes round the leg to between the ankle and the knee, on the shin.
    /// </summary>
    [Theory]
    [InlineData("PLAYER", CharacterKitOf.Chibi)]
    [InlineData("DAWN", CharacterKitOf.Chibi)]
    [InlineData("PLAYER", CharacterKitOf.Grown)]
    [InlineData("DAWN", CharacterKitOf.Grown)]
    public void TheKitsLayAHoodBehindTheNeckAndABootsShaftOnTheShin(string look, CharacterKitOf kit)
    {
        CharacterRig Rig(string top, string shoes) => CharacterModels.Build(CharacterStyle.InKit(PokemonPlatinumEngine.Core.Outfit.Dress(look,
                PokemonPlatinumEngine.Core.Outfit.Own with { Top = top, Shoes = shoes, Bag = "no_bag" }),
            kit == CharacterKitOf.Grown ? PokemonPlatinumEngine.Data.CharacterKit.Grown : PokemonPlatinumEngine.Data.CharacterKit.Chibi));
        var plain = Rig("cable_jumper", "red_sneakers");
        var rig = Rig("snowpoint_hoodie", "marsh_boots");
        static float Behind(CharacterRig r)
        {
            float low = r.Skeleton[HumanBones.Spine].Joint.Y, neck = r.Skeleton[HumanBones.UpperArmL].Joint.Y;
            return r.Clothes!.Positions.Where(p => p.Y > (low + neck) / 2f && MathF.Abs(p.X) < 0.06f).Min(p => p.Z);
        }
        Assert.True(Behind(rig) < Behind(plain) - 0.015f, $"the hood stands {Behind(plain) - Behind(rig):0.000} behind a jumper's back");
        var mesh = rig.Clothes!;
        static bool Near(Color a, Color b) => Math.Abs(a.R - b.R) + Math.Abs(a.G - b.G) + Math.Abs(a.B - b.B) < 40;
        float knee = rig.Skeleton[HumanBones.ShinL].Joint.Y, ankle = rig.Skeleton[HumanBones.FootL].Joint.Y;
        var shaft = Enumerable.Range(0, mesh.VertexCount).Where(v => mesh.Positions[v].Y < knee && Near(mesh.Colors[v], rig.Style.Shoes)).ToList();
        Assert.True(shaft.Count > 200, $"only {shaft.Count} vertices of the shafts show");
        Assert.All(shaft, v => Assert.True(mesh.WeightOf(v, HumanBones.ShinL) + mesh.WeightOf(v, HumanBones.ShinR) > 0.95f));
        Assert.True(shaft.Max(v => mesh.Positions[v].Y) > ankle + 0.6f * (knee - ankle));
        Assert.True(mesh.Positions.Min(p => p.Y) > -0.001f);
    }

    private static System.Collections.Generic.IEnumerable<PokemonPlatinumEngine.Data.Garment> Proposed => PokemonPlatinumEngine.Data.ClothingDatabase.Proposed.Values.SelectMany(p => p);

    [Theory]
    [InlineData("coronet_satchel", "bag.Shoulder")]
    [InlineData("neon_waist_bag", "bag.Waist")]
    [InlineData("woven_tote", "bag.Tote")]
    [InlineData("blue_backpack", "bag.Bag")]
    [InlineData("castelia_satchel", "bag.Bag")]
    [InlineData("no_bag", null)]
    public void ABagIsOnePieceOnBothPlayersWithItsStrapInTheAccent(string id, string? expected)
    {
        var garment = PokemonPlatinumEngine.Data.ClothingDatabase.Get(id)!;
        foreach (string look in Players)
        {
            var worn = Worn(look, id);
            Assert.Equal(expected == null ? System.Array.Empty<string>() : new[] { expected }, CharacterFiles.Wanted(worn).Clothes.Where(p => p.StartsWith("bag.")));
            // A backpack's row may name an accent, but wears none
            Assert.Equal(expected is null or "bag.Bag", worn.BagTrim == null);
            if (worn.BagTrim is not { } trim) continue;
            var (r, g, b) = PokemonPlatinumEngine.Data.Garment.Rgb(garment.Accent!);
            Assert.Equal(new Color(r, g, b, (byte)255), trim);
            Assert.Equal(trim, CharacterFiles.Palette("bag", worn).Accent);
        }
    }

    [Theory]
    [InlineData("cable_jumper", "bottoms.LongSkirt")]
    [InlineData("snowpoint_hoodie", "bottoms.LongSkirt")]
    [InlineData("coronet_parka", "bottoms.UnderLongSkirt")]
    [InlineData("winter_coat", "bottoms.UnderLongSkirt")]
    [InlineData("contest_coat", "bottoms.UnderLongSkirt")]
    [InlineData("maple_robe", null)]
    public void ALongSkirtShowsUnderEveryTopButARobe(string top, string? expected)
    {
        // (what shows under a coat is asked for by two garments together, so by no one row)
        if (expected != null) Assert.All(new[] { "people_chibi.py", "people_grown.py" }, script => Assert.Contains(expected, PiecesOf(script).Keys));
        foreach (string look in Players)
        {
            var worn = Worn(look, top, "tide_long_skirt");
            Assert.True(worn.Skirt && worn.LongSkirt && !worn.Shorts);
            Assert.Equal(expected == null ? System.Array.Empty<string>() : new[] { expected }, CharacterFiles.Wanted(worn).Clothes.Where(p => p.StartsWith("bottoms.")));
            Assert.False(Worn(look, "tide_long_skirt", "navy_skirt").LongSkirt);
            Assert.False(Worn(look, "tide_long_skirt", "denim_jeans").Skirt);
        }
    }

    /// <summary>
    /// What the sculpting kits make of them: a bag's strap goes over the shoulder on the other side and its bag hangs at the left
    /// hip; a waist bag stands out in front of the waist; a tote is on its own shoulder's side alone; a long skirt goes to the ankles.
    /// </summary>
    [Theory]
    [InlineData("PLAYER", CharacterKitOf.Chibi)]
    [InlineData("DAWN", CharacterKitOf.Chibi)]
    [InlineData("PLAYER", CharacterKitOf.Grown)]
    [InlineData("DAWN", CharacterKitOf.Grown)]
    public void TheKitsHangEachBagInItsPlaceAndDropTheLongSkirtToTheAnkles(string look, CharacterKitOf kit)
    {
        CharacterRig Rig(string bag, string bottoms) => CharacterModels.Build(CharacterStyle.InKit(PokemonPlatinumEngine.Core.Outfit.Dress(look,
                PokemonPlatinumEngine.Core.Outfit.Own with { Top = "cable_jumper", Bottoms = bottoms, Bag = bag }),
            kit == CharacterKitOf.Grown ? PokemonPlatinumEngine.Data.CharacterKit.Grown : PokemonPlatinumEngine.Data.CharacterKit.Chibi));
        static bool Near(Color a, Color b) => Math.Abs(a.R - b.R) + Math.Abs(a.G - b.G) + Math.Abs(a.B - b.B) < 40;
        static System.Numerics.Vector3[] Of(CharacterRig r, Color c) => r.Clothes!.Positions.Where((_, v) => Near(r.Clothes!.Colors[v], c)).ToArray();
        foreach (var (id, across, front) in new[] { ("marsh_satchel", true, false), ("neon_waist_bag", true, true), ("hibiscus_tote", false, false) })
        {
            var rig = Rig(id, "tide_long_skirt");
            float hip = rig.Skeleton[HumanBones.Hips].Joint.Y, shoulder = rig.Skeleton[HumanBones.UpperArmL].Joint.Y;
            var bag = Of(rig, rig.Style.Bag!.Value);
            var strap = Of(rig, rig.Style.BagTrim!.Value);
            Assert.True(bag.Length > 60 && strap.Length > 60, $"{id}: {bag.Length} of the bag and {strap.Length} of its strap show");
            Assert.Equal(across, strap.Any(p => p.X < -0.05f));
            Assert.InRange(bag.Average(p => p.Y), hip - 0.12f, shoulder);
            if (front) Assert.True(bag.Average(p => p.Z) > 0.05f);
            else
            {
                Assert.True(bag.Average(p => p.X) > 0.05f && bag.Average(p => p.Z) < 0f, $"{id} hangs at {bag.Average(p => p.X):0.00}, {bag.Average(p => p.Z):0.00}");
                Assert.True(strap.Max(p => p.Y) > shoulder - 0.02f);
            }
            float ankle = rig.Skeleton[HumanBones.FootL].Joint.Y, knee = rig.Skeleton[HumanBones.ShinL].Joint.Y;
            Assert.InRange(Of(rig, rig.Style.Bottom).Min(p => p.Y), ankle - 0.01f, ankle + 0.25f * (knee - ankle));
        }
    }

    public enum CharacterKitOf { Chibi, Grown }

    private static CharacterStyle Worn(string look, params string[] garments) =>
        CharacterStyle.Dressed(CharacterStyle.For(look), garments.Aggregate(PokemonPlatinumEngine.Core.Outfit.Own,
            (o, id) => o.With(PokemonPlatinumEngine.Data.ClothingDatabase.Get(id)!.Slot, id)));

    [Fact]
    public void AGarmentIsTheSamePieceOnBothPlayers()
    {
        // The boy's own top is a jacket, and that stays his; what he puts on is what its row says
        Assert.Contains("top.Jacket", CharacterFiles.Wanted(CharacterStyle.For("PLAYER")).Clothes);
        foreach (string look in Players)
            foreach (var g in PokemonPlatinumEngine.Data.ClothingDatabase.All.Where(g => g.Slot == PokemonPlatinumEngine.Core.ClothingSlot.Top))
                Assert.Contains(CharacterFiles.PieceOf(g)!, CharacterFiles.Wanted(Worn(look, g.Id)).Clothes);
        Assert.Equal("top.Tee", CharacterFiles.PieceOf(PokemonPlatinumEngine.Data.ClothingDatabase.Get("striped_tee")!));
        Assert.Equal("top.Shirt", CharacterFiles.PieceOf(PokemonPlatinumEngine.Data.ClothingDatabase.Get("regatta_shirt")!));
        Assert.Equal("top.Jacket", CharacterFiles.PieceOf(PokemonPlatinumEngine.Data.ClothingDatabase.Get("red_jacket")!));
    }

    [Fact]
    public void ADyeIsTheSamePiecesInOtherColours()
    {
        foreach (string id in new[] { "striped_tee", "red_jacket", "winter_coat", "red_skirt", "red_cap", "white_sneakers", "blue_backpack" })
            foreach (var dye in PokemonPlatinumEngine.Data.ClothingDatabase.Dyes)
            {
                string dyed = PokemonPlatinumEngine.Data.ClothingDatabase.DyedId(id, dye.Id);
                Assert.Equal(CharacterFiles.Wanted(Worn("DAWN", id)).Clothes, CharacterFiles.Wanted(Worn("DAWN", dyed)).Clothes);
            }
        Assert.NotEqual(CharacterFiles.Palette("top", Worn("DAWN", "striped_tee")).Primary, CharacterFiles.Palette("top", Worn("DAWN", "striped_tee~plum")).Primary);
    }

    [Fact]
    public void ACoatIsButtonedOrOpenAndFallsOverASkirt()
    {
        var girl = CharacterFiles.Wanted(Worn("DAWN", "winter_coat", "red_skirt")).Clothes;
        Assert.Contains("extra.Buttons", girl);
        Assert.DoesNotContain("bottoms.Skirt", girl);
        var boy = CharacterFiles.Wanted(Worn("PLAYER", "winter_coat", "denim_jeans")).Clothes;
        Assert.Contains("extra.Front?", boy);
        Assert.Contains("bottoms.Trousers", boy);
        Assert.Contains("bottoms.Skirt", CharacterFiles.Wanted(Worn("DAWN", "sunny_tee", "red_skirt")).Clothes);
        // Under a robe too, and nobody's buttons lie on a robe
        Assert.DoesNotContain("extra.Buttons", CharacterFiles.Wanted(new CharacterStyle { Robe = true, Coat = true, Buttoned = true }).Clothes);
    }

    /// <summary>
    /// Every garment and every cut of the salon on both players in both kits against built files (not part of a plain
    /// run, as below): each is made from the file, the same every time, and what its pieces hide are parts it has.
    /// </summary>
    [Fact]
    public void EveryOutfitIsMadeFromTheBuiltFiles()
    {
        string? folder = Environment.GetEnvironmentVariable("CHARACTER_FILES");
        if (string.IsNullOrEmpty(folder)) return;
        var outfits = PokemonPlatinumEngine.Data.ClothingDatabase.All.Concat(Proposed).Select(g => PokemonPlatinumEngine.Core.Outfit.Own.With(g.Slot, g.Id))
            .Concat(PokemonPlatinumEngine.Data.ClothingDatabase.Cuts.SelectMany(cut => new[] { "no_hat", "red_cap", "silk_bow" }
                .Select(hat => PokemonPlatinumEngine.Core.Outfit.Own with { Hair = cut, Hat = hat }))).ToList();
        foreach (string look in Players)
            foreach (var kit in Enum.GetValues<PokemonPlatinumEngine.Data.CharacterKit>())
            {
                CharacterFile? file = null;
                foreach (var outfit in outfits)
                {
                    string type = CharacterStyle.InKit(PokemonPlatinumEngine.Core.Outfit.Dress(look, outfit), kit);
                    var s = CharacterStyle.For(type);
                    if (file == null)
                    {
                        file = CharacterFiles.Read(Path.Combine(folder, CharacterFiles.NameOf(s.Build, kit == PokemonPlatinumEngine.Data.CharacterKit.Grown && s.CurvedFigure()) + ".glb"), CharacterModels.SkeletonOf(s));
                        foreach (var piece in file.Pieces.Values)
                            foreach (string part in piece.Hides) Assert.True(file.Pieces.ContainsKey("body." + part), $"{file.Path}: {piece.Name} hides {part}");
                    }
                    Assert.Empty(CharacterFiles.Missing(file, s));
                    var (body, clothes, _) = CharacterFiles.Wanted(s);
                    Assert.All(clothes, name => Assert.True(CharacterFiles.Find(file, name) != null, $"{type}: no {name}"));
                    var hidden = CharacterFiles.HiddenBy(file, clothes);
                    var once = CharacterFiles.Assemble(file, clothes, s)!;
                    var again = CharacterFiles.Assemble(file, clothes, s)!;
                    Assert.Equal(once.Colors, again.Colors);
                    Assert.Equal(once.Positions, again.Positions);
                    Assert.InRange(CharacterFiles.Assemble(file, body, s, hidden)!.VertexCount, 4000, ushort.MaxValue);
                }
            }
    }

    /// <summary>
    /// Every look of the table in both kits against built files (not part of a plain run: the files are in no
    /// repository): CHARACTER_FILES names the folder that holds them, and the sweep writes <c>sweep.txt</c> there
    /// with what each file took to read, the looks a file can't make and the largest meshes.
    /// </summary>
    [Fact]
    public void EveryLookOfTheTableIsMadeFromTheBuiltFiles()
    {
        string? folder = Environment.GetEnvironmentVariable("CHARACTER_FILES");
        if (string.IsNullOrEmpty(folder)) return;
        var report = new System.Text.StringBuilder();
        var files = new System.Collections.Generic.Dictionary<string, CharacterFile?>();
        var table = PokemonPlatinumEngine.Data.CharacterStyles.Default;
        int made = 0, fallen = 0, most = 0;
        string mostOf = "";
        var problems = new System.Collections.Generic.List<string>();
        foreach (string name in table.Names.Concat(table.GrownNames).Distinct(StringComparer.OrdinalIgnoreCase))
            foreach (var kit in Enum.GetValues<PokemonPlatinumEngine.Data.CharacterKit>())
            {
                string type = CharacterStyle.InKit(name, kit);
                var s = CharacterStyle.For(type);
                bool curved = s.Kit == PokemonPlatinumEngine.Data.CharacterKit.Grown && s.CurvedFigure();
                string fileName = CharacterFiles.NameOf(s.Build, curved);
                if (!files.TryGetValue(fileName, out var file))
                {
                    string path = Path.Combine(folder, fileName + ".glb");
                    var clock = System.Diagnostics.Stopwatch.StartNew();
                    long before = GC.GetTotalMemory(true);
                    file = File.Exists(path) ? CharacterFiles.Read(path, CharacterModels.SkeletonOf(s)) : null;
                    long ms = clock.ElapsedMilliseconds;
                    report.Append(file == null ? $"{fileName}: no file\n"
                        : $"{fileName}: {file.Pieces.Count} pieces, read in {ms} ms, {(GC.GetTotalMemory(true) - before) / (1024 * 1024)} MB held\n");
                    files[fileName] = file;
                }
                if (file == null) continue;
                var missing = CharacterFiles.Missing(file, s);
                if (missing.Count > 0) { fallen++; problems.Add($"{type}: lacks {string.Join(", ", missing)}"); continue; }
                var (body, clothes, held) = CharacterFiles.Wanted(s);
                var hidden = CharacterFiles.HiddenBy(file, clothes);
                int Count(System.Collections.Generic.IEnumerable<string> names, System.Collections.Generic.ISet<string>? gone = null) =>
                    names.Where(n => gone == null || !gone.Contains(n.TrimEnd('?'))).Sum(n => CharacterFiles.Find(file, n)?.Mesh.VertexCount ?? 0);
                int b = Count(body, hidden), c = Count(clothes), h = Count(held);
                if (Math.Max(b, Math.Max(c, h)) > ushort.MaxValue) { fallen++; problems.Add($"{type}: too large (body {b}, clothes {c}, held {h})"); continue; }
                made++;
                if (Math.Max(b, c) > most) (most, mostOf) = (Math.Max(b, c), $"{type} (body {b}, clothes {c}, held {h})");
            }
        report.Append($"made from files: {made}; sculpted instead: {fallen}; the largest mesh: {most} vertices, {mostOf}\n");
        foreach (string problem in problems) report.Append(problem).Append('\n');
        File.WriteAllText(Path.Combine(folder, "sweep.txt"), report.ToString());
    }
}
