#!/usr/bin/env node
// Upload a rendered video to YouTube (free YouTube Data API v3, no dependencies).
// Usage: node pipeline/upload.mjs data/video-01.json [--file output/x.mp4] [--public|--unlisted]
// Default privacy is PRIVATE. --public asks you to type "yes" first.
// Secrets live in .env (YT_CLIENT_ID, YT_CLIENT_SECRET) and .yt-token.json (both git-ignored).
import { readFileSync, writeFileSync, existsSync, statSync, createReadStream } from "node:fs";
import { createServer } from "node:http";
import { execFile } from "node:child_process";
import { createInterface } from "node:readline/promises";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const envFile = join(ROOT, ".env");
const env = {};
if (existsSync(envFile)) for (const l of readFileSync(envFile, "utf8").split("\n")) { const m = l.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/); if (m) env[m[1]] = m[2].replace(/^["']|["']$/g, ""); }
const CID = env.YT_CLIENT_ID, SECRET = env.YT_CLIENT_SECRET;
if (!CID || !SECRET) { console.error("Missing YT_CLIENT_ID / YT_CLIENT_SECRET in .env. See UPLOAD_SETUP.md."); process.exit(1); }

const args = process.argv.slice(2);
const dataPath = args.find((a) => !a.startsWith("--") && a.endsWith(".json"));
if (!dataPath) { console.error("Usage: node pipeline/upload.mjs data/<video>.json [--file x.mp4] [--public|--unlisted]"); process.exit(1); }
const d = JSON.parse(readFileSync(resolve(dataPath), "utf8"));
const file = resolve(args.includes("--file") ? args[args.indexOf("--file") + 1] : join(ROOT, "output", `${d.id}.mp4`));
if (!existsSync(file)) { console.error("Video not found:", file); process.exit(1); }
const privacy = args.includes("--public") ? "public" : args.includes("--unlisted") ? "unlisted" : "private";

const profit = d.price - d.costs.reduce((a, c) => a + c.amount, 0);
const title = (d.title || `Why does a ₹${d.price} ${d.item} make just ₹${profit}?`).slice(0, 90) + " #Shorts";
const description = d.description || [
  `How much does an Indian ${d.item} stall really earn from one unit? We break it down cost by cost.`,
  "All costs shown are rough ESTIMATES for a small stall; prices vary by city and season. Rent and labour are not included.",
  "Which shop should we break down next? Comment below!",
  "#Shorts #DukaanMath #IndianBusiness #StreetFood",
].join("\n\n");

const tokenFile = join(ROOT, ".yt-token.json");
const REDIRECT = "http://127.0.0.1:8085/cb";

async function token() {
  if (existsSync(tokenFile)) {
    const t = JSON.parse(readFileSync(tokenFile, "utf8"));
    const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" }, body: new URLSearchParams({ client_id: CID, client_secret: SECRET, refresh_token: t.refresh_token, grant_type: "refresh_token" }) });
    const j = await r.json();
    if (j.access_token) return j.access_token;
    console.error("Saved login expired; signing in again.");
  }
  const url = "https://accounts.google.com/o/oauth2/v2/auth?" + new URLSearchParams({ client_id: CID, redirect_uri: REDIRECT, response_type: "code", scope: "https://www.googleapis.com/auth/youtube.upload", access_type: "offline", prompt: "consent" });
  console.log("Open this URL and sign in with the Dukaan Math Google account:\n" + url);
  execFile("open", [url], () => {});
  const code = await new Promise((res, rej) => {
    const s = createServer((req, resp) => {
      const u = new URL(req.url, REDIRECT);
      const c = u.searchParams.get("code");
      resp.end(c ? "Signed in. You can close this tab." : "No code received.");
      s.close(); c ? res(c) : rej(new Error("Sign-in cancelled"));
    }).listen(8085, "127.0.0.1");
  });
  const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" }, body: new URLSearchParams({ code, client_id: CID, client_secret: SECRET, redirect_uri: REDIRECT, grant_type: "authorization_code" }) });
  const j = await r.json();
  if (!j.refresh_token) throw new Error("Sign-in failed: " + JSON.stringify(j));
  writeFileSync(tokenFile, JSON.stringify({ refresh_token: j.refresh_token }), { mode: 0o600 });
  return j.access_token;
}

console.log(`Title: ${title}\nPrivacy: ${privacy}\nFile: ${file}`);
if (privacy === "public") {
  const rl = createInterface({ input: process.stdin, output: process.stdout });
  const a = await rl.question("This will publish publicly. Type yes to continue: "); rl.close();
  if (a.trim().toLowerCase() !== "yes") { console.log("Cancelled."); process.exit(0); }
}
const at = await token();
const size = statSync(file).size;
const init = await fetch("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", {
  method: "POST",
  headers: { authorization: `Bearer ${at}`, "content-type": "application/json; charset=UTF-8", "x-upload-content-type": "video/mp4", "x-upload-content-length": String(size) },
  body: JSON.stringify({ snippet: { title, description, tags: ["Shorts", "Dukaan Math", d.item], categoryId: "27" }, status: { privacyStatus: privacy, selfDeclaredMadeForKids: false } }),
});
if (!init.ok) { console.error("Upload init failed:", init.status, await init.text()); process.exit(1); }
const loc = init.headers.get("location");
const up = await fetch(loc, { method: "PUT", headers: { "content-type": "video/mp4", "content-length": String(size) }, body: createReadStream(file), duplex: "half" });
const out = await up.json();
if (!up.ok) { console.error("Upload failed:", JSON.stringify(out)); process.exit(1); }
console.log(`Uploaded (${privacy}): https://youtube.com/shorts/${out.id}`);
