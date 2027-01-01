"""Etape 13 : caisson complet dans le temps, dans l'eau puis hors de l'eau.
Usage : python3 temps.py HYDRA_POWER_V6_1.kicad_pcb   (caisson.py, refroidissement.py, carte_thermique.py et bouchon_elmer.py dans le meme dossier ; ElmerSolver installe)
Temperatures en degres C. Euler implicite. Le grand systeme (carte + plaque) est factorise une fois, puis 7 inconnues a chaque pas :
appuis gauche et droit, air, masses des deux bouchons, faces interne et externe du tube."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
import caisson as cs
rf, be, ct = cs.rf, cs.be, cs.rf.ct
SB = np.pi*.05715**2+2*np.pi*.05715*.02; LT = .28; AI, AE = 2*np.pi*.0508*LT, 2*np.pi*.05715*LT; AINT = np.pi*.0508**2*.6
AL = 2700*896.; CUV, FR4 = 8930*385., 1850*1100.       # chaleur par volume, J/m3K (aluminium 6061, cuivre, FR4 : valeurs usuelles)
C_BOUCHON = np.pi*.05715**2*.010*AL                    # disque de 10 mm, sans la flasque
C_TUBE = np.pi*(.05715**2-.0508**2)*.300*1190*1470.    # acrylique
M_CONV = .078                                          # kg par convertisseur avec sa semelle (fiche OmniOn)
def h_air(dT, forme, eps, Tm):
    """Convection naturelle dans l'air (Churchill et Chu) + rayonnement ; Tm = temperature moyenne en K"""
    k, nu, al, L = .0265, 1.6e-5, 2.25e-5, .1143; Ra = 9.81/Tm*max(abs(dT), .05)*L**3/(nu*al); Pr = .71
    Nu = (.825+.387*Ra**(1/6)/(1+(.492/Pr)**(9/16))**(8/27))**2 if forme == "plaque" else (.60+.387*Ra**(1/6)/(1+(.559/Pr)**(9/16))**(8/27))**2
    return Nu*k/L+4*eps*5.67e-8*Tm**3
class Temps:
    def __init__(s, dt=10., hi=8., ktube=.19, traco=False, c_bouchon=C_BOUCHON, k_h=1., **kw):
        s.dt, s.hi, s.k_h, s.cb = dt, hi, k_h, c_bouchon; m = s.m = rf.Montage(hair=hi, resoudre=False, **{**rf.RETENU, **kw}); c = s.c = m.c; n = s.n = m.N; q = s.q = m.idp[0]
        d1 = np.array(m.dgp, float); d2 = np.zeros(n); d3 = np.zeros(n); dr = q[:, -1]; d2[dr] = m.dgp[dr]; d1[dr] = 0; d3[:c.N] = c.dg
        dess = np.zeros(m.PX.shape, bool); s.dess = [(abs(m.PX-x) < 29.2) & (abs(m.PY-y) < 18.4) for x, y in rf.CENTRES]
        for k in s.dess: dess |= k
        gp = hi*(m.hp*1e-3)**2*(2-dess); d3[q] += gp; ex = np.zeros(n); ex[q] = gp
        a = (c.h*1e-3)**2; Cb = np.zeros(n)
        for k in range(4): Cb[c.id[k]] = a*(ct.tcu[k]*CUV*(c.lab[k] > 0)+ct.tfr[k]*FR4)
        Cb[4*c.n1:4*c.n1+3] = M_CONV*900.; Cb[q] = (m.hp*1e-3)**2*m.eps[0]*1e-3*AL+(.429*900/q.size if traco else 0); Cb[c.N+q.size:] = .06*896   # bloc et equerre, 60 g
        s.Cb = Cb; s.C = np.c_[d1, d2, d3]; s.lu = splu((m.M+sp.diags(ex+Cb/dt)).tocsc(), permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0, options=dict(SymmetricMode=True)); s.Zc = s.lu.solve(s.C)
        s.gt = 2*np.pi*ktube*LT/np.log(.05715/.0508); s.Cx = np.array([0, 0, 3., c_bouchon, c_bouchon, C_TUBE/2, C_TUBE/2]); s.ch = {}; s.mq = ct.masque("Q1", "2", c.X, c.Y)
    def charge(s, reg, w):
        if (reg, w) not in s.ch: b = np.r_[s.c.charge(ct.REG[reg]), np.zeros(s.n-s.c.N)]; b[s.q] += w/s.q.size; s.ch[reg, w] = b
        return s.ch[reg, w]
    def depart(s, T0): s.T = np.full(s.n, float(T0)); s.x = np.full(7, float(T0)); s.t = 0.; s.h = []; return s
    def pas(s, reg, w, milieu, Te):
        T, x, dt, hi = s.T, s.x, s.dt, s.hi
        if milieu == "eau": hG, hD, hT = [s.k_h*be.h_eau(max(x[i]-Te, .02), forme=f) for i, f in ((3, "plaque"), (4, "plaque"), (6, "cyl"))]
        else: hG, hD, hT = [s.k_h*h_air(x[i]-Te, f, e, (x[i]+Te)/2+273.15) for i, f, e in ((3, "plaque", .8), (4, "plaque", .8), (6, "cyl", .9))]
        b = s.charge(reg, w); z = s.lu.solve(b+s.Cb/dt*T); A = np.diag(s.Cx/dt); r = s.Cx/dt*x
        def lien(i, j, g): A[i, i] += g; A[j, j] += g; A[i, j] -= g; A[j, i] -= g
        for i, h in ((0, hG), (1, hD)):
            lien(i, i+3, 1/max(cs.R_bouchon(h)-1/(h*SB), .03)); A[i+3, i+3] += h*SB; r[i+3] += h*SB*Te; lien(i, 2, hi*AINT)
        lien(2, 5, hi*AI); lien(5, 6, s.gt); A[6, 6] += hT*AE; r[6] += hT*AE*Te
        A[:3, :3] += np.diag(s.C.sum(0))-s.C.T@s.Zc; r[:3] += s.C.T@z; xn = np.linalg.solve(A, r); Tn = z+s.Zc@xn[:3]
        s.sort = hG*SB*(xn[3]-Te)+hD*SB*(xn[4]-Te)+hT*AE*(xn[6]-Te); s.stock = ((s.Cb*(Tn-T)).sum()+(s.Cx*(xn-x)).sum())/dt; s.bilan = b.sum()-s.stock-s.sort
        s.T, s.x = Tn, xn; s.t += dt; s.h.append(s.mesure())
    def mesure(s):
        T, c, m = s.T, s.c, s.m; Tp = T[s.q]
        sem = max(Tp[k].mean()+m.Rp[i]*(T[4*c.n1+i]-Tp[k].mean())/(rf.R_INT+m.Rp[i]) for i, k in enumerate(s.dess))
        return dict(t_min=s.t/60, bouchon=s.x[3:5].max(), air=s.x[2], semelle=sem, Q1=T[c.id[0][s.mq]].mean(), carte_max=T[:4*c.n1].max(), plaque=Tp.max(), tube=s.x[6], W_sort=s.sort, bilan_W=s.bilan)
