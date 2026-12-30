# Jalebi Short cut from licensed Pexels footage (footage/jalebi) with a one-take voiceover (build/jalebi-real/assets/vo.wav).
import subprocess, os, sys, shutil
S=__import__("json").load(open(sys.argv[1]))
W="build/real-"+S["id"]; OUT=os.path.abspath(f"output/{S['id']}.mp4")
os.makedirs(W+"/assets",exist_ok=True); os.makedirs("output",exist_ok=True)
for f in ("hyperframes.json","meta.json","package.json"): shutil.copy("video01/"+f,W)
def run(*a): subprocess.run(a,check=True)
import json, difflib, re
CLI=os.path.abspath(".agents/skills/hyperframes/scripts/plugin-cli.mjs")
SCRIPT=S["script"]
STORY=S.get("kind")=="story"
KIND,SPEED=("story",1.04) if STORY else ("breakdown",1.08)
SPEECH=S.get("speech",SCRIPT)
vo=f"{W}/assets/vo.wav"
GEM=f"voice/gemini/{S['id']}.wav"
if not os.path.exists(GEM): raise SystemExit("missing Gemini voiceover "+GEM)
run("ffmpeg","-y","-loglevel","error","-i",GEM,"-ar","48000","-ac","1",vo)
os.makedirs(f"{W}/t",exist_ok=True); run("ffmpeg","-y","-loglevel","error","-i",vo,"-ar","16000",f"{W}/t/s.wav")
if "lines" not in S: subprocess.run(["node",CLI,"transcribe","s.wav"],cwd=f"{W}/t",check=True,capture_output=True)
heard=[] if "lines" in S else json.load(open(f"{W}/t/transcript.json")); heard=heard if isinstance(heard,list) else heard["words"]
norm=lambda w: re.sub(r"[^a-z0-9]","",w.lower())
words=SCRIPT.split(); times=[None]*len(words)
for m in difflib.SequenceMatcher(None,[norm(w) for w in words],[norm(h.get("text",h.get("word",""))) for h in heard],autojunk=False).get_matching_blocks():
    for k in range(m.size): times[m.a+k]=heard[m.b+k]["start"]
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",vo]))
if "lines" in S:
    words=[w for l in S["lines"] for w in l.split()]; times=[]
    for i,l in enumerate(S["lines"]):
        a=S["starts"][i]; b=S["starts"][i+1] if i+1<len(S["lines"]) else dur
        n=[len(w)+2 for w in l.split()]
        times+=[a+0.05+(b-a-0.3)*sum(n[:k])/sum(n) for k in range(len(n))]
# fill unmatched words evenly between their matched neighbours
if times[0] is None: times[0]=0.05
i=0
while i<len(words):
    if times[i] is None:
        j=i
        while j<len(words) and times[j] is None: j+=1
        a=times[i-1]; b=times[j] if j<len(words) else dur
        for k in range(i,j): times[k]=a+(b-a)*(k-i+1)/(j-i+1)
        i=j
    else: i+=1
def at(phrase):
    p=[norm(w) for w in phrase.split()]
    for i in range(len(words)):
        if [norm(w) for w in words[i:i+len(p)]]==p: return round(times[i],2)
    raise SystemExit("phrase not found: "+phrase)
if dur<len(words)*0.2: raise SystemExit("voiceover came back cut short; regenerate it")
total=round(dur+0.7,2)
scenes=[(0 if not ph else at(ph),f,src) for ph,f,src in S["scenes"]]
cuts=[]
for i,(st,f,src) in enumerate(scenes):
    end=scenes[i+1][0] if i+1<len(scenes) else total
    L=end-st   # one continuous shot per line: no jump cuts inside a clip
    length=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
    cuts.append((f,round(min(src,max(0,length-L-0.05)),2),L,i%2,round(st,3)))
# opening: first cut at 1.4s (hard punch-in) and a faster push on frame 1
if cuts[0][2]>1.8:
    f,s0,L,_,_=cuts[0]
    cuts[0:1]=[(f,s0,1.4,0,0.0),(f,round(s0+1.4,2),L-1.4,2,1.4)]
args=["ffmpeg","-y","-loglevel","error"]
for f,s0,L,z,_ in cuts: args+=["-ss",str(s0),"-t",f"{L+0.3:.3f}","-i",f]
fl="";frames=0
for i,(f,s0,L,z,st) in enumerate(cuts):
    n=round((st+L)*30)-frames; frames+=n
    p=f"on/{max(n-1,1)}" if z!=1 else f"(1-on/{max(n-1,1)})"   # slow push in, then slow pull out, alternating
    zoom=f"1.5+0.1*{p}" if z==2 else (f"1+0.18*{p}" if i==0 else f"1+0.07*{p}")
    fl+=f"[{i}:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,fps=30,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={n},setpts=PTS-STARTPTS,zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1[v{i}];"
fl+="".join(f"[v{i}]" for i in range(len(cuts)))+f"concat=n={len(cuts)}:v=1:a=0[v]"
run(*args,"-filter_complex",fl,"-map","[v]","-c:v","libx264","-crf","20","-g","30","-pix_fmt","yuv420p",f"{W}/assets/bg.mp4")
# ---- sound: self-made sizzle, soft beat, cash-register dings and cut whooshes (no third-party audio)
stamps=[(at(ph),lab,v) for ph,lab,v in S["stamps"]]
def lav(expr,d,name,af=None):
    a=["ffmpeg","-y","-loglevel","error","-f","lavfi","-i",f"aevalsrc='{expr}':s=48000:d={d}"]
    if af: a+=["-af",af]
    run(*a,f"{W}/assets/{name}.wav")
lav("(random(0)-0.5)*(0.16+0.5*gt(random(1)\\,0.9985))",total,"sizzle","highpass=f=2500,lowpass=f=9000")
lav("0.5*sin(2*PI*55*t)*exp(-18*mod(t\\,0.545))+0.10*(random(0)-0.5)*exp(-60*mod(t+0.272\\,0.545))+0.07*sin(2*PI*if(lt(mod(t\\,4.36)\\,2.18)\\,220\\,196)*t)*exp(-7*mod(t\\,0.2725))",total,"beat")
lav("0.5*(sin(2*PI*1568*t)+0.7*sin(2*PI*2093*t))*exp(-9*t)",0.7,"ding")
lav("(random(0)-0.5)*sin(PI*t/0.22)",0.22,"whoosh","highpass=f=900,lowpass=f=6000")
hits=[]   # no transition or stamp sound effects: the owner found them weird
a=["ffmpeg","-y","-loglevel","error","-i",vo,"-i",f"{W}/assets/sizzle.wav","-i",f"{W}/assets/beat.wav"]
for _,n,_ in hits: a+=["-i",f"{W}/assets/{n}.wav"]
m=f"[0:a]aresample=48000,volume=1.5[m0];[1:a]volume={S.get('sizzle',0.22)}[m1];[2:a]volume=0.14[m2];"
for k,(s0,_,v) in enumerate(hits): m+=f"[{k+3}:a]adelay={int(s0*1000)}:all=1,volume={v}[m{k+3}];"
m+="".join(f"[m{k}]" for k in range(len(hits)+3))+f"amix=inputs={len(hits)+3}:normalize=0:duration=longest,atrim=0:{total},loudnorm=I=-14:TP=-1.5[a]"
run(*a,"-filter_complex",m,"-map","[a]","-ar","48000",f"{W}/assets/mix.wav")
# ---- overlays: word-by-word captions in groups of up to three, price stamps, money left
groups=[];g=[]
for i,w in enumerate(words):
    g.append(i)
    if len(g)==3 or w[-1] in ".,?": groups.append(g); g=[]
if g: groups.append(g)
el="";js=""
for gi,g in enumerate(groups):
    s0=round(times[g[0]],2) if gi else 0.0
    e=round(times[groups[gi+1][0]],2) if gi+1<len(groups) else total
    spans="".join(f'<span id="w{i}">{words[i].upper()}</span> ' for i in g)
    el+=f'<div id="c{gi}" class="abs cap clip" data-start="{s0}" data-duration="{round(e-s0,2)}" data-track-index="2">{spans}</div>\n'
    for i in g:
        t=round(times[i],2)
        js+=f'tl.fromTo("#w{i}",{{color:"#ffffff",scale:1}},{{color:"#ffdd33",scale:1.06,duration:0.08}},{t});tl.to("#w{i}",{{color:"#ffffff",scale:1,duration:0.08}},{round(t+0.3,2)});\n'
for i,(s0,t,_) in enumerate(stamps):
    e=round(min(s0+1.3,stamps[i+1][0] if i+1<len(stamps) else s0+1.3),2)
    el+=f'<div id="k{i}" class="abs cost clip" data-start="{s0}" data-duration="{round(e-s0,2)}" data-track-index="3"><span>{t}</span></div>\n'
    js+=f'tl.fromTo("#k{i} span",{{scale:2.8,opacity:0,rotation:-16}},{{scale:1,opacity:1,rotation:-6,duration:0.2,ease:"power4.out"}},{s0});\n'
el+=f'<div id="hook" class="abs hook clip" data-start="0" data-duration="{at(S["hook_end"])}" data-track-index="8"><span>{S["hook"]}</span></div>\n'
js+='tl.fromTo("#hook span",{scale:1.08},{scale:1,duration:0.3,ease:"power4.out"},0);\n'
left=[] if STORY else [(0,S["price"])]+[(s0,v) for s0,_,v in stamps]
for i,(s0,v) in enumerate(left):
    e=left[i+1][0] if i+1<len(left) else at(S["volume_phrase"])
    el+=f'<div id="l{i}" class="abs left clip" data-start="{s0}" data-duration="{round(e-s0,2)}" data-track-index="4"><span>₹{v}</span></div>\n'
    if i: js+=f'tl.fromTo("#l{i} span",{{y:-40,scale:1.35}},{{y:0,scale:1,duration:0.25,ease:"back.out(2)"}},{s0});\n'
if not STORY:
    m0=at(S["month_phrase"])
    el+=f'<div id="mon" class="abs cost clip" data-start="{m0}" data-duration="{round((at(S["end_phrase"]) if S["end_phrase"] else total)-m0,2)}" data-track-index="3"><span class="mon">≈ {S["month"]}<small>a month*</small></span></div>\n'
    js+=f'tl.fromTo("#mon span",{{scale:2,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"power4.out"}},{m0});\n'
PH=S.get("photo")   # the real person, from a freely licensed photo, with credit
if PH:
    shutil.copy(PH["file"],W+"/assets/photo.jpg")
    for i,(a0,a1) in enumerate(PH["show"]):
        s0=at(a0) if a0 else 0.0; e=at(a1) if a1 else total
        el+=f'<div id="p{i}" class="abs photo clip" data-start="{s0}" data-duration="{round(e-s0,2)}" data-track-index="9"><img src="assets/photo.jpg"/><div>{PH["name"]}</div></div>\n'
        js+=f'tl.fromTo("#p{i} img",{{scale:1.06}},{{scale:1,duration:0.4,ease:"power3.out"}},{s0});\n'
BRAND="DUKAAN MATH · LALAJI STORIES" if STORY else "DUKAAN MATH"
FOOT="FOOTAGE: PEXELS (ILLUSTRATIVE) · FACTS: WIKIPEDIA" if STORY else "*ALL COSTS ARE ESTIMATES" + ("" if re.search(r"(shop|space) rent|rent and power",SCRIPT,re.I) else ", BEFORE RENT") + " · FOOTAGE: PEXELS"
PCSS=""
if PH:
    FOOT+="<br>PHOTO: "+PH["credit"]
    PCSS=".photo{left:250px;top:170px;width:580px;z-index:3;text-align:center} .photo img{width:580px;height:738px;object-fit:cover;border:10px solid #fff;border-radius:24px} .photo div{display:inline-block;background:#111;border-radius:40px;padding:8px 30px;font-size:40px;margin-top:8px} .hook{top:1010px!important;font-size:112px!important}"
html=f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Helvetica Neue",Arial,sans-serif;font-weight:900;color:#fff}}
.abs{{position:absolute}} #bg{{left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:1}}
#shade{{left:0;top:1100px;width:1080px;height:820px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.6));z-index:2}}
.cap,.cost,.left,.hook,#foot,#brand{{z-index:3;-webkit-text-stroke:14px #000;paint-order:stroke fill;text-align:center}}
.cap{{left:40px;top:1300px;width:1000px;font-size:92px;line-height:1.2}} .cap span,.cost span,.hook span{{display:inline-block}} .cap span{{margin:0 14px}}
.cost{{left:40px;top:760px;width:1000px;font-size:230px;color:#ffdd33;-webkit-text-stroke-width:20px}}
.mon{{font-size:170px;line-height:1}} .mon small{{display:block;font-size:80px;color:#fff}}
.hook{{left:40px;top:430px;width:1000px;font-size:136px;line-height:1.05;text-transform:uppercase}}
.left{{left:340px;top:220px;width:400px;font-size:120px;-webkit-text-stroke:0}} .left span{{display:inline-block;background:#111;border-radius:70px;padding:6px 50px}}
#foot{{left:0;top:1620px;width:1080px;font-size:30px;-webkit-text-stroke-width:5px}}
#brand{{left:0;top:96px;width:1080px;font-size:36px;letter-spacing:8px;-webkit-text-stroke-width:6px}}
{PCSS}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
<video id="bg" class="abs" src="assets/bg.mp4" data-start="0" data-duration="{total}" data-track-index="1" muted playsinline></video>
<div id="shade" class="abs clip" data-start="0" data-duration="{total}" data-track-index="5"></div><div id="brand" class="abs clip" data-start="0" data-duration="{total}" data-track-index="6">{BRAND}</div>
{el}<div id="foot" class="abs clip" data-start="0" data-duration="{total}" data-track-index="7">{FOOT}</div>
<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{total}" data-track-index="10"></audio>
</div><script>const tl=gsap.timeline({{paused:true}});
{js}tl.to({{}},{{duration:{total}}},0);
window.__timelines["main"]=tl; tl.seek(0);</script></body></html>"""
open(f"{W}/index.html","w").write(html)
subprocess.run(["node",CLI,"render","--quality","looks","-o",OUT],cwd=W,check=True)
print("total",total,"cuts",len(cuts),"unmatched-safe words",len(words))
