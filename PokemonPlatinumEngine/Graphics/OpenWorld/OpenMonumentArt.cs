using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The open world's monuments built (plan 46 · CP24, the capital's looks; style guide, "Open world", "Monuments"): each
/// kind of <see cref="OpenMonumentKind"/> in metres about its box's middle on the ground, its front toward +z, turned to
/// face the way its file says, every face a piece of art painted for it into the buildings' sheet (texture coordinates
/// in texels, scaled with the rest of the sheet's) and tinted by its vertices. One limestone, one bronze, one iron and
/// one patina for all of them. GPU-free: tests build with it.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>Texels of art to a metre of a monument's face.</summary>
    private const float T = 16f;

    // The style guide's colours
    private static readonly Color Stone = new(226, 216, 192, 255);
    private static readonly Color StoneLight = new(244, 238, 220, 255);
    private static readonly Color StoneShade = new(176, 164, 140, 255);
    private static readonly Color Joint = new(190, 178, 152, 255);
    private static readonly Color DeepJoint = new(150, 138, 114, 255);
    private static readonly Color Bronze = new(122, 98, 58, 255);
    private static readonly Color BronzePatina = new(92, 140, 118, 255);
    private static readonly Color Iron = new(48, 52, 58, 255);
    private static readonly Color Patina = new(104, 140, 128, 255);
    private static readonly Color PatinaDark = new(72, 104, 94, 255);
    private static readonly Color Glass = new(58, 74, 98, 255);
    private static readonly Color GlassLight = new(118, 142, 170, 255);
    private static readonly Color Wood = new(92, 60, 40, 255);
    private static readonly Color White = Color.White;

    /// <summary>Builds a monument into <paramref name="into"/> in the world's metres, its foot at <paramref name="footY"/>.</summary>
    public static void Build(OpenMonument m, KitBuilder kit, MeshBuilder into, float footY)
    {
        float x0 = m.Box.Min.X / (float)OpenPos.PerMetre, z0 = m.Box.Min.Z / (float)OpenPos.PerMetre;
        float x1 = m.Box.Max.X / (float)OpenPos.PerMetre, z1 = m.Box.Max.Z / (float)OpenPos.PerMetre;
        float top = m.Box.Max.Y / (float)OpenPos.PerMetre;
        if (StandsOnItsBox(m.Kind)) footY = m.Box.Min.Y / (float)OpenPos.PerMetre;
        bool sideways = m.Faces is Direction.Left or Direction.Right;
        float width = sideways ? z1 - z0 : x1 - x0, depth = sideways ? x1 - x0 : z1 - z0;
        float turn = m.Faces switch
        {
            Direction.Up => MathF.PI,
            Direction.Right => MathF.PI / 2,
            Direction.Left => -MathF.PI / 2,
            _ => 0f
        };
        var mason = new Mason(kit, width, depth, top - footY);
        switch (m.Kind)
        {
            case OpenMonumentKind.TriumphalArch: mason.Arch(); break;
            case OpenMonumentKind.Opera: mason.Opera(); break;
            case OpenMonumentKind.Palace: mason.Palace(); break;
            case OpenMonumentKind.Fountain: mason.Fountain(); break;
            case OpenMonumentKind.Lamp: mason.Lamp(); break;
            case OpenMonumentKind.Bench: mason.Bench(); break;
            case OpenMonumentKind.FlowerBed: mason.FlowerBed(); break;
            case OpenMonumentKind.Rosette: mason.Rosette(); break;
            case OpenMonumentKind.Kiosk: mason.Kiosk(); break;
            case OpenMonumentKind.CastleKeep: mason.CastleKeep(); break;
            case OpenMonumentKind.CastleHall: mason.CastleHall(); break;
            case OpenMonumentKind.CurtainWall: mason.CurtainWall(); break;
            case OpenMonumentKind.Gatehouse: mason.Gatehouse(); break;
            case OpenMonumentKind.CastleTower: mason.CastleTower(); break;
            case OpenMonumentKind.Well: mason.Well(); break;
            case OpenMonumentKind.Cart: mason.Cart(); break;
            case OpenMonumentKind.Fence: mason.Fence(); break;
            case OpenMonumentKind.Haystack: mason.Haystack(); break;
            case OpenMonumentKind.StoneCircle: mason.StoneCircle(); break;
            case OpenMonumentKind.SunDisc: mason.SunDisc(); break;
            case OpenMonumentKind.CarvedBlock: mason.CarvedBlock(); break;
            case OpenMonumentKind.Casino: mason.Casino(); break;
            case OpenMonumentKind.QuayWall: mason.QuayWall(); break;
            case OpenMonumentKind.Jetty: mason.Jetty(); break;
            case OpenMonumentKind.Bollard: mason.Bollard(); break;
            case OpenMonumentKind.Boat: mason.Boat(); break;
            case OpenMonumentKind.Reeds: mason.Reeds(); break;
            case OpenMonumentKind.FairyRing: mason.FairyRing(); break;
            case OpenMonumentKind.StoneWall: mason.StoneWall(); break;
            case OpenMonumentKind.Hedge: mason.Hedge(); break;
            case OpenMonumentKind.MarketStall: mason.MarketStall(); break;
            case OpenMonumentKind.Arcade: mason.Arcade(); break;
            case OpenMonumentKind.StationClock: mason.StationClock(); break;
            case OpenMonumentKind.Signpost: mason.Signpost(); break;
            case OpenMonumentKind.WashingLine: mason.WashingLine(); break;
            case OpenMonumentKind.Planter: mason.Planter(); break;
            case OpenMonumentKind.FrescoScene: mason.FrescoScene(SceneOf(m.Name)); break;
            case OpenMonumentKind.FrescoBlank: mason.FrescoBlank(); break;
            case OpenMonumentKind.WallRoots: mason.WallRoots(x0 + z0); break;
            case OpenMonumentKind.CarvedGate: mason.CarvedGate(); break;
            case OpenMonumentKind.DojoGate: mason.DojoGate(); break;
            case OpenMonumentKind.TrainingPost: mason.TrainingPost(); break;
            case OpenMonumentKind.DojoHall: mason.DojoHall(); break;
            case OpenMonumentKind.TowerOfDarkness: mason.TowerOfTheFist(waters: false); break;
            case OpenMonumentKind.TowerOfWaters: mason.TowerOfTheFist(waters: true); break;
            case OpenMonumentKind.TaleBoard: mason.TaleBoard(LookOf(m.Name)); break;
            case OpenMonumentKind.GuardianStone: mason.GuardianStone(LookOf(m.Name)); break;
            case OpenMonumentKind.LanternLine: mason.LanternLine(); break;
            case OpenMonumentKind.BusShelter: mason.BusShelter(); break;
            case OpenMonumentKind.CountryBus: mason.CountryBus(); break;
            case OpenMonumentKind.MaskHall: mason.DojoHall(festival: true); break;
            case OpenMonumentKind.TunnelMouth: mason.TunnelMouth(); break;
            case OpenMonumentKind.Apples: mason.Apples((int)MathF.Abs(x0 * 31 + z0 * 17)); break;
            case OpenMonumentKind.MaxMushroom: mason.MaxMushroom(); break;
            case OpenMonumentKind.GalaricaTwigs: mason.GalaricaTwigs((int)(x0 + z0)); break;
            case OpenMonumentKind.HoneyNest: mason.HoneyNest(); break;
            case OpenMonumentKind.ItemBall: mason.ItemBall(); break;
            case OpenMonumentKind.KingStatue: mason.KingStatue(); break;
            case OpenMonumentKind.TitanTemple: mason.TitanTemple(DigitOf(m.Name)); break;
            case OpenMonumentKind.GreatTree: mason.GreatTree(); break;
            case OpenMonumentKind.Gravestone: mason.Gravestone(DigitOf(m.Name)); break;
            case OpenMonumentKind.PeakShrine: mason.PeakShrine(); break;
            case OpenMonumentKind.LairFront: mason.LairFront(); break;
            case OpenMonumentKind.Snowman: mason.Snowman(DigitOf(m.Name)); break;
            case OpenMonumentKind.TerariumDome: mason.Dome(); break;
            case OpenMonumentKind.ClimateMast: mason.ClimateMast(); break;
            case OpenMonumentKind.BiomePillar: mason.BiomePillar(DigitOf(m.Name) + 1); break;
            case OpenMonumentKind.BattleCourt: mason.BattleCourt(); break;
            case OpenMonumentKind.RingBeacon: mason.RingBeacon(); break;
            case OpenMonumentKind.Palm: mason.Palm(); break;
            case OpenMonumentKind.FlatTopTree: mason.FlatTopTree(); break;
            case OpenMonumentKind.SpiceBush: mason.SpiceBush(DigitOf(m.Name) + 1); break;
            case OpenMonumentKind.Torch: mason.Torch(); break;
            case OpenMonumentKind.ChargedStone: mason.ChargedStone(); break;
            case OpenMonumentKind.AcademyFront: mason.AcademyFront(); break;
            case OpenMonumentKind.Windmill: mason.Windmill(m.Name.Contains("wooden")); break;
            case OpenMonumentKind.WindTurbine: mason.WindTurbine(); break;
            case OpenMonumentKind.OldTower: mason.OldTower(SeedOf(x0, z0)); break;
            case OpenMonumentKind.WayShrine: mason.WayShrine(); break;
            case OpenMonumentKind.VineRow: mason.VineRow(SeedOf(x0, z0)); break;
            case OpenMonumentKind.Sunflowers: mason.Sunflowers(SeedOf(x0, z0)); break;
            case OpenMonumentKind.HayBale: mason.HayBale(); break;
            case OpenMonumentKind.PicnicTable: mason.PicnicTable(); break;
            case OpenMonumentKind.Beehives: mason.Beehives(SeedOf(x0, z0)); break;
            case OpenMonumentKind.WoodPile: mason.WoodPile(SeedOf(x0, z0)); break;
            case OpenMonumentKind.Scarecrow: mason.Scarecrow(); break;
            case OpenMonumentKind.BellTower: mason.BellTower(); break;
            case OpenMonumentKind.GreatOlive: mason.GreatOlive(); break;
            case OpenMonumentKind.SunflowerStatue: mason.SunflowerStatue(); break;
            case OpenMonumentKind.SignalTower: mason.SignalTower(); break;
            case OpenMonumentKind.WaterStair: mason.WaterStair(); break;
            case OpenMonumentKind.AnchorStone: mason.AnchorStone(); break;
            case OpenMonumentKind.ReedTower: mason.ReedTower(); break;
            case OpenMonumentKind.PaintedCross: mason.PaintedCross(LifeOf(m.Name)); break;
            case OpenMonumentKind.CragFace: mason.CragFace(SeedOf(x0, z0)); break;
            case OpenMonumentKind.GreatCoin: mason.GreatCoin(); break;
            case OpenMonumentKind.BottleKiln: mason.BottleKiln(); break;
            case OpenMonumentKind.Bandstand: mason.Bandstand(StripeOf(m.Name)); break;
            case OpenMonumentKind.GearTower: mason.GearTower(); break;
            case OpenMonumentKind.KnightStatue: mason.KnightStatue("THE HERO"); break;
            case OpenMonumentKind.MarketCross: mason.MarketCross(); break;
            case OpenMonumentKind.GreatMushrooms: mason.GreatMushrooms(); break;
            case OpenMonumentKind.ClockTower: mason.ClockTower(StripeOf(m.Name), hands: !m.Name.Contains("handless")); break;
            case OpenMonumentKind.Headframe: mason.Headframe(); break;
            case OpenMonumentKind.CafeTerrace: mason.CafeTerrace(StripeOf(m.Name)); break;
            case OpenMonumentKind.Festoon: mason.Festoon(StripeOf(m.Name)); break;
            case OpenMonumentKind.Parterre: mason.Parterre(); break;
            case OpenMonumentKind.PosterColumn: mason.PosterColumn(StripeOf(m.Name)); break;
            case OpenMonumentKind.LongPool: mason.LongPool(); break;
            case OpenMonumentKind.MineLantern: mason.MineLantern(); break;
            case OpenMonumentKind.MineRails: mason.MineRails(); break;
            case OpenMonumentKind.MineTub: mason.MineTub(); break;
            case OpenMonumentKind.SaltCrystals: mason.SaltCrystals(SeedOf(x0, z0)); break;
            case OpenMonumentKind.SaltChandelier: mason.SaltChandelier(); break;
            case OpenMonumentKind.LiftShaft: mason.LiftShaft(); break;
            case OpenMonumentKind.WheelStand: mason.WheelStand(); break;
            case OpenMonumentKind.ForgeHearth: mason.ForgeHearth(); break;
            case OpenMonumentKind.ChainRack: mason.ChainRack(SeedOf(x0, z0)); break;
            case OpenMonumentKind.IceSpires: mason.IceSpires(SeedOf(x0, z0), m.Name.Contains("hanging"), m.Name.Contains("column")); break;
        }
        var toWorld = Matrix4x4.CreateRotationY(turn) * Matrix4x4.CreateTranslation((x0 + x1) / 2f, footY, (z0 + z1) / 2f);
        into.Append(mason.Mesh, toWorld);
    }

    /// <summary>Builds the monument's geometry in its own frame: x along its front, y up, z toward its front, metres.</summary>
    private sealed partial class Mason
    {
        private readonly KitBuilder kit;
        private readonly float w, d, h;
        public MeshBuilder Mesh { get; } = new();

        public Mason(KitBuilder kit, float width, float depth, float height)
        {
            this.kit = kit;
            w = width;
            d = depth;
            h = height;
        }

        // ---------------------------------------------------------------- primitives

        private void Q(Vector3 bl, Vector3 br, Vector3 tr, Vector3 tl, Art a, Color tint, Vector3 n) =>
            Mesh.Quad(bl, br, tr, tl, new(a.X, a.Y + a.Height), new(a.X + a.Width, a.Y + a.Height), new(a.X + a.Width, a.Y), new(a.X, a.Y), tint, n);

        /// <summary>A quad showing part of an art: u and v as shares of it, v from its top.</summary>
        private void QPart(Vector3 bl, Vector3 br, Vector3 tr, Vector3 tl, Art a, float u0, float u1, float v0, float v1, Color tint, Vector3 n) =>
            Mesh.Quad(bl, br, tr, tl,
                new(a.X + a.Width * u0, a.Y + a.Height * v1), new(a.X + a.Width * u1, a.Y + a.Height * v1),
                new(a.X + a.Width * u1, a.Y + a.Height * v0), new(a.X + a.Width * u0, a.Y + a.Height * v0), tint, n);

        /// <summary>A box, each face given its art (a face left null isn't drawn); front is +z.</summary>
        private void Box(float x0, float x1, float y0, float y1, float z0, float z1, Art? front, Art? side, Art? top, Color tint, Art? back = null, bool bottom = false)
        {
            back ??= front;
            if (front is { } f) Q(new(x0, y0, z1), new(x1, y0, z1), new(x1, y1, z1), new(x0, y1, z1), f, tint, Vector3.UnitZ);
            if (back is { } b) Q(new(x1, y0, z0), new(x0, y0, z0), new(x0, y1, z0), new(x1, y1, z0), b, tint, -Vector3.UnitZ);
            if (side is { } s)
            {
                Q(new(x0, y0, z0), new(x0, y0, z1), new(x0, y1, z1), new(x0, y1, z0), s, tint, -Vector3.UnitX);
                Q(new(x1, y0, z1), new(x1, y0, z0), new(x1, y1, z0), new(x1, y1, z1), s, tint, Vector3.UnitX);
            }
            if (top is { } t)
            {
                Q(new(x0, y1, z1), new(x1, y1, z1), new(x1, y1, z0), new(x0, y1, z0), t, tint, Vector3.UnitY);
                if (bottom) Q(new(x0, y0, z0), new(x1, y0, z0), new(x1, y0, z1), new(x0, y0, z1), t, PixelCanvas.Shadow(tint, 0.25f), -Vector3.UnitY);
            }
        }

        /// <summary>A box in plain stone of one material: its faces' art sized to the box.</summary>
        private void StoneBox(float x0, float x1, float y0, float y1, float z0, float z1, Color? tint = null, bool bottom = false)
        {
            var tone = tint ?? White;
            Box(x0, x1, y0, y1, z0, z1, Ashlar(x1 - x0, y1 - y0), Ashlar(z1 - z0, y1 - y0), Flat(x1 - x0, z1 - z0), tone, bottom: bottom);
        }

        /// <summary>A cornice: a box standing proud, its faces a cornice's mouldings, its underside in shade.</summary>
        private void Cornice(float x0, float x1, float y0, float y1, float z0, float z1)
        {
            var front = CorniceArt(x1 - x0, y1 - y0);
            var side = CorniceArt(z1 - z0, y1 - y0);
            Box(x0, x1, y0, y1, z0, z1, front, side, Flat(x1 - x0, z1 - z0), White, bottom: true);
        }

        /// <summary>A surface of revolution about (cx, cz): rings of (radius, height) from the bottom up, each flat showing the whole art.</summary>
        private void Lathe(float cx, float cz, (float R, float Y)[] rings, int sides, Art art, Color tint, float turn = 0f)
        {
            for (int ring = 0; ring + 1 < rings.Length; ring++)
            {
                var (r0, y0) = rings[ring];
                var (r1, y1) = rings[ring + 1];
                float slope = MathF.Atan2(r0 - r1, MathF.Max(1e-4f, y1 - y0));
                float v0 = 1f - (float)ring / (rings.Length - 1), v1 = 1f - (float)(ring + 1) / (rings.Length - 1);
                if (rings.Length == 2) { v0 = 1f; v1 = 0f; }
                for (int i = 0; i < sides; i++)
                {
                    float a0 = turn + MathF.Tau * i / sides, a1 = turn + MathF.Tau * (i + 1) / sides, am = (a0 + a1) / 2f;
                    var n = Vector3.Normalize(new Vector3(MathF.Sin(am) * MathF.Cos(slope), MathF.Sin(slope), MathF.Cos(am) * MathF.Cos(slope)));
                    Vector3 P(float a, float r, float y) => new(cx + MathF.Sin(a) * r, y, cz + MathF.Cos(a) * r);
                    QPart(P(a0, r0, y0), P(a1, r0, y0), P(a1, r1, y1), P(a0, r1, y1), art, 0f, 1f, v1, v0, tint, n);
                }
            }
        }

        /// <summary>A flat disc at height y, its art laid over it as seen from above (a square art's circle).</summary>
        private void Disc(float cx, float cz, float r, float y, int sides, Art a, Color tint)
        {
            var c = new Vector3(cx, y, cz);
            var tc = new Vector2(a.X + a.Width / 2f, a.Y + a.Height / 2f);
            for (int i = 0; i < sides; i++)
            {
                float a0 = MathF.Tau * i / sides, a1 = MathF.Tau * (i + 1) / sides;
                var p0 = new Vector3(cx + MathF.Sin(a0) * r, y, cz + MathF.Cos(a0) * r);
                var p1 = new Vector3(cx + MathF.Sin(a1) * r, y, cz + MathF.Cos(a1) * r);
                var t0 = tc + new Vector2(MathF.Sin(a0), MathF.Cos(a0)) * new Vector2(a.Width / 2f, a.Height / 2f);
                var t1 = tc + new Vector2(MathF.Sin(a1), MathF.Cos(a1)) * new Vector2(a.Width / 2f, a.Height / 2f);
                Mesh.Tri(c, p0, p1, tc, t0, t1, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, tint, tint, tint);
            }
        }

        /// <summary>A fluted column from y0 to y1 at (x, z): a base, an eight-flatted shaft and a capital.</summary>
        private void Column(float x, float z, float y0, float y1, float r)
        {
            float baseH = r * 0.9f, capH = r * 1.1f;
            StoneBox(x - r * 1.35f, x + r * 1.35f, y0, y0 + baseH * 0.5f, z - r * 1.35f, z + r * 1.35f);
            Lathe(x, z, new[] { (r * 1.2f, y0 + baseH * 0.5f), (r * 1.05f, y0 + baseH) }, 8, Flat(1, 1), White);
            Lathe(x, z, new[] { (r, y0 + baseH), (r * 0.88f, y1 - capH) }, 8, Flutes(), White, MathF.PI / 8);
            Lathe(x, z, new[] { (r * 0.9f, y1 - capH), (r * 1.25f, y1 - capH * 0.35f) }, 8, CapitalArt(), White, MathF.PI / 8);
            StoneBox(x - r * 1.4f, x + r * 1.4f, y1 - capH * 0.35f, y1, z - r * 1.4f, z + r * 1.4f);
        }

        /// <summary>A pediment over a front: a triangle with its tympanum from x0 to x1 at z, from y to y + rise, and its roof's two slopes back to zBack.</summary>
        private void Pediment(float x0, float x1, float y, float rise, float z, float zBack)
        {
            float mid = (x0 + x1) / 2f, wM = x1 - x0;
            var face = TympanumArt(wM, rise);
            var a = new Vector3(x0, y, z); var b = new Vector3(x1, y, z); var c = new Vector3(mid, y + rise, z);
            Mesh.Tri(a, b, c, new(face.X, face.Y + face.Height), new(face.X + face.Width, face.Y + face.Height), new(face.X + face.Width / 2f, face.Y),
                Vector3.UnitZ, Vector3.UnitZ, Vector3.UnitZ, White, White, White);
            // Its raking cornices and the roof behind, in patina
            var roof = PatinaArt();
            float len = MathF.Sqrt(wM * wM / 4f + rise * rise);
            var nl = Vector3.Normalize(new Vector3(-rise, wM / 2f, 0));
            var nr = Vector3.Normalize(new Vector3(rise, wM / 2f, 0));
            Q(new(x0 - 0.3f, y - 0.05f, zBack), new(x0 - 0.3f, y - 0.05f, z + 0.35f), new(mid, y + rise + 0.25f, z + 0.35f), new(mid, y + rise + 0.25f, zBack), roof, White, nl);
            Q(new(x1 + 0.3f, y - 0.05f, z + 0.35f), new(x1 + 0.3f, y - 0.05f, zBack), new(mid, y + rise + 0.25f, zBack), new(mid, y + rise + 0.25f, z + 0.35f), roof, White, nr);
            // The raking cornices' fronts: two thin stone bands along the slopes
            var band = CorniceArt(len, 0.5f);
            var dir = Vector3.Normalize(new Vector3(wM / 2f, rise, 0));
            var up = new Vector3(0, 0.45f, 0);
            Q(new(x0 - 0.3f, y - 0.05f, z + 0.36f), new Vector3(mid, y + rise + 0.25f, z + 0.36f) - up, new(mid, y + rise + 0.25f, z + 0.36f), new Vector3(x0 - 0.3f, y - 0.05f, z + 0.36f) + up, band, White, Vector3.UnitZ);
            Q(new Vector3(mid, y + rise + 0.25f, z + 0.36f) - up, new(x1 + 0.3f, y - 0.05f, z + 0.36f), new Vector3(x1 + 0.3f, y - 0.05f, z + 0.36f) + up, new(mid, y + rise + 0.25f, z + 0.36f), band, White, Vector3.UnitZ);
            _ = dir;
        }

        /// <summary>A hip roof of patina from a rectangle at height y to a ridge, its eaves the rectangle's.</summary>
        private void Hip(float x0, float x1, float z0, float z1, float y, float rise)
        {
            var roof = PatinaArt();
            float inset = MathF.Min((x1 - x0), (z1 - z0)) / 2f * 0.85f;
            float rx0 = x0 + inset, rx1 = x1 - inset, rz0 = z0 + inset, rz1 = z1 - inset;
            if (rx1 < rx0) rx0 = rx1 = (x0 + x1) / 2f;
            if (rz1 < rz0) rz0 = rz1 = (z0 + z1) / 2f;
            float yt = y + rise;
            Q(new(x0, y, z1), new(x1, y, z1), new(rx1, yt, rz1), new(rx0, yt, rz1), roof, White, Vector3.Normalize(new Vector3(0, inset, rise)));
            Q(new(x1, y, z0), new(x0, y, z0), new(rx0, yt, rz0), new(rx1, yt, rz0), roof, White, Vector3.Normalize(new Vector3(0, inset, -rise)));
            Q(new(x0, y, z0), new(x0, y, z1), new(rx0, yt, rz1), new(rx0, yt, rz0), roof, White, Vector3.Normalize(new Vector3(-rise, inset, 0)));
            Q(new(x1, y, z1), new(x1, y, z0), new(rx1, yt, rz0), new(rx1, yt, rz1), roof, White, Vector3.Normalize(new Vector3(rise, inset, 0)));
        }

        /// <summary>A balustrade along a box's edge: two thin faces of balusters cut out of the art, its rail on top.</summary>
        private void Balustrade(float x0, float x1, float y, float z0, float z1, float height = 1.1f)
        {
            float thick = 0.25f;
            var front = BalusterArt(x1 - x0, height);
            var side = BalusterArt(z1 - z0, height);
            var rail = Flat(1, 1);
            // The front and back runs, and the two ends
            Box(x0, x1, y, y + height, z1 - thick, z1, front, null, null, White, back: front);
            Box(x0, x1, y, y + height, z0, z0 + thick, front, null, null, White, back: front);
            Box(x0, x0 + thick, y, y + height, z0, z1, null, side, null, White, back: null);
            Box(x1 - thick, x1, y, y + height, z0, z1, null, side, null, White, back: null);
            // The rails on top
            StoneBox(x0 - 0.05f, x1 + 0.05f, y + height - 0.14f, y + height, z1 - thick - 0.05f, z1 + 0.05f);
            StoneBox(x0 - 0.05f, x1 + 0.05f, y + height - 0.14f, y + height, z0 - 0.05f, z0 + thick + 0.05f);
            StoneBox(x0 - 0.05f, x0 + thick + 0.05f, y + height - 0.14f, y + height, z0, z1);
            StoneBox(x1 - thick - 0.05f, x1 + 0.05f, y + height - 0.14f, y + height, z0, z1);
            _ = rail;
        }

        // ---------------------------------------------------------------- the kinds

        /// <summary>The triumphal arch: piers on plinths, the arched opening, engaged columns and reliefs, a cornice, the attic.</summary>
        public void Arch()
        {
            float hw = w / 2f, hd = d / 2f;
            float open = MathF.Min(7f, hw * 0.47f), spring = 6f, crown = spring + open;
            float corniceY = crown + 3.2f, attic = corniceY + 1.0f;
            float atticTop = MathF.Max(attic + 2.4f, h);
            // Plinths under the piers
            StoneBox(-hw - 0.3f, -open - 0.6f, 0, 1.2f, -hd - 0.3f, hd + 0.3f);
            StoneBox(open + 0.6f, hw + 0.3f, 0, 1.2f, -hd - 0.3f, hd + 0.3f);
            // The mass: its front and back with the opening cut out of their art, its ends, the opening's walls and soffit
            var face = ArchFront(w, corniceY, open, spring);
            Q(new(-hw, 0, hd), new(hw, 0, hd), new(hw, corniceY, hd), new(-hw, corniceY, hd), face, White, Vector3.UnitZ);
            Q(new(hw, 0, -hd), new(-hw, 0, -hd), new(-hw, corniceY, -hd), new(hw, corniceY, -hd), face, White, -Vector3.UnitZ);
            var end = ArchEnd(d, corniceY);
            Q(new(-hw, 0, -hd), new(-hw, 0, hd), new(-hw, corniceY, hd), new(-hw, corniceY, -hd), end, White, -Vector3.UnitX);
            Q(new(hw, 0, hd), new(hw, 0, -hd), new(hw, corniceY, -hd), new(hw, corniceY, hd), end, White, Vector3.UnitX);
            var jamb = Ashlar(d, spring);
            Q(new(-open, 0, hd), new(-open, 0, -hd), new(-open, spring, -hd), new(-open, spring, hd), jamb, White, Vector3.UnitX);
            Q(new(open, 0, -hd), new(open, 0, hd), new(open, spring, hd), new(open, spring, -hd), jamb, White, -Vector3.UnitX);
            // The soffit: a half ring of coffered flats
            var coffer = CofferArt(d);
            const int flats = 12;
            for (int i = 0; i < flats; i++)
            {
                float a0 = MathF.PI * i / flats, a1 = MathF.PI * (i + 1) / flats;
                var p0 = new Vector2(-MathF.Cos(a0) * open, spring + MathF.Sin(a0) * open);
                var p1 = new Vector2(-MathF.Cos(a1) * open, spring + MathF.Sin(a1) * open);
                float am = (a0 + a1) / 2f;
                var n = new Vector3(MathF.Cos(am), -MathF.Sin(am), 0);
                Q(new(p0.X, p0.Y, hd), new(p0.X, p0.Y, -hd), new(p1.X, p1.Y, -hd), new(p1.X, p1.Y, hd), coffer, White, n);
            }
            // The top of the mass (under the cornice, seen from the attic's edge)
            Box(-hw, hw, corniceY - 0.01f, corniceY, -hd, hd, null, null, Flat(w, d), White);
            // Engaged columns either side of the opening, front and back
            foreach (float z in new[] { hd + 0.72f, -hd - 0.72f })
                foreach (float x in new[] { -open - 1.2f, -hw + 1.2f, open + 1.2f, hw - 1.2f })
                    Column(x, z, 1.2f, corniceY - 0.2f, 0.5f);
            // The entablature and cornice, the attic and its cap
            Cornice(-hw - 0.5f, hw + 0.5f, corniceY, attic, -hd - 1.4f, hd + 1.4f);
            var atticFace = AtticArt(w - 1.2f, atticTop - attic - 0.5f);
            var atticEnd = Ashlar(d - 0.8f, atticTop - attic - 0.5f);
            Box(-hw + 0.6f, hw - 0.6f, attic, atticTop - 0.5f, -hd + 0.4f, hd - 0.4f, atticFace, atticEnd, null, White);
            Cornice(-hw + 0.3f, hw - 0.3f, atticTop - 0.5f, atticTop, -hd + 0.1f, hd - 0.1f);
        }

        /// <summary>The opera: a centre block with its portico and pediment, lower wings set back, the dome on its drum.</summary>
        public void Opera()
        {
            float hw = w / 2f, hd = d / 2f;
            float centre = MathF.Min(10f, hw * 0.5f);
            const float portico = 6.5f, setBack = 3f;
            float front = hd - portico;            // the centre block's front wall
            float wingFront = front - setBack;
            const float centreH = 16f, wingH = 11.5f;
            // The wings: a rusticated ground storey and a tall arched one, a cornice and a balustrade
            var wingFace = Facade($"wing{(int)(hw - centre)}", hw - centre, wingH - 0.8f, new[]
            {
                new Storey(4.6f, Opening.Arched, true), new Storey(wingH - 0.8f - 4.6f, Opening.TallArched, false)
            }, MathF.Max(2, MathF.Round((hw - centre) / 3.2f)));
            var wingSide = Facade($"wingside{(int)(wingFront + hd)}", wingFront + hd, wingH - 0.8f, new[]
            {
                new Storey(4.6f, Opening.Arched, true), new Storey(wingH - 0.8f - 4.6f, Opening.TallArched, false)
            }, MathF.Max(2, MathF.Round((wingFront + hd) / 3.6f)));
            foreach (float s in new[] { -1f, 1f })
            {
                float a = s < 0 ? -hw : centre, b = s < 0 ? -centre : hw;
                Box(a, b, 0, wingH - 0.8f, -hd, wingFront, wingFace, wingSide, Flat(b - a, wingFront + hd), White);
                Cornice(a - 0.3f, b + 0.3f, wingH - 0.8f, wingH - 0.1f, -hd - 0.3f, wingFront + 0.3f);
                Balustrade(a, b, wingH - 0.1f, -hd, wingFront);
            }
            // The centre block: rusticated ground storey, the tall first storey's arched windows behind the columns, a
            // second storey of small square windows over the portico's roof
            var centreFace = Facade("operacentre", 2 * centre, centreH - 1f, new[]
            {
                new Storey(4.8f, Opening.Arched, true, Door: true), new Storey(6.0f, Opening.TallArched, false), new Storey(centreH - 1f - 10.8f, Opening.Round, false)
            }, 5);
            var centreSide = Facade("operacentreside", front + hd, centreH - 1f, new[]
            {
                new Storey(4.8f, Opening.Arched, true), new Storey(6.0f, Opening.TallArched, false), new Storey(centreH - 1f - 10.8f, Opening.Round, false)
            }, MathF.Max(3, MathF.Round((front + hd) / 3.6f)));
            Box(-centre, centre, 0, centreH - 1f, -hd, front, centreFace, centreSide, Flat(2 * centre, front + hd), White);
            Cornice(-centre - 0.4f, centre + 0.4f, centreH - 1f, centreH, -hd - 0.4f, front + 0.4f);
            Balustrade(-centre, centre, centreH, -hd, front, 1.0f);
            // The portico: a stylobate, six columns, the entablature and the pediment
            float pw = centre - 0.6f, colTop = 10.2f;
            StoneBox(-pw - 0.4f, pw + 0.4f, 0, 0.12f, front, hd);
            float[] xs = { -pw + 0.7f, -pw + 0.7f + (pw - 0.7f - 2.4f) / 2f, -2.4f, 2.4f, pw - 0.7f - (pw - 0.7f - 2.4f) / 2f, pw - 0.7f };
            foreach (float x in xs) Column(x, hd - 0.9f, 0.12f, colTop, 0.48f);
            // Two columns at the back of the portico, against the wall at its ends
            Column(-pw + 0.7f, front + 0.7f, 0.12f, colTop, 0.48f);
            Column(pw - 0.7f, front + 0.7f, 0.12f, colTop, 0.48f);
            Cornice(-pw - 0.3f, pw + 0.3f, colTop, colTop + 1.3f, front, hd + 0.1f);
            Box(-pw - 0.3f, pw + 0.3f, colTop - 0.02f, colTop, front, hd + 0.1f, null, null, Coffers(2 * pw, portico), White, bottom: true);
            Pediment(-pw - 0.3f, pw + 0.3f, colTop + 1.3f, 3.4f, hd + 0.1f, front);
            // The dome on its drum over the centre block's front half
            float cz = front - MathF.Min(8.5f, (front + hd) * 0.4f);
            float r = MathF.Min(6.4f, centre * 0.66f);
            float drumTop = centreH + 1f + 5.2f;
            Lathe(0, cz, new[] { (r + 0.7f, centreH + 1f), (r + 0.7f, centreH + 1.8f) }, 24, Ashlar(2 * MathF.PI * (r + 0.7f) / 24f, 0.8f), White);
            Lathe(0, cz, new[] { (r, centreH + 1.8f), (r, drumTop) }, 24, DrumArt(2 * MathF.PI * r / 24f, drumTop - centreH - 1.8f), White);
            Lathe(0, cz, new[] { (r + 0.45f, drumTop), (r + 0.45f, drumTop + 0.7f) }, 24, CorniceArt(2 * MathF.PI * (r + 0.45f) / 24f, 0.7f), White);
            var rings = new (float, float)[9];
            for (int i = 0; i < rings.Length; i++)
            {
                float t = MathF.PI / 2f * i / (rings.Length - 1);
                rings[i] = (MathF.Max(0.9f, (r + 0.2f) * MathF.Cos(t)), drumTop + 0.7f + r * 1.05f * MathF.Sin(t));
            }
            Lathe(0, cz, rings, 24, DomeArt(), White);
            float lantern = drumTop + 0.7f + r * 1.05f;
            Lathe(0, cz, new[] { (0.9f, lantern - 0.1f), (0.9f, lantern + 1.6f) }, 8, LanternArt(), White);
            Lathe(0, cz, new[] { (1.1f, lantern + 1.6f), (0.2f, lantern + 2.5f), (0.05f, lantern + 3.0f) }, 8, DomeArt(), White);
        }

        /// <summary>The palace: a long front with a projecting centre and corner pavilions, a balustrade and a patina hip.</summary>
        public void Palace()
        {
            float hw = w / 2f, hd = d / 2f;
            const float bodyH = 14.6f, centreH = 16.6f, pavilionH = 15.8f;
            const float centreOut = 2.5f, pavilionOut = 1.4f;
            float bodyFront = hd - centreOut;
            float centreW = MathF.Min(9f, hw * 0.28f), pavW = MathF.Min(6f, hw * 0.18f);
            var storeys = new[] { new Storey(4.6f, Opening.Arched, true), new Storey(5.4f, Opening.PedimentTall, false), new Storey(bodyH - 10f, Opening.Square, false) };
            // The body between the centre and the pavilions
            float bodySpan = hw - centreW - pavW;
            var bodyFace = Facade($"palacebody{(int)bodySpan}", bodySpan, bodyH, storeys, MathF.Round(bodySpan / 3.3f));
            var bodySide = Facade($"palaceside{(int)(bodyFront + hd)}", bodyFront + hd, bodyH, storeys, MathF.Round((bodyFront + hd) / 3.6f));
            var backFace = Facade($"palaceback{(int)w}", w, bodyH, storeys, MathF.Round(w / 3.4f));
            Box(-hw + pavW, -centreW, 0, bodyH, -hd, bodyFront, bodyFace, null, null, White, back: Flat(1, 1));
            Box(centreW, hw - pavW, 0, bodyH, -hd, bodyFront, bodyFace, null, null, White, back: Flat(1, 1));
            Q(new(hw, 0, -hd), new(-hw, 0, -hd), new(-hw, bodyH, -hd), new(hw, bodyH, -hd), backFace, White, -Vector3.UnitZ);
            Cornice(-hw - 0.3f, hw + 0.3f, bodyH, bodyH + 0.7f, -hd - 0.3f, bodyFront + 0.3f);
            Balustrade(-hw + pavW, -centreW, bodyH + 0.7f, -hd, bodyFront);
            Balustrade(centreW, hw - pavW, bodyH + 0.7f, -hd, bodyFront);
            Hip(-hw + 1.2f, hw - 1.2f, -hd + 1.2f, bodyFront - 1.2f, bodyH + 0.7f, 4.2f);
            // The corner pavilions, a little forward and higher, each under a hip of its own
            var pavFace = Facade("palacepavilion", 2 * pavW, pavilionH, storeys, 2);
            var pavSide = Facade($"palacepavside{(int)(bodyFront + pavilionOut + hd)}", bodyFront + pavilionOut + hd, pavilionH, storeys, MathF.Round((bodyFront + pavilionOut + hd) / 3.6f));
            foreach (float s in new[] { -1f, 1f })
            {
                float a = s < 0 ? -hw : hw - 2 * pavW, b = a + 2 * pavW;
                float zf = bodyFront + pavilionOut;
                Box(a, b, 0, pavilionH, -hd, zf, pavFace, pavSide, null, White, back: Flat(1, 1));
                Cornice(a - 0.3f, b + 0.3f, pavilionH, pavilionH + 0.7f, -hd - 0.3f, zf + 0.3f);
                Hip(a - 0.2f, b + 0.2f, -hd - 0.2f, zf + 0.2f, pavilionH + 0.7f, 4.6f);
            }
            // The centre: a rusticated ground storey with three arches, paired columns over it and a pediment
            var centreStoreys = new[] { new Storey(4.6f, Opening.Arched, true, Door: true), new Storey(5.4f, Opening.TallArched, false), new Storey(centreH - 10f, Opening.Round, false) };
            var centreFace = Facade("palacecentre", 2 * centreW, centreH, centreStoreys, 5);
            var centreSide = Ashlar(centreOut + 1f, centreH);
            Box(-centreW, centreW, 0, centreH, bodyFront - 1f, hd, centreFace, centreSide, null, White, back: null);
            Cornice(-centreW - 0.3f, centreW + 0.3f, centreH, centreH + 0.8f, bodyFront - 1f, hd + 0.3f);
            float colZ = hd + 0.62f;   // (clear of the wall: a shaft that cuts it shows its crossing as dashes)
            foreach (float x in new[] { -centreW + 0.8f, -centreW + 1.9f, -2.2f, -1.1f, 1.1f, 2.2f, centreW - 1.9f, centreW - 0.8f })
                Column(x, colZ, 4.6f, 4.6f + 5.4f + 0.6f, 0.4f);
            Cornice(-centreW - 0.2f, centreW + 0.2f, 10.6f, 11.4f, hd - 0.1f, colZ + 0.7f);
            Pediment(-centreW - 0.3f, centreW + 0.3f, centreH + 0.8f, 3.6f, hd + 0.3f, bodyFront - 1f);
            Hip(-centreW, centreW, bodyFront - 6f, bodyFront - 1f, centreH + 0.8f, 3.2f);
        }

        /// <summary>
        /// A rosette of granite laid in the paving, 3 cm over the ground: sixteen rays, two rings of flags, a rim and a
        /// star in its middle, each a shape of its own (2026-12-27), so no edge of it is a stair of texels however near.
        /// </summary>
        public void Rosette()
        {
            float r = MathF.Min(w, d) / 2f;
            Art flag = Slab(Hue(222, 216, 206));
            Color granite = Hue(196, 186, 176), light = Hue(255, 250, 238), dark = Hue(132, 122, 118), red = Hue(186, 118, 100);
            void Ring(float r0, float r1, float y, int sides, Func<int, Color> tint, float gap = 0f)
            {
                for (int i = 0; i < sides; i++)
                    for (int k = 0; k < 4; k++)
                    {
                        float a0 = MathF.Tau * (i + gap + (1f - 2f * gap) * k / 4f) / sides, a1 = MathF.Tau * (i + gap + (1f - 2f * gap) * (k + 1) / 4f) / sides;
                        Vector3 P(float a, float q) => new(MathF.Sin(a) * q, y, MathF.Cos(a) * q);
                        QPart(P(a0, r1), P(a1, r1), P(a1, r0), P(a0, r0), flag, k / 4f, (k + 1) / 4f, 0f, 1f, tint(i), Vector3.UnitY);
                    }
            }
            Ring(0.01f, r, 0.022f, 24, _ => dark);
            Ring(r * 0.93f, r * 0.985f, 0.03f, 48, i => i % 2 == 0 ? red : granite, 0.03f);
            Ring(r * 0.86f, r * 0.92f, 0.03f, 32, _ => light, 0.02f);
            Ring(r * 0.545f, r * 0.85f, 0.03f, 32, i => i % 2 == 0 ? granite : light, 0.022f);
            Ring(r * 0.23f, r * 0.535f, 0.03f, 16, i => i % 2 == 0 ? light : granite, 0.02f);
            Ring(r * 0.18f, r * 0.222f, 0.03f, 16, _ => red, 0.02f);
            // The star: eight points over the middle, each of a lit half and a shaded one
            for (int i = 0; i < 8; i++)
            {
                float a = MathF.Tau * i / 8, half = MathF.Tau / 16, far = r * (i % 2 == 0 ? 0.5f : 0.36f), near = r * 0.13f;
                Vector3 c = new(0, 0.038f, 0), tip = new(MathF.Sin(a) * far, 0.038f, MathF.Cos(a) * far);
                Vector2 uv = new(flag.X + flag.Width / 2f, flag.Y + flag.Height / 2f);
                foreach (float s in new[] { -1f, 1f })
                {
                    Vector3 q = new(MathF.Sin(a + half * s) * near, 0.038f, MathF.Cos(a + half * s) * near);
                    var tint = s < 0 ? red : light;
                    if (s < 0) Mesh.Tri(c, q, tip, uv, uv, uv, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, tint, tint, tint);
                    else Mesh.Tri(c, tip, q, uv, uv, uv, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, tint, tint, tint);
                }
            }
        }

        /// <summary>A kiosk (a bandstand): a stone platform, slim iron columns, a railing and a patina cone.</summary>
        public void Kiosk()
        {
            float r = MathF.Min(w, d) / 2f - 0.2f;
            Lathe(0, 0, new[] { (r + 0.2f, 0f), (r + 0.2f, 0.45f) }, 8, Ashlar(2 * MathF.PI * r / 8f, 0.45f), White, MathF.PI / 8);
            Disc(0, 0, r + 0.2f, 0.45f, 8, Flat(1, 1), White);
            Lathe(0, 0, new[] { (r - 0.1f, 0.45f), (r - 0.1f, 1.35f) }, 8, RailingArt(), White, MathF.PI / 8);
            for (int i = 0; i < 8; i++)
            {
                float a = MathF.Tau * i / 8 + MathF.PI / 8;
                float x = MathF.Sin(a) * (r - 0.15f), z = MathF.Cos(a) * (r - 0.15f);
                Lathe(x, z, new[] { (0.09f, 0.45f), (0.09f, 3.3f) }, 6, IronArt(), White);
            }
            Lathe(0, 0, new[] { (r + 0.1f, 3.3f), (r + 0.1f, 3.65f) }, 8, IronFriezeArt(), White, MathF.PI / 8);
            Lathe(0, 0, new[] { (r + 0.6f, 3.6f), (r * 0.25f, 5.2f), (0.15f, 5.6f), (0.02f, 6.0f) }, 8, PatinaArt(), White, MathF.PI / 8);
        }

        // ---------------------------------------------------------------- the art

        private static int Tx(float metres) => Math.Clamp((int)MathF.Round(metres * T), 2, ArtSheet.Width - 4);

        private Art Flat(float wM, float hM) => kit.Face("mon.flat", 8, 8, c =>
        {
            c.Rect(0, 0, 8, 8, Stone);
            c.Rect(1, 1, 6, 6, PixelCanvas.Mix(Stone, StoneLight, 0.3f));
        });

        /// <summary>Courses of limestone 0.6 m high of blocks 1.2 to 1.8 m long, staggered; rusticated where asked.</summary>
        private Art Ashlar(float wM, float hM, bool rustic = false)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.ashlar.{tw}x{th}.{(rustic ? 1 : 0)}", tw, th, c => PaintAshlar(c, 0, 0, tw, th, rustic, tw * 31 + th));
        }

        private static void PaintAshlar(PixelCanvas c, int x0, int y0, int tw, int th, bool rustic, int seed)
        {
            int course = (int)MathF.Round(0.6f * T);
            uint s = (uint)(seed * 2654435761u + 12345u);
            uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
            for (int row = 0, y = th; y > 0; row++, y -= course)
            {
                int top = Math.Max(0, y - course);
                int x = -(int)(Next() % (uint)(course * 2));
                while (x < tw)
                {
                    int len = (int)(1.2f * T) + (int)(Next() % (uint)(0.6f * T));
                    int bx = Math.Max(0, x), bw = Math.Min(tw, x + len) - bx;
                    if (bw > 0)
                    {
                        int jitter = (int)(Next() % 9) - 4;
                        var tone = new Color((byte)Math.Clamp(Stone.R + jitter, 0, 255), (byte)Math.Clamp(Stone.G + jitter, 0, 255), (byte)Math.Clamp(Stone.B + jitter - 1, 0, 255), (byte)255);
                        c.Rect(x0 + bx, y0 + top, bw, y - top, tone);
                        if (rustic)
                        {
                            c.HLine(x0 + bx, y0 + top, bw, StoneLight);
                            c.HLine(x0 + bx, y0 + top + 1, bw, PixelCanvas.Mix(tone, StoneLight, 0.5f));
                            c.HLine(x0 + bx, y0 + y - 2, bw, StoneShade);
                            c.VLine(x0 + bx, y0 + top, y - top, PixelCanvas.Mix(tone, StoneLight, 0.6f));
                            c.VLine(x0 + bx + bw - 2, y0 + top, y - top, StoneShade);
                        }
                        else
                            c.HLine(x0 + bx, y0 + top, bw, PixelCanvas.Mix(tone, StoneLight, 0.45f));
                    }
                    x += len;
                    if (x < tw && x > 0) c.VLine(x0 + x - 1, y0 + top, y - top, rustic ? DeepJoint : Joint);
                }
                c.HLine(x0, y0 + y - 1, tw, rustic ? DeepJoint : Joint);
            }
        }

        private Art CorniceArt(float wM, float hM)
        {
            int tw = Tx(wM), th = Math.Max(4, Tx(hM));
            return kit.Face($"mon.cornice.{tw}x{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, Stone);
                c.HLine(0, 0, tw, StoneLight);
                c.HLine(0, 1, tw, StoneLight);
                int band = th / 3;
                c.Rect(0, band, tw, Math.Max(1, band / 2), PixelCanvas.Mix(Stone, StoneShade, 0.35f));
                // Dentils under the corona
                int dy = band + band / 2 + 1, dh = Math.Max(2, th - dy - 2);
                for (int x = 1; x < tw; x += 5)
                {
                    c.Rect(x, dy, 3, dh, StoneLight);
                    c.Rect(x + 3, dy, 2, dh, StoneShade);
                }
                c.HLine(0, th - 2, tw, StoneShade);
                c.HLine(0, th - 1, tw, PixelCanvas.Shadow(StoneShade, 0.25f));
            });
        }

        private Art Flutes() => kit.Face("mon.flutes", 12, 64, c =>
        {
            c.Rect(0, 0, 12, 64, Stone);
            for (int x = 0; x < 12; x += 6)
            {
                c.VLine(x + 1, 0, 64, StoneLight);
                c.VLine(x + 2, 0, 64, PixelCanvas.Mix(Stone, StoneLight, 0.5f));
                c.VLine(x + 4, 0, 64, StoneShade);
                c.VLine(x + 5, 0, 64, PixelCanvas.Mix(Stone, StoneShade, 0.5f));
            }
        });

        private Art CapitalArt() => kit.Face("mon.capital", 12, 12, c =>
        {
            c.Rect(0, 0, 12, 12, Stone);
            // Volutes and leaves, our own
            c.Rect(0, 0, 12, 2, StoneLight);
            Pix.Disc(c, 0, 1, 5, StoneShade);
            Pix.Disc(c, 7, 1, 5, StoneShade);
            Pix.Disc(c, 1, 2, 3, StoneLight);
            Pix.Disc(c, 8, 2, 3, StoneLight);
            for (int x = 1; x < 12; x += 3) c.VLine(x, 7, 5, StoneShade);
            c.HLine(0, 11, 12, StoneShade);
        });

        private Art TympanumArt(float wM, float hM)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.tympanum.{tw}x{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, StoneShade);
                // A frame along the slopes and the base, a lighter field sunk inside it, a wreath and two garlands
                c.Rect(0, th - 5, tw, 5, Stone);
                c.HLine(0, th - 5, tw, StoneLight);
                for (int y = 0; y < th - 5; y++)
                {
                    float share = (float)y / th;
                    int half = (int)(tw / 2f * share);
                    int inner = Math.Max(0, half - 6);
                    c.Rect(tw / 2 - half, y, 2 * half, 1, Stone);
                    if (inner > 0 && y > 6) c.Rect(tw / 2 - inner, y, 2 * inner, 1, PixelCanvas.Mix(Stone, StoneShade, 0.45f));
                }
                int cx = tw / 2, cy = th * 2 / 3;
                int rr = Math.Max(4, th / 5);
                PaintWreath(c, cx, cy, rr);
                for (int x = cx - rr * 4; x < cx - rr - 2; x++) c.Set(x, cy + (int)(MathF.Sin((x - cx) * 0.25f) * 2), StoneLight);
                for (int x = cx + rr + 2; x < cx + rr * 4; x++) c.Set(x, cy + (int)(MathF.Sin((x - cx) * 0.25f) * 2), StoneLight);
            });
        }

        private static void PaintWreath(PixelCanvas c, int cx, int cy, int r)
        {
            for (int i = 0; i < 28; i++)
            {
                float a = MathF.Tau * i / 28;
                int x = cx + (int)MathF.Round(MathF.Cos(a) * r), y = cy + (int)MathF.Round(MathF.Sin(a) * r);
                c.Rect(x - 1, y - 1, 3, 2, i % 2 == 0 ? StoneLight : PixelCanvas.Mix(Stone, StoneLight, 0.4f));
                c.Set(x, y + 1, StoneShade);
            }
        }

        private Art PatinaArt() => kit.Face("mon.patina", 16, 32, c =>
        {
            c.Rect(0, 0, 16, 32, Patina);
            for (int x = 0; x < 16; x += 8)
            {
                c.VLine(x, 0, 32, PatinaDark);
                c.VLine(x + 1, 0, 32, PixelCanvas.Light1(Patina, 0.3f));
            }
            for (int y = 3; y < 32; y += 7) c.HLine(0, y, 16, PixelCanvas.Mix(Patina, PatinaDark, 0.4f));
        });

        private Art DomeArt() => kit.Face("mon.dome", 16, 48, c =>
        {
            c.Rect(0, 0, 16, 48, Patina);
            c.VLine(0, 0, 48, PatinaDark);
            c.VLine(1, 0, 48, PixelCanvas.Light1(Patina, 0.35f));
            c.VLine(2, 0, 48, PixelCanvas.Light1(Patina, 0.15f));
            c.VLine(15, 0, 48, PixelCanvas.Mix(Patina, PatinaDark, 0.5f));
            for (int y = 5; y < 48; y += 9) c.HLine(3, y, 12, PixelCanvas.Mix(Patina, PatinaDark, 0.3f));
        });

        private Art DrumArt(float wM, float hM)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.drum.{tw}x{th}", tw, th, c =>
            {
                PaintAshlar(c, 0, 0, tw, th, false, 77);
                // A pilaster at the flat's edge and a round window in its middle
                c.Rect(0, 0, 3, th, StoneLight);
                c.VLine(3, 0, th, StoneShade);
                int size = Math.Min(tw - 8, th / 2);
                int wx = (tw - size) / 2, wy = (th - size) / 2;
                Pix.Disc(c, wx - 2, wy - 2, size + 4, StoneLight);
                Pix.Disc(c, wx, wy, size, Glass);
                Pix.Lit(c, wx, wy, size, size, ArtSheet.PublicLight);
                c.SetRaw(wx + size / 2, wy + size / 2, new Color(GlassLight.R, GlassLight.G, GlassLight.B, ArtSheet.PublicLight));
            });
        }

        private Art LanternArt() => kit.Face("mon.lantern", 12, 20, c =>
        {
            c.Rect(0, 0, 12, 20, Stone);
            c.Rect(3, 4, 6, 12, Glass);
            Pix.Lit(c, 3, 4, 6, 12, ArtSheet.PublicLight);
            c.HLine(0, 0, 12, StoneLight);
            c.HLine(0, 19, 12, StoneShade);
        });

        private Art CofferArt(float dM)
        {
            int tw = 24, th = Tx(dM);
            return kit.Face($"mon.coffer.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, StoneShade);
                for (int y = 2; y + 14 < th; y += 16)
                {
                    Pix.Sunken(c, 3, y, tw - 6, 13, Tone.Of(PixelCanvas.Mix(Stone, StoneShade, 0.55f)));
                    c.Rect(tw / 2 - 1, y + 5, 3, 3, StoneLight);
                }
            });
        }

        private Art Coffers(float wM, float dM)
        {
            int tw = Tx(wM), th = Tx(dM);
            return kit.Face($"mon.coffers.{tw}x{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, StoneShade);
                for (int y = 3; y + 14 < th; y += 17)
                    for (int x = 3; x + 14 < tw; x += 17)
                        Pix.Sunken(c, x, y, 14, 14, Tone.Of(PixelCanvas.Mix(Stone, StoneShade, 0.6f)));
            });
        }

        /// <summary>The arch's front: courses of stone, rusticated to the springing, the opening cut out, voussoirs and a keystone round it, a relief on each pier, wreaths in the spandrels.</summary>
        private Art ArchFront(float wM, float hM, float open, float spring)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.archfront.{tw}x{th}", tw, th, c =>
            {
                PaintAshlar(c, 0, 0, tw, th, false, 501);
                int springRow = th - Tx(spring);
                PaintAshlar(c, 0, springRow, tw, th - springRow, true, 502);
                float cx = tw / 2f, cy = springRow, r = open * T;
                // Voussoirs round the opening: a ring of wedges 1.1 m deep, and the keystone
                float ring = 1.1f * T;
                for (int y = 0; y < th; y++)
                    for (int x = 0; x < tw; x++)
                    {
                        float dx = x + 0.5f - cx, dy = cy - (y + 0.5f);
                        float dist = MathF.Sqrt(dx * dx + dy * dy);
                        if (dy >= 0 && dist >= r && dist < r + ring)
                        {
                            float ang = MathF.Atan2(dy, dx);
                            int wedge = (int)(ang / MathF.PI * 17);
                            float frac = ang / MathF.PI * 17 - wedge;
                            var col = frac < 0.08f ? Joint : (dist > r + ring - 2 ? Joint : dist < r + 2 ? StoneLight : Stone);
                            c.SetRaw(x, y, col);
                        }
                    }
                int kw = Tx(1.3f), kh = Tx(1.8f);
                Pix.Raised(c, (int)cx - kw / 2, (int)(cy - r - ring) - 3, kw, kh, Tone.Of(StoneLight));
                // Relief panels on the piers, between the columns, under the cornice
                int pierW = (int)((wM / 2f - open) * T);
                int panelW = Math.Max(10, pierW - Tx(3.6f)), panelH = Tx(4.2f);
                foreach (int px in new[] { (pierW - panelW) / 2, tw - pierW + (pierW - panelW) / 2 })
                {
                    int py = springRow - panelH - Tx(1.2f);
                    PaintRelief(c, px, py, panelW, panelH);
                    // A smaller panel under it in the rustication: a laurel band
                    Pix.Sunken(c, px, springRow + Tx(1.6f), panelW, Tx(1.6f), Tone.Of(PixelCanvas.Mix(Stone, StoneShade, 0.3f)));
                    for (int x = px + 3; x < px + panelW - 3; x += 4) c.Rect(x, springRow + Tx(1.6f) + 6, 2, 4, StoneLight);
                }
                // Wreaths in the spandrels
                int sy = (int)(cy - r * 0.75f);
                PaintWreath(c, (int)(cx - r - ring * 0.6f) + 2, sy, Tx(0.9f));
                PaintWreath(c, (int)(cx + r + ring * 0.6f) - 2, sy, Tx(0.9f));
                // The opening itself, cut out of the face
                for (int y = 0; y < th; y++)
                    for (int x = 0; x < tw; x++)
                    {
                        float dx = x + 0.5f - cx, dy = cy - (y + 0.5f);
                        bool inside = MathF.Abs(dx) < r && (dy < 0 || dx * dx + dy * dy < r * r);
                        if (inside) c.SetRaw(x, y, new Color(0, 0, 0, 0));
                    }
                // The impost: a moulding at the springing across each pier
                c.Rect(0, springRow - 3, (int)(cx - r), 3, StoneLight);
                c.Rect((int)(cx + r), springRow - 3, tw - (int)(cx + r), 3, StoneLight);
                c.HLine(0, springRow, (int)(cx - r), StoneShade);
                c.HLine((int)(cx + r), springRow, tw - (int)(cx + r), StoneShade);
            });
        }

        /// <summary>A relief: a sunken frame with a figure of our own (a standard-bearer and a horse, in silhouettes of light stone) over garlands.</summary>
        private static void PaintRelief(PixelCanvas c, int x, int y, int pw, int ph)
        {
            Pix.Sunken(c, x - 3, y - 3, pw + 6, ph + 6, Tone.Of(StoneShade));
            c.Rect(x, y, pw, ph, PixelCanvas.Mix(Stone, StoneShade, 0.45f));
            var raised = StoneLight;
            var edge = PixelCanvas.Mix(Stone, StoneShade, 0.15f);
            int gy = y + ph - ph / 5;
            // The ground line and a garland swag under it
            c.Rect(x, gy, pw, 2, raised);
            for (int i = 0; i < pw; i++) c.Set(x + i, gy + 4 + (int)(MathF.Abs(MathF.Sin(i * MathF.PI / (pw / 2f))) * 4), raised);
            // A horse: body, neck, head, legs
            int hx = x + pw / 2 - pw / 6, hy = gy - ph / 3;
            c.Rect(hx, hy, pw / 3, ph / 7, raised);
            c.Rect(hx + pw / 3 - 3, hy - ph / 8, 4, ph / 8 + 2, raised);
            c.Rect(hx + pw / 3 - 3, hy - ph / 8 - 3, 7, 4, raised);
            foreach (int lx in new[] { hx + 1, hx + 4, hx + pw / 3 - 5, hx + pw / 3 - 2 }) c.Rect(lx, hy + ph / 7, 2, gy - hy - ph / 7, raised);
            // The rider with a standard
            c.Rect(hx + pw / 9, hy - ph / 6, 4, ph / 6, raised);
            Pix.Disc(c, hx + pw / 9 - 1, hy - ph / 6 - 5, 6, raised);
            c.VLine(hx + pw / 9 + 6, y + 3, hy - y - 2, raised);
            c.Rect(hx + pw / 9 + 7, y + 3, pw / 6, ph / 8, raised);
            // A light from the top left: the figures' lower right edges in shade
            for (int py = y; py < gy; py++)
                for (int px = x; px < x + pw - 1; px++)
                    if (c.Get(px, py).Equals(raised) && !c.Get(px + 1, py + 1).Equals(raised)) c.Set(px + 1, py + 1, edge);
        }

        private Art ArchEnd(float dM, float hM)
        {
            int tw = Tx(dM), th = Tx(hM);
            return kit.Face($"mon.archend.{tw}x{th}", tw, th, c =>
            {
                PaintAshlar(c, 0, 0, tw, th, false, 503);
                int springRow = th - Tx(6f);
                PaintAshlar(c, 0, springRow, tw, th - springRow, true, 504);
                int pw = tw - Tx(2.4f), ph = Tx(4.2f);
                PaintRelief(c, (tw - pw) / 2, springRow - ph - Tx(1.2f), pw, ph);
            });
        }

        private Art AtticArt(float wM, float hM)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.attic.{tw}x{th}", tw, th, c =>
            {
                PaintAshlar(c, 0, 0, tw, th, false, 505);
                int bw = tw * 2 / 3, bh = th * 3 / 5, bx = (tw - bw) / 2, by = (th - bh) / 2;
                Pix.Sunken(c, bx, by, bw, bh, Tone.Of(PixelCanvas.Mix(Stone, StoneShade, 0.2f)));
                string text = "PATRIA  VOIOASA";
                int scale = Math.Max(1, Math.Min(bh / 10, bw / (Pix.TextWidth(text) + 4)));
                int tx = bx + (bw - Pix.TextWidth(text, scale)) / 2, ty = by + (bh - 7 * scale) / 2;
                Pix.Text(c, tx + 1, ty + 1, text, StoneLight, scale);
                Pix.Text(c, tx, ty, text, PixelCanvas.Shadow(StoneShade, 0.3f), scale);
                // Panels at the ends, each with a wreath
                int pw = (tw - bw) / 2 - 8;
                if (pw > 10)
                {
                    Pix.Sunken(c, 4, by, pw, bh, Tone.Of(PixelCanvas.Mix(Stone, StoneShade, 0.2f)));
                    Pix.Sunken(c, tw - 4 - pw, by, pw, bh, Tone.Of(PixelCanvas.Mix(Stone, StoneShade, 0.2f)));
                    PaintWreath(c, 4 + pw / 2, by + bh / 2, Math.Min(pw, bh) / 3);
                    PaintWreath(c, tw - 4 - pw / 2, by + bh / 2, Math.Min(pw, bh) / 3);
                }
            });
        }

        private enum Opening { None, Arched, TallArched, Square, Round, PedimentTall }

        private readonly record struct Storey(float Height, Opening Window, bool Rustic, bool Door = false);

        /// <summary>A front of storeys from the bottom up, each its windows in bays, a band between storeys; a door in the middle bay of a storey that asks.</summary>
        private Art Facade(string key, float wM, float hM, Storey[] storeys, float bays)
        {
            int tw = Tx(wM), th = Tx(hM);
            int nb = Math.Max(1, (int)bays);
            return kit.Face($"mon.facade.{key}.{tw}x{th}.{nb}", tw, th, c =>
            {
                int y = th;
                foreach (var s in storeys)
                {
                    int sh = Math.Min(y, Tx(s.Height));
                    int top = y - sh;
                    PaintAshlar(c, 0, top, tw, sh, s.Rustic, key.Length * 13 + top);
                    // A band at the storey's top
                    if (top > 0)
                    {
                        c.Rect(0, top, tw, 3, StoneLight);
                        c.HLine(0, top + 3, tw, StoneShade);
                    }
                    float bay = tw / (float)nb;
                    for (int b = 0; b < nb; b++)
                    {
                        int cx = (int)(bay * (b + 0.5f));
                        bool door = s.Door && b == nb / 2;
                        PaintOpening(c, cx, top, sh, bay, door ? Opening.Arched : s.Window, door);
                    }
                    y = top;
                }
            });
        }

        private static void PaintOpening(PixelCanvas c, int cx, int top, int sh, float bay, Opening kind, bool door)
        {
            if (kind == Opening.None) return;
            int ww = (int)MathF.Min(bay * 0.46f, 1.5f * T), wh;
            int wy;
            switch (kind)
            {
                case Opening.Round:
                {
                    int size = Math.Min(ww, sh - 10);
                    if (size < 6) return;
                    int x = cx - size / 2, yy = top + (sh - size) / 2 + 1;
                    Pix.Disc(c, x - 3, yy - 3, size + 6, StoneLight);
                    Pix.Disc(c, x, yy, size, Glass);
                    Pix.Lit(c, x, yy, size, size, ArtSheet.PublicLight);
                    return;
                }
                case Opening.Square:
                    wh = Math.Min((int)(sh * 0.5f), ww + 4);
                    wy = top + (sh - wh) / 2 + 2;
                    break;
                default:
                    wh = (int)(sh * (kind == Opening.Arched ? 0.62f : 0.66f));
                    wy = top + sh - wh - (int)(sh * (kind == Opening.Arched ? 0.12f : 0.16f));
                    break;
            }
            if (door)
            {
                ww = (int)MathF.Min(bay * 0.6f, 2.2f * T);
                wh = (int)(sh * 0.8f);
                wy = top + sh - wh;
            }
            int x0 = cx - ww / 2;
            bool arched = kind is Opening.Arched or Opening.TallArched || door;
            // The surround of light stone, the glass (lit after dark), mullions and a keystone or a pediment
            c.Rect(x0 - 3, wy - (arched ? ww / 2 : 0) - 3, ww + 6, wh + (arched ? ww / 2 : 0) + 3, StoneLight);
            if (arched) Pix.Disc(c, x0 - 3, wy - ww / 2 - 3, ww + 6, StoneLight);
            var fill = door ? Wood : Glass;
            c.Rect(x0, wy, ww, wh, fill);
            if (arched) Pix.Disc(c, x0, wy - ww / 2, ww, door ? Glass : Glass);
            if (door)
            {
                // The fanlight's disc ran down over the leaves: the wood goes back over its lower half
                c.Rect(x0, wy, ww, wh, Wood);
                Pix.Lit(c, x0, wy - ww / 2, ww, ww / 2 + 1, ArtSheet.PublicLight);
                c.VLine(cx, wy, wh, PixelCanvas.Shadow(Wood, 0.4f));
                c.HLine(x0, wy, ww, StoneLight);
                for (int py = wy + 6; py < wy + wh - 4; py += 10)
                {
                    Pix.Sunken(c, x0 + 2, py, ww / 2 - 4, 7, Tone.Of(Wood));
                    Pix.Sunken(c, cx + 2, py, ww / 2 - 4, 7, Tone.Of(Wood));
                }
            }
            else
            {
                Pix.Lit(c, x0, wy - (arched ? ww / 2 : 0), ww, wh + (arched ? ww / 2 : 0), ArtSheet.PublicLight);
                c.VLine(cx, wy - (arched ? ww / 2 : 0), wh + (arched ? ww / 2 : 0), StoneLight);
                for (int py = wy + wh / 3; py < wy + wh; py += wh / 3) c.HLine(x0, py, ww, StoneLight);
                c.Set(x0 + 2, wy + 2, GlassLight);
                c.Set(x0 + 3, wy + 3, GlassLight);
            }
            // The sill
            c.Rect(x0 - 4, wy + wh, ww + 8, 3, StoneLight);
            c.HLine(x0 - 4, wy + wh + 3, ww + 8, StoneShade);
            if (arched)
                Pix.Raised(c, cx - 3, wy - ww / 2 - 4, 6, 7, Tone.Of(StoneLight));
            if (kind == Opening.PedimentTall)
            {
                int py = wy - 4;
                for (int i = 0; i < 6; i++) c.HLine(x0 - 4 + i * (ww + 8) / 12, py - i, ww + 8 - i * (ww + 8) / 6, i == 5 ? StoneShade : StoneLight);
                c.HLine(x0 - 4, py + 1, ww + 8, StoneShade);
            }
        }

        private Art BalusterArt(float wM, float hM)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.baluster.{tw}x{th}", tw, th, c =>
            {
                // Balusters a fifth of a metre apart, the gaps left clear; a plinth at the foot
                c.Rect(0, th - 4, tw, 4, Stone);
                c.HLine(0, th - 4, tw, StoneLight);
                int step = (int)(0.32f * T);
                for (int x = 1; x + 4 <= tw; x += step)
                    for (int y = 1; y < th - 4; y++)
                    {
                        float t = (float)y / (th - 4);
                        int half = t < 0.18f ? 1 : t < 0.55f ? 2 : t < 0.85f ? 3 : 2;
                        for (int k = -half; k <= half; k++)
                            c.SetRaw(x + 2 + k, y, k < 0 ? StoneLight : k == half ? StoneShade : Stone);
                    }
                // Pedestals every so often
                for (int x = 0; x < tw; x += step * 6) c.Rect(x, 0, Math.Min(5, tw - x), th, Stone);
            });
        }

        private Art WaterArt() => kit.Face("mon.water", 48, 48, c =>
        {
            var deep = new Color(58, 104, 140, 255);
            var light = new Color(150, 196, 214, 255);
            for (int y = 0; y < 48; y++)
                for (int x = 0; x < 48; x++)
                {
                    float dx = x - 23.5f, dy = y - 23.5f, dist = MathF.Sqrt(dx * dx + dy * dy);
                    float ring = MathF.Sin(dist * 0.9f) * 0.5f + 0.5f;
                    c.SetRaw(x, y, PixelCanvas.Mix(deep, new Color(84, 132, 164, 255), ring * 0.5f + dist / 60f));
                    if (ring > 0.93f) c.SetRaw(x, y, light);
                }
        });

        private Art CurtainArt() => kit.Face("mon.curtain", 32, 32, c =>
        {
            // Falling water as streaks over a sheet of paler blue (never clear: the dark inside of the bowl showed through)
            c.Rect(0, 0, 32, 32, new Color(118, 166, 196, 255));
            for (int x = 0; x < 32; x++)
            {
                if (x % 3 == 2) continue;
                for (int y = (x * 7) % 5; y < 32; y++)
                    c.SetRaw(x, y, x % 3 == 0 ? new Color(222, 238, 246, 255) : new Color(160, 200, 222, 255));
            }
            for (int x = 0; x < 32; x++) c.SetRaw(x, 31, new Color(236, 246, 250, 255));
        });

        private Art BronzeArt() => kit.Face("mon.bronze", 16, 16, c =>
        {
            c.Rect(0, 0, 16, 16, Bronze);
            c.VLine(2, 0, 16, PixelCanvas.Light1(Bronze, 0.3f));
            c.VLine(11, 0, 16, BronzePatina);
            c.VLine(12, 0, 16, PixelCanvas.Mix(Bronze, BronzePatina, 0.5f));
            c.HLine(0, 9, 16, PixelCanvas.Mix(Bronze, BronzePatina, 0.4f));
        });

        private Art IronArt() => kit.Face("mon.iron", 8, 8, c =>
        {
            c.Rect(0, 0, 8, 8, Iron);
            c.VLine(1, 0, 8, PixelCanvas.Light1(Iron, 0.25f));
        });

        private Art LampGlassArt() => kit.Face("mon.lampglass", 8, 12, c =>
        {
            c.Rect(0, 0, 8, 12, new Color(236, 214, 150, 255));
            Pix.Lit(c, 0, 0, 8, 12, ArtSheet.PublicLight);
            c.VLine(0, 0, 12, Iron);
            c.SetRaw(3, 3, new Color((byte)255, (byte)246, (byte)214, ArtSheet.PublicLight));
        });

        private Art WoodArt() => kit.Face("mon.wood", 16, 8, c =>
        {
            c.Rect(0, 0, 16, 8, new Color(140, 96, 58, 255));
            c.HLine(0, 3, 16, new Color(96, 62, 38, 255));
            c.HLine(0, 7, 16, new Color(96, 62, 38, 255));
            c.HLine(0, 0, 16, new Color(176, 128, 82, 255));
        });

        private Art FlowersArt() => kit.Face("mon.flowers", 48, 48, c =>
        {
            var leaf = new Color(60, 112, 50, 255);
            c.Rect(0, 0, 48, 48, leaf);
            uint s = 9001u;
            uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
            Color[] colours = { new(214, 54, 50, 255), new(244, 240, 228, 255), new(240, 196, 52, 255), new(200, 40, 76, 255) };
            for (int i = 0; i < 260; i++)
            {
                int x = (int)(Next() % 47), y = (int)(Next() % 47);
                if (i % 3 == 0) { c.Rect(x, y, 2, 1, new Color(84, 146, 64, 255)); continue; }
                var col = colours[(x / 12 + y / 12) % colours.Length];
                if (Next() % 4 == 0) col = colours[Next() % (uint)colours.Length];
                c.Rect(x, y, 2, 2, col);
                c.Set(x, y, PixelCanvas.Light1(col, 0.4f));
            }
        });

        private Art RailingArt() => kit.Face("mon.railing", 32, 16, c =>
        {
            c.HLine(0, 0, 32, Iron);
            c.HLine(0, 1, 32, Iron);
            c.HLine(0, 15, 32, Iron);
            for (int x = 1; x < 32; x += 4) c.VLine(x, 0, 16, Iron);
            for (int x = 3; x < 32; x += 8) { c.Set(x, 7, Iron); c.Set(x + 1, 8, Iron); c.Set(x - 1, 8, Iron); }
        });

        private Art IronFriezeArt() => kit.Face("mon.ironfrieze", 32, 8, c =>
        {
            c.Rect(0, 0, 32, 8, Iron);
            for (int x = 0; x < 32; x += 6) Pix.Disc(c, x + 1, 2, 4, PixelCanvas.Light1(Iron, 0.3f));
        });
    }
}
