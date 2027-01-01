"""Etape 10 : relance le tableau carte sous chaque composant et le zoom 3D, avec les sensibilites (environ 1 minute).
Usage : python3 composants.py HYDRA_POWER_V6_1.kicad_pcb   (les autres scripts du dossier et ElmerSolver sont necessaires)
Ecrit dans ../donnees. Eau a 30 C."""
import os, csv, numpy as np, zoom as zm, controle_elmer as ce
cs = zm.cs; ct = zm.ct; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "donnees"); os.makedirs(D, exist_ok=True); C = {}
for nom, reg, w in (("normal", "Usage normal", 31.7), ("max", "Maximum (22 A)", 70.7)): cs.caisson(ct.REG[reg], w); C[nom] = (ct.REG[reg], cs.caisson.T.copy())
m = cs.caisson.m; c = m.c
def ecrit(f, lignes):
    with open(os.path.join(D, f), "w", newline="", encoding="utf-8-sig") as s: w = csv.DictWriter(s, lignes[0]); w.writeheader(); w.writerows(lignes)
L = []
for q in ct.all_(ct.b, "footprint"):
    pr = {p[1]: p[2] for p in ct.all_(q, "property")}; ks = [k for k in ct.pads if k[0] == pr["Reference"]]
    if ks: t = lambda T: round(max(T[c.id[0][ct.masque(*k, c.X, c.Y)]].mean() for k in ks)+30, 1); L.append(dict(repere=pr["Reference"], valeur=pr.get("Value", ""), carte_maximum_C=t(C["max"][1]), carte_usage_normal_C=t(C["normal"][1])))
ecrit("carte_sous_chaque_composant.csv", sorted(L, key=lambda r: -r["carte_maximum_C"]))
def fusible(kc):
    b = zm.rect(10., 3.15); e = lambda U, V: b(U, V) & (abs(U) > 3.3); k = lambda U, V: np.where(e(U, V), 120., kc)*b(U, V)
    return [(.1, lambda U, V: 57.*e(U, V), None), (.8, k, None), (.75, k, None), (.8, k, zm.rect(6.6, 1.)), (.8, k, None)]
Z = []
def go(cas, ref, nom="max", P=None, corps=None, **k):
    reg, T = C[nom]; r = zm.zoom(ref, corps or zm.CORPS[ref[0]](ref), zm.P_GLOBAL(ref, reg) if P is None else P, reg, 70.7, T=T, m=m, **k)[0]
    Z.append(dict(cas=cas, repere=ref, W=round(r["P"], 3), coeur_C=round(r["T_max"]+30, 1), carte_C=round(r["T_carte_max"]+30, 1), vias=r["vias_dans_pastille"])); print(Z[-1])
for ref in ["Q1", "Q2", "R1"]+[f"R11{i}" for i in range(1, 7)]+["F1"]+[f"F1{i}" for i in range(1, 7)]: go("max", ref); go("normal", ref, "normal")
for q in ("Q1", "Q2"): go("max sans vias", q, sans_vias=True)
for h in (.5, .2): go(f"max maille {h}", "Q1", h=h); go(f"max maille {h}", "F16", h=h)
for q in ("Q1", "F16"): go("max bord 10 mm", q, demi=10.)
for kc in (1.5, 20.): go(f"max ceramique {kc}", "F16", corps=fusible(kc)); go(f"max ceramique {kc}", "F1", corps=fusible(kc))
for q, P in (("F16", 13**2*3.1e-3*1.3), ("R116", .169)): go("max, ce moteur à 13 A", q, P=P)
for q, P in (("F1", 25**2*1.7e-3*1.3), ("R1", .625)): go("25 A sur l'entrée, reste à 22 A", q, P=P)
ecrit("zoom_et_sensibilites.csv", Z)
# controle par Elmer : le composant chauffe seul, bords a 60 C au-dessus de l'eau
ch, pg = c.charge, zm.P_GLOBAL; c.charge = lambda reg: np.zeros_like(ch(reg)); zm.P_GLOBAL = lambda *a: 0.; E = []; reg, T = C["max"]; air, plaque = T[m.N+2], T[m.N-1]
for ref, P in (("Q1", 1.12), ("F16", .39)):
    r, R, U, V, ep, K, Kz, Q, o = zm.zoom(ref, zm.CORPS[ref[0]](ref), P, reg, 70.7, h=.5, T=T, m=m, bord=60., detail=True); e = ce.elmer(K, Kz, Q, ep, .5, o["zz"], air, plaque, 60., 8., 1.5e3)
    E.append(dict(repere=ref, W=P, echauffement_zoom_C=round(r["T_max"], 2), echauffement_elmer_C=round(e["T_max"], 2), noeuds_elmer=e["noeuds"])); print(E[-1])
ecrit("controle_elmer.csv", E)
