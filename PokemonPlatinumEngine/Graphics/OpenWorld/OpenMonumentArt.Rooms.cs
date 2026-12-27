using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The furniture of a room that is stood in (2026-12-26, the user's word: "inside the 3D worlds the insides of the
/// houses should no longer be pixel art but modelled as they should be"; style guide, "Rooms in the round"): the same
/// pieces on the same tiles as the grid's (<see cref="PropModels"/>), built of turned legs, cushions with a swell to
/// them, books that are books, cloth that hangs in folds. One tile is a metre. What is not here is still the grid's
/// piece, its art drawn again without its squares (<see cref="FineArt"/>). GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>The colours a region's rooms are furnished in.</summary>
    internal sealed record RoomLook(string Key, Color Wood, Color WoodDark, Color Accent, Color AccentDeep, Color Fabric, Color FabricPale, Color Worktop, Color Metal);

    private static Color Hue(int r, int g, int b) => new((byte)r, (byte)g, (byte)b, (byte)255);

    private static readonly RoomLook PaldeaRoom = new("paldea", Hue(196, 138, 84), Hue(122, 76, 44), Hue(46, 92, 160), Hue(30, 60, 116), Hue(200, 96, 62), Hue(246, 226, 186), Hue(238, 230, 214), Hue(196, 160, 92));
    private static readonly RoomLook GalarRoom = new("galar", Hue(134, 86, 54), Hue(74, 44, 30), Hue(44, 92, 74), Hue(26, 60, 50), Hue(142, 48, 58), Hue(232, 214, 184), Hue(64, 68, 72), Hue(204, 168, 98));
    private static readonly RoomLook CarpathiaRoom = new("carpathia", Hue(212, 166, 112), Hue(132, 86, 52), Hue(52, 100, 164), Hue(34, 68, 118), Hue(186, 50, 50), Hue(248, 242, 228), Hue(226, 212, 186), Hue(152, 150, 146));
    private static readonly RoomLook CenterRoom = new("center", Hue(220, 184, 140), Hue(158, 118, 84), Hue(214, 64, 72), Hue(158, 40, 52), Hue(226, 96, 104), Hue(252, 240, 238), Hue(250, 250, 252), Hue(206, 210, 220));
    private static readonly RoomLook LabRoom = new("lab", Hue(224, 226, 232), Hue(140, 150, 168), Hue(84, 118, 160), Hue(58, 84, 122), Hue(92, 128, 172), Hue(240, 244, 250), Hue(248, 249, 252), Hue(188, 196, 208));

    internal static RoomLook LookOfRoom(Map map) => IsKeep(map) ? KeepRoom : map.Interior switch
    {
        InteriorStyle.PokemonCenter => CenterRoom,
        InteriorStyle.Lab => LabRoom,
        _ => RegionDatabase.RegionOfMap(map.Name)?.Id switch { "Galar" => GalarRoom, "Carpathia" => CarpathiaRoom, _ => PaldeaRoom }
    };

    /// <summary>Builds a room's piece as a model, or says no: then it is the grid's own.</summary>
    internal static bool BuildRoomPiece(KitBuilder kit, Prop p, Map map)
    {
        float w = p.Width, d = p.Depth;
        var mason = new Mason(kit, w, d, 2f);
        var look = LookOfRoom(map);
        int seed = p.X * 31 + p.Y * 17 + 5;
        bool home = map.Interior == InteriorStyle.House;
        switch (p.Type)
        {
            case PropType.Table: mason.RoomTable(look, seed, map.Interior == InteriorStyle.House); break;
            case PropType.Chair: mason.RoomChair(look); break;
            case PropType.Cushion: mason.RoomCushion(look, seed); break;
            case PropType.Sofa:
                bool west = p.X <= map.RoomCorner().Left, east = p.X + p.Width >= map.Width - 1;
                mason.RoomSofa(look, d > w ? west ? 1 : east ? -1 : 0 : 0); break;
            case PropType.Bench: mason.RoomBench(look); break;
            case PropType.Bookshelf: mason.RoomBookshelf(look, seed); break;
            case PropType.StoreShelf: mason.RoomGoods(look, seed, p.Y <= map.RoomCorner().Back); break;
            case PropType.Counter: mason.RoomCounter(look, map.Interior, seed); break;
            case PropType.KitchenCounter: mason.RoomKitchen(look, stove: false); break;
            case PropType.Stove: mason.RoomKitchen(look, stove: true); break;
            case PropType.Fridge: mason.RoomFridge(look); break;
            case PropType.Plant: mason.RoomPlant(look, (p.X + p.Y) % 3, seed); break;
            case PropType.Rug: mason.RoomRug(look, map.Interior == InteriorStyle.PokemonCenter); break;
            case PropType.Window: mason.RoomWindow(look, home || map.Interior == InteriorStyle.PokeMart); break;
            case PropType.Painting when p.Model.Length == 0: mason.RoomPainting(look, seed); break;
            case PropType.Clock: mason.RoomClock(look); break;
            case PropType.LabDesk: mason.RoomLabDesk(look, seed); break;
            case PropType.LabMachine: mason.RoomMachine(look, p.X <= map.RoomCorner().Left ? 1 : p.X + p.Width >= map.Width - 1 ? -1 : 0); break;
            case PropType.Bed: mason.RoomBed(look); break;
            case PropType.Wardrobe: mason.RoomWardrobe(look); break;
            case PropType.Television: mason.RoomTelevision(look); break;
            case PropType.TrashCan: mason.RoomBin(look); break;
            case PropType.Crates: mason.RoomCrates(seed); break;
            default: if (!BuildFitting(mason, p, map, look, seed)) return false; break;
        }
        var at = new Vector3(p.X + w / 2f, Relief.At(map, p.X + w / 2f, p.Y + d / 2f), p.Y + d / 2f);
        // (what lies on the floor throws no shadow of its own on it)
        (p.Type == PropType.Rug ? kit.Flat : kit.Solid).Append(mason.Mesh, Matrix4x4.CreateScale(1f, kit.VS, 1f) * Matrix4x4.CreateTranslation(at));
        return true;
    }

    private sealed partial class Mason
    {
        // ---------------------------------------------------------------- shapes

        /// <summary>A box with every edge and corner rounded by <paramref name="r"/>, shaded as one swelling thing.</summary>
        private void Pillow(float x0, float x1, float y0, float y1, float z0, float z1, float r, Art art, Color tint)
        {
            var half = new Vector3(x1 - x0, y1 - y0, z1 - z0) / 2f;
            var mid = new Vector3(x0 + x1, y0 + y1, z0 + z1) / 2f;
            r = MathF.Min(r, MathF.Min(half.X, MathF.Min(half.Y, half.Z)) * 0.999f);
            var core = half - new Vector3(r);
            (Vector3 P, Vector3 N) On(Vector3 q)
            {
                var c = Vector3.Clamp(q, -core, core);
                var n = q - c;
                n = n.LengthSquared() < 1e-10f ? Vector3.UnitY : Vector3.Normalize(n);
                return (mid + c + n * r, n);
            }
            for (int axis = 0; axis < 3; axis++)
                foreach (float s in new[] { 1f, -1f })
                {
                    // The face's two other axes, right-handed with its own way out
                    Vector3 u = axis == 0 ? new(0, 0, -s) : axis == 1 ? new(1, 0, 0) : new(s, 0, 0), v = axis == 1 ? new(0, 0, -s) : Vector3.UnitY;
                    var o = axis == 0 ? new Vector3(s, 0, 0) : axis == 1 ? new Vector3(0, s, 0) : new Vector3(0, 0, s);
                    float hu = MathF.Abs(Vector3.Dot(u, half)), hv = MathF.Abs(Vector3.Dot(v, half)), ho = MathF.Abs(Vector3.Dot(o, half));
                    float[] us = { -hu, -hu + r * 0.45f, -hu + r, hu - r, hu - r * 0.45f, hu }, vs = { -hv, -hv + r * 0.45f, -hv + r, hv - r, hv - r * 0.45f, hv };
                    for (int i = 0; i < 5; i++)
                        for (int k = 0; k < 5; k++)
                        {
                            if (us[i + 1] - us[i] < 1e-5f || vs[k + 1] - vs[k] < 1e-5f) continue;
                            var (a, na) = On(o * ho + u * us[i] + v * vs[k]);
                            var (b, nb) = On(o * ho + u * us[i + 1] + v * vs[k]);
                            var (c, nc) = On(o * ho + u * us[i + 1] + v * vs[k + 1]);
                            var (e, ne) = On(o * ho + u * us[i] + v * vs[k + 1]);
                            Vector2 T(int iu, int iv) => new(art.X + art.Width * (us[iu] + hu) / (2 * hu), art.Y + art.Height * (1f - (vs[iv] + hv) / (2 * hv)));
                            Mesh.Tri(a, b, c, T(i, k), T(i + 1, k), T(i + 1, k + 1), na, nb, nc, tint, tint, tint);
                            Mesh.Tri(a, c, e, T(i, k), T(i + 1, k + 1), T(i, k + 1), na, nc, ne, tint, tint, tint);
                        }
                }
        }

        /// <summary>A board: a box of wood whose grain runs along its longest side, its edges just broken.</summary>
        private void Board(float x0, float x1, float y0, float y1, float z0, float z1, Art wood, Color tint, float r = 0.008f) => Pillow(x0, x1, y0, y1, z0, z1, r, wood, tint);

        /// <summary>A turned leg: a square head, a bead, a swelling shaft and a foot.</summary>
        private void Leg(float x, float z, float top, float r, Art wood)
        {
            Board(x - r, x + r, top - 0.14f, top, z - r, z + r, wood, White);
            Round(x, z, new[] { (r * 0.62f, 0f), (r * 0.8f, 0.03f), (r * 0.55f, 0.07f), (r * 0.72f, 0.12f), (r * 0.98f, top * 0.5f), (r * 0.7f, top - 0.2f), (r * 1.02f, top - 0.175f), (r * 0.75f, top - 0.14f) }, 12, wood, White, 4);
        }

        /// <summary>Cloth hanging in folds from a height: a sheet whose foot swings in and out, seen from the front.</summary>
        private void Drape(float x0, float x1, float y0, float y1, float z, int folds, float depth, Art art, Color tint, float gather = 0f)
        {
            int n = folds * 6;
            (Vector3 P, Vector3 N) At(int i, float t)
            {
                float q = (float)i / n, a = q * folds * MathF.Tau, y = y0 + (y1 - y0) * t;
                float pull = gather * MathF.Sin(t * MathF.PI) * 0.5f;                       // tied back at the middle of its height
                float x = x0 + (x1 - x0) * q * (1f - pull);
                float z1 = z + MathF.Cos(a) * depth * (0.55f + 0.45f * (1f - t));
                float slope = -MathF.Sin(a) * depth * folds * MathF.Tau / MathF.Max(0.01f, MathF.Abs(x1 - x0)) * MathF.Sign(x1 - x0);
                return (new Vector3(x, y, z1), Vector3.Normalize(new Vector3(-slope * 0.7f, 0.08f, 1f)));
            }
            for (int i = 0; i < n; i++)
                for (int k = 0; k < 5; k++)
                {
                    float t0 = k / 5f, t1 = (k + 1) / 5f;
                    var (a, na) = At(i, t0); var (b, nb) = At(i + 1, t0); var (c, nc) = At(i + 1, t1); var (e, ne) = At(i, t1);
                    Vector2 T(int iu, float t) => new(art.X + art.Width * (float)iu / n, art.Y + art.Height * (1f - t));
                    if (x1 > x0)
                    {
                        Mesh.Tri(a, b, c, T(i, t0), T(i + 1, t0), T(i + 1, t1), na, nb, nc, tint, tint, tint);
                        Mesh.Tri(a, c, e, T(i, t0), T(i + 1, t1), T(i, t1), na, nc, ne, tint, tint, tint);
                    }
                    else
                    {
                        Mesh.Tri(b, a, e, T(i + 1, t0), T(i, t0), T(i, t1), nb, na, ne, tint, tint, tint);
                        Mesh.Tri(b, e, c, T(i + 1, t0), T(i, t1), T(i + 1, t1), nb, ne, nc, tint, tint, tint);
                    }
                }
        }

        /// <summary>A leaf that rises, bends over and ends in a point, its midrib a fold.</summary>
        private void Blade(Vector3 foot, float way, float reach, float rise, float wide, Art art, Color tint)
        {
            var dir = new Vector3(MathF.Sin(way), 0, MathF.Cos(way));
            var side = new Vector3(dir.Z, 0, -dir.X);
            const int n = 6;
            Vector3 P(float t) => foot + dir * reach * (0.25f * t + 0.75f * t * t) + Vector3.UnitY * rise * (1.55f * t - 0.85f * t * t * t);
            float Wd(float t) => wide * MathF.Pow(MathF.Sin(MathF.PI * MathF.Min(1f, 0.12f + 0.88f * t)), 0.8f);
            for (int i = 0; i < n; i++)
            {
                float t0 = (float)i / n, t1 = (float)(i + 1) / n;
                Vector3 a = P(t0), b = P(t1), along = Vector3.Normalize(b - a), up = Vector3.Normalize(Vector3.Cross(along, side));
                if (up.Y < 0) up = -up;
                foreach (float s in new[] { -1f, 1f })
                {
                    Vector3 a1 = a + side * s * Wd(t0) + up * Wd(t0) * 0.3f, b1 = b + side * s * Wd(t1) + up * Wd(t1) * 0.3f;
                    var nn = Vector3.Normalize(up - side * s * 0.35f + Vector3.UnitY * 0.4f);
                    float u0 = art.X + art.Width / 2f, u1 = s < 0 ? art.X : art.X + art.Width;
                    float v0 = art.Y + art.Height * (1 - t0), v1 = art.Y + art.Height * (1 - t1);
                    Mesh.Tri(a, a1, b1, new(u0, v0), new(u1, v0), new(u1, v1), nn, nn, nn, tint, tint, tint);
                    Mesh.Tri(a, b1, b, new(u0, v0), new(u1, v1), new(u0, v1), nn, nn, nn, tint, tint, tint);
                    Mesh.Tri(a, b1, a1, new(u0, v0), new(u1, v1), new(u1, v0), nn, nn, nn, tint, tint, tint);
                    Mesh.Tri(a, b, b1, new(u0, v0), new(u0, v1), new(u1, v1), nn, nn, nn, tint, tint, tint);
                }
            }
        }

        /// <summary>A small ball: a knob, a fruit, a berry.</summary>
        private void Ball(float x, float y, float z, float r, Color tint)
        {
            var rings = new (float, float)[7];
            for (int i = 0; i < 7; i++) { float a = -MathF.PI / 2 + MathF.PI * i / 6f; rings[i] = (MathF.Max(0f, MathF.Cos(a) * r), y + MathF.Sin(a) * r); }
            Round(x, z, rings, 10, Plain(), tint, 3);
        }

        // ---------------------------------------------------------------- the pieces

        public void RoomTable(RoomLook k, int seed, bool laid)
        {
            // A carpet under a home's table
            if (laid) { var under = new Mason(kit, w + 0.9f, d + 0.7f, 1); under.RoomRug(k, false); Mesh.Append(under.Mesh, Matrix4x4.Identity); }
            float hw = w / 2f - 0.07f, hd = d / 2f - (d > 1.5f ? 0.1f : 0.12f);
            var wood = Grain(k.Wood); var dark = Grain(k.WoodDark);
            Pillow(-hw, hw, 0.735f, 0.785f, -hd, hd, 0.022f, TopGrain(k.Wood), White);
            foreach (float s in new[] { -1f, 1f })
            {
                Board(-hw + 0.1f, hw - 0.1f, 0.62f, 0.735f, s * (hd - 0.09f) - 0.014f, s * (hd - 0.09f) + 0.014f, wood, White);
                Board(s * (hw - 0.09f) - 0.014f, s * (hw - 0.09f) + 0.014f, 0.62f, 0.735f, -hd + 0.1f, hd - 0.1f, wood, White);
                foreach (float t in new[] { -1f, 1f }) Leg(s * (hw - 0.1f), t * (hd - 0.1f), 0.735f, 0.042f, dark);
            }
            if (!laid) return;
            // A runner down the middle that hangs over both ends, a vase, and what the house was having
            var cloth = Runner(k);
            float rz = MathF.Min(0.21f, hd * 0.5f);
            Q(new(-hw - 0.004f, 0.789f, rz), new(hw + 0.004f, 0.789f, rz), new(hw + 0.004f, 0.789f, -rz), new(-hw - 0.004f, 0.789f, -rz), cloth, White, Vector3.UnitY);
            foreach (float s in new[] { -1f, 1f })
                Q(new(s * (hw + 0.006f), 0.56f, -s * rz), new(s * (hw + 0.006f), 0.56f, s * rz), new(s * (hw + 0.006f), 0.789f, s * rz), new(s * (hw + 0.006f), 0.789f, -s * rz), RunnerEnd(k), White, new Vector3(s, 0.1f, 0));
            Vase(0f, 0f, 0.79f, k, seed);
            var rolls = new Rolls(seed);
            if (hw > 0.8f)
            {
                float x = rolls.Next() < 0.5f ? -hw * 0.55f : hw * 0.55f;
                // A bowl of fruit at one end, two cups at the other
                Round(x, 0.02f, new[] { (0.05f, 0.79f), (0.06f, 0.8f), (0.13f, 0.84f), (0.155f, 0.88f), (0.145f, 0.88f), (0.11f, 0.845f), (0f, 0.835f) }, 18, Glazed(k.Accent), White, 6);
                for (int i = 0; i < 5; i++) { float a = i * 1.257f; Ball(x + MathF.Sin(a) * 0.07f, 0.885f, 0.02f + MathF.Cos(a) * 0.07f, 0.042f, i % 3 == 0 ? Hue(226, 74, 58) : i % 3 == 1 ? Hue(240, 186, 62) : Hue(128, 178, 66)); }
                Ball(x, 0.925f, 0.02f, 0.042f, Hue(214, 60, 52));
                foreach (float s in new[] { -1f, 1f }) Cup(-x + s * 0.1f, s * 0.15f, 0.79f, k);
            }
        }

        private void Cup(float x, float z, float y, RoomLook k)
        {
            Round(x, z, new[] { (0.03f, y), (0.065f, y + 0.006f), (0.075f, y + 0.014f), (0f, y + 0.012f) }, 14, Glazed(k.FabricPale), White, 5);
            Round(x, z, new[] { (0.02f, y + 0.014f), (0.032f, y + 0.03f), (0.04f, y + 0.075f), (0.036f, y + 0.075f), (0.03f, y + 0.06f), (0f, y + 0.058f) }, 14, Glazed(k.Accent), White, 5);
        }

        private void Vase(float x, float z, float y, RoomLook k, int seed)
        {
            Round(x, z, new[] { (0.045f, y), (0.075f, y + 0.03f), (0.09f, y + 0.08f), (0.07f, y + 0.14f), (0.036f, y + 0.18f), (0.046f, y + 0.205f), (0.038f, y + 0.205f), (0.03f, y + 0.185f) }, 18, Glazed(k.Accent), White, 6);
            var rolls = new Rolls(seed + 3);
            var stem = Plain();
            for (int i = 0; i < 9; i++)
            {
                float a = i * 2.39996f, q = i == 0 ? 0.02f : rolls.In(0.05f, 0.13f), top = y + rolls.In(0.31f, 0.42f);
                var tip = new Vector3(x + MathF.Sin(a) * q, top, z + MathF.Cos(a) * q);
                Blade(new(x, y + 0.19f, z), a, q * 1.4f, 0.13f, 0.02f, LeafArt(), White);
                Bar(new[] { new Vector3(x, y + 0.18f, z), new Vector3((x + tip.X) / 2, (y + 0.2f + top) / 2 + 0.02f, (z + tip.Z) / 2), tip }, 0.004f, GreenArt());
                var n = Vector3.Normalize(new Vector3(MathF.Sin(a) * 0.6f, 0.55f, MathF.Cos(a) * 0.6f + 0.5f));
                var side = Vector3.Normalize(Vector3.Cross(Vector3.UnitY, n));
                Card(tip, side * 0.055f, Vector3.Cross(n, side) * 0.055f, BlossomArt(i % 4), White, Vector3.Normalize(n + Vector3.UnitY));
            }
            _ = stem;
        }

        public void RoomChair(RoomLook k)
        {
            var wood = Grain(k.Wood); var dark = Grain(k.WoodDark);
            Pillow(-0.23f, 0.23f, 0.42f, 0.46f, -0.22f, 0.22f, 0.018f, TopGrain(k.Wood), White);
            Pillow(-0.2f, 0.2f, 0.455f, 0.5f, -0.19f, 0.19f, 0.022f, Weave(k.Fabric), White);
            foreach (float x in new[] { -0.19f, 0.19f }) { Leg(x, 0.18f, 0.42f, 0.024f, dark); Bar(new Vector3[] { new(x, 0, -0.2f), new(x, 0.45f, -0.19f), new(x, 0.95f, -0.25f) }, 0.02f, dark); }
            Pillow(-0.21f, 0.21f, 0.84f, 0.96f, -0.262f, -0.232f, 0.012f, wood, White);
            Pillow(-0.19f, 0.19f, 0.64f, 0.7f, -0.235f, -0.21f, 0.01f, wood, White);
        }

        /// <summary>A floor cushion: plump, piped round its seam, a button drawn down in its middle.</summary>
        public void RoomCushion(RoomLook k, int seed)
        {
            var cloth = Weave(seed % 3 == 0 ? k.Accent : k.Fabric);
            Pillow(-0.31f, 0.31f, 0.0f, 0.15f, -0.31f, 0.31f, 0.075f, cloth, White);
            var cord = Plain();
            foreach (float s in new[] { -1f, 1f })
            {
                Bar(new Vector3[] { new(-0.27f, 0.075f, s * 0.308f), new(0.27f, 0.075f, s * 0.308f) }, 0.011f, PipingArt(k));
                Bar(new Vector3[] { new(s * 0.308f, 0.075f, -0.27f), new(s * 0.308f, 0.075f, 0.27f) }, 0.011f, PipingArt(k));
            }
            Ball(0, 0.146f, 0, 0.022f, k.FabricPale);
            _ = cord;
        }

        /// <summary>A sofa: a frame on short feet, two seat cushions, two at the back, rolled arms and a throw pillow. Turned to the east (1) or the west (-1) along a side wall.</summary>
        public void RoomSofa(RoomLook k, int turned)
        {
            float wide = turned == 0 ? w : d, deep = turned == 0 ? d : w;
            var inner = new Mason(kit, wide, deep, 1f);
            inner.SofaFacing(k);
            float a = turned == 0 ? 0f : turned > 0 ? MathF.PI / 2 : -MathF.PI / 2;
            Mesh.Append(inner.Mesh, Matrix4x4.CreateRotationY(a));
        }

        private void SofaFacing(RoomLook k)
        {
            float hw = w / 2f - 0.05f, back = -d / 2f + 0.06f, front = MathF.Min(d / 2f - 0.06f, back + 0.88f);
            var cloth = Weave(k.Fabric); var dark = Grain(k.WoodDark);
            foreach (float x in new[] { -hw + 0.1f, hw - 0.1f }) foreach (float z in new[] { back + 0.1f, front - 0.1f })
                    Round(x, z, new[] { (0.02f, 0f), (0.034f, 0.1f) }, 10, dark, White, 4);
            Pillow(-hw + 0.02f, hw - 0.02f, 0.09f, 0.3f, back, front - 0.02f, 0.03f, cloth, Hue(214, 214, 220));
            Pillow(-hw + 0.02f, hw - 0.02f, 0.2f, 0.84f, back, back + 0.2f, 0.085f, cloth, White);
            float seat = (2 * hw - 0.36f) / 2f;
            for (int i = 0; i < 2; i++)
            {
                float x0 = -hw + 0.18f + i * seat;
                Pillow(x0 + 0.004f, x0 + seat - 0.004f, 0.28f, 0.45f, back + 0.17f, front + 0.01f, 0.06f, cloth, White);
                Pillow(x0 + 0.01f, x0 + seat - 0.01f, 0.42f, 0.8f, back + 0.14f, back + 0.32f, 0.08f, cloth, Hue(248, 248, 250));
            }
            foreach (float s in new[] { -1f, 1f })
            {
                float a = s < 0 ? -hw : hw - 0.18f;
                Pillow(a, a + 0.18f, 0.1f, 0.58f, back + 0.02f, front, 0.085f, cloth, White);
            }
            var throwArt = Folk(k);
            var pillow = new Mason(kit, 1, 1, 1);
            pillow.Pillow(-0.19f, 0.19f, -0.19f, 0.19f, -0.065f, 0.065f, 0.062f, throwArt, White);
            Mesh.Append(pillow.Mesh, Matrix4x4.CreateRotationZ(0.16f) * Matrix4x4.CreateRotationX(-0.22f) * Matrix4x4.CreateTranslation(-hw + 0.4f, 0.63f, back + 0.4f));
        }

        public void RoomBench(RoomLook k)
        {
            float hw = w / 2f - 0.06f;
            var wood = Grain(k.Wood); var dark = Grain(k.WoodDark);
            for (int i = 0; i < 3; i++) Pillow(-hw, hw, 0.42f, 0.46f, -0.2f + i * 0.14f, -0.07f + i * 0.14f, 0.012f, wood, White);
            Pillow(-hw + 0.06f, hw - 0.06f, 0.455f, 0.51f, -0.19f, 0.2f, 0.026f, Folk(k), White);
            foreach (float x in new[] { -hw + 0.12f, hw - 0.12f })
            {
                Bar(new Vector3[] { new(x, 0, 0.17f), new(x, 0.42f, 0.13f) }, 0.028f, dark);
                Bar(new Vector3[] { new(x, 0, -0.24f), new(x, 0.45f, -0.2f), new(x, 0.94f, -0.29f) }, 0.028f, dark);
                Bar(new Vector3[] { new(x, 0.16f, -0.2f), new(x, 0.16f, 0.16f) }, 0.018f, dark);
            }
            foreach (float y in new[] { 0.62f, 0.8f }) Pillow(-hw, hw, y, y + 0.12f, -0.29f - (y - 0.6f) * 0.12f, -0.26f - (y - 0.6f) * 0.12f, 0.012f, wood, White);
        }

        /// <summary>A bookcase with books in it: each a box of its own with a rounded back and bands, some leaning, some lying, a thing or two between them.</summary>
        public void RoomBookshelf(RoomLook k, int seed)
        {
            float hw = w / 2f - 0.02f, back = -d / 2f + 0.01f, front = back + 0.4f;
            const float high = 1.78f;
            var wood = Grain(k.WoodDark); var inside = Grain(PixelCanvas.Shadow(k.WoodDark, 0.45f));
            Board(-hw, -hw + 0.035f, 0, high, back, front, wood, White);
            Board(hw - 0.035f, hw, 0, high, back, front, wood, White);
            Q(new(-hw, 0, back + 0.02f), new(hw, 0, back + 0.02f), new(hw, high, back + 0.02f), new(-hw, high, back + 0.02f), inside, White, Vector3.UnitZ);
            Pillow(-hw - 0.025f, hw + 0.025f, high, high + 0.05f, back, front + 0.03f, 0.014f, wood, White);
            Board(-hw + 0.03f, hw - 0.03f, 0, 0.09f, back, front - 0.02f, wood, White);
            Color[] cloths = { Hue(158, 52, 50), Hue(48, 84, 138), Hue(58, 112, 78), Hue(196, 148, 62), Hue(104, 66, 120), Hue(220, 208, 182), Hue(74, 62, 58), Hue(178, 102, 58) };
            var rolls = new Rolls(seed);
            var spine = SpineArt(); var pages = PagesArt();
            const int shelves = 5;
            for (int s = 0; s < shelves; s++)
            {
                float y = 0.09f + s * (high - 0.09f) / shelves, room = (high - 0.09f) / shelves - 0.03f;
                Board(-hw + 0.03f, hw - 0.03f, y, y + 0.025f, back + 0.02f, front - 0.015f, wood, White, 0.005f);
                y += 0.025f;
                float x = -hw + 0.045f, end = hw - 0.045f;
                int family = (int)(rolls.Next() * cloths.Length);
                while (x < end - 0.03f)
                {
                    float r = rolls.Next();
                    if (r < 0.07f && end - x > 0.24f)
                    {
                        // Two lying flat, or a small pot, in a gap
                        if (rolls.Next() < 0.6f)
                        {
                            for (int i = 0; i < 2; i++) Pillow(x + 0.01f * i, x + 0.2f, y + i * 0.036f, y + 0.034f + i * 0.036f, front - 0.2f, front - 0.05f, 0.004f, pages, cloths[(family + i * 3 + s) % cloths.Length]);
                        }
                        else Round(x + 0.1f, front - 0.14f, new[] { (0.04f, y), (0.07f, y + 0.05f), (0.05f, y + 0.12f), (0.055f, y + 0.135f), (0f, y + 0.13f) }, 12, Glazed(k.Accent), White, 4);
                        x += 0.23f;
                        continue;
                    }
                    float thick = MathF.Min(rolls.In(0.024f, 0.05f), end - x), tall = room * rolls.In(0.68f, 0.93f), deep = rolls.In(0.17f, 0.23f), z = front - 0.03f - rolls.In(0f, 0.02f);
                    var tone = cloths[r < 0.6f ? family : (int)(rolls.Next() * cloths.Length)];
                    // The back (rounded a little by its shading), the top's pages and the two boards
                    var t = PixelCanvas.Mix(tone, White, rolls.In(0f, 0.1f));
                    Q(new(x, y, z), new(x + thick, y, z), new(x + thick, y + tall, z), new(x, y + tall, z), spine, t, new Vector3(0, 0.05f, 1));
                    Q(new(x, y + tall, z), new(x + thick, y + tall, z), new(x + thick, y + tall, z - deep), new(x, y + tall, z - deep), pages, White, Vector3.UnitY);
                    Q(new(x + thick, y, z), new(x + thick, y, z - deep), new(x + thick, y + tall, z - deep), new(x + thick, y + tall, z), Plain(), t, Vector3.UnitX);
                    Q(new(x, y, z - deep), new(x, y, z), new(x, y + tall, z), new(x, y + tall, z - deep), Plain(), t, -Vector3.UnitX);
                    x += thick + (rolls.Next() < 0.08f ? 0.03f : 0.0015f);
                }
            }
        }

        /// <summary>A shop's shelves, a run of any length: goods in rows, bottles, boxes, balls and tins.</summary>
        public void RoomGoods(RoomLook k, int seed, bool wall)
        {
            float hw = w / 2f - 0.02f, back = wall ? -d / 2f + 0.01f : -0.24f, front = back + 0.46f, high = wall ? 1.7f : 1.25f;
            var frame = Enamel(k.Accent); var board = Enamel(k.Worktop);
            foreach (float s in new[] { -1f, 1f }) Pillow(s < 0 ? -hw : hw - 0.04f, s < 0 ? -hw + 0.04f : hw, 0, high, back, front, 0.012f, frame, White);
            Q(new(-hw, 0, back + 0.015f), new(hw, 0, back + 0.015f), new(hw, high, back + 0.015f), new(-hw, high, back + 0.015f), Enamel(k.FabricPale), White, Vector3.UnitZ);
            if (!wall) Q(new(hw, 0, back), new(-hw, 0, back), new(-hw, high, back), new(hw, high, back), Enamel(k.AccentDeep), White, -Vector3.UnitZ);
            Pillow(-hw - 0.01f, hw + 0.01f, high - 0.01f, high + 0.12f, back, front + 0.02f, 0.02f, frame, White);
            Pillow(-hw, hw, 0, 0.12f, back, front, 0.012f, frame, White);
            int shelves = wall ? 4 : 3;
            var rolls = new Rolls(seed);
            Color[] goods = { Hue(226, 84, 74), Hue(74, 134, 214), Hue(244, 196, 74), Hue(92, 172, 110), Hue(162, 104, 196), Hue(240, 142, 72) };
            for (int s = 0; s < shelves; s++)
            {
                float y = 0.12f + s * (high - 0.13f) / shelves;
                Pillow(-hw + 0.03f, hw - 0.03f, y - 0.005f, y + 0.02f, back + 0.01f, front - 0.01f, 0.006f, board, White);
                y += 0.02f;
                int kind = (s + seed) % 4, n = Math.Max(2, (int)((2 * hw - 0.12f) / 0.145f));
                for (int i = 0; i < n; i++)
                {
                    float x = -hw + 0.08f + (i + 0.5f) * (2 * hw - 0.16f) / n, z = front - 0.12f;
                    var tone = goods[(i / 3 + s * 2 + seed) % goods.Length];
                    if (kind == 0) { Round(x, z, new[] { (0.045f, y), (0.05f, y + 0.02f), (0.05f, y + 0.12f), (0.018f, y + 0.165f), (0.018f, y + 0.19f), (0.024f, y + 0.19f), (0.024f, y + 0.215f), (0f, y + 0.217f) }, 12, BottleArt(), tone, 4); }
                    else if (kind == 1) { Pillow(x - 0.055f, x + 0.055f, y, y + rolls.In(0.14f, 0.21f), z - 0.05f, z + 0.05f, 0.006f, PacketArt(), tone); }
                    else if (kind == 2) { ShopBall(x, y + 0.055f, z, 0.055f, tone); }
                    else { Round(x, z, new[] { (0.05f, y), (0.052f, y + 0.008f), (0.05f, y + 0.012f), (0.05f, y + 0.118f), (0.052f, y + 0.124f), (0.046f, y + 0.13f), (0f, y + 0.128f) }, 14, TinArt(), tone, 7); }
                }
            }
        }

        private void ShopBall(float x, float y, float z, float r, Color tone)
        {
            var top = new (float, float)[5]; var low = new (float, float)[5];
            for (int i = 0; i < 5; i++)
            {
                float a = MathF.PI / 2 * i / 4f;
                top[i] = (MathF.Max(0f, MathF.Cos(a) * r), y + 0.003f + MathF.Sin(a) * r);
                low[4 - i] = (MathF.Max(0f, MathF.Cos(a) * r), y - 0.003f - MathF.Sin(a) * r);
            }
            Round(x, z, low, 14, Plain(), Hue(244, 244, 248), 4);
            Round(x, z, new[] { (r * 1.012f, y - 0.004f), (r * 1.012f, y + 0.004f) }, 14, Plain(), Hue(44, 42, 52), 4);
            Round(x, z, top, 14, Plain(), tone, 4);
            Ball(x, y, z + r * 0.97f, r * 0.2f, Hue(250, 250, 252));
        }

        /// <summary>A counter: panels between pilasters on a dark foot, a worktop with a rounded lip, and what stands on one.</summary>
        public void RoomCounter(RoomLook k, InteriorStyle style, int seed)
        {
            bool along = d > w;
            var inner = along ? new Mason(kit, d, w, 1f) : this;
            inner.CounterFacing(k, style, seed, along);
            if (along) Mesh.Append(inner.Mesh, Matrix4x4.CreateRotationY(MathF.PI / 2));
        }

        private void CounterFacing(RoomLook k, InteriorStyle style, int seed, bool along)
        {
            float hw = w / 2f - 0.03f, hd = MathF.Min(d / 2f - 0.1f, 0.4f);
            bool wooden = style is InteriorStyle.House;
            var body = wooden ? Grain(k.Wood) : Enamel(k.Accent); var deep = wooden ? Grain(k.WoodDark) : Enamel(k.AccentDeep);
            Pillow(-hw + 0.03f, hw - 0.03f, 0, 0.09f, -hd + 0.05f, hd - 0.05f, 0.008f, deep, White);
            Pillow(-hw, hw, 0.08f, 0.92f, -hd, hd, 0.02f, body, White);
            int panels = Math.Max(1, (int)MathF.Round(2 * hw));
            float pw = 2 * hw / panels;
            foreach (float s in new[] { 1f, -1f })
                for (int i = 0; i < panels; i++)
                {
                    float x0 = -hw + i * pw + 0.07f, x1 = -hw + (i + 1) * pw - 0.07f;
                    // A frame round a sunken field
                    float z = s * hd, z1 = z + s * 0.018f;
                    void Slat(float a, float b, float y0, float y1) => Pillow(a, b, y0, y1, MathF.Min(z, z1), MathF.Max(z, z1), 0.007f, body, Hue(250, 250, 250));
                    Slat(x0, x1, 0.76f, 0.83f); Slat(x0, x1, 0.16f, 0.23f); Slat(x0, x0 + 0.06f, 0.2f, 0.8f); Slat(x1 - 0.06f, x1, 0.2f, 0.8f);
                    if (style == InteriorStyle.PokemonCenter && s > 0 && !along && (i == panels / 2 || panels > 4 && i % 3 == 1))
                        Q(new((x0 + x1) / 2 - 0.2f, 0.295f, z + 0.021f), new((x0 + x1) / 2 + 0.2f, 0.295f, z + 0.021f), new((x0 + x1) / 2 + 0.2f, 0.695f, z + 0.021f), new((x0 + x1) / 2 - 0.2f, 0.695f, z + 0.021f), EmblemBall(), White, Vector3.UnitZ);
                }
            Pillow(-hw - 0.04f, hw + 0.04f, 0.915f, 0.975f, -hd - 0.05f, hd + 0.05f, 0.026f, Slab(k.Worktop), White);
            if (!wooden) Pillow(-hw - 0.005f, hw + 0.005f, 0.865f, 0.89f, -hd - 0.008f, hd + 0.008f, 0.006f, Enamel(k.Metal), White);
            const float top = 0.975f;
            if (style == InteriorStyle.House)
            {
                // A board with bread, a jar of spoons
                Pillow(-0.24f, 0.2f, top, top + 0.02f, -0.14f, 0.14f, 0.008f, TopGrain(k.WoodDark), White);
                Pillow(-0.17f, 0.12f, top + 0.018f, top + 0.12f, -0.07f, 0.07f, 0.06f, CrustArt(), White);
                Round(0.42f, 0f, new[] { (0.05f, top), (0.06f, top + 0.06f), (0.052f, top + 0.14f), (0.045f, top + 0.14f), (0f, top + 0.12f) }, 14, Glazed(k.FabricPale), White, 5);
                for (int i = 0; i < 4; i++) { float a = i * 1.7f; Bar(new Vector3[] { new(0.42f, top + 0.08f, 0), new(0.42f + MathF.Sin(a) * 0.05f, top + 0.27f, MathF.Cos(a) * 0.05f) }, 0.007f, Grain(k.Wood)); Ball(0.42f + MathF.Sin(a) * 0.052f, top + 0.28f, MathF.Cos(a) * 0.052f, 0.019f, k.Wood); }
            }
            else if (w >= 2f || !along)
            {
                // A till, a bell, a stand of leaflets
                float x = seed % 2 == 0 ? -hw * 0.55f : hw * 0.55f;
                Pillow(x - 0.15f, x + 0.15f, top, top + 0.07f, -0.14f, 0.14f, 0.02f, Enamel(k.Metal), White);
                var screen = new Mason(kit, 1, 1, 1);
                screen.Pillow(-0.15f, 0.15f, -0.1f, 0.1f, -0.014f, 0.014f, 0.01f, Enamel(Hue(56, 60, 72)), White);
                screen.Q(new(0.135f, -0.085f, -0.0145f), new(-0.135f, -0.085f, -0.0145f), new(-0.135f, 0.085f, -0.0145f), new(0.135f, 0.085f, -0.0145f), ScreenArt(0), White, -Vector3.UnitZ);
                Mesh.Append(screen.Mesh, Matrix4x4.CreateRotationX(0.25f) * Matrix4x4.CreateTranslation(x, top + 0.18f, 0.02f));
                Round(-x * 0.4f, 0.18f, new[] { (0.05f, top), (0.05f, top + 0.01f), (0.045f, top + 0.02f), (0.034f, top + 0.045f), (0f, top + 0.056f) }, 14, Enamel(k.Metal), White, 5);
                Ball(-x * 0.4f, top + 0.062f, 0.18f, 0.01f, k.WoodDark);
            }
        }

        public void RoomKitchen(RoomLook k, bool stove)
        {
            float back = -d / 2f + 0.01f, front = back + 0.62f, hw = w / 2f;
            var body = stove ? Enamel(Hue(244, 242, 238)) : Enamel(PixelCanvas.Mix(k.Accent, White, 0.12f));
            Pillow(-hw + 0.02f, hw - 0.02f, 0, 0.09f, back, front - 0.06f, 0.006f, Enamel(Hue(70, 66, 70)), White);
            Pillow(-hw + 0.003f, hw - 0.003f, 0.08f, 0.88f, back, front, 0.012f, body, White);
            if (stove)
            {
                // The oven's door, its window and rail, five knobs, four rings under a hood
                Pillow(-hw + 0.06f, hw - 0.06f, 0.2f, 0.66f, front, front + 0.025f, 0.01f, body, White);
                Q(new(-hw + 0.14f, 0.27f, front + 0.026f), new(hw - 0.14f, 0.27f, front + 0.026f), new(hw - 0.14f, 0.54f, front + 0.026f), new(-hw + 0.14f, 0.54f, front + 0.026f), ScreenArt(3), White, Vector3.UnitZ);
                Bar(new Vector3[] { new(-hw + 0.12f, 0.61f, front + 0.055f), new(hw - 0.12f, 0.61f, front + 0.055f) }, 0.012f, Enamel(k.Metal));
                for (int i = 0; i < 5; i++) Ball(-0.28f + i * 0.14f, 0.77f, front + 0.01f, 0.026f, Hue(60, 60, 68));
                Pillow(-hw + 0.003f, hw - 0.003f, 0.875f, 0.91f, back, front + 0.02f, 0.01f, Enamel(Hue(52, 54, 62)), White);
                foreach (float x in new[] { -0.2f, 0.2f }) foreach (float z in new[] { back + 0.17f, back + 0.44f })
                        Round(x, z, new[] { (0.11f, 0.91f), (0.11f, 0.922f), (0.09f, 0.926f), (0.055f, 0.92f), (0f, 0.92f) }, 18, HobArt(), White, 9);
                Round(-0.2f, back + 0.44f, new[] { (0.09f, 0.925f), (0.105f, 0.94f), (0.105f, 1.05f), (0.11f, 1.055f), (0.1f, 1.065f), (0.05f, 1.085f), (0f, 1.09f) }, 18, Glazed(k.Fabric), White, 6);
                Ball(-0.2f, 1.1f, back + 0.44f, 0.016f, Hue(40, 38, 40));
            }
            else
            {
                foreach (float s in new[] { -1f, 1f })
                {
                    float a = s < 0 ? -hw + 0.04f : 0.01f;
                    Pillow(a, a + hw - 0.05f, 0.14f, 0.84f, front, front + 0.02f, 0.01f, body, White);
                    Pillow(a + 0.07f, a + hw - 0.12f, 0.22f, 0.76f, front + 0.012f, front + 0.028f, 0.012f, body, Hue(244, 244, 246));
                    Bar(new Vector3[] { new(s * 0.035f, 0.52f, front + 0.05f), new(s * 0.035f, 0.66f, front + 0.05f) }, 0.008f, Enamel(k.Metal));
                }
                var slab = Slab(k.Worktop);
                Pillow(-hw + 0.001f, hw - 0.001f, 0.875f, 0.92f, back, front + 0.03f, 0.014f, slab, White);
                // The basin: a dark well with a steel rim, and a swan-necked tap
                Pillow(-0.26f, 0.26f, 0.915f, 0.928f, back + 0.16f, back + 0.52f, 0.006f, Enamel(k.Metal), White);
                Q(new(-0.235f, 0.9295f, back + 0.5f), new(0.235f, 0.9295f, back + 0.5f), new(0.235f, 0.9295f, back + 0.18f), new(-0.235f, 0.9295f, back + 0.18f), BasinArt(), White, Vector3.UnitY);
                Bar(new Vector3[] { new(0, 0.92f, back + 0.09f), new(0, 1.12f, back + 0.09f), new(0, 1.2f, back + 0.13f), new(0, 1.2f, back + 0.21f), new(0, 1.13f, back + 0.25f) }, 0.014f, Enamel(k.Metal));
                foreach (float s in new[] { -1f, 1f }) Ball(s * 0.08f, 0.945f, back + 0.09f, 0.02f, k.Metal);
            }
        }

        public void RoomFridge(RoomLook k)
        {
            float back = -d / 2f + 0.01f, front = back + 0.62f;
            var body = Enamel(k.Key == "carpathia" ? Hue(238, 232, 214) : k.Key == "galar" ? Hue(214, 226, 214) : Hue(240, 242, 246));
            Pillow(-0.4f, 0.4f, 0.03f, 1.78f, back, front, 0.06f, body, White);
            Pillow(-0.385f, 0.385f, 0.08f, 1.12f, front - 0.03f, front + 0.045f, 0.035f, body, White);
            Pillow(-0.385f, 0.385f, 1.15f, 1.73f, front - 0.03f, front + 0.045f, 0.035f, body, White);
            foreach (var (y0, y1) in new[] { (0.72f, 1.02f), (1.24f, 1.44f) })
                Bar(new Vector3[] { new(-0.3f, y0, front + 0.05f), new(-0.3f, y0 + 0.02f, front + 0.085f), new(-0.3f, y1 - 0.02f, front + 0.085f), new(-0.3f, y1, front + 0.05f) }, 0.012f, Enamel(k.Metal));
            // A note and a drawing under magnets
            Q(new(0.02f, 1.3f, front + 0.047f), new(0.22f, 1.28f, front + 0.047f), new(0.24f, 1.52f, front + 0.047f), new(0.04f, 1.54f, front + 0.047f), PictureArt(k, 2), White, Vector3.UnitZ);
            Ball(0.14f, 1.52f, front + 0.05f, 0.016f, k.Fabric);
        }

        /// <summary>A plant in a glazed pot on a saucer: a leafy one with arching leaves, a small tree with a clipped head, or tall straight swords.</summary>
        public void RoomPlant(RoomLook k, int kind, int seed)
        {
            var pot = kind == 1 ? ClayArt() : Glazed(kind == 0 ? k.Accent : k.FabricPale);
            Round(0, 0, new[] { (0.2f, 0f), (0.215f, 0.025f), (0f, 0.025f) }, 20, pot, White, 5);
            Round(0, 0, new[] { (0.12f, 0.02f), (0.15f, 0.1f), (0.19f, 0.26f), (0.2f, 0.33f), (0.215f, 0.345f), (0.215f, 0.375f), (0.185f, 0.375f), (0.175f, 0.34f) }, 20, pot, White, 5);
            Round(0, 0, new[] { (0.18f, 0.34f), (0f, 0.352f) }, 16, EarthArt(), White, 4);
            var rolls = new Rolls(seed);
            if (kind == 1)
            {
                Bar(new Vector3[] { new(0, 0.34f, 0), new(0.02f, 0.6f, 0.01f), new(-0.01f, 0.86f, 0) }, 0.022f, Grain(k.WoodDark));
                Shrub(new Vector3(0, 1.12f, 0), 0.32f, 0.33f, 90, seed);
                return;
            }
            var leaf = kind == 0 ? BroadLeafArt() : SwordArt();
            int n = kind == 0 ? 17 : 15;
            for (int i = 0; i < n; i++)
            {
                float a = i * 2.39996f + rolls.In(-0.2f, 0.2f), q = (i + 0.5f) / n;
                byte b = (byte)rolls.In(214, 255);
                var foot = new Vector3(MathF.Sin(a) * 0.05f, 0.34f, MathF.Cos(a) * 0.05f);
                if (kind == 0) Blade(foot, a, 0.18f + 0.3f * q, 0.85f - 0.5f * q, 0.075f + 0.03f * rolls.Next(), leaf, new Color(b, b, b, (byte)255));
                else Blade(foot * 1.5f, a, 0.04f + 0.13f * q, 0.95f - 0.35f * q, 0.042f, leaf, new Color(b, b, b, (byte)255));
            }
        }

        /// <summary>A rug: woven in the region's own pattern, a hand thick, fringed at its ends.</summary>
        public void RoomRug(RoomLook k, bool center)
        {
            float hw = w / 2f - 0.09f, hd = d / 2f - 0.09f;
            var art = RugArt(k, (int)MathF.Round(w), (int)MathF.Round(d), center);
            Q(new(-hw, 0.016f, hd), new(hw, 0.016f, hd), new(hw, 0.016f, -hd), new(-hw, 0.016f, -hd), art, White, Vector3.UnitY);
            Q(new(-hw, 0, hd), new(hw, 0, hd), new(hw, 0.016f, hd), new(-hw, 0.016f, hd), Weave(k.AccentDeep), White, Vector3.UnitZ);
            if (center) return;
            var fringe = FringeArt(k);
            foreach (float s in new[] { -1f, 1f })
                Q(new(s * hw, 0.012f, s * hd), new(s * hw, 0.012f, -s * hd), new(s * (hw + 0.07f), 0.006f, -s * hd), new(s * (hw + 0.07f), 0.006f, s * hd), fringe, White, Vector3.UnitY);
        }

        /// <summary>A window in the back wall: a casing with a sill, panes over the sky, and curtains on a rod.</summary>
        public void RoomWindow(RoomLook k, bool curtains)
        {
            float hw = w / 2f - 0.22f, z = d / 2f, y0 = 0.98f, y1 = 2.3f;
            var frame = k.Key == "galar" || k.Key == "carpathia" ? Grain(k.WoodDark) : Enamel(Hue(250, 247, 238));
            Q(new(-hw, y0, z + 0.012f), new(hw, y0, z + 0.012f), new(hw, y1, z + 0.012f), new(-hw, y1, z + 0.012f), SkyArt(), White, new Vector3(0, 0.3f, 1));
            foreach (float s in new[] { -1f, 1f }) Pillow(s * hw - 0.05f, s * hw + 0.05f, y0 - 0.05f, y1 + 0.05f, z, z + 0.07f, 0.012f, frame, White);
            Pillow(-hw - 0.08f, hw + 0.08f, y1, y1 + 0.1f, z, z + 0.085f, 0.014f, frame, White);
            Pillow(-hw - 0.1f, hw + 0.1f, y0 - 0.07f, y0, z, z + 0.17f, 0.016f, frame, White);
            Pillow(-0.022f, 0.022f, y0, y1, z + 0.008f, z + 0.045f, 0.008f, frame, White);
            Pillow(-hw, hw, y0 + 0.82f, y0 + 0.856f, z + 0.008f, z + 0.04f, 0.008f, frame, White);
            // A pot on the sill
            Round(hw * 0.55f, z + 0.09f, new[] { (0.045f, y0), (0.06f, y0 + 0.08f), (0.066f, y0 + 0.09f), (0f, y0 + 0.088f) }, 12, ClayArt(), White, 4);
            for (int i = 0; i < 8; i++) Blade(new(hw * 0.55f, y0 + 0.08f, z + 0.09f), i * 2.4f, 0.09f, 0.14f, 0.018f, LeafArt(), White);
            if (!curtains) return;
            var rod = Enamel(k.Metal);
            Bar(new Vector3[] { new(-hw - 0.24f, y1 + 0.16f, z + 0.13f), new(hw + 0.24f, y1 + 0.16f, z + 0.13f) }, 0.014f, rod);
            foreach (float s in new[] { -1f, 1f })
            {
                Ball(s * (hw + 0.26f), y1 + 0.16f, z + 0.13f, 0.03f, k.Metal);
                Drape(s * (hw + 0.2f), s * (hw * 0.5f), y0 - 0.22f, y1 + 0.15f, z + 0.12f, 5, 0.032f, CurtainCloth(k), White, 0.75f);
            }
        }

        public void RoomPainting(RoomLook k, int seed)
        {
            float z = d / 2f, hw = 0.4f; const float y0 = 1.35f, y1 = 1.95f;
            var gold = Grain(k.Key == "carpathia" ? k.WoodDark : Hue(190, 146, 74));
            Q(new(-hw, y0, z + 0.02f), new(hw, y0, z + 0.02f), new(hw, y1, z + 0.02f), new(-hw, y1, z + 0.02f), PictureArt(k, seed % 2), White, Vector3.UnitZ);
            foreach (float s in new[] { -1f, 1f }) Pillow(s * hw - 0.035f, s * hw + 0.035f, y0 - 0.035f, y1 + 0.035f, z, z + 0.05f, 0.016f, gold, White);
            Pillow(-hw, hw, y0 - 0.035f, y0 + 0.03f, z, z + 0.05f, 0.016f, gold, White);
            Pillow(-hw, hw, y1 - 0.03f, y1 + 0.035f, z, z + 0.05f, 0.016f, gold, White);
        }

        public void RoomClock(RoomLook k)
        {
            // (the keep's have had their hands taken off)
            if (k.Key == "keep") { HandlessClock(0, 1.95f, 0.26f, d / 2f); return; }
            var face = new Mason(kit, 1, 1, 1);
            face.Round(0, 0, new[] { (0.24f, 0f), (0.26f, 0.03f), (0.25f, 0.055f), (0.22f, 0.06f), (0.215f, 0.045f) }, 28, Grain(k.WoodDark), White, 7);
            face.Disc(0, 0, 0.217f, 0.046f, 28, DialArt(), White);
            Mesh.Append(face.Mesh, Matrix4x4.CreateRotationX(MathF.PI / 2) * Matrix4x4.CreateTranslation(0, 1.95f, d / 2f));
        }

        /// <summary>A laboratory's desk: drawers under a white top, a screen, papers and glass.</summary>
        public void RoomLabDesk(RoomLook k, int seed)
        {
            float hw = w / 2f - 0.03f, hd = 0.4f;
            var white = Enamel(k.Wood); var steel = Enamel(k.Metal);
            Pillow(-hw, hw, 0.08f, 0.84f, -hd, hd, 0.018f, Enamel(k.Accent), White);
            Pillow(-hw + 0.04f, hw - 0.04f, 0, 0.09f, -hd + 0.05f, hd - 0.05f, 0.006f, Enamel(k.AccentDeep), White);
            Pillow(-hw - 0.03f, hw + 0.03f, 0.83f, 0.88f, -hd - 0.04f, hd + 0.04f, 0.022f, Slab(k.Worktop), White);
            int cols = Math.Max(1, (int)MathF.Round(2 * hw / 0.62f));
            float cw = 2 * hw / cols;
            for (int i = 0; i < cols; i++)
                for (int r = 0; r < 3; r++)
                {
                    float x0 = -hw + i * cw + 0.025f, y0 = 0.12f + r * 0.235f;
                    Pillow(x0, x0 + cw - 0.05f, y0, y0 + 0.215f, hd - 0.004f, hd + 0.018f, 0.01f, white, White);
                    Bar(new Vector3[] { new(x0 + cw * 0.3f, y0 + 0.13f, hd + 0.036f), new(x0 + cw * 0.62f, y0 + 0.13f, hd + 0.036f) }, 0.008f, steel);
                }
            const float top = 0.88f;
            Monitor(-hw * 0.45f, -0.12f, top, 1, k);
            Q(new(0.05f, top + 0.004f, 0.24f), new(0.27f, top + 0.004f, 0.27f), new(0.3f, top + 0.004f, -0.02f), new(0.08f, top + 0.004f, -0.05f), PaperArt(), White, Vector3.UnitY);
            float g = hw * 0.62f;
            Round(g, 0f, new[] { (0.075f, top), (0.08f, top + 0.01f), (0.018f, top + 0.12f), (0.018f, top + 0.18f), (0.024f, top + 0.185f), (0f, top + 0.18f) }, 14, FlaskArt(), Hue(120, 206, 190), 5);
            Round(g + 0.16f, 0.1f, new[] { (0.035f, top), (0.035f, top + 0.13f), (0.04f, top + 0.135f), (0f, top + 0.13f) }, 12, FlaskArt(), Hue(240, 170, 90), 5);
            _ = seed;
        }

        private void Monitor(float x, float z, float y, int screen, RoomLook k)
        {
            Round(x, z, new[] { (0.12f, y), (0.12f, y + 0.012f), (0.02f, y + 0.02f), (0.018f, y + 0.12f) }, 16, Enamel(k.Metal), White, 5);
            Pillow(x - 0.27f, x + 0.27f, y + 0.1f, y + 0.44f, z - 0.02f, z + 0.02f, 0.014f, Enamel(Hue(58, 62, 76)), White);
            Q(new(x - 0.25f, y + 0.12f, z + 0.021f), new(x + 0.25f, y + 0.12f, z + 0.021f), new(x + 0.25f, y + 0.42f, z + 0.021f), new(x - 0.25f, y + 0.42f, z + 0.021f), ScreenArt(screen), White, Vector3.UnitZ);
            Pillow(x - 0.2f, x + 0.2f, y, y + 0.018f, z + 0.14f, z + 0.27f, 0.007f, KeysArt(), White);
        }

        /// <summary>A cabinet of instruments, turned to face the room.</summary>
        public void RoomMachine(RoomLook k, int turned)
        {
            var m = new Mason(kit, 1, 1, 1);
            var shell = Enamel(Hue(232, 236, 242)); var steel = Enamel(k.Metal);
            m.Pillow(-0.42f, 0.42f, 0.05f, 1.75f, -0.38f, 0.34f, 0.05f, shell, White);
            m.Pillow(-0.38f, 0.38f, 0, 0.07f, -0.34f, 0.3f, 0.01f, Enamel(k.AccentDeep), White);
            m.Pillow(-0.34f, 0.34f, 1.06f, 1.62f, 0.32f, 0.36f, 0.018f, Enamel(Hue(58, 62, 76)), White);
            m.Q(new(-0.3f, 1.1f, 0.361f), new(0.3f, 1.1f, 0.361f), new(0.3f, 1.58f, 0.361f), new(-0.3f, 1.58f, 0.361f), ScreenArt(2), White, Vector3.UnitZ);
            m.Pillow(-0.34f, 0.34f, 0.74f, 0.98f, 0.33f, 0.37f, 0.014f, Enamel(k.Accent), White);
            for (int i = 0; i < 4; i++) m.Ball(-0.24f + i * 0.16f, 0.9f, 0.37f, 0.026f, i switch { 0 => Hue(236, 92, 84), 1 => Hue(246, 204, 88), 2 => Hue(112, 206, 130), _ => Hue(236, 240, 246) });
            m.Bar(new Vector3[] { new(-0.27f, 0.8f, 0.385f), new(0.27f, 0.8f, 0.385f) }, 0.01f, steel);
            for (int i = 0; i < 6; i++) m.Pillow(-0.3f, 0.3f, 0.2f + i * 0.075f, 0.235f + i * 0.075f, 0.33f, 0.35f, 0.008f, steel, White);
            float a = turned == 0 ? 0f : turned > 0 ? MathF.PI / 2 : -MathF.PI / 2;
            int n = d > 1.5f ? (int)MathF.Round(d) : 1;
            for (int i = 0; i < n; i++) Mesh.Append(m.Mesh, Matrix4x4.CreateRotationY(a) * Matrix4x4.CreateTranslation(0, 0, n == 1 ? 0 : -d / 2f + 0.5f + i));
        }

        public void RoomBed(RoomLook k)
        {
            float hw = MathF.Min(w / 2f - 0.06f, 0.55f), hd = d / 2f - 0.05f;
            var dark = Grain(k.WoodDark); var wood = Grain(k.Wood);
            Pillow(-hw - 0.04f, hw + 0.04f, 0.16f, 0.36f, -hd, hd, 0.02f, wood, White);
            Pillow(-hw - 0.05f, hw + 0.05f, 0, 1.02f, -hd - 0.02f, -hd + 0.05f, 0.03f, dark, White);
            Pillow(-hw - 0.05f, hw + 0.05f, 0, 0.56f, hd - 0.05f, hd + 0.02f, 0.03f, dark, White);
            Pillow(-hw, hw, 0.32f, 0.54f, -hd + 0.05f, hd - 0.06f, 0.07f, Weave(Hue(244, 240, 230)), White);
            Pillow(-hw * 0.78f, hw * 0.78f, 0.5f, 0.66f, -hd + 0.09f, -hd + 0.46f, 0.075f, Weave(Hue(250, 248, 242)), White);
            Pillow(-hw - 0.03f, hw + 0.03f, 0.3f, 0.6f, -hd + 0.62f, hd - 0.045f, 0.085f, QuiltArt(k), White);
            Pillow(-hw - 0.032f, hw + 0.032f, 0.46f, 0.625f, -hd + 0.52f, -hd + 0.74f, 0.06f, Weave(Hue(248, 246, 238)), White);
        }

        public void RoomWardrobe(RoomLook k)
        {
            float back = -d / 2f + 0.01f, front = back + 0.6f, hw = w / 2f - 0.05f;
            var wood = Grain(k.Wood); var dark = Grain(k.WoodDark);
            Pillow(-hw, hw, 0.1f, 1.95f, back, front, 0.015f, wood, White);
            Pillow(-hw - 0.04f, hw + 0.04f, 1.93f, 2.03f, back, front + 0.05f, 0.03f, dark, White);
            Pillow(-hw - 0.02f, hw + 0.02f, 0, 0.13f, back, front + 0.02f, 0.02f, dark, White);
            foreach (float s in new[] { -1f, 1f })
            {
                float a = s < 0 ? -hw + 0.03f : 0.008f;
                float b = a + hw - 0.038f;
                Pillow(a, b, 0.52f, 1.88f, front, front + 0.024f, 0.01f, wood, White);
                Pillow(a + 0.06f, b - 0.06f, 0.6f, 1.8f, front + 0.012f, front + 0.036f, 0.014f, k.Key == "carpathia" ? FolkDoor(k) : wood, White);
                Ball(s * 0.045f, 1.16f, front + 0.05f, 0.022f, k.Metal);
            }
            Pillow(-hw + 0.03f, hw - 0.03f, 0.17f, 0.48f, front, front + 0.024f, 0.012f, wood, White);
            foreach (float s in new[] { -1f, 1f }) Ball(s * hw * 0.45f, 0.33f, front + 0.04f, 0.022f, k.Metal);
        }

        public void RoomTelevision(RoomLook k)
        {
            float back = -d / 2f + 0.03f;
            var wood = Grain(k.Wood);
            Pillow(-0.46f, 0.46f, 0.1f, 0.46f, back, back + 0.42f, 0.02f, wood, White);
            foreach (float x in new[] { -0.38f, 0.38f }) Round(x, back + 0.33f, new[] { (0.018f, 0f), (0.026f, 0.1f) }, 8, Grain(k.WoodDark), White, 4);
            foreach (float s in new[] { -1f, 1f }) { Pillow(s < 0 ? -0.43f : 0.01f, s < 0 ? -0.01f : 0.43f, 0.14f, 0.42f, back + 0.41f, back + 0.435f, 0.01f, wood, Hue(236, 236, 236)); Ball(s * 0.07f, 0.29f, back + 0.45f, 0.016f, k.Metal); }
            Pillow(-0.42f, 0.42f, 0.5f, 1.02f, back + 0.14f, back + 0.19f, 0.018f, Enamel(Hue(44, 46, 56)), White);
            Pillow(-0.12f, 0.12f, 0.455f, 0.52f, back + 0.1f, back + 0.24f, 0.01f, Enamel(Hue(60, 62, 72)), White);
            Q(new(-0.395f, 0.53f, back + 0.191f), new(0.395f, 0.53f, back + 0.191f), new(0.395f, 0.995f, back + 0.191f), new(-0.395f, 0.995f, back + 0.191f), ScreenArt(4), White, Vector3.UnitZ);
        }

        public void RoomBin(RoomLook k)
        {
            Round(0, 0, new[] { (0.15f, 0f), (0.16f, 0.01f), (0.2f, 0.42f), (0.215f, 0.43f), (0.21f, 0.45f), (0.19f, 0.44f), (0.17f, 0.3f), (0f, 0.28f) }, 20, WickerArt(), White, 5);
            for (int i = 0; i < 4; i++) { float a = i * 1.6f; Ball(MathF.Sin(a) * 0.07f, 0.34f, MathF.Cos(a) * 0.07f, 0.055f, Hue(244, 242, 234)); }
            _ = k;
        }

        public void RoomCrates(int seed)
        {
            var side = CrateArt();
            void Crate(float x, float y, float z, float s, float turn)
            {
                var m = new Mason(kit, 1, 1, 1);
                m.Box(-s, s, 0, 2 * s, -s, s, side, side, side, White);
                foreach (float a in new[] { -1f, 1f }) foreach (float b in new[] { -1f, 1f }) m.Pillow(a * s - 0.025f, a * s + 0.025f, 0, 2 * s + 0.01f, b * s - 0.025f, b * s + 0.025f, 0.006f, PlankArt(), White);
                Mesh.Append(m.Mesh, Matrix4x4.CreateRotationY(turn) * Matrix4x4.CreateTranslation(x, y, z));
            }
            for (float x = -w / 2f + 0.5f; x < w / 2f; x += 1f)
                for (float z = -d / 2f + 0.5f; z < d / 2f; z += 1f)
                {
                    Crate(x, 0, z, 0.32f, 0.12f);
                    if ((seed + (int)(x * 2)) % 2 == 0) Crate(x + 0.04f, 0.65f, z, 0.25f, -0.3f);
                }
        }
    }
}
