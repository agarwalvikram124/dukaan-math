#!/usr/bin/env node
// Story videos (lalaji business case studies): stories/<id>.json -> Deepgram narration -> anime-style composition -> MP4.
// Usage: node pipeline/build-story.mjs stories/story-03.json [--no-render]
import { makeSfx } from "./sfx.mjs";
import { speak, voiceTag } from "./tts.mjs";
import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync, readFileSync, existsSync, copyFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const CLI = join(ROOT, ".agents/skills/hyperframes/scripts/plugin-cli.mjs");
const args = process.argv.slice(2);
const dataPath = args.find((a) => !a.startsWith("--"));
if (!dataPath) { console.error("Usage: node pipeline/build-story.mjs stories/<id>.json [--no-render]"); process.exit(1); }
const d = JSON.parse(readFileSync(resolve(dataPath), "utf8"));
const work = join(ROOT, "build", d.id);
mkdirSync(join(work, "assets"), { recursive: true });
for (const f of ["hyperframes.json", "meta.json", "package.json"]) copyFileSync(join(ROOT, "video01", f), join(work, f));
const env = { ...process.env, HYPERFRAMES_PYTHON: join(ROOT, ".venv/bin/python") };

const beats = d.beats;
for (const [i, b] of beats.entries()) {
  const wav = join(work, "assets", `b${i}.wav`), key = join(work, "assets", `b${i}.txt`);
  if (d.recording) {
    // Owner's own voice: cut this beat from the recording instead of generating speech.
    execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", join(ROOT, d.recording), "-ss", String(b.cut[0]), "-to", String(b.cut[1]), wav]);
    writeFileSync(key, "recording");
    b.dur = b.cut[1] - b.cut[0];
    continue;
  }
  const tag = voiceTag("story", d) + "|" + (b.speech || b.say);
  if (!existsSync(wav) || !existsSync(key) || readFileSync(key, "utf8") !== tag) {
    console.log(`TTS ${i + 1}/${beats.length}: ${b.say}`);
    await speak({ kind: "story", d, text: b.speech || b.say, wav, cli: CLI, env });
    writeFileSync(key, tag);
  }
  b.dur = parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]).toString());
}
let t = 0.2;
beats.forEach((b) => { b.start = +t.toFixed(2); b.end = +(t + b.dur).toFixed(2); t = b.end + 0.25; });
const total = +(beats[beats.length - 1].end + 1.0).toFixed(2);
if (total > 55) console.warn(`TOO LONG: ${total}s. Trim the script; target 35-45s (Shorts limit 60s, shorter wins).`);

const f2 = (n) => +n.toFixed(2);
const overlays = beats.map((b, i) => {
  if (!b.props?.length && !b.big) return "";
  const props = (b.props || []).map((p) => `<i class="prop" data-p="${p}"></i>`).join("");
  return `<div id="o${i}" class="abs ov clip" data-start="${b.start}" data-duration="${f2(b.end - b.start + 0.2)}" data-track-index="3">${props ? `<div class="abs props">${props}</div>` : ""}${b.big ? `<div class="abs big${props ? "" : " solo"}">${b.big}</div>` : ""}</div>`;
}).join("\n        ");
const years = beats.map((b, i) => b.year ? `<div id="y${i}" class="abs year clip" data-start="${b.start}" data-duration="${f2(b.end - b.start + 0.2)}" data-track-index="5">${b.year}</div>` : "").join("\n      ");
const caps = beats.map((b, i) => {
  const end = i + 1 < beats.length ? beats[i + 1].start - 0.02 : b.end + 0.7;
  return `<div id="c${i}" class="abs cap clip" data-start="${b.start}" data-duration="${f2(end - b.start)}" data-track-index="4">${b.cap}</div>`;
}).join("\n      ");
const sfxTag = makeSfx(work, { total, whooshes: beats.map((b) => b.start), thuds: beats.filter((b) => (b.fx || []).includes("impact")).map((b) => b.start) });
const audios = sfxTag + "\n      " + beats.map((b, i) => `<audio id="a${i}" src="assets/b${i}.wav" data-start="${b.start}" data-duration="${f2(b.dur)}" data-track-index="10"></audio>`).join("\n      ");
const bj = beats.map((b) => ({ start: b.start, end: b.end, bg: b.bg || "street", expr: b.expr || "neutral", fx: b.fx || [], point: !!(b.props?.length) }));

const html = readFileSync(join(ROOT, "pipeline/template-story.html"), "utf8")
  .replaceAll("{{TOTAL}}", total).replace("{{HEADLINE}}", d.headline).replace("{{FOOT}}", d.foot || "BASED ON PUBLIC REPORTS · SOURCES IN DESCRIPTION")
  .replace("{{OVERLAYS}}", overlays).replace("{{YEARS}}", years).replace("{{CAPS}}", caps).replace("{{AUDIOS}}", audios)
  .replace("{{BEATS_JSON}}", JSON.stringify(bj));
writeFileSync(join(work, "index.html"), html);
console.log(`Composition: ${total}s, ${beats.length} beats`);

const chk = (() => { try { return JSON.parse(execFileSync("node", [CLI, "check", "--json"], { cwd: work, env, stdio: ["ignore", "pipe", "ignore"], maxBuffer: 1 << 27 }).toString()); } catch (e) { return JSON.parse(e.stdout.toString()); } })();
const errs = Object.values(chk).filter((v) => v && v.findings).flatMap((v) => v.findings.filter((f) => f.severity === "error"));
if (errs.length) { errs.forEach((e) => console.error("ERROR", e.code, e.message.slice(0, 300))); process.exit(1); }
if (!args.includes("--no-render")) {
  mkdirSync(join(ROOT, "output"), { recursive: true });
  const out = join(ROOT, "output", `${d.id}.mp4`);
  execFileSync("node", [CLI, "render", "--quality", "looks", "-o", out], { cwd: work, env, stdio: "inherit" });
  console.log("Done:", out);
}
