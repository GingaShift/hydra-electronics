# 15. Pannes : lesquelles sont vraiment dangereuses ?

**Deux pannes comptent plus que toutes les autres : une plaque mal fixée et un moteur bloqué.**

- **Plaque non serrée sur un des deux bouchons :** les convertisseurs montent à 154 °C à 22 A, pour 100 °C permis. La limite est atteinte en 11 minutes.
- **Moteur bloqué à 20 A :** la carte dépasse 125 °C sous son fusible en 12 secondes si elle est déjà chaude. Le fusible n'est pas une protection suffisante : c'est au logiciel de couper.

Une eau à 40 °C, des bouchons à moitié couverts ou des ESC deux fois moins bons ne font pas dépasser de limite.

C'est une simulation, pas une mesure. Eau à 30 °C, 22 A au total, équilibre atteint, une seule panne à la fois.

![Pannes thermiques](figures/15_pannes.png)

## Classement à 22 A

La marge est la plus petite des deux : 100 °C pour la semelle des convertisseurs, 125 °C pour la carte sous les gros fusibles.

| Situation | Convertisseur le plus chaud | Fusible moteur le plus chaud | Marge |
|---|---|---|---|
| Un bouchon pas serré du tout | **154 °C** | **156 °C** | −54 °C |
| Un moteur bloqué à 20 A | 85 °C | **149 °C** | −24 °C |
| Jeu d'air de 0,3 mm sous un convertisseur | **116 à 118 °C** | 112 à 119 °C | −16 à −18 °C |
| Pad oublié sous Q1, Q2 et F1 | 83 °C | 114 °C, et F1 à **128 °C** | −3 °C |
| Un bouchon mal serré | **102 °C** | 119 °C | −2 °C |
| Jeu d'air de 0,1 mm sous un convertisseur | 97 à 98 °C | 106 à 112 °C | +2 à +3 °C |
| Deux moteurs d'une même branche à 13 A | 84 °C | 121 °C | +4 °C |
| ESC à 8 % de pertes au lieu de 4 % | 94 °C | 114 °C | +6 °C |
| Eau à 40 °C | 93 °C | 115 °C | +7 °C |
| Un moteur à 13 A | 83 °C | 116 °C | +10 °C |
| Eau à 35 °C | 88 °C | 110 °C | +12 °C |
| Bouchons à moitié couverts | 85 °C | 107 °C | +15 °C |
| **Tout va bien** | 83 °C | 105 °C | +17 °C |

Deux moteurs bloqués sur la même branche seraient pires encore : 175 °C sous leurs fusibles.

## En usage normal

| Situation | Convertisseur le plus chaud | Fusible moteur le plus chaud | Marge |
|---|---|---|---|
| Un moteur bloqué à 20 A | 68 °C | **130 °C** | −5 °C |
| Un bouchon pas serré du tout | 95 °C | 90 °C | +5 °C |
| Jeu d'air de 0,3 mm sous un convertisseur | 81 °C | 73 °C | +19 °C |
| Eau à 40 °C | 69 °C | 74 °C | +32 °C |

## Deux problèmes en même temps, à 22 A

| Situation | Convertisseur le plus chaud | Marge |
|---|---|---|
| Eau à 35 °C et un bouchon mal serré | **107 °C** | −7 °C |
| Eau à 35 °C et jeu d'air de 0,1 mm | **103 °C** | −3 °C |

## Combien de temps pour réagir ?

| Panne | Départ | Temps avant la limite |
|---|---|---|
| Moteur bloqué à 20 A | carte chaude, à 22 A | **12 s** (125 °C sous le fusible) |
| Moteur bloqué à 20 A | carte en usage normal | 4 min 30 |
| Un bouchon pas serré, à 22 A | tout à 30 °C | 11 min (100 °C sur les convertisseurs) |
| Jeu d'air de 0,3 mm, à 22 A | tout à 30 °C | 13 min |

## Ce qu'on propose

1. **Logiciel, moteur bloqué :** couper un moteur qui dépasse 15 A pendant plus de 2 secondes, et tout de suite au-dessus de 20 A. L'INA228 de chaque moteur le permet.
2. **Logiciel, répartition :** éviter de pousser à 13 A les deux moteurs d'une même branche pendant longtemps. Les branches sont les moteurs 1 et 2, 3 et 4, 5 et 6.
3. **Méca, plaque :** serrer les deux côtés à chaque remontage, et le noter dans la liste de contrôle avant plongée.
4. **Méca, pads :** vérifier l'empreinte du convertisseur sur le pad après un premier serrage. Un vide de 0,3 mm suffit à dépasser la limite.

Si un convertisseur chauffe trop, il se coupe tout seul, puis redémarre quand il a refroidi d'environ 13 °C (datasheet OmniOn). Le ROV perdrait alors deux moteurs par moments.

## Méthode

1. Modèle complet de l'étape 12, avec un courant différent pour chaque moteur et un pad différent pour chaque convertisseur.
2. Le courant total reste à 22 A : si un moteur en prend plus, les autres en prennent moins.
3. Jeu d'air : couche d'air ajoutée au pad sur toute la surface d'un convertisseur.
4. Bouchon mal serré : résistance de contact dix fois plus grande. Pas serré : aucun contact.
5. Les temps viennent du modèle de l'étape 13, par pas de 2 s pour le moteur bloqué.

## Contrôles

- La référence redonne les étapes 10 et 12 : 83,1 °C sur les convertisseurs, 93,3 °C sur Q1.
- Le calcul dans le temps, laissé assez longtemps, rejoint le calcul à l'équilibre : 152,4 °C après une heure pour 153,5 (bouchon), 117,5 °C dans les deux cas (jeu d'air).
- Bilan d'énergie respecté à chaque pas.

## Hypothèses

- Le courant d'un moteur bloqué n'est pas connu. 20 A est le seuil d'arrêt prévu jusqu'ici. Le document du couple propulseur et ESC donne 24,5 A en crête : ce serait pire.
- Chaleur des ESC répartie sur toute la plaque. L'ESC d'un moteur bloqué chauffe plus que les autres : non calculé.
- Eau immobile, ESC à 4 % de pertes sauf indication.

## Limites

- Au-dessus de 150 °C, les valeurs sont indicatives : elles disent que ça casse, pas à quelle température.
- La masse du fusible n'est pas comptée. Le vrai temps de montée est donc un peu plus long.
- Un fusible chaud fond plus tôt. On ne sait pas quand il s'ouvrirait ici.
- Pannes électriques (convertisseur en panne, câble coupé) : voir les étapes 03 à 06.

## Fichiers

- `entrees/pannes.py` : les 28 cas à l'équilibre (environ 30 s)
- `entrees/delais.py` : les temps avant la limite
- `entrees/caisson.py`, `refroidissement.py`, `carte_thermique.py`, `temps.py`, `bouchon_elmer.py` : modèles précédents, avec un courant par moteur et un pad par convertisseur
- `donnees/pannes.csv` : toutes les températures en °C
- `donnees/delai_*.csv` : montées en température
- `donnees/cartes_2mm.npz` : cartes de température, dans le même ordre que `pannes.csv`
