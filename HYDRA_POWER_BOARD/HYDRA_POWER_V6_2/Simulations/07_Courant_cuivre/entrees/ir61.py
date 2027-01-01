import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sx import *
import math,numpy as np,shapely,time,json
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely import affinity
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
b=parse(os.environ.get('CARTE','HYDRA_POWER_V6_1.kicad_pcb'))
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
H=float(__import__("os").environ.get("H","0.25"))
if __name__=='__main__':
    br=lambda r,f1,f2,v:{(r,'4'):-34,(f1,'1'):17,(f2,'1'):17}
    cases=[('48V_RAW',{('J1','2'):25,('F1','1'):-25}),('48V_F',{('F1','2'):25,('Q1','2'):-25}),('COMMON',{('Q1','3'):25,('Q2','3'):-25}),('48V_POST',{('Q2','2'):25,('R1','1'):-25}),
    ('48V_PROT',{('R1','4'):25,('F100','1'):-7.5,('F200','1'):-7.5,('F300','1'):-7.5,('F8','1'):-1.8,('F9','1'):-0.7}),
    ('48V_A',{('F100','2'):10,('U100','1'):-10}),('48V_B',{('F200','2'):10,('U200','1'):-10})]
    for a,u,m in(('A','U100',1),('B','U200',3),('C','U300',5)): cases.append((f'12V_{a}',{(u,'8'):34,(f'R11{m}','1'):-17,(f'R11{m+1}','1'):-17}))
    for m in range(1,7): cases+=[(f'M{m}_FUS',{(f'R11{m}','4'):17,(f'F1{m}','1'):-17}),(f'M{m}_12V',{(f'F1{m}','2'):17,(f'J1{m}','2'):-17})]
    cases+=[('GRIP_12V',{('F4','2'):6,('J4','1'):-6}),('ROT_12V',{('F5','2'):3,('J5','1'):-3}),('12V_AUX',{('J8','4'):12,('F4','1'):-6,('F5','1'):-3,('F6','1'):-3}),('5V_SYS',{('J9','4'):5,('F3','1'):-4.5,('F2','1'):-.5}),('PI_5V',{('F3','2'):4.5,('J3','1'):-4.5}),
    ('GND',{**{(f'J{k}','1'):15 for k in range(11,17)},**{(f'U{u}','4'):-30 for u in(100,200,300)},**{(f'U{u}','3'):7.5 for u in(100,200,300)},('J8','2'):1.8,('J9','2'):.7,('J1','1'):-25})]
    sel=sys.argv[1:]; 
    for nm,t in (('2oz ext/1oz int',[70e-6,35e-6,35e-6,70e-6]),):
        for net,inj in cases:
            if sel and net not in sel: continue
            t0=time.time(); pv,P,vi,J,X,Y=solve(net,inj,t,H if net!="GND" else H)
            q=J.max(axis=0); nz=J[J>0]; k=np.unravel_index(np.argmax(np.where(J>0,J,0)),J.shape)
            print(f"{nm:16s}{net:10s} dV={1e3*(max(pv.values())-min(pv.values())):6.1f}mV P={P:5.2f}W Jmax={J.max():5.1f}A/mm@{L[k[0]]}({X[k[1],k[2]]-35:.0f},{Y[k[1],k[2]]-55:.0f}) J99={np.percentile(nz,99):4.1f} via max="+(', '.join(f'{a:.1f}A({x-35:.0f},{y-55:.0f})' for a,x,y in vi[:3]))+f' n>1.0A={sum(a>1.0 for a,_,_ in vi)}/{len(vi)} {time.time()-t0:.0f}s',flush=True)
