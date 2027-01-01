"""Etape 15 : combien de temps avant la limite, pour les pannes les plus graves ? Usage : python3 delais.py HYDRA_POWER_V6_1.kicad_pcb [numero du cas]
Ecrit ../donnees/delai_*.csv. Eau a 30 C."""
import os, sys, csv, numpy as np
import pannes as pa, temps as tp
ct = pa.ct; ct.REG["bloque_22"] = pa.reg22([7.76]*5+[20.]); ct.REG["bloque_normal"] = ((5.,)*5+(20.,), 40, 10, 13.9, tuple(ct.om(x) for x in (10, 10, 25)))
# nom, pas (s), duree (min), regime de depart (None = tout a 30 C), regime en panne, chaleur sur la plaque, montage
Q = [("moteur_bloque_depuis_22A", 2., 10, ("Maximum (22 A)", 70.7), "bloque_22", 71.2, {}), ("moteur_bloque_depuis_normal", 2., 10, ("Usage normal", 31.7), "bloque_normal", 38.9, {}),
     ("bouchon_pas_serre_22A", 20., 60, None, "Maximum (22 A)", 70.7, dict(bouts=1)), ("jeu_0,3mm_U300_22A", 20., 60, None, "Maximum (22 A)", 70.7, dict(pad_mod=pa.pads(2, .3)))]
def un(k):
    nom, dt, duree, dep, reg, w, kw = Q[k]; s = tp.Temps(dt=dt, **kw); s.depart(30.); T, c = None, s.c
    if dep:
        pa.cs.caisson(ct.REG[dep[0]], dep[1]); X = pa.cs.caisson.T+30; s.T = X[:s.n].copy(); g, d, a = X[s.n:s.n+3]; s.x = np.array([g, d, a, 30+.8*(g-30), 30+.8*(d-30), 30+.6*(a-30), 30+.08*(a-30)])
        for _ in range(60): s.pas(*dep, "eau", 30.)
        s.t = 0.; s.h = []
    s.sort = s.bilan = 0.; s.h.append(s.mesure()); s.h[0]["bilan_W"] = 0.; m16 = [ct.masque("F16", q, c.X, c.Y) for q in "12"]; f = [max(s.T[c.id[0][m]].mean() for m in m16)]
    while s.t < duree*60: s.pas(reg, w, "eau", 30.); f.append(max(s.T[c.id[0][m]].mean() for m in m16))
    L = [dict(t_min=round(h["t_min"], 3), semelle=round(h["semelle"], 2), carte_max=round(h["carte_max"], 2), fusible_F16=round(x, 2), air=round(h["air"], 2)) for h, x in zip(s.h, f)]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "donnees", f"delai_{nom}.csv"), "w", newline="", encoding="utf-8-sig") as o: q = csv.DictWriter(o, L[0]); q.writeheader(); q.writerows(L)
    seuil = lambda c, v: next((h["t_min"] for h in L if h[c] >= v), None)
    print(nom, L[0], L[-1], "fusible 125 :", seuil("fusible_F16", 125), "carte 130 :", seuil("carte_max", 130), "semelle 100 :", seuil("semelle", 100), "bilan max", max(abs(h["bilan_W"]) for h in s.h), flush=True)
for k in ([int(sys.argv[2])] if len(sys.argv) > 2 else range(len(Q))): un(k)
