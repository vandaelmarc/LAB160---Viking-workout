import sys,subprocess,os,time
from base import *
ins=int(sys.argv[1]);only=sys.argv[2:] ;out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../public/tv/'+('w' if ins else 'n'));os.makedirs(out,exist_ok=True);port=serve()
def enc(name):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-profile:v','high','-level','4.0','-preset','slow','-tune','animation','-crf','26','-bf','0','-x264-params','keyint=9999:min-keyint=9999:scenecut=0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+frag_keyframe+empty_moov+default_base_moof',f'{out}/{name}.mp4'],stdin=subprocess.PIPE)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':W,'height':H});g.goto(f'http://127.0.0.1:{port}/');g.wait_for_timeout(300);g.evaluate(PREP,[W,H,ins])
    ids,per=g.evaluate("[ALLX,PER]");t0=time.time()
    shot=lambda:g.screenshot(type='jpeg',quality=97)
    
    # rusthouding: staand, op de stoel en in de rolstoel
    for nm,e in [('stand','squat'),('stand-stoel','zbox'),('stand-rol','zroll')]:
        if only and nm not in only:continue
        g.evaluate("e=>{ex=e;prevH=null;setF(0);draw(restPose(),.03)}",e);f=enc(nm);sh=shot();[f.stdin.write(sh) for _ in range(30)];f.stdin.close();f.wait()
    for e in ids:
        if only and e not in only:continue
        N=round(per[e]*30);f=enc(e);g.evaluate("([e,N])=>{prevH=null;swayL=swayR=0;for(let i=0;i<N;i++)fr(e,i/N,1/30)}",[e,N])
        for i in range(N):
            g.evaluate("([e,u])=>fr(e,u,1/30)",[e,i/N]);f.stdin.write(shot())
        f.stdin.close();f.wait();print(e,N,os.path.getsize(f'{out}/{e}.mp4')//1024,'kB',round(time.time()-t0),'s',flush=True)
    # welke houding hoort bij dans of aftocht nummer v: staand, stoel of rolstoel
    hou=lambda v,bye:g.evaluate("([v,bye])=>{for(const arm of['','r'])for(const[pos,e]of[['s','zjack'],['w','zroll']]){CFG.pos=pos;CFG.arm=arm;const j=endSet(bye).includes(v);CFG.pos='st';CFG.arm='';if(j)return e}return 'squat'}",[v,bye])
    # vreugdedansjes: dance, dance2, ... elk een naadloze lus
    for v in range(g.evaluate("DANCES.length")):
        nm='dance'+(str(v+1) if v else '')
        if only and nm not in only:continue
        N=47;f=enc(nm);h=hou(v,False);js="([i,N,v,h])=>{ex=h;DN.bye=false;DN.v=v;setF(i/N);draw(dancePose(i/N*DLP),1/30)}"
        for i in range(N):g.evaluate(js,[i,N,v,h])
        for i in range(N):g.evaluate(js,[i,N,v,h]);f.stdin.write(shot())
        f.stdin.close();f.wait();print(nm,os.path.getsize(f'{out}/{nm}.mp4')//1024,'kB')
    # gedempt klaar: een boze aftocht, daarna een leeg beeld (de tv speelt dit een keer af)
    for v in range(g.evaluate("EXITS.length")):
        nm='bye'+(str(v+1) if v else '')
        if only and nm not in only:continue
        f=enc(nm);g.evaluate("([v,h])=>{W.mute=true;DN.on=DN.bye=true;DN.v=v;DN.tp=null;ex=h}",[v,hou(v,True)])
        for i in range(130):
            g.evaluate("T=>{FACE.cl[-1]=FACE.cl[1]=0;draw(dancePose(T),1/30)}",i/30);sh=shot();f.stdin.write(sh)
        for i in range(800):f.stdin.write(sh)
        f.stdin.close();f.wait();print(nm,os.path.getsize(f'{out}/{nm}.mp4')//1024,'kB')
