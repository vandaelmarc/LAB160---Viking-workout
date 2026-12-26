// Tv-laag voor de LAB160-workoutapp: bediening met de afstandsbediening en een indeling op tv-formaat.
(function(){
if(window.LTV)return;
var q=function(i){return document.getElementById(i)},cl=document.body.classList;
document.querySelector("meta[name=viewport]").content="width=1280";
Element.prototype.requestFullscreen=undefined; // de app valt dan terug op haar eigen schermvullende stand
var st=document.createElement("style");
st.textContent=
"*,*::before,*::after{cursor:none!important;backdrop-filter:none!important;animation:none!important;transition:none!important;box-shadow:none!important}html,body,.wrap.fsx{background:#0a1d21!important}"+
"#tvv{display:block;width:100%;height:520px;object-fit:contain;background:none}.wrap.fsx #tvv{flex:1;min-height:0;height:100%}.stage.dn #tvv{transform:translateX(25%)}body.tvv .stage>svg{display:none!important}body:not(.tvv) #tvv{display:none}.stage{background:var(--tvbg,#ecf2f5)}"+
".tvf{outline:5px solid #ffb020!important;outline-offset:3px!important}"+
"main{max-width:1200px;padding:20px 24px 30px}.hero{font-size:46px;margin:12px 0 2px}#setup{margin-top:14px;padding:20px 28px}"+
".cols{grid-template-columns:1fr!important;gap:0!important}.cols>div+div{border:0!important;padding:0!important}"+
".row{margin-top:12px}.seg button{font-size:18px;padding:9px 22px}.lab{font-size:15px}.desc,.plan{font-size:16px}.plan{margin-top:12px}"+
"#hero,#eqd,#moded,.fsc,#wstart,#tip,#wfit,#wfs,#wkeys,.cols>div+div>h2,#hrdemo,#maxhr{display:none!important}"+
".wrap.fsx{margin:0!important}main{padding-top:10px}#setup{margin-top:8px;padding:12px 28px 14px}.row{margin-top:9px}.lab{margin-bottom:4px}.seg button{padding:7px 22px}.desc{margin-top:4px}.cta{min-height:54px;padding:10px 20px}.brand img{width:38px;height:38px}.libbar{margin:12px 0 0}footer#foot{display:none}"+
".cols>div+div{display:flex;gap:60px;align-items:flex-start}.cols>div+div .link{margin-top:0;display:inline-flex;margin-right:14px}.card .keys{font-size:15px;margin-top:5px}.link label{font-size:16px}"+
".ctas{grid-template-columns:1fr;margin-top:10px}.card h2{font-size:24px}"+
"#tvhint{position:fixed;left:50%;top:22px;transform:translateX(-50%);z-index:200;background:#0a1d21ee;color:#fff;border-radius:99px;padding:12px 28px;font-size:20px;font-weight:700;white-space:nowrap}";
document.head.appendChild(st);
var hint=document.createElement("div");hint.id="tvhint";hint.hidden=true;document.body.appendChild(hint);
var H={nl:["◀ vorige   OK pauze   volgende ▶   ▲ geluid   ▼ verteller","Pauze: OK gaat verder, Terug stopt de workout"],
en:["◀ previous   OK pause   next ▶   ▲ sound   ▼ narrator","Paused: OK resumes, Back ends the workout"],
fr:["◀ précédent   OK pause   suivant ▶   ▲ son   ▼ narratrice","Pause : OK reprend, Retour arrête l'entraînement"],
de:["◀ zurück   OK Pause   weiter ▶   ▲ Ton   ▼ Erzählerin","Pause: OK setzt fort, Zurück beendet das Workout"]},ht=0;
function say(t,ms){hint.textContent=t;hint.hidden=!t;clearTimeout(ht);if(ms)ht=setTimeout(function(){hint.hidden=true},ms)}
function paused(){if(W.on&&!playing)say(H[lang][1]);else say("")}
var cur=null,mark=null;
function list(){var r=q("wend").hidden?document.querySelector("main"):q("wend");
 return Array.prototype.filter.call(r.querySelectorAll("button,summary,a[href]"),function(e){if(e.disabled||e.closest("footer"))return false;var b=e.getBoundingClientRect();return b.width>0&&b.height>0&&getComputedStyle(e).visibility!=="hidden"})}
// Knoppen worden na een klik soms opnieuw gemaakt: onthoud dan de plaats in de groep.
function find(){if(cur&&cur.isConnected&&list().indexOf(cur)>=0)return cur;
 if(mark&&mark.p.isConnected){var c=mark.p.children[mark.i];if(c&&list().indexOf(c)>=0)return c}return null}
function focus(e){document.querySelectorAll(".tvf").forEach(function(x){x.classList.remove("tvf")});cur=e;if(!e){mark=null;return}
 mark={p:e.parentNode,i:Array.prototype.indexOf.call(e.parentNode.children,e)};e.classList.add("tvf");
 var b=e.getBoundingClientRect();if(b.top<70||b.bottom>innerHeight-50)scrollTo(0,Math.max(0,scrollY+b.top-innerHeight/2))}
function first(){var l=list(),s=q("wstartfs");return !q("wend").hidden?(l.indexOf(q("supl"))>=0?q("supl"):q("wclose")):cl.contains("lb")?(q("libback")):(l.indexOf(s)>=0?s:l[0])}
function move(d){var e=find();if(!e){focus(first());return}
 var a=e.getBoundingClientRect(),best=null,bs=1e9,h=d==="left"||d==="right",s=(d==="right"||d==="down")?1:-1;
 list().forEach(function(x){if(x===e)return;var b=x.getBoundingClientRect(),
  m=h?((b.left+b.right)-(a.left+a.right))/2*s:((b.top+b.bottom)-(a.top+a.bottom))/2*s;if(m<4)return;
  var off=h?Math.max(0,b.top-a.bottom,a.top-b.bottom):Math.max(0,b.left-a.right,a.left-b.right);
  if(h&&off>0)return;
  var side=h?0:Math.abs(b.left-a.left)*.02,sc=m+off*(h?1:.15)+side;if(sc<bs){bs=sc;best=x}});
 if(best)focus(best);else if(!h)scrollBy(0,s*200)}
function sync(){setTimeout(function(){if(W.on){focus(null);return}var e=find();focus(e||first())},30)}
var sat=0;
window.LTV={
 key:function(k){
  if(W.on){
   if(k==="ok"||k==="play"){q("play").click();fsSync();paused()}
   else if(k==="right"){wNext();say("")}
   else if(k==="left"){wPrev();say("")}
   else if(k==="up"){q("wmute").click();fsSync();say(q("wmute").textContent,1800)}
   else if(k==="down"){q("wnarr").click();say(q("wnarr").textContent,1800)}
   if((k==="left"||k==="right")&&!playing)paused();
   return}
  if(k==="ok"){var e=find();if(!e){focus(first());return}
   var before=W.on;e.click();if(W.on&&!before){if(!playing)q("play").click();say(H[lang][0],8000)}sync();return}
  if(k!=="play")move(k)},
 back:function(){
  if(W.on){if(playing){q("play").click();fsSync();paused()}else{q("play").click();say("");q("wstop").click();sync()}return true}
  if(!q("wend").hidden){q("wclose").click();cur=null;mark=null;sync();return true}
  if(cl.contains("lb")){q("libback").click();cur=null;mark=null;sync();return true}
  return false},
 // De app gaat naar de achtergrond: alles stil en de videochip vrijgeven.
 hold:function(){if(W.on&&playing){q("play").click();fsSync();paused()}vStop();held=true;release();return true},
 wake:function(){held=false}};
// Einde van de workout komt vanzelf: zet dan de keuze op de eerste knop.
new MutationObserver(function(){if(!q("wend").hidden){say("");sync()}}).observe(q("wend"),{attributes:true,attributeFilter:["hidden"]});
// Claire als kant-en-klaar filmpje in plaats van live getekend: veel lichter voor de tv.
// Bestaat er geen filmpje van een (nieuwe) oefening, dan tekent de webapp haar live.
var vid=document.createElement("video");vid.id="tvv";vid.muted=true;vid.loop=true;vid.playsInline=true;
q("svg").parentNode.insertBefore(vid,q("svg"));cl.add("tvv");
// Het filmpje wordt een aantal keer achter elkaar gezet in plaats van herhaald: bij elke herhaling
// zou de tv zijn videochip opnieuw opstarten.
var held=false,mu="";
function put(buf,secs){
 var ms=new MediaSource(),old=mu;mu=URL.createObjectURL(ms);vid.src=mu;if(old)URL.revokeObjectURL(old);
 ms.addEventListener("sourceopen",function(){var sb,n=0;
  try{sb=ms.addSourceBuffer('video/mp4; codecs="avc1.640028"');sb.mode="sequence"}catch(e){console.log("LAB160TV video "+e);return}
  function more(){if(ms.readyState!=="open"||sb.updating)return;
   var end=sb.buffered.length?sb.buffered.end(sb.buffered.length-1):0;
   if(n>0&&(end>=secs||n>=80)){ms.endOfStream();return}
   n++;try{sb.appendBuffer(buf)}catch(e){try{ms.endOfStream()}catch(x){}}}
  sb.addEventListener("updateend",more);more()},{once:true})}
function release(){vid.pause();vid.removeAttribute("src");vid.load();if(mu){URL.revokeObjectURL(mu);mu=""}shown=""}
var clips={},order=[],shown="",live=false;
function clip(k){
 if(!clips[k]){order.push(k);
  clips[k]=fetch("/__tv/"+k+".mp4").then(function(r){if(!r.ok||!/video/.test(r.headers.get("content-type")||""))throw 0;return r.blob()}).then(function(b){return b.arrayBuffer()}).catch(function(){return null});
  if(order.length>5){var o=order.shift();delete clips[o]}}
 return clips[k]}
vid.addEventListener("loadeddata",function(){try{var c=document.createElement("canvas");c.width=c.height=1;var x=c.getContext("2d");x.drawImage(vid,4,4,1,1,0,0,1,1);var d=x.getImageData(0,0,1,1).data;if(d[3])document.documentElement.style.setProperty("--tvbg","rgb("+d[0]+","+d[1]+","+d[2]+")")}catch(e){}});
function show(){
 var seg=W.on?W.segs[W.i]:null,e=DN.on?"dance":seg?(seg.type!=="work"?"stand":ex):cl.contains("lb")?ex:"",d=wzOn()?"w/":"n/";
 if(held)return;if(!e){if(shown)release();live=false;return}
 var k=d+e;
 if(k!==shown){shown=k;clip(k).then(function(u){if(shown!==k)return;live=!u;cl.toggle("tvv",!!u);if(u){vid.loop=e!=="stand";put(u,e==="stand"?0:e==="dance"?30:75);rate();if(playing||DN.on)vid.play().catch(function(){})}});
  if(seg){var nx=seg.type!=="work"?ex:(W.segs[W.i+1]||{}).ex;if(nx)clip(d+nx);clip(d+"stand")}}
 rate();
 var go=playing||DN.on;if(go&&vid.paused&&!vid.ended&&vid.readyState>1)vid.play().catch(function(){});else if(!go&&!vid.paused)vid.pause();
 function rate(){var r=PER[e]?PER[e]/period:1;r=Math.max(.5,Math.min(2,r));if(Math.abs(vid.playbackRate-r)>.01)vid.playbackRate=r}}
// De klok loopt tien keer per seconde op echte tijd, ook als de tv het druk heeft.
var L=performance.now();
window.tick=function(){var now=performance.now(),dt=Math.min(1,(now-L)/1000);L=now;
 try{if(playing){if(W.on){wStep(dt);hrTick(dt)}t=(t+dt/period)%1}
  show();
  if(live){faceUpdate(dt);var g=W.on?W.segs[W.i]:null;if(DN.on)DN.t+=dt;draw(DN.on?dancePose(DN.t):g&&g.type!=="work"?clone(STAND):pose(ex,t),dt)}
 }catch(e){console.log("LAB160TV fout "+e)}
 setTimeout(window.tick,live?50:100)};
// Dezelfde afbeelding niet telkens opnieuw laden.
var im=q("wnimg"),ls=null;Object.defineProperty(im,"src",{set:function(v){if(v!==ls){ls=v;im.setAttribute("src",v)}},get:function(){return ls}});
// Hartslag: de APK praat zelf met de meter en geeft de waarden hier door.
var HM={nl:{scan:"Zoeken naar je hartslagmeter…",on:"Verbonden",off:"Verbinding weg, opnieuw zoeken…",notfound:"Geen hartslagmeter gevonden. Staat HeartCast open en aan het uitzenden?",nobt:"Zet Bluetooth aan in de instellingen van de tv.",noloc:"Zet Locatie aan in de instellingen van de tv. Android eist dat om Bluetooth-toestellen te zoeken.",noperm:"Zonder toestemming kan de app niet naar je hartslagmeter zoeken.",fail:"Zoeken mislukt. Probeer opnieuw."},
en:{scan:"Looking for your heart rate monitor…",on:"Connected",off:"Connection lost, searching…",notfound:"No heart rate monitor found. Is it on and broadcasting?",nobt:"Turn on Bluetooth in the TV settings.",noloc:"Turn on Location in the TV settings. Android requires it to find Bluetooth devices.",noperm:"Without permission the app can't look for your monitor.",fail:"Search failed. Try again."},
fr:{scan:"Recherche du capteur cardiaque…",on:"Connecté",off:"Connexion perdue, nouvelle recherche…",notfound:"Aucun capteur trouvé. Est-il allumé et en diffusion ?",nobt:"Active le Bluetooth dans les réglages de la télé.",noloc:"Active la localisation dans les réglages de la télé. Android l'exige pour trouver des appareils Bluetooth.",noperm:"Sans autorisation, l'app ne peut pas chercher ton capteur.",fail:"Échec de la recherche. Réessaie."},
de:{scan:"Suche nach deinem Pulsmesser…",on:"Verbunden",off:"Verbindung weg, suche erneut…",notfound:"Kein Pulsmesser gefunden. Ist er an und sendet?",nobt:"Schalte Bluetooth in den TV-Einstellungen ein.",noloc:"Schalte den Standort in den TV-Einstellungen ein. Android verlangt das für die Bluetooth-Suche.",noperm:"Ohne Erlaubnis kann die App deinen Pulsmesser nicht suchen.",fail:"Suche fehlgeschlagen. Versuch es erneut."}};
function native(c){fetch("/__tv/hr/"+c).catch(function(){})}
function keep(v){try{v?localStorage.setItem("lab160.tvhr","1"):localStorage.removeItem("lab160.tvhr")}catch(e){}}
window.hrConnect=function(){LTV.hr("scan","");native("start")};
LTV.hr=function(st,name){
 if(st==="on"){HR.dev={name:name,gatt:{connected:true,disconnect:function(){keep(false);native("stop")}}};keep(true)}
 else{HR.cur=null;if(st!=="off"&&st!=="scan"||!HR.dev)HR.dev=null}
 q("hrmsg").textContent=HM[lang][st]+(name?": "+name:"");hrUi();
 if(W.on&&(st==="on"||st==="off"))say(HM[lang][st],2500)};
LTV.bpm=function(n){hrSet(n)};
// Maximale hartslag met min en plus in plaats van een invulveld.
var box=document.createElement("span");box.style.cssText="display:inline-flex;gap:8px;align-items:center";
["−","","+"].forEach(function(c,i){var b=document.createElement(i===1?"b":"button");if(i===1){b.id="tvmax";b.style.cssText="font-size:20px;min-width:44px;text-align:center;color:#0a1d21"}else{b.type="button";b.className="ghost";b.textContent=c;b.onclick=function(){HR.max=Math.max(120,Math.min(230,HR.max+(i?1:-1)));q("tvmax").textContent=HR.max;try{localStorage.setItem("lab160.maxhr",HR.max)}catch(e){}hrUi()}}box.appendChild(b)});
q("maxhr").parentNode.parentNode.appendChild(box);q("tvmax").textContent=HR.max;
try{if(localStorage.getItem("lab160.tvhr"))hrConnect()}catch(e){}
// Meting voor het logboek.
var qf=0,qd=0;setInterval(function(){if(!W.on||!playing)return;var a=vid.getVideoPlaybackQuality();console.log("LAB160TV "+shown+" beelden/s "+(((a.totalVideoFrames-qf)-(a.droppedVideoFrames-qd))/5).toFixed(1)+" weggevallen "+(a.droppedVideoFrames-qd));qf=a.totalVideoFrames;qd=a.droppedVideoFrames},5000);
console.log("LAB160TV klaar "+navigator.userAgent);
scrollTo(0,0);sync();
})();
