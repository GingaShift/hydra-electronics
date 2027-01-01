"""Etape 17 : toutes les corrections de la liste dans le meme circuit, comparees a la V6.1.
Usage : python3 ensemble.py     (libngspice0, numpy, pandas ; lit les circuits des etapes 04, 05 et 14, ecrit circuits/ et ../donnees/ensemble.csv)
Corrections 1 (Zener), 3 (amortisseur), 4 (diode en serie avec R2), 5 (Schottky de sortie, modele generique), 7 (C6 = 22 nF). La 2 (100 k) bloque la relance : la bascule du modele le fait deja."""
import re, sys, os, pathlib, subprocess, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
ICI = pathlib.Path(__file__).resolve().parent; SIM = pathlib.Path(os.environ.get("SIM", ICI.parent.parent)); sys.path.insert(0, str(SIM/"14_Chocs_thermiques/entrees"))
from choc_thermique import temperatures
SOA = pd.read_csv(SIM/"02_Demarrage/donnees/limites_SOA_boitier_60C.csv"); E4, E5 = SIM/"04_Surintensite_court_circuit/entrees", SIM/"05_Inversion_surtensions/entrees"
def lis(p): return pathlib.Path(p).read_text(encoding="utf-8")
def r(t, a, b): n, k = re.subn(a, b, t, flags=re.M); assert k >= 1, a; return n
SANS_DEFAUT = lambda t: r(t, r"^bsh .*$", "bsh prot 0 i = 0")
def grille(t, ua, vg): t = r(t, r"\? [\d.e-]+\*\(1/\(1\+exp\(\(v\(g,com\)-[\d.]+\)", f"? {ua}*(1/(1+exp((v(g,com)-{vg})"); return re.sub(r"\? \([\d.]+-v\(g,com\)\)/50", f"? ({vg}-v(g,com))/50", t)
def tran(t, pas, fin): return r(t, r"^tran .*$", f"tran {pas} {fin} 0 {pas} uic")
dem = lis(E4/"demarrage_defaut_0.3_ohm.cir"); cc = lis(E4/"court_circuit_cable_V61.cir"); acc = lis(E4/"acceleration_1070W_V61.cir"); sur = r(lis(E5/"surtension_65V.cir"), r"^(\.model ZG|dzg).*\n", "")
v56 = lambda t: r(r(r(t, r"dc 48$", "dc 56"), r"ic=48$", "ic=56"), r"0\.000454", "0.000545")
CAS = {      # nom : (circuit V6.1, tolerance de C6)
 "demarrage_normal": (tran(SANS_DEFAUT(dem), 1e-5, .08), 1.), "demarrage_rapide_56V": (tran(grille(v56(SANS_DEFAUT(dem)), 7.5e-5, 11.1), 1e-5, .05), .9),
 "demarrage_defaut_0.3ohm": (tran(dem, 1e-5, .06), 1.), "demarrage_defaut_0.3ohm_pire": (tran(grille(r(dem, r"\?20:42", "?24:42"), 3.9e-5, 11.1), 1e-5, .11), 1.1),
 "court_circuit_cable": (cc, 1.), "court_circuit_cable_grille_max": (grille(cc, 5.5e-5, 14.5), 1.), "acceleration_1070W": (acc, 1.), "acceleration_1070W_grille_max": (grille(acc, 5.5e-5, 14.5), 1.),
 "surtension_65V": (sur, 1.), "surtension_75V": (r(sur, r"0\.002 65\)", "0.002 75)"), 1.), "surtension_75V_brusque": (r(sur, r"pwl\(.*$", "pwl(0 48 1m 48 1.01m 75)"), 1.)}
def corrige(t, k, nom):
    ic = re.search(r"^c1 in 0 100n ic=([\d.]+)", t, re.M).group(1); bv = 12.6 if "grille_max" in nom else 12
    t = r(t, r"^c1 in 0 .*$", lambda m: m.group(0)+f"\n* correction 3 : amortisseur\ncsn in sn 3.3e-06 ic={ic}\nrsn sn 0 10")
    t = r(t, r"^r2 in vsp 1k$", "* correction 4 : BAV21W en serie avec R2\n.model DSER D(is=1e-9 n=1.8 bv=250 cjo=5p rs=1)\ndse in ds0 DSER\nr2 ds0 vsp 1k")
    t = r(t, r"^c2 prot .*$", lambda m: m.group(0)+"\n* correction 5 : Schottky de sortie, modele generique\n.model DSCH D(is=1e-6 n=1.05 rs=0.02 bv=100)\ndsch 0 prot DSCH")
    return r(t, r"^r10 g sl 1000$", f"r10 g sl 1000\n* correction 1 : Zener 12 V entre grille et COMMON\n.model ZG D(is=1e-12 bv={bv} ibv=5m rs=30)\ndzg com g ZG")
def un(q):
    nom, ver = q; t, k = CAS[nom]; C = (22e-9 if ver == "corrigee" else 47e-9)*k; t = r(t, r"^c6 sl 0 [\d.e-]+", f"c6 sl 0 {C:.4g}")
    if ver == "corrigee": t = corrige(t, k, nom)
    d = ICI/"circuits"; d.mkdir(exist_ok=True); f = d/f"{nom}_{ver}.cir"; t = r(t, r"^\* etape.*", f"* etape 17 {nom} {ver}"); t = r(t, r"^wrdata \S+", f"wrdata {nom}_{ver}.txt"); f.write_text(t, encoding="utf-8")
    o = subprocess.run([sys.executable, str(ICI/"ngrun.py"), f.name], cwd=d, capture_output=True, text=True, timeout=300).stdout
    x = d/f"{nom}_{ver}.txt"; a = np.loadtxt(x); x.unlink(); T = a[:, 0]; vin, com, prot, vg, iin, iq, vsp, lat = (a[:, 2*j+1] for j in range(8))
    m = np.r_[True, np.diff(T) > 0]; T, vin, com, prot, vg, iin, iq, vsp, lat = (z[m] for z in (T, vin, com, prot, vg, iin, iq, vsp, lat)); vds = vin-com; P = np.clip(vds*iq, 0, None); fin = T[-1]
    if "demarrage" not in nom: s = T > 5e-4; T, vin, com, prot, vg, iin, iq, vsp, lat, vds, P = (z[s] for z in (T, vin, com, prot, vg, iin, iq, vsp, lat, vds, P))
    if "demarrage" in nom: print(nom, ver, "pointe initiale a", round(T[P.argmax()]*1e3, 4), "ms")
    j = temperatures(T-T[0], P)[0].max()
    if "demarrage" in nom and "defaut" not in nom: s = T > 5e-4; T, vin, com, prot, vg, iin, iq, vsp, lat, vds, P = (z[s] for z in (T, vin, com, prot, vg, iin, iq, vsp, lat, vds, P))      # sans la pointe de couplage du premier instant (V6.1 et corrigee identiques)
    lim = np.interp(np.clip(vds, 1, None), SOA.VDS_V, SOA.limite_continue_60C_A); g = P > 1
    up = T[np.argmax(prot > .95*vin)]*1e3-.1 if "demarrage" in nom and (prot > .95*vin).any() else np.nan
    return dict(cas=nom, version=ver, entree_max_V=vin.max(), COMMON_max_V=com.max(), carte_max_V=prot.max(), carte_min_V=prot.min(), VS_max_V=vsp.max(), grille_source_max_V=vg.max(), courant_Q1_max_A=iq.max(), puissance_Q1_max_W=P.max(), energie_Q1_J=np.sum((P[1:]+P[:-1])/2*np.diff(T)), puce_Q1_max_C=j, limite_continue_pct=100*(iq/lim)[g].max() if g.any() else 0, montee_ms=up, coupee=int(lat.max() > .5), erreur="" if fin > 0 and "aborted" not in o else "ngspice arrete")
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as p: L = list(p.map(un, [(n, v) for n in CAS for v in ("V6.1", "corrigee")]))
    R = pd.DataFrame(L).round(3); R.to_csv(ICI.parent/"donnees/ensemble.csv", index=False, encoding="utf-8-sig"); print(R.to_string())
