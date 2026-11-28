using System;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    // V21, four at one machine (VERSUS, TWO ON TWO): wy_multi_menu (the battle room's row), wy_multi_pick (the
    // team list as the fourth player picks), wy_multi_first_side (the first player's commands), wy_multi_first_partner_turn
    // (the first side's second trainer's commands), wy_multi_curtain (the curtain between the sides),
    // wy_multi_second_side and wy_multi_foe_partner_turn (the second side's two, from their own side) and wy_multi_turn
    // (the turn playing). Four teams of the room's, handed to its screen; no save is touched. WAYS_ONLY=multi runs it alone
    void WaysMultiMode()
    {
        BuiltTeam Team(string name, params (string Species, string[] Moves)[] members)
        {
            var team = new BuiltTeam { Name = name };
            foreach (var (species, moves) in members)
            {
                var m = new BuiltPokemon { Species = species, Level = 50, Nature = Nature.Hardy };
                m.Moves.AddRange(moves.Where(BuiltTeams.MovesOf(m).Contains));
                team.Members.Add(m);
            }
            return team;
        }
        var teams = new[]
        {
            Team("LUCAS", ("Infernape", new[] { "Flamethrower", "Close Combat", "Mach Punch" }), ("Staraptor", new[] { "Brave Bird", "Close Combat" })),
            Team("BARRY", ("Luxray", new[] { "Spark", "Crunch" }), ("Floatzel", new[] { "Surf", "Ice Fang" })),
            Team("DAWN", ("Empoleon", new[] { "Surf", "Drill Peck" }), ("Roserade", new[] { "Energy Ball", "Sludge Bomb" })),
            Team("CHERYL", ("Garchomp", new[] { "Earthquake", "Dragon Claw" }), ("Togekiss", new[] { "Air Slash", "Aura Sphere" }))
        };

        game.OpenBattleRoom();
        game.BattleRoom.Open(teams, Puzzles.All, new BattleRoomRecords());
        while (BattleRoomScreen.Entries[game.BattleRoom.Cursor] != RoomEntry.Multi) game.BattleRoom.Move(1);
        Frames(30);
        Shot("wy_multi_menu");
        game.BattleRoom.Confirm();
        for (int player = 0; player < 4; player++)
        {
            while (game.BattleRoom.Cursor != player) game.BattleRoom.Move(1);
            if (player == 3) { Frames(20); Shot("wy_multi_pick"); }
            game.BattleRoom.Confirm();
        }

        for (int i = 0; i < 900 && !(game.Versus is { } m0 && game.Battle == m0.Face && m0.Face.AtItsMenu); i++)
        {
            if (game.Battle is { IsLink: true } reading && reading.IsWaitingForConfirm && !reading.IsLearningMove) reading.ConfirmMessage();
            Skip(0.1);
        }
        if (game.Versus is not { } match) { Console.WriteLine("!! VERSUS for four never began"); return; }

        void Tell(string name)
        {
            var face = match.Face;
            var places = string.Join(", ", face.PlayerSlots.Concat(face.EnemySlots).Select(b => b.Pokemon?.DisplayName ?? "-"));
            Console.WriteLine($"{name}: side {match.Shown}, seat {match.Seat}, friend choosing {face.FriendChoosing}, menu of {face.MenuBattler.Pokemon?.DisplayName}, on the field (mine, theirs) {places}");
        }

        // One place's choice: the strongest move allowed it, aimed at the first target offered
        void ChooseOne()
        {
            var face = match.Face;
            var options = face.LinkClient!.Asked!.Options;
            var mine = options.FirstOrDefault(o => o.Place.Equals(face.MenuBattler.Place)) ?? options[0];
            face.SelectMainMenuOption(0);
            face.SelectMove(Strongest(face, mine.Moves));
            if (face.HUD.MenuState == BattleMenuState.SelectTarget) face.SelectTarget(0);
        }

        void ToMenu()
        {
            for (int i = 0; i < 600 && !(match.Face.AtItsMenu && match.Face.LinkClient!.Asked != null); i++)
            {
                if (match.Face.IsWaitingForConfirm) match.Face.ConfirmMessage();
                Skip(0.1);
            }
            Skip(0.6);
        }

        Skip(0.8);
        Console.WriteLine($"multi: {string.Join(" and ", match.Names)}");
        Shot("wy_multi_first_side");
        Tell("wy_multi_first_side");
        ChooseOne();
        ToMenu();
        Shot("wy_multi_first_partner_turn");
        Tell("wy_multi_first_partner_turn");
        ChooseOne();
        for (int i = 0; i < 240 && match.Curtain == null; i++) Frames(1);
        Skip(0.3);
        Shot("wy_multi_curtain");
        Console.WriteLine($"multi: the curtain waits for {(match.Curtain is { } c ? match.Names[c] : "nobody")}, seat {match.Seat}");
        if (match.Curtain == null) return;
        game.PassTheVersus();
        Skip(0.8);
        Shot("wy_multi_second_side");
        Tell("wy_multi_second_side");
        ChooseOne();
        ToMenu();
        Shot("wy_multi_foe_partner_turn");
        Tell("wy_multi_foe_partner_turn");
        ChooseOne();
        Skip(1.2);
        Shot("wy_multi_turn");
        Console.WriteLine($"multi: the line '{match.Face.CurrentMessage}'");

        game.Battle = null;
        game.State = GameState.BattleRoom;
    }
}
