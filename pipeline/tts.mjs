// Narration: Deepgram Aura when DEEPGRAM_API_KEY is in .env (or the environment), else local Kokoro with a warning.
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync, unlinkSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const envFile = join(ROOT, ".env");
const fromFile = existsSync(envFile) ? readFileSync(envFile, "utf8").match(/^DEEPGRAM_API_KEY=(.*)$/m)?.[1] : "";
const KEY = (process.env.DEEPGRAM_API_KEY || fromFile || "").trim().replace(/^["']|["']$/g, "");

// kind: "breakdown" (female voice) or "story" (male voice)
const MODELS = { breakdown: "aura-2-thalia-en", story: "aura-2-orpheus-en" };

export function voiceTag(kind, d) {
  if (KEY) return "deepgram:" + (d.deepgramVoice || MODELS[kind]);
  return d.voice || (kind === "story" ? "am_adam" : "af_heart");
}

export async function speak({ kind, d, text, wav, cli, env }) {
  const speed = d.speed || (kind === "story" ? 1.0 : 1.05);
  if (!KEY) {
    console.warn("WARNING: no DEEPGRAM_API_KEY in .env, using the old Kokoro voice");
    execFileSync("node", [cli, "tts", text, "--voice", voiceTag(kind, d), "--speed", String(speed), "-o", wav], { env, stdio: "inherit" });
    return;
  }
  const model = d.deepgramVoice || MODELS[kind];
  const res = await fetch(`https://api.deepgram.com/v1/speak?model=${model}&encoding=linear16&container=wav&sample_rate=24000`, {
    method: "POST",
    headers: { Authorization: `Token ${KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  if (!res.ok) throw new Error(`Deepgram TTS failed: ${res.status} ${(await res.text()).slice(0, 200)}`);
  const raw = wav + ".raw.wav";
  writeFileSync(raw, Buffer.from(await res.arrayBuffer()));
  // Re-encode so the WAV header has a correct duration, and apply the speaking speed.
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", raw, "-af", `atempo=${speed}`, wav]);
  unlinkSync(raw);
}
