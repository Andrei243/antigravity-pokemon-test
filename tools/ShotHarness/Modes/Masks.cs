using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

partial class Harness
{
    // ---------------------------------------------------------------- the winter masks (plan 46 · CP13, CP14)

    // The winter masks (mk*; not part of "all"; MASKS_PART=button|bodies|imported runs one part): CP13's owed shots through the
    // game's own path (the move menu's MASK button offered and armed, the mask put on and its line, the next menu with
    // the mask on its face from behind, and the bag's MASKS tab), then CP14's board: pairs of very different bodies each
    // wearing a mask, the foe seen from the front and the player's own from behind (mk10_<mine>_<foe>), cropped into one
    // board (mk_board_front, mk_board_back). It prints where each mask sits on each model.
    public void MasksMode()
    {
        string part = Environment.GetEnvironmentVariable("MASKS_PART") ?? "";
        WinterMaskModels.Wait();
        if (part is "" or "button") MaskButton();
        if (part is "" or "bodies") MaskBodies();
        if (part is "" or "imported") MaskImported();
    }

    void MaskButton()
    {
        game.State = GameState.Overworld;
        game.LocationSign.Hide();
        foreach (var mask in WinterMasks.All) game.Bag.AddItem(ItemDatabase.Get(mask.Item)!, 1);
        At("Sinnoh", 116, 886, Direction.Right);
        game.LocationSign.Hide();
        game.Party.Clear();
        var lead = new Pokemon(PokemonDatabase.Get("Monferno")!, 40);
        game.Party.Add(lead);
        game.StartWildBattle(new WildEncounterEntry { SpeciesName = "Bidoof", MinLevel = 30, MaxLevel = 30, Weight = 100 });
        for (int i = 0; i < 600 && game.State != GameState.Battle; i++) Frames(1);
        var battle = game.Battle!;
        ToMainMenu(battle);
        battle.SelectMainMenuOption(0);
        Frames(20);
        Console.WriteLine($"masks: can wear {battle.CanWearMaskNow}, offered {battle.MaskOffered}");
        Shot("mk01_battle_mask_offered");
        battle.ToggleMask();
        battle.ToggleMask();
        Frames(10);
        Shot("mk02_battle_mask_armed");
        Console.WriteLine($"masks: armed {battle.MaskArmed}");
        int hit = lead.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status);
        battle.SelectMove(Math.Max(0, hit));
        for (int i = 0; i < 400 && !battle.CurrentMessage.Contains("mask", StringComparison.OrdinalIgnoreCase); i++) Frames(1);
        Skip(0.5);
        Shot("mk03_mask_put_on");
        Console.WriteLine($"masks: line \"{battle.CurrentMessage}\", worn {lead.WornMask}");
        ToMainMenu(battle);
        Frames(20);
        Shot("mk04_menu_masked");

        // ---- the bag's MASKS tab, the battle left behind
        game.State = GameState.BagMenu;
        var bag = game.BagScreen;
        bag.Open();
        bag.ShowsMasks = true;
        bag.CurrentPocket = ItemPocket.Masks;
        Frames(30);
        Shot("mk05_bag_masks_tab");
        game.State = GameState.Overworld;
        Frames(2);
    }

    // Pairs of very different bodies, the first the player's own (seen from behind), the second the foe (from the front),
    // and the mask each wears
    static readonly (string Mine, string MyMask, string Foe, string FoeMask)[] MaskPairs =
    {
        ("Machamp", WinterMasks.Bear, "Luxray", WinterMasks.Goat),
        ("Rapidash", WinterMasks.Horse, "Staraptor", WinterMasks.Stag),
        ("Gyarados", WinterMasks.Goat, "Magikarp", WinterMasks.Bear),
        ("Bronzong", WinterMasks.Stag, "Voltorb", WinterMasks.Horse),
        ("Geodude", WinterMasks.Horse, "Garchomp", WinterMasks.Bear),
        ("Joltik", WinterMasks.Bear, "Rhydon", WinterMasks.Stag),
        ("Onix", WinterMasks.Stag, "Gastly", WinterMasks.Goat),
        ("Pikachu", WinterMasks.Goat, "Lucario", WinterMasks.Horse)
    };

    // The board: each pair a cell, the foe (from the front) over the player's own (from behind), from the native picture
    const int CellW = 460, FrontH = 400, BackH = 340, LabelH = 30;

    void MaskBodies()
    {
        var board = Raylib.GenImageColor(4 * CellW + 50, 2 * (FrontH + BackH + LabelH) + 30, new Color(24, 26, 34, 255));
        int n = 0;
        foreach (var (mine, myMask, foe, foeMask) in MaskPairs)
        {
            var me = Meet(mine, 40);
            party.Members.Insert(0, me);
            var vb = StartBattle(foe, 40);
            ToMainMenu(vb);
            me.WornMask = myMask;
            var them = vb.EnemyPokemon!;
            them.WornMask = foeMask;
            Frames(30);
            foreach (var (name, mask) in new[] { (mine, myMask), (foe, foeMask) })
            {
                var fit = MaskFit.Of(PokemonModels.Get(name));
                Console.WriteLine($"  {name} wears the {mask}: bone {fit.Bone}, at {fit.Origin.X:0.000},{fit.Origin.Y:0.000},{fit.Origin.Z:0.000}, {fit.Width:0.000} wide (face {fit.FaceMin.Y:0.00}..{fit.FaceMax.Y:0.00})");
            }
            Shot($"mk10_{mine.ToLowerInvariant()}_{foe.ToLowerInvariant()}");
            var whole = Capture();
            int cx = 10 + (n % 4) * (CellW + 10), cy = 10 + (n / 4) * (FrontH + BackH + LabelH + 10);
            foreach (var (x, y, w, h, at, tall) in new[] { (1210, 0, 470, 410, cy + LabelH, FrontH), (120, 290, 640, 480, cy + LabelH + FrontH, BackH) })
            {
                var piece = Raylib.ImageCopy(whole);
                Raylib.ImageCrop(ref piece, new Rectangle(x * S, y * S, w * S, h * S));
                Raylib.ImageResize(ref piece, CellW, tall);
                Raylib.ImageDraw(ref board, piece, new Rectangle(0, 0, CellW, tall), new Rectangle(cx, at, CellW, tall), Color.White);
                Raylib.UnloadImage(piece);
            }
            Raylib.UnloadImage(whole);
            Raylib.ImageDrawText(ref board, $"{foe} ({foeMask}) / {mine} ({myMask})", cx + 4, cy + 4, 20, Color.White);
            n++;
            me.WornMask = null;
            them.WornMask = null;
            party.Members.Remove(me);
            game.State = GameState.Overworld;
        }
        Save(board, "mk_board");
        Raylib.UnloadImage(board);
    }

    void MaskImported()
    {
        // A model from a file (plan 03 · D5): Riolu written out, read back from overrides/models and masked, then let go
        string folder = Path.Combine(outDir, "overrides", "models");
        Directory.CreateDirectory(folder);
        string file = Path.Combine(folder, "Riolu.glb");
        GltfWriter.Save(PokemonModels.Get("Riolu"), file);
        void Swap()
        {
            ModelOverrides.Refresh();
            PokemonModels.ForgetSignatures();
            PokemonModels.Release("Riolu");
        }
        Swap();
        var imported = PokemonModels.Get("Riolu");
        var rb = StartBattle("Riolu", 40);
        ToMainMenu(rb);
        rb.EnemyPokemon.WornMask = WinterMasks.Stag;
        Frames(30);
        var ifit = MaskFit.Of(imported);
        Console.WriteLine($"  imported Riolu ({(imported.Imported != null ? "from its file" : "sculpted")}) wears the stag: bone {ifit.Bone}, at {ifit.Origin.Y:0.000},{ifit.Origin.Z:0.000}, {ifit.Width:0.000} wide");
        ShotCrop("mk20_imported_riolu", 1210, 0, 470, 410, 2);
        rb.EnemyPokemon.WornMask = null;
        game.State = GameState.Overworld;
        File.Delete(file);
        Swap();
    }
}
