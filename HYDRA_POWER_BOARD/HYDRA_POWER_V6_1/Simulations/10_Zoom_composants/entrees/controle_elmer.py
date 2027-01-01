"""Etape 10, controle : le meme morceau de carte et le meme composant, resolus par Elmer (elements finis) au lieu de nos volumes finis.
Cas simple : seul le composant chauffe, bords du morceau a temperature fixe, air du caisson au-dessus et au-dessous.
elmer(...) prend la sortie de zoom.zoom(..., detail=True) et rend les temperatures d'Elmer."""
import numpy as np, os, shutil, subprocess
def elmer(K, Kz, Q, ep, h, zz, Tair, Tzone, Tbord, hair, hz, d="/tmp/zoom_elmer"):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d+"/m"); nz, ny, nx = K.shape; act = K > 0; zf = np.r_[0, np.cumsum(ep)]; vol = np.array(ep)[:, None, None]*1e-3*(h*1e-3)**2
    q = np.round(Q/vol, 3); cle = np.stack([np.round(K, 4), np.round(Kz, 4), q], -1)[act]; mat, corps = np.unique(cle, axis=0, return_inverse=True); corps = corps.ravel()
    k, j, i = np.nonzero(act); n = lambda a, b, c: c*(ny+1)*(nx+1)+b*(nx+1)+a
    E = np.stack([n(i, j, k), n(i+1, j, k), n(i+1, j+1, k), n(i, j+1, k), n(i, j, k+1), n(i+1, j, k+1), n(i+1, j+1, k+1), n(i, j+1, k+1)], 1); u, inv = np.unique(E, return_inverse=True); E = inv.reshape(E.shape)+1
    X = np.c_[u % (nx+1)*h, (u//(nx+1)) % (ny+1)*h, zf[u//((nx+1)*(ny+1))]]*1e-3
    np.savetxt(d+"/m/mesh.nodes", np.c_[np.arange(1, len(u)+1), -np.ones(len(u)), X], fmt="%d %d %.9g %.9g %.9g")
    np.savetxt(d+"/m/mesh.elements", np.c_[np.arange(1, len(E)+1), corps+1, np.full(len(E), 808), E], fmt="%d")
    haut = act.copy(); haut[:-1] &= ~act[1:]; F = [(1, haut[k, j, i], (4, 5, 6, 7)), (2, (k == 0) & ~zz[j, i], (0, 1, 2, 3)), (3, (k == 0) & zz[j, i], (0, 1, 2, 3))]; c12 = k < 12
    F += [(4, c12 & (i == 0), (0, 3, 7, 4)), (4, c12 & (i == nx-1), (1, 2, 6, 5)), (4, c12 & (j == 0), (0, 1, 5, 4)), (4, c12 & (j == ny-1), (3, 2, 6, 7))]
    B = np.concatenate([np.c_[np.full(s.sum(), t), np.nonzero(s)[0]+1, np.zeros(s.sum()), np.full(s.sum(), 404), E[s][:, f]] for t, s, f in F]).astype(int)
    np.savetxt(d+"/m/mesh.boundary", np.c_[np.arange(1, len(B)+1), B], fmt="%d"); open(d+"/m/mesh.header", "w").write(f"{len(u)} {len(E)} {len(B)}\n2\n808 {len(E)}\n404 {len(B)}\n")
    s = """Header
 Mesh DB "." "m"
End
Simulation
 Coordinate System = Cartesian 3D
 Simulation Type = Steady State
 Steady State Max Iterations = 1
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
 Linear System Preconditioning = ILU0
 Linear System Max Iterations = 10000
 Linear System Convergence Tolerance = 1e-9
 Nonlinear System Max Iterations = 1
End
Solver 2
 Equation = SaveData
 Procedure = "SaveData" "SaveScalars"
 Filename = "r.dat"
 Variable 1 = Temperature
 Operator 1 = max
End
"""
    for a, (kx, kz, w) in enumerate(mat, 1):
        s += f"Body {a}\n Equation = 1\n Material = {a}\n Body Force = {a}\nEnd\nMaterial {a}\n Density = 1\n Heat Capacity = 1\n Heat Conductivity(3,3) = {kx} 0 0 0 {kx} 0 0 0 {kz}\nEnd\nBody Force {a}\n Heat Source = Real {w}\nEnd\n"
    for t, hh, Te in ((1, hair, Tair), (2, hair, Tair), (3, hz, Tzone)):
        if (B[:, 0] == t).any(): s += f"Boundary Condition {t}\n Target Boundaries(1) = {t}\n Heat Transfer Coefficient = Real {hh}\n External Temperature = Real {Te}\nEnd\n"
    s += f"Boundary Condition 4\n Target Boundaries(1) = 4\n Temperature = Real {Tbord}\nEnd\n"; open(d+"/p.sif", "w").write(s)
    r = subprocess.run(["ElmerSolver", "p.sif"], cwd=d, capture_output=True, text=True)
    return dict(T_max=float(open(d+"/r.dat").read().split()[0]) if os.path.exists(d+"/r.dat") else r.stdout[-1500:], noeuds=len(u), materiaux=len(mat))
