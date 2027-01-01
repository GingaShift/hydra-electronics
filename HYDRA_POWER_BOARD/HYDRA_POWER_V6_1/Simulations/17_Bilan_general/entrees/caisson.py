"""Etape 12 : caisson complet dans l'eau. Carte et plaque de l'etape 11, plus deux bouchons, l'air et le tube.
Usage : python3 caisson.py HYDRA_POWER_V6_1.kicad_pcb   (carte_thermique.py, refroidissement.py et bouchon_elmer.py dans le meme dossier ; ElmerSolver installe)
Resultat = echauffement au-dessus de l'eau."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
import refroidissement as rf, bouchon_elmer as be
HH = np.array([5, 50, 100, 200, 400, 800, 1600, 3200.]); _r = {}
def R_bouchon(h, part=1., ep=10.):
    if (part, ep) not in _r: _r[part, ep] = [be.bouchon(q, part=part, ep=ep)["R_appui"] for q in HH]
    return float(np.exp(np.interp(np.log(h), np.log(HH), np.log(_r[part, ep]))))
def tube(k, hi, ho, L=.28, ri=.0508, re=.05715): return 1/(1/(hi*2*np.pi*ri*L)+np.log(re/ri)/(2*np.pi*k*L)+1/(ho*2*np.pi*re*L))
def caisson(reg, sur_plaque=70.7, dans_air=0., ktube=.19, hi=8., h_ext=None, parts=(1., 1.), ep_b=10., tours=12, **kw):
    """h_ext : None = eau immobile (calcul), sinon W/m2K impose ; parts : fraction utile de la face de chaque bouchon"""
    m = rf.Montage(hair=hi, resoudre=False, **{**rf.RETENU, **kw}); c = m.c; n = m.N; q = m.idp[0]; Aint = np.pi*.0508**2*.6
    d1 = np.zeros(n); d2 = np.zeros(n); d3 = np.zeros(n); d1[:] = m.dgp; d2[:] = 0
    droite = np.concatenate([p[:, -1] for p in m.idp]); d2[droite] = m.dgp[droite]; d1[droite] = 0; d3[:c.N] = c.dg
    dessus = np.zeros(m.PX.shape, bool)
    for x, y in rf.CENTRES: dessus |= (abs(m.PX-x) < 29.2) & (abs(m.PY-y) < 18.4)
    gp = hi*(m.hp*1e-3)**2*(2-dessus); d3[q] += gp; extra = np.zeros(n); extra[q] = gp      # plaque vers air
    b = np.r_[c.charge(reg), np.zeros(n-c.N), 0, 0, dans_air]; b[q] += sur_plaque/q.size
    C = np.c_[d1, d2, d3]; lu = splu((m.M+sp.diags(extra)).tocsc(), permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0, options=dict(SymmetricMode=True))
    z0 = lu.solve(b[:n]); Zc = lu.solve(C)      # une seule factorisation, puis 3 inconnues : les deux bouchons et l'air
    h = [500., 500., 300.] if h_ext is None else [h_ext]*3
    for t in range(tours):
        gt = tube(ktube, hi, h[2]); D = np.array([d1.sum()+1/R_bouchon(h[0], parts[0], ep_b)+hi*Aint, d2.sum()+1/R_bouchon(h[1], parts[1], ep_b)+hi*Aint, d3.sum()+gt+2*hi*Aint])
        E = np.array([[D[0], 0, -hi*Aint], [0, D[1], -hi*Aint], [-hi*Aint, -hi*Aint, D[2]]])
        x = np.linalg.solve(E-C.T@Zc, b[n:]+C.T@z0); T = np.r_[z0+Zc@x, x]
        W1, W2, Wt = T[n]/R_bouchon(h[0], parts[0], ep_b), T[n+1]/R_bouchon(h[1], parts[1], ep_b), T[n+2]*gt
        if h_ext is not None: break
        S = [(p*np.pi*.05715**2+2*np.pi*.05715*.02) for p in parts]; h = [be.h_eau(W1/(h[0]*S[0])), be.h_eau(W2/(h[1]*S[1])), be.h_eau(Wt/(h[2]*2*np.pi*.05715*.28), forme="cyl")]
    rf.ct; v = lambda r, p: T[c.id[0][rf.ct.masque(r, p, c.X, c.Y)]].mean(); TT = T[:4*c.n1]; Tp = T[q]
    sem = np.array([Tp[k].mean()+m.Rp[i]*(T[4*c.n1+i]-Tp[k].mean())/(rf.R_INT+m.Rp[i]) for i, (x, y) in enumerate(rf.CENTRES) for k in [(abs(m.PX-x) < 29.2) & (abs(m.PY-y) < 18.4)]]); caisson.sem = sem
    r = dict(bouchon_G=T[n], bouchon_D=T[n+1], air=T[n+2], semelle=sem.max(), Q1=v("Q1", "2"), carte_max=TT.max(), plaque_max=Tp.max(), W_bouchons=W1+W2, W_tube=Wt, W_total=b.sum(), h_bouchon=h[0], h_tube=h[2])
    caisson.T = T; caisson.m = m; return {k: float(x) for k, x in r.items()}
if __name__ == "__main__":
    for nom, reg, w in (("Usage normal", "Usage normal", 31.7), ("Maximum (22 A)", "Maximum (22 A)", 70.7)): print(nom, {k: round(v, 2) for k, v in caisson(rf.ct.REG[reg], w).items()})
