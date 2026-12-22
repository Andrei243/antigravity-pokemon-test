using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Story;

/// <summary>
/// The command of plan 39 · CR1: <c>craft</c>, the crafting kit and its pouch of materials. <c>has</c> asks whether the
/// kit is in the bag (<c>RESULT</c> 1 or 0); <c>give kit</c> puts the kit in the bag once and sets
/// <c>FLAG_GOT_CRAFTING_KIT</c> (<c>RESULT</c> 1, or 0 when it was held already); <c>give "Soft Fluff" 3</c> adds to the
/// pouch (<c>RESULT</c> how many fitted, 999 of a kind at most), <c>take</c> removes (<c>RESULT</c> 1, or 0 and nothing
/// taken with fewer), <c>count</c> says how many are held, <c>open</c> looks into the kit, and <c>tm</c> (plan 39 · CR4, from a
/// PC) looks into it on the TM maker's tab (<c>RESULT</c> 1, or 0 and nothing opened without the kit). Plan 39 · CR3's
/// apprentice asks <c>tradable</c> (<c>RESULT</c> 1 with three of some type's common material held, <c>{material}</c> naming
/// it) and <c>trade</c> (three of it for one of its type's rare, <c>{material}</c> naming the rare). CR6's <c>pantry</c> opens
/// the kit on the pantry's goods for sale, CR8's <c>crosses</c> (the workshop garden's keeper) on its table of crosses, and <c>meal "&lt;dish&gt;" [grade]</c> serves a dish to the team there and then
/// (<c>RESULT</c> 1 when it started its power). A material is named by its
/// id or its English name; <c>{material}</c> says the last one named in the chosen language and <c>{materials}</c> the
/// number. A host that keeps no pouch does nothing and answers 0.
/// </summary>
public sealed partial class ScriptRunner
{
    private string materialId = "";
    private int materialCount;
    private readonly System.Collections.Generic.List<ItemData> crammed = new();

    /// <summary>Whether the crafting kit is in the bag: nothing of plan 39 happens without it.</summary>
    private bool HasCraftingKit() => ItemDatabase.Get(GameEngine.CraftingKitItem) is { } kit && host.Bag.GetQuantity(kit) > 0;

    private void CraftCommand(Instruction i)
    {
        var kit = ItemDatabase.Get(GameEngine.CraftingKitItem);
        bool held = kit != null && host.Bag.GetQuantity(kit) > 0;
        if (i.Name == "has")
        {
            Result = held ? 1 : 0;
            return;
        }
        if (i.Name == "give" && i.Other == "kit")
        {
            Result = 0;
            if (kit == null || held) return;
            host.Bag.AddItem(kit, 1);
            host.Story.Set(GameEngine.CraftingKitFlag);
            lastItem = kit.Name;
            Result = 1;
            return;
        }
        // The cram-o-matic (plan 33 · GL8): emptied (what was in it back into the bag), an item of the bag the last `chooseitem` chose dropped in (RESULT how many
        // are in, 0 where none was chosen), and worked (RESULT 1 and {item} what came out, into the bag; 0 with fewer than four).
        // It is no part of the kit
        if (i.Name == "cram")
        {
            Result = 0;
            switch (i.Other)
            {
                case "empty":
                    foreach (var back in crammed) host.Bag.AddItem(back, 1);
                    crammed.Clear();
                    break;
                case "add":
                    if (host.ChosenItem is not { } name || ItemDatabase.Get(name) is not { } chosen || host.Bag.GetQuantity(chosen) <= 0) break;
                    host.Bag.RemoveItem(chosen, 1);
                    crammed.Add(chosen);
                    Result = crammed.Count;
                    break;
                default:
                    if (crammed.Count != CramOMatic.Slots) break;
                    var made = ItemDatabase.Get(CramOMatic.Cram(crammed, host.Random))!;
                    crammed.Clear();
                    host.Bag.AddItem(made, 1);
                    lastItem = made.Name;
                    Result = 1;
                    break;
            }
            return;
        }
        var pouch = host.Crafting?.Pouch;
        // A pattern of the kit (plan 46 · CP13): learned once (RESULT 1 when new, 0 when known already), with or without
        // the kit in the bag, which is only what makes it; asked with `knows`. A host that keeps no kit answers 0
        if (i.Name is "learn" or "knows")
        {
            var state = host.Crafting;
            Result = state == null ? 0 : i.Name == "learn" ? (state.Learn(i.Other) ? 1 : 0) : (state.Patterns.Contains(i.Other) ? 1 : 0);
            return;
        }
        // The TM maker of a PC (plan 39 · CR4): the kit's screen on its TMs tab; nothing without the kit in the bag
        if (i.Name == "tm")
        {
            Result = held && pouch != null ? 1 : 0;
            if (Result == 1) host.Open(ScriptScreen.Crafting, Subject, "tm");
            return;
        }
        // A gathering spot of the field (plan 39 · CR2): RESULT 1 with something taken today, `{material}` and
        // `{materials}` naming it, or 0 when it has been picked today. Nothing, and no draw, without the kit
        if (i.Name == "gather")
        {
            Result = 0;
            if (!held || pouch == null || Subject?.GatherKind is not { } kind) return;
            string spot = Gathering.KeyOf(Subject.ScriptFile ?? place, Subject.Key ?? Subject.Name);
            if (Gathering.Pick(host.Crafting!, spot, kind, ApricornBox.DayOf(GameClock.Today), host.Chance) is not { } found) return;
            (materialId, materialCount) = (found.Id, found.Count);
            Result = 1;
            return;
        }
        // A tree cut or a rock smashed with the kit in the bag (plan 39 · CR2): one time in three, a piece of its
        // material (RESULT 1, `{material}` naming it); without the kit nothing and no draw
        if (i.Name == "cleared")
        {
            Result = 0;
            if (!held || pouch == null) return;
            if (Gathering.Cleared(pouch, i.Other == "tree", host.Chance) is not { } left) return;
            (materialId, materialCount) = (left.Id, left.Count);
            Result = 1;
            return;
        }
        if (i.Name == "open")
        {
            if (pouch != null) host.Open(ScriptScreen.Crafting, Subject);
            return;
        }
        // The workshop's pantry counter (plan 39 · CR6): the kit's screen on its PANTRY tab, which sells into the pouch
        if (i.Name == "pantry")
        {
            Result = held && pouch != null ? 1 : 0;
            if (Result == 1) host.Open(ScriptScreen.Crafting, Subject, "pantry");
            return;
        }
        // A Paldean deli's counter (plan 34 · PD7): the pantry's goods for a picnic's sandwiches, sold into the pouch with
        // no kit needed, on the kit's own PANTRY screen
        if (i.Name == "deli")
        {
            Result = pouch != null ? 1 : 0;
            if (Result == 1) host.Open(ScriptScreen.Crafting, Subject, "pantry");
            return;
        }
        // The workshop garden's keeper (plan 39 · CR8): the kit's screen on its CROSSES tab, the table of what crosses
        if (i.Name == "crosses")
        {
            Result = held && pouch != null ? 1 : 0;
            if (Result == 1) host.Open(ScriptScreen.Crafting, Subject, "crosses");
            return;
        }
        // A dish eaten there and then (plan 39 · CR6; CR7's waiters): the team heals and is cured by the grade, and the
        // dish's power starts where the host keeps powers. A type's encounters is of the Normal type, there being no berry
        if (i.Name == "meal")
        {
            var dish = Meals.Dish(i.Other)!;
            var served = Meals.Serve(host.Party, dish, (DishGrade)i.Number, host.Powers, visit: null, PokemonType.Normal);
            Result = served.Power != null ? 1 : 0;
            return;
        }
        // The workshop's apprentice (plan 39 · CR3): three of the most-held common material for one of its type's rare
        if (i.Name == "tradable")
        {
            var common = pouch == null ? null : Crafting.Tradable(pouch);
            Result = common != null ? 1 : 0;
            if (common != null) (materialId, materialCount) = (common.Id, Crafting.TradeCommons);
            return;
        }
        if (i.Name == "trade")
        {
            var rare = pouch == null ? null : Crafting.Trade(pouch);
            Result = rare != null ? 1 : 0;
            if (rare != null) (materialId, materialCount) = (rare.Id, 1);
            return;
        }
        if (i.Other.Length > 0) materialId = i.Other;
        if (pouch == null)
        {
            Result = 0;
            return;
        }
        switch (i.Name)
        {
            case "give":
                materialCount = Result = pouch.Add(i.Other, i.Number);
                break;
            case "take":
                Result = pouch.Take(i.Other, i.Number) ? 1 : 0;
                materialCount = Result == 1 ? i.Number : 0;
                break;
            case "count":
                materialCount = Result = pouch.Count(i.Other);
                break;
        }
    }
}
