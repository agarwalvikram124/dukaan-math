#!/usr/bin/env node
// Dukaan Math pipeline: data/<video>.json -> Deepgram narration -> HyperFrames composition -> output/<id>.mp4
// Usage: node pipeline/build.mjs data/video-01.json [--no-render] [--out output/name.mp4]
// Free tools only (Kokoro on device, FFmpeg, HyperFrames). The Deepgram key is read from .env only.
import { makeSfx } from "./sfx.mjs";
import { speak, voiceTag } from "./tts.mjs";
import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync, readFileSync, existsSync, copyFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const CLI = join(ROOT, ".agents/skills/hyperframes/scripts/plugin-cli.mjs");
const PY = join(ROOT, ".venv/bin/python");
const args = process.argv.slice(2);
const dataPath = args.find((a) => !a.startsWith("--"));
if (!dataPath) { console.error("Usage: node pipeline/build.mjs data/<video>.json [--no-render] [--out file.mp4]"); process.exit(1); }
const noRender = args.includes("--no-render");
const outArg = args.includes("--out") ? args[args.indexOf("--out") + 1] : null;

const d = JSON.parse(readFileSync(resolve(dataPath), "utf8"));
const inr = (n) => "₹" + n.toLocaleString("en-IN");
const sum = d.costs.reduce((a, c) => a + c.amount, 0);
const profit = d.price - sum;
if (profit <= 0) throw new Error(`Costs (${sum}) must be below the price (${d.price}).`);
if (d.costs.length > 5) throw new Error("Max 5 cost rows fit the board.");
const pct = Math.round((profit / d.price) * 100);
const perDay = d.cupsPerDay * profit, perMonth = perDay * 30;

// ---- 1. Beats: narration text, caption, kind ----
const beats = [
  { k: "hook", say: d.hook?.say || `Why does a ${d.price} rupee ${d.item} make just ${profit} rupees?`, cap: d.hook?.cap || `Why does a ${inr(d.price)} ${d.item} make just ${inr(profit)}?` },
  { k: "guess", say: d.guess?.say || "Guess how much he keeps. Comment your guess before I reveal it!", cap: d.guess?.cap || "Guess how much he keeps!" },
  ...d.costs.map((c, i) => ({ k: "cost", i, say: c.say || `${c.name} takes ${c.amount} rupees.`, cap: c.cap || `${c.name}: ${inr(c.amount)}` })),
  { k: "profit", say: `That leaves just ${profit} rupees. ${pct} percent profit.`, cap: `Profit: just ${inr(profit)}. That's ${pct}%` },
  { k: "volume", say: `So how does he survive? Volume. ${d.cupsPerDay} ${d.unitPlural || "cups"} a day is ${perMonth} rupees a month, before rent.`, cap: `${d.cupsPerDay} ${d.unitPlural || "cups"} = ${inr(perMonth)} a month` },
  { k: "next", say: `Which shop should we break down next? ${d.nextShops.map((s) => s.name).join(", ")}? Comment below.`, cap: "Which shop next? Comment!" },
];

// ---- 2. Narration (Kokoro, local) + durations ----
const work = join(ROOT, "build", d.id);
mkdirSync(join(work, "assets"), { recursive: true });
for (const f of ["hyperframes.json", "meta.json", "package.json"]) copyFileSync(join(ROOT, "video01", f), join(work, f));
const env = { ...process.env, HYPERFRAMES_PYTHON: PY };
for (const [i, b] of beats.entries()) {
  const wav = join(work, "assets", `b${i}.wav`);
  const key = join(work, "assets", `b${i}.txt`);
  if (!existsSync(wav) || !existsSync(key) || readFileSync(key, "utf8") !== voiceTag("breakdown", d) + "|" + b.say) {
    console.log(`TTS ${i + 1}/${beats.length}: ${b.say}`);
    await speak({ kind: "breakdown", d, text: b.say, wav, cli: CLI, env });
    writeFileSync(key, voiceTag("breakdown", d) + "|" + b.say);
  }
  b.dur = parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]).toString());
}

// ---- 3. Timeline ----
let t = 0.2;
beats.forEach((b, i) => {
  b.start = +t.toFixed(2); b.end = +(t + b.dur).toFixed(2);
  t = b.end + (b.k === "cost" && beats[i + 1]?.k === "cost" ? 0.3 : 0.55);
});
const total = +(beats[beats.length - 1].end + 1.3).toFixed(2);
const B = (k) => beats.find((b) => b.k === k);
const costs = beats.filter((b) => b.k === "cost");
const firstCost = costs[0].start, lastCostEnd = costs[costs.length - 1].end;
const hookEnd = B("profit").start, profitS = B("profit").start, volS = B("volume").start, nextS = B("next").start;
const volEnd = nextS - 0.0, vol = B("volume"), nxt = B("next");

// ---- 4. Composition HTML ----
let run = d.price; const vals = [d.price];
d.costs.forEach((c) => { run -= c.amount; vals.push(run); });
const nums = vals.map((v, i) => `<div id="n${i}" class="abs num" style="${i ? "opacity:0;" : ""}${i === vals.length - 1 ? "color:var(--green)" : ""}">${inr(v)}</div>`).join("\n        ");
const rowCols = ["#ffffff", "#d9f2c9", "#ffffff", "#ffe0c2", "#f1d3b3"];
const rows = d.costs.map((c, i) => `<div id="r${i}" class="abs row" style="top:${i * 56}px;background:${rowCols[i]};border:4px solid var(--ink)"><span>${c.name}</span><span>−${inr(c.amount)} <small>est.</small></span></div>`).join("\n          ");
const caps = beats.map((b, i) => {
  const end = i + 1 < beats.length ? Math.min(b.end + 0.2, beats[i + 1].start - 0.02) : b.end + 0.6;
  return `<div id="c${i}" class="abs cap clip" data-start="${b.start}" data-duration="${+(end - b.start).toFixed(2)}" data-track-index="4">${b.cap}</div>`;
}).join("\n      ");
const sfxTag = makeSfx(work, { total, whooshes: beats.filter((b) => b.k === "cost" || b.k === "profit").map((b) => b.start), thuds: [B("profit").start] });
const audios = sfxTag + "\n      " + beats.map((b, i) => `<audio id="a${i}" src="assets/b${i}.wav" data-start="${b.start}" data-duration="${+b.dur.toFixed(2)}" data-track-index="10"></audio>`).join("\n      ");
const shops = d.nextShops.slice(0, 3).map((s, i) => `<div id="s${i}" class="abs shop" style="left:${30 + i * 249}px;top:10px"><b>${s.emoji}</b>${s.name}</div>`).join("\n          ");
const dur = (a, b) => +(b - a).toFixed(2);
const heads = [
  ["hA", 0, profitS, d.hook?.headline || `${inr(d.price)} ${d.item}. ${inr(profit)} profit. Why?`],
  ["hB", profitS, volS, `The stall keeps ${inr(profit)}`],
  ["hC", volS, nextS, "So how does he survive?"],
  ["hD", nextS, total, "Which shop is next?"],
].map(([id, a, b, txt]) => `<div id="${id}" class="abs head clip" style="top:350px" data-start="${a}" data-duration="${dur(a, b)}" data-track-index="1">${txt}</div>`).join("\n      ");
const guess = B("guess"), vs = vol.start;

// optional per-item animated drawing: pipeline/art-<name>.html (markup <!--JS--> timeline code)
const [art, artJs = ""] = d.art ? readFileSync(join(ROOT, `pipeline/art-${d.art}.html`), "utf8").split("<!--JS-->") : [""];
const html = readFileSync(join(ROOT, `pipeline/template${d.template ? "-" + d.template : ""}.html`), "utf8")
  .replace("{{ART}}", art).replace("{{ARTJS}}", artJs.replaceAll("{{COSTS}}", JSON.stringify(costs.map((c) => c.start))).replaceAll("{{GUESS_START}}", guess.start))
  .replaceAll("{{TOTAL}}", total).replaceAll("{{HEADS}}", heads).replaceAll("{{NUMS}}", nums).replaceAll("{{ROWS}}", rows)
  .replaceAll("{{CAPS}}", caps).replaceAll("{{AUDIOS}}", audios).replaceAll("{{SHOPS}}", shops)
  .replaceAll("{{LAST}}", vals.length - 1)
  .replaceAll("{{CH1}}", inr((d.guessChips || [2, 5, 8])[0])).replaceAll("{{CH2}}", inr((d.guessChips || [2, 5, 8])[1])).replaceAll("{{CH3}}", inr((d.guessChips || [2, 5, 8])[2]))
  .replaceAll("{{GUESS_S}}", guess.start).replaceAll("{{GUESS_D}}", dur(guess.start, firstCost - 0.1))
  .replaceAll("{{ROWS_S}}", firstCost - 0.1).replaceAll("{{ROWS_D}}", dur(firstCost - 0.1, volS))
  .replaceAll("{{VOL_S}}", volS).replaceAll("{{VOL_D}}", dur(volS, nextS))
  .replaceAll("{{NEXT_S}}", nextS).replaceAll("{{NEXT_D}}", dur(nextS, total))
  .replaceAll("{{PER_DAY}}", inr(perDay) + "/day").replaceAll("{{PER_MONTH}}", inr(perMonth))
  .replaceAll("{{LINE1}}", `${d.cupsPerDay} ${d.unitPlural || "cups"} a day`).replaceAll("{{LINE2}}", `× ${inr(profit)} profit`).replaceAll("{{LINE3}}", `= ${inr(perDay)} a day`)
  .replaceAll("{{PROFIT_START}}", profitS).replaceAll("{{VOL_START}}", vs).replaceAll("{{NEXT_START}}", nextS)
  .replace("{{SPEECH}}", JSON.stringify(beats.map((b) => [b.start, b.end])))
  .replace("{{COSTS}}", JSON.stringify(costs.map((c) => c.start)))
  .replace("{{GUESS_START}}", guess.start).replace("{{GUESS_END}}", guess.end)
  .replace("{{ARMS}}", JSON.stringify([[guess.start - 0.3, -40], [firstCost - 0.1, -10], [profitS, -35], [volS, -20], [nextS, -35], [total - 1.2, 25]]))
  .replaceAll("{{VOL_DUR}}", +vol.dur.toFixed(2)).replaceAll("{{NXT_DUR}}", +nxt.dur.toFixed(2));
writeFileSync(join(work, "index.html"), html);
console.log(`Composition written: ${total}s, profit ${inr(profit)} (${pct}%), ${inr(perMonth)}/month`);

// ---- 5. Check + render ----
const cli = (a) => execFileSync("node", [CLI, ...a], { cwd: work, env, stdio: "inherit" });
const chk = JSON.parse(execFileSync("node", [CLI, "check", "--json"], { cwd: work, env, stdio: ["ignore", "pipe", "ignore"], maxBuffer: 1 << 26 }).toString());
if (!chk.ok) { console.error("check failed; see build/" + d.id); process.exit(1); }
if (!noRender) {
  mkdirSync(join(ROOT, "output"), { recursive: true });
  const out = resolve(outArg || join(ROOT, "output", `${d.id}.mp4`));
  cli(["render", "--quality", "looks", "-o", out]);
  console.log("Done:", out);
}
