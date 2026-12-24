# Dukaan Math — automated YouTube Shorts pipeline

Channel: **Dukaan Math** — how everyday Indian businesses make money, one unit at a time.
YouTube: https://www.youtube.com/channel/UCxQuXkwllN3_lyeqKx4wZ0w

One JSON file per video becomes a finished 9:16 Short: script lines, a Deepgram voiceover (local Kokoro if no key), an animated presenter and cost board, captions, and an MP4. Put `DEEPGRAM_API_KEY=` in `.env` for the Deepgram voice (Deepgram bills usage against your account credit).

## Make a video
1. Copy `data/_template.json` to `data/video-NN.json` and edit: item, price, costs, cupsPerDay, nextShops, optional `hook` (say/cap/headline) and `guessChips`.
2. Add cost sources to `sources.md` (every cost is labelled an estimate on screen).
3. `node pipeline/build.mjs data/video-NN.json` -> `output/<id>.mp4`

Examples: `data/video-01.json` (chai), `data/video-02.json` (samosa). Finished videos: `output/`.

## Setup (one time)
- Node 22+, FFmpeg, Git
- HyperFrames skills: `npx skills add heygen-com/hyperframes` (installs into `.agents/skills`)
- Python venv with Kokoro: `python3.12 -m venv .venv && .venv/bin/pip install kokoro-onnx soundfile` (the ~300 MB voice model downloads on first run)

## Upload (optional)
`node pipeline/upload.mjs data/video-NN.json` uploads via the YouTube Data API as **private** by default. Needs OAuth keys in `.env` (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`); see `UPLOAD_SETUP.md`. Secrets are git-ignored.

## Layout
- `pipeline/build.mjs` — data -> narration -> composition -> render
- `pipeline/template.html` — the video template (HyperFrames HTML + GSAP)
- `pipeline/upload.mjs` — YouTube upload
- `data/`, `output/`, `sources.md`, `script-01.md`

Cost figures are rounded estimates, not audited; see `sources.md`.

## Lalaji story format (anime-inspired)

`node pipeline/build-story.mjs stories/<id>.json` renders a 9:16 story Short: vector anime-style scenes
(cel outlines, speed lines, impact flashes, camera push), an expressive lalaji character, and a local
Kokoro voice. Facts come from public reports and are listed with caveats in `sources.md`.
Visuals are original illustrations, not real footage or real people.

Ideas queue for future episodes: Parle-G, Amul, Nirula's, Karim's, Kwality Walls, Pandit Ji ki chai.

> Before making any video also read CRAFT.md (hook, structure, sound, QA rules) and analytics-log.md.
