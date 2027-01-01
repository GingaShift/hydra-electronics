"""Etape 07, solveur KiPI (github.com/drewsum/KiPI) appele sans son interface.
Usage : PYTHONPATH=<dossier KiPI> python courant_kipi.py carte.kicad_pcb sortie.json [maille_mm] [reseau ...]"""
import sys, json, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cas_de_courant import CAS
from kipi.sources.registry import open_board
from kipi.dc.solver import run, pads_for, NetProblem, VoltageSource, CurrentLoad, SolveSettings
import numpy as np
def main():
    snap=open_board(sys.argv[1]).load()
    print([(c.name,c.thickness_mm) for c in snap.stackup.copper])
    h=float(sys.argv[3]) if len(sys.argv)>3 else 0.5
    grand=os.environ.get("PASTILLE_CUIVRE")=="1"
    R={}
    champs={}
    for net,cas in CAS.items():
        if len(sys.argv)>4 and net not in sys.argv[4:]: continue
        t0=time.time()
        ids={k:[p.id for p in pads_for(snap,net,k[0],[k[1]])] for k in cas}
        ref=max(cas,key=lambda k:cas[k]) if net!="GND" else ("J1","1")
        src=[VoltageSource("ref",ids[ref],0.0)]
        loads=[CurrentLoad(f"{k[0]}.{k[1]}",ids[k],-i) for k,i in cas.items() if k!=ref]
        s=SolveSettings(max_edge_mm=h,rho_ohm_mm=1.72e-5,large_pads_as_copper=grand)
        r=run(snap,NetProblem(net,src,loads,s,temperature=lambda xy: np.full(len(xy),60.0)))
        f=r.fields; m=f.summary
        v={t.name:t.v_mean for t in f.terminals}
        vias=sorted(((x.current,x.power,*x.position,x.kind) for x in f.vias),reverse=True)
        R[net]=dict(dV_mV=1e3*(max(v.values())-min(v.values())),P_W=m["power_copper"]+m["power_barrels"],P_vias_W=m["power_barrels"],
          Jmax=m["j_max"],bilan=m["energy_balance_error"],vias=vias[:40],n_vias=len([x for x in f.vias if x.kind=="via"]),
          n_pastilles={f"{k[0]}.{k[1]}":len(i) for k,i in ids.items()},n_tri=len(f.j_density),t=time.time()-t0)
        champs[net]=(r.mesh.points[r.mesh.tris].mean(1),np.array(r.mesh.tri_layer),f.j_density,f.tri_power,f.tri_area)
        print(net,{k:(round(x,3) if isinstance(x,float) else x) for k,x in R[net].items() if k not in("vias","n_pastilles")},[round(x[0],2) for x in vias[:3]],{k:n for k,n in R[net]["n_pastilles"].items() if n>1},flush=True)
    json.dump(R,open(sys.argv[2],"w"),indent=1)
    if os.environ.get("CHAMPS"):
        np.savez_compressed(os.environ["CHAMPS"],**{f"{n}|{q}":a for n,t in champs.items() for q,a in zip(("xy","couche","J","P","aire"),t)})

if __name__=="__main__": main()
