"""Etape 07 : lit les fichiers .vtu exportes par padne et rend, par reseau, la chute de tension et la puissance.
Usage : python lire_padne.py dossier_vtu carte.kicad_pcb dossier_scripts sortie.npz sortie.json"""
import sys, re, json
import xml.etree.ElementTree as ET
import numpy as np, shapely
from shapely.ops import unary_union
vtu,pcb,scripts,oz,oj=sys.argv[1:6]
sys.argv=["x"]; sys.path.insert(0,scripts)
import ir61
from cas_de_courant import CAS
SIG=5.0243e7; EP={"F.Cu":70e-6,"In1.Cu":35e-6,"In2.Cu":35e-6,"B.Cu":70e-6}
cuivre={k:unary_union(v) for k,v in ir61.zones.items() if k[0] in CAS}
for u in cuivre.values(): shapely.prepare(u)
SY=1 if ET.parse(f"{vtu}/F.Cu.vtu").getroot().find(".//Points/DataArray").text.split()[1][0]!="-" else -1  # KiCad compte y vers le bas
M={n:[] for n in CAS}
arr=lambda e:np.array(e.text.split(),float)
for l,t in EP.items():
    for pc in ET.parse(f"{vtu}/{l}.vtu").getroot().iter("Piece"):
        V=arr(pc.find("PointData/DataArray")); X=arr(pc.find("Points/DataArray")).reshape(-1,3)[:,:2]*[1,SY]
        c=[e for e in pc.find("Cells") if e.get("Name")=="connectivity"][0]; T=arr(c).astype(int).reshape(-1,3)
        if len(T)==0: continue
        g=X[T].mean(1); a=np.linspace(0,len(g)-1,min(25,len(g))).astype(int)
        s={n:shapely.contains_xy(u,g[a,0],g[a,1]).mean() for (n,ll),u in cuivre.items() if ll==l}
        n=max(s,key=s.get)
        if s[n]<0.6: continue
        p=X[T]; d2=p[:,1]-p[:,0]; d3=p[:,2]-p[:,0]; f1=V[T[:,1]]-V[T[:,0]]; f2=V[T[:,2]]-V[T[:,0]]
        det=d2[:,0]*d3[:,1]-d2[:,1]*d3[:,0]
        ex=(f1*d3[:,1]-f2*d2[:,1])/det; ey=(-f1*d3[:,0]+f2*d2[:,0])/det
        E=np.hypot(ex,ey)*1e3; A=np.abs(det)/2
        M[n].append((l,X,V,g,SIG*E*1e-6,SIG*t*E**2*A*1e-6,-ex,-ey,A))
R={}; Z={}
for n,cas in CAS.items():
    if not M[n]: print("rien",n); continue
    P=sum(m[5].sum() for m in M[n]); v={}
    for (r,p),i in cas.items():
        pad=ir61.pads[(r,p)]; best=[]
        for l,X,V,*_ in M[n]:
            if not pad["tht"] and l!="F.Cu": continue
            # pastille CMS : point central ; pastille traversante : bord du trou
            q=shapely.contains_xy(pad["g"].buffer(0.05),X[:,0],X[:,1])
            if q.any():
                if pad["tht"]: best.append(V[q].mean())
                else: best.append(V[q][np.argmin(np.hypot(*(X[q]-pad["xy"]).T))])
        v[f"{r}.{p}"]=float(np.mean(best)) if best else float("nan")
        if not best:   # pastille plus petite que la maille : sommet le plus proche
            v[f"{r}.{p}"]=float(min(((np.hypot(*(X-pad["xy"]).T).min(),V[np.hypot(*(X-pad["xy"]).T).argmin()]) for l,X,V,*_ in M[n] if l=="F.Cu"))[1])
    Ptot=sum(i*v[f"{r}.{p}"] for (r,p),i in cas.items())
    R[n]=dict(dV_mV=1e3*(max(v.values())-min(v.values())),P_cuivre_W=float(P),P_bornes_W=float(Ptot))
    print(n,{k:round(x,3) for k,x in R[n].items()})
    Z[n+"|xy"]=np.concatenate([m[3] for m in M[n]]); Z[n+"|J"]=np.concatenate([m[4] for m in M[n]]); Z[n+"|P"]=np.concatenate([m[5] for m in M[n]])
    for k,i in (("|ex",6),("|ey",7),("|aire",8)): Z[n+k]=np.concatenate([m[i] for m in M[n]])
    Z[n+"|couche"]=np.concatenate([np.full(len(m[3]),list(EP).index(m[0])) for m in M[n]])
json.dump(R,open(oj,"w"),indent=1); np.savez_compressed(oz,**Z)
