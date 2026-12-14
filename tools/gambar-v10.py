# Pembuat gambar v10 (gaya ukiran): pintu, gapura, Kori+bale kulkul+hiasan, jalak bali. Jalankan dari akar repo.
import numpy as np, cv2, math
from PIL import Image
S=2
INK=((22,44,98),(138,96,38)); PAP=((238,245,253),(250,234,188)); MID=((150,178,225),(205,160,90))
class Art:
    def __init__(s,w,h,olw=1.0):
        s.w,s.h,s.olw=w,h,olw; H,W=h*S,w*S
        s.t=np.ones((H,W),np.float32); s.m=np.zeros((H,W),np.float32); s.g=np.zeros((H,W),np.float32)
    def _bx(s,p,pad=3):
        x0,y0=np.floor(p.min(0)).astype(int)-pad; x1,y1=np.ceil(p.max(0)).astype(int)+pad
        return max(x0,0),max(y0,0),min(x1,s.w*S),min(y1,s.h*S)
    def _put(s,mk,x0,y0,x1,y1,t,ax,gold):
        n=(y1-y0) if ax=='y' else (x1-x0); g=np.linspace(t[0],t[1],n,dtype=np.float32)
        gr=np.broadcast_to(g[:,None] if ax=='y' else g[None,:],mk.shape); sel=mk>0
        s.t[y0:y1,x0:x1][sel]=gr[sel]; s.m[y0:y1,x0:x1][sel]=1; s.g[y0:y1,x0:x1][sel]=gold
    def poly(s,pts,t=(.5,.5),ax='y',gold=0,ol=1):
        p=np.array(pts,np.float32)*S; x0,y0,x1,y1=s._bx(p)
        if x1<=x0 or y1<=y0: return
        q=np.round(p-[x0,y0]).astype(np.int32); mk=np.zeros((y1-y0,x1-x0),np.uint8)
        cv2.fillPoly(mk,[q],1); s._put(mk,x0,y0,x1,y1,t,ax,gold)
        if ol:
            ln=np.zeros_like(mk); cv2.polylines(ln,[q],True,1,max(1,int(S*s.olw)),cv2.LINE_AA); s._put(ln,x0,y0,x1,y1,(.03,.03),'y',gold)
    def stroke(s,pts,w,t=.4,gold=0):
        p=np.array(pts,np.float32)*S; x0,y0,x1,y1=s._bx(p,int(w*S)+3)
        if x1<=x0 or y1<=y0: return
        mk=np.zeros((y1-y0,x1-x0),np.uint8); cv2.polylines(mk,[np.round(p-[x0,y0]).astype(np.int32)],False,1,max(1,int(w*S)),cv2.LINE_AA)
        s._put(mk,x0,y0,x1,y1,(t,t),'y',gold)
    def ell(s,cx,cy,rx,ry,ang=0,**k):
        pts=cv2.ellipse2Poly((int(cx*S),int(cy*S)),(max(1,int(rx*S)),max(1,int(ry*S))),int(ang),0,360,12)/S; s.poly(pts,**k)
    def render(s,seed=1):
        H,W=s.t.shape; rng=np.random.default_rng(seed)
        nz=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.2)
        d=np.clip(1-s.t+nz*.05,0,1); y,x=np.mgrid[:H,:W].astype(np.float32); p=3.1*S
        def hat(a):
            u=(x*math.cos(a)+y*math.sin(a))/p; return np.abs(u-np.floor(u)-.5)*2
        cov=np.maximum(np.clip((d*1.2-hat(.6))*5+.5,0,1),np.clip((d-.58)*4,0,1)*np.clip((d*1.1-hat(-.75)-nz*.04)*5+.5,0,1))[...,None]
        g=s.g[...,None]; mix=lambda T:np.array(T[0],np.float32)*(1-g)+np.array(T[1],np.float32)*g
        dd=d[...,None]; pap=mix(PAP)*(1-.3*dd)+mix(MID)*.3*dd; rgb=pap*(1-cov)+mix(INK)*cov
        a=cv2.GaussianBlur(s.m,(0,0),.7)[...,None]; o=cv2.resize(np.dstack([rgb*a,a*255]),(s.w,s.h),interpolation=cv2.INTER_AREA)
        al=o[...,3:4]/255; c=np.where(al>.003,o[...,:3]/np.maximum(al,1e-3),0)
        return Image.fromarray(np.clip(np.dstack([c,o[...,3:4]]),0,255).astype(np.uint8),'RGBA')

def kori(a,cx,gy,sc,dw=26,dh=160,tiers=4,th=50,we=None,bh=52,fin=1.0,deco=True):
    we=we or dw+80; P=lambda x,y:(cx+x*sc,gy-y*sc); Q=lambda pts:[P(*q) for q in pts]
    R=lambda x0,y0,x1,y1:Q([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]); top=30+dh; ph=dw+29
    for hw,y0,y1 in [(dw+70,0,10),(dw+55,10,20),(dw+40,20,30)]: a.poly(R(-hw,y0,hw,y1),(.7,.4),'x')
    for sg in(-1,1):
        for x1,y0,y1 in [(we,30,30+dh*.62),(we-14,30+dh*.62,30+dh*.85),(we-30,30+dh*.85,top)]:
            xs=sorted([sg*ph,sg*x1]); a.poly(R(xs[0],y0,xs[1],y1),(.72,.36),'x')
        mx=sg*(ph+(we-ph)/2); r=(we-ph)*.32; a.ell(*P(mx,30+dh*.3),r*sc,r*sc,t=(.95,.9)); a.ell(*P(mx,30+dh*.3),r*sc*.45,r*sc*.45,t=(.15,.15))
    a.poly(R(-ph,30,ph,top),(.66,.34),'x'); a.poly(R(-dw-5,30,dw+5,top+3),(.5,.4),'y',1); a.poly(R(-dw,30,dw,top),(.6,.4),'y',1)
    for sg in(-1,1):
        x0,x1=sorted([sg*dw*.14,sg*dw*.9])
        for y0,y1 in [(36,30+dh*.3),(36+dh*.3,30+dh*.62),(36+dh*.62,top-6)]:
            a.poly(R(x0,y0,x1,y1),(.32,.52),'y',1); a.ell(*P((x0+x1)/2,(y0+y1)/2),dw*.3*sc,dw*.3*sc,t=(.92,.8),gold=1)
    a.stroke([P(0,30),P(0,top)],max(1,1.2*sc*.5),.02,1)
    a.poly(R(-ph-6,top,ph+6,top+14),(.58,.3),'y'); a.poly(R(-ph+4,top+14,ph-4,top+bh),(.62,.4),'y')
    fy=top+14+(bh-14)/2; a.ell(*P(0,fy),ph*.55*sc,(bh-14)*.42*sc,t=(.32,.2))
    for sg in(-1,1):
        a.ell(*P(sg*ph*.25,fy+3),4*sc*(dw/26)**.5,4*sc*(dw/26)**.5,t=(.98,.98)); a.ell(*P(sg*ph*.25,fy+3),1.8*sc,1.8*sc,t=(.02,.02))
        a.poly(Q([(sg*ph*.12,fy-9),(sg*ph*.2,fy-(bh-14)*.4),(sg*ph*.05,fy-9)]),(.98,.98))
        a.stroke([P(sg*ph*.6,fy+4),P(sg*ph*.75,fy-4),P(sg*ph*.86,fy+6)],max(1,.9*sc*.5),.1)
    yr=top+bh
    for i in range(tiers):
        hw=dw+34-i*11; y0=yr+i*th
        a.poly(Q([(-hw-8,y0+th*.28),(-hw+4,y0),(hw-4,y0),(hw+8,y0+th*.28),(hw-10,y0+th*.68),(hw-18,y0+th),(-hw+18,y0+th),(-hw+10,y0+th*.68)]),(.8,.36),'y')
        for k in range(-2,3): a.ell(*P(k*hw*.3,y0+th*.5),max(1,sc*.9),max(1,sc*.9),t=(.08,.08),ol=0)
        for sg in(-1,1): a.poly(Q([(sg*(hw+8),y0+th*.28),(sg*(hw+17),y0-th*.15),(sg*(hw+1),y0+th*.12)]),(.5,.4))
    yt=yr+tiers*th; a.poly(Q([(-10,yt),(-6,yt+22*fin),(0,yt+44*fin),(6,yt+22*fin),(10,yt)]),(.8,.3),'y'); a.poly(Q([(-3,yt+36*fin),(0,yt+58*fin),(3,yt+36*fin)]),(.5,.5),'y',1)
    for sg in(-1,1):                                   # sampian: tiang belang + cakram + kipas janur
        px=sg*(dw+12); yh=top-26; a.poly(R(px-8,30,px+8,yh),(.7,.5),'x')
        for k in range(8):
            y0=30+(yh-30)*k/8; a.poly(R(px-8,y0,px+8,y0+(yh-30)/8),(.5,.5) if k%2 else (.95,.95),'y',k%2,0)
        a.ell(*P(px,yh+8),16*sc,16*sc,t=(.55,.4),gold=1); a.ell(*P(px,yh+8),8*sc,8*sc,t=(.3,.3))
        for ang in np.linspace(195,345,17): a.stroke([P(px+19*math.cos(math.radians(ang)),yh+8-19*math.sin(math.radians(ang))),P(px+52*math.cos(math.radians(ang)),yh+8-52*math.sin(math.radians(ang)))],max(1,1.1*sc*.5),.3,1)
    if not deco: return
    for sg in(-1,1):
        gx=sg*(dw+62); a.ell(*P(gx,40),13*sc,17*sc,t=(.62,.38)); a.ell(*P(gx,66),8*sc,8*sc,t=(.85,.6))
        for i in range(3):
            for j in range(3): a.poly(R(gx-12+j*8,2+i*8,gx-4+j*8,10+i*8),(.08,.08) if (i+j)%2==0 else (.98,.98),'y')
        ax_=sg*(we+62)                                  # pepaga (lengkung janur) + sinar
        arc=[P(ax_+50*math.cos(math.radians(t)),52*0+50*math.sin(math.radians(t))) for t in range(0,181,10)]
        a.poly(Q([(ax_-44,0)]+[(ax_+44*math.cos(math.radians(t)),44*math.sin(math.radians(t))) for t in range(0,181,10)]),(.5,.3),'y')
        a.stroke(arc,13*sc*.5,.5,1)
        for t in np.linspace(12,168,15): a.stroke([P(ax_+52*math.cos(math.radians(t)),52*math.sin(math.radians(t))),P(ax_+82*math.cos(math.radians(t)),82*math.sin(math.radians(t)))],max(1,1.1*sc*.5),.3,1)
        for k in range(-5,6): a.stroke([P(ax_+k*7.5,0),P(ax_+k*7.5,22+8*math.cos(k*.3))],max(1,2.6*sc*.5),.45,1)
        pj=[P(sg*(we+34-46*(i/20)**2.2),480*i/20) for i in range(21)]                # penjor
        a.stroke(pj,max(1,3.6*sc*.5),.5,1)
        for y in (150,260,360): a.ell(*P(sg*(we+34-46*(y/480)**2.2),y),5*sc,5*sc,t=(.5,.4),gold=1)
        a.stroke([pj[-1],(pj[-1][0],pj[-1][1]+42*sc)],max(1,2.2*sc*.5),.5,1)

def roof(a,P,cx,y0,hw,h,t=(.78,.32)):
    a.poly([P(cx-hw-6,y0+h*.3),P(cx-hw+4,y0),P(cx+hw-4,y0),P(cx+hw+6,y0+h*.3),P(cx+hw-8,y0+h),P(cx-hw+8,y0+h)],t,'y')
def bale_kulkul(a,bx,gy,sc):
    P=lambda x,y:(bx+x*sc,gy-y*sc)
    a.poly([P(-48,0),P(48,0),P(42,135),P(-42,135)],(.6,.3),'x')
    for y in range(12,135,12): a.stroke([P(-46+y*.045,y),P(46-y*.045,y)],.5,.1)
    a.poly([P(-58,135),P(58,135),P(58,146),P(-58,146)],(.7,.4),'y')
    for x in(-44,-15,15,44): a.poly([P(x-3,146),P(x+3,146),P(x+3,225),P(x-3,225)],(.7,.45),'x',1)
    a.poly([P(-30,176),P(30,176),P(30,200),P(-30,200)],(.5,.4),'y',1)
    for x in(-18,18): a.stroke([P(x,225),P(x,200)],.6,.2,1)
    for i,(hw,h) in enumerate([(70,34),(56,32),(40,30)]): roof(a,P,0,225+i*30,hw,h)
    a.poly([P(-6,315),P(0,350),P(6,315)],(.8,.3),'y')
def bale(a,bx,gy,sc):
    P=lambda x,y:(bx+x*sc,gy-y*sc)
    a.poly([P(-70,0),P(70,0),P(70,34),P(-70,34)],(.7,.4),'y')
    for x in(-58,-20,20,58): a.poly([P(x-4,34),P(x+4,34),P(x+4,105),P(x-4,105)],(.7,.45),'x',1)
    a.poly([P(-62,48),P(62,48),P(62,64),P(-62,64)],(.55,.4),'y',1)
    for i,(hw,h) in enumerate([(88,36),(66,34)]): roof(a,P,0,105+i*30,hw,h)
    a.poly([P(-5,170),P(0,196),P(5,170)],(.8,.3),'y')
def hedge(a,gy):
    rng=np.random.default_rng(5)
    for x in range(-10,a.w+20,13):
        r=rng.integers(10,20); a.ell(x,gy-r*.5+rng.integers(-3,4),r,r*.75,t=(.55,.25))
    for x in range(8,a.w,26):
        y=gy-rng.integers(10,28); a.ell(x,y,5,4,t=(.98,.9)); a.ell(x,y,1.6,1.6,t=(.4,.4),gold=1,ol=0)
def jalak(a,x,y,sc,fl=1):
    P=lambda px,py:(x+fl*px*sc,y-py*sc)
    for lx in(-3,4): a.stroke([P(lx,0),P(lx,15)],.7*sc,.4,1)
    a.poly([P(-12,26),P(-46,11),P(-45,4),P(-10,17)],(.62,.12),'x')
    a.ell(*P(0,27),18*sc,11*sc,ang=int(-18*fl),t=(.97,.6))
    a.poly([P(-16,25),P(-30,16),P(-12,22)],(.12,.12))
    a.ell(*P(-5,28),11*sc,6*sc,ang=int(-22*fl),t=(.68,.5))
    a.poly([P(9,30),P(15,40),P(19,44),P(10,26)],(.9,.8)); a.ell(*P(15,43),7.5*sc,7.5*sc,t=(.98,.85))
    for k in range(5): a.stroke([P(11+k*1.5,48),P(3+k*2,58+k*1.2)],.5*sc,.4)
    a.ell(*P(18,43),3.6*sc,3*sc,t=(.25,.25)); a.ell(*P(18,43),1.1*sc,1.1*sc,t=(.99,.99),ol=0)
    a.poly([P(21,43),P(33,40),P(22,39.5)],(.55,.4),'y',1)

def door():
    a=Art(800,1580); R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    a.poly(R(0,0,800,1580),(.4,.58),'y',1,0)
    for k in range(25,800,50): a.stroke([(k,0),(k,1580)],1.1,.22,1)
    def flower(cx,cy,r,n=5):
        for i in range(n):
            ag=i*360/n-90; a.ell(cx+r*.55*math.cos(math.radians(ag)),cy+r*.55*math.sin(math.radians(ag)),r*.55,r*.3,ang=ag,t=(.97,.8),gold=1)
        a.ell(cx,cy,r*.2,r*.2,t=(.3,.3),gold=1)
    def spiral(cx,cy,sg,sy,k=1):
        pts=[(cx+sg*(3+i*1.5)*math.cos(i*.3)*k,cy+sy*(3+i*1.5)*math.sin(i*.3)*k) for i in range(60)]; a.stroke(pts,2,.12,1)
    for ci,(x0,x1) in enumerate([(44,388),(412,756)]):
        for y0,y1,fr in [(70,420,.5),(450,1130,1),(1160,1510,.5)]:
            a.poly(R(x0,y0,x1,y1),(.28,.5),'y',1); a.poly(R(x0+16,y0+16,x1-16,y1-16),(.5,.36),'y',1)
            cx,cy=(x0+x1)/2,(y0+y1)/2; flower(cx,cy,(120 if fr==1 else 70)); 
            for sg,sy,ax_,ay in [(1,1,x0+34,y0+34),(-1,1,x1-34,y0+34),(1,-1,x0+34,y1-34),(-1,-1,x1-34,y1-34)]: spiral(ax_,ay,sg,sy,.9 if fr==1 else .7)
            if fr==1:
                for dy in(-215,215): flower(cx,cy+dy,38)
    for r0,t,gd in [(0,.5,0),(1520,.5,0)]: a.poly(R(0,r0,800,r0+60),(t,t-.1),'y',gd)
    a.poly(R(0,0,24,1580),(.45,.45),'y',0); a.poly(R(776,0,800,1580),(.45,.45),'y',0)
    for y in(790,):
        for x in(372,428): a.ell(x,y,22,22,t=(.9,.5),gold=1); a.ell(x,y,13,13,t=(.97,.9),gold=0)
    a.stroke([(400,0),(400,1580)],3.5,.02,1)
    return a.render(3).convert('RGB')

if __name__=='__main__' and 'warna' not in __import__('sys').argv:
    import sys
    d=door(); d.crop((0,0,400,1580)).save('assets/pintu-kiri.webp',quality=88); d.crop((400,0,800,1580)).save('assets/pintu-kanan.webp',quality=88)
    ga=Art(1000,1670,2.2); kori(ga,500,1697,5.6,dw=37.3,dh=160,tiers=2,th=18,we=85,bh=30,fin=.45,deco=False); gi=ga.render(2); ar=np.array(gi); ar[631:1529,291:709,3]=0; Image.fromarray(ar).save('assets/gapura.webp',quality=90)   # lubang pintu dikosongkan
    for v,(W,Hc,gyc,g,sc,bxo,pp) in {'hp':(1080,720,712,1494,1.15,400,(1.15,)),'pc':(1920,600,592,863,.9,560,(.9,))}.items():
        old=Image.open(f'assets/view/pura-{v}.webp').convert('RGBA'); arr=np.array(old); arr[:g-6,:,3]=0; new=Image.fromarray(arr)
        a=Art(W,Hc); bale(a,W/2-bxo,gyc,sc*.95); bale_kulkul(a,W/2+bxo,gyc,sc); kori(a,W/2,gyc,sc); hedge(a,gyc+4)
        new.alpha_composite(a.render(7),(0,g-6-gyc)); new.save(f'assets/view/pura-{v}.webp',quality=90)

def hewan_dan_warna():   # ganti rusa dengan jalak bali, variasi warna lembut (tetap biru-putih)
    import importlib.util
    for v in('hp','pc'):
        im=Image.open(f'assets/view/air-{v}.webp').convert('RGBA'); A=np.array(im); r,g,b,al=[A[...,i].astype(int) for i in range(4)]
        gold=((al>60)&(r>g+12)&(g>b+20)).astype(np.uint8); gold=cv2.dilate(gold,np.ones((7,7),np.uint8))
        n,lb,st,cen=cv2.connectedComponentsWithStats(gold); rgb=cv2.inpaint(np.ascontiguousarray(A[...,:3]),gold,5,cv2.INPAINT_TELEA)
        ap=cv2.inpaint(np.ascontiguousarray(A[...,3]),gold,5,cv2.INPAINT_TELEA); A[...,:3]=rgb; A[...,3]=ap; out=Image.fromarray(A)
        top=int(st[1:,1].min())-20 if n>1 else 0; art=Art(A.shape[1],A.shape[0]-top)
        for i in range(1,n):
            x,y,w,h,ar=st[i]
            if ar<900: continue
            jalak(art,x+w*(.5 if w<h*1.6 else .62),y+h-top-2,max(1.0,h/62*.75),1 if x>A.shape[1]/2 else -1)
        out.alpha_composite(art.render(9),(0,top)); out.save(f'assets/view/air-{v}.webp',quality=90)
    tint={'pohon-kiri':(.93,1.0,.97),'pohon-kanan':(.93,1.0,.97),'gunung':(1.03,.98,1.03)}
    for n,m in tint.items():
        for v in('hp','pc'):
            p=f'assets/view/{n}-{v}.webp'; A=np.array(Image.open(p).convert('RGBA')).astype(np.float32); A[...,:3]=np.clip(A[...,:3]*m,0,255); Image.fromarray(A.astype(np.uint8)).save(p,quality=90)
if __name__=='__main__' and 'warna' in __import__('sys').argv: hewan_dan_warna()
