"""Etape 14 : temperature de la puce de Q1 (CSD19536KTT) pendant les chocs.
Usage : python3 choc_thermique.py    (numpy et pandas suffisent)
Lit ../donnees/puissance_*.csv (temps_ms, puissance_W), ecrit ../donnees/temperatures_par_evenement.csv.
Reseau : impedance jonction-boitier de la datasheet TI, mise sous forme physique (Cauer) a 4 etages,
suivi du boitier (capacite CB) puis de la carte (resistance RB)."""
import numpy as np, pandas as pd, pathlib
R = [0.0162606, 0.0300148, 0.0768652, 0.276839]   # K/W
C = [0.00160402, 0.00825653, 0.037043, 0.198514]   # J/K
CB, RB = 0.3, 10.0      # boitier et cuivre proche : HYPOTHESES (J/K, K/W)
T0 = 60.0               # temperature de depart du boitier, HYPOTHESE
ici = pathlib.Path(__file__).resolve().parent.parent / "donnees"

def temperatures(t, P, t0=T0, cb=CB, rb=RB):
    n = len(R) + 1; cap = np.array(C + [cb]); G = np.zeros((n, n))
    for i, r in enumerate(R):
        g = 1 / r; G[i, i] += g; G[i+1, i+1] += g; G[i, i+1] -= g; G[i+1, i] -= g
    G[-1, -1] += 1 / rb
    w, V = np.linalg.eig(-G / cap[:, None]); w, V = w.real, V.real
    b = np.linalg.inv(V)[:, 0] / cap[0]; y = np.zeros(n); T = np.zeros((len(t), n))
    for k in range(1, len(t)):
        e = np.exp(w * (t[k] - t[k-1])); y = e * y + b * (P[k] + P[k-1]) / 2 * (e - 1) / w; T[k] = V @ y
    return t0 + T[:, 0], t0 + T[:, -1]

if __name__ == "__main__":
    L = []
    for f in sorted(ici.glob("puissance_*.csv")):
        d = pd.read_csv(f); t, P = d.temps_ms.values / 1e3, d.puissance_W.values
        t = np.r_[t, t[-1] + np.linspace(1e-3, .5, 400)]; P = np.r_[P, np.zeros(400)]
        a, _ = temperatures(t, P); _, b = temperatures(t, P); dT = a.max() - T0
        L.append(dict(evenement=f.stem[10:], energie_J=np.trapezoid(P, t) if hasattr(np, "trapezoid") else np.trapz(P, t), puissance_max_W=P.max(), echauffement_puce_C=dT, puce_boitier_60C=60 + dT, puce_boitier_100C=100 + dT, boitier_max_C=b.max()))
    R_ = pd.DataFrame(L).round(2).sort_values("echauffement_puce_C"); R_.to_csv(ici / "temperatures_par_evenement.csv", index=False); print(R_.to_string())
