import os,http.server,threading,functools
from playwright.sync_api import sync_playwright
W,H=758,840
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def serve():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../public')));threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_address[1]
PREP="""([W,H,insane])=>{
 window.tick=function(){};const sv=document.getElementById('svg');sv.setAttribute('viewBox','-110 -50 740 820');sv.style.cssText='display:block;width:'+W+'px;height:'+H+'px;max-width:none;margin:0';
 document.body.replaceChildren(sv);document.body.removeAttribute('class');document.body.style.cssText='margin:0;background:#ecf2f5;min-height:0';document.documentElement.style.background='#ecf2f5';
 const st=document.createElement('style');st.textContent='*{animation:none!important;transition:none!important}';document.head.appendChild(st);
 CFG.mode='int';CFG.lvl=insane?3:1;
 // vaste gezichtsuitdrukking: een keer knipperen per lus
 window.setF=(u)=>{const c=u>.42&&u<.46?1:0;FACE.cl[-1]=c;FACE.cl[1]=c;FACE.open=0;FACE.angry=false;FACE.tape=false;FACE.talk=false};
 window.fr=(e,u,dt)=>{ex=e;setF(u);draw(pose(e,u),dt)};
}"""
