using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core.Diagnostics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Pal Park's migration from the title (plan 08 · P21; style guide, "Opening and title screen" and "Menu screens",
/// "Migrate"; <c>docs/mechanics/rulings.md</c>, "Pal Park's migration"): MIGRATE on the title's menu, offered while the
/// <c>migrate</c> folder beside the saves holds a file the readers know, opens <see cref="MigrateScreen"/> over the
/// saves that can receive and the folder's sources. A game isn't loaded: the receiving save is read from its slot,
/// the six are brought into its park (<see cref="Migration.Bring(SaveData, Foreign.ForeignSave, IReadOnlyList{Foreign.ForeignPokemon}, DateTime, Ruleset?)"/>)
/// and the save is written back, so that the Catching Show finds them there when the game is next played. The source
/// is only read: nothing in the folder is written, renamed or moved.
/// </summary>
public partial class GameEngine
{
    /// <summary>Where the player's own files are looked for: the folder beside the saves unless a tool or a test names another.</summary>
    internal string MigrateFolder
    {
        get => migrateFolder ?? SavePaths.Current.Migrate;
        set => migrateFolder = value;
    }

    private string? migrateFolder;

    /// <summary>The time the migration is done at: the computer's clock unless a tool or a test fixes it.</summary>
    internal Func<DateTime>? MigrationClock { get; set; }

    private DateTime MigrationNow => MigrationClock?.Invoke() ?? WallClock.UtcNow;

    /// <summary>
    /// Whether the title's MIGRATE is offered (plan 08 · P22): the folder holds something the readers know, or two saves
    /// of this game can be read, one to move from and one to move to.
    /// </summary>
    internal void OfferMigration() =>
        flow.TitleScreen.OfferMigration(MigrationFolder.Offers(MigrationFolder.Read(MigrateFolder)) || ReadableSlots().Count >= 2);

    private List<SaveSlot> ReadableSlots() => titleSlots.Where(s => s.Taken && s.Save != null).ToList();

    private void OpenMigrate()
    {
        var slots = ReadableSlots();
        var targets = slots.Select(s => new MigrateTarget(s.Number, s.Save!)).ToList();
        // The folder is read afresh, so that a file dropped in or taken out since the game began is seen
        var sources = MigrationFolder.Read(MigrateFolder);
        if (targets.Count == 0)
        {
            flow.TitleScreen.OfferMigration(false);
            return;
        }
        // The saves of this game are sources as well: the Pokémon of one are moved into another's park, or written out
        // (before the files the readers refused, which stay at the foot of the list)
        int firstRefused = sources.FindIndex(s => !s.Readable);
        sources.InsertRange(firstRefused < 0 ? sources.Count : firstRefused, MigrationFolder.Slots(slots.Select(s => (s.Number, s.Save!))));
        flow.MigrateScreen.Open(targets, sources, () => MigrationNow, withMenu: true);
        flow.State = GameState.Migrate;
    }

    private void UpdateMigrate(float dt)
    {
        flow.MigrateScreen.Update(dt);
        if (flow.MigrateScreen.TakeRequest() is { } request) CarryOutMigration(request);
        else if (flow.MigrateScreen.TakeWriteOut() is { } writeOut) CarryOutWriteOut(writeOut);
        else if (!flow.MigrateScreen.IsActive) CloseMigrate();
    }

    /// <summary>
    /// A Pokémon of a save written out as a file or as text, into the migrate folder's out folder (plan 08 · P22). The save
    /// is not touched: this is a copy.
    /// </summary>
    internal string? CarryOutWriteOut(WriteOutRequest request)
    {
        string? file = MigrationOut.Write(MigrateFolder, request.From.Save, request.Pokemon, request.Format);
        if (file != null) Log.Info($"{request.Pokemon.SpeciesName} of slot {request.From.Slot} was written out as {file}.");
        else Log.Warn($"{request.Pokemon.SpeciesName} of slot {request.From.Slot} could not be written out.");
        flow.MigrateScreen.FinishWriteOut(file);
        return file;
    }

    private void CloseMigrate()
    {
        flow.MigrateScreen.Close();
        flow.State = GameState.Title;
        // What was in the folder may be gone, or all given: MIGRATE is offered as the folder now stands
        OfferMigration();
    }

    /// <summary>
    /// The six chosen are brought into the save's park and the save is written. The slot is read afresh from its file, so
    /// that what is written is the save as it was kept; nothing is changed in the saves held for the title unless the
    /// write succeeded.
    /// </summary>
    internal MigrationBlock CarryOutMigration(MigrateRequest request)
    {
        var paths = SavePaths.Current;
        if (request.Source.Slot is { } fromSlot)
        {
            // Between this game's saves: four writes with a receipt, so that a crash in the middle is finished at the next start
            var ids = request.Six.Where(p => p.Own?.Id != null).Select(p => p.Own!.Id!.Value).ToList();
            var moved = SlotMoves.Move(paths, fromSlot, request.Target.Slot, ids);
            // The title holds the saves as they were read: bring them level with the files whatever came of it. A move
            // begins by finishing any an earlier run left (SlotMoves.Resolve), which can write any slot, and one stopped
            // half way has written a slot too; CONTINUE on a copy read before would take up a game whose Pokémon are
            // elsewhere now, or have come back
            titleSlots = SaveSlots.Read(paths);
            if (moved == MigrationBlock.None) Log.Info($"{ids.Count} Pokémon of slot {fromSlot} were moved into slot {request.Target.Slot}.");
            else Log.Warn($"Pokémon of slot {fromSlot} were to be moved into slot {request.Target.Slot}: {moved}.");
            // Whatever was written, the cards show it, and an autosave the move took away is offered no longer
            // (a move stopped half way has written a slot too)
            flow.TitleScreen.Renew(TitleCards());
            flow.MigrateScreen.Finish(moved);
            return moved;
        }
        // A battle suspended beside the slot is taken up from the save as it began: the six, and the ledger's word that
        // they came, would be gone once it is taken up and saved (as a move between slots and HOME refuse such a slot)
        if (BattleSuspension.Exists(paths, request.Target.Slot))
        {
            Log.Warn($"Pokémon were to be brought into slot {request.Target.Slot}, which has a battle suspended beside it; nothing was brought.");
            flow.MigrateScreen.Finish(MigrationBlock.Suspended);
            return MigrationBlock.Suspended;
        }
        var fresh = SaveSlots.Read(paths, request.Target.Slot).Save;
        var block = MigrationBlock.CouldNotSave;
        if (fresh != null && request.Source.Save is { } source)
        {
            block = Migration.Bring(fresh, source, request.Six, MigrationNow);
            if (block == MigrationBlock.None && !SaveSlots.Write(paths, request.Target.Slot, fresh))
            {
                Log.Warn($"Pokémon were to be brought into slot {request.Target.Slot}, but its save could not be written; nothing was brought.");
                block = MigrationBlock.CouldNotSave;
            }
            if (block == MigrationBlock.None)
            {
                request.Target.Save.Pastimes = fresh.Pastimes;
                // The slot's autosave is its game from before the six came (plan 12 · Q3): taken up after this, it
                // would have neither them nor the ledger's word that they came, and they could be brought again
                AutosaveFile.ClearFor(paths, request.Target.Slot);
                flow.TitleScreen.Renew(TitleCards());
                Log.Info($"{request.Six.Count} Pokémon of {request.Source.Name} were brought into slot {request.Target.Slot}.");
            }
        }
        flow.MigrateScreen.Finish(block);
        return block;
    }
}
