"""Etape 12 : resistance d'un bouchon (disque d'aluminium de 10 mm) entre l'appui de la plaque et l'eau, en 3D avec Elmer.
Appui de 80 x 20 mm sur la face interne, eau sur la face externe et sur la tranche. Rend la resistance en K/W."""
import numpy as np, os, subprocess, shutil
def h_eau(dT, L=.1143, forme="plaque"):
    """Echange naturel dans l'eau (Churchill et Chu), W/m2K. dT = paroi - eau ; proprietes de l'eau vers 30 C."""
    k, nu, al, be, Pr = .615, .80e-6, 1.48e-7, 3.0e-4, 5.4; Ra = 9.81*be*max(dT, .01)*L**3/(nu*al)
    if forme == "plaque": Nu = (.825+.387*Ra**(1/6)/(1+(.492/Pr)**(9/16))**(8/27))**2
    else: Nu = (.60+.387*Ra**(1/6)/(1+(.559/Pr)**(9/16))**(8/27))**2
    return Nu*k/L
def bouchon(h, ep=10., R=57.15, appui=(80., 20., 20.), tranche=20., part=1., k=167., d=f"/tmp/bouchon_{os.getpid()}", pas=2.):
    """tranche : hauteur de metal mouille sur le cote (bouchon + flasque), mm ; part : fraction de la face externe utile"""
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d+"/m"); n = int(2*R/pas)+2; nz = int(ep/pas); c = (np.arange(n)+.5)*pas-n*pas/2; X, Y = np.meshgrid(c, c, indexing="ij")
    ok = X**2+Y**2 < R*R; num = -np.ones((n+1, n+1, nz+1), int); el = [(i, j, q) for q in range(nz) for i in range(n) for j in range(n) if ok[i, j]]
    noeud = lambda i, j, q: [(i, j, q), (i+1, j, q), (i+1, j+1, q), (i, j+1, q), (i, j, q+1), (i+1, j, q+1), (i+1, j+1, q+1), (i, j+1, q+1)]
    N = []; E = []; B = []; a = [0, 0, 0]
    for e, (i, j, q) in enumerate(el):
        v = []
        for p in noeud(i, j, q):
            if num[p] < 0: N.append(p); num[p] = len(N)
            v.append(num[p])
        E.append(v)
        if q == 0 and abs(X[i, j]) < appui[0]/2 and abs(Y[i, j]-appui[2]) < appui[1]/2: B.append((1, e+1, v[:4])); a[0] += pas*pas
        if q == nz-1: B.append((2, e+1, v[4:])); a[1] += pas*pas
        for (di, dj), f in (((-1, 0), (0, 3, 7, 4)), ((1, 0), (1, 2, 6, 5)), ((0, -1), (0, 1, 5, 4)), ((0, 1), (3, 2, 6, 7))):
            u, w = i+di, j+dj
            if not (0 <= u < n and 0 <= w < n and ok[u, w]): B.append((3, e+1, [v[t] for t in f])); a[2] += pas*pas
    open(d+"/m/mesh.nodes", "w").write("".join(f"{q+1} -1 {(i*pas-n*pas/2)*1e-3:.6g} {(j*pas-n*pas/2)*1e-3:.6g} {r*pas*1e-3:.6g}\n" for q, (i, j, r) in enumerate(N)))
    open(d+"/m/mesh.elements", "w").write("".join(f"{q+1} 1 808 "+" ".join(map(str, v))+"\n" for q, v in enumerate(E)))
    open(d+"/m/mesh.boundary", "w").write("".join(f"{q+1} {t} {e} 0 404 "+" ".join(map(str, v))+"\n" for q, (t, e, v) in enumerate(B)))
    open(d+"/m/mesh.header", "w").write(f"{len(N)} {len(E)} {len(B)}\n2\n808 {len(E)}\n404 {len(B)}\n")
    hf = h*part*np.pi*R*R/a[1]; ht = h*2*np.pi*R*tranche/a[2]      # aires reelles, malgre le contour en escalier
    open(d+"/p.sif", "w").write(f"""Header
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
 Operator 1 = boundary int mean
 Operator 2 = max
End
Material 1
 Heat Conductivity = {k}
 Density = 2700
 Heat Capacity = 896
End
Boundary Condition 1
 Target Boundaries(1) = 1
 Heat Flux = Real {1/(a[0]*1e-6):.8g}
 Save Scalars = Logical True
End
Boundary Condition 2
 Target Boundaries(1) = 2
 Heat Transfer Coefficient = Real {hf:.8g}
 External Temperature = 0
End
Boundary Condition 3
 Target Boundaries(1) = 3
 Heat Transfer Coefficient = Real {ht:.8g}
 External Temperature = 0
End
""")
    r = subprocess.run(["ElmerSolver", "p.sif"], cwd=d, capture_output=True, text=True)
    v = [float(q) for q in open(d+"/r.dat").read().split()] if os.path.exists(d+"/r.dat") else print(r.stdout[-1500:])
    A = (part*np.pi*R*R+2*np.pi*R*tranche)*1e-6
    return dict(h=h, part=part, R_appui=v[0], R_max=v[1], R_sans_etranglement=1/(h*A), brut=v)
