using PokemonPlatinumEngine.OpenWorld;

namespace OpenWorldBake;

/// <summary>
/// The land nobody comes to, made wild (style guide, "The land made livelier", "Wild land"): a region's hills are drawn
/// as plateaus with straight sides and level tops, and this lays gullies into their faces and ridges over their backs.
/// It is a rule, not a description: the ground a body may come to is found first, by a flood over the land from
/// everything the places stand on it (markers, doors, people, solids, monuments, trees, zones) and from the roads, and
/// that ground, with what lies near a carve or an addition, keeps its height to the last bit.
/// </summary>
public sealed class Wilds
{
    /// <summary>The raster's cell, metres.</summary>
    const double Cell = 1;

    /// <summary>How much a metre along the ground may rise and still count as come to: steeper than anything walked (40° is 0.84).</summary>
    const double Climb = 1.2;

    /// <summary>How much a metre a face rises on both its sides: a little over what is walked, so ground that is climbed by no one bounds what is come to, whichever way it lies along the raster.</summary>
    const double FaceIs = 0.9;

    /// <summary>How far a metre along may fall and still count as come to: off a cliff higher than that nobody is meant to go, so a town on a height gives no claim to the hills under it.</summary>
    const double Drop = 2.5;

    /// <summary>How high and how far a mount's leap reaches, a little more than its rules give it.</summary>
    const double Leap = 2.8;
    const int LeapCells = 4;

    /// <summary>A face lower than this is left as drawn, and one <see cref="FullFace"/> higher is worked whole: over a mount's leap where there is one.</summary>
    readonly double lowFace;
    const double FullFace = 3;

    /// <summary>How near the middle of a passage a spur may come: a floor keeps at least this much either side of its middle.</summary>
    const double Passage = 9;

    readonly double x0, z0;
    readonly int width, depth;
    readonly float[] away;     // how far a column lies from ground come to; below nought on that ground, from where nobody comes
    readonly float[] floor;    // the height of the ground come to at its nearest
    readonly float[] top;      // the height of the hill behind the nearest face
    readonly float[] back;     // the hills' height well behind their faces
    readonly float[] bay;      // how far, in metres, a floor may open into the hill beside it
    readonly float[] cut;      // how much of a gully may be laid there (nought near carves and through thin walls)
    readonly float[] spur;     // how far, in metres, a spur may stand out over the floor there
    readonly float[] lift;     // how much of the ridges' rise
    readonly float[] dry;      // nought on water, one some metres from it
    readonly float[] depthIn;  // how deep the wild is round about, up to 26 m off: how far a slope may run back
    readonly float[] soft;     // how much a face there may be a hillside or stand in ledges: nought by a fall, on climbed rock and where the region wants its crags
    readonly float[] under;    // the floors' height round about, eased: how much a saddle may take
    readonly float[] step;     // the highest floor within some metres: a wall between two places stands over it
    readonly float[] still;    // how far from rock that is climbed
    readonly float[] plain;    // how far from that and from whatever stands on the land: a face there keeps its drawn line
    readonly double hills;     // the share of the faces that are green hillsides
    readonly bool[]? shut;     // where the flood doesn't go
    readonly double rise, gullies;

    /// <summary>How many columns of a metre the flood came to, for the command's report.</summary>
    public int Reached { get; private set; }

    public Wilds(TerrainWorld land, RegionDescription description, double rise, double gullies, bool propose = false)
    {
        var asked = description.World.Wilds ?? new WildsFile();
        hills = asked.Hills;
        this.rise = rise; this.gullies = gullies;
        x0 = land.MinX; z0 = land.MinZ;
        width = (int)(land.ChunksX * land.ChunkSize / Cell) + 1;
        depth = (int)(land.ChunksZ * land.ChunkSize / Cell) + 1;
        var height = new float[width * depth];
        var climbable = new bool[width * depth];
        var kept = new bool[width * depth];
        var wet = new bool[width * depth];
        ground = height;
        bool mount = description.World.Mount;
        lowFace = mount ? 3.2 : 1.6;
        Parallel.For(0, depth, j =>
        {
            for (int i = 0; i < width; i++)
            {
                int k = j * width + i;
                double x = x0 + i * Cell, z = z0 + j * Cell;
                double h = land.Height(x, z);
                height[k] = (float)h;
                if (land.WaterAt(x, z) is { } level && level > h) kept[k] = wet[k] = true;
                if (!mount) continue;
                foreach (var paint in land.Paint)
                    if (paint.Holds(new D3(x, h, z), false)) { climbable[k] = paint.Cover == Cover.ClimbableRock; break; }
                if (climbable[k]) kept[k] = true;
            }
        });

        // Where no area is, nobody comes (a region that says so): a wall the flood doesn't pass
        if (description.World.Wilds?.OutsideAreas == true)
        {
            var areas = description.World.Areas.Select(a => a.Polygon.Select(p => new P2(p[0], p[1])).ToList()).ToList();
            shut = new bool[width * depth];
            Parallel.For(0, depth, j => { for (int i = 0; i < width; i++) shut[j * width + i] = !areas.Any(a => Flat.Inside(a, x0 + i, z0 + j) || Flat.ToPolygon(a, x0 + i, z0 + j) < 1); });
        }
        var seeds = Seeds(land, description, height, kept);
        var things = (bool[])kept.Clone();
        foreach (int k in seeds.Take(placed)) things[k] = true;
        foreach (int k in seeds) kept[k] = true;
        var come = Flood(height, climbable, seeds, mount);
        Reached = come.Count(c => c);
        var (outside, nearest) = Distances(come);
        floor = new float[come.Length];
        for (int k = 0; k < come.Length; k++) floor[k] = height[nearest[k]];
        var (inside, wall) = Distances(come.Select(c => !c).ToArray());
        away = new float[come.Length];
        for (int k = 0; k < come.Length; k++) away[k] = come[k] ? 0.5f - inside[k] : outside[k] - 0.5f;

        // The hill behind a face: the land a few metres in from its edge, smoothed
        var (toTop, behind) = Distances(outside.Select(d => d is >= 4 and < 900).ToArray());
        var raw = new float[come.Length];
        for (int k = 0; k < come.Length; k++) raw[k] = toTop[k] < 900 ? height[behind[k]] : height[k];
        top = Blurred(raw, 3);

        // The hills' own backs with the seams between two plateaus and the hollows nobody sees eased out of them
        var near12 = Blurred(raw, 12); var near40 = Blurred(raw, 40);
        back = new float[come.Length];
        for (int k = 0; k < come.Length; k++) back[k] = Math.Max(near12[k], near40[k] - 1.5f);

        // Where a floor is narrow (a gate, a lane between two walls) nothing stands out into it: what no disc of the
        // passage's width covers, corners aside, and some metres round it
        var (toOpen, _) = Distances(inside.Select(d => d >= Passage).ToArray());
        var (toNarrow, _) = Distances(come.Select((c, k) => c && toOpen[k] > Passage + 5).ToArray());
        var (toKept, _) = Distances(kept);
        var (toWater, _) = Distances(wet);
        dry = toWater.Select(d => (float)Noise.SmoothStep(1, 6, d)).ToArray();
        var roomy = Largest(inside, 24);

        // A wall between two places is never cut: how deep the wild is within some metres says how much may be
        var deep = Largest(outside, 14);
        var broad = Largest(outside, 26);
        depthIn = broad;
        under = Blurred(floor, 24);
        step = Blurred(Largest(floor, 10), 4);

        // What must keep the land round it as drawn: rock that is climbed alone. The floors' own things, roads and zones
        // need nothing more (a zone's polygon runs up the hills beside it): no face is moved onto ground that is come to
        var (toStill, _) = Distances(climbable);
        still = toStill;
        var standing = (bool[])climbable.Clone();
        foreach (int k in seeds.Take(placed)) standing[k] = true;
        plain = Distances(standing).Away;
        var crags = new bool[width * depth];
        foreach (var area in description.World.Areas.Where(a => asked.Crags.Contains(a.Key)))
        {
            var polygon = area.Polygon.Select(p => new P2(p[0], p[1])).ToList();
            var (ax0, az0, ax1, az1) = Flat.Bounds(polygon);
            for (int j = Math.Max(0, (int)(az0 - z0)); j <= Math.Min(depth - 1, (int)(az1 - z0)); j++)
                for (int i = Math.Max(0, (int)(ax0 - x0)); i <= Math.Min(width - 1, (int)(ax1 - x0)); i++)
                    if (Flat.Inside(polygon, x0 + i, z0 + j)) crags[j * width + i] = true;
        }
        foreach (var (fx, fz) in falls)
        {
            int i = (int)Math.Round(fx - x0), j = (int)Math.Round(fz - z0);
            for (int dj = -14; dj <= 14; dj++)
                for (int di = -14; di <= 14; di++)
                    if (i + di >= 0 && j + dj >= 0 && i + di < width && j + dj < depth && di * di + dj * dj <= 196) crags[(j + dj) * width + i + di] = true;
        }
        var toCrags = Distances(crags).Away;
        soft = new float[come.Length];
        bay = new float[come.Length];
        cut = new float[come.Length]; lift = new float[come.Length];
        var room = new float[come.Length];
        var shapes = land.Carves.Concat(land.Additions).ToList();
        Parallel.For(0, depth, j =>
        {
            for (int i = 0; i < width; i++)
            {
                int k = j * width + i;
                if (inside[k] > 26) continue;
                double x = x0 + i * Cell, z = z0 + j * Cell, h = Math.Max(height[k], come[k] ? top[k] : 0);
                double near = double.MaxValue, nearTop = double.MaxValue;
                foreach (var s in shapes)
                {
                    var lo = s.Min; var hi = s.Max;
                    if (x < lo.X - 14 || x > hi.X + 14 || z < lo.Z - 14 || z > hi.Z + 14) continue;
                    for (double y = Math.Min(floor[k], height[k]); y <= h + 2; y += 2) near = Math.Min(near, s.Distance(new D3(x, y, z)));
                    nearTop = Math.Min(nearTop, s.Distance(new D3(x, h, z)));
                }
                double clear = Noise.SmoothStep(5, 12, near);
                if (come[k])
                    room[k] = (float)(clear * Math.Clamp(roomy[k] - Passage, 0, 22) * Noise.SmoothStep(6, 17, toKept[k]) * Noise.SmoothStep(3, 12, toNarrow[k]));
                else
                {
                    double still = Noise.SmoothStep(4, 11, hills > 0 ? toStill[k] : toKept[k]);
                    cut[k] = (float)(Noise.SmoothStep(7, 13, deep[k]) * clear * still);
                    soft[k] = (float)(clear * still * Noise.SmoothStep(14, 30, toCrags[k]));
                    bay[k] = (float)(11 * Noise.SmoothStep(15, 26, broad[k]) * Noise.SmoothStep(9, 20, near) * Noise.SmoothStep(6, 16, toKept[k]));
                    lift[k] = (float)(Noise.SmoothStep(3, 12, nearTop) * Noise.SmoothStep(3, hills > 0 ? 12 : 24, hills > 0 ? toStill[k] : toKept[k]));
                }
            }
        });
        // A spur that stands out over a floor is made as the hill behind it is: with its gullies, its ledges or its green
        // lean, and its broken top (without them it was a smooth drum with a flat lid)
        if (hills > 0)
            for (int k = 0; k < come.Length; k++)
                if (come[k] && inside[k] <= 16)
                {
                    int w = wall[k];
                    (cut[k], soft[k], lift[k], depthIn[k]) = (cut[w], soft[w], lift[w], Math.Max(depthIn[w], broad[k]));
                }
        // (the wild side of a face goes by what its floor allows, or a spur would stand off its own hill)
        for (int k = 0; k < come.Length; k++) if (!come[k]) room[k] = room[nearest[k]];
        spur = Blurred(room, 3);
        if (!propose) return;
        var toShape = new float[come.Length];
        Parallel.For(0, depth, j =>
        {
            for (int i = 0; i < width; i++)
            {
                double x = x0 + i, z = z0 + j, near = 1000;
                foreach (var s in shapes) near = Math.Min(near, Math.Max(Math.Max(s.Min.X - x, x - s.Max.X), Math.Max(s.Min.Z - z, z - s.Max.Z)));
                toShape[j * width + i] = (float)near;
            }
        });
        Proposed = Sites.Of(land, x0, z0, width, depth, away, height, top, Distances(things).Away, toNarrow, toShape);
    }

    /// <summary>
    /// The columns the flood begins at: whatever the places stand on the ground, and the roads; the wild Pokémon's zones
    /// are kept beside them. Round a thing only the ground at its own foot counts, never the top of a cliff it stands by.
    /// </summary>
    List<int> Seeds(TerrainWorld land, RegionDescription description, float[] height, bool[] kept)
    {
        var found = new List<int>();
        void Point(double x, double z, double? foot)
        {
            int i = (int)Math.Round((x - x0) / Cell), j = (int)Math.Round((z - z0) / Cell);
            if (i < 0 || j < 0 || i >= width || j >= depth) return;
            int k = j * width + i;
            if (foot is not { } y || Math.Abs(height[k] - y) <= 1.6) found.Add(k);
        }
        if (Directory.Exists(Path.Combine(description.Folder, OpenPlaceFiles.Folder)))
            foreach (var map in OpenPlaceFiles.LoadRegion(description.Folder, withLand: false))
            {
                void At(OpenPos p) => Point(p.X / 1000.0, p.Z / 1000.0, p.Y / 1000.0);
                void Box(OpenPos a, OpenPos b)
                {
                    for (double z = a.Z / 1000.0 - 3; z <= b.Z / 1000.0 + 3; z++)
                        for (double x = a.X / 1000.0 - 3; x <= b.X / 1000.0 + 3; x++) Point(x, z, a.Y / 1000.0);
                }
                foreach (var m in map.Markers) At(m.Pos);
                foreach (var p in map.People) At(p.Home);
                foreach (var s in map.Solids) Box(s.Min, s.Max);
                foreach (var m in map.Monuments) Box(m.Box.Min, m.Box.Max);
                foreach (var a in map.AirSpots) if (a.Kind == OpenAirKind.Waterfall) falls.Add((a.At.MetresX, a.At.MetresZ));
                foreach (var zone in map.Zones)
                {
                    var polygon = zone.Polygon.Select(p => new P2(p.X / 1000.0, p.Z / 1000.0)).ToList();
                    var (bx0, bz0, bx1, bz1) = Flat.Bounds(polygon);
                    for (int j = Math.Max(0, (int)(bz0 - z0)); j <= Math.Min(depth - 1, (int)(bz1 - z0)); j++)
                        for (int i = Math.Max(0, (int)(bx0 - x0)); i <= Math.Min(width - 1, (int)(bx1 - x0)); i++)
                            if (Flat.Inside(polygon, x0 + i, z0 + j)) kept[j * width + i] = true;
                }
            }
        placed = found.Count;
        foreach (var road in land.GradedRoads) foreach (var p in road.Line.Samples) Point(p.X, p.Z, null);
        return found;
    }

    /// <summary>What a body comes to: down no more than a <see cref="Drop"/>, up no steeper than <see cref="Climb"/>, up a climbable face and, mounted, over a leap onto level ground.</summary>
    bool[] Flood(float[] h, bool[] climbable, List<int> seeds, bool mount, bool note = true)
    {
        var come = new bool[h.Length];
        var queue = new Queue<int>();
        void Take(int k, int from = -1) { if (!come[k]) { come[k] = true; if (note) cameFrom[k] = from; queue.Enqueue(k); } }
        if (note) cameFrom = new int[h.Length];
        foreach (int k in seeds) { if (note) began.Add(k); Take(k); }
        // Ground that is a face whichever way it is crossed: steeper than anything walked on both its sides, so its foot and
        // its rim, level on one of them, are none. Going by the steps alone the flood went up every face that doesn't lie
        // along the raster, a little at a time along its slant, and a region of such hills was come to whole
        bool Face(int k, int i, int j)
        {
            if (i < 1 || j < 1 || i >= width - 1 || j >= depth - 1) return false;
            double gx = Math.Min(Math.Abs(h[k + 1] - h[k]), Math.Abs(h[k] - h[k - 1])), gz = Math.Min(Math.Abs(h[k + width] - h[k]), Math.Abs(h[k] - h[k - width]));
            return gx * gx + gz * gz > FaceIs * FaceIs;
        }
        bool Level(int i, int j)
        {
            if (i < 1 || j < 1 || i >= width - 1 || j >= depth - 1) return false;
            int k = j * width + i;
            double gx = (h[k + 1] - h[k - 1]) / 2, gz = (h[k + width] - h[k - width]) / 2;
            return gx * gx + gz * gz <= 0.84 * 0.84;
        }
        while (queue.Count > 0)
        {
            int k = queue.Dequeue(), i = k % width, j = k / width;
            for (int dj = -1; dj <= 1; dj++)
                for (int di = -1; di <= 1; di++)
                {
                    int ni = i + di, nj = j + dj;
                    if (di == 0 && dj == 0 || ni < 0 || nj < 0 || ni >= width || nj >= depth) continue;
                    int n = nj * width + ni;
                    if (come[n] || shut?[n] == true) continue;
                    double run = di != 0 && dj != 0 ? 1.4142135623730951 : 1;
                    if (climbable[n] || climbable[k]) { Take(n, k); continue; }
                    if (h[n] - h[k] <= Climb * run && h[k] - h[n] <= Drop && (h[k] - h[n] > 0.5 * run || !Face(n, ni, nj))) Take(n, k);
                }
            if (!mount) continue;
            for (int dj = -LeapCells; dj <= LeapCells; dj++)
                for (int di = -LeapCells; di <= LeapCells; di++)
                {
                    int ni = i + di, nj = j + dj;
                    if (ni < 0 || nj < 0 || ni >= width || nj >= depth) continue;
                    int n = nj * width + ni;
                    if (!come[n] && Math.Abs(h[n] - h[k]) <= Leap && Level(ni, nj)) Take(n, k);
                }
        }
        return come;
    }

    /// <summary>How far each column lies from one that holds, and which that is: the exact distances, a row and then a column at a time.</summary>
    (float[] Away, int[] Nearest) Distances(bool[] holds)
    {
        const double far = 1e12;
        var square = new double[holds.Length];
        var from = new int[holds.Length];
        for (int k = 0; k < holds.Length; k++) { square[k] = holds[k] ? 0 : far; from[k] = k; }
        void Line(int start, int step, int count)
        {
            var f = new double[count]; var g = new int[count];
            for (int q = 0; q < count; q++) { f[q] = square[start + q * step]; g[q] = from[start + q * step]; }
            var v = new int[count]; var z = new double[count + 1];
            int n = 0; v[0] = 0; z[0] = double.NegativeInfinity; z[1] = double.PositiveInfinity;
            for (int q = 1; q < count; q++)
            {
                double s;
                while (true)
                {
                    int p = v[n];
                    s = (f[q] + (double)q * q - (f[p] + (double)p * p)) / (2.0 * q - 2.0 * p);
                    if (s <= z[n] && n > 0) n--; else break;
                }
                if (s <= z[n]) { v[0] = q; z[0] = double.NegativeInfinity; z[1] = double.PositiveInfinity; n = 0; }
                else { n++; v[n] = q; z[n] = s; z[n + 1] = double.PositiveInfinity; }
            }
            n = 0;
            for (int q = 0; q < count; q++)
            {
                while (z[n + 1] < q) n++;
                int p = v[n];
                square[start + q * step] = (double)(q - p) * (q - p) + f[p];
                from[start + q * step] = g[p];
            }
        }
        Parallel.For(0, depth, j => Line(j * width, 1, width));
        Parallel.For(0, width, i => Line(i, width, depth));
        var d = new float[holds.Length];
        for (int k = 0; k < d.Length; k++) d[k] = (float)(Math.Sqrt(Math.Min(square[k], 1e6)) * Cell);
        return (d, from);
    }

    /// <summary>Each value's mean with those within some cells of it.</summary>
    float[] Blurred(float[] values, int reach)
    {
        var across = new float[values.Length]; var mean = new float[values.Length];
        Parallel.For(0, depth, j =>
        {
            for (int i = 0; i < width; i++)
            {
                double sum = 0; int n = 0;
                for (int q = Math.Max(0, i - reach); q <= Math.Min(width - 1, i + reach); q++, n++) sum += values[j * width + q];
                across[j * width + i] = (float)(sum / n);
            }
        });
        Parallel.For(0, width, i =>
        {
            for (int j = 0; j < depth; j++)
            {
                double sum = 0; int n = 0;
                for (int q = Math.Max(0, j - reach); q <= Math.Min(depth - 1, j + reach); q++, n++) sum += across[q * width + i];
                mean[j * width + i] = (float)(sum / n);
            }
        });
        return mean;
    }

    /// <summary>The largest value within some cells of each, along the rows and then the columns.</summary>
    float[] Largest(float[] values, int reach)
    {
        var across = new float[values.Length]; var most = new float[values.Length];
        Parallel.For(0, depth, j =>
        {
            for (int i = 0; i < width; i++)
            {
                float m = 0;
                for (int n = Math.Max(0, i - reach); n <= Math.Min(width - 1, i + reach); n++) m = Math.Max(m, values[j * width + n]);
                across[j * width + i] = m;
            }
        });
        Parallel.For(0, width, i =>
        {
            for (int j = 0; j < depth; j++)
            {
                float m = 0;
                for (int n = Math.Max(0, j - reach); n <= Math.Min(depth - 1, j + reach); n++) m = Math.Max(m, across[n * width + i]);
                most[j * width + i] = m;
            }
        });
        return most;
    }

    public int Columns => width * depth;

    /// <summary>
    /// The land made wild from above, a pixel to a metre: lit from the north-west, steep faces brown, water blue, white
    /// where the flood began. And how the places hang together: from a spread of the flood's beginnings, how many of the
    /// others a body came to over the land as drawn and doesn't over the land made wild (none, or a spur shuts a way).
    /// </summary>
    public (PokemonPlatinumEngine.Graphics.PixelCanvas Picture, List<(double X, double Z)> Lost) Judge(TerrainWorld land, bool mount)
    {
        var drawn = new float[width * depth]; var wild = new float[width * depth]; var climbable = new bool[width * depth];
        land.Wilds = null;
        Parallel.For(0, depth, j => { for (int i = 0; i < width; i++) drawn[j * width + i] = (float)land.Height(x0 + i, z0 + j); });
        land.Wilds = this;
        Parallel.For(0, depth, j => { for (int i = 0; i < width; i++) wild[j * width + i] = (float)Apply(x0 + i, z0 + j, drawn[j * width + i]); });
        if (mount)
            Parallel.For(0, depth, j =>
            {
                for (int i = 0; i < width; i++)
                    foreach (var paint in land.Paint)
                        if (paint.Holds(new D3(x0 + i, drawn[j * width + i], z0 + j), false)) { climbable[j * width + i] = paint.Cover == Cover.ClimbableRock; break; }
            });
        var starts = began.ToList();
        var lost = new HashSet<int>();
        for (int n = 0; n < 12 && starts.Count > 0; n++)
        {
            var one = new List<int> { starts[(int)((long)n * (starts.Count - 1) / 11)] };
            var before = Flood(drawn, climbable, one, mount, false); var after = Flood(wild, climbable, one, mount, false);
            foreach (int k in starts) if (before[k] && !after[k]) lost.Add(k);
        }
        var canvas = new PokemonPlatinumEngine.Graphics.PixelCanvas(width, depth);
        for (int j = 1; j < depth - 1; j++)
            for (int i = 1; i < width - 1; i++)
            {
                int k = j * width + i;
                double gx = (wild[k + 1] - wild[k - 1]) / 2, gz = (wild[k + width] - wild[k - width]) / 2, slope = Math.Sqrt(gx * gx + gz * gz);
                double light = Math.Clamp(0.75 + (gx + gz) / (1 + slope) * 0.45, 0.25, 1.25);
                var (r, g, b) = land.WaterAt(x0 + i, z0 + j) is { } level && level > wild[k] ? (60.0, 110.0, 190.0) : slope > 0.84 ? (150.0, 120.0, 95.0) : (95.0, 160.0, 80.0);
                if (drawn[k] != wild[k] && slope <= 0.84) (r, g, b) = (120, 150, 90);
                canvas.Set(i, j, new Raylib_cs.Color((byte)Math.Min(255, r * light), (byte)Math.Min(255, g * light), (byte)Math.Min(255, b * light), (byte)255));
            }
        foreach (int k in began) canvas.Set(k % width, k / width, lost.Contains(k) ? new Raylib_cs.Color((byte)255, (byte)0, (byte)0, (byte)255) : new Raylib_cs.Color((byte)240, (byte)240, (byte)240, (byte)255));
        return (canvas, lost.OrderBy(k => k).Select(k => (x0 + k % width, z0 + k / width)).ToList());
    }

    int placed;     // how many of the flood's beginnings are things that stand there (the rest are the roads')

    /// <summary>The places a landmark could stand (<see cref="Sites"/>), a line to each.</summary>
    public string Proposed { get; private set; } = "";

    /// <summary>The land made wild as numbers for a tool that lays things on it: the corner, the size, then each column's height and how far it lies inside the ground come to (below nought) or outside.</summary>
    public void WriteGround(TerrainWorld land, string path)
    {
        using var to = new BinaryWriter(File.Create(path));
        to.Write((float)x0); to.Write((float)z0); to.Write(width); to.Write(depth);
        for (int j = 0; j < depth; j++)
            for (int i = 0; i < width; i++) to.Write((float)land.Height(x0 + i, z0 + j));
        foreach (float a in away) to.Write(a);
    }

    readonly List<int> began = new();
    readonly float[] ground;                                // the land's height as it was drawn
    int[] cameFrom = Array.Empty<int>();                    // which column the flood came to each from
    readonly List<(double X, double Z)> falls = new();     // the pools under waterfalls: their cliffs stay cliffs

    /// <summary>
    /// How much of a green hillside the face at a column is, nought for a cliff: broad stretches of it, some sixty metres
    /// each, by the region's share, where the hill behind is deep enough to lean back.
    /// </summary>
    public double Hillside(double x, double z)
    {
        if (hills <= 0) return 0;
        double wave = 0.75 * Noise.Smooth(x / 62, z / 62, 90) + 0.25 * Noise.Smooth(x / 23, z / 23, 92), over = 0.70 - 0.42 * hills;
        double fx = (x - x0) / Cell, fz = (z - z0) / Cell;
        return Noise.SmoothStep(over - 0.05, over + 0.05, wave) * Read(soft, fx, fz) * Noise.SmoothStep(7.5, 12, Read(depthIn, fx, fz));
    }

    /// <summary>The land the rule knows, in metres.</summary>
    public (double X0, double Z0, double X1, double Z1) Bounds => (x0, z0, x0 + (width - 1) * Cell, z0 + (depth - 1) * Cell);

    /// <summary>How far a column lies from rock that is climbed.</summary>
    public double FromKept(double x, double z) => Read(still, (x - x0) / Cell, (z - z0) / Cell);

    /// <summary>How far a column lies from rock that is climbed and from whatever a place stands on the land (a house, a statue, a person).</summary>
    public double FromThings(double x, double z) => Read(plain, (x - x0) / Cell, (z - z0) / Cell);

    /// <summary>The height of the floors round about a column.</summary>
    public double Floor(double x, double z) => Read(under, (x - x0) / Cell, (z - z0) / Cell);

    /// <summary>Which faces are what, from above, and their shares: green a hillside, yellow in ledges, brown a crag with its gullies, red left as drawn, orange a wall between two floors a body comes to; over it the floors, pale.</summary>
    public (PokemonPlatinumEngine.Graphics.PixelCanvas Picture, string Shares) Faces()
    {
        var canvas = new PokemonPlatinumEngine.Graphics.PixelCanvas(width, depth);
        var many = new int[4];
        for (int j = 0; j < depth; j++)
            for (int i = 0; i < width; i++)
            {
                int k = j * width + i;
                double x = x0 + i * Cell, z = z0 + j * Cell;
                bool face = away[k] is > 0 and < 5 && top[k] - floor[k] > lowFace;
                int kind = !face ? -1 : cut[k] < 0.3 ? 3 : Hillside(x, z) > 0.4 ? 0 : soft[k] > 0.5 && Noise.Smooth(x / 41, z / 41, 93) > 0.48 && top[k] - floor[k] > 11 ? 1 : 2;
                if (kind >= 0) many[kind]++;
                canvas.SetRaw(i, j, kind switch
                {
                    0 => new Raylib_cs.Color(60, 200, 70, 255), 1 => new Raylib_cs.Color(240, 220, 60, 255), 2 => new Raylib_cs.Color(150, 105, 70, 255), 3 => new Raylib_cs.Color(230, 40, 40, 255),
                    _ => away[k] <= 0 ? new Raylib_cs.Color(214, 224, 206, 255) : new Raylib_cs.Color(96, 118, 92, 255)
                });
            }
        double all = Math.Max(1, many.Sum());
        return (canvas, $"faces: {many[0] / all:0%} hillsides, {many[1] / all:0%} in ledges, {many[2] / all:0%} crags, {many[3] / all:0%} left as drawn");
    }

    /// <summary>
    /// The rule held to the navigation mesh of the region's last bake: how many of the polygons a body comes to on foot (or
    /// mounted, but not gliding) from where the flood began lie on ground the rule takes for wild, and where the first
    /// ones are. A drop onto a hill's back is none: nobody is meant there.
    /// </summary>
    public (int Come, List<(double X, double Y, double Z)> Wrong) Against(OpenNavMesh nav, bool mount)
    {
        var allowed = OpenNavMesh.Allowed(mount ? MovementGrants.Swim | MovementGrants.HighJump | MovementGrants.Climb : MovementGrants.Swim, mount);
        var seen = new bool[nav.Polygons.Count]; var queue = new Queue<int>();
        foreach (int k in began.Where((_, n) => n % 9 == 0))
            if (nav.PolygonAt(new OpenPos(Mm.Of(x0 + k % width), Mm.Of(floor[k] + 0.1), Mm.Of(z0 + k / width))) is { } p && !seen[p]) { seen[p] = true; queue.Enqueue(p); }
        while (queue.Count > 0)
        {
            int at = queue.Dequeue();
            foreach (int l in nav.LinksFrom(at))
            {
                var link = nav.Links[l];
                if ((link.Flags & ~allowed) != 0 || (link.Flags & (OpenNavFlags.Drop | OpenNavFlags.Glide)) != 0 || seen[link.To]) continue;
                seen[link.To] = true; queue.Enqueue(link.To);
            }
        }
        var wrong = new List<(double, double, double)>();
        int come = 0;
        foreach (var p in nav.Polygons)
        {
            if (!seen[p.Id]) continue;
            come++;
            double x = p.Hub.MetresX, y = p.Hub.MetresY, z = p.Hub.MetresZ;
            // (a cave's floor lies under the wild and is none of its business)
            if (Away(x, z) > 1.5 && y > Read(floor, (x - x0) / Cell, (z - z0) / Cell) - 1 && y > Read(top, (x - x0) / Cell, (z - z0) / Cell) - 3) wrong.Add((x, y, z));
        }
        return (come, wrong);
    }

    /// <summary>
    /// How a column that counts as come to was come to, back to where the flood began: each place on the way where it rose
    /// or fell by a storey, the last first. A wall's top that is kept as drawn though nobody is meant there tells here
    /// which ramp or which thing left standing let the flood up.
    /// </summary>
    public string Way(double x, double z)
    {
        int k = (int)Math.Round((z - z0) / Cell) * width + (int)Math.Round((x - x0) / Cell);
        if (away[k] > 0) return "never come to";
        var said = new List<string>();
        double told = double.NaN;
        while (true)
        {
            bool last = cameFrom[k] < 0;
            if (double.IsNaN(told) || last || Math.Abs(ground[k] - told) >= 4) { told = ground[k]; said.Add($"{x0 + k % width:0},{z0 + k / width:0} at {told:0.0}"); }
            if (last || said.Count > 14) break;
            k = cameFrom[k];
        }
        return "come to by " + string.Join(" < ", said);
    }

    /// <summary>What the rule makes of a column, for whoever looks for why a face came out as it did.</summary>
    public string Tell(double x, double z)
    {
        double fx = (x - x0) / Cell, fz = (z - z0) / Cell;
        return $"away {Read(away, fx, fz),5:0.0} floor {Read(floor, fx, fz),5:0.0} top {Read(top, fx, fz),5:0.0} back {Read(back, fx, fz),5:0.0} cut {Read(cut, fx, fz):0.00} soft {Read(soft, fx, fz):0.00} deep {Read(depthIn, fx, fz),4:0} lift {Read(lift, fx, fz):0.00} hill {Hillside(x, z):0.00}";
    }

    /// <summary>How far a column lies from the ground come to, in metres: below nought on it.</summary>
    public double Away(double x, double z) => Read(away, (x - x0) / Cell, (z - z0) / Cell);

    double Read(float[] a, double fx, double fz)
    {
        int i = Math.Clamp((int)Math.Floor(fx), 0, width - 2), j = Math.Clamp((int)Math.Floor(fz), 0, depth - 2);
        double tx = Math.Clamp(fx - i, 0, 1), tz = Math.Clamp(fz - j, 0, 1);
        int k = j * width + i;
        return (a[k] * (1 - tx) + a[k + 1] * tx) * (1 - tz) + (a[k + width] * (1 - tx) + a[k + width + 1] * tx) * tz;
    }

    /// <summary>A noise that is one along winding lines and falls away either side of them.</summary>
    static double Crest(double x, double z, int salt) => 1 - Math.Abs(2 * Noise.Smooth(x, z, salt) - 1);

    /// <summary>The land's height at a column once it is made wild; <paramref name="h"/> itself wherever a body must come.</summary>
    public double Apply(double x, double z, double h)
    {
        // The cliff a waterfall comes down stands sheer as it was drawn, a notch in the broken skyline: over ledges and
        // a slope the water ran sideways between two falls
        double sheer = 1;
        foreach (var (fx, fz) in falls)
        {
            double dx = x - fx, dz = z - fz, d2 = dx * dx + dz * dz;
            if (d2 < Sheer * Sheer) sheer = Math.Min(sheer, Noise.SmoothStep(Sheer * 0.6, Sheer, Math.Sqrt(d2)));
        }
        return sheer <= 0 ? h : h + (Made(x, z, h) - h) * sheer;
    }

    /// <summary>How far from the middle of its pool a waterfall's cliff is left as drawn, in metres; whole to three fifths of it.</summary>
    const double Sheer = 26;

    double Made(double x, double z, double h)
    {
        double fx = (x - x0) / Cell, fz = (z - z0) / Cell;
        double d = Read(away, fx, fz);
        if (d < -26) return h;
        double land = Read(dry, fx, fz), drawn = h;
        if (land <= 0) return h;
        double room = Read(spur, fx, fz);
        // A drawn wall begins between the last column come to and the first that isn't: left there, its foot stood as a
        // fin half a metre thick and as tall as a person before the slope that took the wall's place
        if (d > -0.9 && d <= 1)
        {
            double foot = Read(floor, fx, fz) + 0.2, over = Read(top, fx, fz) - foot;
            if (h > foot) h += (foot - h) * Math.Max(Read(cut, fx, fz), Noise.SmoothStep(0.5, 3, room)) * Noise.SmoothStep(lowFace, lowFace + FullFace, over) * Noise.SmoothStep(-0.9, -0.4, d) * land;
        }
        // How far a spur stands out over the floor here: broad ones a valley winds between, small ones on them
        double stands = room < 0.5 ? 0 : room * (0.8 * Noise.SmoothStep(0.3, 0.72, Noise.Smooth(x / 34, z / 34, 70)) + 0.2 * Noise.Smooth(x / 9, z / 9, 79));
        double s = d + stands;
        if (s <= 0.3) return h;
        double low = d <= 0 ? h : Read(floor, fx, fz), hill = Read(top, fx, fz);
        // Behind the face the hill is its own height; at the face, and on a spur, that of the land just behind it
        double high = hill + (h - hill) * Noise.SmoothStep(3, 8, d);
        high += (Read(back, fx, fz) - high) * Noise.SmoothStep(8, 20, d);
        double free = Read(lift, fx, fz);
        if (hills > 0 && free > 0)
        {
            // Saddles: here and there the whole hill sinks by a third of what it stands over the floors, and the land
            // behind it is seen through the gap
            double saddle = free * Noise.SmoothStep(0.60, 0.80, Noise.Smooth(x / 52, z / 52, 91));
            double sunk = saddle * 0.36 * Math.Max(0, high - Read(under, fx, fz) - 9);
            high -= sunk;
            if (d > 8) h -= sunk;
        }
        double face = high - low, hillside = Hillside(x, z), run = Math.Min(face / 1.12, Read(depthIn, fx, fz) - 2.5);

        // Gullies and buttresses: the face stands back from its foot by a few metres here and not there, down to level
        // ground at the mouth of a gully, and leans more or less
        double cuts = Read(cut, fx, fz);
        double may = Math.Max(cuts, Noise.SmoothStep(0.5, 3, room)) * Noise.SmoothStep(lowFace, lowFace + FullFace, face);
        if (d <= 0 && stands <= 0) may = 0;
        if (may > 0)
        {
            double g = 0.62 * Crest(x / 17, z / 17, 71) + 0.38 * Crest(x / 7.5, z / 7.5, 72);
            double opens = Read(bay, fx, fz) * Noise.SmoothStep(0.55, 0.85, Noise.Smooth(x / 34, z / 34, 80));
            double back = 0.9 + (cuts * gullies * Noise.SmoothStep(0.45, 0.95, g) + opens) * Noise.SmoothStep(-1, 3, d + (hills > 0 ? stands * 0.7 : 0));
            double lean = 1.9 + 0.2 * face * Noise.Smooth(x / 23, z / 23, 73), up1 = Noise.SmoothStep(back - 0.6, back + lean, s);
            // Ledges: a high face climbs in two to four steps with a strip of grass on each, a little higher here and lower there
            double steps = Math.Floor(face / 5.5);
            double ledges = steps < 2 ? 0 : Read(soft, fx, fz) * Math.Min(1, hills * 2) * Noise.SmoothStep(0.44, 0.52, Noise.Smooth(x / 41, z / 41, 93)) * Noise.SmoothStep(7, 11, Read(depthIn, fx, fz));
            if (ledges > 0)
            {
                steps = Math.Min(4, steps);
                double t = Math.Clamp((s - back + 0.6) / Math.Min(2.2 + 0.42 * face, Math.Max(3, Read(depthIn, fx, fz) - 1.5)), 0, 1) + 0.13 * (Noise.Smooth(x / 15, z / 15, 94) - 0.5) * Noise.SmoothStep(0, 3, s);
                double q = Math.Clamp(t, 0, 0.9999) * steps, i = Math.Floor(q);
                up1 += (Math.Clamp((i + Noise.SmoothStep(0, 0.42, q - i) * 0.96 + 0.04 * (q - i)) / steps, 0, 1) - up1) * ledges;
            }
            // A hillside: the face leans back at some fifty degrees, green where rock was, its foot bent by the same gullies
            if (hillside > 0 && run > 2) up1 += (Noise.SmoothStep(-0.6, run, s - (back - 0.9) * 0.7) - up1) * hillside;
            h += may * (low + face * up1 - h);
        }
        else if (d > 8) h = high;
        // (what stands on a hill's back stands behind its slope)
        double behindSlope = may > 0 && run > 2 ? hillside * run : 0;

        // Ridges over the backs, higher the further in, so the land beyond a place ends in a broken skyline
        // A broken crown along the top of every face, a thin wall's too
        double crown = free * Noise.SmoothStep(1.5, 6, s - behindSlope * 0.8) * Noise.SmoothStep(0.5, 4, d + stands * 0.5);
        if (crown > 0)
        {
            double c = Crest(x / 21, z / 21, 81), n = Noise.Smooth(x / 7, z / 7, 82);
            h += crown * rise * 0.36 * (c * c * c * (0.55 + 0.45 * n) + 0.12 * n) * Noise.SmoothStep(lowFace, lowFace + 6, Math.Max(face, d > 8 ? 9 : 0));
        }
        double up = free * Noise.SmoothStep(4 + behindSlope * 0.8, 40 + behindSlope * 0.8, d);
        if (up > 0)
        {
            double wx = x / 46 + 0.6 * Noise.Smooth(x / 30, z / 30, 75), wz = z / 46 + 0.6 * Noise.Smooth(x / 30, z / 30, 76);
            double big = Crest(wx, wz, 74), mid = Crest(x / 19, z / 19, 77), small = Noise.Smooth(x / 6, z / 6, 78);
            // (well behind the last face nobody sees the small ones, and they would only weigh)
            double seen = 1 - Noise.SmoothStep(60, 100, d);
            mid = 0.5 + (mid - 0.5) * seen; small = 0.5 + (small - 0.5) * seen;
            h += up * rise * (big * big * (0.7 + 0.3 * mid) + 0.22 * mid + 0.1 * small);
        }
        // A wall too thin to be a hill (some fourteen metres and less through, between two places): its top is torn, in
        // gaps that take over half of what it stands over the higher floor beside it and teeth between them
        double thin = d <= 0 || hills <= 0 ? 0 : free * Noise.SmoothStep(1.4, 2.8, Read(depthIn, fx, fz)) * (1 - Noise.SmoothStep(8, 12, Read(depthIn, fx, fz)));
        double stand = Read(step, fx, fz) + 5;
        if (thin > 0 && h > stand)
        {
            double over = h - stand, tooth = Crest(x / 11, z / 11, 96);
            h = stand + over * (1 - thin * 0.62 * Noise.SmoothStep(0.38, 0.74, Noise.Smooth(x / 14, z / 14, 95))) + thin * Math.Min(7, over * 0.5) * tooth * tooth * Noise.SmoothStep(0.8, 2.6, d);
        }
        return drawn + (h - drawn) * land;
    }
}
