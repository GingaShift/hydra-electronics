"""Etape 17 : tolerances du modele thermique au point de la regle (eau 30 C, presque tout dans les moteurs), a 20,5 A, 18 A et en usage normal.
Usage : python3 tolerances.py HYDRA_POWER_V6_1.kicad_pcb   (pannes.py, caisson.py, refroidissement.py, carte_thermique.py, bouchon_elmer.py a cote ; ElmerSolver installe)
Chaque parametre est mis a sa valeur defavorable puis favorable, les autres restant nominaux. Puis tous defavorables ensemble. Ecrit ../donnees/tolerances.csv."""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pannes as pa
cs, ct, rf = pa.cs, pa.ct, pa.rf; be = cs.be; H0, CH0, KAL0, RI0 = be.h_eau, ct.Carte.charge, rf.KAL, rf.R_INT; EAU = 30.; POINTS = {"20,5 A": 11.1, "18 A": 9.77, "usage normal": 5.}; P12, P5, W = 40, 10, 17.3
NOM = dict(esc=.04, conv=1., pad=3., rint=RI0, rb=.1, eau=1., air=8., alu=KAL0, fus=1., cu=1.)
PLAGE = [("Pertes des ESC", "esc", .06, .03, "4 % (3 a 6)"), ("Pertes des convertisseurs", "conv", 1.15, .85, "datasheet, +/- 15 %"), ("Pad des convertisseurs", "pad", 2., 4., "3 W/mK (2 a 4)"), ("Interieur des convertisseurs", "rint", 1.2, .6, "0,85 K/W (0,6 a 1,2)"),
 ("Contact plaque-bouchon", "rb", .2, .05, "0,1 K/W (0,05 a 0,2)"), ("Echange avec l'eau", "eau", .6, 1.6, "calcul, x 0,6 a 1,6"), ("Echange avec l'air", "air", 5., 12., "8 W/m2K (5 a 12)"), ("Aluminium de la plaque", "alu", 150., 175., "167 W/mK (150 a 175)"),
 ("Fusibles et connecteurs", "fus", 1.25, .85, "x 0,85 a 1,25"), ("Epaisseur du cuivre", "cu", .85, 1.05, "x 0,85 a 1,05")]
def calc(q):
    pt, nom, k = q; IM = POINTS[pt]; k = {**NOM, **k}; be.h_eau = lambda *a, **b: k["eau"]*H0(*a, **b); rf.KAL = k["alu"]; rf.R_INT = k["rint"]
    def charge(s, reg):
        b = CH0(s, reg)
        for m in range(1, 7):
            for r, R in ((f"F1{m}", 3.1e-3*1.3), (f"J1{m}", 1e-3)):
                for pn in ("1", "2"): e = s.id[0][ct.masque(r, pn, s.X, s.Y)]; b[e] += (k["fus"]-1)*reg[0][m-1]**2*R/2/len(e)
        return b
    ct.Carte.charge = charge
    rf._c.clear(); rf._c[1., k["air"]] = ct.Carte(h=1., hh=k["air"], hb=k["air"], Rbp=None, tcu=[k["cu"]*t for t in ct.tcu])
    im = [IM]*6; P = 12*sum(im)+sum(ct.om(2*IM) for _ in range(3))+P12/.88+P5/.89; I = (48-(48*48-4*.21*P)**.5)/(2*.21)
    r = pa.cas(nom, reg=(tuple(im), P12, P5, I, tuple(k["conv"]*ct.om(2*IM) for _ in range(3))), w=W+pa.ESC(im, k["esc"]), eau=EAU, pad_mod=(1., k["pad"]), Rb=k["rb"], hi=k["air"])
    T, c = cs.caisson.T, cs.caisson.m.c; v = lambda ref: max(float(T[c.id[0][ct.masque(*x, c.X, c.Y)]].mean()) for x in ct.pads if x[0] == ref)+EAU
    return dict(point=pt, cas=nom, courant_A=round(I, 2), semelle=r["pire_semelle"], fusible=max(r["fusible_moteur"], r["fusible_F1"]), condensateur_12V=round(v("C301"), 1), INA228=round(max(v(f"U{i}") for i in range(10, 17)), 1), air=r["air"], chaleur_W=r["chaleur_W"])
if __name__ == "__main__":
    cs.R_bouchon(500.); from multiprocessing import get_context
    DEF = {k: a for _, k, a, b, _ in PLAGE}; F = [("Nominal", {})]+[(f"{n} : {s}", {k: v}) for n, k, a, b, _ in PLAGE for s, v in (("defavorable", a), ("favorable", b))]+[("Tout defavorable", {k: a for _, k, a, b, _ in PLAGE}), ("Tout favorable", {k: b for _, k, a, b, _ in PLAGE}), ("Petit ventilateur interne (20 W/m2K)", dict(air=20.)), ("Ventilateur, le reste defavorable", {**DEF, "air": 14.})]
    Q = [(pt, n, k) for pt in POINTS for n, k in F if pt == "20,5 A" or not ("favorable" in n and "defavorable" not in n)]
    with get_context("fork").Pool(3) as p: L = p.map(calc, Q, chunksize=1)
    o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "donnees", "tolerances.csv")
    with open(o, "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, L[0]); w.writeheader(); w.writerows(L)
    for pt in POINTS:
        M = [l for l in L if l["point"] == pt]; N = M[0]; D = next(l for l in M if l["cas"] == "Tout defavorable"); V = [l for l in M if "entilateur" in l["cas"]]; print(pt, N["courant_A"], "A")
        for g in ("semelle", "fusible", "condensateur_12V", "INA228"): print("  ", g, "nominal", N[g], "| tolerances probables +", round(sum(max(l[g]-N[g], 0)**2 for l in M if l["cas"].endswith(": defavorable"))**.5, 1), "| tout defavorable", D[g], "| ventilateur", [l[g] for l in V])
