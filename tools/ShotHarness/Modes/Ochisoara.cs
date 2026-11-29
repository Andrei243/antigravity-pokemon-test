using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

partial class Harness
{
    // ---------------------------------------------------------------- plan 46 · CP18's second sitting, Ochișoara

    /// <summary>
    /// Carpathia's plateau town and the pass (plan 46 · CP18, its second sitting; not part of <c>all</c>; <c>ochisoara</c>),
    /// for the user's judgement: Route 2 through the narrows and the Red Gorge (<c>co00</c> to <c>co02</c>), Ochișoara from
    /// its gate, its square and the lab's forecourt (<c>co10</c> to <c>co15</c>), Route 3's hairpins (<c>co20</c>, <c>co21</c>),
    /// Plaiul Soarelui and the stall (<c>co30</c> to <c>co32</c>), the four rooms (<c>co40</c> to <c>co43</c>).
    /// </summary>
    public void OchisoaraMode()
    {
        engine.NewGameRegion = RegionDatabase.Carpathia;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.Dialogue.Close();
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 8));
        game.Story.Set("FLAG_CARPATHIA_PONY_LENT");
        game.Story.SetVar("VAR_CARPATHIA_STORY", 9);
        FieldRigs.Patient = true;
        Frames(10);
        var carpathia = engine.OpenMapNamed("Carpathia");
        if (carpathia == null) { Console.WriteLine("!! no open map called Carpathia"); return; }

        ShootAt(carpathia, "co00_route_2_narrows", "route_1_narrows");
        ShootAt(carpathia, "co01_gorge_mouth", "gorge_mouth");
        ShootAt(carpathia, "co02_gorge_middle", "gorge_middle");
        ShootAt(carpathia, "co03_gorge_head", "gorge_head");
        ShootAt(carpathia, "co10_south_gate", "ochisoara_south_gate");
        ShootAt(carpathia, "co11_square", "ochisoara_square");
        ShootAt(carpathia, "co12_lab_forecourt", "lab_door");
        ShootToward(carpathia, "co13_lab", "ochisoara_square", -350, -170, 26);
        ShootToward(carpathia, "co14_clock_tower", "ochisoara_south_gate", -362, -50, 26);
        ShootAt(carpathia, "co15_east_gate", "ochisoara_east_gate");
        ShootAt(carpathia, "co16_spring_pond", "spring_pond");
        ShootAt(carpathia, "co20_route_3_foot", "route_3_foot");
        ShootAt(carpathia, "co21_route_3_middle", "route_3_middle");
        ShootAt(carpathia, "co30_observatory_door", "observatory_door");
        ShootToward(carpathia, "co31_observatory", "observatory_pasture", -100, 30, 26);
        // The three from further off, so their tops are in the picture (the lab's eyes, the clock, the dome)
        ShootToward(carpathia, "co13b_lab_far", "ochisoara_square", -350, -170, 62);
        ShootToward(carpathia, "co14b_clock_tower_far", "ochisoara_south_gate", -362, -50, 70);
        ShootToward(carpathia, "co31b_observatory_far", "observatory_pasture", -100, 30, 56);
        ShootAt(carpathia, "co32_stall", "the_stall");

        foreach (var (shot, room) in new[]
        {
            ("co40_doinas_lab", "Ochisoara_DoinasLab"),
            ("co41_pokemon_center", "Ochisoara_PokemonCenter"),
            ("co42_clockmaker", "Ochisoara_Clockmaker"),
            ("co43_observatory", "PlaiulSoarelui_Observatory"),
        })
            ShootRoom(shot, room);
    }
}
