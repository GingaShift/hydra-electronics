# 16. Limites d'utilisation : quel courant selon la température de l'eau ?

**Jusqu'à 24 °C, le ROV peut tirer 22 A en continu. Au-dessus, on enlève 0,25 A par degré.** Cela donne 20,5 A à 30 °C et 18 A à 40 °C.

**Deux seuils suffisent pour surveiller la chaleur avec les INA228 : alerte à 100 °C, arrêt des moteurs à 110 °C.** Un moteur bloqué chauffe trop vite pour eux : il doit être coupé par son courant (étape 15).

C'est une simulation, pas une mesure. Les seuils sont à confirmer au banc avec des thermocouples.

> **À lire avec l'étape 17 :** cette règle vaut pour le calcul nominal. Avec les tolérances, elle est trop optimiste. Tant que rien n'est mesuré au banc, rester à 18 A au maximum.

![Limites d'utilisation](figures/16_limites.png)

## Courant total permis en continu

| Eau | Règle proposée | Limite calculée, moteurs seuls | Limite calculée, pince et lumières au maximum |
|---|---|---|---|
| 20 °C | **22 A** | 22,9 A | 24,6 A |
| 25 °C | **21,75 A** | 21,8 A | 23,4 A |
| 30 °C | **20,5 A** | 20,7 A | 22,0 A |
| 35 °C | **19,25 A** | 19,6 A | 20,6 A |
| 40 °C | **18 A** | 18,2 A | 19,2 A |

La limite est plus basse quand presque tout le courant va dans les moteurs, car leurs fusibles et leurs condensateurs 12 V chauffent davantage. La règle suit donc ce cas.

Le plafond de 22 A vient de l'étape 06 (protection électrique), pas de la chaleur.

## Température des INA228

Chaque INA228 mesure sa propre température. Comme ils sont près des fusibles et des convertisseurs, ils voient presque toutes les pannes.

| Niveau | Seuil | Action proposée | Registre TEMP_LIMIT |
|---|---|---|---|
| Alerte | 100 °C sur un des sept | réduire la puissance, prévenir le pilote | `0x3200` |
| Arrêt | 110 °C sur un des sept | ARM bas | `0x3700` |

Sur les 28 situations de l'étape 15 :

| Situation | INA228 le plus chaud | Réaction |
|---|---|---|
| Usage normal | 63 °C | rien |
| 22 A, tout va bien, eau à 30 °C | 98 °C | rien |
| Eau à 40 °C, 22 A | 108 °C | alerte |
| Jeu d'air de 0,1 mm sous un convertisseur | 102 à 106 °C | alerte |
| Un bouchon mal serré | 113 °C | arrêt |
| Jeu d'air de 0,3 mm sous un convertisseur | 114 à 116 °C | arrêt |
| Pad oublié sous Q1, Q2 et F1 | 117 °C | arrêt |
| Un bouchon pas serré du tout | 152 °C | arrêt |
| Moteur bloqué, depuis l'usage normal | 107 °C | alerte seulement : **à couper par le courant** |

Aucune situation sans danger ne déclenche l'arrêt, mais la plus proche est à 108 °C. La marge n'est que de 2 °C, comme l'erreur maximale du capteur : un arrêt un peu trop tôt est donc possible.

## Contrôle de montage avant une épreuve

En usage normal (5 A par moteur, environ 10 A au total), avec la température stabilisée :

| Montage | Écart entre l'INA228 le plus chaud et l'eau |
|---|---|
| Correct | 33 °C |
| Jeu d'air de 0,3 mm sous un convertisseur | 47 °C |
| Un bouchon pas serré | 62 °C |

**Au-dessus de 45 °C d'écart, le montage est à revoir avant de pousser les moteurs.** C'est le test le plus utile : il repère le défaut avant que ce soit dangereux.

## Ce qui reste juste

- **LED témoins :** 88 °C pour 85 permis à 20,5 A avec une eau à 30 °C, si la pince et les lumières sont au maximum. La règle ne les protège pas entièrement (correction 8, optionnelle).
- **Condensateurs 12 V :** 104 °C pour 105 permis quand presque tout le courant va dans les moteurs. Ils fixent la limite entre 24 et 35 °C environ.
- **Au seuil d'arrêt de 110 °C**, avec un jeu d'air de 0,3 mm, la semelle du convertisseur est vers 112 °C. L'arrêt limite les dégâts, il ne garantit pas les 100 °C. C'est l'alerte qui doit faire réagir.

## Méthode

1. Le modèle complet des étapes 12 et 15 donne l'échauffement au-dessus de l'eau pour sept courants par moteur, de 0 à 13 A, avec les auxiliaires normaux puis au maximum.
2. Pour chaque température d'eau, on cherche le plus grand courant qui respecte ces quatre limites :

| Élément | Limite utilisée | Limite réelle |
|---|---|---|
| Semelle des convertisseurs | 95 °C | 100 °C |
| Carte sous les gros fusibles | 120 °C | 125 °C |
| INA228 le plus chaud | 100 °C | 125 °C |
| Condensateurs 12 V | 105 °C | 105 °C |

3. La règle du logiciel est une droite simple qui reste toujours sous les deux courbes.
4. Pour les INA228, on prend la température de la carte sous chaque puce, dans les 28 situations de l'étape 15.

## Hypothèses

- Montage proposé aux étapes 11 et 12, bien serré. **Sans plaque froide, ces limites ne sont pas valables.**
- Les six moteurs tirent le même courant.
- Équilibre atteint. Une pointe courte peut dépasser la règle, mais jamais 22 A : à étudier après les mesures au banc.
- ESC à 4 % de pertes, eau immobile, autres hypothèses de l'étape 12.
- La température de l'eau vient du BAR30. Son capteur est à confirmer dans le logiciel.
- L'INA228 lit la température de la carte. Son propre échauffement est négligé (quelques milliwatts).

## Limites

- Hors de l'eau, cette règle ne s'applique pas : ARM bas (étape 13).
- L'erreur de ±2 °C de l'INA228 est celle de sa datasheet, de −40 à 125 °C.
- La sortie ALERT des INA228 est commune aux sept : le logiciel doit lire les puces pour savoir laquelle a déclenché.

## Fichiers

- `entrees/limites.py` : échauffements et lecture des INA228 (environ 40 s)
- `entrees/courant_permis.py` : courant permis et règle du logiciel
- `entrees/pannes.py`, `caisson.py`, `refroidissement.py`, `carte_thermique.py`, `bouchon_elmer.py` : modèles précédents
- `donnees/echauffement_selon_courant.csv` : échauffement au-dessus de l'eau, en °C
- `donnees/courant_permis_selon_eau.csv` : courant permis de 5 à 45 °C
- `donnees/lecture_ina228.csv` : température des sept INA228 dans les 28 situations
