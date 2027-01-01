# 14. Chocs thermiques : quelle température atteint le cœur de Q1 ?

**Résultat : Q1 ne craint pas les événements normaux.** Un démarrage chauffe la puce de 3 °C, un court-circuit en marche de moins de 1 °C avec le câble de 50 m.

**Un seul des cas étudiés chauffe trop la puce : allumer la carte alors qu'un défaut partiel est déjà présent.** Avec un défaut de 0,3 Ω, elle monte à 186 °C, ou 206 °C dans le pire réglage, pour 175 °C permis. Réduire C6 de 47 à 22 nF ramène ces valeurs à 155 et 172 °C, sans supprimer le risque.

C'est une simulation, pas une mesure. Elle a été faite avant les étapes 09 à 13, donc la température de départ du boîtier (60 °C) est une hypothèse.

![Chocs thermiques](figures/14_chocs_thermiques.png)

## Résultats

| Événement | Énergie dans Q1 | Échauffement de la puce | Puce, boîtier à 60 °C | Puce, boîtier à 100 °C |
|---|---|---|---|---|
| Court-circuit en marche, câble de 50 m | moins de 0,01 J | moins de 1 °C | 60 °C | 100 °C |
| Surintensité de 40 A | 0,03 J | moins de 1 °C | 60 °C | 100 °C |
| Démarrage normal | 0,5 J | 3 °C | 63 °C | 103 °C |
| Démarrage le plus rapide, 56 V | 0,8 J | 5 °C | 65 °C | 105 °C |
| Démarrage avec 2 A de trop | 2,4 J | 13 °C | 73 °C | 113 °C |
| Démarrage sur un court-circuit franc (2 mΩ) | 0,2 J | 22 °C | 82 °C | 122 °C |
| Démarrage sur un défaut de 1 Ω | 10,8 J | 74 °C | 134 °C | **174 °C** |
| Démarrage sur un défaut de 0,3 Ω | 8,0 J | 126 °C | **186 °C** | **226 °C** |
| Même défaut, réglage le plus défavorable | 12,0 J | 146 °C | **206 °C** | **246 °C** |

## Ce qu'il faut comprendre

1. **Le choc est trop rapide pour le refroidissement.** La chaleur n'a pas le temps de sortir de la puce. Un meilleur radiateur ne réduit donc pas le pic : il abaisse seulement la température de départ.
2. **Un défaut partiel est pire qu'un court-circuit franc.** Le court-circuit est détecté dès que le courant atteint 20 A. Un défaut de 0,3 Ω laisse la tension monter pendant plus de 10 ms avant la coupure, et Q1 absorbe jusqu'à 1100 W.
3. **La température ne dit pas tout.** La zone de sécurité de TI est plus stricte que ce calcul, car la puce peut chauffer de façon inégale. Un défaut de 1 Ω reste à 134 °C, mais dépasse cette zone (213 %, étape 04).
4. **Le démarrage normal reste possible carte chaude.** Q1 reste sous sa limite continue jusqu'à un boîtier de 146 °C en cas normal, et 109 °C dans le cas le plus rapide.

## Proposition : C6 de 47 nF à 22 nF

Le démarrage devient deux fois plus rapide. Un défaut dure donc moins longtemps.

| | C6 = 47 nF (V6.1) | C6 = 22 nF | C6 = 15 nF |
|---|---|---|---|
| Démarrage normal | 43 ms, 0,5 A | 21 ms, 1,1 A | 14 ms, 1,7 A |
| Limite **continue** de Q1, cas normal | 25 % | 52 % | 75 % |
| Limite **continue** de Q1, cas le plus rapide à 56 V | 57 % | 120 % | 173 % |
| Même cas, limite pour la durée réelle de l'impulsion | 34 % | 53 % | 63 % |
| Puce, défaut de 0,3 Ω (typique, pire) | 186 et 206 °C | 155 et 172 °C | 141 et 157 °C |
| Zone de sécurité, même défaut (typique, pire) | 343 et 418 % | 234 et 292 % | 193 et 241 % |
| Attente nécessaire des TRACO, rampe la plus lente | 52 ms | 25 ms | 17 ms |

- **Je recommande 22 nF.** Les TRACO démarrent typiquement après 35 ms, donc toujours après la montée. Le 15 nF laisse moins de marge au démarrage normal.
- **Contrepartie :** dans le cas le plus rapide, Q1 dépasse sa limite continue (120 %). Ce cas ne dure que 16 ms, et la limite pour cette durée est respectée (53 %).
- La règle ne change pas : rien ne doit tirer sur le 48 V pendant la montée.
- Pièce : KEMET C1206C223K1RACTU, 22 nF, 100 V, X7R, 1206. Même empreinte que la pièce actuelle.
- Le comportement en court-circuit avec le câble de 50 m et la Zener de l'étape 04 ne change pas (grille à 13,1 V, pic d'entrée à 75 V).

**Le risque restant se traite au banc et par procédure :** première mise sous tension avec un courant limité, et contrôle à l'ohmmètre du 48 V de la carte, hors tension, avant de brancher.

## Et si la carte réessayait seule ?

Sans la résistance de 100 kΩ décidée par Eden, la carte réessaierait toutes les 7,5 s, soit 480 fois par heure. Sur un défaut de 0,3 Ω, chaque essai referait un pic de plus de 180 °C, qui monterait à 187 à 206 °C au bout de 60 essais. Cela confirme la décision : la carte reste coupée.

## Méthode et hypothèses

1. Puissance dans Q1 : circuits ngspice des étapes 02 et 04, et nouveaux calculs avec C6 à 15, 22 et 33 nF.
2. Réseau thermique : impédance jonction-boîtier maximale de la datasheet TI (0,4 K/W), convertie en quatre étages physiques. Écart de 0,1 % avec le réseau de l'étape 02.
3. **Hypothèses :** boîtier à 60 °C au départ, 0,3 J/K pour le boîtier et le cuivre proche, 10 K/W vers la carte. Changer la capacité de 0,1 à 1 J/K ne change pas le pic de plus de 0,2 °C.
4. Contrôle : ngspice et Python donnent le même pic à 0,01 °C près. Ce contrôle vérifie le calcul, pas le modèle.
5. « Pire » : courant de grille le plus faible, C6 à +10 %, seuil de coupure à 24 A.

## Limites

- Le réseau thermique suppose que la puce chauffe de façon uniforme et que ses propriétés ne changent pas avec la température. Au-dessus de 175 °C, la valeur exacte n'a pas de sens : retenir seulement que la limite est dépassée.
- Le seuil de coupure au démarrage (20 A) est une lecture de la datasheet à confirmer (étape 04).
- Un court-circuit au banc avec un câble très court reste interdit : la puce chauffe peu en température, mais Q1 dépasse sa zone de sécurité (étape 04).
- La température réelle du boîtier viendra des étapes 09 à 13.

## Fichiers

- `entrees/choc_thermique.py` : le calcul de température, modifiable
- `entrees/reseau_thermique_*.cir` : le même calcul dans ngspice
- `entrees/demarrage_defaut_0.3ohm*_C6_22nF.cir` : circuits avec C6 à 22 nF
- `donnees/puissance_*.csv` : puissance dans Q1, une courbe par événement
- `donnees/temperatures_par_evenement.csv`, `comparaison_C6.csv`, `relances_toutes_les_7.5s.csv` : tableaux
- `donnees/courbes_temperature_puce.csv` : courbes de la figure

Dans `comparaison_C6.csv`, les préfixes signifient : `r_` rampe la plus rapide, `l_` rampe la plus lente, `typ_` et `lent_` défaut typique et pire cas suivi de la résistance en ohms, `cc_` court-circuit en marche. `DC` = limite continue, `imp` = limite pour la durée réelle.
