"""Etape 11 : carte (modele de l'etape 09) couplee a une ou deux plaques d'aluminium fixees aux bouchons.
Usage : python3 refroidissement.py HYDRA_POWER_V6_1.kicad_pcb [pas_en_mm]   (carte_thermique.py dans le meme dossier)
Resultat = echauffement au-dessus du bouchon et de l'air du caisson, supposes a la meme temperature."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
import carte_thermique as ct
KAL = 167.                       # aluminium 6061-T6, W/mK
X0, LP = -38., 300.              # debut et longueur de la plaque dans le repere de la carte (mm)
R_INT = .85                      # coeur du convertisseur vers sa semelle, K/W (hypothese : 1 K/W pad compris a l'etape 09)
S_MOD = 58.4e-3*36.8e-3
CENTRES = ((65, 23), (157, 22), (157, 64))      # U100, U200, U300
_c = {}
def carte(h, hair=8.):
    if (h, hair) not in _c: _c[h, hair] = ct.Carte(h=h, hh=hair, hb=hair, Rbp=None)
    return _c[h, hair]
class Montage:
    """ep : epaisseur de la plaque du dessus (mm, 0 = aucune) ; bouts : 1 ou 2 bouchons relies ; Rb : contact plaque-bouchon, K/W par bout (Rb2 : cote droit s'il est different)
    pad_mod=(mm, W/mK) ; zone=(x0,x1,y0,y1) du pad sous la carte, pad=(mm, W/mK) ; bas : 'non', 'equerre' (vers la plaque du dessus) ou epaisseur mm d'une plaque du bas
    Req : resistance de l'equerre ; autres : watts des ESC, TRACO, etc. repartis sur la plaque ; larg : largeur (mm)"""
    def __init__(s, h=1., ep=6., bouts=1, Rb=.1, larg=80., pad_mod=(1., 3.), zone=None, pad=(2., 3.), bas='non', Req=1.8, cote='gauche', hp=2., Rb2=None, hair=8., resoudre=True):
        c = s.c = carte(h, hair); s.hp = hp; n0 = c.N; nx, ny = int(LP/hp), int(larg/hp); s.nx, s.ny = nx, ny
        px = X0+hp*(np.arange(nx)+.5); py = 43-larg/2+hp*(np.arange(ny)+.5); s.PX, s.PY = np.meshgrid(px, py)
        eps = [ep]+([float(bas)] if not isinstance(bas, str) else []); s.eps = eps; np_ = nx*ny
        I, J, G = [], [], []; N = n0+len(eps)*np_; dg = np.zeros(N)
        def add(a, b, g): I.append(np.ravel(a)); J.append(np.ravel(b)); G.append(np.broadcast_to(g, np.shape(np.ravel(a))).astype(float))
        s.idp = [n0+k*np_+np.arange(np_).reshape(ny, nx) for k in range(len(eps))]
        s.bout = []
        for e, q in zip(eps, s.idp):
            add(q[:, :-1], q[:, 1:], KAL*e*1e-3); add(q[:-1], q[1:], KAL*e*1e-3)
            for col in ((0, -1) if bouts == 2 else ((0,) if cote == 'gauche' else (-1,))):
                rb = Rb2 if col == -1 and Rb2 is not None else Rb
                g = 1/(rb*ny+hp*1e-3/2/(KAL*e*1e-3*hp*1e-3)); dg[q[:, col]] += g
        s.Rp = [q[0]*1e-3/(q[1]*S_MOD)+(q[2]*1e-3/(.027*S_MOD) if len(q) > 2 else 0) for q in (pad_mod if isinstance(pad_mod, list) else [pad_mod]*3)]      # etape 15 : un pad par convertisseur, 3e valeur = jeu d'air en mm
        for m, (x, y) in enumerate(CENTRES):
            k = (abs(s.PX-x) < 29.2) & (abs(s.PY-y) < 18.4); q = s.idp[0][k]; add(np.full(len(q), 4*c.n1+m), q, 1/(R_INT+s.Rp[m])/len(q))
        s.zone = zone
        if zone:
            a, b_, cc, d = zone; X, Y = c.X-35, c.Y-55; m = (X > a) & (X < b_) & (Y > cc) & (Y < d); s.mz = m; f = c.id[3][m]; gp = pad[1]*(h*1e-3)**2/(pad[0]*1e-3)
            if bas == 'equerre':            # bloc sous le pad suppose isotherme, puis equerre vers le bord de la plaque
                N += 1; dg = np.r_[dg, 0]; add(f, np.full(len(f), N-1), gp); k = (abs(s.PX-(a+b_)/2) < 20) & (s.PY > s.PY.max()-10); q = s.idp[0][k]; add(np.full(len(q), N-1), q, 1/Req/len(q))
            else:
                ii = ((X[m]-X0)/hp).astype(int); jj = ((Y[m]-(43-larg/2))/hp).astype(int); add(f, s.idp[1][jj, ii], gp)
        I, J, G = map(np.concatenate, (I, J, G)); s.N = N; s.dgp = dg
        M = sp.block_diag([c.M, sp.csc_matrix((N-n0, N-n0))]).tocsc()+sp.coo_matrix((np.r_[G, G, -G, -G], (np.r_[I, J, I, J], np.r_[I, J, J, I])), (N, N)).tocsc()+sp.diags(dg).tocsc()
        s.M = M
        if not resoudre: return
        s.lu = splu(M, permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0, options=dict(SymmetricMode=True))
    def go(s, reg, autres=0., Tair=0.):
        c = s.c; b = np.r_[c.charge(reg), np.zeros(s.N-c.N)]; b[s.idp[0]] += autres/s.idp[0].size; b[:c.N] += c.dg*Tair   # Tair : air plus chaud que le bouchon
        T = s.lu.solve(b); s.T = T; v = lambda r, p: T[c.id[0][ct.masque(r, p, c.X, c.Y)]].mean(); TT = T[:4*c.n1].reshape(4, *c.X.shape); i = TT.max(0).argmax()
        pb = (s.dgp*T).sum(); pa = (c.dg*(T[:c.N]-Tair)).sum(); s.Tp = [T[q] for q in s.idp]
        sem = [float(T[s.idp[0]][(abs(s.PX-x) < 29.2) & (abs(s.PY-y) < 18.4)].mean()+s.Rp[m]*(T[4*c.n1+m]-T[s.idp[0]][(abs(s.PX-x) < 29.2) & (abs(s.PY-y) < 18.4)].mean())/(R_INT+s.Rp[m])) for m, (x, y) in enumerate(CENTRES)]
        r = dict(Q1=v('Q1', '2'), Q2=v('Q2', '2'), F1=max(v('F1', '1'), v('F1', '2')), R1=max(v('R1', '1'), v('R1', '4')), carte_max=TT.max(), x_max=c.X.flat[i]-35, y_max=c.Y.flat[i]-55, semelle_max=max(sem), plaque_max=max(t.max() for t in s.Tp), W_bouchon=pb, W_air=pa, W_total=c.charge(reg).sum()+autres)
        return {k: float(x) for k, x in r.items()}

RETENU = dict(ep=8., bouts=2, zone=(20, 63, 41, 63), pad=(2., 3.), bas='equerre')
if __name__ == '__main__':
    h = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
    m = Montage(h=h, **RETENU)
    for n, w in (('Usage normal', 31.7), ('Maximum (22 A)', 70.7)): print(n, {k: round(v, 1) for k, v in m.go(ct.REG[n], autres=w).items()})
