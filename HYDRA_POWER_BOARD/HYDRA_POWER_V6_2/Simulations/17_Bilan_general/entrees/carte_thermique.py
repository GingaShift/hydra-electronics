"""Etape 09 : temperature de la carte a l'equilibre (differences finies, 4 couches).
Usage : python3 carte_thermique.py HYDRA_POWER_V6_1.kicad_pcb [pas_en_mm]
Demande numpy, scipy et shapely 2. Le pas de 1 mm prend quelques secondes, 0,5 mm environ 10 s par cas.
Resultat = echauffement au-dessus de l'air du caisson et de la plaque, supposes a la meme temperature."""
import sys, math, time, re
import numpy as np, shapely, scipy.sparse as sp, scipy.sparse as sps
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from scipy.sparse.linalg import spsolve, splu
def parse(p):
    s=open(p,encoding='utf8').read()
    tok=re.compile(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)')
    st=[[]]
    for m in tok.finditer(s):
        if m.group(2)=='(' : st.append([])
        elif m.group(2)==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(m.group(1) if m.group(1) is not None else m.group(3))
    return st[0][0]
def get(n,k): 
    for c in n:
        if isinstance(c,list) and c and c[0]==k: return c
def all_(n,k): return [c for c in n if isinstance(c,list) and c and c[0]==k]
b=parse(sys.argv[1])
L=['F.Cu','In1.Cu','In2.Cu','B.Cu']; Z=[0.0,0.21,1.27,1.6]
F=lambda x:float(x)
zones={};
for z in [q for q in all_(b,'zone') if get(q,'net_name') or get(q,'net')]:
    n=(get(z,'net_name')or get(z,'net'))[-1]
    for fp in all_(z,'filled_polygon'):
        pts=[(F(p[1]),F(p[2])) for p in all_(get(fp,'pts'),'xy')]
        zones.setdefault((n,get(fp,'layer')[1]),[]).append(shapely.make_valid(Polygon(pts)))
for s in all_(b,'segment'):
    a=get(s,'start');e=get(s,'end')
    zones.setdefault((get(s,'net')[-1],get(s,'layer')[1]),[]).append(LineString([(F(a[1]),F(a[2])),(F(e[1]),F(e[2]))]).buffer(F(get(s,'width')[1])/2))
vias={}
for v in all_(b,'via'):
    p=get(v,'at'); vias.setdefault(get(v,'net')[-1],[]).append((F(p[1]),F(p[2])))
pads={}
for f in all_(b,'footprint'):
    ref=[p[2] for p in all_(f,'property') if p[1]=='Reference'][0]
    at=[F(x) for x in get(f,'at')[1:]]; r=at[2] if len(at)>2 else 0
    for p in all_(f,'pad'):
        pa=[F(x) for x in get(p,'at')[1:]]; w,h=[F(x) for x in get(p,'size')[1:3]]
        t=math.radians(r); x=at[0]+pa[0]*math.cos(t)+pa[1]*math.sin(t); y=at[1]-pa[0]*math.sin(t)+pa[1]*math.cos(t)
        ang=pa[2] if len(pa)>2 else r
        g=affinity.translate(affinity.rotate(box(-w/2,-h/2,w/2,h/2),-ang),x,y)
        n=(get(p,'net')or['','']) [-1]; tht='*.Cu' in get(p,'layers')
        pads[(ref,p[1])]=dict(net=n,g=g,tht=tht,xy=(x,y))
        if n:
            for l in (L if tht else ['F.Cu']): zones.setdefault((n,l),[]).append(g)
rho=1.72e-8*(1+0.00393*40)  # 60 C
def solve(net,inj,tcu,h=0.25):
    gx=np.arange(35,259+h,h);gy=np.arange(55,141+h,h)
    X,Y=np.meshgrid(gx,gy); idx=-np.ones((4,)+X.shape,int);N=0
    for k,l in enumerate(L):
        if (net,l) not in zones: continue
        u=unary_union(zones[(net,l)]); shapely.prepare(u)
        m=shapely.contains_xy(u,X,Y); c=m.sum(); idx[k][m]=np.arange(N,N+c); N+=c
    R=[];C=[];G=[]
    def add(i,j,g): R.append(i);C.append(j);G.append(np.broadcast_to(g,np.shape(i)).ravel())
    for k in range(4):
        gs=tcu[k]/rho
        for a,bb in((idx[k][:,:-1],idx[k][:,1:]),(idx[k][:-1],idx[k][1:])):
            q=(a>=0)&(bb>=0); add(a[q],bb[q],gs)
    def near(k,x,y): 
        i=int(round((y-55)/h)); j=int(round((x-35)/h)); return idx[k][i,j]
    A=math.pi*0.3e-3*20e-6; vl=[]
    for (x,y) in vias.get(net,[]):
        ks=[k for k in range(4) if near(k,x,y)>=0]
        for a,c in zip(ks,ks[1:]):
            g=A/(rho*(Z[c]-Z[a])*1e-3); i=near(a,x,y);j=near(c,x,y); add(np.array([i]),np.array([j]),g); vl.append((x,y,i,j,g))
    rhs=np.zeros(N)
    for (ref,pn),p in pads.items():
        if p['net']==net and p['tht']:
            shapely.prepare(p['g']); m=shapely.contains_xy(p['g'],X,Y)
            for a in range(3):
                q=m&(idx[a]>=0)&(idx[a+1]>=0); add(idx[a][q],idx[a+1][q],50.)
    probes={}
    for key,I in inj.items():
        p=pads[key]; assert p['net']==net,(key,p['net'],net)
        m=shapely.contains_xy(p['g'],X,Y)&(idx[0]>=0); n=idx[0][m]; rhs[n]+=I/len(n); probes[key]=n
        add(np.full(len(n)-1,n[0]),n[1:],1e4)
    R=np.concatenate(R);C=np.concatenate(C);G=np.concatenate(G).astype(float)
    ncomp,lab=sp.csgraph.connected_components(sp.coo_matrix((G,(R,C)),(N,N)),directed=False)
    labs={k:lab[n[0]] for k,n in probes.items()}; assert len(set(labs.values()))==1,labs
    keep=lab==list(labs.values())[0]; re=-np.ones(N,int); re[keep]=np.arange(keep.sum())
    q=keep[R]; r=re[R[q]];c=re[C[q]];g=G[q]; n=keep.sum()
    M=sp.coo_matrix((np.concatenate([g,g,-g,-g]),(np.concatenate([r,c,r,c]),np.concatenate([r,c,c,r]))),(n,n)).tocsc()
    b2=rhs[keep]; V=np.zeros(n); V[1:]=spsolve(M[1:,1:],b2[1:])
    VV=np.full(N,np.nan); VV[keep]=V
    P=float((g*(V[r]-V[c])**2).sum())
    vi=[(abs(VV[i]-VV[j])*g,x,y) for x,y,i,j,g in vl if keep[i] and keep[j]]
    vi.sort(reverse=True)
    # linear current density A/mm
    J=np.zeros((4,)+X.shape)
    for k in range(4):
        v=np.where(idx[k]>=0,VV[np.maximum(idx[k],0)],np.nan); gs=tcu[k]/rho
        jx=np.zeros(X.shape);jy=np.zeros(X.shape)
        jx[:,:-1]=np.nan_to_num((v[:,:-1]-v[:,1:])*gs/h); jy[:-1]=np.nan_to_num((v[:-1]-v[1:])*gs/h)
        J[k]=np.hypot(jx,jy)
    pv={k:float(np.nanmean(VV[n])) for k,n in probes.items()}
    return pv,P,vi,J,X,Y
tcu=[70e-6,35e-6,35e-6,70e-6]
br=lambda r,f1,f2,v:{(r,'4'):-34,(f1,'1'):17,(f2,'1'):17}
cases=[('48V_RAW',{('J1','2'):25,('F1','1'):-25}),('48V_F',{('F1','2'):25,('Q1','2'):-25}),('COMMON',{('Q1','3'):25,('Q2','3'):-25}),('48V_POST',{('Q2','2'):25,('R1','1'):-25}),
('48V_PROT',{('R1','4'):25,('F100','1'):-7.5,('F200','1'):-7.5,('F300','1'):-7.5,('F8','1'):-1.8,('F9','1'):-0.7}),
('48V_A',{('F100','2'):10,('U100','1'):-10}),('48V_B',{('F200','2'):10,('U200','1'):-10})]
for a,u,m in(('A','U100',1),('B','U200',3),('C','U300',5)): cases.append((f'12V_{a}',{(u,'8'):34,(f'R11{m}','1'):-17,(f'R11{m+1}','1'):-17}))
for m in range(1,7): cases+=[(f'M{m}_FUS',{(f'R11{m}','4'):17,(f'F1{m}','1'):-17}),(f'M{m}_12V',{(f'F1{m}','2'):17,(f'J1{m}','2'):-17})]
cases+=[('GRIP_12V',{('F4','2'):6,('J4','1'):-6}),('ROT_12V',{('F5','2'):3,('J5','1'):-3}),('12V_AUX',{('J8','4'):12,('F4','1'):-6,('F5','1'):-3,('F6','1'):-3}),('5V_SYS',{('J9','4'):5,('F3','1'):-4.5,('F2','1'):-.5}),('PI_5V',{('F3','2'):4.5,('J3','1'):-4.5}),
('GND',{**{(f'J{k}','1'):15 for k in range(11,17)},**{(f'U{u}','4'):-30 for u in(100,200,300)},**{(f'U{u}','3'):7.5 for u in(100,200,300)},('J8','2'):1.8,('J9','2'):.7,('J1','1'):-25})]

G48=['48V_RAW','48V_F','COMMON','48V_POST','48V_PROT']; Gaux12=['GRIP_12V','ROT_12V','12V_AUX']; Gaux5=['5V_SYS','PI_5V']
JP={}   # pertes par effet Joule de chaque reseau, ramenees sur une grille de 0,5 mm
for net,inj in cases:
    hh_=.25 if net!='GND' else .4
    pv,P,vi,J,X,Y=solve(net,inj,tcu,hh_)
    p=np.stack([J[k]**2*rho/tcu[k]*hh_**2 for k in range(4)]); p*=P/p.sum()
    ix=np.clip(((X-35)/.5).astype(int),0,447); iy=np.clip(((Y-55)/.5).astype(int),0,171); q=np.zeros((4,172,448))
    for k in range(4): np.add.at(q[k],(iy,ix),p[k])
    JP[net]=(P,q)

# ---------- thermique ----------
KCU=385.; KXY=.8; KZ=.3
Zc=[(0,.07),(.27,.305),(1.275,1.31),(1.51,1.58)]  # epaisseur des couches, mm (cuivre)
dz=[.2e-3,.97e-3,.2e-3]; tfr=np.array([.1,.585,.585,.1])*1e-3
nets=sorted({n for n,l in zones}); nid={n:i+1 for i,n in enumerate(nets)}
def raster(h):
    nx,ny=int(round(224/h)),int(round(86/h)); x=35+h*(np.arange(nx)+.5); y=55+h*(np.arange(ny)+.5); X,Y=np.meshgrid(x,y)
    lab=np.zeros((4,ny,nx),int); vide=0
    for (n,l),gs in zones.items():
        k=L.index(l) if l in L else -1
        if k<0: continue
        u=unary_union(gs); shapely.prepare(u); m=shapely.contains_xy(u,X,Y); lab[k][m&(lab[k]==0)]=nid[n]
    # pastilles sans reseau (plaquettes de fixation, broches libres)
    return X,Y,lab
def masque(ref,pn,X,Y):
    p=pads[(ref,pn)]; m=shapely.contains_xy(p['g'],X,Y)
    if not m.any(): j=np.argmin((X-p['xy'][0])**2+(Y-p['xy'][1])**2); m=np.zeros(X.shape,bool); m.flat[j]=True
    return m
MOD=('U100','U200','U300')
class Carte:
    def __init__(s,h=.5,hh=8.,hb=8.,Rbp=None,Rsec=35.,tcu=tcu,sans_vias=False,Gext=None):
        """hh,hb : echange dessus/dessous W/m2K ; Rbp : module vers plaque froide K/W (None = pas de plaque) ; Rsec : module vers air K/W ; Gext : [(masque,G)] ponts supplementaires vers T=0 face dessous"""
        s.h=h; X,Y,lab=raster(h); s.X,s.Y,s.lab=X,Y,lab; ny,nx=X.shape; s.n1=nx*ny; N=4*s.n1+3; id_=np.arange(4*s.n1).reshape(4,ny,nx); s.id=id_
        I,J,G=[],[],[]; add=lambda a,b,g:(I.append(np.ravel(a)),J.append(np.ravel(b)),G.append(np.broadcast_to(g,np.shape(a)).ravel().astype(float)))
        for k in range(4):
            for a,b,la,lb in ((id_[k][:,:-1],id_[k][:,1:],lab[k][:,:-1],lab[k][:,1:]),(id_[k][:-1],id_[k][1:],lab[k][:-1],lab[k][1:])):
                add(a,b,KXY*tfr[k]+np.where((la==lb)&(la>0),KCU*tcu[k],0))
            if k<3: add(id_[k],id_[k+1],KZ*(h*1e-3)**2/dz[k])
        A=math.pi*.3e-3*20e-6
        if not sans_vias:
            for n,vs in vias.items():
                for (x,y) in vs:
                    i,j=min(int((y-55)/h),ny-1),min(int((x-35)/h),nx-1); ks=[k for k in range(4) if lab[k][i,j]==nid.get(n,-1)]
                    for a,b in zip(ks,ks[1:]): add(np.array([id_[a][i,j]]),np.array([id_[b][i,j]]),KCU*A/sum(dz[a:b]))
        for (r,pn),p in pads.items():
            if p['tht']:
                m=masque(r,pn,X,Y)
                for k in range(3): add(id_[k][m],id_[k+1][m],3.)   # broche et percage metallise
        # modules
        s.gp={}
        for q,u in enumerate(MOD):
            for pn in range(1,16):
                L_=4e-3; d=1.57e-3 if pn in(4,8) else (1.02e-3 if pn<8 else .5e-3); g=KCU*math.pi*d*d/4/L_
                m=masque(u,str(pn),X,Y); e=id_[0][m]; add(e,np.full(len(e),4*s.n1+q),g/len(e))
        dg=np.zeros(N); aire=(h*1e-3)**2
        s.sous=np.zeros(X.shape,bool)
        for u in MOD:
            c=[ (pads[(u,str(p))]['xy']) for p in range(1,9)]; xs=[a for a,_ in c]; ys=[b for _,b in c]; cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2
            s.sous|=(abs(X-cx)<29.2)&(abs(Y-cy)<18.4)
        dg[id_[0][~s.sous]]+=hh*aire; dg[id_[3].ravel()]+=hb*aire
        g=1/Rsec+(0 if Rbp is None else 1/Rbp); dg[-3:]+=g; s.gmod=g; s.dg=dg
        if Gext:
            for m,gg in Gext: dg[id_[3][m]]+=gg/m.sum()
        I,J,G=map(np.concatenate,(I,J,G)); M=sps.coo_matrix((np.r_[G,G,-G,-G],(np.r_[I,J,I,J],np.r_[I,J,J,I])),(N,N)).tocsc()+sps.diags(dg).tocsc(); s.M=M; s.N=N; t=time.time(); s.lu=splu(M,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0,options=dict(SymmetricMode=True)); s.t=time.time()-t
    def charge(s,reg):
        b=np.zeros(s.N);
        def pad(ref,pns,P):
            for pn in pns:
                m=masque(ref,pn,s.X,s.Y); e=s.id[0][m]; b[e]+=P/len(pns)/len(e)
        Im,P12,P5,I,om=reg; I12,I5=P12/12,P5/5; kf=1.3; IM=list(Im) if hasattr(Im,'__len__') else [Im]*6; OM=list(om) if hasattr(om,'__len__') else [om]*3; IBR=[(12*(IM[2*q]+IM[2*q+1])+OM[q])/43 for q in range(3)]      # etape 15 : courant par moteur
        b[-3:]+=OM
        for m in range(1,7):
            i=IM[m-1]; pad(f'R11{m}',['1','4'],i**2*1e-3); pad(f'F1{m}',['1','2'],i**2*3.1e-3*kf); pad(f'J1{m}',['1','2'],i**2*1e-3)
        for f,R_,i in (('F8',.0096,P12/.88/48),('F4',.0096,0),('F5',.0227,I12*.25),('F6',.016,I12*.25),('F3',.009,I5*.9),('F2',.153,I5*.1)): pad(f,['1','2'],kf*R_*i*i)
        for f,i in zip(('F100','F200','F300'),IBR): pad(f,['1','2'],i**2*3.1e-3*kf)
        pad('Q1',['2'],I*I*2.35e-3); pad('Q2',['2'],I*I*2.35e-3); pad('R1',['1','4'],I*I*1e-3); pad('F1',['1','2'],I*I*1.7e-3*kf); pad('J1',['1','2'],I*I*.6e-3)
        m=~s.sous; b[s.id[0][m]]+=.5/m.sum()   # puce de protection, mesures et LED, reparties
        r=int(round(s.h/.5))
        def facteur(net):
            if net in('48V_A','48V_B','48V_C'): return (IBR['ABC'.index(net[-1])]/10)**2
            if net[0]=='M' and net[1:2].isdigit(): return (IM[int(net[1])-1]/17)**2
            if net[:4]=='12V_' and net[-1] in 'ABC': q='ABC'.index(net[-1]); return ((IM[2*q]+IM[2*q+1])/34)**2
            return (sum(i*i for i in IM)/6)/17**2      # masse : moyenne quadratique
        for net,(P,q) in JP.items():
            f=(I/25)**2 if net in G48 else (I12/12)**2 if net in Gaux12 else (I5/5)**2 if net in Gaux5 else facteur(net)
            qq=q if r==1 else q.reshape(4,q.shape[1]//r,r,q.shape[2]//r,r).sum((2,4)) if r>1 else None
            b[:4*s.n1]+=f*qq.ravel()
        return b
    def go(s,reg):
        b=s.charge(reg); T=s.lu.solve(b); s.P=b.sum(); s.sort=float((s.dg*T).sum()); return T[:4*s.n1].reshape(4,*s.X.shape),T[-3:]
om=lambda Ib: float(np.interp(Ib,np.arange(0,51,5.),[7.4,7.7,8.4,10.0,12.2,14.2,16.2,18.5,21.2,24.2,27.5]))
REG={'Désarmé':(0,0,8,.4,1.41),'Armé, moteurs arrêtés':(0,0,8,.7,om(0)),'Usage normal':(5,40,10,9.7,om(10)),'Maximum (22 A)':(9.8,150,20,21.8,om(19.6))}

if __name__=='__main__':
    h=float(sys.argv[2]) if len(sys.argv)>2 else 1.
    for nom,k in (('sans plaque',{}),('convertisseurs sur plaque froide',dict(Rbp=1.))):
        c=Carte(h=h,**k)
        for n,r in REG.items():
            T,Tm=c.go(r); v=lambda ref,pn: T[0][masque(ref,pn,c.X,c.Y)].mean()
            print(f"{nom:34s}{n:24s} pertes {c.P:5.1f} W, sorties {c.sort:5.1f} W | echauffement : carte {T.max():6.1f}  Q1 {v('Q1','2'):6.1f}  Q2 {v('Q2','2'):6.1f}  F1 {max(v('F1','1'),v('F1','2')):6.1f}  modules {Tm.max():6.1f} C")
