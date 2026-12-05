using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Many meshes of one material drawn where they were made, one after another (2026-12-05). <c>Raylib.DrawMesh</c> sets
/// the program, every matrix, the material's colours and its textures for each mesh it is handed and takes them all
/// off again afterwards: some four thousandths of a millisecond a mesh on the machine the game is timed on, which a
/// region whose land is three hundred pieces in view paid three hundred times a pass (Mesagoza's plaza went from 6.6 to
/// 10 ms as Paldea's land was built round it). Here the first mesh is drawn as raylib draws it, which leaves the
/// program holding the camera's matrices and the material's samplers, and each mesh after it only binds its own
/// vertex array and draws: the same triangles in the same order with the same state, so the picture is the same to
/// the texel.
/// </summary>
internal static class MeshRuns
{
    // raylib's MAX_MATERIAL_MAPS, and the three of its maps that are cube maps, which this leaves to raylib
    private const int Maps = 12;
    private const int Cubemap = (int)MaterialMapIndex.Cubemap, Irradiance = (int)MaterialMapIndex.Irradiance, Prefilter = (int)MaterialMapIndex.Prefilter;

    /// <summary>
    /// Draws the meshes in their order with one material and no transform of their own, as a
    /// <c>Raylib.DrawMesh(mesh, material, Matrix4x4.Identity)</c> for each would. Whatever the caller bound beyond the
    /// material's own maps (a shadow map's slot) stays bound throughout, as it does between raylib's own draws.
    /// </summary>
    public static unsafe void Draw(List<Mesh> meshes, Material material)
    {
        if (meshes.Count == 0) return;
        // The first sets the program's uniforms for this camera and this material; they stay with the program
        Raylib.DrawMesh(meshes[0], material, Matrix4x4.Identity);
        if (meshes.Count == 1) return;
        if (material.Maps[Cubemap].Texture.Id > 0 || material.Maps[Irradiance].Texture.Id > 0 || material.Maps[Prefilter].Texture.Id > 0)
        {
            for (int i = 1; i < meshes.Count; i++) Raylib.DrawMesh(meshes[i], material, Matrix4x4.Identity);
            return;
        }

        Rlgl.EnableShader(material.Shader.Id);
        for (int i = 0; i < Maps; i++)
        {
            uint texture = material.Maps[i].Texture.Id;
            if (texture == 0) continue;
            Rlgl.ActiveTextureSlot(i);
            Rlgl.EnableTexture(texture);
        }
        for (int i = 1; i < meshes.Count; i++)
        {
            var mesh = meshes[i];
            Rlgl.EnableVertexArray(mesh.VaoId);
            if (mesh.Indices != null) Rlgl.DrawVertexArrayElements(0, mesh.TriangleCount * 3, null);
            else Rlgl.DrawVertexArray(0, mesh.VertexCount);
        }
        // Left as raylib leaves it after a mesh: nothing of the material bound, no vertex array, no program
        Rlgl.DisableVertexArray();
        for (int i = 0; i < Maps; i++)
        {
            if (material.Maps[i].Texture.Id == 0) continue;
            Rlgl.ActiveTextureSlot(i);
            Rlgl.DisableTexture();
        }
        Rlgl.DisableShader();
    }
}
