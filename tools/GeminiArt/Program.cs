using System.Net;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;

// Concept art for the sculpting sessions, drawn by Gemini from the proposals' written briefs.
//   dotnet run --project tools/GeminiArt -- list
//   dotnet run --project tools/GeminiArt -- prompt <name>
//   dotnet run --project tools/GeminiArt -- missing [--set carpathia]     what generate would draw, and pictures no brief names
//   dotnet run --project tools/GeminiArt -- generate [--set kanto|johto|hoenn|sinnoh|megas|carpathia] [--model <id>] [--size 1K|2K]
//                                                   [--force] [--delay <ms>] [--limit <n>] [name ...]
//   dotnet run --project tools/GeminiArt -- views [--set kanto|...] [--single] [--out <dir>] [--force] [--limit <n>] [name ...]
//       a creature's own picture sent back with the request to show the same creature as a 3D game model from three
//       sides (a front three-quarter view, a side view, a three-quarter view from behind) on one wide sheet,
//       docs/art/reference/gemini/<set>/views/<No>-<Name>.jpg; --single asks for one square render from the front
//       three-quarter (<set>/views/<No>-<Name>-front.jpg). A sculptor's second reference: what the back holds.
//   dotnet run --project tools/GeminiArt -- shiny --set carpathia [--force] [--limit <n>] [name ...]
//       a creature's own picture sent back to be recoloured as its shiny form, Gemini choosing the palette; a later stage
//       is also shown the shiny of the stage before it. <set>/shiny/<No>-<Name>.jpg, the same drawing in other colours:
//       tools/BlenderAnim/blender/shinytable.py reads what each colour of the model becomes off the two.
// The key is read from the GEMINI_API_KEY environment variable and never written anywhere.
// Pictures go to docs/art/reference/gemini/<set>/: references for the sculptors, not game art, not shipped.
// A brief that evolves from another brief of its set (the other's "- **Evolution**: into <Name>") is sent the other's
// picture beside its words, so a line reads as one design: the first stage is drawn first, and a later stage waits for it.

return await Cli.Run(args);

static class Cli
{
    const string DefaultModel = "gemini-nano-banana-2.1";
    const string Endpoint = "https://generativelanguage.googleapis.com/v1beta/interactions";

    public static async Task<int> Run(string[] args)
    {
        if (args.Length == 0 || args[0] is "-h" or "--help")
        {
            Console.WriteLine("usage: GeminiArt list | missing [--set s] | prompt <name> | generate [--set s] [--model id] [--size 1K] [--force] [--delay ms] [--limit n] [name ...]");
            return args.Length == 0 ? 2 : 0;
        }

        string root = FindRoot();
        var all = Briefs.ReadAll(root);
        string verb = args[0];
        var rest = args.Skip(1).ToList();

        string? set = Take(rest, "--set");
        string model = Take(rest, "--model") ?? Environment.GetEnvironmentVariable("GEMINI_IMAGE_MODEL") ?? DefaultModel;
        string size = Take(rest, "--size") ?? "1K";
        int delay = int.TryParse(Take(rest, "--delay"), out var d) ? d : 1500;
        int limit = int.TryParse(Take(rest, "--limit"), out var l) ? l : int.MaxValue;
        bool force = Flag(rest, "--force");
        string? outDir = Take(rest, "--out");
        bool single = Flag(rest, "--single");

        var chosen = all.Where(b => set == null || b.Set == set)
                        .Where(b => rest.Count == 0 || rest.Any(n => b.Name.Equals(n, StringComparison.OrdinalIgnoreCase)
                                                                 || b.Slug.Equals(n, StringComparison.OrdinalIgnoreCase)))
                        .ToList();

        switch (verb)
        {
            case "list":
                foreach (var g in all.GroupBy(b => b.Set))
                    Console.WriteLine($"{g.Key,-8} {g.Count()} briefs");
                Console.WriteLine($"{all.Count} in all");
                return 0;

            // What generate would draw (briefs with no picture) and pictures no brief names any more: nothing is drawn or moved.
            case "missing":
            {
                foreach (var g in chosen.GroupBy(b => b.Set))
                {
                    string dir = Path.Combine(root, "docs", "art", "reference", "gemini", g.Key);
                    var drawn = Directory.Exists(dir)
                        ? Directory.GetFiles(dir, "*.jpg").Select(Path.GetFileNameWithoutExtension).ToHashSet(StringComparer.OrdinalIgnoreCase)
                        : new HashSet<string?>(StringComparer.OrdinalIgnoreCase);
                    var wanted = g.Where(b => !drawn.Contains(b.Slug)).ToList();
                    var orphans = drawn.Where(s => g.All(b => !b.Slug.Equals(s, StringComparison.OrdinalIgnoreCase))).OrderBy(s => s).ToList();
                    Console.WriteLine($"{g.Key}: {g.Count()} briefs, {g.Count() - wanted.Count} drawn, {wanted.Count} to draw, {orphans.Count} pictures no brief names");
                    foreach (var b in wanted) Console.WriteLine($"  to draw  {b.Slug}" + (b.From != null ? $"  (from {b.From})" : ""));
                    foreach (var o in orphans) Console.WriteLine($"  orphan   {o}.jpg");
                }
                return 0;
            }

            case "prompt":
                if (chosen.Count == 0) { Console.Error.WriteLine("no brief by that name"); return 2; }
                foreach (var b in chosen.Take(3)) Console.WriteLine((b.IsMegaDynamax ? b.Prompt(false) : b.Prompt(b.From != null, b.IsRegionalForm)) + "\n");
                return 0;

            case "fetch-official":
                return await FetchOfficial(root, chosen.Where(b => b.IsMegaDynamax).ToList(), delay);

            case "generate":
                return await Generate(root, all, chosen, model, size, delay, limit, force);

            case "views":
                return await Views(root, chosen, model, size, delay, limit, force, outDir, single);

            case "shiny":
                return await Shiny(root, all, chosen, model, size, delay, limit, force);

            default:
                Console.Error.WriteLine($"unknown command {verb}");
                return 2;
        }
    }

    static async Task<int> Generate(string root, List<Brief> all, List<Brief> chosen, string model, string size, int delay, int limit, bool force)
    {
        string? key = Environment.GetEnvironmentVariable("GEMINI_API_KEY");
        if (string.IsNullOrWhiteSpace(key))
        {
            Console.Error.WriteLine("set GEMINI_API_KEY first (the key is only read from the environment).");
            return 2;
        }
        if (chosen.Count == 0) { Console.Error.WriteLine("nothing matches."); return 2; }

        using var http = new HttpClient { Timeout = TimeSpan.FromMinutes(3) };
        http.DefaultRequestHeaders.Add("x-goog-api-key", key);

        int made = 0, skipped = 0, failed = 0, waiting = 0;
        foreach (var b in chosen)
        {
            if (made >= limit) break;
            string dir = Path.Combine(root, "docs", "art", "reference", "gemini", b.Set);
            Directory.CreateDirectory(dir);
            string path = Path.Combine(dir, b.Slug + ".jpg");
            if (File.Exists(path) && !force) { skipped++; continue; }

            Console.Write($"{b.Set}/{b.Slug} ... ");
            // A Mega Dynamax of one of our own Megas is shown that Mega's picture, when it has one: the base design to scale up.
            byte[]? baseImage = null;
            if (b.IsMegaDynamax)
            {
                string basePath = Path.Combine(root, "docs", "art", "reference", "gemini", "megas", Briefs.SlugOf(b.BaseMega) + ".jpg");
                if (File.Exists(basePath)) baseImage = await File.ReadAllBytesAsync(basePath);
                else if (File.Exists(OfficialPath(root, b))) baseImage = await File.ReadAllBytesAsync(OfficialPath(root, b));
            }
            // A Carpathian form is shown the official picture of the species it is a form of (fetched once into
            // the git-ignored cache, never committed or shipped), so it keeps that species' body.
            byte[]? original = null;
            if (b.IsRegionalForm)
            {
                original = await FetchOriginal(root, b);
                if (original == null)
                {
                    Console.WriteLine($"no picture of {b.Original} could be fetched; not drawn");
                    failed++;
                    continue;
                }
            }
            // A later stage of a line is drawn from the stage before it, which must be drawn first.
            byte[]? before = null;
            if (b.From != null)
            {
                var forebear = Briefs.Before(all, b);
                string fromPath = Path.Combine(dir, (forebear?.Slug ?? Briefs.SlugOf(b.From)) + ".jpg");
                if (!File.Exists(fromPath))
                {
                    Console.WriteLine($"waits for {b.From}'s picture (generate it first)");
                    waiting++;
                    continue;
                }
                before = await File.ReadAllBytesAsync(fromPath);
            }
            var images = new List<byte[]>();
            if (baseImage != null) images.Add(baseImage);
            if (original != null) images.Add(original);
            if (before != null) images.Add(before);
            string prompt = b.IsMegaDynamax ? b.Prompt(baseImage != null) : b.Prompt(before != null, original != null);
            var result = await Ask(http, model, size, prompt, dir, images);
            if (result.Bytes == null)
            {
                Console.WriteLine("FAILED: " + result.Error);
                failed++;
                if (result.Fatal) return 1;
            }
            else
            {
                await File.WriteAllBytesAsync(path, result.Bytes);
                Console.WriteLine($"{result.Bytes.Length / 1024} KB");
                made++;
            }
            await Task.Delay(delay);
        }
        Console.WriteLine($"made {made}, kept {skipped}, failed {failed}" + (waiting > 0 ? $", waiting for the stage before {waiting}" : ""));
        return failed == 0 ? 0 : 1;
    }

    /// <summary>
    /// A creature's own picture shown again as a 3D model from three sides (or, single, once from the front
    /// three-quarter): the picture is one view, and a sculptor has to build the back too.
    /// </summary>
    static async Task<int> Views(string root, List<Brief> chosen, string model, string size, int delay, int limit, bool force, string? outDir, bool single)
    {
        string? key = Environment.GetEnvironmentVariable("GEMINI_API_KEY");
        if (string.IsNullOrWhiteSpace(key))
        {
            Console.Error.WriteLine("set GEMINI_API_KEY first (the key is only read from the environment).");
            return 2;
        }
        if (chosen.Count == 0) { Console.Error.WriteLine("nothing matches."); return 2; }

        using var http = new HttpClient { Timeout = TimeSpan.FromMinutes(4) };
        http.DefaultRequestHeaders.Add("x-goog-api-key", key);

        int made = 0, skipped = 0, failed = 0, undrawn = 0;
        foreach (var b in chosen)
        {
            if (made >= limit) break;
            string drawn = Path.Combine(root, "docs", "art", "reference", "gemini", b.Set, b.Slug + ".jpg");
            if (!File.Exists(drawn)) { undrawn++; continue; }
            string dir = outDir != null ? Path.Combine(Path.GetFullPath(outDir), b.Set) : Path.Combine(root, "docs", "art", "reference", "gemini", b.Set, "views");
            Directory.CreateDirectory(dir);
            string path = Path.Combine(dir, b.Slug + (single ? "-front" : "") + ".jpg");
            if (File.Exists(path) && !force) { skipped++; continue; }

            Console.Write($"{b.Set}/{b.Slug} {(single ? "front" : "views")} ... ");
            var result = await Ask(http, model, size, b.ViewsPrompt(single), dir, new[] { await File.ReadAllBytesAsync(drawn) }, single ? "1:1" : "16:9");
            if (result.Bytes == null)
            {
                Console.WriteLine("FAILED: " + result.Error);
                failed++;
                if (result.Fatal) return 1;
            }
            else
            {
                await File.WriteAllBytesAsync(path, result.Bytes);
                Console.WriteLine($"{result.Bytes.Length / 1024} KB");
                made++;
            }
            await Task.Delay(delay);
        }
        Console.WriteLine($"made {made}, kept {skipped}, failed {failed}" + (undrawn > 0 ? $", with no picture to start from {undrawn}" : ""));
        return failed == 0 ? 0 : 1;
    }

    /// <summary>A creature's own picture recoloured as its shiny form, the stages of a line in their order.</summary>
    static async Task<int> Shiny(string root, List<Brief> all, List<Brief> chosen, string model, string size, int delay, int limit, bool force)
    {
        string? key = Environment.GetEnvironmentVariable("GEMINI_API_KEY");
        if (string.IsNullOrWhiteSpace(key))
        {
            Console.Error.WriteLine("set GEMINI_API_KEY first (the key is only read from the environment).");
            return 2;
        }
        if (chosen.Count == 0) { Console.Error.WriteLine("nothing matches."); return 2; }

        using var http = new HttpClient { Timeout = TimeSpan.FromMinutes(4) };
        http.DefaultRequestHeaders.Add("x-goog-api-key", key);

        int made = 0, skipped = 0, failed = 0, undrawn = 0;
        foreach (var b in chosen)
        {
            if (made >= limit) break;
            string set = Path.Combine(root, "docs", "art", "reference", "gemini", b.Set), dir = Path.Combine(set, "shiny");
            string drawn = Path.Combine(set, b.Slug + ".jpg"), path = Path.Combine(dir, b.Slug + ".jpg");
            if (!File.Exists(drawn)) { undrawn++; continue; }
            if (File.Exists(path) && !force) { skipped++; continue; }
            Directory.CreateDirectory(dir);

            var images = new List<byte[]> { await File.ReadAllBytesAsync(drawn) };
            string? before = b.From == null ? null : Path.Combine(dir, (Briefs.Before(all, b)?.Slug ?? Briefs.SlugOf(b.From)) + ".jpg");
            if (before != null && File.Exists(before)) images.Add(await File.ReadAllBytesAsync(before));
            // One of ours that evolves from a Pokémon of the games is shown that Pokémon's own shiny (the references
            // outside the repository, never committed)
            else if (ForebearShiny(root, b) is { } official) images.Add(await File.ReadAllBytesAsync(official));
            Console.Write($"{b.Set}/{b.Slug} shiny{(images.Count > 1 ? " with its family" : "")} ... ");
            var result = await Ask(http, model, size, b.ShinyPrompt(images.Count > 1), dir, images);
            if (result.Bytes == null)
            {
                Console.WriteLine("FAILED: " + result.Error);
                failed++;
                if (result.Fatal) return 1;
            }
            else
            {
                await File.WriteAllBytesAsync(path, result.Bytes);
                Console.WriteLine($"{result.Bytes.Length / 1024} KB");
                made++;
            }
            await Task.Delay(delay);
        }
        Console.WriteLine($"made {made}, kept {skipped}, failed {failed}" + (undrawn > 0 ? $", with no picture to start from {undrawn}" : ""));
        return failed == 0 ? 0 : 1;
    }

    /// <summary>
    /// The shiny picture of the Pokémon one of ours evolves from, by our number (2000 and the species', or a region's
    /// block and the species' for one that evolves from a regional form), or null.
    /// </summary>
    static string? ForebearShiny(string root, Brief b)
    {
        if (b.Set == "carpathia" || !int.TryParse(b.Slug.Split('-')[0], out int number) || number < 2000) return null;
        int cut = root.Replace('\\', '/').IndexOf("/.claude/worktrees/", StringComparison.Ordinal);
        string refs = Environment.GetEnvironmentVariable("REFERENCES") ?? Path.Combine(cut >= 0 ? root[..cut] : root, "..", "references");
        string id = (number - 2000).ToString();
        if (number >= 4000)
        {
            string region = (number / 1000) switch { 4 => "Alola", 5 => "Galar", 6 => "Hisui", _ => "Paldea" };
            string plain = Path.Combine(refs, "pokemon");
            string? species = Directory.Exists(plain) ? Directory.GetFiles(plain, $"{number % 1000}_*_3d.png").Select(f => Path.GetFileName(f).Split('_')[1]).OrderBy(n => n.Length).FirstOrDefault() : null;
            string? form = species == null ? null : Directory.GetFiles(plain, $"*_{species}-{region}*_3d.png").Select(Path.GetFileName).FirstOrDefault();
            if (form == null) return null;
            id = form.Split('_')[0];
        }
        string path = Path.Combine(refs, "shiny", id + ".png");
        return File.Exists(path) ? path : null;
    }

    record Reply(byte[]? Bytes, string? Error, bool Fatal);

    static async Task<Reply> Ask(HttpClient http, string model, string size, string prompt, string dumpDir, IReadOnlyList<byte[]> images, string aspect = "1:1")
    {
        var input = new List<object> { new { type = "text", text = prompt } };
        foreach (var image in images)
            input.Add(new { type = "image", data = Convert.ToBase64String(image), mime_type = image[0] == 0x89 ? "image/png" : "image/jpeg" });
        var body = JsonSerializer.Serialize(new
        {
            model,
            input,
            response_format = new { type = "image", mime_type = "image/jpeg", aspect_ratio = aspect, image_size = size },
        });

        for (int attempt = 1; attempt <= 4; attempt++)
        {
            HttpResponseMessage resp;
            try
            {
                resp = await http.PostAsync(Endpoint, new StringContent(body, Encoding.UTF8, "application/json"));
            }
            catch (Exception e) when (e is HttpRequestException or TaskCanceledException)
            {
                if (attempt == 4) return new(null, e.Message, false);
                await Task.Delay(2000 * attempt);
                continue;
            }

            string text = await resp.Content.ReadAsStringAsync();
            if (resp.IsSuccessStatusCode)
            {
                var png = FindImage(text);
                if (png != null) return new(png, null, false);
                // The response shape is not the one this tool expects: keep it (images cut short) to be read.
                string dump = Path.Combine(dumpDir, "_last_response.json");
                File.WriteAllText(dump, Regex.Replace(text, "[A-Za-z0-9+/=]{200,}", "<base64>"));
                return new(null, $"no image in the reply (shape kept in {dump}); the model may have answered in words, or refused the brief", false);
            }

            int code = (int)resp.StatusCode;
            // The content filter's refusal is one picture's (and not the same every time: a picture refused once was
            // drawn the time before), so the run goes on to the next; any other 400 is a request this tool built wrong
            if (code == 400 && text.Contains("prohibited_content", StringComparison.Ordinal))
                return new(null, $"HTTP {code}: {Trim(text)}", false);
            if (code is 400 or 401 or 403 or 404)
                return new(null, $"HTTP {code}: {Trim(text)}", Fatal: true);
            if (attempt == 4) return new(null, $"HTTP {code}: {Trim(text)}", false);
            await Task.Delay(code == 429 ? 15000 * attempt : 3000 * attempt);
        }
        return new(null, "gave up", false);
    }

    // The Interactions API's reply carries the picture as base64 beside an image mime type; whichever field names
    // it uses (data, inlineData.data, inline_data.data), the first long base64 string with an image sibling is the picture.
    static byte[]? FindImage(string json)
    {
        using var doc = JsonDocument.Parse(json);
        return Walk(doc.RootElement);

        static byte[]? Walk(JsonElement e)
        {
            if (e.ValueKind == JsonValueKind.Object)
            {
                foreach (var p in e.EnumerateObject())
                {
                    if (p.Name == "data" && p.Value.ValueKind == JsonValueKind.String && p.Value.GetString()!.Length > 1000)
                    {
                        string mime = "";
                        foreach (var q in e.EnumerateObject())
                            if (q.Name is "mime_type" or "mimeType" && q.Value.ValueKind == JsonValueKind.String) mime = q.Value.GetString()!;
                        if (mime.StartsWith("image/") || mime == "")
                        {
                            try { return Convert.FromBase64String(p.Value.GetString()!); } catch (FormatException) { }
                        }
                    }
                    var inner = Walk(p.Value);
                    if (inner != null) return inner;
                }
            }
            else if (e.ValueKind == JsonValueKind.Array)
            {
                foreach (var x in e.EnumerateArray())
                {
                    var inner = Walk(x);
                    if (inner != null) return inner;
                }
            }
            return null;
        }
    }

    static string Trim(string s) => s.Length > 400 ? s[..400] + "..." : s;

    // The official picture of a Mega Dynamax's base Mega, kept in a git-ignored cache (never committed, never shipped):
    // it is only handed to Gemini as the design to scale up. "Venusaur-Mega-Mmax" -> "venusaur-mega".
    static string OfficialPath(string root, Brief b) =>
        Path.Combine(root, "tools", "GeminiArt", ".cache", "official", b.Form.Replace("-Mmax", "").ToLowerInvariant() + ".jpg");

    // The official picture of the species a Carpathian form is a form of, in the same git-ignored cache.
    static async Task<byte[]?> FetchOriginal(string root, Brief b)
    {
        string slug = Regex.Replace(b.Original.ToLowerInvariant(), "[^a-z0-9]+", "-").Trim('-');
        string path = Path.Combine(root, "tools", "GeminiArt", ".cache", "official", slug + ".jpg");
        if (File.Exists(path)) return await File.ReadAllBytesAsync(path);
        using var http = new HttpClient { Timeout = TimeSpan.FromMinutes(1) };
        http.DefaultRequestHeaders.UserAgent.ParseAdd("Mozilla/5.0");
        try
        {
            var resp = await http.GetAsync($"https://img.pokemondb.net/artwork/large/{slug}.jpg");
            var bytes = resp.IsSuccessStatusCode ? await resp.Content.ReadAsByteArrayAsync() : null;
            if (bytes == null || bytes.Length < 2000 || bytes[0] != 0xFF || bytes[1] != 0xD8) return null;
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            await File.WriteAllBytesAsync(path, bytes);
            return bytes;
        }
        catch (HttpRequestException) { return null; }
    }

    static async Task<int> FetchOfficial(string root, List<Brief> chosen, int delay)
    {
        using var http = new HttpClient { Timeout = TimeSpan.FromMinutes(1) };
        http.DefaultRequestHeaders.UserAgent.ParseAdd("Mozilla/5.0");
        int got = 0, had = 0, missing = 0;
        foreach (var b in chosen)
        {
            string path = OfficialPath(root, b);
            string slug = Path.GetFileNameWithoutExtension(path);
            // Our own Megas have a picture in megas/ already; nothing official exists for them.
            if (File.Exists(Path.Combine(root, "docs", "art", "reference", "gemini", "megas", Briefs.SlugOf(b.BaseMega) + ".jpg"))) { had++; continue; }
            if (File.Exists(path)) { had++; continue; }
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            try
            {
                var resp = await http.GetAsync($"https://img.pokemondb.net/artwork/large/{slug}.jpg");
                var bytes = resp.IsSuccessStatusCode ? await resp.Content.ReadAsByteArrayAsync() : null;
                // A JPEG starts FF D8; anything else (an error page) is not a picture.
                if (bytes == null || bytes.Length < 2000 || bytes[0] != 0xFF || bytes[1] != 0xD8)
                {
                    Console.WriteLine($"{slug}: none ({(int)resp.StatusCode})");
                    missing++;
                }
                else
                {
                    await File.WriteAllBytesAsync(path, bytes);
                    Console.WriteLine($"{slug}: {bytes.Length / 1024} KB");
                    got++;
                }
            }
            catch (HttpRequestException e) { Console.WriteLine($"{slug}: {e.Message}"); missing++; }
            await Task.Delay(delay);
        }
        Console.WriteLine($"fetched {got}, had {had}, none {missing}");
        return 0;
    }

    static string? Take(List<string> a, string flag)
    {
        int i = a.IndexOf(flag);
        if (i < 0 || i + 1 >= a.Count) return null;
        string v = a[i + 1];
        a.RemoveRange(i, 2);
        return v;
    }

    static bool Flag(List<string> a, string flag) => a.Remove(flag);

    static string FindRoot()
    {
        for (var d = new DirectoryInfo(Directory.GetCurrentDirectory()); d != null; d = d.Parent)
            if (File.Exists(Path.Combine(d.FullName, "PokemonPlatinum.sln"))) return d.FullName;
        throw new InvalidOperationException("run this from inside the repository");
    }
}

record Brief(string Set, string Name, string Slug, string Typing, string Category, string Look, string Size, string Form = "")
{
    /// <summary>The brief of the same set this one evolves from, when that brief names it ("- **Evolution**: into …").</summary>
    public string? From { get; set; }

    /// <summary>What this brief evolves into, read from its own Evolution line.</summary>
    public string? Into { get; init; }

    // A Carpathian form of a species of the games keeps that species' body; everything else is a design of ours.
    public bool IsRegionalForm => Set == "carpathia" && Name.StartsWith("Carpathian ", StringComparison.Ordinal);

    /// <summary>The species of the games a Carpathian form is a form of: "Carpathian Loudred" is Loudred.</summary>
    public string Original => IsRegionalForm ? Name["Carpathian ".Length..] : Name;

    // One prompt for every creature, so the sheet reads as one set of references.
    public bool IsMegaDynamax => Name.StartsWith("Mega Dynamax ", StringComparison.OrdinalIgnoreCase);

    // "Mega Dynamax Charizard X" grows from "Mega Charizard X".
    public string BaseMega => "Mega " + Name["Mega Dynamax ".Length..];

    public string Prompt(bool baseAttached = false) => Prompt(baseAttached, false);

    /// <summary>
    /// What is asked of a creature's own picture for a sculptor's second reference: the same creature as a 3D game
    /// model, from three sides on one sheet, or (single) once from the front three-quarter.
    /// </summary>
    public string ViewsPrompt(bool single)
    {
        var sb = new StringBuilder();
        sb.AppendLine("The attached picture is the 2D concept drawing of one original fictional creature for a monster-collecting video game. Make a reference for the 3D sculptor who will model it: show this exact same creature as a finished 3D game model, rendered as a modern creature-collecting game renders its creatures: smooth, simple, rounded shapes, clean flat colours with soft shading, matte surfaces, no drawn outlines.");
        sb.AppendLine("Keep the design exactly: the same body, proportions, face, markings and colours as the drawing, every feature in its place. Add nothing and leave nothing out. It is the same creature, only turned and rendered in 3D.");
        if (single)
            sb.AppendLine("Show it once, whole, in a front three-quarter view, standing in a neutral rest pose, centred on a plain light grey background with enough room round it.");
        else
        {
            sb.AppendLine("Show three views of the same model side by side on one wide sheet, on a plain light grey background, the same size in each, each whole with room round it: on the left a front three-quarter view; in the middle a straight side view; on the right a three-quarter view from behind, which shows its back, the back of its head and its tail.");
            sb.AppendLine("The back view must be the same creature seen from behind: carry its markings and colours round the body, and show what the drawing implies is there (the tail, a shell, a mane, wings, a pack).");
        }
        sb.AppendLine("A neutral rest pose in every view: every foot on the ground (a creature that flies or floats hangs level), the body level, limbs relaxed, the mouth closed unless the design needs it open. No ground, no cast scenery, no effects, no motion lines, no text, no labels, no arrows, no frame.");
        sb.AppendLine();
        sb.AppendLine($"Name (do not write it in the picture): {Name}");
        if (Size.Length > 0) sb.AppendLine($"Real-world size: {Size}");
        sb.AppendLine("The written brief the drawing was made from, to settle what a part is where the drawing is unclear:");
        sb.AppendLine(Look);
        return sb.ToString();
    }

    public string ShinyPrompt(bool family)
    {
        var sb = new StringBuilder();
        sb.AppendLine("The first picture is a creature of a monster-catching role-playing game. Draw its SHINY form: the rare alternate colouring such games give one creature in thousands, as in Pokemon.");
        sb.AppendLine();
        sb.AppendLine("Think first, as the game's art director would, about which colours this creature should have: what it is, what it is made of, its type and its character. A good shiny is recognised as special at a glance, looks natural and beautiful on this body, keeps a clear relation of light and dark parts, and often tells a small story (another season, another metal or stone, another time of day, another animal's coat). Choose a palette of your own for it: change the main colour of the body clearly, choose what the secondary parts, the markings, the glowing parts and the eyes become to go with it, and leave a part as it is where that serves the design. Avoid a plain hue shift of everything, muddy or neon colours, and all-gold unless it truly suits it.");
        if (family) sb.AppendLine("The second picture is the shiny form of the creature it evolves from. Shinies of one family belong together: let this one's palette grow out of that one's, without copying it blindly.");
        // Left to itself the model paints every other creature midnight blue
        else sb.AppendLine("This Pokedex already has many shinies in midnight blue, navy, violet, indigo and ice blue, often with gold or cyan marks: do not use any of these as the body's main colour. Look further: the whole range of nature, minerals, metals, porcelain, folk costume, fruit, birds and insects is open (leaf and jade greens, teal, rose, coral, crimson, wine, copper, ochre, cream, pearl, silver, chalk white, soot black, olive, turquoise, plum, sand).");
        sb.AppendLine();
        sb.AppendLine("Then give the SAME PICTURE recoloured, and nothing else: exactly the same drawing, line for line, the same pose, size, place in the frame, shading and plain white background. Do not move, add, remove or redraw anything, and add no sparkles, text, frame or shadow.");
        sb.AppendLine();
        sb.AppendLine($"About the creature: {Category}, {Typing} type. {Look}");
        return sb.ToString();
    }

    // The pictures go in this order: the original species' (a Carpathian form), then the stage before (a later stage).
    public string Prompt(bool fromAttached, bool originalAttached)
    {
        if (IsMegaDynamax) return MegaDynamaxPrompt(fromAttached);
        bool baseAttached = fromAttached;
        var sb = new StringBuilder();
        sb.AppendLine("Concept art for a 3D sculptor: one original fictional creature for a monster-collecting video game, drawn as a character design reference.");
        sb.AppendLine("Show the whole body in a clean three-quarter view, standing on nothing, centred on a plain white background, with enough room round it. Clean dark outlines, flat colours with one soft shade and one highlight, readable silhouette. No text, no labels, no logo, no border, no second creature, no scenery.");
        if (IsRegionalForm)
            sb.AppendLine($"This is a regional variant of the existing Pokémon {Original}: keep that Pokémon's body, proportions and silhouette recognisable, and change only what the brief says.");
        if (originalAttached)
            sb.AppendLine($"The first attached picture is the original {Original}: draw this same creature with the same body, pose language and proportions, changed into its regional variant as the brief says (its colours, materials and decorations), as a new drawing in this sheet's style.");
        else
            sb.AppendLine("This is a new, original design. It must not copy or imitate any existing Pokémon or other franchise character.");
        if (baseAttached && From != null)
            sb.AppendLine($"The {(originalAttached ? "second" : "attached")} picture is {From}, the stage this creature evolves from. Keep its colour palette, markings and design language so the two read clearly as one evolutionary line, and grow it into this later stage as the brief says; do not copy the picture as it is.");
        sb.AppendLine();
        sb.AppendLine($"Name (do not write it in the picture): {Name}");
        if (Typing.Length > 0) sb.AppendLine($"Elemental typing, for mood and palette: {Typing}");
        if (Category.Length > 0) sb.AppendLine($"Category: {Category}");
        if (Size.Length > 0) sb.AppendLine($"Real-world size: {Size}");
        sb.AppendLine("Design brief:");
        sb.AppendLine(Look);
        return sb.ToString();
    }

    // A Mega Dynamax is the giant (Dynamax) state of a Mega-Evolved creature, so the base Mega is named and kept true to.
    string MegaDynamaxPrompt(bool baseAttached)
    {
        var sb = new StringBuilder();
        sb.AppendLine("Concept art for a 3D sculptor: the giant Dynamax form of a Mega-Evolved creature from a monster-collecting video game, drawn as a character design reference.");
        sb.AppendLine($"The base creature is {BaseMega}. It has Mega Evolved and then Dynamaxed, so this picture is {Name}: the same Mega-Evolved creature made colossal, as in the games' Dynamax battles, with the same design, colours and markings as {BaseMega}, only grown to titanic size and given the changes in the brief below.");
        if (baseAttached)
            sb.AppendLine($"The attached picture is {BaseMega} at its normal size: keep its design, proportions and colours, and apply the brief to it.");
        sb.AppendLine("Show the whole body in a three-quarter view seen from slightly below, so it reads as a towering giant, centred on a plain white background with enough room round it. A swirl of red and violet Dynamax energy and cloud rises round its feet and the edges of its body, and nothing else; the creature itself is the subject. Clean dark outlines, flat colours with one soft shade and one highlight, readable silhouette. No text, no labels, no logo, no border, no second creature, no scenery.");
        sb.AppendLine();
        sb.AppendLine($"Name (do not write it in the picture): {Name}");
        if (Typing.Length > 0) sb.AppendLine($"Elemental typing, for mood and palette: {Typing}");
        if (Size.Length > 0) sb.AppendLine($"Height at this size: {Size}");
        sb.AppendLine("Design brief:");
        sb.AppendLine(Look);
        return sb.ToString();
    }
}

static class Briefs
{
    static readonly (string Set, string File)[] Files =
    {
        ("kanto", "D14-proposals-kanto.md"), ("johto", "D14-proposals-johto.md"),
        ("hoenn", "D14-proposals-hoenn.md"), ("sinnoh", "D14-proposals-sinnoh.md"),
        ("unova", "D14-proposals-unova.md"), ("kalos", "D14-proposals-kalos.md"),
        ("alola", "D14-proposals-alola.md"), ("galar", "D14-proposals-galar.md"),
        ("paldea", "D14-proposals-paldea.md"), ("megas", "R20b-mega-proposals.md"), ("megadynamax", "R20c-mega-dynamax-proposals.md"),
        ("alola", "D14-proposals-alola-supplement.md"), ("galar", "D14-proposals-galar-supplement.md"),
        ("kalos", "D14-proposals-kalos-supplement.md"), ("paldea", "D14-proposals-paldea-supplement.md"),
        ("carpathia", "CP-dex-1-plateau.md"), ("carpathia", "CP-dex-1b-plateau-more.md"), ("carpathia", "CP-dex-2-mountains.md"),
        ("carpathia", "CP-dex-2b-mountains-more.md"), ("carpathia", "CP-dex-3-river-and-caves.md"), ("carpathia", "CP-dex-3b-river-and-caves-more.md"),
        ("carpathia", "CP-dex-4-folk-and-legends.md"), ("carpathia", "CP-dex-4b-towns-more.md"),
        ("carpathia", "CP-dex-6-legends-and-mythicals.md"), ("carpathia", "CP-dex-5-forms.md"),
    };

    public static List<Brief> ReadAll(string root)
    {
        var list = new List<Brief>();
        foreach (var (set, file) in Files)
        {
            // The proposals moved into docs/plans/decisions; either place is read.
            string path = Path.Combine(root, "docs", "plans", "decisions", file);
            if (!File.Exists(path)) path = Path.Combine(root, "docs", "plans", file);
            if (!File.Exists(path)) continue;
            list.AddRange(Read(set, File.ReadAllLines(path)));
        }
        // Each brief that names what it evolves into gives that brief of its set its forebear.
        foreach (var b in list.Where(b => b.Into != null))
            foreach (var next in list.Where(n => n.Set == b.Set && n.Name.Equals(b.Into, StringComparison.OrdinalIgnoreCase)))
                next.From = b.Name;
        return list;
    }

    /// <summary>The brief a brief evolves from, among those given.</summary>
    public static Brief? Before(IEnumerable<Brief> all, Brief b) =>
        b.From == null ? null : all.FirstOrDefault(x => x.Set == b.Set && x.Name == b.From);

    static readonly Regex Heading = new(@"^### \d+\. (?<head>.+)$");

    static List<Brief> Read(string set, string[] lines)
    {
        var found = new List<Brief>();
        for (int i = 0; i < lines.Length; i++)
        {
            var m = Heading.Match(lines[i]);
            if (!m.Success) continue;

            // "Name, from Forebear (20): say"  or  "Mega Name: `Form`, Stone"
            string head = m.Groups["head"].Value;
            string name = Regex.Match(head, @"^[^,:(]+").Value.Trim();
            string typing = "", look = "", category = "", size = "", number = "", into = "";
            string form = Regex.Match(head, "`(?<f>[^`]+)`").Groups["f"].Value; // "Venusaur-Mega-Mmax"
            for (int j = i + 1; j < lines.Length && !lines[j].StartsWith("### ") && !lines[j].StartsWith("## "); j++)
            {
                string t = lines[j];
                if (t.StartsWith("- **Typing**:")) typing = Clean(After(t));
                else if (t.StartsWith("- **Look**:")) look = Clean(After(t));
                else if (t.StartsWith("- **Evolution**:"))
                {
                    var m2 = Regex.Match(After(t), @"^into (?<n>.+?) (at|with|when|on|in|by)\b");
                    if (m2.Success) into = m2.Groups["n"].Value.Trim();
                }
                else
                {
                    var cat = Regex.Match(t, @"^- \*\*(?<c>The [^*]+)\*\*, No\. (?<n>\d+)\.? ?(?<s>.*)$");
                    if (cat.Success) { category = cat.Groups["c"].Value; number = cat.Groups["n"].Value; size = Clean(cat.Groups["s"].Value); }
                }
            }
            if (look.Length == 0) continue;
            // A Mega Dynamax's height is in its heading: "Mega Dynamax Venusaur: `Venusaur-Mega-Mmax`, about 29 m (yes)".
            if (size.Length == 0)
            {
                var about = Regex.Match(head, @"about (?<h>[0-9.]+ m)");
                if (about.Success) size = about.Groups["h"].Value;
            }
            // Typing lines argue the case for the typing; the part after the arrow (or the first sentence) is the result.
            typing = typing.Contains('→') ? typing[(typing.IndexOf('→') + 1)..] : typing;
            typing = Regex.Match(typing.Trim(), @"^[A-Za-z /]+").Value.Trim();

            string slug = Slug(number.Length > 0 ? $"{number}-{name}" : name);
            found.Add(new Brief(set, name, slug, typing, category, look, size, form) { Into = into.Length > 0 ? into : null });
        }
        return found;
    }

    static string After(string line) => line[(line.IndexOf("**:", StringComparison.Ordinal) + 3)..].Trim();

    // The notes' own markup (bold, code, our engine's words) means nothing to a picture-maker.
    static string Clean(string s) => Regex.Replace(s.Replace("**", "").Replace("`", ""), @"\s+", " ").Trim();

    public static string SlugOf(string name) => Slug(name);

    static string Slug(string s) => Regex.Replace(s, @"[^A-Za-z0-9\-]+", "-").Trim('-');
}
