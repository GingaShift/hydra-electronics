# 17. Bilan général : la carte est-elle prête ?

**Le principe de la carte est bon, mais la V6.1 ne doit pas être commandée telle quelle.** Il faut d'abord appliquer les corrections dans une nouvelle version.

| Question | Verdict |
|---|---|
| Commander le PCB V6.1 | **NON** : la puce de protection et R2 peuvent casser |
| Préparer la version corrigée, puis un prototype | **OUI** (proposition) |
| Monter la carte dans le ROV | **PAS ENCORE** : essais au banc d'abord |
| Courant total avant les mesures au banc | **18 A au maximum**, eau à 30 °C ou moins |

Tout ceci vient de simulations. Rien n'a été mesuré.

![Bilan](figures/17_bilan.png)

## 1. Les corrections marchent-elles ensemble ?

Jusqu'ici, elles avaient été simulées séparément. Ici, elles sont toutes dans le même circuit : Zener, amortisseur, diode de R2, Schottky de sortie et C6 à 22 nF.

| Pire cas | V6.1 | Avec les corrections | Limite |
|---|---|---|---|
| Grille de Q1, court-circuit | **27,6 V** | 13,8 V | 15 V |
| Grille de Q1, accélération des moteurs | **18,8 V** | 12,5 V | 15 V |
| Cœur de Q1, allumage sur un défaut de 0,3 Ω | **206 °C** | 172 °C | 175 °C |
| Tension de la puce, surtension de 75 V | 57,7 V | 59,5 V | 70 V |
| Démarrage normal | 42 ms, 0,5 A | 20 ms, 1,1 A | |
| Broche A de la puce, 48 V à l'envers (étape 05) | **−68,6 V** | −52,0 V | −65 V |
| Écart entre C et A, court-circuit en surface (étape 05) | **101 V** | 53 V | 85 V |

Elles ne se gênent pas. Aucune ne dégrade le démarrage ni la coupure en court-circuit.

## 2. La chaleur tient-elle avec les tolérances ?

Dix paramètres incertains ont été changés un par un, puis tous ensemble. L'élément le plus sensible est le condensateur 12 V près des fusibles moteurs, prévu pour 105 °C.

| Courant total, eau à 30 °C | Calcul | Avec les tolérances probables | Tout défavorable à la fois |
|---|---|---|---|
| 10 A, usage normal | 64 °C | 70 °C | 83 °C |
| **18 A** | 93 °C | **105 °C** | 129 °C |
| 20,5 A, règle de l'étape 16 | 104 °C | **118 °C** | 146 °C |

- **En usage normal, la carte tient même si tout est défavorable.**
- **La règle de l'étape 16 est trop optimiste tant que rien n'est mesuré.** Il faut rester à 18 A, puis remonter si les températures mesurées au banc le permettent.
- Le cas où tout est défavorable à la fois est très peu probable. Les seuils de l'étape 16 arrêteraient les moteurs avant : l'INA228 lirait 124 °C pour un arrêt à 110 °C.

Les convertisseurs, eux, restent sous 100 °C à 18 A dans tous les cas (95 °C au pire).

**Ce qui compte le plus, dans l'ordre à 20,5 A :**

| Paramètre | Effet défavorable sur le condensateur |
|---|---|
| Échange avec l'air du caisson | +10 °C |
| Résistance des fusibles et des connecteurs | +6 °C |
| Pertes des ESC | +5 °C |
| Pertes des convertisseurs | +4 °C |
| Contact entre la plaque et les bouchons | +3 °C |

## 3. Une idée simple : un petit ventilateur dans le caisson

L'air autour des fusibles est presque immobile. S'il bougeait, le condensateur passerait de 104 à **82 °C** à 20,5 A. À 18 A, il resterait à 100 °C même si tout le reste était défavorable.

C'est proposé, pas décidé. L'efficacité du ventilateur est une hypothèse (20 W/m²K au lieu de 8), et sa place, son alimentation et sa fiabilité restent à étudier.

## 4. Ce qui reste risqué, même après les corrections

| Situation | Risque | Ce qu'on fait |
|---|---|---|
| Allumer la carte avec un défaut partiel | Q1 peut casser : sa température passe sous la limite, mais sa zone de sécurité reste dépassée (292 %) | Ohmmètre avant chaque premier branchement, alimentation limitée en courant |
| Court-circuit du câble à moins de 2 m du caisson | Puce et Q2 abîmés | Inspecter la carte avant de la réutiliser |
| Rebrancher à l'envers juste après une coupure | Puce abîmée | Attendre que les LED soient éteintes |
| Plaque mal serrée | 154 °C sur les convertisseurs | Contrôle de montage de l'étape 16 |
| Moteur bloqué | 125 °C dépassés en 12 s sous le fusible | Coupure par le logiciel |
| ROV allumé hors de l'eau | Limite atteinte en 13 à 37 min | ARM bas |

## 5. Essais au banc, dans l'ordre

| N° | Essai | Résultat attendu | Simulation vérifiée |
|---|---|---|---|
| 1 | Ohmmètre, puis alimentation limitée à 0,2 A | Pas de court-circuit, 48 V qui monte | 02, 14 |
| 2 | Entrée à l'envers, 0,1 A au maximum, montée lente | TP2 à 0 V, R2 froide | 05 |
| 3 | Démarrage à l'oscilloscope | Montée en 20 ms environ avec C6 = 22 nF | 02, 17 |
| 4 | Délai de démarrage des deux TRACO | Après la montée du 48 V. Avec C6 = 22 nF, 25 ms couvrent la rampe la plus lente | 02 bis, 14 |
| 5 | Montée lente du courant | Coupure entre 24,6 et 35 A | 04, 06 |
| 6 | Tension grille-source de Q1 pendant une accélération | Moins de 15 V | 04, 17 |
| 7 | Arrêt d'un moteur par paliers, tension du 12 V | Moins de 16 V | 06 |
| 8 | Thermocouples sur la semelle de U300, le fusible F16, le condensateur C301 et Q1 : 5 A par moteur puis 9,8 A | Écart avec le modèle inférieur à 10 °C environ | 09 à 16 |
| 9 | Même mesure, caisson fermé dans une bassine d'eau | 18 A tenus en continu : on peut monter vers 22 A | 12, 16, 17 |

L'essai 8 est celui qui apporte le plus : il remplace les hypothèses sur l'air, les fusibles et les ESC par des mesures.

## Ce qui est validé, supposé et à confirmer

- **Calculé et recoupé :** cuivre (trois outils), température de Q1 et des fusibles (Elmer), réseau thermique de Q1 (ngspice et Python).
- **Supposé :** pertes des ESC (4 %), échange avec l'air, serrage de la plaque, contenu du caisson, comportement de la puce LM74930 tiré de sa datasheet.
- **À confirmer par l'équipe :** longueur et section du câble (50 m en 8 AWG ou 20 m en 10 AWG), place de la plaque, de l'équerre et du deuxième serrage, courant réel d'un moteur bloqué, profil de mission.

## Méthode

1. **Électrique :** les circuits des étapes 04, 05 et 14 sont repris avec toutes les corrections. Onze situations sont simulées, avant et après. La correction 2 (100 kΩ) n'ajoute pas de composant dans le modèle : la puce simulée reste déjà coupée.
2. **Thermique :** le modèle des étapes 12 à 16, eau à 30 °C, presque tout le courant dans les moteurs. Les effets des dix paramètres sont combinés par somme quadratique (tolérances probables), puis tous mis au pire.
3. La Schottky de sortie est un modèle générique : la référence reste à choisir.

| Paramètre | Valeur | Plage étudiée |
|---|---|---|
| Pertes des ESC | 4 % | 3 à 6 % |
| Pertes des convertisseurs | datasheet | ±15 % |
| Pad des convertisseurs | 3 W/mK | 2 à 4 |
| Intérieur des convertisseurs | 0,85 K/W | 0,6 à 1,2 |
| Contact plaque et bouchon | 0,1 K/W | 0,05 à 0,2 |
| Échange avec l'eau | calcul | × 0,6 à 1,6 |
| Échange avec l'air | 8 W/m²K | 5 à 12 |
| Aluminium de la plaque | 167 W/mK | 150 à 175 |
| Fusibles et connecteurs | datasheet | × 0,85 à 1,25 |
| Épaisseur du cuivre | nominale | × 0,85 à 1,05 |

Ces plages sont mon choix d'ingénieur, pas des données de fabricants.

## Contrôles

- Les cas V6.1 redonnent les étapes 04 et 14 : 24,2 et 27,6 V sur la grille, 186 et 206 °C dans Q1.
- Les cas corrigés redonnent l'étape 14 : 155 et 172 °C.
- Le point nominal redonne l'étape 16 : 104 °C sur le condensateur à 20,5 A.
- Au démarrage, une pointe de 0,1 µs au premier instant du calcul est ignorée. Elle vient des conditions de départ et elle est la même dans les deux versions.

## Fichiers

- `entrees/ensemble.py` : toutes les corrections ensemble (3 s) ; `entrees/circuits/` : les 22 circuits ngspice
- `entrees/tolerances.py` : tolérances thermiques (environ 1 min)
- `donnees/ensemble.csv`, `bilan_electrique.csv` : résultats électriques
- `donnees/tolerances.csv`, `bilan_thermique.csv` : résultats thermiques, en °C
