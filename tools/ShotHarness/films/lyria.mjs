// A song made by Google's Lyria from a prompt file, as the regions' credits songs were (docs/music/credits/README.md):
//   node tools/ShotHarness/films/lyria.mjs <prompt.txt> <out folder> [takes]
// Each take is written as take<n>.wav, with what Lyria sent back beside it as take<n>-lyria.txt. The key is the
// user's own, read from GEMINI_API_KEY and never printed or written. LYRIA_MODEL names another model (lyria-3.5).
import fs from "node:fs";
import path from "node:path";

const [promptFile, outDir, takesArg] = process.argv.slice(2);
if (!promptFile || !outDir) {
  console.error("usage: node lyria.mjs <prompt.txt> <out folder> [takes]");
  process.exit(2);
}
const key = process.env.GEMINI_API_KEY;
if (!key) {
  console.error("GEMINI_API_KEY is not set");
  process.exit(2);
}
const model = process.env.LYRIA_MODEL || "lyria-3.5";
const prompt = fs.readFileSync(promptFile, "utf8");
const takes = Number(takesArg || 1);
fs.mkdirSync(outDir, { recursive: true });

let first = 1;
while (fs.existsSync(path.join(outDir, `take${first}.wav`))) first++;

for (let n = first; n < first + takes; n++) {
  const body = {
    contents: [{ role: "user", parts: [{ text: prompt }] }],
    generationConfig: { responseModalities: ["AUDIO", "TEXT"], responseFormat: { audio: { mimeType: "AUDIO_WAV" } } },
  };
  console.log(`take ${n}: asking ${model}...`);
  const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
    method: "POST",
    headers: { "content-type": "application/json", "x-goog-api-key": key },
    body: JSON.stringify(body),
  });
  const text = await response.text();
  if (!response.ok) {
    console.error(`take ${n}: ${response.status} ${text.slice(0, 1500)}`);
    process.exit(1);
  }
  const json = JSON.parse(text);
  const parts = json.candidates?.[0]?.content?.parts ?? [];
  const audio = parts.find((p) => p.inlineData?.data);
  if (!audio) {
    console.error(`take ${n}: no audio came back: ${text.slice(0, 1500)}`);
    process.exit(1);
  }
  const wav = path.join(outDir, `take${n}.wav`);
  fs.writeFileSync(wav, Buffer.from(audio.inlineData.data, "base64"));
  fs.writeFileSync(path.join(outDir, `take${n}-lyria.txt`), parts.filter((p) => p.text).map((p) => p.text).join("\n"));
  console.log(`take ${n}: wrote ${wav} (${audio.inlineData.mimeType})`);
}
