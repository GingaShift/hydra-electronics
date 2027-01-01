"""Etape 11, controle : la plaque du dessus seule, en 3D, avec Elmer. Compare au modele 2D de refroidissement.py.
Usage : appel de elmer_plaque(m, dossier) ou m est un Montage deja resolu par go()."""
import numpy as np, os, subprocess
import refroidissement as rf
def elmer_plaque(m, d, h=(2., 2., 2.), cote="gauche", bouts=1, Rb=.1, larg=80., Req=1.8):
    os.makedirs(d+"/m", exist_ok=True); ep=m.eps[0]; nx,ny,nz=int(rf.LP/h[0]),int(larg/h[1]),int(ep/h[2]); c=m.c; T=m.T
    id_=lambda i,j,k:1+i+(nx+1)*(j+(ny+1)*k); w=[]
    x0=lambda i:rf.X0+h[0]*(i+.5); y0=lambda j:43-larg/2+h[1]*(j+.5)
    # puissances recues par la plaque, prises dans le modele couple
    zones=[]
    for q,(x,y) in enumerate(rf.CENTRES):
        k=(abs(m.PX-x)<29.2)&(abs(m.PY-y)<18.4); zones.append(((x-29.2,x+29.2,y-18.4,y+18.4),float((T[4*c.n1+q]-T[m.idp[0]][k].mean())/(rf.R_INT+m.Rp))))
    if m.zone and m.N==c.N+m.idp[0].size+1:
        a,b_=m.zone[:2]; k=(abs(m.PX-(a+b_)/2)<20)&(m.PY>m.PY.max()-10); zones.append((((a+b_)/2-20,(a+b_)/2+20,43+larg/2-11,43+larg/2),float((T[m.N-1]-T[m.idp[0]][k].mean())/Req)))
    with open(d+"/m/mesh.nodes","w") as f:
        for k in range(nz+1):
            for j in range(ny+1):
                for i in range(nx+1): f.write(f"{id_(i,j,k)} -1 {(rf.X0+h[0]*i)*1e-3:.6g} {(43-larg/2+h[1]*j)*1e-3:.6g} {k*h[2]*1e-3:.6g}\n")
    e=lambda i,j,k:1+i+nx*(j+ny*k); B=[]; aire=np.zeros(len(zones))
    with open(d+"/m/mesh.elements","w") as f:
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    n=[id_(i,j,k),id_(i+1,j,k),id_(i+1,j+1,k),id_(i,j+1,k)]; n+=[q+(nx+1)*(ny+1) for q in n]; f.write(f"{e(i,j,k)} 1 808 "+" ".join(map(str,n))+"\n")
                    if k==0:
                        for q,((a,b,cc,dd),_) in enumerate(zones):
                            if a<x0(i)<b and cc<y0(j)<dd: B.append((q+2,e(i,j,k),n[:4])); aire[q]+=h[0]*h[1]*1e-6; break
                    if i==0 and (cote=="gauche" or bouts==2): B.append((1,e(i,j,k),[n[0],n[3],n[7],n[4]]))
                    if i==nx-1 and (cote=="droite" or bouts==2): B.append((1,e(i,j,k),[n[1],n[2],n[6],n[5]]))
    with open(d+"/m/mesh.boundary","w") as f:
        for q,(t,p,n) in enumerate(B): f.write(f"{q+1} {t} {p} 0 404 "+" ".join(map(str,n))+"\n")
    open(d+"/m/mesh.header","w").write(f"{(nx+1)*(ny+1)*(nz+1)} {nx*ny*nz} {len(B)}\n2\n808 {nx*ny*nz}\n404 {len(B)}\n")
    bc="".join(f"Boundary Condition {q+2}\n Target Boundaries(1) = {q+2}\n Heat Flux = Real {p/aire[q]:.8g}\nEnd\n" for q,(_,p) in enumerate(zones))
    open(d+"/p.sif","w").write(f"""Header
 Mesh DB "." "m"
End
Simulation
 Coordinate System = Cartesian 3D
 Simulation Type = Steady State
 Steady State Max Iterations = 1
End
Body 1
 Equation = 1
 Material = 1
End
Equation 1
 Active Solvers(2) = 1 2
End
Solver 1
 Equation = Heat Equation
 Procedure = "HeatSolve" "HeatSolver"
 Variable = Temperature
 Linear System Solver = Iterative
 Linear System Iterative Method = CG
 Linear System Preconditioning = ILU1
 Linear System Max Iterations = 5000
 Linear System Convergence Tolerance = 1e-10
 Nonlinear System Max Iterations = 1
End
Solver 2
 Equation = SaveScalars
 Procedure = "SaveData" "SaveScalars"
 Filename = "r.dat"
 Variable 1 = Temperature
 Operator 1 = max
 Operator 2 = min
 Operator 3 = mean
End
Material 1
 Heat Conductivity = {rf.KAL}
 Density = 2700
 Heat Capacity = 896
End
Boundary Condition 1
 Target Boundaries(1) = 1
 Heat Transfer Coefficient = Real {1/(Rb*larg*ep*1e-6):.8g}
 External Temperature = 0
End
{bc}""")
    r=subprocess.run(["ElmerSolver","p.sif"],cwd=d,capture_output=True,text=True)
    if not os.path.exists(d+"/r.dat"): print(r.stdout[-1500:],r.stderr[-500:])
    v=[float(q) for q in open(d+"/r.dat").read().split()[:3]]
    return dict(W=sum(p for _,p in zones),Elmer_max=v[0],Elmer_min=v[1],Elmer_moy=v[2],modele_max=float(m.Tp[0].max()),modele_min=float(m.Tp[0].min()),modele_moy=float(m.Tp[0].mean()))
