partial class Harness
{
    // ---------------------------------------------------------------- the wardrobe of pieces (plan 47 · WD2)

    /// <summary>
    /// Every shape of garment on both players, as the kits sculpt it (the row above) and as the people's files draw it
    /// (the row under it), with the salon's cuts, the dyes, outfits in motion and the talking face; then the screens the
    /// wardrobe is reached by, in the files' pieces (wd*; not part of `all`). It wants the files:
    /// tools/dev/people.sh &lt;out dir&gt; first, or every row is the kits'. WARDROBE_KIT=grown shoots the boards on the
    /// grown players instead (wdg*). It prints each rig's vertices and a line that begins with !! for one that fell back.
    /// </summary>
    public void WardrobeMode()
    {
        var context = game.RenderContext;
        bool grown = Environment.GetEnvironmentVariable("WARDROBE_KIT") == "grown";
        string mark = grown ? "wdg" : "wd";
        var still = new CharacterPose { Time = 0.4f };
        const int Label = 26;

        string Named(string look, Outfit outfit)
        {
            string type = Outfit.Dress(look, outfit);
            return grown ? CharacterStyle.InKit(type, CharacterKit.Grown) : type;
        }

        // The kits' picture and the files' of one look, each rig let go of after it
        Image Views(string type, bool files, float[] round, int w, int h, float view, float at, CharacterPose pose)
        {
            CharacterModels.Forget(type);
            CharacterFiles.Enabled = files;
            var rig = CharacterModels.Get(type, context.Shaders);
            if (files)
            {
                if (rig.File == null) Console.WriteLine($"!! {type}: not made from a file");
                else Console.WriteLine($"  {type}: body {rig.Mesh.VertexCount}, clothes {rig.Clothes?.VertexCount ?? 0}");
            }
            var img = CharacterStudio.Turntable(context, type, round, w, h, pose, view / rig.Scale, at / rig.Scale);
            CharacterModels.Forget(type);
            CharacterFiles.Enabled = true;
            return img;
        }

        void Board(string name, IReadOnlyList<(string Type, string Text)> looks, float[] round, int w, int h, float view, float at, int perRow, CharacterPose? pose = null, bool kits = true)
        {
            name = mark + name;
            if (!Wanted(name)) return;
            int rows = (looks.Count + perRow - 1) / perRow, tall = Label + h * (kits ? 2 : 1), wide = w * round.Length;
            var board = Raylib.GenImageColor(wide * perRow, tall * rows, new Color(206, 218, 232, 255));
            for (int i = 0; i < looks.Count; i++)
            {
                int x = i % perRow * wide, y = i / perRow * tall;
                Raylib.ImageDrawRectangle(ref board, x, y, wide - 2, Label, new Color(52, 64, 96, 255));
                Raylib.ImageDrawText(ref board, looks[i].Text, x + 6, y + 5, 16, Color.White);
                y += Label;
                foreach (bool files in kits ? new[] { false, true } : new[] { true })
                {
                    var img = Views(looks[i].Type, files, round, w, h, view, at, pose ?? still);
                    Raylib.ImageDraw(ref board, img, new Rectangle(0, 0, img.Width, img.Height), new Rectangle(x, y, wide, h), Color.White);
                    Raylib.UnloadImage(img);
                    y += h;
                }
            }
            Save(board, name);
        }

        // One garment of each shape, a slot to a board
        var shapes = ClothingDatabase.All.Where(g => !g.IsNothing)
            .GroupBy(g => (g.Slot, CharacterFiles.PieceOf(g), g.Stripes, g.Scarf, g.Tie)).Select(s => s.First()).ToList();
        (float View, float At) whole = grown ? (2.0f, 0.9f) : (1.5f, 0.68f), head = grown ? (0.62f, 1.55f) : (0.95f, 1.0f);
        // With nothing else of the outfit in the way: no hat over the cuts, no bag over the backs
        var bare = Outfit.Own with { Hat = "no_hat", Bag = "no_bag" };
        foreach (var (look, who) in new[] { ("PLAYER", "boy"), ("DAWN", "girl") })
        {
            List<(string, string)> Of(ClothingSlot slot, Outfit on) => shapes.Where(g => g.Slot == slot).Select(g => (Named(look, on.With(slot, g.Id)), g.Id)).ToList();
            Board($"00_hats_{who}", Of(ClothingSlot.Hat, Outfit.Own with { Bag = "no_bag" }), new[] { 0.5f, 2.4f }, 230, 230, head.View, head.At, 5);
            Board($"01_tops_{who}", Of(ClothingSlot.Top, bare with { Bottoms = "denim_jeans" }), new[] { 0f, 0.7f, MathF.PI }, 200, 330, whole.View, whole.At, 4);
            Board($"02_bottoms_{who}", Of(ClothingSlot.Bottoms, bare with { Top = "sunny_tee" })
                .Concat(shapes.Where(g => g.Slot == ClothingSlot.Bottoms).Select(g => (Named(look, bare.With(ClothingSlot.Top, "winter_coat").With(ClothingSlot.Bottoms, g.Id)), g.Id + ", a coat"))).ToList(),
                new[] { 0f, 0.7f, MathF.PI }, 200, 330, whole.View, whole.At, 3);
            Board($"03_shoes_bags_{who}", new[] { "red_sneakers", "black_boots" }.Select(id => (Named(look, bare with { Bottoms = "khaki_shorts", Shoes = id }), id))
                .Concat(new[] { "blue_backpack", "castelia_satchel" }.Select(id => (Named(look, bare with { Top = "sunny_tee", Bottoms = "khaki_shorts", Bag = id }), id))).ToList(),
                new[] { 0f, 1.2f, 2.5f }, 200, 330, whole.View, whole.At, 4);
            Board($"04_cuts_{who}", ClothingDatabase.Cuts.Select(cut => (Named(look, bare with { Hair = cut, Top = "sunny_tee" }), cut)).ToList(), new[] { 0.4f, 2.6f }, 230, 230, head.View, head.At, 6);
            Board($"05_cuts_hatted_{who}", ClothingDatabase.Cuts.Select(cut => (Named(look, bare with { Hair = cut, Top = "sunny_tee", Hat = "red_cap" }), cut + ", a cap")).ToList(), new[] { 0.4f, 2.6f }, 230, 230, head.View, head.At, 6);
        }

        // Dyes are colours alone: one tee and one skirt in every dye
        Board("06_dyes", ClothingDatabase.Dyes.Select(d => (Named("DAWN", bare with { Top = ClothingDatabase.DyedId("striped_tee", d.Id), Bottoms = ClothingDatabase.DyedId("red_skirt", d.Id) }), d.Id)).ToList(),
            new[] { 0.5f }, 190, 330, whole.View, whole.At, 8, kits: false);

        // In motion: nothing of a body comes through what covers it (the files alone)
        var outfits = new (string Look, Outfit Outfit)[]
        {
            ("PLAYER", Outfit.Own), ("DAWN", Outfit.Own),
            ("PLAYER", new Outfit("red_cap", "striped_tee", "khaki_shorts", "white_sneakers", "blue_backpack")),
            ("DAWN", new Outfit("sun_hat", "red_jacket", "red_skirt", "red_sneakers", "pink_backpack")),
            ("PLAYER", new Outfit("snowpoint_beanie", "winter_coat", "denim_jeans", "black_boots", "no_bag")),
            ("DAWN", new Outfit("silk_bow", "regatta_shirt", "denim_jeans", "white_sneakers", "no_bag"))
        };
        var poses = new (string Name, CharacterPose Pose)[]
        {
            ("walk", new CharacterPose { Time = 0.4f, WalkBlend = 1f, Walk = 0.25f }),
            ("walk_other", new CharacterPose { Time = 0.4f, WalkBlend = 1f, Walk = 0.75f }),
            ("run", new CharacterPose { Time = 0.4f, WalkBlend = 1f, Walk = 0.25f, Running = true, RunBlend = 1f }),
            ("sit", new CharacterPose { Time = 0.4f, Stance = PokemonPlatinumEngine.Overworld.Stance.Sit }),
            ("cheer", new CharacterPose { Time = 0.4f, Emote = Emote.Cheer, EmoteTime = 0.5f })
        };
        foreach (var (name, pose) in poses)
            Board("07_" + name, outfits.Select(o => (Named(o.Look, o.Outfit), o.Outfit.IsOwn ? o.Look.ToLowerInvariant() : o.Outfit.Top!)).ToList(),
                new[] { 0f, 0.9f, 2.5f }, 200, 330, whole.View, whole.At, 6, pose, kits: false);

        // The face: five expressions, a blink and a syllable
        if (Wanted(mark + "08_faces"))
        {
            const int W = 230;
            var states = Enum.GetValues<Expression>().Select(e => (still with { Expression = e }, e.ToString()))
                .Append((still with { Blink = true }, "a blink")).Append((still with { MouthOpen = true }, "speaking")).ToArray();
            var board = Raylib.GenImageColor(W * states.Length, W * 2, Color.White);
            for (int row = 0; row < 2; row++)
                for (int i = 0; i < states.Length; i++)
                {
                    var img = Views(Named(row == 0 ? "PLAYER" : "DAWN", bare with { Top = "striped_tee" }), true, new[] { 0.25f }, W, W, head.View * 0.8f, head.At - (grown ? 0.02f : 0.1f), states[i].Item1);
                    Raylib.ImageDraw(ref board, img, new Rectangle(0, 0, W, W), new Rectangle(i * W, row * W, W, W), Color.White);
                    Raylib.UnloadImage(img);
                }
            Save(board, mark + "08_faces");
        }

        // The regional shapes that wait for the user's word (plan 47 · WD7c, second sitting): each close up in both
        // makings on both players, then every row in its colours, a uniform in motion, and both as the field shows them
        var caps = ClothingDatabase.Proposed.Where(g => g.Slot == ClothingSlot.Hat).ToList();
        var shirts = ClothingDatabase.Proposed.Where(g => g.Slot == ClothingSlot.Top).ToList();
        if (caps.Count + shirts.Count == 0) return;
        string With(string look, string? hat, string? top) => Named(look, bare with { Hat = hat ?? "no_hat", Top = top ?? "cable_jumper", Bottoms = look == "PLAYER" ? "denim_jeans" : "navy_skirt" });
        var both = new[] { ("PLAYER", "boy"), ("DAWN", "girl") };
        (float View, float At) hatted = grown ? (0.46f, 1.35f) : head;
        Board("09_shape_flat_cap", both.Select((p, i) => (With(p.Item1, caps[i * 2].Id, null), $"{caps[i * 2].Name}, the {p.Item2}")).ToList(),
            new[] { 0f, 0.7f, MathF.PI / 2f, 2.6f }, 300, 300, hatted.View, hatted.At, 1);
        Board("10_shape_uniform", both.SelectMany((p, i) => new[] { shirts[i], shirts[3 + i] }.Select(g => (With(p.Item1, null, g.Id), $"{g.Name}, the {p.Item2}"))).ToList(),
            new[] { 0f, 0.7f, MathF.PI / 2f, MathF.PI }, 230, 380, whole.View, whole.At, 2);
        (float View, float At) chest = grown ? (0.75f, 1.18f) : (0.62f, 0.62f);
        Board("11_shape_uniform_close", both.Select((p, i) => (With(p.Item1, null, shirts[i * 2].Id), $"{shirts[i * 2].Name}, the {p.Item2}")).ToList(),
            new[] { 0f, 0.7f, 1.3f }, 340, 340, chest.View, chest.At, 1);
        Board("12_rows_flat_caps", caps.SelectMany(g => both.Select(p => (With(p.Item1, g.Id, null), g.Name))).ToList(), new[] { 0.5f }, 250, 250, hatted.View, hatted.At, 6);
        Board("13_rows_uniforms", shirts.SelectMany(g => both.Select(p => (With(p.Item1, null, g.Id), g.Name))).ToList(), new[] { 0.25f }, 200, 330, whole.View, whole.At, 6);
        foreach (var (name, pose) in poses)
            Board("14_uniform_" + name, both.Select((p, i) => (With(p.Item1, caps[i].Id, shirts[i * 5].Id), shirts[i * 5].Name)).ToList(), new[] { 0f, 0.9f, 2.5f }, 230, 380, whole.View, whole.At, 2, pose);

        // The field's sprites: the four facings of each player bare, in a flat cap, in a uniform and in both, at 4x
        if (Wanted(mark + "15_field"))
            foreach (bool files in new[] { false, true })
            {
                CharacterFiles.Enabled = files;
                var worn = both.SelectMany(p => new[] { With(p.Item1, null, null), With(p.Item1, caps[0].Id, null), With(p.Item1, null, shirts[0].Id), With(p.Item1, caps[3].Id, shirts[4].Id) }).ToList();
                var sheet = Raylib.GenImageColor(worn.Count * 160, 4 * 232, new Color(206, 218, 232, 255));
                for (int i = 0; i < worn.Count; i++)
                {
                    CharacterModels.Forget(worn[i]);
                    for (int facing = 0; facing < 4; facing++)
                    {
                        var cell = CharacterSprites.Sheet(context, worn[i], facing, SpriteAnim.Idle, 1, 4);
                        Raylib.ImageDraw(ref sheet, cell, new Rectangle(0, 0, cell.Width, cell.Height), new Rectangle(i * 160, facing * 232, cell.Width, cell.Height), Color.White);
                        Raylib.UnloadImage(cell);
                    }
                    CharacterModels.Forget(worn[i]);
                }
                CharacterFiles.Enabled = true;
                Save(sheet, mark + "15_field_" + (files ? "files" : "kits"));
            }
    }
}
