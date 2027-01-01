"""Etape 10 : zoom en 3D (volumes finis) autour d'un composant. Les bords du morceau de carte prennent les temperatures du modele complet de l'etape 12.
Usage : python3 zoom.py HYDRA_POWER_V6_1.kicad_pcb   (caisson.py, refroidissement.py, carte_thermique.py et bouchon_elmer.py dans le meme dossier ; ElmerSolver installe)
Temperatures = echauffement au-dessus de l'eau."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import cg, LinearOperator, spilu
from scipy.interpolate import RegularGridInterpolator as RGI
import caisson as cs
ct = cs.rf.ct; KCU, KF, KFZ = 385., .8, .3
# couches de la carte, du dessous vers le dessus : (epaisseur mm, couche cuivre ou None)
CARTE = [(.07, 3), (.1, None), (.1, None), (.035, 2), (.24, None), (.245, None), (.245, None), (.24, None), (.035, 1), (.1, None), (.1, None), (.07, 0)]
ZC = np.cumsum([0]+[e for e, _ in CARTE]); _lab = {}
def lab(h):
    if h not in _lab: _lab[h] = ct.raster(h)
    return _lab[h]
def zoom(ref, corps, P, reg, w, demi=14., h=.25, sans_vias=False, T=None, m=None, hair=8., detail=False, bord=None):
    """corps : liste de (epaisseur mm, fonction(u, v) -> k W/mK ou 0) au-dessus de la carte, u et v dans l'axe du composant ; P : watts, source = fonction(u, v) dans la couche marquee"""
    T = cs.caisson.T if T is None else T; m = cs.caisson.m if m is None else m; c = m.c; Tair = T[m.N+2]
    f = [q for q in ct.all_(ct.b, "footprint") if [p[2] for p in ct.all_(q, "property") if p[1] == "Reference"][0] == ref][0]; at = [float(x) for x in ct.get(f, "at")[1:]]; x0, y0 = at[:2]; a = np.radians(at[2] if len(at) > 2 else 0)
    X, Y, L = lab(h); jx = np.where(abs(X[0]-x0) < demi)[0]; jy = np.where(abs(Y[:, 0]-y0) < demi)[0]; X, Y, L = X[np.ix_(jy, jx)], Y[np.ix_(jy, jx)], L[:, jy][:, :, jx]; ny, nx = X.shape
    U = (X-x0)*np.cos(a)-(Y-y0)*np.sin(a); V = (X-x0)*np.sin(a)+(Y-y0)*np.cos(a)
    ep = [e for e, _ in CARTE]+[e for e, *_ in corps]; nz = len(ep); K = np.zeros((nz, ny, nx)); Kz = np.zeros_like(K); Q = np.zeros_like(K)
    for k, (e, l) in enumerate(CARTE):
        K[k] = KF if l is None else np.where(L[l] > 0, KCU, KF); Kz[k] = KFZ if l is None else np.where(L[l] > 0, KCU, KFZ)
    nv = 0; k2 = ct.pads[(ref, "2" if ref[0] == "Q" else "1")]
    if not sans_vias:
        for n, vs in ct.vias.items():
            for x, y in vs:
                i, j = int(round((y-Y[0, 0])/h)), int(round((x-X[0, 0])/h))
                if 0 <= i < ny and 0 <= j < nx:
                    Kz[:len(CARTE), i, j] = np.maximum(Kz[:len(CARTE), i, j], KCU*np.pi*.3*.02/h**2); nv += k2["g"].covers(ct.shapely.Point(x, y))
        for (r, pn), p in ct.pads.items():
            if p["tht"]:
                M = ct.shapely.contains_xy(p["g"], X, Y); Kz[:len(CARTE), M] = np.maximum(Kz[:len(CARTE), M], 60.)
    for k, (e, fk, src) in enumerate(corps):
        g = fk(U, V); K[len(CARTE)+k] = Kz[len(CARTE)+k] = g
        if src is not None: s = src(U, V)*(g > 0); Q[len(CARTE)+k] = P*s/s.sum()
    # autres sources du morceau : pertes de l'etape 08 sans le composant etudie
    b = c.charge(reg)[:4*c.n1].reshape(4, *c.X.shape).copy(); pn = {"Q": ["2"], "R": ["1", "4"], "F": ["1", "2"]}[ref[0]]
    for q in pn: M = ct.masque(ref, q, c.X, c.Y); b[0][M] -= P_GLOBAL(ref, reg)/len(pn)/M.sum()
    ii = np.clip(((Y-55)/c.h).astype(int), 0, c.X.shape[0]-1); jj = np.clip(((X-35)/c.h).astype(int), 0, c.X.shape[1]-1)
    for l, k in ((0, 11), (1, 8), (2, 3), (3, 0)): Q[k] += b[l][ii, jj]*(h/c.h)**2
    actif = K > 0; idx = -np.ones(K.shape, int); idx[actif] = np.arange(actif.sum()); N = actif.sum(); dz = np.array(ep)*1e-3; hm = h*1e-3; I, J, G = [], [], []
    def add(p, q, g): z = (p >= 0) & (q >= 0) & (g > 0); I.append(p[z]); J.append(q[z]); G.append(g[z])
    har = lambda a, b: np.divide(2*a*b, a+b, out=np.zeros_like(a), where=(a+b) > 0); D = dz[:, None, None]
    add(idx[:, :, :-1], idx[:, :, 1:], har(K[:, :, :-1], K[:, :, 1:])*D); add(idx[:, :-1], idx[:, 1:], har(K[:, :-1], K[:, 1:])*D)
    r = np.divide(D/2, Kz, out=np.full_like(K, 1e9), where=Kz > 0); add(idx[:-1], idx[1:], hm**2/(r[:-1]+r[1:]))
    dg = np.zeros(N); rhs = Q[actif].copy()
    libre = actif.copy(); libre[:-1] &= ~actif[1:]; n_ = idx[libre]; dg[n_] += hair*hm**2; rhs[n_] += hair*hm**2*Tair         # faces du dessus
    zone = m.mz if getattr(m, "zone", None) else np.zeros(c.X.shape, bool); zz = zone[ii, jj]; gb = np.where(zz, 3/2e-3, hair)*hm**2; Tb = np.where(zz, T[m.N-1] if zone.any() else 0, Tair)
    dg[idx[0]] += gb; rhs[idx[0].ravel()] += (gb*Tb).ravel()
    zc4 = [ZC[i]+.5*CARTE[i][0] for i in (0, 3, 8, 11)]; G4 = np.stack([T[c.id[l]] for l in (3, 2, 1, 0)]); F = RGI((zc4, c.Y[:, 0], c.X[0]), G4, bounds_error=False, fill_value=None)
    lat = np.zeros((ny, nx), bool); lat[[0, -1]] = True; lat[:, [0, -1]] = True; lat &= (X > 35.6) & (X < 258.4) & (Y > 55.6) & (Y < 140.4)
    for k in range(len(CARTE)):
        z = np.clip(ZC[k]+.5*CARTE[k][0], zc4[0], zc4[-1]); n_ = idx[k][lat]; tl = F(np.c_[np.full(lat.sum(), z), Y[lat], X[lat]]) if bord is None else np.full(lat.sum(), bord); g = 1e3*K[k][lat]*dz[k]; dg[n_] += g; rhs[n_] += g*tl
    I, J, G = map(np.concatenate, (I, J, G)); A = sp.coo_matrix((np.r_[-G, -G, G, G], (np.r_[I, J, I, J], np.r_[J, I, I, J])), (N, N)).tocsr()+sp.diags(dg)
    d = 1/A.diagonal(); s, info = cg(A, rhs, x0=np.full(N, T[c.id].mean()), rtol=1e-8, maxiter=20000, M=sp.diags(d)); assert info == 0
    R = np.full(K.shape, np.nan); R[actif] = s; res = dict(ref=ref, P=P, vias_dans_pastille=int(nv), N=int(N), T_max=float(np.nanmax(R[len(CARTE):])), T_carte_max=float(np.nanmax(R[:len(CARTE)])))
    return (res, R, U, V, ep, K, Kz, Q, dict(X=X, Y=Y, zz=zz, idx=idx)) if detail else (res, R, U, V)
def P_GLOBAL(ref, reg):
    Im, P12, P5, I, om = reg
    return {"Q1": I*I*2.35e-3, "Q2": I*I*2.35e-3, "R1": I*I*1e-3, "F1": I*I*1.7e-3*1.3}.get(ref) or (Im**2*1e-3 if ref[0] == "R" else Im**2*3.1e-3*1.3)
rect = lambda a, b, u0=0., v0=0.: (lambda U, V: (abs(U-u0) < a/2) & (abs(V-v0) < b/2))
def corps_Q(ref):      # TO-263 : semelle de cuivre 1,27 mm sur la pastille 2, puce supposee de 5 x 5 mm, resine 0,9 W/mK
    t = rect(9., 10.4, 1.5); d = rect(5., 5., 1.5); tab = lambda k: (lambda U, V: k*t(U, V))
    return [(.1, tab(57.), None), (.6, tab(385.), None), (.67, tab(385.), None), (.2, lambda U, V: np.where(d(U, V), 110., .9)*t(U, V), d), (1.5, tab(.9), None), (1.5, tab(.9), None)]
def corps_F():         # 1025HC : tube ceramique 10 x 3,15 x 3,15 mm (3 W/mK suppose), embouts de 1,7 mm (laiton, 120), element au centre
    b = rect(10., 3.15); e = lambda U, V: b(U, V) & (abs(U) > 3.3); k = lambda U, V: np.where(e(U, V), 120., 3.)*b(U, V); s = rect(6.6, 1.)
    return [(.1, lambda U, V: 57.*e(U, V), None), (.8, k, None), (.75, k, None), (.8, k, s), (.8, k, None)]
def corps_R():         # WSK2512 : bande NiCr/MnCu 6,35 x 3,18 x 0,6 mm (20 W/mK), bornes de cuivre de 2,2 mm
    b = rect(6.35, 3.18); e = lambda U, V: b(U, V) & (abs(U) > 1.0); s = rect(2., 3.18)
    return [(.1, lambda U, V: 57.*e(U, V), None), (.3, lambda U, V: 385.*e(U, V), None), (.6, lambda U, V: np.where(e(U, V), 200., 20.)*b(U, V), s)]
CORPS = dict(Q=corps_Q, F=lambda r: corps_F(), R=lambda r: corps_R())
