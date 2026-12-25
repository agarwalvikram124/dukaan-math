OWNER RULE (2026-12-26), overrides older format, voice-speed and cartoon rules: make videos ONLY in the real-footage style of pipeline/real.py specs/<id>.json (licensed footage, hook on the first frame, cuts about every 1.6 s, one-take Deepgram voiceover, word-by-word captions, self-made sound, estimates label). No cartoon or flat-drawing videos. Score each video honestly; do not upload below 8/10. New footage or photo downloads need the owner's OK: if none is approved for a topic, do not render a substitute; report the clips you want and stop.

# Craft rules for every Dukaan Math video (READ BEFORE MAKING ONE)

Distilled from reviewing public motion-graphics skill packs (text only; nothing installed or executed).
Use ideas, not their code. Add what you learn from analytics at the bottom.

## Hook (first 3 seconds decide everything)
- Line 1 must be a question or a number that creates a curiosity gap. Test: would it stop your own thumb?
- Show the first surprise within 5 seconds. Never open with a small title or a logo.
- Winner so far: short + "Why does X ...?" + a number (chai breakdown, 31s, 1,193 views).

## Structure
- 8-12 beats. Every beat must prove or answer something the previous line raised; cut any beat that doesn't.
- Last beat is a takeaway in 5 words or fewer, then the "which next?" ask.
- Length: breakdowns 30-40s, stories under ~45s.

## Visuals
- Something should move or change every 2-3 seconds. Prefer cards, props and objects moving in depth over a single bar or line.
- Equal sizes and equal gaps in grids; a lopsided layout reads as a mistake.
- Caption backing and safe zones (288-1248 px vertical, 120-888 px horizontal) stay on.

## Sound (we are still weak here: voice only)
- Add a quiet low bed and a short hit/whoosh on scene changes and the reveal; the voice must stay clearly on top. Cut the music before the voice is hard to hear.
- Use only free or self-generated audio (synthesise in ffmpeg/Python); no copyrighted tracks.

## Facts
- Every date, name and number on screen must be in sources.md first. Say "looks like"/"most accounts say" when research only shows similarity or sources conflict.
- Never invent a quote. Costs in breakdowns are labelled ESTIMATES.

## QA before upload
- Extract a frame from the middle of every beat; check cut-off text, overlaps, misspellings.
- Publish only after YouTube finishes processing.

## Learnings log (append)
- 2026-12-17: see analytics-log.md.
- 2026-12-17: Studio's Analytics hub loads only overview numbers (no viewed-vs-swiped/AVD/traffic yet at this channel size); rely on the Shorts list views. Subs +1 per ~2.4K views: add a follow CTA in the final seconds.

## Voice and length (owner decision 2026-12-17: the OLD voices were better; do not switch)
- Voice (owner, 2026-12-24): Deepgram, via pipeline/tts.mjs. Breakdown videos: aura-2-thalia-en, speed 1.05. Story videos: aura-2-orpheus-en, speed 1.0. Kokoro is only the fallback when no DEEPGRAM_API_KEY is in .env. Do not use the Indian-accent hm_omega voice (owner rejected it).
- Always check the printed total length; trim the script if it says TOO LONG (target 35-45s, Shorts limit 60s).
- Sound design is automatic via pipeline/sfx.mjs (free, ffmpeg-generated): quiet bed, whoosh per scene change, thud on impact/profit.

## Fixed branding (owner instruction 2026-12-17: DO NOT change)
- Channel/brand name stays "Dukaan Math" (channel itself is still named "dukan math"; do not rename it unless the owner says so).
- The on-screen brand label stays exactly: breakdown videos "DUKAAN MATH"; story videos "DUKAAN MATH · LALAJI STORIES". Never replace or restyle it; per-video headlines go in the separate headline line below it.
- Keep the #DukaanMath tag in every description.

- Owner rule (2026-12-25): every video must SHOW what the product looks like, animated, not only numbers or generic props. Breakdowns: an art file (pipeline/art-<item>.html, set "art" and "template":"midcentury" in the data JSON; art-jalebi.html is the example) showing the item being made. Stories: a product drawing in template-story.html's PR list, used as the first prop of every beat.
