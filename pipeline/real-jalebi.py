# Jalebi Short cut from licensed Pexels footage (footage/jalebi) with a one-take voiceover (build/jalebi-real/assets/vo.wav).
import subprocess, os
W="build/jalebi-real"; F="footage/jalebi"
def run(*a): subprocess.run(a,check=True)
A,B,C=f"{F}/20590897.mp4",f"{F}/41340150.mp4",f"{F}/41340152.mp4"
import json, difflib, re
CLI=os.path.abspath(".agents/skills/hyperframes/scripts/plugin-cli.mjs")
SCRIPT=("This jalebi plate costs thirty rupees. He keeps only nine. So where does the rest go? Batter is cheap, just three rupees. "
"The oil hurts, eight rupees a plate. Six more for sugar syrup. One for gas and colour. Three for the plate. Nine rupees left. "
"But sell ninety plates a day, and that's twenty four thousand a month, before rent. Which shop should we open up next?")
vo=f"{W}/assets/vo.wav"
if not os.path.exists(f"{W}/script.txt") or open(f"{W}/script.txt").read()!=SCRIPT:
    js=f'import {{pathToFileURL}} from "node:url"; const {{speak}} = await import(pathToFileURL("{os.path.abspath("pipeline/tts.mjs")}").href); await speak({{kind:"breakdown", d:{{speed:1.08}}, text:{json.dumps(SCRIPT)}, wav:"{os.path.abspath(vo)}"}});'
    open(f"{W}/vo.mjs","w").write(js); run("node",f"{W}/vo.mjs")
    os.makedirs(f"{W}/t",exist_ok=True); run("ffmpeg","-y","-loglevel","error","-i",vo,"-ar","16000",f"{W}/t/s.wav")
    subprocess.run(["node",CLI,"transcribe","s.wav"],cwd=f"{W}/t",check=True,capture_output=True)
    open(f"{W}/script.txt","w").write(SCRIPT)
heard=json.load(open(f"{W}/t/transcript.json")); heard=heard if isinstance(heard,list) else heard["words"]
norm=lambda w: re.sub(r"[^a-z0-9]","",w.lower())
words=SCRIPT.split(); times=[None]*len(words)
for m in difflib.SequenceMatcher(None,[norm(w) for w in words],[norm(h.get("text",h.get("word",""))) for h in heard],autojunk=False).get_matching_blocks():
    for k in range(m.size): times[m.a+k]=heard[m.b+k]["start"]
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",vo]))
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
total=round(dur+0.7,2)
# scenes start on the word that names them: (start, file, source start)
scenes=[(0,A,13.6),(at("He keeps"),C,0.2),(at("So where"),A,2.0),(at("Batter"),A,12.2),(at("The oil"),A,3.6),(at("Six more"),B,1.6),
        (at("One for"),A,6.0),(at("Three for"),B,3.4),(at("Nine rupees left"),C,2.6),(at("But sell"),C,0.4),(at("and that's"),A,9.0),(at("Which shop"),A,14.2)]
cuts=[]
for i,(st,f,src) in enumerate(scenes):
    end=scenes[i+1][0] if i+1<len(scenes) else total
    n=max(1,round((end-st)/1.6)); L=(end-st)/n
    length=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
    for k in range(n):
        s0=min(src+k*L*1.3, max(0,length-L-0.05))
        cuts.append((f,round(s0,2),L,1.0 if k%2==0 else 1.18,round(st+k*L,3)))
args=["ffmpeg","-y","-loglevel","error"]
for f,s0,L,z,_ in cuts: args+=["-ss",str(s0),"-t",f"{L+0.3:.3f}","-i",f]
fl="";frames=0
for i,(f,s0,L,z,st) in enumerate(cuts):
    n=round((st+L)*30)-frames; frames+=n
    fl+=f"[{i}:v]scale={int(1080*z)//2*2}:{int(1920*z)//2*2}:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1[v{i}];"
fl+="".join(f"[v{i}]" for i in range(len(cuts)))+f"concat=n={len(cuts)}:v=1:a=0[v]"
run(*args,"-filter_complex",fl,"-map","[v]","-c:v","libx264","-crf","20","-g","30","-pix_fmt","yuv420p",f"{W}/assets/bg.mp4")
# ---- sound: self-made sizzle, soft beat, cash-register dings and cut whooshes (no third-party audio)
stamps=[(at("three rupees"),"−₹3",27),(at("eight rupees"),"−₹8",19),(at("Six more"),"−₹6",13),(at("One for"),"−₹1",12),(at("Three for"),"−₹3",9)]
def lav(expr,d,name,af=None):
    a=["ffmpeg","-y","-loglevel","error","-f","lavfi","-i",f"aevalsrc='{expr}':s=48000:d={d}"]
    if af: a+=["-af",af]
    run(*a,f"{W}/assets/{name}.wav")
lav("(random(0)-0.5)*(0.16+0.5*gt(random(1)\\,0.9985))",total,"sizzle","highpass=f=2500,lowpass=f=9000")
lav("0.5*sin(2*PI*55*t)*exp(-18*mod(t\\,0.545))+0.10*(random(0)-0.5)*exp(-60*mod(t+0.272\\,0.545))+0.07*sin(2*PI*if(lt(mod(t\\,4.36)\\,2.18)\\,220\\,196)*t)*exp(-7*mod(t\\,0.2725))",total,"beat")
lav("0.5*(sin(2*PI*1568*t)+0.7*sin(2*PI*2093*t))*exp(-9*t)",0.7,"ding")
lav("(random(0)-0.5)*sin(PI*t/0.22)",0.22,"whoosh","highpass=f=900,lowpass=f=6000")
hits=[(s,"ding",0.45) for s,_,_ in stamps]+[(at("Nine rupees left"),"ding",0.6)]+[(st,"whoosh",0.35) for st,_,_ in scenes[1:]]
a=["ffmpeg","-y","-loglevel","error","-i",vo,"-i",f"{W}/assets/sizzle.wav","-i",f"{W}/assets/beat.wav"]
for _,n,_ in hits: a+=["-i",f"{W}/assets/{n}.wav"]
m="[0:a]aresample=48000,volume=1.5[m0];[1:a]volume=0.22[m1];[2:a]volume=0.28[m2];"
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
show={"thirty":"₹30","nine.":"₹9.","three":"₹3","eight":"₹8"}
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
keep=at("He keeps")
el+=f'<div id="hook" class="abs hook clip" data-start="0" data-duration="{at("So where")}" data-track-index="8"><span>He keeps<br>only ₹9</span></div>\n'
js+='tl.fromTo("#hook span",{scale:1.5},{scale:1,duration:0.3,ease:"power4.out"},0);\n'
left=[(0,30)]+[(s0,v) for s0,_,v in stamps]
for i,(s0,v) in enumerate(left):
    e=left[i+1][0] if i+1<len(left) else at("But sell")
    el+=f'<div id="l{i}" class="abs left clip" data-start="{s0}" data-duration="{round(e-s0,2)}" data-track-index="4"><span>₹{v}</span></div>\n'
    if i: js+=f'tl.fromTo("#l{i} span",{{y:-40,scale:1.35}},{{y:0,scale:1,duration:0.25,ease:"back.out(2)"}},{s0});\n'
m0=at("twenty four")
el+=f'<div id="mon" class="abs cost clip" data-start="{m0}" data-duration="{round(at("Which shop")-m0,2)}" data-track-index="3"><span class="mon">≈ ₹24,300<small>a month*</small></span></div>\n'
js+=f'tl.fromTo("#mon span",{{scale:2,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"power4.out"}},{m0});\n'
for st,_,_ in scenes[1:]: js+=f'tl.fromTo("#bg",{{scale:1.14}},{{scale:1,duration:0.25,ease:"power3.out",immediateRender:false}},{st});\n'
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
.hook{{left:40px;top:430px;width:1000px;font-size:150px;line-height:1.05}}
.left{{left:340px;top:220px;width:400px;font-size:120px;-webkit-text-stroke:0}} .left span{{display:inline-block;background:#111;border-radius:70px;padding:6px 50px}}
#foot{{left:0;top:1620px;width:1080px;font-size:30px;-webkit-text-stroke-width:5px}}
#brand{{left:0;top:96px;width:1080px;font-size:36px;letter-spacing:8px;-webkit-text-stroke-width:6px}}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
<video id="bg" class="abs" src="assets/bg.mp4" data-start="0" data-duration="{total}" data-track-index="1" muted playsinline></video>
<div id="shade" class="abs clip" data-start="0" data-duration="{total}" data-track-index="5"></div><div id="brand" class="abs clip" data-start="0" data-duration="{total}" data-track-index="6">DUKAAN MATH</div>
{el}<div id="foot" class="abs clip" data-start="0" data-duration="{total}" data-track-index="7">*ALL COSTS ARE ESTIMATES, BEFORE RENT · FOOTAGE: PEXELS</div>
<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{total}" data-track-index="10"></audio>
</div><script>const tl=gsap.timeline({{paused:true}});
{js}tl.to({{}},{{duration:{total}}},0);
window.__timelines["main"]=tl; tl.seek(0);</script></body></html>"""
open(f"{W}/index.html","w").write(html)
subprocess.run(["node",CLI,"render","--quality","looks","-o",os.path.abspath("output/video-14-real.mp4")],cwd=W,check=True)
print("total",total,"cuts",len(cuts),"unmatched-safe words",len(words))
