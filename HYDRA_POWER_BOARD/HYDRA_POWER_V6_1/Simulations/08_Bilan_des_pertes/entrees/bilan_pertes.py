"""Etape 08 : bilan des pertes. Lancer depuis ce dossier : python3 bilan_pertes.py"""
import re, pathlib
import numpy as np

F = pathlib.Path(__file__).resolve().parents[3]/"Verifications/simulation_courant.txt"
Lo = np.arange(0, 51, 5.)
Lw = np.array([7.4, 7.7, 8.4, 10.0, 12.2, 14.2, 16.2, 18.5, 21.2, 24.2, 27.5])   # datasheet OmniOn, figure 2, 48 V
omni = lambda I: float(np.interp(I, Lo, Lw))
def traco(P,Pn,eta,P0): x=P/Pn; full=Pn*(1/eta-1); return P0+(full-P0)*(.5*x+.5*x*x)
cu = {}
for l in open(F):
    m = re.search(r"int (\S+)\s+dV=\s*([\d.]+)mV P=\s*([\d.]+)W", l)
    if m: cu[m[1]] = float(m[3])
e48=['48V_RAW', '48V_F', 'COMMON', '48V_POST', '48V_PROT']
aux12=['GRIP_12V', 'ROT_12V', '12V_AUX']
aux5=['5V_SYS', 'PI_5V']
mot=[k for k in cu if k.startswith('M') and k[1].isdigit()]+['12V_A','12V_B','12V_C']

def bilan(Im,P12,P5,marche=True,Rq=2.35e-3,kf=1.3,esc=.04,Vs=48.,Rc=.21):
    r={}; Ib=2*Im
    r['Convertisseurs moteurs U100 à U300 (3)']=3*omni(Ib) if marche else 3*.03*47
    r['TRACO 12 V auxiliaire (hors carte)']=traco(P12,150,.88,.065*48); r['TRACO 5 V (hors carte)']=traco(P5,40,.90,.014*48)
    r['ESC (6, hors carte, hypothèse)']=6*12*Im*esc; r['Main Board, Raspberry Pi, Navigator, caméras']=P5
    r['Shunts des moteurs (6)']=6*Im**2*1e-3; r['Fusibles des moteurs (6)']=6*Im**2*3.1e-3*kf
    r['Connecteurs des moteurs (6, hypothèse)']=6*Im**2*2*.5e-3
    I12=P12/12; I5=P5/5
    r['Fusibles et shunts auxiliaires']=kf*(.0096*(I12*.5)**2+.0227*(I12*.25)**2+.016*(I12*.25)**2+.009*(I5*.9)**2+.153*(I5*.1)**2)
    r['Puce de protection, mesures, LED']=.5
    Ibr=(12*Ib+(omni(Ib) if marche else 1.4))/43.; 
    r['Fusibles des branches 48 V (3)']=3*Ibr**2*3.1e-3*kf
    r['Cuivre du circuit moteurs et masse']=sum(cu[k] for k in mot)*(Im/17)**2+cu['GND']*(Im/17)**2
    r['Cuivre des auxiliaires']=sum(cu[k] for k in aux12)*(I12/12)**2+sum(cu[k] for k in aux5)*(I5/5)**2
    dehors=6*12*Im*(1-esc)+P12
    # courant d'entree par iteration
    I=5.
    for _ in range(50):
        s={'Q1':I*I*Rq,'Q2':I*I*Rq,'Shunt R1':I*I*1e-3,'Fusible F1':I*I*1.7e-3*kf,'Connecteur XT90 (hypothèse)':I*I*2*.3e-3,'Cuivre de l’entrée 48 V':sum(cu[k] for k in e48)*(I/25)**2}
        P=sum(r.values())+sum(s.values())+dehors; V=Vs-Rc*I; I=P/V
    r.update(s); return r,I,V,dehors,P

reg = {'Désarmé (moteurs coupés)': (0, 0, 8, False), 'À vide (moteurs armés, arrêtés)': (0, 0, 8, True), 'Usage normal': (5, 40, 10, True), 'Maximum (22 A)': (9.8, 150, 20, True)}
for n, (Im, a, c, m) in reg.items():
    r, I, V, de, P = bilan(Im, a, c, m)
    print(f'{n:34s} {I:5.1f} A   chaleur dans le caisson {sum(r.values()):6.1f} W')
