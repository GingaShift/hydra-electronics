"""Table commune des courants, en amperes. + = le courant entre dans le cuivre par cette pastille, - = il en sort.
Chaque reseau est juge seul, a son propre maximum : ces cas ne se produisent pas tous ensemble.
Entree 25 A, 17 A par moteur, 10 A par branche 48 V, auxiliaires 12 V 12 A, 5 V 5 A."""
CAS={
 "48V_RAW":{("J1","2"):25,("F1","1"):-25},
 "48V_F":{("F1","2"):25,("Q1","2"):-25},
 "COMMON":{("Q1","3"):25,("Q2","3"):-25},
 "48V_POST":{("Q2","2"):25,("R1","1"):-25},
 "48V_PROT":{("R1","4"):25,("F100","1"):-7.5,("F200","1"):-7.5,("F300","1"):-7.5,("F8","1"):-1.8,("F9","1"):-0.7},
 "48V_A":{("F100","2"):10,("U100","1"):-10},
 "48V_B":{("F200","2"):10,("U200","1"):-10},
 "12V_A":{("U100","8"):34,("R111","1"):-17,("R112","1"):-17},
 "12V_B":{("U200","8"):34,("R113","1"):-17,("R114","1"):-17},
 "12V_C":{("U300","8"):34,("R115","1"):-17,("R116","1"):-17},
 "GRIP_12V":{("F4","2"):6,("J4","1"):-6},
 "ROT_12V":{("F5","2"):3,("J5","1"):-3},
 "12V_AUX":{("J8","4"):12,("F4","1"):-6,("F5","1"):-3,("F6","1"):-3},
 "5V_SYS":{("J9","4"):5,("F3","1"):-4.5,("F2","1"):-0.5},
 "PI_5V":{("F3","2"):4.5,("J3","1"):-4.5},
 "GND":{**{(f"J{k}","1"):15 for k in range(11,17)},**{(f"U{u}","4"):-30 for u in (100,200,300)},
        **{(f"U{u}","3"):7.5 for u in (100,200,300)},("J8","2"):1.8,("J9","2"):0.7,("J1","1"):-25},
}
for m in range(1,7):
    CAS[f"M{m}_FUS"]={(f"R11{m}","4"):17,(f"F1{m}","1"):-17}
    CAS[f"M{m}_12V"]={(f"F1{m}","2"):17,(f"J1{m}","2"):-17}
# Reseaux absents du premier calcul resistif, ajoutes a l'etape 07
CAS["48V_C"]={("F300","2"):10,("U300","1"):-10}
CAS["48V_AUX"]={("F8","2"):4,("J8","1"):-4}      # TRACO 12 V a 150 W, rendement 88 %, 43 V a l'entree
CAS["48V_LOG"]={("F9","2"):0.7,("J9","1"):-0.7}
CAS["LED_12V"]={("F6","2"):3,("J6","1"):-3}
CAS["PB_5V"]={("F2","2"):0.5,("J2","1"):-0.5}
for n,c in CAS.items(): assert abs(sum(c.values()))<1e-9,n
