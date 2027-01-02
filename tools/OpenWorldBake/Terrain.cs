global using Cover = PokemonPlatinumEngine.OpenWorld.OpenCover;

namespace OpenWorldBake;

/// <summary>
/// The land's height as control points a few metres apart, read between them by Catmull-Rom in both directions
/// (plan 32, "The world described, and baked": the height grid of control points, interpolated smoothly).
/// </summary>
public sealed class ControlGrid
{
    public double OriginX { get; }
    public double OriginZ { get; }
    public double Spacing { get; }
    public int Width { get; }
    public int Depth { get; }
    readonly double[] heights;

    public ControlGrid(double originX, double originZ, double spacing, int width, int depth, Func<int, int, double, double, double> heightAt)
    {
        OriginX = originX; OriginZ = originZ; Spacing = spacing; Width = width; Depth = depth;
        heights = new double[width * depth];
        for (int j = 0; j < depth; j++)
            for (int i = 0; i < width; i++)
                heights[j * width + i] = heightAt(i, j, originX + i * spacing, originZ + j * spacing);
    }

    /// <summary>Whether a column lies on the grid (from its first control point to its last).</summary>
    public bool Holds(double x, double z) =>
        x >= OriginX && z >= OriginZ && x <= OriginX + (Width - 1) * Spacing && z <= OriginZ + (Depth - 1) * Spacing;

    double At(int i, int j) => heights[Math.Clamp(j, 0, Depth - 1) * Width + Math.Clamp(i, 0, Width - 1)];

    static double CatmullRom(double p0, double p1, double p2, double p3, double t) =>
        0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t);

    public double Sample(double x, double z)
    {
        double fx = (x - OriginX) / Spacing, fz = (z - OriginZ) / Spacing;
        int i = (int)Math.Floor(fx), j = (int)Math.Floor(fz);
        double tx = fx - i, tz = fz - j;
        Span<double> rows = stackalloc double[4];
        for (int r = 0; r < 4; r++)
            rows[r] = CatmullRom(At(i - 1, j - 1 + r), At(i, j - 1 + r), At(i + 1, j - 1 + r), At(i + 2, j - 1 + r), tx);
        return CatmullRom(rows[0], rows[1], rows[2], rows[3], tz);
    }
}

/// <summary>A brush changes the land's height over the control points (plan 32: a plateau, a ridge, a crater, a river's bed).</summary>
public interface IBrush
{
    /// <summary>The height at a column once the brush is laid on <paramref name="h"/>, the height under it.</summary>
    double Apply(double x, double z, double h);
}

/// <summary>A round hill: a raised cosine of its rise over its radius, smooth at its foot and its top.</summary>
public sealed record Dome(double X, double Z, double Radius, double Rise) : IBrush
{
    public double Height(double x, double z)
    {
        double dx = x - X, dz = z - Z;
        double r = Math.Sqrt(dx * dx + dz * dz);
        return r >= Radius ? 0 : Rise * 0.5 * (1 + Math.Cos(Math.PI * r / Radius));
    }

    public double Apply(double x, double z, double h) => h + Height(x, z);
}

/// <summary>What is cut out of the land, or added to it: a signed distance, below nought inside the shape.</summary>
public interface ICarve
{
    double Distance(D3 p);
    D3 Min { get; }
    D3 Max { get; }
}

/// <summary>
/// A carve with a flat floor and rock over it (a tunnel, a cavern): its vault alone, the floor, and how wide it is at its
/// narrowest. Its rock is eaten by <see cref="CaveRock"/>, its floor stays the plane it is.
/// </summary>
public interface IHollow : ICarve
{
    double Vault(D3 p);
    double Floor { get; }
    double Across { get; }
}

/// <summary>
/// How a cliff's rock is eaten into (style guide, "Open world", "Broken cliffs"): beds two metres to seven thick that stand back from
/// one another, lumps and hollows, and a crevice here and there running down the face, all of it <b>out of the rock and
/// never over the ground before it</b>. A slope that is walked, a green hillside, a face by anything that stands and rock
/// that is climbed keep their line. A function of the place alone.
/// </summary>
public static class CragRock
{
    /// <summary>The deepest a face is ever eaten, in metres.</summary>
    public const double Most = 2.1;

    /// <summary>How deep the rock is eaten at a point of a cliff, in metres.</summary>
    public static double Eaten(D3 p)
    {
        // The beds, thin ones and thick ones (some two metres to seven): each stands back by a share of its own, which
        // changes along the wall, with a narrow slope between two
        double s = p.Y / 2.9 + 0.9 * Noise.Smooth(p.Y / 6.5, (p.X + p.Z) / 60, 7302) + 1.6 * Noise.Smooth(p.X / 19, p.Z / 19, 7301);
        double bed = Math.Floor(s), t = s - bed;
        double Back(double k) => Noise.SmoothStep(0.30, 0.72, Noise.Smooth(p.X / 8.5 + k * 3.7, p.Z / 8.5 - k * 5.3, unchecked(7311 + (int)k * 101)));
        double beds = Back(bed) + (Back(bed + 1) - Back(bed)) * Noise.SmoothStep(0.72, 0.98, t);
        double lump = Noise.SmoothStep(0.32, 0.72, Noise.Smooth3(p.X / 4.3, p.Y / 3.4, p.Z / 4.3, 7321));
        // Crevices: the narrow valley of a noise that hardly changes with the height
        double line = Math.Abs(Noise.Smooth3(p.X / 6.4, p.Y / 26, p.Z / 6.4, 7331) - 0.5) * 2;
        double crevice = 1 - Noise.SmoothStep(0.02, 0.20, line);
        return 0.70 * beds + 0.55 * lump + 0.85 * crevice;
    }
}

/// <summary>
/// How a cave's rock is eaten into (style guide, "Open world", "Caves"): lumps some metres wide, beds that stand back
/// from one another, chips, and here and there a niche, all of them <b>out of the rock and never into the way</b>, so
/// whatever stands, walks or hangs in a cave stands as it did. Little at the floor, whole at a man's height. A function of
/// the place alone.
/// </summary>
public static class CaveRock
{
    /// <summary>The deepest the rock is ever eaten, in metres.</summary>
    public const double Most = 2.7;

    /// <summary>The share of the rock between a cave and the open air that may be eaten: what is thin stays.</summary>
    public const double OfTheRock = 0.32;

    /// <summary>
    /// The rock that is left whatever its share (metres): a roof no thinner is meshed whole (<see cref="CarveShells.LeastRock"/>,
    /// and a little over it), and one that was thinner as it was described is not eaten at all. By the share alone a roof
    /// of 60 cm came down to 45 (found 2027-01-02).
    /// </summary>
    public const double Kept = CarveShells.LeastRock + 0.05;

    /// <summary>The deepest the rock may be eaten where the open air is <paramref name="rock"/> metres away.</summary>
    public static double Allowed(double rock) => Math.Max(0, Math.Min(OfTheRock * rock, rock - Kept));

    /// <summary>The deepest it may be eaten where another hollow, eaten as well, is <paramref name="rock"/> metres away.</summary>
    public static double AllowedToward(double rock) => Math.Max(0, Math.Min(OfTheRock * rock, (rock - Kept) / 2));

    public static double Eaten(D3 p, double floor)
    {
        double lump = Noise.SmoothStep(0.30, 0.70, Noise.Smooth3(p.X / 3.1, p.Y / 2.2, p.Z / 3.1, 7101));
        double chip = Noise.Smooth3(p.X / 1.15, p.Y / 1.0, p.Z / 1.15, 7102);
        // Beds a metre and a bit thick, leaning and wandering: each stands back from its neighbours by its own measure
        double bed = p.Y / 1.25 + 1.6 * Noise.Smooth(p.X / 11, p.Z / 11, 7103) + 0.35 * Noise.Smooth(p.X / 2.7, p.Z / 2.7, 7104);
        int which = (int)Math.Floor(bed);
        double in_ = bed - which, own = Noise.Hash01(which, 5, 7105);
        double back = own * Noise.SmoothStep(0, 0.22, in_) * (1 - Noise.SmoothStep(0.80, 1, in_));
        double niche = Noise.SmoothStep(0.60, 0.84, Noise.Smooth3(p.X / 6.2, p.Y / 3.4, p.Z / 6.2, 7106));
        double eaten = 0.75 * lump + 0.25 * chip + 0.50 * back + 1.20 * niche;
        return eaten * (0.35 + 0.65 * Noise.SmoothStep(0.1, 1.5, p.Y - floor));
    }
}

/// <summary>A tunnel: a chain of capsules along a line, its round vault cut off by a flat floor (none below <see cref="NoFloor"/>).</summary>
public sealed record Tunnel(D3[] Line, double Radius, double Floor) : IHollow
{
    /// <summary>A floor nothing reaches: a chain with none (a rock bridge, an arch).</summary>
    public const double NoFloor = -1e6;

    public double Distance(D3 p) => Math.Max(Vault(p), Floor - p.Y);

    public double Across => Radius;

    public double Vault(D3 p)
    {
        double best = double.MaxValue;
        for (int s = 0; s + 1 < Line.Length; s++)
        {
            var a = Line[s]; var ab = Line[s + 1] - a;
            double t = Math.Clamp(D3.Dot(p - a, ab) / D3.Dot(ab, ab), 0, 1);
            best = Math.Min(best, (p - (a + ab * t)).Length);
        }
        if (Line.Length == 1) best = (p - Line[0]).Length;
        return best - Radius;
    }

    public D3 Min => new(Line.Min(p => p.X) - Radius, Math.Max(Floor, Line.Min(p => p.Y) - Radius), Line.Min(p => p.Z) - Radius);
    public D3 Max => new(Line.Max(p => p.X) + Radius, Line.Max(p => p.Y) + Radius, Line.Max(p => p.Z) + Radius);
}

/// <summary>A cavern: an ellipsoid of air with a flat floor (none below <see cref="Tunnel.NoFloor"/>).</summary>
public sealed record Cavern(D3 Centre, D3 Radii, double Floor) : IHollow
{
    public double Distance(D3 p) => Math.Max(Vault(p), Floor - p.Y);

    public double Across => Math.Min(Radii.X, Math.Min(Radii.Y, Radii.Z));

    public double Vault(D3 p)
    {
        var d = p - Centre;
        var q = new D3(d.X / Radii.X, d.Y / Radii.Y, d.Z / Radii.Z);
        var q2 = new D3(d.X / (Radii.X * Radii.X), d.Y / (Radii.Y * Radii.Y), d.Z / (Radii.Z * Radii.Z));
        double k0 = q.Length, k1 = q2.Length;
        return k1 < 1e-12 ? -Math.Min(Radii.X, Math.Min(Radii.Y, Radii.Z)) : k0 * (k0 - 1) / k1;
    }

    public D3 Min => new(Centre.X - Radii.X, Math.Max(Floor, Centre.Y - Radii.Y), Centre.Z - Radii.Z);
    public D3 Max => Centre + Radii;
}

/// <summary>A road: a line over the land with a half width, painted as path and never graded (the prototype's; a region's are <see cref="GradedRoad"/>s).</summary>
public sealed record Road(D3[] Line, double HalfWidth)
{
    public double DistanceXZ(double x, double z)
    {
        double best = double.MaxValue;
        for (int s = 0; s + 1 < Line.Length; s++)
        {
            double ax = Line[s].X, az = Line[s].Z, bx = Line[s + 1].X, bz = Line[s + 1].Z;
            double abx = bx - ax, abz = bz - az;
            double t = Math.Clamp(((x - ax) * abx + (z - az) * abz) / (abx * abx + abz * abz), 0, 1);
            double dx = x - (ax + abx * t), dz = z - (az + abz * t);
            best = Math.Min(best, Math.Sqrt(dx * dx + dz * dz));
        }
        return best;
    }
}

/// <summary>
/// An open world's land, as the baker reads it (plan 32): the control points, the brushes over them, the roads graded
/// into them, the carves out of them and the additions on them, the water over them and the paint on them, in
/// metres, with chunks of 32 m by 32 m columns. The ground is one signed-distance field: above nought is air, below
/// is rock.
/// </summary>
public sealed class TerrainWorld
{
    public required string Name { get; init; }
    public double ChunkSize { get; init; } = 32;
    public required int ChunksX { get; init; }
    public required int ChunksZ { get; init; }
    public required double MinX { get; init; }
    public required double MinZ { get; init; }

    /// <summary>The prototype's one grid of control points; a region's are <see cref="Grids"/>.</summary>
    public ControlGrid? Ground { get; init; }

    /// <summary>A region's grids: a column takes its height from the first that holds it, or <see cref="BaseHeight"/>.</summary>
    public List<ControlGrid> Grids { get; } = new();

    /// <summary>The height where no grid lies.</summary>
    public double BaseHeight { get; init; }

    public List<IBrush> Brushes { get; } = new();
    public List<ICarve> Carves { get; } = new();

    /// <summary>What is joined to the land (a sea stack, a rock bridge): signed distances, below nought in rock.</summary>
    public List<ICarve> Additions { get; } = new();

    public List<Road> Roads { get; } = new();
    public List<GradedRoad> GradedRoads { get; } = new();
    public List<IWater> Water { get; } = new();
    public List<Paint> Paint { get; } = new();

    /// <summary>Above this height open ground is highland (the prototype's far hills; a region's file may say).</summary>
    public double HighlandAbove { get; init; } = 20;

    /// <summary>Above this height open ground is snow.</summary>
    public double SnowAbove { get; init; } = double.PositiveInfinity;

    /// <summary>How far over the water's surface its shore is sand.</summary>
    public double Shore { get; init; } = 0.6;

    /// <summary>The steepest the capsule walks and the navigation takes as floor: 40°, as the plan says.</summary>
    public const double WalkableY = 0.766;

    /// <summary>The land under the roads: the control points and the brushes, in their order.</summary>
    public double BaseAt(double x, double z)
    {
        double h;
        if (Ground != null) h = Ground.Sample(x, z);
        else
        {
            h = BaseHeight;
            foreach (var grid in Grids)
                if (grid.Holds(x, z)) { h = grid.Sample(x, z); break; }
        }
        foreach (var b in Brushes) h = b.Apply(x, z, h);
        return h;
    }

    /// <summary>The land's own surface, the roads graded into it (what is under a carve's air or an addition's rock).</summary>
    public double Height(double x, double z)
    {
        double h = BaseAt(x, z);
        foreach (var road in GradedRoads) h = road.Grade(x, z, h);
        return Wilds?.Apply(x, z, h) ?? h;
    }

    /// <summary>What makes the land nobody comes to wild (the region's <c>wilds</c>); null for a region that asks for none.</summary>
    public Wilds? Wilds { get; set; }

    /// <summary>The height at a column and what turns the height's difference into a distance (one over the slope's cosine).</summary>
    public (double Height, double Norm) Column(double x, double z)
    {
        const double e = 0.25;
        double h = Height(x, z);
        double gx = (Height(x + e, z) - Height(x - e, z)) / (2 * e);
        double gz = (Height(x, z + e) - Height(x, z - e)) / (2 * e);
        return (h, Math.Sqrt(1 + gx * gx + gz * gz));
    }

    /// <summary>
    /// The land's own distance at a point of a column whose height and slope are known: above nought is air. A cliff of a
    /// region with wild land has its rock eaten (<see cref="CragRock"/>); every other slope is the height's alone.
    /// <paramref name="behind"/> is <see cref="Behind"/> of the column, for whoever asks many points of one.
    /// </summary>
    public double Open(D3 p, double height, double norm, scoped ReadOnlySpan<double> behind = default)
    {
        double open = (p.Y - height) / norm;
        if (Wilds == null || norm < 1.7 || open > 0.3 || open < -CragRock.Most - 0.3) return open;
        double steep = Noise.SmoothStep(1.7, 2.7, norm);
        double free = Noise.SmoothStep(2, 6, Wilds.FromThings(p.X, p.Z)) * (1 - Noise.SmoothStep(0.2, 0.6, Wilds.Hillside(p.X, p.Z)));
        if (free <= 0) return open;
        // (rock with nothing behind it, a spire's neck or a blade of a crest, would be eaten through from both sides and
        // leave its top hanging in the air: it keeps its line, and so do the last metres under a rim)
        Span<double> own = stackalloc double[BehindOf];
        if (behind.IsEmpty) { Behind(p.X, p.Z, norm, own); behind = own; }
        double share = 0;
        for (int k = 0; k < Rising; k++) share += Noise.SmoothStep(-0.5, 2.5, behind[k] - p.Y);
        double held = Noise.SmoothStep(0.45, 0.95, share / Rising);
        // (nor under its own foot: a wall eaten a metre back, asked by the height alone, was eaten as deep as it is steep, and a
        // slit ran down behind the ground at its foot)
        double foot = Math.Min(behind[Rising], Math.Min(behind[Rising + 1], behind[Rising + 2]));
        held *= Noise.SmoothStep(foot + 0.1, foot + 1.1, p.Y);
        // (nor is a cave's own wall eaten from without: its mouth's cheeks would be let through)
        foreach (var c in Carves)
        {
            if (held <= 0) break;
            const double near = 5;
            if (p.X < c.Min.X - near || p.X > c.Max.X + near || p.Y < c.Min.Y - near || p.Y > c.Max.Y + near || p.Z < c.Min.Z - near || p.Z > c.Max.Z + near) continue;
            held *= Noise.SmoothStep(1, near, c.Distance(p));
        }
        return held <= 0 ? open : open + CragRock.Eaten(p) * steep * free * held;
    }

    /// <summary>How many places <see cref="Behind"/> looks at: the nine up the slope, then three down it.</summary>
    public const int BehindOf = Rising + 3;
    const int Rising = 9;

    /// <summary>
    /// The land's heights behind a cliff's column: three, five and seven metres on up the slope, straight and some
    /// thirty-five degrees to either hand. Many of them, so what they say changes little from a column to the next and no
    /// fin is left standing where it does. Then its foot: a metre, two and three down the slope, as far as its face is ever
    /// moved. False, and nothing written, where there is no cliff to eat.
    /// </summary>
    public bool Behind(double x, double z, double norm, Span<double> into)
    {
        if (Wilds == null || norm < 1.7) return false;
        const double e = 1.5, cos = 0.8191520442889918, sin = 0.573576436351046;
        double gx = Height(x + e, z) - Height(x - e, z), gz = Height(x, z + e) - Height(x, z - e);
        double steep = Math.Max(1e-6, Math.Sqrt(gx * gx + gz * gz));
        (gx, gz) = (gx / steep, gz / steep);
        for (int k = 0; k < 3; k++)
        {
            double far = 3 + 2 * k;
            into[k * 3] = Height(x + gx * far, z + gz * far);
            into[k * 3 + 1] = Height(x + (gx * cos - gz * sin) * far, z + (gz * cos + gx * sin) * far);
            into[k * 3 + 2] = Height(x + (gx * cos + gz * sin) * far, z + (gz * cos - gx * sin) * far);
        }
        for (int k = 0; k < 3; k++) into[Rising + k] = Height(x - gx * (k + 1), z - gz * (k + 1));
        return true;
    }

    /// <summary>The land's signed distance: above nought is air.</summary>
    public double Field(D3 p)
    {
        var (h, norm) = Column(p.X, p.Z);
        double open = (p.Y - h) / norm, f = Open(p, h, norm);
        foreach (var c in Carves) f = Math.Max(f, -Hollowed(c, p, open));
        foreach (var a in Additions) f = Math.Min(f, a.Distance(p));
        return f;
    }

    /// <summary>
    /// A carve's signed distance in this land with its rock eaten (<see cref="CaveRock"/>) where it is a hollow under rock:
    /// <paramref name="open"/> is the land's own distance there, below nought in the ground, by which a thin roof and a
    /// mouth's lip keep their shape, as the wall toward any hollow drawn apart from this one does (<see cref="ApartFrom"/>).
    /// </summary>
    public double Hollowed(ICarve c, D3 p, double open)
    {
        if (open >= 0 || c is not IHollow { Floor: > Tunnel.NoFloor } hollow) return c.Distance(p);
        double vault = hollow.Vault(p);
        if (vault > -1.5 && vault < CaveRock.Most + 0.5)
        {
            double most = CaveRock.Allowed(-open);
            if (most > 0)
                foreach (var other in ApartFrom(c)) most = Math.Min(most, CaveRock.AllowedToward(other.Distance(p)));
            if (most > 0) vault -= Math.Min(CaveRock.Eaten(p, hollow.Floor) * Math.Min(1, hollow.Across / 3.5), most);
        }
        return Math.Max(vault, hollow.Floor - p.Y);
    }

    Dictionary<ICarve, ICarve[]>? apartFrom;
    readonly object gate = new();

    /// <summary>
    /// The hollows drawn apart from one and so near that both could be eaten through to one another: a wall between two
    /// caves stays a wall. Glimwood Tangle's two mouths and the salt mine's hall and its foundry met once their rock was
    /// eaten, past a door each (found 2027-01-02). Hollows that touch as they are drawn are one cave, and eaten as one.
    /// </summary>
    ICarve[] ApartFrom(ICarve c)
    {
        var known = Volatile.Read(ref apartFrom);
        if (known == null)
            lock (gate)
                if ((known = apartFrom) == null)
                {
                    known = new Dictionary<ICarve, ICarve[]>(ReferenceEqualityComparer.Instance);
                    var hollows = Carves.Where(h => h is IHollow { Floor: > Tunnel.NoFloor }).ToList();
                    foreach (var h in Carves) known[h] = hollows.Contains(h, ReferenceEqualityComparer.Instance) ? hollows.Where(o => !ReferenceEquals(o, h) && Near(o, h) && !Touch(o, h)).ToArray() : Array.Empty<ICarve>();
                    Volatile.Write(ref apartFrom, known);
                }
        return known.TryGetValue(c, out var others) ? others : Array.Empty<ICarve>();

        static bool Near(ICarve a, ICarve b)
        {
            const double by = 2 * CaveRock.Most + 1;
            return a.Min.X - by < b.Max.X && b.Min.X - by < a.Max.X && a.Min.Y - by < b.Max.Y && b.Min.Y - by < a.Max.Y && a.Min.Z - by < b.Max.Z && b.Min.Z - by < a.Max.Z;
        }
        static bool Touch(ICarve a, ICarve b)
        {
            const double step = 0.25;
            for (double x = Math.Max(a.Min.X, b.Min.X) - step; x <= Math.Min(a.Max.X, b.Max.X) + step; x += step)
                for (double z = Math.Max(a.Min.Z, b.Min.Z) - step; z <= Math.Min(a.Max.Z, b.Max.Z) + step; z += step)
                    for (double y = Math.Max(a.Min.Y, b.Min.Y) - step; y <= Math.Min(a.Max.Y, b.Max.Y) + step; y += step)
                        if (a.Distance(new D3(x, y, z)) < 0.1 && b.Distance(new D3(x, y, z)) < 0.1) return true;
            return false;
        }
    }

    public (double X, double Z) ChunkOrigin(int cx, int cz) => (MinX + cx * ChunkSize, MinZ + cz * ChunkSize);

    public (int X, int Z) ChunkOf(double x, double z) =>
        ((int)Math.Floor((x - MinX) / ChunkSize), (int)Math.Floor((z - MinZ) / ChunkSize));

    /// <summary>The water's surface over a column (the highest body's there), or null.</summary>
    public double? WaterAt(double x, double z)
    {
        double? best = null;
        foreach (var water in Water)
            if (water.LevelAt(x, z) is { } level && (best == null || level > best)) best = level;
        return best;
    }

    /// <summary>The cover at a point of the surface with its normal: by paint, then by rule.</summary>
    public Cover CoverAt(D3 p, D3 n)
    {
        bool walkable = n.Y >= WalkableY;
        // Under the land's own surface by more than a step: inside a carve (a tunnel, a cavern, a cutting), painted only
        // by a paint that says so
        var (over, slope) = Column(p.X, p.Z);
        // (a cliff's own eaten rock lies under that too, and is the open air's all the same)
        bool eaten = Wilds != null && slope > 1.7 && (p.Y - over) / slope > -CragRock.Most - 0.3 && !Carves.Any(c => c.Distance(p) < CaveRock.Most + 0.5);
        if (p.Y < over - 0.8 && !eaten)
        {
            foreach (var paint in Paint)
                if (paint.Underground && paint.Holds(p, walkable)) return paint.Cover;
            return walkable ? Cover.CaveFloor : (n.Y < -0.2 ? Cover.RockDark : Cover.Rock);
        }
        // What lies on the land by nature has no ruled edge: a snowfield's, a beach's or a path's border wanders by noise,
        // a wide one by some two metres and a path's by half of one. Made ground (paving, a climbable face) keeps its own
        double wx = Noise.Smooth(p.X / 9, p.Z / 9, 5201) - 0.5, wz = Noise.Smooth(p.X / 9, p.Z / 9, 5202) - 0.5;
        double fx = Noise.Smooth(p.X / 2.6, p.Z / 2.6, 5203) - 0.5, fz = Noise.Smooth(p.X / 2.6, p.Z / 2.6, 5204) - 0.5;
        var wide = new D3(p.X + wx * 5 + fx * 1.4, p.Y, p.Z + wz * 5 + fz * 1.4);
        double pathX = p.X + wx * 0.9 + fx * 0.9, pathZ = p.Z + wz * 0.9 + fz * 0.9;
        bool bare = false;
        foreach (var paint in Paint)
            if (paint.Holds(paint.Cover is Cover.Paving or Cover.ClimbableRock or Cover.Rock or Cover.RockDark ? p : wide, walkable))
            {
                // In wild land a painted floor stops at the foot of a face: no cliff of sand, grass or paving
                if (Wilds != null && !walkable && (n.Y < 0.55 || paint.Cover != Cover.Snow) && paint.Cover is not (Cover.ClimbableRock or Cover.Rock or Cover.RockDark)) { bare = paint.Cover is Cover.Sand or Cover.Snow; break; }
                return paint.Cover;
            }
        // Snow and the pale grass of the heights begin where they may, never along a ruled line: their height wanders by some
        // four metres over the land, and frays
        double lift = (Noise.Smooth(p.X / 26, p.Z / 26, 5205) - 0.5) * 8 + wx * 3.2 + fx * 1.4;
        // Grass runs up a bank and stops where it can: the border of a bare face is ragged, a lean of some nine degrees wide
        if (!walkable && !bare && n.Y >= WalkableY - 0.115 && (WaterAt(p.X, p.Z) is not { } sea || p.Y > sea + 1.5)
            && n.Y > WalkableY - 0.02 - 0.17 * Noise.Smooth(p.X / 3.4, p.Z / 3.4 + p.Y / 5, 5206) * (0.55 + 0.9 * (fz + 0.5)))
            return p.Y + lift > SnowAbove ? Cover.Snow : p.Y + lift > HighlandAbove ? Cover.Highland : Cover.GrassDeep;
        // A hillside of the wild is green up to sixty degrees (style guide, "Wild land"), but over sand
        if (!walkable && !bare && n.Y >= 0.5 && Wilds != null && Wilds.Hillside(p.X, p.Z) > 0.35)
            return p.Y + lift > SnowAbove ? Cover.Snow : p.Y + lift > HighlandAbove ? Cover.Highland : Noise.Smooth(p.X / 6, p.Z / 6, 32) > 0.6 ? Cover.Grass : Cover.GrassDeep;
        if (!walkable) return n.Y < 0.45 ? Cover.RockDark : Cover.Rock;
        foreach (var road in Roads)
            if (road.DistanceXZ(pathX, pathZ) < road.HalfWidth) return Cover.Path;
        foreach (var road in GradedRoads)
            if (road.Surface == Cover.Paving ? road.Covers(p.X, p.Z) : road.Covers(pathX, pathZ)) return road.Surface;
        if (Water.Count > 0 && WaterAt(p.X, p.Z) is { } level && p.Y < level + Shore) return p.Y < level - 1 ? Cover.Mud : Cover.Sand;
        if (p.Y + lift > SnowAbove) return Cover.Snow;
        if (p.Y + lift > HighlandAbove) return Cover.Highland;
        if (n.Y < 0.9) return Cover.GrassDeep;
        // Patches a few metres wide, one step lighter (the field's lawn recipe, here by vertex): blobs of a smooth noise
        return Noise.Smooth(p.X / 7, p.Z / 7, 31) > 0.66 ? Cover.GrassLight : Cover.Grass;
    }
}
