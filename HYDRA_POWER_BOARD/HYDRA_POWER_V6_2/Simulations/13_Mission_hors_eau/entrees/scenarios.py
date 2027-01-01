"""Etape 13 : scenarios. Usage : python3 scenarios.py HYDRA_POWER_V6_1.kicad_pcb   (environ 2 minutes ; ecrit scenarios.csv)"""
import pandas as pd, temps as tp
A0, A1, N, MX = "Désarmé", "Armé, moteurs arrêtés", "Usage normal", "Maximum (22 A)"; W = {A0: 12.2, A1: 12.2, N: 31.7, MX: 70.7}      # chaleur des autres equipements (etape 08)
m = tp.Temps(dt=20.); L = []
for nom, plus, phases in (("mission normale", 0, [(A0, "air", 5), (N, "eau", 15), (A0, "air", 20)]), ("mission maximum", 0, [(A0, "air", 5), (MX, "eau", 15), (A0, "air", 20)]),
    ("hors de l'eau, desarme", 0, [(A0, "air", 240)]), ("hors de l'eau, arme", 0, [(A1, "air", 240)]), ("hors de l'eau, normal", 0, [(N, "air", 150)]), ("hors de l'eau, 22 A", 0, [(MX, "air", 26)]), ("arme au soleil", 23., [(A1, "air", 240)])):
    m.depart(30)
    for reg, milieu, mn in phases:
        for _ in range(mn*3): m.pas(reg, W[reg]+plus, milieu, 30)
    h = pd.DataFrame(m.h); k = h.t_min[h.semelle >= 100]; L.append(dict(cas=nom, semelle_max=h.semelle.max(), air_max=h.air.max(), minutes_avant_100C=k.min() if len(k) else None)); print(L[-1])
pd.DataFrame(L).to_csv("scenarios.csv", index=False)
