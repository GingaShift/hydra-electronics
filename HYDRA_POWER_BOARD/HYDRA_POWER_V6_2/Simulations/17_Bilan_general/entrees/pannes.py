"""Etape 15 : pannes thermiques, une a la fois, puis deux ensemble. Montage de l'etape 11, regime maximum de 22 A, eau a 30 C sauf indication.
Usage : python3 pannes.py HYDRA_POWER_V6_1.kicad_pcb   (caisson.py, refroidissement.py, carte_thermique.py, bouchon_elmer.py dans le meme dossier ; ElmerSolver installe)
Ecrit ../donnees/pannes.csv. Temperatures en C."""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, caisson as cs
rf, ct = cs.rf, cs.rf.ct; PAD = (1., 3.); PERTE = .04
ESC = lambda im, p=PERTE: p*12*sum(im)
IM = [9.8]*6; REF = ct.REG["Maximum (22 A)"]; AUTRES = 70.7-ESC(IM)       # chaleur sans les ESC
def reg22(im): return (tuple(im), 150, 20, REF[3], tuple(ct.om(im[2*q]+im[2*q+1]) for q in range(3)))
v = lambda T, c, r, p: float(T[c.id[0][ct.masque(r, p, c.X, c.Y)]].mean())
def cas(nom, im=IM, eau=30., esc=PERTE, reg=None, w=None, **kw):
    r = cs.caisson(reg or reg22(im), AUTRES+ESC(im, esc) if w is None else w, **kw); T, c = cs.caisson.T, cs.caisson.m.c; s = cs.caisson.sem+eau
    fus = [max(v(T, c, f"F1{i}", "1"), v(T, c, f"F1{i}", "2"))+eau for i in range(1, 7)]
    f1 = max(v(T, c, "F1", "1"), v(T, c, "F1", "2"))+eau; h2 = T[:4*c.n1].reshape(4, *c.X.shape).max(0)+eau; cas.carte = h2.reshape(h2.shape[0]//2, 2, h2.shape[1]//2, 2).max((1, 3)).round(1)      # carte a 2 mm, couche la plus chaude
    marge = {"convertisseur": 100-max(s), "fusible moteur": 125-max(fus), "fusible F1": 125-f1}; pire = min(marge, key=marge.get)
    return dict(panne=nom, U100=round(s[0], 1), U200=round(s[1], 1), U300=round(s[2], 1), pire_semelle=round(max(s), 1), Q1=round(r["Q1"]+eau, 1), fusible_moteur=round(max(fus), 1), fusible_F1=round(f1, 1), carte_max=round(r["carte_max"]+eau, 1), air=round(r["air"]+eau, 1), chaleur_W=round(r["W_total"], 1), marge_C=round(marge[pire], 1), composant_limite=pire)
def pads(k, jeu): q = [PAD]*3; q[k] = (*PAD, jeu); return q
B = lambda a, b=None: dict(Rb=a, Rb2=b)
CAS = [("Référence, 22 A", {}), ("Usage normal", dict(reg=ct.REG["Usage normal"], w=31.7)),
 *[(f"Jeu d'air de {j} mm sous {u}".replace(".", ","), dict(pad_mod=pads(k, j))) for j in (.05, .1, .3) for k, u in enumerate(("U100", "U200", "U300"))],
 ("Pad oublié sous Q1, Q2 et F1", dict(zone=None)), ("Un bouchon mal serré", dict(Rb=.1, Rb2=1.)), ("Un bouchon pas serré du tout", dict(bouts=1)),
 ("Un moteur bloqué, 20 A", dict(im=[7.76]*5+[20.])), ("Un moteur à 13 A", dict(im=[9.16]*5+[13.])), ("Deux moteurs d'une branche à 13 A", dict(im=[8.2]*4+[13.]*2)), ("Deux moteurs d'une branche à 20 A", dict(im=[4.7]*4+[20.]*2)),
 ("ESC à 8 % de pertes", dict(esc=.08)), ("Bouchons à moitié couverts", dict(parts=(.5, .5))), ("Eau à 35 °C", dict(eau=35.)), ("Eau à 40 °C", dict(eau=40.)),
 ("Usage normal, un bouchon pas serré", dict(reg=ct.REG["Usage normal"], w=31.7, bouts=1)), ("Usage normal, jeu d'air de 0,3 mm sous U300", dict(reg=ct.REG["Usage normal"], w=31.7, pad_mod=pads(2, .3))),
 ("Usage normal, eau à 40 °C", dict(reg=ct.REG["Usage normal"], w=31.7, eau=40.)), ("Usage normal, un moteur bloqué à 20 A", dict(reg=((5.,)*5+(20.,), 40, 10, 13.9, tuple(ct.om(x) for x in (10, 10, 25))), w=31.7+.04*12*15)),
 ("Eau à 35 °C et un bouchon mal serré", dict(eau=35., Rb=.1, Rb2=1.)), ("Eau à 35 °C et jeu d'air de 0,1 mm sous U300", dict(eau=35., pad_mod=pads(2, .1)))]
def un(q): r = cas(q[0], **q[1]); return r, cas.carte
if __name__ == "__main__":
    cs.R_bouchon(500.); cs.R_bouchon(500., .5); rf.carte(1., 8.); from multiprocessing import get_context
    with get_context("fork").Pool(3) as p: R = p.map(un, CAS, chunksize=1)
    L = [r[0] for r in R]; d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "donnees"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "pannes.csv"), "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, L[0]); w.writeheader(); w.writerows(L)
    np.savez_compressed(os.path.join(d, "cartes_2mm.npz"), **{f"c{i}": r[1].astype("f4") for i, r in enumerate(R)})      # meme ordre que pannes.csv
    for l in L: print(" | ".join(str(x) for x in l.values()))
