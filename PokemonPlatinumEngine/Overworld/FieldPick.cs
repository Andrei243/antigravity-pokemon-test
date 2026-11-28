using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>A perspective camera as plain numbers: where it stands, what it looks at, its vertical field of view and the picture's shape.</summary>
public readonly record struct PickCamera(Vector3 Position, Vector3 Target, float FovYDeg, float Aspect);

/// <summary>
/// The tile under a point of the field's picture (plan 30 · FM11, click to walk): a ray from the camera through the point,
/// met with the ground and walked onto the ground's drawn height a few times, so a hill or a ledge in the way takes the
/// click as the eye does. GPU-free, in System.Numerics alone: the same numbers with a window and without, so a click in a
/// recording replays to the same tile.
/// </summary>
public static class FieldPick
{
    /// <summary>The ray through a point of the picture, 0 to 1 from the top left.</summary>
    public static (Vector3 From, Vector3 Way) Ray(PickCamera camera, Vector2 picture)
    {
        var forward = Vector3.Normalize(camera.Target - camera.Position);
        var right = Vector3.Normalize(Vector3.Cross(forward, Vector3.UnitY));
        var up = Vector3.Cross(right, forward);
        float tanHalf = MathF.Tan(camera.FovYDeg * MathF.PI / 360f);
        float nx = 2f * picture.X - 1f, ny = 1f - 2f * picture.Y;
        var way = forward + right * (nx * tanHalf * camera.Aspect) + up * (ny * tanHalf);
        return (camera.Position, Vector3.Normalize(way));
    }

    /// <summary>Where a point of the world stands on the picture, 0 to 1 from the top left (null behind the camera).</summary>
    public static Vector2? OnPicture(PickCamera camera, Vector3 point)
    {
        var forward = Vector3.Normalize(camera.Target - camera.Position);
        var right = Vector3.Normalize(Vector3.Cross(forward, Vector3.UnitY));
        var up = Vector3.Cross(right, forward);
        var d = point - camera.Position;
        float z = Vector3.Dot(d, forward);
        if (z <= 1e-4f) return null;
        float tanHalf = MathF.Tan(camera.FovYDeg * MathF.PI / 360f);
        float nx = Vector3.Dot(d, right) / (z * tanHalf * camera.Aspect), ny = Vector3.Dot(d, up) / (z * tanHalf);
        return new Vector2((nx + 1f) / 2f, (1f - ny) / 2f);
    }

    /// <summary>
    /// The ground point under a point of the picture: the ray met with the level <paramref name="startHeight"/>, then
    /// with the drawn height found there (<paramref name="heightAt"/>), four times. Null where the ray never comes down.
    /// </summary>
    public static Vector3? Ground(PickCamera camera, Vector2 picture, float startHeight, Func<float, float, float> heightAt)
    {
        var (from, way) = Ray(camera, picture);
        if (way.Y > -1e-4f) return null;
        float h = startHeight;
        Vector3 hit = default;
        for (int i = 0; i < 4; i++)
        {
            float t = (h - from.Y) / way.Y;
            if (t <= 0f) return null;
            hit = from + way * t;
            h = heightAt(hit.X, hit.Z);
        }
        return hit;
    }

    /// <summary>The tile of a ground point (one world unit to the tile, +Z south).</summary>
    public static (int X, int Y) TileOf(Vector3 ground) => ((int)MathF.Floor(ground.X), (int)MathF.Floor(ground.Z));
}
