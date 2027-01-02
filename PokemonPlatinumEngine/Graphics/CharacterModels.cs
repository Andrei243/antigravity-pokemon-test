using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using System.Threading.Tasks;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

internal enum RigKind { Humanoid, Briefcase, Rift }

/// <summary>Faces a character can pull (smooth faces in battle, pixel faces on field sprites).</summary>
internal enum Expression { Neutral, Happy, Surprised, Sad, Angry }

/// <summary>Short animations played over the idle or the walk (Bow, Shrug, Point and Laugh came with plan 11 · C11).</summary>
internal enum Emote { None, Wave, Surprised, Nod, Cheer, Throw, Bow, Shrug, Point, Laugh }

/// <summary>Animation inputs for one frame of a character.</summary>
internal struct CharacterPose
{
    /// <summary>Walk cycle: one unit per two steps.</summary>
    public float Walk;

    /// <summary>0 standing still .. 1 walking; blends the walk cycle in and out.</summary>
    public float WalkBlend;

    public bool Running;

    /// <summary>Progress through a ledge hop (0 when on the ground).</summary>
    public float Hop;

    /// <summary>Seconds, for idle breathing and effects.</summary>
    public float Time;

    public bool Blink;

    public Emote Emote;

    /// <summary>On guard: a trainer on their platform before the send-out (style guide, "Characters", "Manners").</summary>
    public bool Ready;

    /// <summary>Seconds since the emote began.</summary>
    public float EmoteTime;

    public Expression Expression;

    /// <summary>The mouth open with a syllable of the speaker's voice (plan 26 · V6), in whatever face <see cref="Expression"/> gives.</summary>
    public bool MouthOpen;

    /// <summary>How they are set (plan 11 · C7): standing, sitting on a seat or on the ground, or lying; nobody walks, hops or plays a gesture but standing.</summary>
    public Overworld.Stance Stance;

    /// <summary>How high the seat is that a grown figure sits on, in its own units; nought for one made to its measure (<see cref="GrownAnimation.SeatShare"/>).</summary>
    public float Seat;

    /// <summary>Which bicycle is ridden while <see cref="Riding"/> is <see cref="Riding.Bicycle"/>, on the grid (<see cref="BicycleArt"/>); <see cref="Walk"/> is then the crank's turn and <see cref="Running"/> a rider bent low.</summary>
    public Overworld.BikeKind Bike;

    /// <summary>How far round the bicycle's wheels are, in turns (a grown region's live bicycle; a sprite's go by the crank's).</summary>
    public float WheelTurn;

    // ---- the grown kit's alone (plan 30 · FM5; style guide, "Grown animation"): a chibi rig never reads them. GrownMotion fills them

    /// <summary>0 walking .. 1 running: the grown gait's blend (0 with <see cref="Running"/> set reads as 1).</summary>
    public float RunBlend;

    /// <summary>How far one walk cycle (two steps) carries the body, in model units; 0 for the gait's own by <see cref="RunBlend"/>.</summary>
    public float Stride;

    /// <summary>How far the body leans into a turn, in radians: positive toward its left (+X), at most 8°.</summary>
    public float Lean;

    /// <summary>How far the body tips with its own gathering of pace (positive, forward) and its braking (back), in radians.</summary>
    public float Surge;

    /// <summary>The ground's rise under the feet, a unit up for each unit to their left (x) and ahead (y): nought on the level.</summary>
    public System.Numerics.Vector2 Slope;

    /// <summary>Progress through a step-turn from standing (0 for none), and the turn's whole angle, positive to the left.</summary>
    public float StepTurn, StepTurnAngle;

    /// <summary>Progress through the weight shift into a first step, and through the settle on stopping (0 for none).</summary>
    public float Start, Stop;

    /// <summary>Speaking with a hand: the right forearm raised before the body, beating with the words.</summary>
    public bool Talking;

    /// <summary>How far they have come to speaking with a hand, 0 to 1 (<see cref="GrownMotion.Attend"/> eases it in and out); <see cref="Talking"/> alone is all of it.</summary>
    public float TalkShare;

    /// <summary>Where the head looks beside straight ahead: the yaw to their left and the pitch down, in radians.</summary>
    public System.Numerics.Vector2 Gaze;

    /// <summary>What someone standing about is doing, and how strongly (<see cref="IdleActs"/>).</summary>
    public IdleAct Idle;
    public float IdleShare;

    /// <summary>What a grown body rides on: kneeling on a Surfer's back, on a Bicycle, astride a mount. A chibi rig reads the Bicycle alone.</summary>
    public Riding Riding;

    /// <summary>How a rider sits the mount (plan 30 · FM13): seated at the trot, crouched in a dash, low swimming, wide gliding, flat climbing.</summary>
    public RideStance RideStance;

    /// <summary>
    /// Half the mount's width where the rider sits, in the rider's model units (plan 30 · FM13): the thighs spread to
    /// clear it. Nought for the old fixed spread.
    /// </summary>
    public float Astride;

    /// <summary>
    /// A rider on a mount with a gait of its own (2027-01-02; style guide, "Open world", "Four legs"): the gait under them
    /// (<see cref="GaitPose.Gait"/>), null for a mount that plays its clips. The reins are then in their hands, they rise to the
    /// trot and stand in the stirrups over a gallop; <see cref="Walk"/> is the mount's stride and <see cref="WalkBlend"/> its going.
    /// </summary>
    public float? RideGait;

    /// <summary>
    /// How far a rider astride folds the legs up, 0 to 1 (a ride on land of the grid, by species: <see cref="RideSeats"/>):
    /// the knees forward and the shins back, so on a small ride the feet stay behind its card and off the ground. Nought for the plain seat.
    /// </summary>
    public float RideTuck;

    /// <summary>
    /// On roller skates (plan 30, the gate's owed clip; style guide, "Grown animation", "Skating"): the gait is a skater's
    /// pushes, each foot driven out and back to its side in turn, crouched, the arms swinging across. A chibi rig never reads it.
    /// </summary>
    public bool Skating;

    /// <summary>Gliding on skates or sliding on ice with no step taken: crouched a little, the feet together, the arms out for balance.</summary>
    public bool Gliding;
}

/// <summary>What a grown body is riding (plan 30 · FM5): nothing, a Pokémon it surfs on, a Bicycle, a mount (plan 30 · FM13).</summary>
/// <remarks><see cref="Wing"/> is Pavel's bell glide's flier (plan 46 · CP19), prone under the wing with both hands on its bar: the grown kit's alone.</remarks>
internal enum Riding { None, Surf, Bicycle, Mount, Wing }

/// <summary>
/// How a rider sits the mount (plan 30 · FM13; style guide, "Open world", "The mount"), by what the mount is doing;
/// <see cref="Reins"/> is the grid's ride on land alone (plan 30, the gate's owed): the hands down on the ride's back.
/// </summary>
internal enum RideStance { Seated, Dash, Swim, Glide, Climb, Reins }

/// <summary>
/// Bone numbers of every humanoid skeleton (L is the character's left, +X). The chibi kit's are the first
/// <see cref="Count"/>; the grown kit (plan 30 · FM4; style guide, "Grown characters") keeps them at their numbers and
/// appends seven, <see cref="GrownCount"/> in all: the neck, the chest (the spine in two), the collarbones, the toes and
/// the back of a long coat. The grown head hangs from the neck and each upper arm from its collarbone.
/// </summary>
internal static class HumanBones
{
    public const int Root = 0, Hips = 1, Spine = 2, Head = 3;
    public const int UpperArmL = 4, ForeArmL = 5, HandL = 6, UpperArmR = 7, ForeArmR = 8, HandR = 9;
    public const int ThighL = 10, ShinL = 11, FootL = 12, ThighR = 13, ShinR = 14, FootR = 15;
    public const int Hair = 16, Bag = 17, Skirt = 18;
    public const int Count = 19;

    /// <summary>What a rig's skeleton holds once its elbows and knees stand between its limbs' bones (<c>CharacterModels.AddJoints</c>).</summary>
    public const int RigCount = Count + 4;

    public const int Neck = 19, Chest = 20, ClavicleL = 21, ClavicleR = 22, ToeL = 23, ToeR = 24, CoatTail = 25;
    public const int GrownCount = 26;

    /// <summary>The same of a grown rig.</summary>
    public const int GrownRigCount = GrownCount + 4;
}

/// <summary>
/// Where a humanoid's face is in the sculpted pose: the point on the surface between the eyes (field sprites
/// stamp their pixel faces there), the eyes' half spacing, and the square the battle face texture covers.
/// </summary>
internal readonly record struct FaceLayout(Vector3 Anchor, float EyeHalfSpacing, Vector3 TextureCenter, float TextureHalfSize, bool Modelled = false);

/// <summary>
/// A character sculpted with the SDF kit (<see cref="SdfModel"/>), meshed once into a smooth skinned mesh, and
/// posed by its <see cref="Skeleton"/>. Model space: feet at the origin, facing +Z; <see cref="Scale"/> sizes it.
/// </summary>
internal sealed class CharacterRig
{
    public RigKind Kind;
    public string Type = "";
    public CharacterStyle Style = new();
    public float Scale = 1f;
    public readonly Skeleton Skeleton = new();
    public SdfMesh Mesh = new();

    /// <summary>The model's surface pushed out by the outline's thickness (an offset shell, so outlines never cut into creases).</summary>
    public SdfMesh Shell = new();

    /// <summary>Humanoids only: where the face is, and the patch of the head the battle face is drawn on.</summary>
    public FaceLayout Face;
    public SdfMesh? FacePatch;
    public Vector2[]? FaceUVs;

    /// <summary>A layered look's clothes (<see cref="CharacterStyle.Layered"/>), meshed apart from the body, and their own outline shell.</summary>
    public SdfMesh? Clothes;
    public SdfMesh? ClothesShell;

    /// <summary>
    /// What a look of the grown kit holds (plan 30 · FM4, part b), meshed apart from the body and the clothes, with its own
    /// outline shell: a parasol's canopy is more than either mesh has room for. Null for the chibi kit, whose body holds it.
    /// </summary>
    public SdfMesh? Held;
    public SdfMesh? HeldShell;

    // On the GPU (see CharacterModels.Upload)
    public SkinnedModel? Body;
    public SkinnedModel? Outline;
    public SkinnedModel? ClothesBody;
    public SkinnedModel? ClothesOutline;
    public SkinnedModel? HeldBody;
    public SkinnedModel? HeldOutline;
    public SkinnedModel? FaceModel;
    public Material[] FaceMaterials = Array.Empty<Material>();
    public bool Uploaded;

    /// <summary>
    /// A look read from a file (style guide, "Characters from files"): its face is pieces of its own for each
    /// expression, a blink and an open mouth, assembled and put on the graphics card the first time each is drawn.
    /// </summary>
    public CharacterFile? File;
    internal readonly Dictionary<int, SkinnedModel> FaceStates = new();

    /// <summary>The modelled face for an expression, a blink and a syllable (null for a look that isn't from a file).</summary>
    public SkinnedModel? FaceState(Expression expression, bool blink, bool mouthOpen)
    {
        if (File == null) return null;
        int key = (int)expression * 4 + (blink ? 2 : 0) + (mouthOpen ? 1 : 0);
        if (FaceStates.TryGetValue(key, out var model)) return model;
        var mesh = CharacterFiles.Assemble(File, CharacterFiles.FacePieces(expression, blink, mouthOpen, Style.Lashes), Style);
        if (mesh == null) return null;
        return FaceStates[key] = SkinnedModel.Upload(mesh, Skeleton.Count);
    }

    // Scratch for posing: one pose at a time
    internal SkeletonPose Pose = null!;
    internal Matrix4x4[] Skin = Array.Empty<Matrix4x4>();

    internal void PrepareScratch()
    {
        Pose = new SkeletonPose(Skeleton.Count);
        Skin = new Matrix4x4[Skeleton.Count];
    }

    /// <summary>Poses the skeleton for <paramref name="pose"/>; the result is in <see cref="Skin"/>.</summary>
    public void Animate(CharacterPose pose)
    {
        CharacterAnimation.Apply(this, pose, Pose);
        Skeleton.Evaluate(Pose, Skin);
    }

    /// <summary>The face material for an expression, eyes open or shut.</summary>
    public Material FaceMaterial(Expression expression, bool blink) => FaceMaterials[(int)expression * 2 + (blink ? 1 : 0)];

    // The faces with the mouth open (plan 26 · V6), painted the first time a speaker asks for one, so a rig nobody hears speak pays nothing
    internal Material?[] OpenFaceMaterials = Array.Empty<Material?>();
    internal FieldShaders? FaceShaders;

    /// <summary>The face material for an expression, eyes open or shut, the mouth open with a syllable or as the face has it.</summary>
    public Material FaceMaterial(Expression expression, bool blink, bool mouthOpen)
    {
        if (!mouthOpen || FaceShaders == null) return FaceMaterial(expression, blink);
        if (OpenFaceMaterials.Length == 0) OpenFaceMaterials = new Material?[FaceMaterials.Length];
        int at = (int)expression * 2 + (blink ? 1 : 0);
        return OpenFaceMaterials[at] ??= CharacterFaces.FaceMaterialOf(this, FaceShaders, expression, blink, true);
    }
}

/// <summary>
/// Builds and caches the characters, one per character type: sculpted with the SDF kit, meshed (cached on disk by
/// <see cref="SdfCache"/>) and skinned to a humanoid skeleton. The same rig is drawn in 3D in battle and baked
/// into the field's pixel sprites (<see cref="CharacterSprites"/>). A look of the grown kit is sculpted by
/// <c>CharacterModels.Grown.cs</c> (plan 30 · FM4).
/// </summary>
internal static partial class CharacterModels
{
    /// <summary>Outline of the 3D characters in battle, in model units.</summary>
    public const float OutlineThickness = 0.0065f;

    /// <summary>Mesh cell size: about a hundredth of a character's height.</summary>
    public const float MeshCell = 1f / 112f;

    /// <summary>The clothes are meshed as the body is (finer cells cost too much memory over a place's whole crowd).</summary>
    public const float ClothesCell = MeshCell;

    private static readonly Dictionary<string, CharacterRig> Cache = new(StringComparer.OrdinalIgnoreCase);
    private static readonly ConcurrentDictionary<string, Task<CharacterRig>> Building = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>
    /// Starts sculpting and meshing these character types in the background (the first run meshes them; later
    /// runs read the mesh cache), so none holds up a frame when it first appears.
    /// </summary>
    public static void Preload(IEnumerable<string> npcTypes)
    {
        foreach (var type in npcTypes.Distinct(StringComparer.OrdinalIgnoreCase))
            Building.GetOrAdd(type, t => Task.Run(() => Build(t)));
    }

    public static RigKind KindOf(string npcType) => npcType.ToUpperInvariant() switch
    {
        "STARTERBRIEFCASE" => RigKind.Briefcase,
        "RIFT" => RigKind.Rift,
        _ => RigKind.Humanoid
    };

    /// <summary>The GPU-ready rig for a character type (built and uploaded on first use).</summary>
    public static CharacterRig Get(string npcType, FieldShaders shaders)
    {
        if (Cache.TryGetValue(npcType, out var rig) && rig.Uploaded) return rig;
        // Waits for a background build if one is under way
        rig ??= Building.TryGetValue(npcType, out var building) ? building.Result : Build(npcType);
        Upload(rig, shaders);
        Cache[npcType] = rig;
        return rig;
    }

    /// <summary>
    /// The rig for a character type if it is ready, without ever waiting: one not built yet is started in the
    /// background and null comes back until it is (the wardrobe's figure, which changes with the cursor).
    /// </summary>
    public static CharacterRig? TryGet(string npcType, FieldShaders shaders)
    {
        if (Cache.TryGetValue(npcType, out var rig) && rig.Uploaded) return rig;
        var building = Building.GetOrAdd(npcType, t => Task.Run(() => Build(t)));
        return building.IsCompletedSuccessfully ? Get(npcType, shaders) : null;
    }

    /// <summary>
    /// Lets go of a character type's rig (an outfit tried on and not kept): its meshes leave the graphics card and
    /// it is built again (from the mesh cache) if it is asked for later. Its baked sprites go with it: they are keyed
    /// by the rig itself, which nothing can find again once it has left the table, so they would stay on the graphics
    /// card for the rest of the session (the look worn on the way into a wardrobe has every sprite of the field baked).
    /// </summary>
    public static unsafe void Forget(string npcType)
    {
        if (Building.TryRemove(npcType, out var building) && !building.IsCompleted) return;
        if (!Cache.Remove(npcType, out var rig) || !rig.Uploaded) return;
        CharacterSprites.Forget(rig);
        rig.Body?.Unload();
        rig.Outline?.Unload();
        rig.ClothesBody?.Unload();
        rig.ClothesOutline?.Unload();
        rig.HeldBody?.Unload();
        rig.HeldOutline?.Unload();
        rig.FaceModel?.Unload();
        foreach (var state in rig.FaceStates.Values) state.Unload();
        rig.FaceStates.Clear();
        foreach (var material in rig.FaceMaterials.Concat(rig.OpenFaceMaterials.Where(m => m != null).Select(m => m!.Value)))
        {
            Gpu.Unload(material.Maps[(int)MaterialMapIndex.Albedo].Texture);
            Raylib.MemFree(material.Maps);
        }
        rig.Body = rig.Outline = rig.ClothesBody = rig.ClothesOutline = rig.HeldBody = rig.HeldOutline = rig.FaceModel = null;
        rig.FaceMaterials = Array.Empty<Material>();
        rig.OpenFaceMaterials = Array.Empty<Material?>();
        rig.Uploaded = false;
    }

    /// <summary>
    /// Lets go of every rig but these character types' (plan 11 · C1): a rig and its shell are some 40,000 vertices,
    /// and a table of a hundred looks can't all stay on the graphics card. The engine keeps the people of the place the
    /// player has come to, the player's and the assistant's; what is let go is meshed again from the disk cache if it is
    /// asked for later, and its baked sprites go with it. A rig still being built is left to finish.
    /// </summary>
    public static void Trim(IEnumerable<string> keep)
    {
        var kept = new HashSet<string>(keep, StringComparer.OrdinalIgnoreCase);
        foreach (var type in Cache.Keys.Where(t => !kept.Contains(t)).ToList())
        {
            if (Cache[type] is { Uploaded: true } rig) CharacterSprites.Forget(rig);
            Forget(type);
        }
        foreach (var (type, building) in Building.Where(b => !kept.Contains(b.Key) && b.Value.IsCompleted).ToList())
            Building.TryRemove(type, out _);
    }

    /// <summary>The character types built or being built: what <see cref="Trim"/> has left (the tests' window into it).</summary>
    internal static IEnumerable<string> Held => Cache.Keys.Concat(Building.Keys).Distinct(StringComparer.OrdinalIgnoreCase);

    /// <summary>True once a character type's rig is built (on the graphics card or ready to go there).</summary>
    internal static bool Built(string npcType) => Cache.ContainsKey(npcType) || (Building.TryGetValue(npcType, out var b) && b.IsCompleted);

    /// <summary>CPU-side model only (no GPU needed).</summary>
    public static CharacterRig Build(string npcType)
    {
        var kind = KindOf(npcType);
        var rig = new CharacterRig { Kind = kind, Type = npcType.ToUpperInvariant() };
        var model = new SdfModel("character " + rig.Type);
        SdfModel? wear = null;
        switch (kind)
        {
            case RigKind.Briefcase: BuildBriefcase(rig, model); break;
            case RigKind.Rift: BuildRift(rig, model); break;
            default:
                rig.Style = CharacterStyle.For(npcType);
                // A look whose build has a file with every piece it wears is assembled from it (style guide, "Characters from files")
                if (BuildFromFile(rig)) return rig;
                // A look of the grown kit is a body of its own (plan 30 · FM4), meshed and finished in its own way
                if (rig.Style.Kit == Data.CharacterKit.Grown) return BuildGrownRig(rig, model);
                wear = new SdfModel("clothes " + rig.Type) { WeightBlend = 0.04f };
                BuildHumanoid(rig, model, rig.Style, wear);
                break;
        }
        model.BoneCount = rig.Skeleton.Count;
        rig.Mesh = SdfCache.Get(model, MeshCell);
        if (kind == RigKind.Humanoid) { SoftenFace(rig); SoftenHair(rig); }
        rig.Shell = SdfCache.Get(model, MeshCell * 1.25f, OutlineThickness);
        // A swimsuit wears nothing over the body
        if (wear is { Shapes.Count: > 0 })
        {
            wear.BoneCount = rig.Skeleton.Count;
            rig.Clothes = SdfCache.Get(wear, ClothesCell);
            rig.ClothesShell = SdfCache.Get(wear, ClothesCell * 1.25f, OutlineThickness);
        }
        if (kind == RigKind.Humanoid) ExtractFacePatch(rig);
        if (kind == RigKind.Humanoid) AddJoints(rig, 0.9f * FrameOf(rig.Style.Build).ArmR, 0.85f * FrameOf(rig.Style.Build).LegR, 0.2f);
        rig.PrepareScratch();
        return rig;
    }

    private static void Upload(CharacterRig rig, FieldShaders shaders)
    {
        rig.Body = SkinnedModel.Upload(rig.Mesh, rig.Skeleton.Count);
        rig.Outline = SkinnedModel.Upload(rig.Shell, rig.Skeleton.Count);
        if (rig.Clothes is { VertexCount: > 0 } clothes) rig.ClothesBody = SkinnedModel.Upload(clothes, rig.Skeleton.Count);
        if (rig.ClothesShell is { VertexCount: > 0 } shell) rig.ClothesOutline = SkinnedModel.Upload(shell, rig.Skeleton.Count);
        if (rig.Held is { VertexCount: > 0 } held) rig.HeldBody = SkinnedModel.Upload(held, rig.Skeleton.Count);
        if (rig.HeldShell is { VertexCount: > 0 } heldShell) rig.HeldOutline = SkinnedModel.Upload(heldShell, rig.Skeleton.Count);
        if (rig.FacePatch != null && rig.FaceUVs != null && rig.FacePatch.VertexCount > 0)
        {
            rig.FaceModel = SkinnedModel.Upload(rig.FacePatch, rig.Skeleton.Count, rig.FaceUVs, _ => Color.White);
            rig.FaceMaterials = CharacterFaces.Materials(rig, shaders);
            rig.FaceShaders = shaders;
        }
        rig.Uploaded = true;
    }

    // ------------------------------------------------------------------ humanoids

    /// <summary>Joint positions and sizes of a body build (left side; the right mirrors it).</summary>
    private sealed record Frame(
        float HipY, float WaistY, float ChestY, float NeckY, Vector3 HeadC, float HeadR,
        Vector3 Shoulder, Vector3 Elbow, Vector3 Wrist, Vector3 LegTop, Vector3 Knee, Vector3 Ankle,
        float TorsoW, float TorsoD, float ArmR, float LegR, float EyeDrop, float EyeHalf);

    // Bound in an A-pose (arms a little out from the body), which keeps arms and body apart for clean weights
    private static readonly Frame Kid = new(
        HipY: 0.40f, WaistY: 0.50f, ChestY: 0.585f, NeckY: 0.655f, HeadC: new(0, 0.915f, 0.012f), HeadR: 0.27f,
        Shoulder: new(0.128f, 0.625f, 0), Elbow: new(0.19f, 0.505f, -0.006f), Wrist: new(0.23f, 0.395f, 0.008f),
        LegTop: new(0.068f, 0.395f, 0), Knee: new(0.071f, 0.222f, 0.008f), Ankle: new(0.072f, 0.07f, 0),
        TorsoW: 0.122f, TorsoD: 0.09f, ArmR: 0.047f, LegR: 0.061f, EyeDrop: 0.045f, EyeHalf: 0.092f);

    private static readonly Frame Adult = new(
        HipY: 0.47f, WaistY: 0.585f, ChestY: 0.69f, NeckY: 0.775f, HeadC: new(0, 1.02f, 0.012f), HeadR: 0.25f,
        Shoulder: new(0.142f, 0.742f, 0), Elbow: new(0.202f, 0.606f, -0.006f), Wrist: new(0.24f, 0.476f, 0.008f),
        LegTop: new(0.072f, 0.465f, 0), Knee: new(0.075f, 0.262f, 0.008f), Ankle: new(0.076f, 0.072f, 0),
        TorsoW: 0.13f, TorsoD: 0.095f, ArmR: 0.049f, LegR: 0.064f, EyeDrop: 0.035f, EyeHalf: 0.085f);

    /// <summary>
    /// A little child (plan 11 · C2): a child's head on a body four fifths as tall and a little narrower, the head
    /// lowered onto it, so they stand about one unit tall.
    /// </summary>
    private static readonly Frame Little = Shrunk(Kid, 0.8f, 0.92f);

    /// <summary>The elderly (plan 11 · C3): an adult nine tenths as tall, the head carried a little forward.</summary>
    private static readonly Frame Elder = Shrunk(Adult, 0.9f, 1f) is var e ? e with { HeadC = e.HeadC + new Vector3(0, -0.01f, 0.04f) } : Adult;

    private static Frame Shrunk(Frame f, float tall, float wide)
    {
        Vector3 Body(Vector3 v) => new(v.X * wide, v.Y * tall, v.Z);
        float drop = f.NeckY * (1f - tall);
        return f with
        {
            HipY = f.HipY * tall, WaistY = f.WaistY * tall, ChestY = f.ChestY * tall, NeckY = f.NeckY * tall,
            HeadC = f.HeadC - new Vector3(0, drop, 0),
            Shoulder = Body(f.Shoulder), Elbow = Body(f.Elbow), Wrist = Body(f.Wrist),
            LegTop = Body(f.LegTop), Knee = Body(f.Knee), Ankle = Body(f.Ankle),
            TorsoW = f.TorsoW * wide, TorsoD = f.TorsoD * wide, ArmR = f.ArmR * wide, LegR = f.LegR * wide
        };
    }

    /// <summary>The frame of a build.</summary>
    private static Frame FrameOf(BodyBuild build) => build switch
    {
        BodyBuild.Adult => Adult,
        BodyBuild.Little => Little,
        BodyBuild.Elder => Elder,
        _ => Kid
    };

    private static Vector3 Side(Vector3 v, float side) => v with { X = v.X * side };

    private static Color Shade(Color c, float f) => MeshBuilder.Scale(c, f);

    /// <summary>Rotation that turns +Y onto <paramref name="dir"/>.</summary>
    private static Quaternion AlignY(Vector3 dir)
    {
        dir = Vector3.Normalize(dir);
        var axis = Vector3.Cross(Vector3.UnitY, dir);
        float angle = MathF.Acos(Math.Clamp(Vector3.Dot(Vector3.UnitY, dir), -1f, 1f));
        return axis.LengthSquared() < 1e-10f ? Quaternion.Identity : Quaternion.CreateFromAxisAngle(Vector3.Normalize(axis), angle);
    }

    private static Quaternion Pitch(float radians) => Quaternion.CreateFromAxisAngle(Vector3.UnitX, radians);

    private static void BuildHumanoid(CharacterRig rig, SdfModel m, CharacterStyle s, SdfModel wear)
    {
        var f = FrameOf(s.Build);
        rig.Scale = s.Height;
        m.WeightBlend = 0.04f;

        ChibiSkeleton(rig.Skeleton, f);
        BuildHumanoidBody(rig, m, s, wear, f);
    }

    /// <summary>The chibi kit's 19 bones on a frame's joints (<see cref="HumanBones"/>).</summary>
    private static void ChibiSkeleton(Skeleton sk, Frame f)
    {
        sk.Add("root", -1, Vector3.Zero);
        sk.Add("hips", HumanBones.Root, new(0, f.HipY, 0));
        sk.Add("spine", HumanBones.Hips, new(0, f.WaistY, 0));
        sk.Add("head", HumanBones.Spine, new(0, f.NeckY, 0));
        foreach (var (side, name) in new[] { (1f, "L"), (-1f, "R") })
        {
            int upper = sk.Add("upperArm." + name, HumanBones.Spine, Side(f.Shoulder, side));
            int fore = sk.Add("foreArm." + name, upper, Side(f.Elbow, side));
            sk.Add("hand." + name, fore, Side(f.Wrist, side));
        }
        foreach (var (side, name) in new[] { (1f, "L"), (-1f, "R") })
        {
            int thigh = sk.Add("thigh." + name, HumanBones.Hips, Side(f.LegTop, side));
            int shin = sk.Add("shin." + name, thigh, Side(f.Knee, side));
            sk.Add("foot." + name, shin, Side(f.Ankle, side));
        }
        sk.Add("hair", HumanBones.Head, f.HeadC + new Vector3(0, 0.02f, -0.12f));
        sk.Add("bag", HumanBones.Spine, new(0, f.ChestY + 0.05f, -0.1f));
        sk.Add("skirt", HumanBones.Hips, new(0, f.HipY + 0.04f, 0));
    }

    private static void BuildHumanoidBody(CharacterRig rig, SdfModel m, CharacterStyle s, SdfModel wear, Frame f)
    {
        var skin = s.Skin;
        var hair = s.HairColor;
        var H = f.HeadC;
        float R = f.HeadR;
        const SurfaceMaterial Cloth = SurfaceMaterial.Cloth, Hair = SurfaceMaterial.Hair, Skin = SurfaceMaterial.Skin;

        // 1. The hair's base: a cap snug on the skull with the face carved out of it (a cut only carves what came
        // before it). The locks laid over it later give the hair its shape.
        // Bald hair has no cap (the crown is the head's own skin; only a band of locks round the back grows, BuildHair)
        if (s.Hair == HairCut.Bowl)
        {
            // A bowl (plan 11 · C2): one round mass a little fuller than the skull, cut by a plane straight across the
            // brow that slopes down past the tops of the ears to the nape; the face below it is the head's
            m.Ellipsoid(H + new Vector3(0, 0.03f, -0.015f), new Vector3(R * 1.13f, R * 1.06f, R * 1.12f), hair, HumanBones.Head, 0f, Hair);
            m.Box(H + new Vector3(0, -0.035f - R * 0.7f, R * 0.1f), new Vector3(R * 1.6f, R * 0.7f, R * 1.6f), 0f, hair, HumanBones.Head, 0.012f,
                rotation: Pitch(-0.26f), op: SdfOp.Cut);
        }
        else if (s.Hair != HairCut.Bald)
        {
            m.Ellipsoid(H + new Vector3(0, 0.02f, -0.02f), new Vector3(R * 1.04f, R * 1.0f, R * 1.04f), hair, HumanBones.Head, 0f, Hair);
            if (s.Hair is HairCut.Swept or HairCut.Bun)
                m.Ellipsoid(H + new Vector3(0, -R * 0.2f, R * 0.62f), new Vector3(R * 0.9f, R * 0.98f, R * 0.8f), hair, HumanBones.Head, 0.03f, op: SdfOp.Cut);
            else
                m.Ellipsoid(H + new Vector3(0, -R * 0.42f, R * 0.62f), new Vector3(R * 0.86f, R * 0.78f, R * 0.8f), hair, HumanBones.Head, 0.03f, op: SdfOp.Cut);
        }
        // The hair ends in a clean line that slopes from above the ears down to the nape (long hair adds its own fall later)
        m.Box(H + new Vector3(0, -R * 1.25f, R * 0.15f), new Vector3(R * 1.6f, R * 0.62f, R * 1.6f), 0f, hair, HumanBones.Head, 0.02f,
            rotation: Pitch(-0.42f), op: SdfOp.Cut);

        // 2. Head: a round skull, fuller cheeks, small ears and a hint of a nose
        m.Ellipsoid(H, new Vector3(R, R * 0.95f, R * 0.95f), skin, HumanBones.Head, 0.02f, Skin);
        m.Ellipsoid(H + new Vector3(0, -R * 0.24f, R * 0.18f), new Vector3(R * 0.83f, R * 0.62f, R * 0.76f), skin, HumanBones.Head, 0.07f, Skin);
        foreach (float side in new[] { 1f, -1f })
            m.Ellipsoid(H + new Vector3(side * R * 0.97f, -R * 0.1f, -0.005f), new Vector3(0.03f, 0.048f, 0.034f), skin, HumanBones.Head, 0.02f, Skin);
        float eyeY = H.Y - f.EyeDrop;
        m.Ellipsoid(new Vector3(0, eyeY - 0.055f, H.Z + R * 0.93f), new Vector3(0.017f, 0.014f, 0.012f), skin, HumanBones.Head, 0.015f, Skin);

        // 3. Hair over the head: bangs, and the cut's own shapes
        BuildHair(m, s, f, eyeY);
        BuildHat(m, s, f);
        if (s.Mustache)
        {
            foreach (float side in new[] { 1f, -1f })
                m.Ellipsoid(new Vector3(side * 0.045f, eyeY - 0.088f, H.Z + R * 0.9f), new Vector3(0.05f, 0.022f, 0.026f), hair, HumanBones.Head, 0.012f, Hair,
                    Quaternion.CreateFromAxisAngle(Vector3.UnitZ, side * -0.28f));
        }
        if (s.Beard)
        {
            // A full beard (plan 11 · C6): a mass round the chin and jaw whose top runs just under the mouth, and a
            // sideburn up each side of the face to the ear, in the hair's colour; the cheeks and the mouth stay bare
            m.Ellipsoid(H + new Vector3(0, -R * 0.84f, R * 0.34f), new Vector3(R * 0.72f, R * 0.3f, R * 0.58f), hair, HumanBones.Head, 0.03f, Hair);
            foreach (float side in new[] { 1f, -1f })
                m.Capsule(H + new Vector3(side * R * 0.9f, -R * 0.08f, R * 0.08f), H + new Vector3(side * R * 0.64f, -R * 0.78f, R * 0.4f),
                    0.05f, 0.06f, hair, HumanBones.Head, 0.025f, Hair);
        }
        if (s.BushyBrows)
        {
            foreach (float side in new[] { 1f, -1f })
                m.Ellipsoid(new Vector3(side * f.EyeHalf, eyeY + 0.07f, H.Z + R * 0.86f), new Vector3(0.05f, 0.017f, 0.024f), hair, HumanBones.Head, 0.01f, Hair,
                    Quaternion.CreateFromAxisAngle(Vector3.UnitZ, side * 0.12f));
        }

        // 4 to 7. The body, and its clothes as a layer of their own
        BuildBodyAndClothes(m, wear, s, f);
        if (s.Boots) BuildBootShafts(wear, s, f);
        if (s.Blush)
        {
            var blush = PixelCanvas.Mix(skin, new Color(250, 120, 130, 255), 0.32f);
            foreach (float side in new[] { 1f, -1f })
                m.Paint(m.Ellipsoid(new Vector3(side * (f.EyeHalf + 0.035f), eyeY - 0.065f, H.Z + R * 0.75f), new Vector3(0.042f, 0.024f, 0.08f), blush, HumanBones.Head),
                    false, HumanBones.Head);
        }

        // The face: the surface point between the eyes, found by walking in from the front
        var anchor = SurfaceAlong(m, new Vector3(0, eyeY, H.Z + 1f), -Vector3.UnitZ);
        var center = new Vector3(0, eyeY - 0.03f, anchor.Z);
        rig.Face = new FaceLayout(anchor, f.EyeHalf, center, R * 0.82f);
    }

    /// <summary>
    /// The body and what is worn over it, as two layers (style guide, "Characters", "Layered clothes"): the body under
    /// the clothes in <paramref name="m"/> (the neck, the torso, the arms, slim under sleeves, the hands, the trousers or
    /// bare legs, the shoes, what is held) and the clothes in <paramref name="w"/> (the shirt, jacket, coat or robe with
    /// its sleeves, a skirt, overalls, an apron or a vest over them, the collar, the scarf, the bag), meshed apart so that
    /// every hem is an edge with its own outline. A swimsuit is the body's own, with nothing over it. A cut only carves
    /// what came before it, so each sleeve is cut at its hem before the body of the garment is added, and the garment's
    /// hem is cut before anything below it.
    /// </summary>
    private static void BuildBodyAndClothes(SdfModel m, SdfModel w, CharacterStyle s, Frame f)
    {
        const SurfaceMaterial Cloth = SurfaceMaterial.Cloth, Skin = SurfaceMaterial.Skin;
        // How far a garment stands off the body under it, and how slim the body is under a sleeve
        const float Off = 0.012f, Under = 0.85f;
        var skin = s.Skin;
        var top = s.Top;
        var bottom = s.Bottom;
        var lining = Shade(top, 0.62f);
        var band = Shade(top, 0.86f);
        bool coat = s.Coat || s.Robe;
        bool overASkirt = s.Skirt && (s.Hoodie || s.TopPiece == "top.Jacket" || (s.LongSkirt && s.Jacket));
        // A swimsuit, or a top in the skin's own colour (a man bare-chested), is no garment over the body
        int dr = top.R - skin.R, dg = top.G - skin.G, db = top.B - skin.B;
        bool clothed = !s.Swimsuit && dr * dr + dg * dg + db * db > 8 * 8;

        // ---- the body under the clothes
        m.Capsule(new Vector3(0, f.ChestY + 0.02f, -0.005f), new Vector3(0, f.NeckY + 0.07f, 0.004f), 0.044f, 0.04f, skin, HumanBones.Head, 0.03f, Skin);
        m.Ellipsoid(new Vector3(0, f.HipY + 0.005f, 0), new Vector3(f.TorsoW * 0.98f, 0.082f, f.TorsoD * 1.02f), coat ? skin : bottom, HumanBones.Hips, 0f, Cloth);
        if (clothed)
        {
            m.Ellipsoid(new Vector3(0, f.WaistY, 0.004f), new Vector3(f.TorsoW * 0.92f, (f.ChestY - f.HipY) * 0.58f, f.TorsoD * 0.9f), lining, HumanBones.Spine, 0.05f, Cloth);
            m.Ellipsoid(new Vector3(0, f.ChestY, 0), new Vector3(f.TorsoW, 0.068f, f.TorsoD * 0.9f), lining, HumanBones.Spine, 0.05f, Cloth);
        }
        else
        {
            // A swimsuit or a bare chest: the top and the bottom painted on the body, a clean line at the waist
            m.Ellipsoid(new Vector3(0, f.WaistY, 0.004f), new Vector3(f.TorsoW, (f.ChestY - f.HipY) * 0.62f, f.TorsoD), top, HumanBones.Spine, 0.05f, Cloth);
            m.Ellipsoid(new Vector3(0, f.ChestY, 0), new Vector3(f.TorsoW * 1.08f, 0.075f, f.TorsoD), top, HumanBones.Spine, 0.05f, Cloth);
        }
        var arms = new[] { (1f, HumanBones.UpperArmL, HumanBones.ForeArmL, HumanBones.HandL), (-1f, HumanBones.UpperArmR, HumanBones.ForeArmR, HumanBones.HandR) };
        // Slim only where a sleeve covers the arm, so a bare forearm is as round as it ever was
        float atShoulder = clothed ? Under : 1f, belowElbow = clothed && !s.ShortSleeves ? Under : 1f;
        foreach (var (side, upperB, foreB, handB) in arms)
        {
            var sh = Side(f.Shoulder, side);
            var el = Side(f.Elbow, side);
            var wr = Side(f.Wrist, side);
            m.Capsule(sh, el, f.ArmR * atShoulder, f.ArmR * 0.9f * belowElbow, skin, upperB, 0.035f, Skin);
            m.Capsule(el, wr, f.ArmR * 0.9f * belowElbow, f.ArmR * 0.76f * belowElbow, skin, foreB, 0.015f, Skin);
            var along = Vector3.Normalize(wr - el);
            m.Ellipsoid(wr + along * 0.044f, new Vector3(0.036f, 0.046f, 0.029f), skin, handB, 0.016f, Skin, AlignY(along));
            m.Capsule(wr + along * 0.018f + new Vector3(-side * 0.012f, 0, 0.02f), wr + along * 0.045f + new Vector3(-side * 0.016f, 0, 0.038f),
                0.014f, 0.012f, skin, handB, 0.01f, Skin);
        }
        var sole = s.Sole ?? Shade(s.Shoes, 0.62f);
        foreach (var (side, thighB, shinB, footB) in new[] { (1f, HumanBones.ThighL, HumanBones.ShinL, HumanBones.FootL), (-1f, HumanBones.ThighR, HumanBones.ShinR, HumanBones.FootR) })
        {
            var hip = Side(f.LegTop, side);
            var knee = Side(f.Knee, side);
            var ankle = Side(f.Ankle, side);
            // (a long skirt's legs are in its own colour: a knee that comes through it in a stride is then more of the skirt)
            bool swathed = s.LongSkirt && !s.Robe;
            bool bare = (s.Skirt && !swathed) || s.Shorts || s.Swimsuit || (coat && !swathed);
            bool bareThigh = (s.Skirt && !swathed) || s.Swimsuit || (coat && !swathed);
            m.Capsule(hip + new Vector3(0, 0.03f, 0), knee, f.LegR, f.LegR * 0.84f, bareThigh ? skin : bottom, thighB, 0.04f, bareThigh ? Skin : Cloth);
            m.Capsule(knee, ankle + new Vector3(0, 0.01f, 0), f.LegR * 0.84f, f.LegR * 0.7f, bare ? skin : bottom, shinB, 0.02f, bare ? Skin : Cloth);
            if (s.Shorts && !bareThigh)
                m.Paint(m.Capsule(Vector3.Lerp(hip, knee, 0.72f), ankle, 0.09f, 0.09f, skin, thighB), true, thighB, shinB).Material = Skin;
            // The shoe meets the leg with no blend, and trousers end in a cuff over its top
            var shoe = new Vector3(ankle.X, 0.044f, ankle.Z + 0.03f);
            m.Box(shoe, new Vector3(0.05f, 0.044f, 0.086f), 0.04f, s.Shoes, footB, bare ? 0.02f : 0f, SurfaceMaterial.Leather);
            m.Paint(m.Box(new Vector3(shoe.X, 0.008f, shoe.Z), new Vector3(0.07f, 0.018f, 0.12f), 0f, sole, footB), true, footB).Material = SurfaceMaterial.Plastic;
            // (a boot's shaft, laid with the clothes, goes over the trouser's leg and its cuff)
            if (!bare && !s.Boots && !swathed)
                m.Torus(ankle + new Vector3(0, 0.03f, 0), f.LegR * 0.7f + 0.004f, 0.011f, Shade(bottom, 0.86f), shinB, 0f, Cloth);
        }
        BuildHeld(m, s, f);
        if (!clothed)
        {
            // A clean waistline, painted once everything is joined on (joined after it, the arms and legs would blur it)
            m.Paint(m.Box(new Vector3(0, f.HipY - 0.1f, 0), new Vector3(0.3f, (f.WaistY - f.HipY) * 0.42f + 0.1f, 0.3f), 0f, bottom, HumanBones.Hips),
                false, HumanBones.Hips, HumanBones.Spine, HumanBones.Skirt);
            return;
        }

        // ---- the clothes: the sleeves first, each cut flat at its hem
        foreach (var (side, upperB, foreB, _) in arms)
        {
            var sh = Side(f.Shoulder, side);
            var el = Side(f.Elbow, side);
            var wr = Side(f.Wrist, side);
            w.Capsule(sh, el, f.ArmR + Off * 0.8f, f.ArmR * 0.9f + Off * 0.8f, top, upperB, 0.035f, Cloth);
            Vector3 hem, along;
            int hemBone;
            if (s.ShortSleeves)
            {
                along = Vector3.Normalize(el - sh);
                hem = Vector3.Lerp(sh, el, 0.68f);
                hemBone = upperB;
            }
            else
            {
                w.Capsule(el, wr, f.ArmR * 0.9f + Off * 0.8f, f.ArmR * 0.76f + Off * 0.8f, top, foreB, 0.015f, Cloth);
                along = Vector3.Normalize(wr - el);
                hem = wr - along * 0.004f;
                hemBone = foreB;
            }
            var turn = AlignY(along);
            w.Box(hem + along * 0.15f, new Vector3(0.07f, 0.15f, 0.07f), 0f, top, hemBone, 0f, rotation: turn, op: SdfOp.Cut);
            if (s.Jacket || s.Hoodie)
                w.Paint(w.Box(hem - along * 0.016f, new Vector3(0.07f, 0.01f, 0.07f), 0f, band, hemBone, rotation: turn), false, hemBone);
            w.Paint(w.Box(hem, new Vector3(0.07f, 0.0055f, 0.07f), 0f, lining, hemBone, rotation: turn), false, hemBone);
        }

        // The body of the shirt, the jacket or the coat, a little bigger than the body under it all round
        w.Ellipsoid(new Vector3(0, f.HipY + 0.005f, 0), new Vector3(f.TorsoW * 0.98f + Off, 0.082f + Off, f.TorsoD * 1.02f + Off), top, HumanBones.Hips, 0f, Cloth);
        w.Ellipsoid(new Vector3(0, f.WaistY, 0.004f), new Vector3(f.TorsoW + Off, (f.ChestY - f.HipY) * 0.62f + Off, f.TorsoD + Off), top, HumanBones.Spine, 0.05f, Cloth);
        w.Ellipsoid(new Vector3(0, f.ChestY, 0), new Vector3(f.TorsoW * 1.08f + Off, 0.075f + Off, f.TorsoD + Off), top, HumanBones.Spine, 0.05f, Cloth);
        float hemY;
        int[] hemBones;
        if (coat)
        {
            // A coat's tails flare to below the knee on the skirt's bone, so they swing; a robe's fall to the ankles
            hemY = s.Robe ? f.Ankle.Y + 0.06f : f.Knee.Y + 0.035f;
            w.Capsule(new Vector3(0, f.HipY + 0.03f, 0), new Vector3(0, hemY + 0.02f, -0.006f), f.TorsoD * 1.05f + Off, f.TorsoW * (s.Robe ? 1.4f : 1.3f) + Off,
                top, HumanBones.Skirt, 0.04f, Cloth);
            w.Box(new Vector3(0, hemY - 0.3f, 0), new Vector3(0.5f, 0.3f, 0.5f), 0f, top, HumanBones.Skirt, 0f, op: SdfOp.Cut);
            hemBones = new[] { HumanBones.Skirt, HumanBones.Hips };
        }
        else if (s.ShortCoat)
        {
            // A short coat (plan 47 · WD4) stands a little further off, flaring from the waist to the top of the thighs on
            // the skirt's bone; the cut keeps clear of the hands at the sides
            hemY = f.LegTop.Y - (f.LegTop.Y - f.Knee.Y) * 0.36f;
            w.Capsule(new Vector3(0, f.HipY + 0.05f, 0), new Vector3(0, hemY + 0.02f, -0.004f), f.TorsoD * 1.08f + Off, f.TorsoW * (s.Skirt ? 1.26f : 1.12f) + Off, top, HumanBones.Skirt, 0.04f, Cloth);
            w.Box(new Vector3(0, hemY - 0.3f, 0), new Vector3(0.185f, 0.3f, 0.3f), 0f, top, HumanBones.Skirt, 0f, op: SdfOp.Cut);
            hemBones = new[] { HumanBones.Skirt, HumanBones.Hips };
        }
        else
        {
            // A jacket ends just below the hips over the trousers, a shirt at the waistline over them (so shorts and a
            // skirt show whole); the cut keeps clear of the hands at the sides
            // (over a skirt a hoodie and a jacket of the wardrobe's end as a shirt does: lower, they showed through its front)
            hemY = (s.Jacket || s.Hoodie) && !overASkirt ? f.HipY - 0.015f : f.HipY + 0.04f;
            w.Box(new Vector3(0, hemY - 0.3f, 0), new Vector3(0.175f, 0.3f, 0.175f), 0f, top, HumanBones.Hips, 0f, op: SdfOp.Cut);
            hemBones = new[] { HumanBones.Hips, HumanBones.Spine };
            if (s.Jacket || s.Hoodie)
                w.Paint(w.Box(new Vector3(0, hemY + 0.017f, 0), new Vector3(0.2f, 0.012f, 0.2f), 0f, band, HumanBones.Hips), false, hemBones);
        }
        w.Paint(w.Box(new Vector3(0, hemY, 0), new Vector3(0.5f, 0.0055f, 0.5f), 0f, lining, HumanBones.Hips), false, hemBones);
        if (s.LongSkirt && !s.Robe)
        {
            // To the ankles (plan 47 · WD4); under a coat only from inside its hem down
            float skirtHem = f.Ankle.Y + 0.032f;
            float high = coat || s.ShortCoat ? hemY + 0.03f : f.HipY - 0.01f;
            float narrow = coat ? f.TorsoW * 1.18f + Off : s.ShortCoat ? f.TorsoW * 1.1f + Off : f.TorsoD * 0.95f + Off;
            w.Capsule(new Vector3(0, high, 0), new Vector3(0, skirtHem + 0.015f, -0.004f), narrow, f.TorsoW * 1.55f + Off, bottom, HumanBones.Skirt, 0f, Cloth);
            // Over the hips, where the cone is still narrow
            if (!coat && !s.ShortCoat)
                w.Ellipsoid(new Vector3(0, f.HipY - 0.012f, 0), new Vector3(f.TorsoW * 1.04f + Off + 0.004f, 0.075f, f.TorsoD * 1.06f + Off + 0.004f), bottom, HumanBones.Skirt, 0.02f, Cloth);
            w.Box(new Vector3(0, skirtHem - 0.3f, 0), new Vector3(0.5f, 0.3f, 0.5f), 0f, bottom, HumanBones.Skirt, 0f, op: SdfOp.Cut);
            w.Paint(w.Box(new Vector3(0, skirtHem, 0), new Vector3(0.5f, 0.0055f, 0.5f), 0f, Shade(bottom, 0.62f), HumanBones.Skirt), false, HumanBones.Skirt);
        }
        else if (s.Skirt && s.ShortCoat)
        {
            // What shows of a skirt under a short coat: a straight band from inside the coat's hem to its own, for the whole
            // skirt, which is wider than the coat from the waist down, would come out through it
            float skirtHem = f.Knee.Y + 0.065f, high = hemY + 0.02f;
            w.Cylinder(new Vector3(0, (skirtHem + high) / 2f, -0.004f), f.TorsoW * 1.24f + Off, (high - skirtHem) / 2f, 0.004f, bottom, HumanBones.Skirt, 0f, Cloth);
            w.Paint(w.Box(new Vector3(0, skirtHem, 0), new Vector3(0.5f, 0.0055f, 0.5f), 0f, Shade(bottom, 0.62f), HumanBones.Skirt), false, HumanBones.Skirt);
        }
        else if (s.Skirt && !coat)
        {
            float skirtHem = f.Knee.Y + 0.065f;
            w.Capsule(new Vector3(0, f.HipY - 0.01f, 0), new Vector3(0, skirtHem + 0.015f, -0.004f), f.TorsoD * 0.88f + Off, f.TorsoW * 1.55f + Off, bottom, HumanBones.Skirt, 0f, Cloth);
            w.Box(new Vector3(0, skirtHem - 0.3f, 0), new Vector3(0.5f, 0.3f, 0.5f), 0f, bottom, HumanBones.Skirt, 0f, op: SdfOp.Cut);
            w.Paint(w.Box(new Vector3(0, skirtHem, 0), new Vector3(0.5f, 0.0055f, 0.5f), 0f, Shade(bottom, 0.62f), HumanBones.Skirt), false, HumanBones.Skirt);
        }
        if (s.Stripes)
        {
            // Light stripes on a coloured shirt, coloured ones on a white shirt
            var stripe = s.Top.R + s.Top.G + s.Top.B > 690 ? s.Accent : PixelCanvas.Light1(s.Top, 0.55f);
            foreach (float y in new[] { f.ChestY - 0.045f, f.WaistY - 0.025f })
                w.Paint(w.Box(new Vector3(0, y, 0), new Vector3(0.3f, 0.013f, 0.3f), 0f, stripe, HumanBones.Spine), false, HumanBones.Spine);
        }

        // Down the front: a jacket's zip; a buttoned coat's placket and three buttons in the accent colour; an open coat's
        // shirt showing between its fronts to the waist and the line where they meet below it; a robe is closed with a sash
        // (a probe that finds no clothes ahead of it stops at the body's middle, never far behind it, which would stretch the mesh's bounds)
        Vector3 Front(float x, float y) => SurfaceAlong(w, new Vector3(x, y, 1f), -Vector3.UnitZ) is var p && p.Z < 0f ? p with { Z = 0f } : p;
        float frontTop = f.ChestY + 0.04f;
        var seam = new[] { HumanBones.Spine, HumanBones.Hips, HumanBones.Skirt };
        // A band round the waist is painted on, so it hugs the body's oval (a ring stands off its sides like a hoop)
        void WaistBand(float y, float half, Color colour) =>
            w.Paint(w.Box(new Vector3(0, y, 0), new Vector3(0.3f, half, 0.3f), 0f, colour, HumanBones.Spine), false, HumanBones.Spine, HumanBones.Hips, HumanBones.Skirt);
        if (s.Robe)
            WaistBand(f.WaistY - 0.01f, 0.02f, s.Accent);
        else if (s.Jacket || coat)
        {
            float from = coat && !s.Buttoned ? f.WaistY - 0.02f : frontTop;
            w.Paint(w.Box(new Vector3(0, (from + hemY) / 2f, f.TorsoD + 0.05f), new Vector3(0.0045f, (from - hemY) / 2f, 0.06f), 0f, Shade(top, coat ? 0.72f : 0.6f), HumanBones.Spine),
                false, seam);
            if (coat && !s.Buttoned)
                w.Paint(w.Box(new Vector3(0, (frontTop + from) / 2f, f.TorsoD + 0.05f), new Vector3(0.03f, (frontTop - from) / 2f, 0.06f), 0f, s.Accent, HumanBones.Spine),
                    false, HumanBones.Spine);
        }
        if (s.ShortCoat)
        {
            // The line where its fronts meet, and three buttons beside it, or a zip in the accent colour under a pale pull
            w.Paint(w.Box(new Vector3(0, (frontTop + hemY) / 2f, f.TorsoD + 0.05f), new Vector3(s.Buttoned ? 0.0045f : 0.008f, (frontTop - hemY) / 2f, 0.07f), 0f,
                s.Buttoned ? Shade(top, 0.72f) : s.Accent, HumanBones.Spine), false, seam);
            if (s.Buttoned)
                foreach (var (x, y) in Pairs(0.032f, f.ChestY - 0.02f, f.WaistY - 0.01f, f.HipY + 0.005f))
                    w.Sphere(Front(x, y) + new Vector3(0, 0, -0.002f), 0.012f, s.Accent, y > f.HipY + 0.02f ? HumanBones.Spine : HumanBones.Skirt, 0f, SurfaceMaterial.Plastic);
            else
                w.Box(Front(0, frontTop - 0.03f) + new Vector3(0, 0, 0.002f), new Vector3(0.008f, 0.012f, 0.004f), 0.003f, new Color(206, 210, 220, 255), HumanBones.Spine, 0f, SurfaceMaterial.Metal);
        }
        if (s.Hoodie)
        {
            // A pocket across the front, its edge a shade darker
            float py = f.WaistY - (overASkirt ? 0.02f : 0.045f);
            void Pocket(float half, float grow, Color colour) =>
                w.Paint(w.Box(new Vector3(0, py, f.TorsoD + 0.05f), new Vector3(half + grow, 0.03f + grow, 0.07f), 0.012f, colour, HumanBones.Spine), false, HumanBones.Spine, HumanBones.Hips);
            Pocket(0.066f, 0.0065f, Shade(top, 0.68f));
            Pocket(0.066f, 0f, Shade(top, 0.93f));
        }
        if (coat && s.Buttoned)
        {
            foreach (float y in new[] { f.ChestY - 0.035f, f.WaistY + 0.005f, f.WaistY - 0.06f })
                w.Sphere(Front(-0.024f, y) + new Vector3(0, 0, -0.002f), 0.011f, s.Accent, HumanBones.Spine, 0f, SurfaceMaterial.Plastic);
        }
        else if (s.Jacket)
            w.Box(Front(0, frontTop - 0.012f) + new Vector3(0, 0, 0.002f), new Vector3(0.008f, 0.012f, 0.004f), 0.003f, new Color(206, 210, 220, 255), HumanBones.Spine, 0f, SurfaceMaterial.Metal);

        // Two pocket flaps: on a jacket over the hips, on a coat lower down its tails
        if ((s.Jacket && !overASkirt) || s.ShortCoat || (coat && !s.Robe))
        {
            float pocketY = coat ? f.HipY - 0.03f : f.HipY + (s.ShortCoat ? 0.004f : 0.03f);
            int pocketBone = coat || s.ShortCoat ? HumanBones.Skirt : HumanBones.Hips;
            foreach (float side in new[] { 1f, -1f })
                w.Box(Front(side * 0.072f, pocketY) + new Vector3(0, 0, -0.002f), new Vector3(0.03f, 0.009f, 0.007f), 0.003f, Shade(top, 0.84f), pocketBone, 0f, Cloth);
        }

        // A strap over the shoulder that follows the clothes' surface round it, a little off it, in short pieces (a
        // straight strap from the shoulder sinks into the chest's curve), from low on the front to the back
        Vector3[] Strap(float x, float from, float to, Color colour, float radius, SurfaceMaterial material)
        {
            var middle = new Vector3(x, f.ChestY - 0.01f, 0f);
            const int Pieces = 10;
            var points = new Vector3[Pieces + 1];
            for (int i = 0; i <= Pieces; i++)
            {
                float a = from + (to - from) * i / Pieces;
                var d = new Vector3(0, MathF.Sin(a), MathF.Cos(a));
                points[i] = SurfaceAlong(w, middle + d * 0.4f, -d) + d * (radius * 0.8f);
            }
            for (int i = 0; i < Pieces; i++)
                w.Capsule(points[i], points[i + 1], radius, radius, colour, HumanBones.Spine, 0.004f, material);
            return points;
        }

        // What is worn over the shirt (plan 11 · C3; style guide, "The second trainers' parts"): overalls' bib and straps
        // in the trousers' colour, an apron's bib and swinging panel, a vest with the shirt showing down its open front
        float bibMiddle = (f.WaistY + f.ChestY) / 2f, bibHalf = (f.ChestY - f.WaistY) / 2f + 0.012f;
        if (s.Overalls)
        {
            w.Paint(w.Box(new Vector3(0, bibMiddle - 0.02f, f.TorsoD + Off), new Vector3(f.TorsoW * 0.55f, bibHalf + 0.02f, 0.06f), 0f, bottom, HumanBones.Spine),
                false, HumanBones.Spine, HumanBones.Hips);
            foreach (float side in new[] { 1f, -1f })
                Strap(side * 0.055f, -0.3f, MathF.PI + 0.6f, bottom, 0.012f, Cloth);
        }
        if (s.Apron is Color apron)
        {
            w.Paint(w.Box(new Vector3(0, bibMiddle, f.TorsoD + Off), new Vector3(f.TorsoW * 0.6f, bibHalf, 0.06f), 0f, apron, HumanBones.Spine), false, HumanBones.Spine);
            // The panel from the waist to the knees lies along the front of whatever is under it, tilted to it
            float panelHem = f.Knee.Y + 0.02f;
            var high = Front(0, f.WaistY - 0.01f);
            // Over trousers nothing of the clothes is down there to follow, and the panel hangs straight
            var low = s.Skirt || coat ? Front(0, panelHem + 0.02f) : high with { Y = panelHem + 0.02f };
            float tilt = MathF.Atan2(high.Z - low.Z, high.Y - low.Y);
            var mid = (high + low) / 2f + new Vector3(0, 0, 0.014f);
            float half = Vector3.Distance(high, low) / 2f + 0.01f;
            w.Box(mid, new Vector3(f.TorsoW * 0.85f, half, 0.009f), 0.006f, apron, HumanBones.Skirt, 0f, Cloth, Pitch(tilt));
            WaistBand(f.WaistY, 0.011f, apron);
        }
        if (s.Vest is Color vest)
        {
            float low = f.WaistY - 0.06f, high = f.ChestY + 0.02f;
            w.Paint(w.Box(new Vector3(0, (low + high) / 2f, 0), new Vector3(0.3f, (high - low) / 2f, 0.3f), 0f, vest, HumanBones.Spine), false, HumanBones.Spine);
            w.Paint(w.Box(new Vector3(0, (low + high) / 2f, f.TorsoD + 0.05f), new Vector3(0.024f, (high - low) / 2f, 0.06f), 0f, s.Top, HumanBones.Spine),
                false, HumanBones.Spine);
        }
        if (s.GalacticMark)
        {
            // Team Galactic's mark in the middle of the chest (plan 11 · C2): the lozenge in its yellow round its dark core
            var at = new Vector3(0, f.ChestY - 0.012f, f.TorsoD + Off + 0.02f);
            var turn = Quaternion.CreateFromAxisAngle(Vector3.UnitZ, MathF.PI / 4f);
            w.Paint(w.Box(at, new Vector3(0.024f, 0.024f, 0.05f), 0f, GalacticMark.Base, HumanBones.Spine, rotation: turn), false, HumanBones.Spine);
            w.Paint(w.Box(at, new Vector3(0.011f, 0.011f, 0.052f), 0f, GalacticMark.Ink, HumanBones.Spine, rotation: turn), false, HumanBones.Spine);
        }

        // The bag's straps over the shoulders (laid before the collar and the scarf go on), the bag on the back
        if (s.Bag is Color slung && s.BagKind != BagKind.Backpack)
            BuildSlungBag(w, s, slung, new BagFit(new(0.078f, f.NeckY), new(f.TorsoW * 0.95f, f.HipY + 0.055f), f.WaistY - 0.004f, f.HipY + 0.022f, f.HipY + 0.03f, 1f,
                HumanBones.Spine, HumanBones.Hips, 0.006f, f.TorsoW + 0.028f));
        else if (s.Bag is Color bag)
        {
            foreach (float side in new[] { 1f, -1f })
            {
                var points = Strap(side * 0.082f, -0.6f, MathF.PI + 0.4f, Shade(bag, 0.78f), 0.014f, SurfaceMaterial.Leather);
                w.Box(points[1] + new Vector3(0, 0, 0.004f), new Vector3(0.016f, 0.011f, 0.005f), 0.003f, new Color(206, 210, 220, 255), HumanBones.Spine, 0f, SurfaceMaterial.Metal);
            }
            float bz = -f.TorsoD - Off - 0.045f;
            w.Box(new Vector3(0, f.ChestY - 0.035f, bz), new Vector3(0.1f, 0.1f, 0.055f), 0.045f, bag, HumanBones.Bag, 0f, SurfaceMaterial.Leather);
            w.Box(new Vector3(0, f.ChestY + 0.035f, bz - 0.012f), new Vector3(0.096f, 0.04f, 0.055f), 0.03f, Shade(bag, 0.86f), HumanBones.Bag, 0.006f, SurfaceMaterial.Leather);
            w.Box(new Vector3(0, f.ChestY, bz - 0.066f), new Vector3(0.022f, 0.016f, 0.008f), 0.006f, new Color(236, 230, 214, 255), HumanBones.Bag, 0f, SurfaceMaterial.Metal);
        }

        if (s.Hood)
        {
            BuildHood(w, s, f, Front);
            return;
        }
        // A collar (the accent colour's; the garment's own under a scarf), and a scarf wrapped over it with its tail hanging in front
        w.Torus(new Vector3(0, f.ChestY + 0.058f, 0.004f), 0.074f, 0.024f, s.Scarf ? top : s.Tie ? CharacterStyle.UniformWhite : s.Accent, HumanBones.Spine, 0.01f, Cloth);
        if (s.Scarf)
        {
            w.Torus(new Vector3(0, f.ChestY + 0.066f, 0.006f), 0.078f, 0.03f, s.Accent, HumanBones.Spine, 0f, Cloth);
            var knot = Front(0.04f, f.ChestY + 0.03f);
            w.Capsule(knot + new Vector3(0, 0, 0.012f), Front(0.052f, f.ChestY - 0.075f) + new Vector3(0, 0, 0.016f), 0.026f, 0.021f, s.Accent, HumanBones.Spine, 0.004f, Cloth);
        }
        else if (s.Tie)
        {
            // A uniform's collar turned down to two white points, and the tie between them to just over the hem (over a
            // skirt, whose top stands higher, to that)
            foreach (float side in new[] { 1f, -1f })
                w.Capsule(Front(side * 0.026f, f.ChestY + 0.045f) + new Vector3(0, 0, 0.002f), Front(side * 0.056f, f.ChestY + 0.012f) + new Vector3(0, 0, 0.002f),
                    0.02f, 0.01f, CharacterStyle.UniformWhite, HumanBones.Spine, 0.004f, Cloth);
            BuildTie(w, Front, s.Accent, f.ChestY + 0.03f, hemY + (s.Skirt ? 0.042f : 0.024f), 0.02f, 0.012f, 0.025f, 0.007f, _ => HumanBones.Spine);
        }
    }

    /// <summary>Places either side of the middle at each height: a short coat's two rows of buttons.</summary>
    private static IEnumerable<(float X, float Y)> Pairs(float x, params float[] ys) => ys.SelectMany(y => new[] { (x, y), (-x, y) });

    /// <summary>
    /// The shafts of a pair of tall boots (plan 47 · WD4; style guide, "The new shapes"), with the clothes, so they go over
    /// the trousers' legs with an edge of their own: from the shoe up to a little under the knee, flat at the top, a band a
    /// shade darker round it. Laid after everything else of the clothes, since a garment's hem is a cut that would carve them.
    /// </summary>
    private static void BuildBootShafts(SdfModel w, CharacterStyle s, Frame f)
    {
        const SurfaceMaterial Leather = SurfaceMaterial.Leather;
        float top = f.Ankle.Y + (f.Knee.Y - f.Ankle.Y) * 0.7f, r = f.LegR * 0.84f;
        foreach (var (side, shin) in new[] { (1f, HumanBones.ShinL), (-1f, HumanBones.ShinR) })
        {
            var knee = Side(f.Knee, side);
            var ankle = Side(f.Ankle, side);
            var along = Vector3.Normalize(knee - ankle);
            var low = ankle + new Vector3(0, -0.012f, 0.002f);
            float half = (top - low.Y) / 2f;
            w.Cylinder(low + along * half, r + 0.009f, half, 0.003f, s.Shoes, shin, 0f, Leather, AlignY(along));
            w.Cylinder(low + along * (2f * half - 0.012f), r + 0.013f, 0.012f, 0.004f, Shade(s.Shoes, 0.78f), shin, 0f, Leather, AlignY(along));
        }
    }

    /// <summary>
    /// A hood lying down (plan 47 · WD4; style guide, "The new shapes"), in the collar's place: a roll of cloth round the
    /// neck, thicker toward the back, where it falls into a pouch between the shoulders; its edge is a cord of the accent
    /// colour along the top of the roll, the inside past it a shade darker; on a hoodie two cords hang in front.
    /// </summary>
    private static void BuildHood(SdfModel w, CharacterStyle s, Frame f, Func<float, float, Vector3> front)
    {
        const SurfaceMaterial Cloth = SurfaceMaterial.Cloth;
        const int Around = 14;
        var top = s.Top;
        float y = f.ChestY + 0.05f, wide = f.TorsoW * 0.72f;
        Vector3 At(float a, float grow, float up) => new(MathF.Sin(a) * (wide + grow), y + 0.022f * (0.5f - 0.5f * MathF.Cos(a)) + up, 0.004f + MathF.Cos(a) * (0.066f + grow) - 0.012f * (1f - MathF.Cos(a)));
        static float Thick(float a) => 0.022f + 0.017f * (0.5f - 0.5f * MathF.Cos(a));
        w.Ellipsoid(new Vector3(0, y - 0.03f, -f.TorsoD - 0.026f), new Vector3(f.TorsoW * 0.74f, 0.07f, 0.04f), top, HumanBones.Spine, 0.02f, Cloth, Pitch(0.12f));
        for (int i = 0; i < Around; i++)
        {
            float a = i * MathF.Tau / Around, b = (i + 1) * MathF.Tau / Around;
            w.Capsule(At(a, 0.006f, 0f), At(b, 0.006f, 0f), Thick(a), Thick(b), top, HumanBones.Spine, 0.02f, Cloth);
        }
        // The inside, over the roll toward the neck; then the edge between it and the outside
        w.Paint(w.Ellipsoid(new Vector3(0, y + 0.05f, -0.018f), new Vector3(wide + 0.004f, 0.055f, 0.08f), Shade(top, 0.62f), HumanBones.Spine), false, HumanBones.Spine);
        for (int i = 0; i < Around; i++)
        {
            float a = i * MathF.Tau / Around, b = (i + 1) * MathF.Tau / Around;
            float r = s.ShortCoat ? 0.017f : 0.0085f;
            w.Capsule(At(a, 0.012f, Thick(a) * 0.82f), At(b, 0.012f, Thick(b) * 0.82f), r, r, s.Accent, HumanBones.Spine, 0.003f, Cloth);
        }
        if (!s.Hoodie) return;
        foreach (float side in new[] { 1f, -1f })
        {
            var high = front(side * 0.03f, y - 0.02f);
            var low = front(side * 0.034f, y - 0.085f);
            w.Capsule(high + new Vector3(0, 0, 0.003f), low + new Vector3(0, 0, 0.004f), 0.0075f, 0.0075f, s.Accent, HumanBones.Spine, 0f, Cloth);
            w.Sphere(low + new Vector3(0, -0.004f, 0.004f), 0.01f, s.Accent, HumanBones.Spine, 0f, Cloth);
        }
    }

    /// <summary>
    /// A tie (plan 47 · WD7c; style guide, "The regional shapes"): a knot a shade darker at <paramref name="knotY"/> and a
    /// blade that widens from <paramref name="narrow"/> to <paramref name="wide"/> and comes to a point at
    /// <paramref name="tipY"/>. It lies on the front of what is under it, found at every stretch across its width, and hangs
    /// from whatever stands out most above, so it never sinks into a curved chest nor follows it back in.
    /// </summary>
    private static void BuildTie(SdfModel w, Func<float, float, Vector3> front, Color colour, float knotY, float tipY, float knot, float narrow, float wide,
        float least, Func<float, int> boneAt)
    {
        const SurfaceMaterial Cloth = SurfaceMaterial.Cloth;
        const int Pieces = 6;
        const float Flat = 0.55f;
        float top = knotY - knot * 0.5f, point = Math.Max(least * 1.1f, narrow * 0.6f), shoulder = tipY + wide * 1.9f;
        var at = new (Vector3 Place, float Half)[Pieces + 1];
        float hang = 0f;
        for (int i = 0; i <= Pieces; i++)
        {
            float t = i / (float)Pieces, y = top + (shoulder - top) * t, half = narrow + (wide - narrow) * t;
            float z = Math.Max(front(0f, y).Z, Math.Max(front(half, y).Z, front(-half, y).Z));
            // It falls back toward the body under what it hangs from by a quarter of what it falls
            if (i > 0) z = Math.Max(z, hang - 0.25f * (at[i - 1].Place.Y - y));
            hang = z;
            at[i] = (new Vector3(0, y, z + 0.002f), half);
        }
        for (int i = 0; i < Pieces; i++)
            w.Capsule(at[i].Place, at[i + 1].Place, at[i].Half, at[i + 1].Half, colour, boneAt(at[i + 1].Place.Y), 0f, Cloth).Stretch = new Vector3(1f, 1f, Flat);
        w.Capsule(at[Pieces].Place, new Vector3(0, tipY + point, at[Pieces].Place.Z), wide, point, colour, boneAt(tipY), 0f, Cloth).Stretch = new Vector3(1f, 1f, Flat);
        w.Box(front(0f, knotY) + new Vector3(0, 0, 0.003f), new Vector3(knot, knot * 0.85f, Math.Max(least, knot * 0.55f)), knot * 0.45f, Shade(colour, 0.86f), boneAt(knotY), 0f, Cloth);
    }

    /// <summary>
    /// What a person holds (plan 11 · C3; style guide, "The second trainers' parts"), part of the body on the bone it
    /// moves with: a rod or a net in the right hand, a parasol or a pickaxe over the right shoulder, a guitar slung
    /// across the front, a float ring round the waist. The right hand is the character's right, on the -X side.
    /// </summary>
    private static void BuildHeld(SdfModel m, CharacterStyle s, Frame f)
    {
        const SurfaceMaterial Wood = SurfaceMaterial.Leather, Metal = SurfaceMaterial.Metal, Cloth = SurfaceMaterial.Cloth;
        var wr = Side(f.Wrist, -1f);
        var palm = wr + Vector3.Normalize(wr - Side(f.Elbow, -1f)) * 0.044f;
        switch (s.Holds)
        {
            case HeldProp.Rod:
            {
                // Out ahead and up from the grip, a reel near the hand
                var tip = palm + new Vector3(-0.04f, 0.34f, 0.56f);
                m.Capsule(palm, tip, 0.015f, 0.008f, s.PropColor ?? new Color(84, 66, 54, 255), HumanBones.HandR, 0.004f, Wood);
                m.Sphere(palm + new Vector3(0, 0.05f, 0.08f), 0.024f, new Color(176, 180, 190, 255), HumanBones.HandR, 0.004f, Metal);
                break;
            }
            case HeldProp.Net:
            {
                // A pole up and ahead from the hand, a hoop at its end and a pale bag hanging from it
                var tip = palm + new Vector3(-0.02f, 0.4f, 0.32f);
                var hoop = tip + new Vector3(0, 0.05f, 0.07f);
                m.Capsule(palm, tip, 0.014f, 0.012f, s.PropColor ?? new Color(176, 136, 84, 255), HumanBones.HandR, 0.004f, Wood);
                m.Torus(hoop, 0.08f, 0.012f, new Color(176, 180, 190, 255), HumanBones.HandR, 0.004f, Metal, Pitch(0.5f));
                m.Ellipsoid(hoop + new Vector3(0, -0.07f, 0.02f), new Vector3(0.066f, 0.085f, 0.066f), new Color(238, 238, 228, 255), HumanBones.HandR, 0.01f, Cloth);
                break;
            }
            case HeldProp.Parasol:
            {
                // Over the right shoulder: the shaft from the hand up behind the head, the canopy a shallow dome with a
                // scalloped rim in the accent colour
                var canopy = new Vector3(-0.13f, f.HeadC.Y + f.HeadR * 1.25f, -0.28f);
                var tilt = Quaternion.Concatenate(Quaternion.CreateFromAxisAngle(Vector3.UnitZ, 0.35f), Pitch(-0.55f));
                m.Capsule(new Vector3(-0.2f, f.WaistY, 0.07f), canopy, 0.018f, 0.018f, new Color(112, 84, 64, 255), HumanBones.Spine, 0.004f, Wood);
                m.Ellipsoid(canopy, new Vector3(0.33f, 0.07f, 0.33f), s.PropColor ?? s.Top, HumanBones.Spine, 0f, Cloth, tilt);
                m.Torus(canopy + Vector3.Transform(new Vector3(0, -0.035f, 0), tilt), 0.31f, 0.022f, s.Accent, HumanBones.Spine, 0f, Cloth, tilt);
                break;
            }
            case HeldProp.Pickaxe:
            {
                // Over the right shoulder: the handle from the hand up and back, the head across its top
                var low = new Vector3(-0.22f, f.HipY + 0.02f, 0.11f);
                var top = new Vector3(-0.25f, f.ChestY + 0.3f, -0.06f);
                m.Capsule(low, top, 0.019f, 0.018f, s.PropColor ?? new Color(150, 108, 66, 255), HumanBones.Spine, 0.004f, Wood);
                m.Capsule(top + new Vector3(0, -0.03f, 0.17f), top + new Vector3(0, 0.03f, -0.19f), 0.026f, 0.012f, new Color(150, 154, 166, 255), HumanBones.Spine, 0.006f, Metal);
                break;
            }
            case HeldProp.Guitar:
            {
                // Slung across the front: the body at the hips, the neck up to the left shoulder, a dark sound hole
                var colour = s.PropColor ?? new Color(196, 120, 58, 255);
                var along = Vector3.Normalize(new Vector3(0.55f, 0.84f, 0f));
                var turn = AlignY(along);
                var body = new Vector3(-0.03f, f.HipY + 0.03f, f.TorsoD + 0.07f);
                m.Ellipsoid(body, new Vector3(0.115f, 0.1f, 0.04f), colour, HumanBones.Spine, 0.02f, Wood, turn);
                m.Ellipsoid(body + along * 0.13f, new Vector3(0.085f, 0.07f, 0.038f), colour, HumanBones.Spine, 0.03f, Wood, turn);
                m.Capsule(body + along * 0.18f, body + along * 0.42f, 0.02f, 0.018f, new Color(84, 56, 40, 255), HumanBones.Spine, 0.006f, Wood);
                m.Paint(m.Sphere(body + along * 0.06f + new Vector3(0, 0, 0.04f), 0.028f, new Color(52, 36, 28, 255), HumanBones.Spine), false, HumanBones.Spine);
                break;
            }
            case HeldProp.Camera:
            {
                // A television camera on the right shoulder (plan 11 · C4): a box half a head long, a handle on top,
                // a lens pointing ahead
                var colour = s.PropColor ?? new Color(58, 60, 70, 255);
                var at = new Vector3(-0.27f, f.ChestY + 0.09f, 0.02f);
                m.Box(at, new Vector3(0.06f, 0.065f, 0.13f), 0.015f, colour, HumanBones.Spine, 0.004f, SurfaceMaterial.Plastic);
                m.Capsule(at + new Vector3(0, 0.07f, -0.05f), at + new Vector3(0, 0.07f, 0.05f), 0.012f, 0.012f, colour, HumanBones.Spine, 0.004f, SurfaceMaterial.Plastic);
                m.Cylinder(at + new Vector3(0, 0.005f, 0.13f), 0.04f, 0.03f, 0.008f, new Color(28, 30, 36, 255), HumanBones.Spine, 0.004f, SurfaceMaterial.Plastic,
                    Pitch(MathF.PI / 2f));
                break;
            }
            case HeldProp.FloatRing:
            {
                // Round the waist, striped white four times round
                var at = new Vector3(0, f.HipY + 0.04f, 0.004f);
                float ring = f.TorsoW * 1.15f + 0.04f;
                m.Torus(at, ring, 0.045f, s.PropColor ?? new Color(240, 96, 80, 255), HumanBones.Hips, 0f, SurfaceMaterial.Plastic);
                for (int i = 0; i < 4; i++)
                {
                    float a = (i + 0.5f) * MathF.PI / 2f;
                    var stripe = at + new Vector3(MathF.Sin(a), 0, MathF.Cos(a)) * ring;
                    m.Paint(m.Box(stripe, new Vector3(0.03f, 0.06f, 0.03f), 0f, new Color(248, 248, 244, 255), HumanBones.Hips,
                        rotation: Quaternion.CreateFromAxisAngle(Vector3.UnitY, a)), false, HumanBones.Hips);
                }
                break;
            }
        }
    }

    /// <summary>
    /// Sculpted hair: locks laid over the head, each a tapering tube that follows the skull along a great circle
    /// from where it grows (the crown, or the hairline for swept hair) to its tip. Small blends leave grooves
    /// between them, so the hair reads as locks and its sheen breaks along them. Directions are seen from the
    /// head's centre (x to the character's left, y up, z forward).
    /// </summary>
    private static void BuildHair(SdfModel m, CharacterStyle s, Frame f, float eyeY)
    {
        var hair = s.HairColor;
        var H = f.HeadC + new Vector3(0, 0.02f, -0.015f);
        float R = f.HeadR;
        const SurfaceMaterial Hair = SurfaceMaterial.Hair;
        var crown = new Vector3(0f, 0.86f, -0.5f);

        // A wrestler's mask is a hood over the whole head: no lock of hair grows under it
        if (s.Hat == Headwear.Mask) return;

        // An afro is one round mass of curls over the crown, the back and the sides (plan 11 · C6): no bangs, no locks
        if (s.Hair == HairCut.Afro)
        {
            BuildAfro(m, s, H, R);
            return;
        }

        // Under a beret, a cap or a fedora only the hair below its edge shows, so locks grow from there instead of the crown
        // (and under a helmet, a hard hat, a beanie or a bandana, plan 11 · C2)
        bool hatted = s.Hat is Headwear.Beret or Headwear.Cap or Headwear.Fedora or Headwear.Helmet or Headwear.HardHat or Headwear.Beanie or Headwear.Bandana or Headwear.Cowboy or Headwear.WideHat or Headwear.FlatCap;
        Vector3 Root(Vector3 to) => hatted ? Vector3.Normalize(new Vector3(to.X * 0.9f, 0.42f, to.Z == 0f ? -0.9f : MathF.Sign(to.Z) * 0.86f)) : crown;

        void Lock(Vector3 from, Vector3 to, float r0, float r1, float lift = 0.012f, int bone = HumanBones.Head)
        {
            var a = Vector3.Normalize(from);
            var b = Vector3.Normalize(to);
            float omega = MathF.Acos(Math.Clamp(Vector3.Dot(a, b), -1f, 1f));
            Vector3 Dir(float t) => omega < 1e-3f ? a : (MathF.Sin((1f - t) * omega) * a + MathF.Sin(t * omega) * b) / MathF.Sin(omega);
            const int Segments = 6;
            for (int i = 0; i < Segments; i++)
            {
                float t0 = i / (float)Segments, t1 = (i + 1) / (float)Segments;
                // The tip lifts off the skull a little, so each lock ends in a point that stands proud
                var p0 = H + Dir(t0) * (R * 0.98f + lift * t0 * t0);
                var p1 = H + Dir(t1) * (R * 0.98f + lift * t1 * t1);
                m.Capsule(p0, p1, r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1, hair, bone, 0.012f, Hair);
            }
        }

        // A bowl is its cap alone, cut straight across (plan 11 · C2)
        if (s.Hair == HairCut.Bowl) return;
        // Bald: a band of short locks round the back of the head from ear to ear, the crown bare
        if (s.Hair == HairCut.Bald)
        {
            foreach (float side in new[] { 1f, -1f })
            {
                Lock(new Vector3(side * 0.96f, -0.02f, 0.18f), new Vector3(side * 0.3f, -0.2f, -0.95f), 0.07f, 0.06f, 0.01f);
                Lock(new Vector3(side * 0.9f, -0.32f, 0.1f), new Vector3(side * 0.3f, -0.48f, -0.85f), 0.065f, 0.055f, 0.01f);
            }
            Lock(new Vector3(0.3f, -0.3f, -0.92f), new Vector3(-0.3f, -0.3f, -0.92f), 0.075f, 0.075f, 0.01f);
            return;
        }
        if (s.Hair == HairCut.Curls)
        {
            BuildCurls(m, s, H, R, eyeY, hatted);
            return;
        }

        // Bangs over the forehead, pointed, ending just above the eyes (swept hair leaves the forehead bare)
        if (s.Hair is HairCut.Short or HairCut.Long or HairCut.Spiky or HairCut.Braids or HairCut.Bunches or HairCut.Ponytail)
        {
            float fringe = (eyeY + 0.03f - H.Y) / R;
            foreach (float x in new[] { -0.5f, -0.17f, 0.17f, 0.5f })
            {
                var tip = new Vector3(x, fringe + MathF.Abs(x) * 0.25f, 0.92f);
                Lock(hatted ? new Vector3(x * 0.95f, 0.5f, 0.86f) : crown, tip, 0.075f, 0.026f, 0.03f);
            }
        }

        switch (s.Hair)
        {
            case HairCut.Spiky:
                // Tufts that stand up and sweep back, long enough to stand out of the outline at sprite size
                (Vector3 Dir, float Len)[] spikes =
                {
                    (new(0f, 1f, 0.15f), 0.25f), (new(0.55f, 0.8f, 0.05f), 0.23f), (new(-0.55f, 0.8f, 0.05f), 0.23f),
                    (new(0.35f, 0.7f, -0.6f), 0.23f), (new(-0.35f, 0.7f, -0.6f), 0.23f), (new(0f, 0.45f, -0.9f), 0.22f),
                    (new(0.85f, 0.35f, -0.25f), 0.18f), (new(-0.85f, 0.35f, -0.25f), 0.18f), (new(0.3f, 0.75f, 0.55f), 0.19f),
                    (new(-0.3f, 0.75f, 0.55f), 0.19f)
                };
                foreach (var (d, len) in spikes)
                {
                    var dir = Vector3.Normalize(d);
                    var root = H + dir * R * 0.82f;
                    m.Capsule(root, root + dir * len, 0.075f, 0.012f, hair, HumanBones.Head, 0.03f, Hair);
                }
                foreach (float side in new[] { 1f, -1f })
                    Lock(crown, new Vector3(side * 0.95f, -0.05f, 0.3f), 0.07f, 0.03f, 0.02f);
                break;

            case HairCut.Swept:
            case HairCut.Bun:
                // Combed straight back from the hairline over the crown, and back over the ears at the sides
                foreach (float x in new[] { -0.42f, -0.14f, 0.14f, 0.42f })
                    Lock(new Vector3(x, 0.62f, 0.78f), new Vector3(x * 0.85f, 0.05f, -1f), 0.075f, 0.05f, 0.02f);
                Lock(new Vector3(0f, 0.7f, 0.7f), new Vector3(0f, 0.1f, -1f), 0.08f, 0.055f, 0.02f);
                foreach (float side in new[] { 1f, -1f })
                {
                    Lock(new Vector3(side * 0.8f, 0.42f, 0.45f), new Vector3(side * 0.62f, -0.25f, -0.75f), 0.065f, 0.045f, 0.01f);
                    Lock(new Vector3(side * 0.92f, 0.05f, 0.35f), new Vector3(side * 0.7f, -0.45f, -0.55f), 0.055f, 0.04f, 0.0f);
                }
                if (s.Hair == HairCut.Bun)
                {
                    // The locks gathered into a round knot high on the back of the head, with a twist round its foot
                    var back = Vector3.Normalize(new Vector3(0, 0.56f, -0.83f));
                    m.Sphere(H + back * (R * 1.16f), R * 0.38f, hair, HumanBones.Head, 0.03f, Hair);
                    m.Torus(H + back * (R * 1.0f), R * 0.3f, 0.02f, Shade(hair, 0.86f), HumanBones.Head, 0.01f, Hair, AlignY(back));
                }
                break;

            default:
                // Short or long: locks from the crown over the top, the sides and the back
                if (!hatted)
                    foreach (var to in new[] { new Vector3(0f, 0.72f, 0.7f), new Vector3(0.62f, 0.62f, 0.45f), new Vector3(-0.62f, 0.62f, 0.45f) })
                        Lock(crown, to, 0.08f, 0.05f, 0.02f);
                foreach (float side in new[] { 1f, -1f })
                {
                    foreach (var to in new[] { new Vector3(side * 0.95f, 0.02f, 0.35f), new Vector3(side * 0.9f, -0.3f, -0.25f), new Vector3(side * 0.5f, -0.55f, -0.7f) })
                        Lock(Root(to), to, 0.075f, 0.04f, 0.02f);
                }
                Lock(Root(new Vector3(0f, -0.6f, -0.85f)), new Vector3(0f, -0.6f, -0.85f), 0.085f, 0.05f, 0.02f);
                // Under a hat the locks fan out from its edge and would leave gaps at the back for the hat's band to show through
                if (hatted)
                    foreach (float side in new[] { 1f, -1f })
                        Lock(Root(new Vector3(side * 0.25f, -0.6f, -0.8f)), new Vector3(side * 0.25f, -0.6f, -0.8f), 0.08f, 0.045f, 0.02f);

                if (s.Hair == HairCut.Long)
                {
                    // A smooth mass behind, under the locks
                    m.Ellipsoid(H + new Vector3(0, -R * 0.75f, -R * 0.5f), new Vector3(R * 0.98f, R * 1.0f, R * 0.5f), hair, HumanBones.Hair, 0.05f, Hair);
                    // Hair falls down the back to the shoulders in locks that swing, with a lock framing each cheek
                    foreach (float x in new[] { -0.55f, -0.18f, 0.18f, 0.55f })
                    {
                        var top = H + new Vector3(x * R, -R * 0.2f, -R * 0.82f + MathF.Abs(x) * R * 0.25f);
                        var tip = H + new Vector3(x * R * 1.12f, -R * 1.65f, -R * 0.6f + MathF.Abs(x) * R * 0.2f);
                        m.Capsule(top, tip, 0.1f, 0.05f, hair, HumanBones.Hair, 0.025f, Hair);
                    }
                    foreach (float side in new[] { 1f, -1f })
                        m.Capsule(H + new Vector3(side * R * 0.9f, -R * 0.05f, R * 0.18f), H + new Vector3(side * R * 0.92f, -R * 1.05f, R * 0.12f),
                            0.065f, 0.035f, hair, HumanBones.Head, 0.025f, Hair);
                }
                if (s.Hair == HairCut.Braids) BuildBraids(m, s, f, H, R);
                if (s.Hair == HairCut.Bunches) BuildBunches(m, s, H, R);
                if (s.Hair == HairCut.Ponytail) BuildPonytail(m, s, H, R, hatted);
                break;
        }
    }

    /// <summary>
    /// Curls (plan 11 · C2): small round curls a fifth of the head's radius over the cap, in rings over the crown, the
    /// sides and the back, and a row at the fringe whose lowest stands clear of the eyes; none over the face. Under a
    /// hat only the rings below its edge show. <paramref name="H"/> is the hair's centre.
    /// </summary>
    private static void BuildCurls(SdfModel m, CharacterStyle s, Vector3 H, float R, float eyeY, bool hatted)
    {
        var hair = s.HairColor;
        var dirs = new List<Vector3>();
        if (!hatted) dirs.Add(new Vector3(0, 1, 0));
        foreach (var (y, count) in new[] { (0.75f, 6), (0.4f, 9), (0.02f, 10), (-0.36f, 8) })
        {
            if (hatted && y > 0.45f) continue;
            for (int i = 0; i < count; i++)
            {
                float a = (i + (count % 2 == 0 ? 0.5f : 0f)) / count * MathF.Tau;
                var d = new Vector3(MathF.Sin(a), y, MathF.Cos(a));
                // Leave the face's half-circle bare below the fringe
                if (d.Z > 0.3f && y < 0.38f) continue;
                dirs.Add(d);
            }
        }
        // The fringe: a row across the brow, its lowest curl above the eyes
        float fringe = Math.Max(0.42f, (eyeY + 0.07f + R * 0.2f - H.Y) / R);
        foreach (float x in new[] { -0.55f, -0.18f, 0.18f, 0.55f })
            dirs.Add(new Vector3(x, fringe + MathF.Abs(x) * 0.15f, 0.82f));
        foreach (var d in dirs)
            m.Sphere(H + Vector3.Normalize(d) * R * 1.0f, R * 0.21f, hair, HumanBones.Head, 0.02f, SurfaceMaterial.Hair);
    }

    /// <summary>
    /// A ponytail (plan 11 · C2): a tail tied high at the back of the head in the band's colour (lower, below the hat's
    /// edge, under a hat), falling to the shoulders on the hair's bone so it swings, thick at the tie and thin at its tip.
    /// </summary>
    private static void BuildPonytail(SdfModel m, CharacterStyle s, Vector3 H, float R, bool hatted)
    {
        var hair = s.HairColor;
        const SurfaceMaterial Hair = SurfaceMaterial.Hair;
        var back = Vector3.Normalize(hatted ? new Vector3(0, 0.05f, -1f) : new Vector3(0, 0.45f, -0.9f));
        var tie = H + back * (R * 1.1f);
        var bend = tie + new Vector3(0, -R * 0.25f, -R * 0.38f);
        var tip = H + new Vector3(0, -R * 1.45f, -R * 1.2f);
        m.Sphere(tie, R * 0.2f, hair, HumanBones.Hair, 0.03f, Hair);
        m.Capsule(tie, bend, R * 0.2f, R * 0.19f, hair, HumanBones.Hair, 0.03f, Hair);
        m.Capsule(bend, tip, R * 0.19f, R * 0.05f, hair, HumanBones.Hair, 0.03f, Hair);
        m.Torus(tie + back * (R * 0.06f), R * 0.15f, 0.02f, s.HatBand, HumanBones.Hair, 0.004f, SurfaceMaterial.Cloth, AlignY(back));
    }

    /// <summary>
    /// An afro (plan 11 · C6): a round mass over the crown, the back and the sides whose front stops at the brow, and a
    /// crown of small round curls on its surface, never over the face. <paramref name="H"/> is the hair's centre.
    /// </summary>
    private static void BuildAfro(SdfModel m, CharacterStyle s, Vector3 H, float R)
    {
        var hair = s.HairColor;
        var c = H + new Vector3(0, R * 0.4f, -R * 0.2f);
        var radii = new Vector3(R * 1.3f, R * 0.95f, R * 1.15f);
        m.Ellipsoid(c, radii, hair, HumanBones.Head, 0.03f, SurfaceMaterial.Hair);
        var curls = new List<Vector3> { new(0f, 1f, 0f), new(0f, 0.75f, 0.65f), new(0.5f, 0.7f, 0.5f), new(-0.5f, 0.7f, 0.5f) };
        // Two rings round the back and the sides, leaving the face's half-circle bare
        foreach (float y in new[] { 0.6f, 0.1f })
            foreach (float degrees in new[] { 70f, 115f, 160f, 200f, 245f, 290f })
            {
                float a = degrees * MathF.PI / 180f;
                curls.Add(new Vector3(MathF.Sin(a), y, MathF.Cos(a)));
            }
        foreach (var d in curls)
        {
            var dir = Vector3.Normalize(d);
            m.Sphere(c + dir * radii * 0.9f, R * 0.28f, hair, HumanBones.Head, 0.03f, SurfaceMaterial.Hair);
        }
    }

    /// <summary>
    /// Two plaits (plan 11 · C6) from under the ears down over the front of the shoulders to the chest: a short tube
    /// to the shoulder, then beads one after another, each tied at its end in the band's colour with a tuft below.
    /// </summary>
    private static void BuildBraids(SdfModel m, CharacterStyle s, Frame f, Vector3 H, float R)
    {
        var hair = s.HairColor;
        const SurfaceMaterial Hair = SurfaceMaterial.Hair;
        foreach (float side in new[] { 1f, -1f })
        {
            var root = H + new Vector3(side * R * 0.88f, -R * 0.42f, -R * 0.02f);
            // Far enough in front of the shoulder that the arm's blend doesn't reach it
            var shoulder = new Vector3(side * 0.175f, f.NeckY + 0.025f, 0.11f);
            var end = new Vector3(side * 0.165f, f.ChestY - 0.045f, f.TorsoD + 0.045f);
            m.Capsule(root, shoulder, 0.05f, 0.042f, hair, HumanBones.Head, 0.02f, Hair);
            const int Beads = 4;
            var along = Vector3.Normalize(end - shoulder);
            for (int i = 0; i < Beads; i++)
            {
                var at = Vector3.Lerp(shoulder, end, (i + 0.5f) / Beads);
                m.Ellipsoid(at, new Vector3(0.04f, Vector3.Distance(shoulder, end) / Beads * 0.62f, 0.034f), hair, HumanBones.Head, 0.008f, Hair, AlignY(along));
            }
            m.Sphere(end + along * 0.012f, 0.024f, s.HatBand, HumanBones.Head, 0.006f, SurfaceMaterial.Cloth);
            m.Capsule(end + along * 0.03f, end + along * 0.07f, 0.026f, 0.008f, hair, HumanBones.Head, 0.006f, Hair);
        }
    }

    /// <summary>
    /// Two bunches (plan 11 · C6): thick tails tied high at the sides of the head, standing out and curling down to
    /// the jaw, on the hair's bone so they swing, tied in the band's colour.
    /// </summary>
    private static void BuildBunches(SdfModel m, CharacterStyle s, Vector3 H, float R)
    {
        var hair = s.HairColor;
        const SurfaceMaterial Hair = SurfaceMaterial.Hair;
        foreach (float side in new[] { 1f, -1f })
        {
            var tie = H + new Vector3(side * R * 0.92f, R * 0.3f, -R * 0.15f);
            var out1 = H + new Vector3(side * R * 1.32f, R * 0.42f, -R * 0.22f);
            var tip = H + new Vector3(side * R * 1.4f, -R * 0.3f, -R * 0.16f);
            m.Capsule(tie, out1, R * 0.2f, R * 0.18f, hair, HumanBones.Hair, 0.03f, Hair);
            m.Capsule(out1, tip, R * 0.18f, R * 0.06f, hair, HumanBones.Hair, 0.03f, Hair);
            m.Sphere(tie + new Vector3(side * R * 0.08f, 0, 0), R * 0.12f, s.HatBand, HumanBones.Hair, 0.01f, SurfaceMaterial.Cloth);
        }
    }

    private static void BuildHat(SdfModel m, CharacterStyle s, Frame f)
    {
        var H = f.HeadC;
        float R = f.HeadR;
        switch (s.Hat)
        {
            case Headwear.Beret:
            {
                // A soft, flat beret worn toward the back, with a white band and a little stalk on top
                // It covers the crown of the hair entirely, so none shows through its top
                var at = H + new Vector3(0, R * 0.84f, -0.035f);
                var tilt = Pitch(-0.2f);
                m.Ellipsoid(at, new Vector3(R * 1.14f, R * 0.44f, R * 1.08f), s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                m.Torus(at + new Vector3(0, -R * 0.24f, 0.012f), R * 1.0f, 0.027f, s.HatBand, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                m.Capsule(at + new Vector3(0, R * 0.38f, -0.012f), at + new Vector3(0, R * 0.52f, -0.03f), 0.022f, 0.016f, Shade(s.HatColor, 0.86f), HumanBones.Head, 0.012f, SurfaceMaterial.Cloth);
                break;
            }
            case Headwear.Cap:
            {
                var at = H + new Vector3(0, R * 0.62f, -0.015f);
                m.Cylinder(at, R * 1.08f, R * 0.6f, R * 0.5f, s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Cloth, Pitch(-0.12f));
                // The peak comes out of the crown's front edge, over the bangs: a flat disc with a rounded edge joined into
                // the crown's foot (style guide, "Hair is sculpted in locks"), where an ellipsoid's edge thinned to a plate
                // that floated over the fringe on a bust
                var peak = m.Cylinder(H + new Vector3(0, R * 0.56f, R * 0.88f), R * 0.8f, 0.02f, 0.02f, s.HatBand, HumanBones.Head, 0.025f,
                    SurfaceMaterial.Plastic, Pitch(0.22f));
                peak.Stretch = new Vector3(1f, 1f, 0.62f / 0.8f);
                m.Sphere(at + new Vector3(0, R * 0.62f, -0.03f), 0.02f, Shade(s.HatColor, 0.88f), HumanBones.Head, 0.01f, SurfaceMaterial.Cloth);
                break;
            }
            case Headwear.Bow:
            {
                // A big ribbon on the hair at the top of the back of the head: two loops tilted up and out round a
                // knot, its face turned the way the head's surface faces there, and two short tails falling behind
                var normal = Vector3.Normalize(new Vector3(0, 0.78f, -0.62f));
                var knot = H + normal * (R * 1.22f);
                var lie = Pitch(0.9f);
                var up = Vector3.Transform(Vector3.UnitY, lie);
                foreach (float side in new[] { 1f, -1f })
                {
                    var tilt = Quaternion.Concatenate(Quaternion.CreateFromAxisAngle(Vector3.UnitZ, side * 0.35f), lie);
                    m.Ellipsoid(knot + new Vector3(side * R * 0.44f, 0, 0) + up * R * 0.1f, new Vector3(R * 0.42f, R * 0.25f, R * 0.12f),
                        s.HatColor, HumanBones.Head, 0.02f, SurfaceMaterial.Cloth, tilt);
                    m.Capsule(knot, knot + new Vector3(side * R * 0.28f, -R * 0.55f, -R * 0.42f), 0.034f, 0.024f, s.HatBand, HumanBones.Head, 0.01f, SurfaceMaterial.Cloth);
                }
                m.Ellipsoid(knot + normal * (R * 0.1f), new Vector3(R * 0.2f, R * 0.2f, R * 0.15f), s.HatBand, HumanBones.Head, 0f, SurfaceMaterial.Cloth, lie);
                break;
            }
            case Headwear.Mask:
            {
                // A hood over the crown, the sides and the back down to the jaw, the face left bare (it reaches the
                // forehead but not the eyes), and a crest in the band's colour from the brow to the nape
                var c = H + new Vector3(0, R * 0.12f, -R * 0.12f);
                var radii = new Vector3(R * 1.12f, R * 1.08f, R * 1.06f);
                m.Ellipsoid(c, radii, s.HatColor, HumanBones.Head, 0.02f, SurfaceMaterial.Cloth);
                Vector3 OnHood(float angle) => c + new Vector3(0, MathF.Cos(angle) * radii.Y, MathF.Sin(angle) * radii.Z);
                const int Steps = 7;
                for (int i = 0; i < Steps; i++)
                {
                    float a0 = 0.62f - i * (2.6f / Steps), a1 = 0.62f - (i + 1) * (2.6f / Steps);
                    m.Capsule(OnHood(a0), OnHood(a1), 0.04f, 0.04f, s.HatBand, HumanBones.Head, 0f, SurfaceMaterial.Cloth);
                }
                break;
            }
            case Headwear.Fedora:
            {
                // A cap's crown, taller and rounder, a brim all round at its foot (narrower to the front, so the eyes
                // still show from the field's camera) and a band just above the brim
                var at = H + new Vector3(0, R * 0.74f, -0.015f);
                var tilt = Pitch(-0.1f);
                m.Cylinder(at, R * 1.06f, R * 0.62f, R * 0.45f, s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                var foot = H + new Vector3(0, R * 0.2f, -0.015f);
                m.Ellipsoid(foot, new Vector3(R * 1.45f, R * 0.07f, R * 1.35f), s.HatColor, HumanBones.Head, 0.01f, SurfaceMaterial.Cloth, tilt);
                m.Torus(foot + new Vector3(0, R * 0.2f, 0), R * 1.04f, 0.026f, s.HatBand, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                break;
            }
            case Headwear.NurseCap:
            {
                // A starched band standing on the hair at the top of the head (the hair is built first and stands
                // about 0.3 off the head's centre there, so anything closer is buried), with a red cross on its front
                var at = H + new Vector3(0, R * 1.2f, R * 0.5f);
                var tilt = Pitch(-0.3f);
                m.Box(at, new Vector3(R * 0.5f, 0.07f, 0.03f), 0.028f, s.HatColor, HumanBones.Head, 0.012f, SurfaceMaterial.Cloth, tilt);
                var front = at + Vector3.Transform(new Vector3(0, 0.01f, 0.03f), tilt);
                m.Paint(m.Box(front, new Vector3(0.013f, 0.036f, 0.02f), 0f, s.HatBand, HumanBones.Head, rotation: tilt));
                m.Paint(m.Box(front, new Vector3(0.036f, 0.013f, 0.02f), 0f, s.HatBand, HumanBones.Head, rotation: tilt));
                break;
            }
            case Headwear.Visor:
            {
                // A band round the brow in the band's colour and a peak at its front in the hat's (plan 11 · C4); the
                // hair shows above it as it is
                m.Torus(H + new Vector3(0, R * 0.4f, -R * 0.02f), R * 1.13f, 0.028f, s.HatBand, HumanBones.Head, 0.005f, SurfaceMaterial.Cloth, Pitch(0.15f));
                m.Ellipsoid(H + new Vector3(0, R * 0.36f, R * 1.1f), new Vector3(R * 0.72f, 0.022f, R * 0.42f), s.HatColor, HumanBones.Head, 0.01f,
                    SurfaceMaterial.Plastic, Pitch(0.22f));
                break;
            }
            case Headwear.WideHat:
            {
                // A low round crown with a band at its foot and a wide brim all round (plan 11 · C4), the brim tipped
                // up at the front so the eyes still show from the field's camera
                var tilt = Pitch(-0.14f);
                var at = H + new Vector3(0, R * 0.72f, -0.02f);
                m.Ellipsoid(at, new Vector3(R * 1.06f, R * 0.62f, R * 1.08f), s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                var foot = H + new Vector3(0, R * 0.4f, -0.03f);
                m.Torus(foot + new Vector3(0, R * 0.06f, 0), R * 1.04f, 0.026f, s.HatBand, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                m.Ellipsoid(foot, new Vector3(R * 1.62f, R * 0.05f, R * 1.55f), s.HatColor, HumanBones.Head, 0.01f, SurfaceMaterial.Cloth, tilt);
                break;
            }
            case Headwear.FlatCap:
            {
                // A flat cap (plan 47 · WD7c): a low crown wider than the head, higher behind and drawn down over the front
                // onto a short stiff peak in the band's colour, whose edge shows under it; a button in the same colour on top
                var tilt = Pitch(0.15f);
                m.Ellipsoid(H + new Vector3(0, R * 0.76f, -R * 0.03f), new Vector3(R * 1.17f, R * 0.5f, R * 1.2f), s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                m.Ellipsoid(H + new Vector3(0, R * 0.64f, R * 0.68f), new Vector3(R * 0.9f, R * 0.22f, R * 0.64f), s.HatColor, HumanBones.Head, R * 0.2f, SurfaceMaterial.Cloth, Pitch(0.36f));
                m.Cylinder(H + new Vector3(0, R * 0.44f, R * 1.0f), R * 0.8f, 0.02f, 0.02f, s.HatBand, HumanBones.Head, 0f, SurfaceMaterial.Cloth, Pitch(0.36f))
                    .Stretch = new Vector3(1f, 1f, 0.6f / 0.8f);
                m.Ellipsoid(H + new Vector3(0, R * 1.24f, -R * 0.04f), new Vector3(0.026f, 0.014f, 0.026f), s.HatBand, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                break;
            }
            case Headwear.Cowboy:
            {
                // A tall crown creased along its top, a band at its foot and a wide brim curled up at the sides
                // (plan 11 · C3), no wider at the front than a fedora's, so the eyes still show from the field's camera
                var tilt = Pitch(-0.08f);
                var at = H + new Vector3(0, R * 0.8f, -0.015f);
                m.Cylinder(at, R * 0.98f, R * 0.52f, R * 0.4f, s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                foreach (float side in new[] { 1f, -1f })
                    m.Capsule(at + new Vector3(side * R * 0.3f, R * 0.46f, R * 0.5f), at + new Vector3(side * R * 0.3f, R * 0.46f, -R * 0.55f), 0.03f, 0.03f,
                        Shade(s.HatColor, 1.06f), HumanBones.Head, 0.02f, SurfaceMaterial.Cloth);
                var foot = H + new Vector3(0, R * 0.34f, -0.02f);
                m.Torus(foot + new Vector3(0, R * 0.08f, 0), R * 1.0f, 0.024f, s.HatBand, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                m.Ellipsoid(foot, new Vector3(R * 1.6f, R * 0.06f, R * 1.38f), s.HatColor, HumanBones.Head, 0.01f, SurfaceMaterial.Cloth, tilt);
                foreach (float side in new[] { 1f, -1f })
                    m.Capsule(foot + new Vector3(side * R * 1.38f, 0, 0), foot + new Vector3(side * R * 1.58f, R * 0.28f, 0), 0.032f, 0.03f,
                        s.HatColor, HumanBones.Head, 0.02f, SurfaceMaterial.Cloth);
                break;
            }
            case Headwear.Helmet:
            {
                // A smooth shell over the crown, its front edge above the brows (plan 11 · C2), a stripe in the band's
                // colour from front to back over its top, and a short peak over the eyes
                var at = H + new Vector3(0, R * 0.5f, -R * 0.06f);
                var tilt = Pitch(-0.12f);
                m.Ellipsoid(at, new Vector3(R * 1.2f, R * 0.8f, R * 1.28f), s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Plastic, tilt);
                m.Paint(m.Box(at + new Vector3(0, R * 0.6f, 0), new Vector3(R * 0.17f, R * 0.6f, R * 1.5f), 0f, s.HatBand, HumanBones.Head, rotation: tilt),
                    false, HumanBones.Head);
                m.Ellipsoid(H + new Vector3(0, R * 0.36f, R * 1.1f), new Vector3(R * 0.62f, 0.02f, R * 0.28f), s.HatColor, HumanBones.Head, 0.01f,
                    SurfaceMaterial.Plastic, Pitch(0.18f));
                break;
            }
            case Headwear.HardHat:
            {
                // A round crown with a ridge in the band's colour from front to back (plan 11 · C2), and a brim all round
                // its foot, no wider at the front than at the sides, so the eyes still show from the field's camera
                var at = H + new Vector3(0, R * 0.55f, -R * 0.02f);
                var radii = new Vector3(R * 1.14f, R * 0.82f, R * 1.18f);
                m.Ellipsoid(at, radii, s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Plastic);
                m.Ellipsoid(H + new Vector3(0, R * 0.3f, 0), new Vector3(R * 1.42f, R * 0.06f, R * 1.36f), s.HatColor, HumanBones.Head, 0.01f, SurfaceMaterial.Plastic);
                Vector3 OnCrown(float angle) => at + new Vector3(0, MathF.Cos(angle) * radii.Y, MathF.Sin(angle) * radii.Z);
                const int Steps = 6;
                for (int i = 0; i < Steps; i++)
                {
                    float a0 = 1.2f - i * (2.4f / Steps), a1 = 1.2f - (i + 1) * (2.4f / Steps);
                    m.Capsule(OnCrown(a0), OnCrown(a1), 0.032f, 0.032f, s.HatBand, HumanBones.Head, 0.01f, SurfaceMaterial.Plastic);
                }
                break;
            }
            case Headwear.Beanie:
            {
                // A snug knitted crown (plan 11 · C2), a rolled cuff in the band's colour at its foot and a pompom on top
                var tilt = Pitch(-0.15f);
                var at = H + new Vector3(0, R * 0.5f, -R * 0.06f);
                m.Ellipsoid(at, new Vector3(R * 1.16f, R * 0.86f, R * 1.2f), s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Cloth, tilt);
                m.Torus(H + new Vector3(0, R * 0.3f, -R * 0.04f), R * 1.1f, 0.035f, s.HatBand, HumanBones.Head, 0.005f, SurfaceMaterial.Cloth, tilt);
                m.Sphere(at + new Vector3(0, R * 0.86f, -R * 0.12f), R * 0.22f, s.HatBand, HumanBones.Head, 0.02f, SurfaceMaterial.Cloth);
                break;
            }
            case Headwear.Bandana:
            {
                // A cloth over the crown down to the brow (plan 11 · C2), knotted at the back in the band's colour with
                // two short tails that swing
                var at = H + new Vector3(0, R * 0.42f, -R * 0.08f);
                m.Ellipsoid(at, new Vector3(R * 1.14f, R * 0.86f, R * 1.18f), s.HatColor, HumanBones.Head, 0f, SurfaceMaterial.Cloth);
                var knot = H + new Vector3(0, R * 0.2f, -R * 1.2f);
                m.Sphere(knot, R * 0.17f, s.HatBand, HumanBones.Head, 0.01f, SurfaceMaterial.Cloth);
                foreach (float side in new[] { 1f, -1f })
                    m.Capsule(knot, knot + new Vector3(side * R * 0.28f, -R * 0.55f, -R * 0.25f), 0.032f, 0.02f, s.HatBand, HumanBones.Hair, 0.01f, SurfaceMaterial.Cloth);
                break;
            }
            case Headwear.Headband:
            {
                // A band round the brow over the bangs, lower at the front than at the back (plan 11 · C2), and a knot at
                // the back with two tails in the band's colour that hang and swing; the hair shows above it as it is
                var band = H + new Vector3(0, R * 0.38f, -R * 0.02f);
                m.Torus(band, R * 1.13f, 0.03f, s.HatColor, HumanBones.Head, 0.005f, SurfaceMaterial.Cloth, Pitch(0.18f));
                var knot = H + new Vector3(0, R * 0.62f, -R * 1.16f);
                m.Sphere(knot, R * 0.13f, s.HatBand, HumanBones.Head, 0.01f, SurfaceMaterial.Cloth);
                foreach (float side in new[] { 1f, -1f })
                    m.Capsule(knot, knot + new Vector3(side * R * 0.22f, -R * 0.7f, -R * 0.3f), 0.03f, 0.018f, s.HatBand, HumanBones.Hair, 0.01f, SurfaceMaterial.Cloth);
                break;
            }
        }
    }

    /// <summary>
    /// Bends the normals on the front of the head toward the face's forward direction (a little upward), the way
    /// cel-shaded characters are usually made: the face lights evenly instead of being split by the shade's edge.
    /// </summary>
    private static void SoftenFace(CharacterRig rig)
    {
        var mesh = rig.Mesh;
        var forward = Vector3.Normalize(new Vector3(0, 0.75f, 0.66f));
        var head = rig.Skeleton[HumanBones.Head].Joint;
        var skin = rig.Style.Skin;
        for (int v = 0; v < mesh.VertexCount; v++)
        {
            if (mesh.WeightOf(v, HumanBones.Head) < 0.9f || mesh.Positions[v].Y < head.Y + 0.04f) continue;
            var c = mesh.Colors[v];
            int dr = c.R - skin.R, dg = c.G - skin.G, db = c.B - skin.B;
            if (dr * dr + dg * dg + db * db > 70 * 70) continue;
            var n = mesh.Normals[v];
            float t = Math.Clamp(n.Z * 1.6f + 0.2f, 0f, 1f) * 0.85f;
            mesh.Normals[v] = Vector3.Normalize(Vector3.Lerp(n, forward, t));
        }
    }

    /// <summary>
    /// Bends the hair's normals toward those of the smooth mass it fills (a capsule from the middle of the head
    /// down the fall of the hair), as cel-shaded hair is usually made: one clean shade edge and sheen across the
    /// head instead of a blotch on every lock. The locks keep their shape in the silhouette and the outline.
    /// </summary>
    private static void SoftenHair(CharacterRig rig)
    {
        var mesh = rig.Mesh;
        var f = FrameOf(rig.Style.Build);
        var top = f.HeadC + new Vector3(0, 0.02f, -0.015f);
        float lowest = top.Y;
        for (int v = 0; v < mesh.VertexCount; v++)
            if (mesh.Materials[v] == (byte)SurfaceMaterial.Hair) lowest = Math.Min(lowest, mesh.Positions[v].Y);
        // Short hair ends round the head, which leaves a sphere; long hair hangs behind, which leaves a capsule
        float drop = Math.Max(0f, top.Y - lowest - f.HeadR * 0.6f);
        var axis = new Vector3(0, -drop, -drop * 0.25f);
        float length2 = axis.LengthSquared();
        for (int v = 0; v < mesh.VertexCount; v++)
        {
            if (mesh.Materials[v] != (byte)SurfaceMaterial.Hair) continue;
            var p = mesh.Positions[v];
            float t = length2 < 1e-6f ? 0f : Math.Clamp(Vector3.Dot(p - top, axis) / length2, 0f, 1f);
            var away = p - (top + axis * t);
            if (away.LengthSquared() < 1e-8f) continue;
            mesh.Normals[v] = Vector3.Normalize(Vector3.Lerp(mesh.Normals[v], Vector3.Normalize(away), 0.7f));
        }
    }

    /// <summary>Walks from <paramref name="from"/> along <paramref name="dir"/> to the model's surface (sphere tracing).</summary>
    internal static Vector3 SurfaceAlong(SdfModel model, Vector3 from, Vector3 dir)
    {
        var p = from;
        for (int i = 0; i < 256; i++)
        {
            float d = model.Distance(p);
            if (d < 0.0005f) break;
            p += dir * Math.Max(d * 0.9f, 0.0005f);
        }
        return p;
    }

    /// <summary>
    /// The front of the head, where the battle face is drawn: skin triangles moving only with the head, inside
    /// the face square, copied a hair's breadth out from the head and mapped onto the face texture.
    /// </summary>
    private static void ExtractFacePatch(CharacterRig rig)
    {
        var mesh = rig.Mesh;
        var face = rig.Face;
        var skin = rig.Style.Skin;
        float half = face.TextureHalfSize;
        var c = face.TextureCenter;

        bool Usable(int v)
        {
            var p = mesh.Positions[v];
            if (mesh.WeightOf(v, HumanBones.Head) < 0.97f) return false;
            if (MathF.Abs(p.X - c.X) > half || MathF.Abs(p.Y - c.Y) > half || p.Z < c.Z - 0.2f) return false;
            if (mesh.Normals[v].Z < 0.2f) return false;
            var col = mesh.Colors[v];
            // Skin, or the blush painted on it; never hair
            int dr = col.R - skin.R, dg = col.G - skin.G, db = col.B - skin.B;
            return dr * dr + dg * dg + db * db < 70 * 70;
        }

        var map = new Dictionary<int, int>();
        var indices = new List<int>();
        int Map(int v)
        {
            if (!map.TryGetValue(v, out int i))
            {
                i = map.Count;
                map[v] = i;
            }
            return i;
        }
        for (int t = 0; t < mesh.Indices.Length; t += 3)
        {
            int a = mesh.Indices[t], b = mesh.Indices[t + 1], d = mesh.Indices[t + 2];
            if (!Usable(a) || !Usable(b) || !Usable(d)) continue;
            indices.Add(Map(a));
            indices.Add(Map(b));
            indices.Add(Map(d));
        }

        int n = map.Count;
        var patch = new SdfMesh
        {
            Positions = new Vector3[n], Normals = new Vector3[n], Colors = new Color[n], Materials = new byte[n],
            BoneIndices = new byte[n * 4], BoneWeights = new float[n * 4], Indices = indices.ToArray()
        };
        var uvs = new Vector2[n];
        foreach (var (src, dst) in map)
        {
            var nrm = mesh.Normals[src];
            patch.Positions[dst] = mesh.Positions[src] + nrm * 0.0025f;
            patch.Normals[dst] = nrm;
            patch.Colors[dst] = Color.White;
            patch.Materials[dst] = (byte)SurfaceMaterial.Skin;
            patch.BoneIndices[dst * 4] = HumanBones.Head;
            patch.BoneWeights[dst * 4] = 1f;
            var p = mesh.Positions[src];
            uvs[dst] = new Vector2(0.5f + (p.X - c.X) / (2f * half), 0.5f - (p.Y - c.Y) / (2f * half));
        }
        rig.FacePatch = patch;
        rig.FaceUVs = uvs;
    }

    // ------------------------------------------------------------------ props

    private static void BuildBriefcase(CharacterRig rig, SdfModel m)
    {
        rig.Scale = 1f;
        rig.Skeleton.Add("root", -1, Vector3.Zero);
        var leather = new Color(170, 112, 64, 255);
        var gold = new Color(250, 210, 80, 255);
        m.Box(new Vector3(0, 0.18f, 0), new Vector3(0.27f, 0.16f, 0.1f), 0.035f, leather, 0, 0f, SurfaceMaterial.Leather);
        m.Torus(new Vector3(0, 0.375f, 0), 0.07f, 0.02f, Shade(leather, 0.75f), 0, 0.012f, SurfaceMaterial.Leather, Quaternion.CreateFromAxisAngle(Vector3.UnitX, MathF.PI / 2f));
        foreach (float x in new[] { -0.14f, 0.14f })
            m.Box(new Vector3(x, 0.235f, 0.1f), new Vector3(0.03f, 0.026f, 0.012f), 0.008f, gold, 0, 0.004f, SurfaceMaterial.Metal);
        // The lid's seam and a darker base
        m.Paint(m.Box(new Vector3(0, 0.215f, 0), new Vector3(0.4f, 0.008f, 0.2f), 0f, Shade(leather, 0.68f), 0));
        m.Paint(m.Box(new Vector3(0, 0.0f, 0), new Vector3(0.4f, 0.03f, 0.2f), 0f, Shade(leather, 0.8f), 0));
    }

    private static void BuildRift(CharacterRig rig, SdfModel m)
    {
        // A tear in the world: a dark core glowing red at its heart, ringed by two slowly turning bands of light
        rig.Scale = 1f;
        int root = rig.Skeleton.Add("root", -1, Vector3.Zero);
        int core = rig.Skeleton.Add("core", root, new Vector3(0, 0.9f, 0));
        int ringA = rig.Skeleton.Add("ringA", core, new Vector3(0, 0.9f, 0));
        int ringB = rig.Skeleton.Add("ringB", core, new Vector3(0, 0.9f, 0));
        var c = new Vector3(0, 0.9f, 0);
        m.Ellipsoid(c, new Vector3(0.3f, 0.46f, 0.3f), new Color(30, 12, 44, 255), core, 0f, SurfaceMaterial.Default);
        m.Ellipsoid(c + new Vector3(0, 0.12f, 0), new Vector3(0.22f, 0.3f, 0.22f), new Color(96, 36, 132, 255), core, 0.12f, SurfaceMaterial.Default);
        m.Paint(m.Ellipsoid(c + new Vector3(0, 0, 0.2f), new Vector3(0.14f, 0.24f, 0.2f), new Color(220, 56, 90, 255), core), true).Material = SurfaceMaterial.Glow;
        m.Torus(c, 0.46f, 0.035f, new Color(210, 60, 90, 255), ringA, 0f, SurfaceMaterial.Glow, Quaternion.CreateFromAxisAngle(Vector3.UnitX, 0.9f));
        m.Torus(c, 0.56f, 0.026f, new Color(150, 90, 210, 255), ringB, 0f, SurfaceMaterial.Glow, Quaternion.CreateFromAxisAngle(Vector3.UnitZ, 1.1f));
    }
}
