# 18-22 s cut of an existing breakdown: drops and reorders sentences of its one-take voiceover, so no new voice is needed.
# Usage: python3 pipeline/short.py <id> [...]  -> voice/gemini/<id>-s.wav and specs/<id>-s.json, then run pipeline/real.py on the spec.
import json, os, re, subprocess, sys, difflib, tempfile, shutil

CLI = os.path.abspath(".agents/skills/hyperframes/scripts/plugin-cli.mjs")
# costs = sentence numbers, surprising cost first; opener = close moving shot for frame 1; drop_q = cut the closing question
PLAN = {
    "haircut":       dict(head=[0, 1], costs=[3, 4, 5, 6, 7], tail=[9, 10], opener=("haircut/41305011", 1)),
    "nimbu-soda":    dict(head=[0, 1], costs=[3, 4, 6, 7, 8], tail=[10, 11], opener=("soda/36892115", 9), with_first={4: [5]}),
    "chole-bhature": dict(head=[0, 1], costs=[4, 5, 3, 7, 6], tail=[9, 10], opener=("bhature/38107325", 0), cut_at={2: 4.89}),
    "omelette":      dict(head=[0, 1], costs=[3, 6, 4, 5, 7], tail=[9, 10], opener=("omelette/6289315", 0)),
    "press-wala":    dict(head=[0, 1], costs=[3, 4, 5, 6], tail=[8, 9], opener=("ironing/36302139", 1)),
    "cobbler":       dict(head=[0, 1], costs=[3, 4, 6, 5, 7], tail=[9, 10], opener=("cobbler/38360033", 0)),
    "maggi":         dict(head=[0], costs=[2, 3, 4, 5, 6], tail=[8, 9], opener=("maggi/34711976", 0)),
    "tailor":        dict(head=[1], costs=[4, 5, 3, 6], tail=[8, 9], opener=("tailor/36302128", 0), cut_at={7: 16.39}),
}
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def word_times(wav, words):
    d = tempfile.mkdtemp()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ar", "16000", f"{d}/s.wav"], check=True)
    subprocess.run(["node", CLI, "transcribe", "s.wav"], cwd=d, check=True, capture_output=True)
    heard = json.load(open(f"{d}/transcript.json"))
    heard = heard if isinstance(heard, list) else heard["words"]
    shutil.rmtree(d)
    times = [None] * len(words)
    for m in difflib.SequenceMatcher(None, [norm(w) for w in words], [norm(h.get("text", h.get("word", ""))) for h in heard], autojunk=False).get_matching_blocks():
        for k in range(m.size):
            times[m.a + k] = heard[m.b + k]["start"]
    return times


def silences(wav):
    log = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=noise=-35dB:d=0.1", "-f", "null", "-"], capture_output=True, text=True).stderr
    a = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    b = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(a, b))


for vid in sys.argv[1:]:
    P, S = PLAN[vid], json.load(open(f"specs/{vid}.json"))
    wav = f"voice/gemini/{vid}.wav"
    sents = re.findall(r"[^.?!]+[.?!]", S["script"])
    sents = [s.strip() for s in sents]
    words = S["script"].split()
    first = []  # index of each sentence's first word
    n = 0
    for s in sents:
        first.append(n)
        n += len(s.split())
    times, gaps = word_times(wav, words), silences(wav)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
    cut = [0.0]  # start of each sentence: the pause nearest to its first heard word
    for i in range(1, len(sents)):
        t = next((times[k] - (k - first[i]) * 0.3 for k in range(first[i], len(words)) if times[k] is not None), None)
        mids = [(a + b) / 2 for a, b in gaps if (a + b) / 2 > cut[-1] + 0.3]
        cut.append(min(mids, key=lambda m: abs(m - t)))
    cut.append(dur)
    for i, t in P.get("cut_at", {}).items():  # hand-corrected joins, checked by transcribing the result
        cut[i] = t
    order = list(P["head"])
    for c in P["costs"]:
        order += [c] + P.get("with_first", {}).get(c, [])
    order += P["tail"]
    fl = "".join(f"[0:a]atrim={cut[i]:.3f}:{cut[i+1]:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={cut[i+1]-cut[i]-0.01:.3f}:d=0.01[a{k}];" for k, i in enumerate(order))
    fl += "".join(f"[a{k}]" for k in range(len(order))) + f"concat=n={len(order)}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-filter_complex", fl, "-map", "[a]", f"voice/gemini/{vid}-s.wav"], check=True)

    def sentence_of(phrase):
        p = [norm(w) for w in phrase.split()]
        i = next(k for k in range(len(words)) if [norm(w) for w in words[k:k + len(p)]] == p)
        return max(j for j in range(len(sents)) if first[j] <= i), i

    placed = [(sentence_of(sc[0]), sc) for sc in S["scenes"] if sc[0]]
    scenes = [["", f"footage/{P['opener'][0]}.mp4", P["opener"][1]]]
    for i in order:
        here = sorted((w, sc) for (j, w), sc in placed if j == i)
        if i != order[0] and (not here or here[0][0] != first[i]):
            here.insert(0, (first[i], [" ".join(sents[i].split()[:2]).rstrip(".,?")] + scenes[-1][1:]))
        scenes += [sc for _, sc in here]
    amount = {sentence_of(st[0])[0]: (st, int(re.sub(r"\D", "", st[1]))) for st in S["stamps"]}
    left, stamps = S["price"], []
    for c in P["costs"]:
        st, v = amount[c]
        left -= v
        stamps.append([st[0], st[1], left])
    assert left == S["stamps"][-1][2], (vid, left)
    out = dict(S, id=f"{vid}-s", script=" ".join(sents[i] for i in order), scenes=scenes, stamps=stamps,
               hook_end=stamps[0][0])
    if "speech" in out:
        del out["speech"]
    if not any(out["end_phrase"].lower() in sents[i].lower() for i in order):
        out["end_phrase"] = ""
    json.dump(out, open(f"specs/{vid}-s.json", "w"), indent=1, ensure_ascii=False)
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"voice/gemini/{vid}-s.wav"]))
    print(vid, f"{dur:.1f}s -> {total:.1f}s |", out["script"])
