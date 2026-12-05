using PokemonPlatinumEngine.Graphics;

partial class Harness
{
    // The machines of a room drawn a chunk at a time (found 2026-12-05; not part of `all`): every room of the GBA and DS
    // imports is streamed, and a streamed room's held faces were told to nobody, so a healing machine's tray stayed
    // empty and a PC's screen dark for the whole of their set pieces. Viridian City's Pokémon Center in Kanto: a team
    // of six seen to (sm0_heal_*: the tray empty, with three balls, with six and lit) and the PC switched on and off
    // (sm1_pc_*), each with the machine close up at the screen's own resolution. It prints what the stage has come to
    // beside each shot: the pictures must show the same.
    public void StreamedMachinesMode()
    {
        var center = MapDatabase.Get("ViridianCity_PokemonCenter_1F");
        var view = game.World;
        var pieces = view.Pieces;
        var team = game.Party;
        DialogueManager Box() => game.Dialogue;
        void Until(Func<bool> holds, string what, int most = 900)
        {
            for (int i = 0; i < most && !holds(); i++) Frames(1);
            if (!holds()) Console.WriteLine($"  !! never happened: {what}");
        }
        void Whole() { Until(() => Box().IsActive, "text on the screen"); Box().FinishLine(); Frames(2); }
        void Next() { Box().Advance(); Frames(2); }
        void ReadOn(int most = 12)
        {
            for (int i = 0; i < most && Box().IsActive && !Box().IsQuestion; i++) { Whole(); Next(); }
        }
        void Talk() { game.Interact(); Frames(3); }

        // An imported room's nurse is a person whose script is the common one, and its PC a piece of furniture
        var nurse = center.Everyone.First(n => n.IsHealingNurse || n.Script == "Nurse");
        var terminal = center.Everyone.FirstOrDefault(n => n.IsPCTerminal);
        var healer = center.Props.FirstOrDefault(p => p.Type == PropType.HealingMachine);
        var computer = center.Props.FirstOrDefault(p => p.Type == PropType.Computer);
        Console.WriteLine($"machines: {center.Name} is {center.Width} by {center.Height}, streamed {center.IsStreamed}; the nurse at {nurse.GridX},{nurse.GridY}, "
            + $"a healing machine at {(healer == null ? "none" : $"{healer.X},{healer.Y}")}, a PC's person {(terminal == null ? "none" : $"{terminal.GridX},{terminal.GridY}")}, a computer at {(computer == null ? "none" : $"{computer.X},{computer.Y}")}");
        while (team.Members.Count < 6) team.Members.Add(new Pokemon(PokemonDatabase.Get("Starly")!, 5));

        // The tile the nurse is spoken to from: the first open one south of her (her counter is between)
        int spot = nurse.GridY + 1;
        while (spot < center.Height - 1 && !center.IsWalkable(nurse.GridX, spot)) spot++;
        At(center.Name, nurse.GridX, spot, Direction.Up);
        team.Members[0].CurrentHP = 1;
        Frames(10);
        // Where the picture shows the nurse's machine: round the nurse, as the camera frames the room
        void Machine(string name)
        {
            Shot(name);
            ShotCrop(name + "_close", 660, 150, 600, 300, 4);
        }
        (int Balls, bool Lit) Tray() => pieces.Machine(SetPiece.Heal, view.Life.Now);
        Machine("sm0_heal_0_before");
        Talk(); Whole(); Next(); Whole();
        Until(() => engine.Choice.IsOpen, "the nurse's answers");
        engine.Choice.Confirm(); Frames(20);
        Whole(); Next();
        Until(() => Tray().Balls == 3, "three balls on the tray"); Frames(4); Machine("sm0_heal_1_three");
        Console.WriteLine($"  the stage: {Tray().Balls} balls, lit {Tray().Lit}");
        Until(() => Tray().Balls == 6, "six balls on the tray"); Frames(4); Machine("sm0_heal_2_six");
        Console.WriteLine($"  the stage: {Tray().Balls} balls, lit {Tray().Lit}");
        Until(() => Tray().Lit, "the balls lit"); Frames(4); Machine("sm0_heal_3_lit");
        Console.WriteLine($"  the stage: {Tray().Balls} balls, lit {Tray().Lit}");
        // The rest of her talk, read to its end
        for (int i = 0; i < 30 && engine.ScriptRunning; i++) { ReadOn(); Frames(30); }
        if (engine.ScriptRunning) Console.WriteLine("  !! never happened: the nurse's talk over");
        Console.WriteLine($"  healed {team.Members[0].CurrentHP == team.Members[0].MaxHP}");

        if (terminal == null) return;
        int? Frame() => pieces.Screen(view.Life.Now)?.Frame;
        void Screen(string name)
        {
            Shot(name);
            ShotCrop(name + "_close", 660, 150, 600, 300, 4);
        }
        At(center.Name, terminal.GridX, terminal.GridY + 1, Direction.Up);
        Frames(10); Screen("sm1_pc_0_dark");
        Talk();
        Until(() => Frame() == SetPieces.PcStarting, "the PC's screen starting", 60); Frames(2); Screen("sm1_pc_1_starting");
        Whole(); Screen("sm1_pc_2_on");
        Console.WriteLine($"  the PC on: its screen's frame {Frame()} ({SetPieces.PcLit} is on)");
    }
}
