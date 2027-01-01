#!/usr/bin/env python3
"""Controleert de app voor een commit. Nodig: Python met Playwright (Chromium of Chrome).

    python3 tests/test.py
"""
import functools, http.server, json, os, re, subprocess, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "public")
LANGS = ["nl", "en", "fr", "de"]
fouten = []


def check(naam, problemen):
    print(("ok    " if not problemen else "FOUT  ") + naam)
    for p in list(problemen)[:10]:
        print("        " + str(p))
    if problemen:
        fouten.append(naam)


class Stil(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Stil, directory=PUB))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"

# 1. geen geheimen of rommel in git
files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
files = [f for f in files if f and os.path.exists(os.path.join(ROOT, f))]
bad = [f for f in files if re.search(r"(^|/)\.env|\.jks$|\.DS_Store$|\.apk$", f)]
for f in files:
    if f.endswith((".html", ".js", ".mjs", ".json", ".py", ".sh", ".java", ".md", ".xml")):
        t = open(os.path.join(ROOT, f), encoding="utf8", errors="ignore").read()
        if re.search(r"\bsk_[a-f0-9]{30,}|client_secret['\"]?\s*[:=]\s*['\"][a-f0-9]{30,}", t):
            bad.append("mogelijke sleutel in " + f)
check("geen geheimen of rommelbestanden", bad)

with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"))
    js = []

    def page(w=1280, h=720, url=URL):
        g = b.new_page(viewport={"width": w, "height": h})
        g.on("pageerror", lambda e: js.append(str(e)[:200]))
        g.goto(url)
        g.wait_for_timeout(300)
        return g

    g = page()
    ids, alle = g.evaluate("[IDS,ALLX]")

    # 2. elke oefening is volledig
    check(f"{len(alle)} oefeningen hebben naam, uitleg, tempo en spieren in 4 talen", g.evaluate("""L=>{const o=[];for(const e of ALLX){
      if(!(PER[e]>0))o.push(e+': geen tempo');if(!(EX[e].m||[]).length)o.push(e+': geen spieren');
      for(const l of L){if(!TEXT[l].ex[e])o.push(e+': naam '+l);if(!TEXT[l].cue[e])o.push(e+': korte tip '+l);
        const i=INFO[e]&&INFO[e][l];if(!i||!i.how||(i.err||[]).length<3)o.push(e+': uitleg '+l)}}return o}""", LANGS))
    check("elke beweging tekent zonder fouten", g.evaluate("""()=>{const o=[];for(const e of ALLX)for(let i=0;i<30;i++){ex=e;
      try{draw(pose(e,i/30),.03);if(/NaN|undefined|Infinity/.test(fig.innerHTML))throw Error('ongeldige waarde')}catch(x){o.push(e+' '+i+': '+x.message);break}}return o}"""))

    check("elk dansje en elke boze aftocht tekent zonder fouten", g.evaluate("""()=>{const o=[];ex='squat';for(const [b,L] of [[false,DANCES],[true,EXITS]])for(let v=0;v<L.length;v++)for(let T=0;T<6;T+=.1){DN.on=true;DN.bye=b;DN.v=v;
      try{draw(dancePose(T),.03);if(/NaN|undefined|Infinity/.test(fig.innerHTML))throw Error('ongeldige waarde')}catch(x){o.push((b?'aftocht ':'dansje ')+v+' '+T.toFixed(1)+': '+x.message);break}}DN.on=false;return o}"""))
    check("elke oefening speelt in de bibliotheek op haar eigen tempo", g.evaluate("""()=>ALLX.filter(e=>{document.querySelector('#exsel [data-e="'+e+'"]').onclick();return Math.abs(period-PER[e])>.01}).map(e=>e+': '+period+' s in plaats van '+PER[e]+' s')"""))

    # 3. bestanden die bij een oefening horen
    mis = [f"img/{e}.jpg" for e in sorted({x.replace("-been", "") for x in alle}) if not os.path.exists(f"{PUB}/img/{e}.jpg")]
    mis += [f"tv/{d}/{e}.mp4" for d in "nw" for e in alle + ["stand", "stand-stoel", "stand-rol"] + [n + (str(i + 1) if i else "") for n, m in zip(("dance", "bye"), g.evaluate("[DANCES.length,EXITS.length]")) for i in range(m)] if not os.path.exists(f"{PUB}/tv/{d}/{e}.mp4")]
    check("foto's en tv-filmpjes aanwezig", mis)
    man = json.load(open(f"{PUB}/audio/manifest.json"))["langs"]
    check("stemclip voor naam en twee tips van elke oefening", [f"{l}: {k} {e}" for l in LANGS for k in ("name", "tips", "tips2") for e in ids if e not in man[l][k]])
    check("elke stemclip in de inhoudstafel bestaat, in de vier talen evenveel", [f"{l}/{f}" for l in LANGS for v in man[l].values() for f in (v if isinstance(v, list) else v.values()) if not os.path.exists(f"{PUB}/audio/{l}/{f}")]
          + [f"{l}: {k}" for l in LANGS for k in man["nl"] if len(man[l].get(k, [])) != len(man["nl"][k])])
    check("Claire wisselt af: tips, grapjes en complimenten", g.evaluate("""()=>{const o=[],was=W.so;W.so={a:true,t:true,j:true,b:true};W.narr=true;W.mute=false;const oud=vPlay;let L=[];vPlay=f=>{L.push(f[0])};
      for(const [pos,arm,slow,lvl] of [['st','',false,1],['st','',false,2],['s','',false,1],['w','l',true,1]]){Object.assign(CFG,{pos,arm,leg:'',slow,lvl,min:30,prog:'mix',mode:'int',eq:[]});let som=0;
        for(let n=0;n<20;n++){vRun();L=[];let vorig='',dubbel=0;for(const s of buildSegs()){if(s.type==='ready')continue;vPlan(s);for(const e of W.ev){if(e.at>s.dur-4)o.push(pos+': te laat '+e.k+' '+e.at.toFixed(0)+'/'+s.dur);if(e.k!=='tip'){if(e.k===vorig)dubbel++;vorig=e.k}W.el=e.at+.1;vNarr(s)}}
          if(dubbel)o.push(pos+': twee keer na elkaar dezelfde soort');if(L.filter(f=>!f).length>2)o.push(pos+': te vaak niets te zeggen');L=L.filter(f=>f);L.forEach((f,i)=>{const j=L.indexOf(f,i+1);if(j>0&&j-i<10)o.push(pos+': te snel herhaald '+f)});
          if(L.some(f=>!vOk(f)))o.push(pos+': ongepaste zin');if(pos==='st'&&L.some(f=>/^(zit|kalm)_/.test(f)))o.push('zittende zin bij staan');som+=L.filter(f=>!f.startsWith('tip')).length}
        som/=20;if(som<8||som>70)o.push(pos+' niveau '+lvl+': gemiddeld '+som+' opmerkingen in 30 min')}
      vPlay=oud;W.so=was;W.ev=[];adSet({pos:'st',arm:'',leg:'',slow:false});return [...new Set(o)]}"""))

    # 4. elk programma levert een workout, zonder twee keer dezelfde oefening na elkaar
    check("programma's op elk niveau", g.evaluate("""()=>{const o=[];for(const lvl of [0,1,2,3])for(const pr of Object.keys(PROG)){CFG.lvl=lvl;CFG.prog=pr;CFG.eq=[];CFG.mode='int';wStart();
      const w=W.segs.filter(s=>s.type==='work').map(s=>s.ex);if(w.length<5)o.push(pr+' niveau '+lvl+': '+w.length+' oefeningen');if(w.some(e=>!IDS.includes(e)))o.push(pr+': onbekende oefening');
      for(let i=1;i<w.length;i++)if(w[i]===w[i-1]){o.push(pr+' niveau '+lvl+': '+w[i]+' twee keer na elkaar');break}}return o}"""))
    # elke aanpassing (houding, arm, been, rustig tempo) geeft een volledige workout met enkel oefeningen die passen
    check("aanpassingen geven altijd een passende workout", g.evaluate("""()=>{const o=new Set(),no=JUMPX.concat('pike','plankup');for(const pos of ['st','s','w'])for(const arm of ['','l','r'])for(const leg of pos==='s'?['','l','r']:[''])for(const slow of [false,true])
      for(const mode of ['int','z2'])for(const lvl of slow||mode==='z2'?[1]:[0,1,2,3])for(const prog of Object.keys(PROG))for(const eq of [[],['db'],['db','kb','band']]){Object.assign(CFG,{pos,arm,leg,slow,mode,lvl,prog,eq,min:20});wStart();
        const n=[pos,arm||'2',leg||'2',slow?'rustig':'niveau '+lvl,mode,prog,eq.length].join(' '),w=W.segs.filter(s=>s.type==='work').map(s=>s.ex),F=(c,t)=>{if(c)o.add(n+': '+t)};
        F(w.length<5,w.length+' oefeningen');F(new Set(w).size<(mode==='z2'?4:5),'te weinig variatie: '+new Set(w).size);F(w.some((e,i)=>e===w[i-1]),'twee keer na elkaar');F(slow&&wzOn(),'waanzin');const mn=plan().total/60;F(pos+arm+leg!=='st'&&Math.abs(mn-20)>3.2,'duurt '+mn.toFixed(1)+' min');
        for(const e of new Set(w)){const E=EX[e],b=bs(e);F(pos==='st'?E.seat:pos==='w'?E.seat!=='w':E.seat!=='s',e+' past niet bij de houding');F(arm&&E.one!=='arm'&&!LEG1.includes(b),e+' vraagt twee armen');F(leg&&LEG1.includes(b)&&E.one!=='leg',e+' vraagt twee benen');
          F(E.one==='arm'&&!arm||E.one==='leg'&&!leg,e+' voor niets aangepast');F((slow||(mode==='int'&&!lvl))&&no.includes(b),e+' is te zwaar');F(slow&&FLOORX.includes(b),e+' is op de vloer');ex=e;F(mirOn()!==(E.one==='arm'&&arm==='l'||E.one==='leg'&&leg==='l'),e+' verkeerde kant')}}
      Object.assign(CFG,{pos:'st',arm:'',leg:'',slow:false,mode:'int',lvl:1,prog:'mix',eq:[]});W.on=false;return [...o]}"""))
    g.close()

    # 5. icoonknoppen altijd in beeld
    bad = []
    for naam, w, h, full in [("venster", 1280, 720, 0), ("volledig scherm", 1920, 1080, 1), ("telefoon", 375, 667, 0), ("telefoon volledig", 375, 667, 1)]:
        g = page(w, h)
        g.evaluate("full=>{if(full)Element.prototype.requestFullscreen=undefined;wStart();if(full)fsToggle(true)}", full)
        g.wait_for_timeout(200)
        for i in ("fprev", "fplay", "fnext", "fmute", "fstop"):
            r = g.evaluate("i=>{const r=document.getElementById(i).getBoundingClientRect();return [r.width,r.x,r.y,r.right,r.bottom]}", i)
            if r[0] < 24 or r[1] < 0 or r[2] < 0 or r[3] > w or r[4] > h:
                bad.append(f"{naam}: {i} niet in beeld {[round(x) for x in r]}")
        g.close()
    check("icoonknoppen in beeld op elk scherm", bad)
    bad = []
    for naam, w, h in [("laptop", 1280, 720), ("tablet", 1024, 768), ("telefoon", 375, 629), ("telefoon liggend", 844, 390)]:
        g = page(w, h)
        for l in LANGS:
            r = g.evaluate("l=>{setLang(l);return ['wstartfs','upd','libopen','qst','qsnd'].map(i=>{const r=document.getElementById(i).getBoundingClientRect();return [r.top,r.right,r.bottom]})}", l)
            bad += [f"{naam} {l}: {x}" for x in g.evaluate("""()=>{window.LTV={touch:true,key(){},back(){}};hrUi();appUpdate('ready','9.9');const o=[],c=document.getElementById('wstartfs');if(c.scrollWidth>c.clientWidth)o.push('tekst startknop past niet');
              HR.dev={gatt:{}};hrSet(188);hrUi();const h=document.getElementById('qhr');if(!h.classList.contains('ok')||h.textContent!=='188')o.push('hartknop toont geen hartslag');
              HR.cur=null;hrUi();if(!h.classList.contains('bad'))o.push('weggevallen hartslag is niet rood');hrStop0();hrUi();if(h.classList.contains('bad')||h.classList.contains('ok'))o.push('hartknop niet neutraal');
              for(const k of ['snd','hr','st','up','ad']){if(k==='ad')adSet({pos:'s',arm:'l',leg:'r',slow:true});document.getElementById('hrmsg').textContent=HT[lang].fail;SV.msg=ST[lang].noperm;sUi();qpOpen(k);const r=document.getElementById('qp').getBoundingClientRect();if(r.top<0||r.left<0||r.right>innerWidth||r.bottom>innerHeight)o.push('venster '+k+' valt buiten beeld');qpClose()}
              const ab=document.getElementById('adb').getBoundingClientRect();if(ab.right>innerWidth-10||ab.width<60)o.push('knop Aanpassen past niet');adSet({pos:'st',arm:'',leg:'',slow:false});SV.msg='';sUi();if(!document.getElementById('upd').offsetWidth)o.push('updateknop niet in beeld');appUpdate('ready','');if(document.getElementById('upd').offsetWidth)o.push('updateknop zonder update');if(!h.offsetWidth)o.push('hartknop niet in beeld');return o}""".replace("hrStop0()", "HR.dev=null;HR.seen=false"))]
            if any(x[0] < 0 or x[1] > w or x[2] > h for x in r):
                bad.append(f"{naam} {l}: {[[round(v) for v in x] for x in r]}")
        g.close()
    check("beginscherm past zonder scrollen", bad)

    # beeld naast de keuzes: elke combinatie tekent, en de workout-tekening blijft ongemoeid
    g = page()
    check("beginbeeld volgt duur, niveau, programma en materiaal", g.evaluate("""()=>{const o=[],seen=new Set();let n=0;const e0=ex;
      for(const mode of ['int','z2'])for(const min of [10,20,30,45,60])for(const lvl of [0,1,2,3])for(const prog in PROG)for(const eq of [[],['db'],['kb'],['band'],['db','kb','band']]){
        if(mode==='z2'&&(lvl||prog!=='mix'||eq.length))continue;Object.assign(CFG,{mode,min,lvl,prog,eq});shotUi();const h=document.getElementById('shot').innerHTML;n++;for(const m of h.matchAll(/href="([^"]+)"/g))window.imgs=(window.imgs||new Set()).add(m[1]);seen.add(h);
        if(/NaN|undefined|Infinity/.test(h))o.push('ongeldige waarde bij '+[mode,min,lvl,prog,eq]);if(ex!==e0)o.push('oefening niet teruggezet')}
      if(seen.size!==n)o.push((n-seen.size)+' keuzes geven hetzelfde beeld');return [...new Set(o)].slice(0,5)}"""))
    check("beginbeeld volgt de aanpassingen", g.evaluate("""()=>{const o=[];for(const pos of ['st','s','w'])for(const arm of ['','l','r'])for(const prog in PROG){if(pos==='w'&&prog==='legs')continue;Object.assign(CFG,{pos,arm,prog,eq:['db'],mode:'int',lvl:3,min:60});shotUi();const h=document.getElementById('shot').innerHTML;
      for(const m of h.matchAll(/href="([^"]+)"/g))imgs.add(m[1]);if(/NaN|undefined/.test(h))o.push([pos,arm,prog].join(' '));if(pos!=='st'&&!h.includes('/'+(arm&&prog!=='legs'?'a':'')+pos+'-'))o.push('verkeerde houding '+[pos,arm,prog].join(' '))}Object.assign(CFG,{pos:'st',arm:''});return o}"""))
    check("foto's van het beginbeeld aanwezig", [f for f in g.evaluate("[...imgs]") if not os.path.exists(os.path.join(ROOT, "public", f))])
    g.close()

    # oefeningen bekijken: lijst, animatie en uitleg samen in een venster
    bad = []
    for naam, w, h in [("laptop", 1280, 720), ("tablet", 1024, 768), ("tablet staand", 800, 1280), ("telefoon", 375, 629), ("telefoon liggend", 844, 390)]:
        g = page(w, h)
        for l in LANGS:
            r = g.evaluate("""l=>{setLang(l);document.getElementById('libopen').click();const o=[];
              if(document.documentElement.scrollWidth>innerWidth)o.push('pagina schuift opzij');const f=document.getElementById('foot').getBoundingClientRect(),groot=innerWidth>700&&innerHeight>=650;
              if(!f.height||(groot?f.bottom>innerHeight+1:f.top<innerHeight-1))o.push('voettekst staat verkeerd');if(document.getElementById('play').offsetWidth)o.push('pauzeknop nog in beeld');
              for(const q of ['#libback','#libf','#svg','.info','#libgrid']){const r=document.querySelector(q).getBoundingClientRect();if(r.width<60||r.height<30||r.left<0||r.top<0||r.right>innerWidth+1||r.bottom>innerHeight+1)o.push(q+' niet in beeld')}
              document.getElementById('libback').click();return o}""", l)
            bad += [f"{naam} {l}: {x}" for x in r]
        g.close()
    check("oefeningen bekijken past in een venster", bad)

    # volledig scherm zonder browserhulp (iPhone, app op tablet): alles binnen de rand en Claire groot genoeg
    bad = []
    for naam, w, h in [("tablet", 1280, 800), ("tablet staand", 800, 1280), ("telefoon", 375, 629), ("telefoon liggend", 844, 390)]:
        g = page(w, h)
        bad += [f"{naam}: {x}" for x in g.evaluate("""()=>{Element.prototype.requestFullscreen=undefined;document.getElementById('wstartfs').click();while(W.segs[W.i].type!=='work')wNext();const o=[];
          for(const q of ['.stage','.info','#fsc','#dock','#svg']){const r=document.querySelector(q).getBoundingClientRect();if(r.top<0||r.left<0||r.bottom>innerHeight+1||r.right>innerWidth+1)o.push(q+' valt buiten beeld')}
          const v=document.getElementById('svg').getBoundingClientRect();if(v.height<Math.min(innerHeight*.45,230))o.push('Claire is te klein: '+Math.round(v.width)+' x '+Math.round(v.height));return o}""")]
        bad += [f"{naam} eindscherm: {x}" for x in g.evaluate("""()=>{const o=[];wFinish(true);for(const l of Object.keys(TEXT)){setLang(l);document.getElementById('wendhr').textContent='Gem. 142 · max 171 bpm | zones: Z1 2:10 · Z2 8:30 · Z3 5:12 · Z4 3:40 · Z5 0:28';
          SV.tok={name:'x'};SV.busy=false;SV.ok=false;SV.msg=ST[l].err+': Authorization · '+ST[l].noperm;sUi();
          for(const e of document.querySelectorAll('#wend h2,#wend p,#wend button')){if(!e.offsetWidth)continue;const r=e.getBoundingClientRect(),t=document.querySelector('.stage').getBoundingClientRect();if(r.top<t.top||r.bottom>t.bottom+1||r.right>t.right+1)o.push(l+' '+(e.id||e.tagName)+' valt weg')}}return o}""")]
        g.close()
    check("workout in volledig scherm valt nergens buiten beeld", bad)

    # tv: pijltjes kiezen enkel een knop, OK drukt erop
    g = page(1280, 720)
    g.evaluate(open(os.path.join(ROOT, "tv-app/assets/tv.js")).read())
    g.wait_for_timeout(100)
    bad = g.evaluate("""async()=>{const o=[],w=n=>new Promise(r=>setTimeout(r,n)),f=()=>[...document.querySelectorAll('.wf')].map(e=>e.id).join(),z=(v,t)=>{if(!v)o.push(t+' ('+f()+', deel '+W.i+')')};
      LTV.key('ok');await w(60);z(W.on&&f()==='fplay','start');for(const k of ['right','right','right','right','up','down','left','left','left','left','left'])LTV.key(k);
      z(W.i===0&&!W.mute&&W.so.j&&playing&&f()==='fprev','pijltjes doen meer dan kiezen');LTV.key('right');LTV.key('ok');z(!playing,'pauze');LTV.key('ok');z(playing,'verder');LTV.key('right');LTV.key('ok');z(W.i===1,'volgende');
      LTV.key('right');LTV.key('ok');z(W.mute,'dempen');LTV.key('ok');z(!W.mute,'geluid terug');LTV.key('right');LTV.key('ok');await w(60);z(!W.on&&!document.getElementById('wend').hidden,'stoppen');
      LTV.back();await w(60);LTV.key('ok');await w(60);z(W.on&&f()==='fplay','tweede start');LTV.key('right');LTV.back();z(W.on&&!playing&&f()==='fplay','terug pauzeert');LTV.back();z(!W.on,'terug stopt');return o}""")
    check("tv: pijltjes kiezen een knop, OK drukt erop", bad)
    check("tv: Aanpassen werkt met de afstandsbediening", g.evaluate("""async()=>{const o=[],w=n=>new Promise(r=>setTimeout(r,n)),q=i=>document.getElementById(i),f=()=>document.querySelector('.tvf');LTV.back();LTV.back();await w(60);
      const ga=async(t,ks)=>{for(const k of ks){if(f()===t())return;LTV.key(k);await w(10)}if(f()!==t())o.push('niet bereikt: '+(t()||{}).textContent+', wel '+(f()||{}).textContent)};
      for(let i=0;i<8;i++)LTV.key('up');for(let i=0;i<12&&!(f()&&f().closest('#segmode'));i++)LTV.key('down');await ga(()=>q('adb'),Array(4).fill('right'));LTV.key('ok');await w(80);if(QP!=='ad')o.push('venster opent niet');
      for(let i=0;i<9&&!(f()&&f().closest('#adpos'));i++){LTV.key(i<5?'up':'down');await w(10)}await ga(()=>q('adpos').children[2],['right','right','right']);LTV.key('ok');await w(80);if(CFG.pos!=='w')o.push('rolstoel niet gekozen');
      LTV.key('down');await w(20);await ga(()=>q('adarm').children[1],['left','left','right','right']);LTV.key('ok');await w(80);if(CFG.arm!=='l')o.push('arm niet gekozen: '+CFG.arm);LTV.key('down');await w(20);if(f()!==q('adslow'))LTV.key('down');LTV.key('ok');await w(80);if(!CFG.slow)o.push('rustig tempo niet gekozen');
      if(!f()||!q('qp').contains(f()))o.push('keuze verlaat het venster');LTV.back();await w(60);if(QP)o.push('terug sluit het venster niet');adSet({pos:'st',arm:'',slow:false});return o}"""))
    g.close()

    # Claire heeft plakband op de mond als ze niets mag zeggen
    g = page()
    check("plakband bij gedempt en bij enkel pieptonen", g.evaluate("""()=>{const o=[];for(let m=0;m<16;m++){const w={a:!!(m&1),t:!!(m&2),j:!!(m&4),b:!!(m&8)};sndSet(w);shotUi();faceUpdate(.1);const wil=!(w.a||w.t||w.j);danceOn(true);const bye=DN.bye;danceOn(false);
      if(FACE.tape!==wil||bye!==wil||document.getElementById('shot').innerHTML.includes('#c9ced6')!==wil)o.push(JSON.stringify(w))}return o}"""))
    g.close()

    # 6. geluid: standaard alles aan, elke schakelaar regelt enkel zijn eigen geluid, en de keuze blijft bewaard
    c = b.new_context()
    g = c.new_page()
    g.goto(URL)
    g.wait_for_timeout(500)
    bad = [] if g.evaluate("SK.every(k=>W.so[k])&&!W.mute&&localStorage.getItem('lab160.geluid')===null") else ["standaard staat niet alles aan"]
    bad += g.evaluate("""()=>{const o=[],vp=vPlay;let n=0,p=0;vPlay=f=>{n++;return true};AC={currentTime:0,createOscillator(){p++;return {frequency:{},connect(){},start(){},stop(){}}},createGain(){return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){}}}};
      for(let m=0;m<16;m++){const w={a:!!(m&1),t:!!(m&2),j:!!(m&4),b:!!(m&8)};sndSet(w);n=p=0;let tip=0,praat=0;for(let k=0;k<12;k++){wStart();W.i=W.segs.findIndex(s=>s.type==='work');wEnter();for(const e of W.ev)e.k==='tip'?tip++:praat++}beep(440,.1);
        const r=[n>0,tip>0,praat>0,p>0],v=[w.a,w.t,w.j,w.b];if(m&&r.join()!==v.join())o.push(JSON.stringify(w)+' geeft '+r);if(W.mute!==!m)o.push('gedempt klopt niet bij '+JSON.stringify(w))}
      vPlay=vp;W.on=false;return o}""")
    for doen, wil in [("sndSet({a:true,t:false,j:true,b:false})", "aj"), ("sndSet({a:false,j:false})", "")]:
        g.evaluate(doen)
        g.reload()
        if g.evaluate("SK.filter(k=>W.so[k]).join('')") != wil:
            bad.append(f"keuze '{wil}' niet onthouden")
    for oud, wil in [("3", "atb"), ("0", ""), ("1", "b")]:
        g.evaluate("v=>{localStorage.clear();localStorage.setItem('lab160.snd',v)}", oud)
        g.reload()
        if g.evaluate("SK.filter(k=>W.so[k]).join('')") != wil:
            bad.append(f"vroegere keuze {oud} niet overgenomen")
    check("geluid: alles aan bij de start, vier losse schakelaars, keuze onthouden", bad)
    c.close()

    # upload naar Strava: zichtbaar bezig, geen dubbele upload, en een fout blijft niet onopgemerkt
    c = b.new_context()
    g = c.new_page()
    up = []
    antwoord = {"upload": '{"id":5}', "status": '{"activity_id":9}'}
    def strava(r):
        soort = "upload" if "/upload" in r.request.url else "status"
        up.append(soort)
        r.fulfill(status=200, content_type="application/json", body=antwoord[soort])
    g.route("**/api/strava/**", strava)
    g.goto(URL)
    stand = "(()=>{const q=document.getElementById('supl'),m=document.getElementById('wsmsg');return [q.classList.contains('busy'),q.disabled,q.classList.contains('ok'),m.hidden?'':m.innerText.trim(),m.classList.contains('err')]})()"
    klaar = "()=>{SV.tok={a:'t',e:9e9};wStart();W.i=W.segs.findIndex(s=>s.type==='work');wEnter();wStep(.5);wFinish(true);setLang('nl')}"
    g.evaluate(klaar)
    bad = []
    g.evaluate("()=>{document.getElementById('supl').click();document.getElementById('supl').click();sUpload()}")
    x = g.evaluate(stand)
    if x[:3] != [True, True, False] or g.inner_text("#supl") != "Bezig met uploaden…":
        bad.append(f"niet zichtbaar bezig: {x}")
    g.wait_for_function("SV.ok", timeout=6000)
    x = g.evaluate(stand)
    if x != [False, True, True, "Open activiteit", False] or up.count("upload") != 1:
        bad.append(f"einde klopt niet: {x}, {up}")
    antwoord["upload"] = '{"message":"kapot"}'
    g.evaluate("()=>document.getElementById('wclose').click()")
    g.evaluate(klaar)
    g.evaluate("()=>document.getElementById('supl').click()")
    g.wait_for_function("!SV.busy")
    x = g.evaluate(stand)
    if x != [False, False, False, "Upload mislukt: kapot", True]:
        bad.append(f"fout niet getoond: {x}")
    check("upload naar Strava toont bezig, klaar en mislukt", bad)
    c.close()

    # 7. Strava aanvaardt enkel een aanmelding die hier begon
    calls = []
    c = b.new_context()
    g = c.new_page()
    g.route("**/api/strava/**", lambda r: (calls.append(r.request.url), r.fulfill(status=200, content_type="application/json", body='{"error":"test"}')))
    g.goto(URL)
    host = g.evaluate("stravaOk.toString()")
    g.evaluate("localStorage.setItem('lab160.state','goed')")
    g.goto(URL + "?code=x&scope=activity:write&state=fout")
    g.wait_for_timeout(300)
    een = len(calls)
    g.evaluate("localStorage.setItem('lab160.state','goed')")
    g.goto(URL + "?code=x&scope=activity:write&state=goed")
    g.wait_for_timeout(300)
    actief = g.evaluate("stravaOk()")
    check("Strava weigert vreemde aanmelding", (["vreemde code werd aanvaard"] if een else []) + (["echte aanmelding werd geweigerd"] if actief and len(calls) != 1 else []) + ([] if actief else ["niet te testen: stravaOk() is hier false"]))
    check("geen JavaScript-fouten", sorted(set(js)))
    b.close()

print("\nAlles in orde." if not fouten else f"\n{len(fouten)} controle(s) mislukt.")
sys.exit(1 if fouten else 0)
