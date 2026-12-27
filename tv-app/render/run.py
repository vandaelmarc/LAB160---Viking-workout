import sys,subprocess,os,time
from base import *
ins=int(sys.argv[1]);only=sys.argv[2:] ;out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../public/tv/'+('w' if ins else 'n'));os.makedirs(out,exist_ok=True);port=serve()
def enc(name):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-profile:v','high','-level','4.0','-preset','slow','-tune','animation','-crf','26','-bf','0','-x264-params','keyint=9999:min-keyint=9999:scenecut=0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+frag_keyframe+empty_moov+default_base_moof',f'{out}/{name}.mp4'],stdin=subprocess.PIPE)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':W,'height':H});g.goto(f'http://127.0.0.1:{port}/');g.wait_for_timeout(300);g.evaluate(PREP,[W,H,ins])
    ids,per=g.evaluate("[IDS,PER]");t0=time.time()
    shot=lambda:g.screenshot(type='jpeg',quality=97)
    g.evaluate("()=>{ex='squat';setF(0);draw(clone(STAND),.03)}");f=enc('stand');sh=shot();[f.stdin.write(sh) for _ in range(30)];f.stdin.close();f.wait()
    for e in ids:
        if only and e not in only:continue
        N=round(per[e]*30);f=enc(e);g.evaluate("([e,N])=>{prevH=null;swayL=swayR=0;for(let i=0;i<N;i++)fr(e,i/N,1/30)}",[e,N])
        for i in range(N):
            g.evaluate("([e,u])=>fr(e,u,1/30)",[e,i/N]);f.stdin.write(shot())
        f.stdin.close();f.wait();print(e,N,os.path.getsize(f'{out}/{e}.mp4')//1024,'kB',round(time.time()-t0),'s',flush=True)
    if not only or 'dance' in only:
        N=47;f=enc('dance');js="([i,N])=>{ex='squat';DN.bye=false;setF(i/N);draw(dancePose(i/N*1.56),1/30)}"
        for i in range(N):g.evaluate(js,[i,N])
        for i in range(N):g.evaluate(js,[i,N]);f.stdin.write(shot())
        f.stdin.close();f.wait();print('dance',os.path.getsize(f'{out}/dance.mp4')//1024)
    # gedempt klaar: plakband eraf en weglopen, daarna een leeg beeld (de tv speelt dit een keer af)
    if not only or 'bye' in only:
        f=enc('bye');g.evaluate("()=>{W.mute=true;DN.on=DN.bye=true;DN.tp=null;ex='squat'}")
        for i in range(130):
            g.evaluate("T=>{FACE.cl[-1]=FACE.cl[1]=0;draw(dancePose(T),1/30)}",i/30);sh=shot();f.stdin.write(sh)
        for i in range(800):f.stdin.write(sh)
        f.stdin.close();f.wait();print('bye',os.path.getsize(f'{out}/bye.mp4')//1024)
