"""Etape 06 : modele moyen du 48 V et des trois branches 12 V. Lancer : python3 modele_moteurs.py"""
import numpy as np

EFF, KP, KI, t0 = .955, 20., 8e4, 1e-3

def poles(P,L=50e-6,R=.21,C=454e-6,esr=.05,V=None,Vs=48.):
    if V is None:
        d=Vs*Vs-4*R*P
        if d<0: return None,None
        V=(Vs+np.sqrt(d))/2
    g=-P/V**2                      # conductance negative
    # etats i (cable), vc : noeud v = (vc/esr + i)/(1/esr+g)
    k=1/(1/esr+g); A=np.array([[-(R+k)/L,-(k/esr)/L],[(k/esr)/C, (k/esr-1)/(esr*C)]])
    return np.linalg.eigvals(A),V

def Cmin(P,**k):
    lo,hi=1e-6,5e-2
    for _ in range(60):
        m=np.sqrt(lo*hi); p,_v=poles(P,C=m,**k)
        if p is None: return np.nan
        if p.real.max()<0: hi=m
        else: lo=m
    return hi

def conv(Co,esrc,step,kp,ki,I0=25.,tend=3e-3,rate=1e6,fc=None,Ilim=60.,n=6000):
    t=np.linspace(0,tend,n); dt=t[1]-t[0]; v=12.; ii=I0; iL=I0; out=[]
    vc=12.; w=2*np.pi*20e3
    for x in t:
        io=I0+np.clip((x-2e-4)*rate,0,abs(step))*np.sign(step)
        v=vc+esrc*(iL-io); e=12-v; ii+=ki*e*dt; ii=np.clip(ii,0,Ilim); ref=np.clip(ii+kp*e,0,Ilim); iL+=(ref-iL)*min(1,w*dt); vc+=(iL-io)/Co*dt; out.append((x,v,iL,io))
    return np.array(out)

def sys6(Ib,tend,Paux=214.,L=50e-6,R=.21,C=454e-6,esr=.05,Co=1000e-6,eo=.02,Vs=48.,dt=2e-6,aux_t=None,ocp=None):
    """Ib : liste de 3 fonctions courant de branche (A). Moyenne sur la periode de decoupage."""
    n=int(tend/dt); I0=np.array([f(0.) for f in Ib]); P0=(12*I0).sum()/EFF+Paux
    V=(Vs+np.sqrt(Vs*Vs-4*R*P0))/2; i=P0/V; vc=V; w=2*np.pi*20e3
    vo=np.full(3,12.); ii=I0.copy(); iL=I0.copy(); on=1.; tm=0; out=np.empty((n,10)); v=V; tc=None
    for k in range(n):
        t=k*dt; io=np.array([f(t) for f in Ib]); vout=vo+eo*(iL-io); e=12-vout
        ii=np.clip(ii+KI*e*dt,0,60); ref=np.clip(ii+KP*e,0,60); iL=iL+(ref-iL)*min(1,w*dt); vo=vo+(iL-io)/Co*dt
        P=(vout*iL).sum()/EFF+Paux; ic=P/max(v,20)
        sc=i if on else 0.
        v=vc+esr*(sc-ic); vc+=(sc-ic)/C*dt
        i+= (Vs-R*i-v)/L*dt if on else 0.
        if ocp and on:
            tm=tm+dt if i>ocp[0] else max(0,tm-dt*5)
            if tm>ocp[1]: on=0.; tc=t; i=0.
        out[k]=(t,v,i,*vout,*iL,P)
        if v<31: out=out[:k+1]; break
    return out,tc

ech = lambda a, b, t0, tr: (lambda t: a+(b-a)*np.clip((t-t0)/tr, 0, 1))

if __name__ == '__main__':
    print('C minimale 1070 W (uF) :', Cmin(1070, esr=1e-4)*1e6)
    o = conv(470e-6, .018, 12.5, KP, KI); print('reglage : creux de', 12-o[:,1].min(), 'V pour 0,5 V dans la datasheet')
    for nom, tr in (('10 us', 1e-5), ('10 ms', 1e-2)):
        o, _ = sys6([ech(0, 22, t0, tr)]*3, 2e-2); print(nom, 'entree min', o[:,1].min().round(1), 'V')
