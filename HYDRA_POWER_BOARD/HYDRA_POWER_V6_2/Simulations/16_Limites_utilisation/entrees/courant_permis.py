"""Etape 16 : plus grand courant total permis selon la temperature de l'eau, et regle simple pour le logiciel.
Usage : python3 courant_permis.py   (apres limites.py ; pandas, numpy, scipy)
Lit ../donnees/echauffement_selon_courant.csv, ecrit ../donnees/courant_permis_selon_eau.csv"""
import pathlib, numpy as np, pandas as pd
from scipy.interpolate import PchipInterpolator as PC
D = pathlib.Path(__file__).resolve().parent.parent/"donnees"; A = pd.read_csv(D/"echauffement_selon_courant.csv", encoding="utf-8-sig")
A["ina"] = A[[f"U{i}" for i in range(10, 17)]].max(axis=1); A["fus"] = A[["fusible_moteur", "fusible_F1"]].max(axis=1)
CR = dict(convertisseur=("semelle", 95), fusible=("fus", 120), INA228=("ina", 100), condensateur_12V=("C301", 105)); L = []   # colonne, temperature a ne pas depasser (C)
for a, g in A.groupby("auxiliaires"):
    I = np.linspace(g.total_A.min(), g.total_A.max(), 2001); m = PC(g.total_A, g.par_moteur_A)(I); F = {k: PC(g.total_A, g[c])(I) for k, (c, _) in CR.items()}
    for e in range(5, 46):
        lim = {k: I[np.where(F[k]+e <= CR[k][1])[0][-1]] for k in CR}; k = min(lim, key=lim.get); i = min(np.searchsorted(I, min(lim[k], 22)), 2000)
        L.append(dict(auxiliaires=a, eau_C=e, courant_thermique_A=round(lim[k], 1), limite_par="13 A par moteur (pas thermique)" if round(lim[k], 1) >= round(I[-1], 1) else k,
                      courant_propose_A=round(min(lim[k], 22), 1), par_moteur_A=round(float(m[i]), 1), regle_logiciel_A=min(22., 22-.25*(e-24))))
R = pd.DataFrame(L); assert (R.regle_logiciel_A <= R.courant_thermique_A+1e-9).all(); R.to_csv(D/"courant_permis_selon_eau.csv", index=False, encoding="utf-8-sig"); print(R[R.eau_C.isin([20, 24, 30, 35, 40])].to_string(index=False))
