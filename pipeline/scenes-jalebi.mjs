// Full-screen scene version of the jalebi breakdown: one big picture per spoken line, one headline, one caption.
// Usage: node pipeline/scenes-jalebi.mjs  (reads data/video-14.json)
import { makeSfx } from "./sfx.mjs";
import { speak, voiceTag } from "./tts.mjs";
import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync, readFileSync, existsSync, copyFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const CLI = join(ROOT, ".agents/skills/hyperframes/scripts/plugin-cli.mjs");
const d = JSON.parse(readFileSync(join(ROOT, "data/video-14.json"), "utf8"));
const id = "video-14-scenes", work = join(ROOT, "build", id);
mkdirSync(join(work, "assets"), { recursive: true });
for (const f of ["hyperframes.json", "meta.json", "package.json"]) copyFileSync(join(ROOT, "video01", f), join(work, f));
const env = { ...process.env, HYPERFRAMES_PYTHON: join(ROOT, ".venv/bin/python") };
const profit = d.price - d.costs.reduce((a, c) => a + c.amount, 0), perDay = profit * d.cupsPerDay, perMonth = perDay * 30;
const inr = (n) => "₹" + n.toLocaleString("en-IN");

const say = [
  d.hook.say, d.guess.say, ...d.costs.map((c) => c.say),
  "That leaves just nine rupees of profit on every plate.",
  "But he sells about ninety plates a day. Roughly twenty four thousand rupees a month, before rent and labour.",
  "Which shop should we break down next? Comment below!",
];
const beats = [];
for (const [i, text] of say.entries()) {
  const wav = join(work, "assets", `b${i}.wav`), key = join(work, "assets", `b${i}.txt`), tag = voiceTag("breakdown", d) + "|" + text;
  if (!existsSync(wav) || !existsSync(key) || readFileSync(key, "utf8") !== tag) {
    await speak({ kind: "breakdown", d, text, wav, cli: CLI, env });
    writeFileSync(key, tag);
  }
  beats.push({ dur: parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]).toString()) });
}
let t = 0.15;
for (const b of beats) { b.start = +t.toFixed(2); t = b.start + b.dur + 0.3; }
const total = +(t + 0.6).toFixed(2);
beats.forEach((b, i) => { b.next = i + 1 < beats.length ? beats[i + 1].start : total; b.len = +(b.next - b.start).toFixed(2); });

const INK = "#3a1d0e", ST = `stroke="${INK}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"`;
const spiral = (r) => { let p = "M0 0"; for (let a = 0.25; a <= 17.3; a += 0.25) { const k = (r * a) / 17.3; p += ` L${(k * Math.cos(a)).toFixed(1)} ${(k * Math.sin(a)).toFixed(1)}`; } return p + ` L${r * 1.15} ${-r * 0.55}`; };
// one jalebi: dark rim, body, glossy highlight
const jal = (x, y, s, body = "#f7931e", rim = "#a8480a", cls = "") => `<g transform="translate(${x} ${y}) scale(${s})"><g class="jl ${cls}">
  <path class="draw" pathLength="1" d="${spiral(130)}" fill="none" stroke="${rim}" stroke-width="44" stroke-linecap="round" stroke-linejoin="round"/>
  <path class="draw body" pathLength="1" d="${spiral(130)}" fill="none" stroke="${body}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>
  <path class="draw" pathLength="1" d="${spiral(130)}" transform="translate(-4 -6)" fill="none" stroke="#fff3c4" stroke-opacity=".55" stroke-width="6" stroke-linecap="round"/></g></g>`;
const bubbles = (n, cx, cy, rx, ry) => Array.from({ length: n }, (_, i) => { const a = i * 2.4, k = Math.sqrt((i + 0.5) / n); return `<circle class="bub" cx="${(cx + rx * k * Math.cos(a)).toFixed(0)}" cy="${(cy + ry * k * Math.sin(a)).toFixed(0)}" r="${8 + (i % 4) * 6}" fill="#fff6cf" stroke="#d99a1c" stroke-width="4"/>`; }).join("");
const kadhai = (liquid) => `<path d="M40 640 Q90 1010 500 1020 Q910 1010 960 640Z" fill="#33261f" ${ST}/><ellipse cx="500" cy="640" rx="470" ry="200" fill="${liquid}" ${ST}/>`;
const plate = `<ellipse cx="500" cy="800" rx="440" ry="150" fill="#f4f0e4" ${ST}/><ellipse cx="500" cy="790" rx="340" ry="105" fill="none" stroke="#c9bfa4" stroke-width="10"/>`;
const pile = jal(330, 740, 1.05) + jal(670, 750, 1.05) + jal(500, 620, 1.15) + jal(500, 790, 0.95);
const txt = (x, y, size, s, fill = INK, extra = "") => `<text x="${x}" y="${y}" text-anchor="middle" font-size="${size}" fill="${fill}" ${extra}>${s}</text>`;
const tag = (label, amount, cls = "") => `<g class="pop ${cls}">${`<rect x="90" y="1075" width="820" height="170" rx="85" fill="#fff" ${ST}/>`}<text x="160" y="1185" font-size="68" fill="${INK}">${label}</text><text x="840" y="1190" text-anchor="end" font-size="96" fill="#c5301f">−${inr(amount)}</text></g>`;
const bowl = (cx, fill, label) => `<path d="M${cx - 200} 560 Q${cx - 170} 800 ${cx} 800 Q${cx + 170} 800 ${cx + 200} 560Z" fill="#9fc4c7" ${ST}/><ellipse cx="${cx}" cy="560" rx="200" ry="60" fill="${fill}" ${ST}/>${txt(cx, 890, 56, label)}`;
const c = d.costs;

const scenes = [
  // 0 hook: the product, huge
  { bg: "#ffd873", head: "₹30 a plate.<br>Only ₹9 profit?", cap: "Why so little?", svg: plate + pile },
  // 1 guess
  { bg: "#8fd0c8", head: "Guess the<br>biggest cost!", cap: "Comment your guess", svg: ["Flour", "Oil", "Sugar"].map((w, i) => `<g class="pop"><rect x="150" y="${330 + i * 260}" width="700" height="200" rx="100" fill="#fff" ${ST}/>${txt(500, 462 + i * 260, 100, w + " ?")}</g>`).join("") },
  // 2 batter
  { bg: "#bfe0a8", head: "The batter", cap: "Maida and curd", svg: bowl(280, "#fdf6e3", "Maida") + bowl(720, "#ffffff", "Curd") + tag("Batter", c[0].amount) },
  // 3 frying: the cloth pipes batter into hot oil, then it turns golden
  { bg: "#ffb259", head: "Frying oil", cap: "The biggest cost", svg: kadhai("#e8ab27") + bubbles(30, 500, 640, 420, 165) + jal(300, 640, 0.95, "#fbe7ad", "#d6a64a", "fry") + jal(690, 700, 0.95, "#fbe7ad", "#d6a64a", "fry") + jal(540, 540, 0.85, "#fbe7ad", "#d6a64a", "fry") + tag("Oil", c[1].amount) },
  // 4 syrup dip
  { bg: "#f6a6a0", head: "Sugar syrup", cap: "Dip it while hot", svg: kadhai("#c8661a") + `<g class="dip">${jal(330, 620, 1.05)}${jal(670, 640, 1.05)}${jal(500, 520, 1)}</g>` + `<path class="drip" d="M300 760 q-18 40 0 60 q18 -20 0 -60Z M520 700 q-18 40 0 60 q18 -20 0 -60Z M700 780 q-18 40 0 60 q18 -20 0 -60Z" fill="#c8661a" ${ST}/>` + tag("Syrup", c[2].amount) },
  // 5 colour + gas
  { bg: "#c9b6f2", head: "Colour and gas", cap: "Small, but it counts", svg: `<rect x="380" y="330" width="240" height="420" rx="100" fill="#c5301f" ${ST}/><rect x="455" y="270" width="90" height="70" fill="#555" ${ST}/>${txt(500, 580, 80, "GAS", "#fff")}<path class="flame" d="M500 990 C360 960 390 850 470 790 C470 850 520 850 520 770 C650 850 660 960 500 990Z" fill="#ff9a1f" ${ST}/>` + tag("Colour + gas", c[3].amount) },
  // 6 plate
  { bg: "#9fd3f0", head: "The plate", cap: "Served hot", svg: plate + pile + tag("Plate", c[4].amount) },
  // 7 profit
  { bg: "#bfe0a8", head: "What is left", cap: "Profit on one plate", svg: `<g class="pop">${txt(500, 720, 420, inr(profit), "#1f7a3d", `stroke="#fff" stroke-width="30" paint-order="stroke"`)}</g>` + txt(500, 880, 70, "out of ₹30") + jal(200, 1100, 0.8) + jal(800, 1100, 0.8) },
  // 8 volume: ninety plates fill the screen
  { bg: "#ffd873", head: "90 plates a day", cap: "Before rent and labour", svg: Array.from({ length: 90 }, (_, i) => `<g class="mini">${jal(95 + (i % 10) * 90, 320 + Math.floor(i / 10) * 72, 0.24)}</g>`).join("") + `<g class="pop late"><rect x="120" y="1010" width="760" height="240" rx="40" fill="#fff" ${ST}/>${txt(500, 1150, 140, inr(perMonth), "#1f7a3d")}${txt(500, 1220, 50, "a month (estimate)")}</g>` },
  // 9 next
  { bg: "#8fd0c8", head: "Which shop<br>next?", cap: "Comment below", svg: d.nextShops.map((s, i) => `<g class="pop"><rect x="150" y="${330 + i * 260}" width="700" height="200" rx="100" fill="#fff" ${ST}/>${txt(500, 455 + i * 260, 80, `${s.emoji} ${s.name}`)}</g>`).join("") },
];

const layers = scenes.map((s, i) => `<div id="s${i}" class="abs scene clip" data-start="${i ? beats[i].start : 0}" data-duration="${+(beats[i].next - (i ? beats[i].start : 0)).toFixed(2)}" data-track-index="1" style="background:${s.bg}">
  <div class="abs head">${s.head}</div>
  <svg class="abs art" viewBox="0 0 1000 1300">${s.svg}</svg>
  <div class="abs cap"><span>${s.cap}</span></div>
</div>`).join("\n");
const audios = makeSfx(work, { total, whooshes: beats.map((b) => b.start), thuds: [beats[7].start] }) + beats.map((b, i) => `<audio id="a${i}" src="assets/b${i}.wav" data-start="${b.start}" data-duration="${+b.dur.toFixed(2)}" data-track-index="10"></audio>`).join("\n");

const html = `<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>
@font-face { font-family:"DM Slab"; font-weight:400 900; src:local("Rockwell Bold"), local("Rockwell-Bold"); }
* { margin:0; padding:0; box-sizing:border-box; } html,body { width:1080px; height:1920px; overflow:hidden; background:#ffd873; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"DM Slab",serif; color:${INK}; }
.abs { position:absolute; } .scene { left:0; top:0; width:1080px; height:1920px; }
.head { left:70px; top:190px; width:940px; height:260px; display:flex; align-items:center; justify-content:center; text-align:center; font-size:104px; line-height:1.08; }
.art { left:40px; top:400px; width:1000px; height:1300px; overflow:visible; }
.cap { left:90px; top:1710px; width:900px; text-align:center; } .cap span { display:inline-block; background:${INK}; color:#fff; font-size:54px; padding:18px 40px; border-radius:60px; }
#brand { left:0; top:110px; width:1080px; text-align:center; font-size:36px; letter-spacing:8px; }
#foot { left:0; top:1840px; width:1080px; text-align:center; font-size:26px; letter-spacing:2px; }
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="${total}" data-width="1080" data-height="1920">
${layers}
<div id="brand" class="abs">DUKAAN MATH</div><div id="foot" class="abs">ALL COSTS ARE ESTIMATES</div>
${audios}
</div><script>
const B = ${JSON.stringify(beats.map((b) => [b.start, b.len]))};
const tl = gsap.timeline({ paused: true });
B.forEach(([s, len], i) => {
  const q = (x) => "#s" + i + " " + x, has = (x) => document.querySelector(q(x));
  tl.fromTo(q(".head"), { y: -60, scale: 0.85 }, { y: 0, scale: 1, duration: 0.35, ease: "back.out(2)" }, s);
  tl.fromTo(q(".art"), { scale: 0.92, transformOrigin: "50% 50%" }, { scale: 1.04, duration: len, ease: "none" }, s);
  if (has(".pop:not(.late)")) tl.fromTo(q(".pop:not(.late)"), { scale: 0, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.45, stagger: 0.3, ease: "back.out(1.8)" }, s + 0.25);
});
const S = (i) => B[i][0];
tl.set(".draw", { strokeDasharray: 1, strokeDashoffset: 0 }, 0);
tl.fromTo("#s0 .jl", { scale: 0, rotation: -180, transformOrigin: "50% 50%" }, { scale: 1, rotation: 0, duration: 0.8, stagger: 0.18, ease: "back.out(1.5)" }, 0);
tl.fromTo("#s3 .fry .draw", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.3, ease: "none" }, S(3) + 0.1);
tl.to("#s3 .fry .body", { stroke: "#f29a12", duration: 1.2 }, S(3) + 1.3);
tl.fromTo(".bub", { scale: 0.2, transformOrigin: "50% 50%" }, { scale: 1.2, duration: 0.3, stagger: { each: 0.04, yoyo: true, repeat: 15 } }, S(3));
tl.fromTo("#s4 .dip", { y: -420 }, { y: 30, duration: 0.8, ease: "power2.in" }, S(4) + 0.1);
tl.to("#s4 .dip", { y: -60, duration: 0.7, ease: "power2.out" }, S(4) + 1.2);
tl.fromTo("#s4 .drip", { y: -40, opacity: 0 }, { y: 90, opacity: 1, duration: 0.5, repeat: 3, immediateRender: true }, S(4) + 1.5);
tl.fromTo("#s5 .flame", { scaleY: 0.8, transformOrigin: "50% 100%" }, { scaleY: 1.15, duration: 0.18, yoyo: true, repeat: 15 }, S(5));
tl.fromTo("#s6 .jl", { y: -700 }, { y: 0, duration: 0.6, stagger: 0.2, ease: "bounce.out" }, S(6) + 0.1);
tl.fromTo("#s8 .mini", { opacity: 0 }, { opacity: 1, duration: 0.15, stagger: 0.022 }, S(8) + 0.2);
tl.fromTo("#s8 .late", { scale: 0, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.5, ease: "back.out(1.8)" }, S(8) + 2.8);
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>`;
writeFileSync(join(work, "index.html"), html);

const chk = (() => { try { return JSON.parse(execFileSync("node", [CLI, "check", "--json"], { cwd: work, env, stdio: ["ignore", "pipe", "ignore"], maxBuffer: 1 << 27 }).toString()); } catch (e) { return JSON.parse(e.stdout.toString()); } })();
const errs = Object.values(chk).filter((v) => v && v.findings).flatMap((v) => v.findings.filter((f) => f.severity === "error"));
errs.slice(0, 8).forEach((e) => console.error("CHECK", e.code, e.selector, e.message.slice(0, 160)));
mkdirSync(join(ROOT, "output"), { recursive: true });
execFileSync("node", [CLI, "render", "--quality", "looks", "-o", join(ROOT, "output", `${id}.mp4`)], { cwd: work, env, stdio: "inherit" });
console.log("Done", total);
