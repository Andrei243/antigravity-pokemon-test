using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    /// <summary>
    /// Decision 10 of plan 50 in numbers (<c>INPLACE_PART=order</c>, no shots): every move the open regions' wild Pokémon
    /// and trainers know, the most met first, into <c>il_order.txt</c>. A zone counts once, shared out among its rows by
    /// their weights (each at the middle of its levels, with the moves the game gives it there); every Pokémon of a
    /// trainer counts once. The rows a batch has staged already (<c>MoveStaging.BatchOf</c>) name it; the next batch takes
    /// the first that name none.
    /// </summary>
    void InPlaceOrder()
    {
        var met = new Dictionary<string, (double Wild, double Trained)>(StringComparer.Ordinal);
        void Count(Pokemon p, double wild, double trained)
        {
            foreach (var move in p.Moves)
            {
                var (w, t) = met.GetValueOrDefault(move.Data.Name);
                met[move.Data.Name] = (w + wild, t + trained);
            }
        }
        foreach (string id in new[] { "Paldea", "Galar", "Carpathia" })
        {
            var region = RegionDatabase.Get(id)!;
            foreach (var map in OpenRegions.Load(region, withLand: false))
                foreach (var zone in map.Zones)
                    foreach (var rows in new[] { zone.Slots, zone.Rustle, zone.Fishing })
                    {
                        if (rows == null) continue;
                        double all = rows.Sum(r => r.Weight);
                        foreach (var row in rows) Count(LandMon(row.Species, (row.MinLevel + row.MaxLevel) / 2), row.Weight / Math.Max(1.0, all), 0);
                    }
            foreach (var trainer in TrainerDatabase.OfRegion(id))
                foreach (var p in TrainerDatabase.PartyOf(trainer).Members) Count(p, 0, 1);
        }
        var lines = met.OrderByDescending(m => m.Value.Wild + m.Value.Trained).ThenBy(m => m.Key, StringComparer.Ordinal).Select((m, i) =>
        {
            var data = MoveDatabase.Get(m.Key)!;
            return $"{i + 1}\t{m.Key}\t{m.Value.Wild:0.0}\t{m.Value.Trained:0}\t{data.Category}\t{data.Type}\t{MoveStaging.WayOf(data, data.Target is MoveTarget.User or MoveTarget.UserSide)}\t{MoveStaging.BatchOf(m.Key) ?? "-"}";
        }).ToList();
        File.WriteAllLines(Path.Combine(outDir, "il_order.txt"), lines.Prepend("rank\tmove\twild\ttrained\tcategory\ttype\tway\tbatch"));
        Console.WriteLine($"  {lines.Count} moves are met in the open regions, into il_order.txt");
    }
}
