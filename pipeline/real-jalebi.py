# Jalebi Short cut from licensed Pexels footage (footage/jalebi) with a one-take voiceover (build/jalebi-real/assets/vo.wav).
import subprocess, os
W="build/jalebi-real"; F="footage/jalebi"
def run(*a): subprocess.run(a,check=True)
A,B,C=f"{F}/20590897.mp4",f"{F}/41340150.mp4",f"{F}/41340152.mp4"
# (file, source start, length) in order of the narration
cuts=[(C,0,4.4),(B,0,1.9),(A,12.4,2.4),(A,2.0,3.1),(B,3.0,2.3),(A,14.5,2.0),(B,1.9,2.4),(C,1.3,5.0),(A,0.0,2.8)]
args=["ffmpeg","-y","-loglevel","error"]
for f,s,l in cuts: args+=["-ss",str(s),"-t",str(l),"-i",f]
fl="".join(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1[v{i}];" for i in range(len(cuts)))
fl+="".join(f"[v{i}]" for i in range(len(cuts)))+f"concat=n={len(cuts)}:v=1:a=0[v]"
run(*args,"-filter_complex",fl,"-map","[v]","-c:v","libx264","-crf","20","-g","30","-pix_fmt","yuv420p",f"{W}/assets/bg.mp4")
total=round(sum(c[2] for c in cuts),2)
bounds=[0]
for c in cuts: bounds.append(round(bounds[-1]+c[2],2))
# captions: (start, end, text)
caps=[(0.05,2.1,"₹30 a plate of jalebi"),(2.1,4.4,"He keeps just ₹9?"),(4.4,6.3,"Where does it go?"),(6.3,8.8,"The batter is cheap"),(8.8,11.8,"The OIL hurts"),(11.8,14.1,"Sugar syrup"),(14.1,15.6,"Gas + colour"),(15.6,16.7,"The plate"),(16.7,18.4,"Left: ₹9"),(18.4,20.5,"90 plates a day"),(20.5,23.5,"≈ ₹24,300 a month*"),(23.5,total,"Which shop next?")]
# price stamps: (start, end, amount) and running money left
cost=[(7.5,8.8,"−₹3"),(10.3,11.8,"−₹8"),(12.1,14.1,"−₹6"),(14.2,15.4,"−₹1"),(15.8,16.7,"−₹3")]
left=[(0,7.5,30),(7.5,10.3,27),(10.3,12.1,19),(12.1,14.2,13),(14.2,15.8,12),(15.8,18.4,9)]
el=""; js=""
for i,(s,e,t) in enumerate(caps):
    el+=f'<div id="c{i}" class="abs cap clip" data-start="{s}" data-duration="{round(e-s,2)}" data-track-index="2"><span>{t}</span></div>\n'
    js+=f'tl.fromTo("#c{i} span",{{scale:1.25,opacity:0}},{{scale:1,opacity:1,duration:0.16,ease:"power3.out"}},{s});\n'
for i,(s,e,t) in enumerate(cost):
    el+=f'<div id="k{i}" class="abs cost clip" data-start="{s}" data-duration="{round(e-s,2)}" data-track-index="3"><span>{t}</span></div>\n'
    js+=f'tl.fromTo("#k{i} span",{{scale:2.6,opacity:0,rotation:-14}},{{scale:1,opacity:1,rotation:-6,duration:0.22,ease:"power4.out"}},{s});\n'
for i,(s,e,v) in enumerate(left):
    el+=f'<div id="l{i}" class="abs left clip" data-start="{s}" data-duration="{round(e-s,2)}" data-track-index="4"><span>₹{v}</span></div>\n'
    if i: js+=f'tl.fromTo("#l{i} span",{{y:-40,scale:1.3}},{{y:0,scale:1,duration:0.25,ease:"back.out(2)"}},{s});\n'
for i,b in enumerate(bounds[1:-1]):   # punch-in on every cut
    js+=f'tl.fromTo("#bg",{{scale:1.12}},{{scale:1,duration:0.35,ease:"power3.out",immediateRender:false}},{b});\n'
html=f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Helvetica Neue",Arial,sans-serif;font-weight:900;color:#fff}}
.abs{{position:absolute}} #shade{{z-index:2}} .cap,.cost,.left,#foot,#brand{{z-index:3}} #bg{{z-index:1}} #bg{{left:0;top:0;width:1080px;height:1920px;object-fit:cover}}
#shade{{left:0;top:1100px;width:1080px;height:820px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.6))}}
.cap{{left:60px;top:1330px;width:960px;text-align:center;font-size:96px;line-height:1.1}} .cap span{{display:inline-block;-webkit-text-stroke:14px #000;paint-order:stroke fill}}
.cost{{left:90px;top:820px;width:900px;text-align:center;font-size:230px;color:#ffdd33}} .cost span{{display:inline-block;-webkit-text-stroke:20px #000;paint-order:stroke fill}}
.left{{left:340px;top:200px;width:400px;text-align:center;font-size:120px}} .left span{{display:inline-block;background:#111;border-radius:70px;padding:6px 50px}}
#foot{{left:0;top:1620px;width:1080px;text-align:center;font-size:30px;-webkit-text-stroke:5px #000;paint-order:stroke fill}}
#brand{{left:0;top:130px;width:1080px;text-align:center;font-size:36px;letter-spacing:8px;-webkit-text-stroke:6px #000;paint-order:stroke fill}}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
<video id="bg" class="abs" src="assets/bg.mp4" data-start="0" data-duration="{total}" data-track-index="1" muted playsinline></video>
<div id="shade" class="abs clip" data-start="0" data-duration="{total}" data-track-index="5"></div><div id="brand" class="abs clip" data-start="0" data-duration="{total}" data-track-index="6">DUKAAN MATH</div>
{el}<div id="foot" class="abs clip" data-start="0" data-duration="{total}" data-track-index="7">*ALL COSTS ARE ESTIMATES, BEFORE RENT · FOOTAGE: PEXELS</div>
<audio id="vo" src="assets/vo.wav" data-start="0" data-duration="{round(min(total,float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{W}/assets/vo.wav"]))),2)}" data-track-index="10"></audio>
</div><script>const tl=gsap.timeline({{paused:true}});
{js}tl.to({{}},{{duration:{total}}},0);
window.__timelines["main"]=tl; tl.seek(0);</script></body></html>'''
open(f"{W}/index.html","w").write(html)
run("node",os.path.abspath(".agents/skills/hyperframes/scripts/plugin-cli.mjs"),"render","--quality","looks","-o",os.path.abspath("output/video-14-real.mp4")) if False else subprocess.run(["node",os.path.abspath(".agents/skills/hyperframes/scripts/plugin-cli.mjs"),"render","--quality","looks","-o",os.path.abspath("output/video-14-real.mp4")],cwd=W,check=True)
print("total",total)
