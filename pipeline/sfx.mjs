// Free, self-generated sound design (ffmpeg only): quiet pad bed + whoosh on scene changes + low thud on impacts.
// Keeps the narration clearly on top (everything here is very quiet).
import { execFileSync } from "node:child_process";
import { join } from "node:path";

export function makeSfx(work, { total, whooshes = [], thuds = [] }) {
  const out = join(work, "assets", "sfx.wav");
  const args = ["-v", "error", "-y"];
  const chains = [];
  const labels = [];
  // Bed: A minor-ish pad, slow tremolo, fades in/out
  args.push("-f", "lavfi", "-t", String(total), "-i", "sine=f=110:r=44100", "-f", "lavfi", "-t", String(total), "-i", "sine=f=164.81:r=44100", "-f", "lavfi", "-t", String(total), "-i", "sine=f=220:r=44100");
  chains.push(`[0][1][2]amix=inputs=3:normalize=0,volume=0.09,tremolo=f=0.35:d=0.5,afade=t=in:d=1.5,afade=t=out:st=${Math.max(0, total - 1.5)}:d=1.5[bed]`);
  labels.push("[bed]");
  let n = 3;
  whooshes.forEach((t, i) => {
    args.push("-f", "lavfi", "-t", "0.45", "-i", "anoisesrc=c=pink:r=44100:a=0.9");
    const ms = Math.max(0, Math.round((t - 0.12) * 1000));
    chains.push(`[${n}]highpass=f=500,lowpass=f=5000,afade=t=in:d=0.2,afade=t=out:st=0.2:d=0.25,volume=0.25,adelay=${ms}|${ms}[w${i}]`);
    labels.push(`[w${i}]`); n++;
  });
  thuds.forEach((t, i) => {
    args.push("-f", "lavfi", "-t", "0.6", "-i", "sine=f=58:r=44100");
    const ms = Math.max(0, Math.round(t * 1000));
    chains.push(`[${n}]afade=t=out:st=0.05:d=0.5,volume=0.6,adelay=${ms}|${ms}[h${i}]`);
    labels.push(`[h${i}]`); n++;
  });
  chains.push(`${labels.join("")}amix=inputs=${labels.length}:normalize=0,atrim=0:${total},alimiter=limit=0.8[o]`);
  args.push("-filter_complex", chains.join(";"), "-map", "[o]", "-ac", "1", out);
  execFileSync("ffmpeg", args);
  return `<audio id="sfx" src="assets/sfx.wav" data-start="0" data-duration="${total}" data-track-index="11"></audio>`;
}
