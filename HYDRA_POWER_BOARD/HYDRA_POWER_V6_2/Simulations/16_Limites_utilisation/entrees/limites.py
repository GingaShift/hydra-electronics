"""Etape 16 : echauffement au-dessus de l'eau selon le courant total, et lecture des sept INA228 comparee aux points critiques.
Usage : python3 limites.py HYDRA_POWER_V6_1.kicad_pcb   (pannes.py, caisson.py, refroidissement.py, carte_thermique.py, bouchon_elmer.py dans le meme dossier ; ElmerSolver installe)
Ecrit ../donnees/echauffement_selon_courant.csv et ../donnees/lecture_ina228.csv (environ 40 s)."""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pannes as pa
cs, ct, rf = pa.cs, pa.ct, pa.rf; REFS = ("U10", "U11", "U12", "U13", "U14", "U15", "U16", "D53", "U3", "C301")
def points():
    T, c = cs.caisson.T, cs.caisson.m.c; r = {}
    for ref in REFS: r[ref] = round(max(float(T[c.id[0][ct.masque(*k, c.X, c.Y)]].mean()) for k in ct.pads if k[0] == ref), 2)
    return r
def total(im, P12, P5):      # courant a l'entree, cable de 0,21 ohm
    P = 12*sum(im)+sum(ct.om(im[2*q]+im[2*q+1]) for q in range(3))+P12/.88+P5/.89; return (48-(48*48-4*.21*P)**.5)/(2*.21)
AUX = {"auxiliaires normaux": (40, 10, 17.3), "auxiliaires au maximum": (150, 20, 42.5)}      # 12 V W, 5 V W, chaleur hors ESC (etape 08)
def courbe(q):
    a, i = q; P12, P5, w = AUX[a]; im = [i]*6; I = total(im, P12, P5); r = pa.cas("", reg=(tuple(im), P12, P5, I, tuple(ct.om(2*i) for _ in range(3))), w=w+pa.ESC(im), eau=0.)
    return dict(auxiliaires=a, par_moteur_A=i, total_A=round(I, 2), semelle=r["pire_semelle"], fusible_moteur=r["fusible_moteur"], fusible_F1=r["fusible_F1"], Q1=r["Q1"], air=r["air"], chaleur_W=r["chaleur_W"], **points())
def panne(q):
    r = pa.cas(q[0], **q[1]); e = q[1].get("eau", 30.); return dict(panne=q[0], semelle=r["pire_semelle"], fusible_moteur=r["fusible_moteur"], fusible_F1=r["fusible_F1"], **{k: round(v+e, 1) for k, v in points().items() if k[:2] == "U1"})
if __name__ == "__main__":
    cs.R_bouchon(500.); cs.R_bouchon(500., .5); rf.carte(1., 8.); from multiprocessing import get_context
    with get_context("fork").Pool(3) as p: A = p.map(courbe, [(a, i) for a in AUX for i in (0., 2.5, 5., 7.5, 9.8, 11.5, 13.)], chunksize=1); B = p.map(panne, pa.CAS, chunksize=1)
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "donnees"); os.makedirs(d, exist_ok=True)
    for f, L in (("echauffement_selon_courant.csv", A), ("lecture_ina228.csv", B)):
        with open(os.path.join(d, f), "w", newline="", encoding="utf-8-sig") as o: w = csv.DictWriter(o, L[0]); w.writeheader(); w.writerows(L)
        print(*L[0]); [print(" | ".join(str(x) for x in l.values())) for l in L]
