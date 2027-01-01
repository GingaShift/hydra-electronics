"""Fabrique ../index.html (page de résultats autonome) depuis les CSV des étapes.
Usage : python3 generer_page.py [onglet]   (demande numpy et pandas ; onglet = e1, e2...)"""
import hashlib, json, pathlib, sys
import numpy as np, pandas as pd
S = pathlib.Path(__file__).resolve().parent.parent
D1, D2 = S/'01_Modeles/donnees', S/'02_Demarrage/donnees'
def xy(f, pas=1, xmax=None):
    d = pd.read_csv(D1/f); a = d.to_numpy(float)[::pas]
    if xmax: a = a[a[:, 0] <= xmax]
    return dict(x=a[:, 0].round(3).tolist(), y=a[:, 1].round(3).tolist())
def points(f, g):  # points de la datasheet, repris à intervalles réguliers
    d = pd.read_csv(D1/f).to_numpy(float); d = d[np.argsort(d[:, 0])]
    return dict(x=[round(float(v), 3) for v in g], y=np.interp(g, d[:, 0], d[:, 1]).round(3).tolist())
def trio(ds, mo, ti, g):
    return dict(d=points(ds, g) if g is not None else xy(ds), m=xy(mo), t=xy(ti))
e1 = dict(tr25=trio('datasheet_transfert.csv', 'modele_transfert_25C.csv', 'modele_TI_transfert_25C.csv', None),
          tr125=trio('datasheet_transfert125.csv', 'modele_transfert_125C.csv', 'modele_TI_transfert_125C.csv', None),
          r25=trio('datasheet_rds.csv', 'modele_rds_25C.csv', 'modele_TI_rds_25C.csv', np.arange(5, 14, 1.)),
          r125=trio('datasheet_rds125.csv', 'modele_rds_125C.csv', 'modele_TI_rds_125C.csv', np.arange(5, 14, 1.)),
          q=trio('datasheet_charge.csv', 'modele_charge_grille.csv', 'modele_TI_charge_grille.csv', np.arange(4, 117, 8.)),
          table=[['Résistance à 10 V', '2,0 mΩ', '1,95 mΩ', '2,05 mΩ'], ['Résistance à 6 V', '2,2 mΩ', '2,22 mΩ', '2,18 mΩ'],
                 ['Charge de grille à 10 V', '118 nC', '118 nC', '102 nC'], ['Écart de tension de grille, de 2 à 180 A', 'référence', '3 mV au plus', '23 à 228 mV']])
CAS = [('A_normal', 'Normal', '<b>C’est bon.</b> La carte arrive à 48 V en 43 ms avec seulement 0,53 A. Q1 utilise un quart de sa limite. Les TRACO ne démarrent qu’après.'),
       ('B_rapide', 'Rampe la plus rapide', '<b>C’est bon.</b> Avec les tolérances les plus défavorables et 56 V, Q1 utilise 57 % de sa limite continue.'),
       ('C_lente', 'Rampe la plus lente', '<b>C’est bon.</b> La montée dure 78 ms, mais avec moins de courant. Q1 reste à 25 % de sa limite.'),
       ('D_traco_typique', 'TRACO à pleine charge', '<b>C’est bon.</b> Les deux TRACO attendent 35 et 100 ms avant de démarrer. Même dans la rampe la plus lente, Q1 a presque fini : 26 % de sa limite.'),
       ('E_traco_rapides', 'TRACO deux fois trop rapides', '<b>À vérifier au banc.</b> Si les deux TRACO démarraient deux fois plus vite, à pleine charge et sur la rampe la plus lente, Q1 atteindrait 112 % de sa limite.'),
       ('F1_charge_1A', 'Charge de 1 A', '<b>C’est bon.</b> Q1 supporte 1 A de plus pendant la montée, à 68 % de sa limite continue.'),
       ('F2_charge_2A', 'Charge de 2 A', '<b>À éviter.</b> Avec 2 A tirés sur le 48 V pendant la montée, Q1 dépasse sa limite continue (112 %).'),
       ('F3_charge_3A', 'Charge de 3 A', '<b>À éviter.</b> Avec 3 A tirés pendant la montée, Q1 est à 155 % de sa limite continue.')]
r = pd.read_csv(D2/'resume.csv').drop(columns='cas').to_dict('records')
ondes = {}
for c, _, _ in CAS:
    d = pd.read_csv(D2/f'{c}.csv'); g = np.linspace(.4, min(d.temps_ms.iloc[-1], 110), 260)
    ondes[c] = {k: np.interp(g, d.temps_ms, d[k]).round(3).tolist() for k in d.columns if k != 'tension_entree_V'}
s = pd.read_csv(D2/'limites_SOA_boitier_60C.csv')
D3 = S/'03_Commande_MOSFET/donnees'
def c3(f, col, a, b, n=240):
    d = pd.read_csv(D3/f'{f}.csv'); g = np.linspace(a, b, n)
    return dict(x=g.round(3).tolist(), y=np.interp(g, d.temps_us, d[col]).round(3).tolist())
P = pd.read_csv(D3/'pertes_regime_etabli_25A.csv').query('VGS_V == 10')
e3 = dict(avec=c3('coupure_25A_puits_min', 'courant_Q1_A', -1, 8), sans=c3('coupure_25A_sans_R10', 'courant_Q1_A', -1, 8),
          v2=c3('coupure_25A_puits_min', 'tension_entree_V', -5, 120), v1=c3('coupure_25A_une_TVS', 'tension_entree_V', -5, 120),
          pt=dict(x=P.Tj_C.tolist(), y=P.P_typ_W.tolist()), pm=dict(x=P.Tj_C.tolist(), y=P.P_max_W.tolist()))
D4 = S/'04_Surintensite_court_circuit/donnees'
def c4(f, col, a=-2, b=11, n=260):
    d = pd.read_csv(D4/f'{f}.csv'); g = np.linspace(a, b, n)
    return dict(x=g.round(3).tolist(), y=np.interp(g, d.temps_us, d[col]).round(3).tolist())
F4 = pd.read_csv(D4/'demarrage_sur_defaut.csv')
def f4(c): q = F4[F4.cas == c]; return dict(x=q.resistance_defaut_ohm.tolist(), y=q.SOA_pct.tolist())
e4 = dict(g1=c4('court_circuit_cable_V61', 'VGS_Q1_V'), g2=c4('court_circuit_cable_zener', 'VGS_Q1_V'),
          i1=c4('court_circuit_cable_zener', 'courant_Q1_A'), i2=c4('court_circuit_banc_2uH_zener', 'courant_Q1_A'),
          s1=f4('typique, seuil 20 A'), s2=f4('lent, seuil 24 A'))
D5 = S/'05_Inversion_surtensions/donnees'
def c5(f, col, t, a, b, n=260):
    d = pd.read_csv(D5/f'{f}.csv'); g = np.linspace(a, b, n)
    return dict(x=g.round(3).tolist(), y=np.interp(g, d[t], d[col]).round(3).tolist())
F5 = pd.read_csv(D5/'court_circuit_du_cable.csv')
def f5(c): q = F5[F5.corrigee == c]; return dict(x=q.distance_cable_uH.tolist(), y=q.C_moins_A_max_V.tolist())
e5 = dict(a1=c5('inversion_48V_V61', 'broche_A_COMMON_V', 'temps_us', -5, 150), a2=c5('inversion_48V_corrigee', 'broche_A_COMMON_V', 'temps_us', -5, 150),
          s1=c5('surtension_65V', 'tension_entree_V', 'temps_ms', -.1, 2), s2=c5('surtension_65V', 'tension_carte_V', 'temps_ms', -.1, 2), c1=f5(False), c2=f5(True))
D6 = S/'06_Moteurs/donnees'
def c6(f, a=-1, b=6.9, n=260):
    d = pd.read_csv(D6/f'{f}.csv'); g = np.linspace(a, b, n)
    return dict(x=g.round(3).tolist(), y=np.interp(g, d.temps_ms, d.tension_48V_V).round(3).tolist())
M6 = pd.read_csv(D6/'courant_moteur_maximal.csv'); R6 = pd.read_csv(D6/'energie_rendue.csv').query('energie_rendue_J <= .5')
def f6(c): q = M6[M6.seuil == c]; return dict(x=q.auxiliaires_W.tolist(), y=q.par_moteur_A.tolist())
e6 = dict(d=c6('echelon_10us'), r=c6('rampe_10ms'), t=f6('seuil typique'), b=f6('seuil minimal'), v=dict(x=(R6.energie_rendue_J*1e3).round(1).tolist(), y=R6.tension_1000uF_V.tolist()))
G8 = pd.read_csv(S/'08_Bilan_des_pertes/donnees/groupes_W.csv')
e8 = dict(noms=list(G8.columns[1:]), v=G8.iloc[:, 1:].values.tolist())
D14 = S/'14_Chocs_thermiques/donnees'
C14 = pd.read_csv(D14/'courbes_temperature_puce.csv').iloc[::3]; T14 = pd.read_csv(D14/'temperatures_par_evenement.csv').set_index('evenement').echauffement_puce_C
H14 = pd.read_csv(D14/'comparaison_C6.csv').set_index('grandeur').T
def f14(c): return dict(x=C14.temps_ms.round(2).tolist(), y=C14[c].round(1).tolist())
e14 = dict(n=f14('demarrage_normal_C'), f=f14('defaut_0.3ohm_C'), l=f14('defaut_0.3ohm_rampe_lente_C'),
           b=[[n, float(T14[k])] for k, n in (('court_circuit_cable_50m', 'Court-circuit en marche'), ('surintensite_40A', 'Surintensité, 40 A'), ('demarrage_normal', 'Démarrage normal'),
              ('demarrage_2A_de_trop', 'Avec 2 A de trop'), ('demarrage_defaut_2mohm', 'Défaut franc, 2 mΩ'), ('demarrage_defaut_1ohm', 'Défaut de 1 Ω'), ('demarrage_defaut_0.3ohm', 'Défaut de 0,3 Ω'), ('demarrage_defaut_0.3ohm_rampe_lente', 'Idem, pire cas'))],
           cl=dict(x=[float(v) for v in H14.index], y=H14['lent_0.3_Tj'].tolist()), ct=dict(x=[float(v) for v in H14.index], y=H14['typ_0.3_Tj'].tolist()))
D9 = S/'09_Carte_equilibre/donnees'
C9 = pd.read_csv(D9/'cartes_page_2mm.csv'); M9 = np.load(D9/'cartes_completes_0.5mm.npz')
e9 = dict(r=C9.regime[:4].tolist(), m=C9.iloc[:, 2:].values.tolist(), x=[round(float(M9[k].max()) + 40) for k in M9.files])
import base64
D7 = S/'07_Courant_cuivre/donnees'
C7 = np.load(D7/'carte_page_1mm.npz'); R7 = pd.read_csv(D7/'resultats_par_reseau.csv').set_index('reseau')
b64 = lambda a: base64.b64encode(a.astype('u1').tobytes()).decode()
e7 = dict(j=b64(np.clip(C7['J']*2, 0, 255)), a=b64(np.round(np.arctan2(C7['vy'], C7['vx'])/(2*np.pi)*256) % 256),
          c=[[n, *[round(float(R7.loc[r, f'dV_{o}_mV']), 1) for o in ('KiPI', 'maison', 'padne')]] for r, n in (('48V_PROT', '48V_PROT'), ('GND', 'Masse'), ('COMMON', 'COMMON'), ('12V_A', '12V_A'), ('12V_B', '12V_B'))],
          n=[['Entrée 48 V', 20, 68], ['Q1', 40, 46], ['Q2', 55, 58], ['R1', 71, 66], ['U100', 65, 20], ['U200', 157, 20], ['U300', 157, 64]])
D11 = S/'11_Refroidissement/donnees'
C11 = np.load(D11/'cartes_2mm.npz'); R11 = pd.read_csv(D11/'resume_page.csv').set_index('cas')
e11 = [dict(n=n, b=b, pad=p, p=(C11[k+'_plaque'].ravel()+40).round().astype(int).tolist(), c=(C11[k+'_carte'].ravel()+40).round().astype(int).tolist(),
            **{a: int(round(R11.loc[k, c]+40)) for a, c in (('s', 'semelle'), ('q', 'Q1'), ('mp', 'plaque'), ('mc', 'carte'))})
       for k, n, b, p in (('1b8', '8 mm, un bouchon', 1, 1), ('2b4', '4 mm, deux bouchons', 2, 1), ('2b8s', '8 mm, sans pad', 2, 0), ('2b8', 'Montage proposé', 2, 1), ('2b8n', 'Proposé, usage normal', 2, 1))]
D12 = S/'12_Caisson_dans_eau/donnees'
C12 = np.load(D12/'cartes_2mm.npz'); R12 = pd.read_csv(D12/'cas_echauffements_au_dessus_de_leau.csv').set_index('cas')
e12 = [dict(n=n, l=l, libre=int(k == 'libre'), p=C12[k+'_plaque'].mean(0)[::2].round(1).tolist(), c=C12[k+'_carte'].max(0)[::2].round(1).tolist(),
            **{a: round(float(R12.loc[q, c]), 1) for a, c in (('g', 'bouchon_G'), ('d', 'bouchon_D'), ('a', 'air'), ('s', 'semelle'), ('q', 'Q1'), ('m', 'carte_max'), ('wb', 'W_bouchons'), ('wt', 'W_tube'))})
       for k, n, q, l in (('normal', 'Usage normal', 'Proposé, usage normal', 3), ('maxi', 'Maximum, 22 A', 'Proposé, maximum', 3), ('libre', 'ESC et TRACO dans l’air', "ESC et TRACO dans l'air, maximum", 3), ('un', 'Un seul bouchon relié', 'Un seul bouchon relié, maximum', 1))]
D13 = S/'13_Mission_hors_eau/donnees'
def f13(f, n, ph):
    d = pd.read_csv(D13/f'{f}.csv'); g = np.linspace(0, d.t_min.iloc[-1], 241); y = lambda c: np.interp(g, [0, *d.t_min], [30, *d[c]]).round(1).tolist()
    return dict(n=n, ph=ph, x=g.round(2).tolist(), s=y('semelle'), a=y('air'), b=y('bouchon'))
e13 = [f13('mission_normale', 'Mission normale', [[0, 5, 'air', 'Préparation, désarmé'], [5, 20, 'eau', 'Épreuve, usage normal'], [20, 40, 'air', 'Sorti, désarmé']]),
       f13('mission_maximum', 'Mission au maximum', [[0, 5, 'air', 'Préparation, désarmé'], [5, 20, 'eau', 'Épreuve à 22 A'], [20, 40, 'air', 'Sorti, désarmé']]),
       f13('oubli_desarme', 'Oublié, désarmé', [[0, 240, 'air', 'Hors de l’eau, moteurs désarmés']]), f13('oubli_arme', 'Oublié, armé', [[0, 240, 'air', 'Hors de l’eau, moteurs armés à l’arrêt']]),
       f13('oubli_arme_soleil', 'Armé, en plein soleil', [[0, 240, 'air', 'Hors de l’eau, armé, au soleil']]), f13('hors_eau_maximum', 'Hors de l’eau à 22 A', [[0, 30, 'air', 'Hors de l’eau, puissance maximale']])]
D10 = S/'10_Zoom_composants/donnees'
def f10(r, n, w, t):
    q = {k: pd.read_csv(D10/f'coupe_{r}_{f}.csv', encoding='utf-8-sig', index_col=0) for k, f in (('o', 'usage_normal'), ('m', 'maximum'))}; z = q['m'].index.to_numpy(float); b = [0.]
    for v in z: b.append(round(2*v-b[-1], 3))
    return dict(r=r, n=n, w=w, t=t, z=b, u=[float(q['m'].columns[0])-.125, float(q['m'].columns[-1])+.125], **{k: [[None if np.isnan(x) else round(float(x), 1) for x in l] for l in v.to_numpy(float)[:, ::2]] for k, v in q.items()})
e10 = dict(z=[f10('Q1', 'Q1', [.22, 1.12], 'La chaleur descend dans la carte par la semelle et 11 vias'), f10('R1', 'Shunt R1', [.09, .48], 'Les bornes de cuivre évacuent la chaleur'), f10('F1', 'Fusible F1', [.21, 1.05], 'Le tube isole : le cœur est plus chaud que la carte'), f10('F16', 'Fusible moteur', [.1, .39], 'Le tube isole : le cœur est plus chaud que la carte')],
           t=pd.read_csv(D10/'temperatures_et_limites.csv', encoding='utf-8-sig').sort_values('marge_C')[['composant', 'normal_C', 'maximum_C', 'limite_C']].values.tolist())
D15 = S/'15_Pannes_thermiques/donnees'; P15 = pd.read_csv(D15/'pannes.csv', encoding='utf-8-sig'); C15 = np.load(D15/'cartes_2mm.npz')
def f15(p, n, t): i = int(P15.index[P15.panne == p][0]); q = P15.loc[i]; return dict(n=n, t=t, c=C15[f'c{i}'].round().astype(int).ravel().tolist(), v=[float(q.pire_semelle), float(max(q.fusible_moteur, q.fusible_F1)), float(q.Q1)], m=float(q.marge_C))
e15 = [f15('Référence, 22 A', 'Tout va bien', 'Montage correct, 22 A, eau à 30 °C'), f15('Un moteur bloqué, 20 A', 'Moteur bloqué', 'Le fusible du moteur 6 chauffe en quelques secondes'), f15('Un bouchon pas serré du tout', 'Bouchon pas serré', 'La chaleur ne sort plus que d’un côté'),
       f15("Jeu d'air de 0,3 mm sous U300", 'Pad mal serré', '0,3 mm d’air sous le convertisseur U300'), f15('Pad oublié sous Q1, Q2 et F1', 'Pad oublié', 'Rien sous Q1, Q2 et F1'), f15("Deux moteurs d'une branche à 13 A", 'Branche chargée', 'Moteurs 5 et 6 à 13 A'), f15('Eau à 40 °C', 'Eau à 40 °C', 'Tout chauffe de 10 °C de plus')]
D16 = S/'16_Limites_utilisation/donnees'; R16 = pd.read_csv(D16/'courant_permis_selon_eau.csv', encoding='utf-8-sig'); L16 = pd.read_csv(D16/'lecture_ina228.csv', encoding='utf-8-sig').set_index('panne')
e16 = dict(n=R16[R16.auxiliaires == 'auxiliaires normaux'].courant_thermique_A.tolist(), m=R16[R16.auxiliaires == 'auxiliaires au maximum'].courant_thermique_A.tolist(),
           c=[[n, *L16.loc[k, [f'U{i}' for i in range(10, 17)]].tolist()] for k, n in (('Usage normal', 'Usage normal'), ('Référence, 22 A', '22 A, tout va bien'), ('Eau à 40 °C', '22 A, eau à 40 °C'), ("Jeu d'air de 0,3 mm sous U300", 'Pad mal serré'), ('Pad oublié sous Q1, Q2 et F1', 'Pad oublié'), ('Un bouchon pas serré du tout', 'Bouchon pas serré'))])
D17 = S/'17_Bilan_general/donnees'; T17 = pd.read_csv(D17/'bilan_thermique.csv', encoding='utf-8-sig'); T17 = T17[T17.element == 'condensateur_12V'].iloc[::-1]
e17 = dict(e=pd.read_csv(D17/'bilan_electrique.csv', encoding='utf-8-sig')[['situation', 'V6_1', 'corrigee', 'limite', 'unite']].values.tolist(), t=[[n, *v] for n, v in zip(('10 A, usage normal', '18 A, proposé', '20,5 A'), T17[['nominal', 'tolerances_probables', 'tout_defavorable', 'nominal_ventilateur']].values.tolist())])
data = dict(e17=e17, e16=e16, e15=e15, e10=e10, e13=e13, e12=e12, e11=e11, e7=e7, e9=e9, e14=e14, e8=e8, e6=e6, e5=e5, e4=e4, e3=e3, e1=e1, cas=[dict(id=c, nom=n, txt=t, r=q) for (c, n, t), q in zip(CAS, r)], ondes=ondes,
            soa=dict(v=s.VDS_V.tolist(), dc=s.limite_continue_60C_A.tolist()))
h = (S/'outils/gabarit.html').read_text(encoding='utf-8').replace('__DATA__', json.dumps(data, ensure_ascii=False))
v = hashlib.sha256(h.encode()).hexdigest()[:10]; h = h.replace('__VERSION__', v)
onglet = sys.argv[1] if len(sys.argv) > 1 else 'e2'
(S/'outils/version.js').write_text(f"window.VERSION_SIMULATIONS={{v:'{v}',onglet:'{onglet}'}};\n")
(S/'index.html').write_text(h, encoding='utf-8'); print(len(h), 'caractères')
