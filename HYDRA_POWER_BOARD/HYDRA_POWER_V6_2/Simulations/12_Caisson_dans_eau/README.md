# 12. Le caisson complet dans l'eau : la chaleur sort-elle ?

**Oui, avec le montage de l'étape 11 :** au maximum (22 A) dans une eau à 30 °C, les convertisseurs restent à 83 °C pour 100 °C permis. 104 W sur 119 sortent par les deux bouchons, 15 W par le tube.

**Condition importante :** les ESC et les TRACO doivent être fixés sur la plaque. Laissés dans l'air, ils le portent à 109 °C au maximum, et à 67 °C en usage normal. Le TRACO 12 V est prévu pour 75 °C.

**À surveiller :** même avec le bon montage, l'air atteint 57 °C au maximum dans une eau à 30 °C. Le Raspberry Pi 4 est prévu pour 50 °C.

C'est une simulation à l'équilibre, pas une mesure.

![Caisson dans l'eau](figures/12_caisson_dans_leau.png)

## Températures du montage proposé

| Élément | Normal, eau 20 °C | Normal, eau 30 °C | Maximum, eau 20 °C | Maximum, eau 30 °C |
|---|---|---|---|---|
| Bouchons | 26 °C | 36 °C | 30 °C | 40 °C |
| Air du caisson | 34 °C | 44 °C | 47 °C | 57 °C |
| Convertisseurs (100 °C permis) | 48 °C | 58 °C | 73 °C | 83 °C |
| Q1 | 47 °C | 57 °C | 84 °C | 94 °C |
| Point le plus chaud de la carte | 54 °C | 64 °C | 96 °C | 106 °C |

Au maximum, le point le plus chaud est à côté du fusible F16 (moteur 6), près des connecteurs des moteurs.

**L'hypothèse des étapes 09 et 11 est vérifiée :** les bouchons sont bien à 40 °C dans une eau à 30 °C. L'air est plus chaud que prévu (57 °C au lieu de 40), ce qui ajoute 2 °C à Q1 et 6 °C au point le plus chaud. Les convertisseurs ne changent pas.

## Ce que la méca doit retenir

1. **Relier la plaque aux deux bouchons.** Avec un seul, les convertisseurs montent à 154 °C. Sans aucune liaison, le calcul dépasse 400 °C : la carte serait détruite avant.
2. **Fixer les ESC, les TRACO et le Raspberry Pi sur la plaque**, avec un pad thermique isolant.
3. **Garder le tube en acrylique.** Un tube en aluminium ne fait gagner que 1 °C sur les convertisseurs et 3 °C sur l'air.
4. **Ne pas couvrir la face extérieure des bouchons.** S'ils sont encombrés de moitié tous les deux, on perd 2 °C seulement, mais il faut que l'eau circule.
5. **Vérifier la fixation sur le bouchon percé de 18 trous.** La place pour visser un appui de 80 × 20 mm reste à confirmer en CAO.

## Ce qui pourrait changer le résultat (maximum, eau à 30 °C)

| Hypothèse modifiée | Bouchons | Air | Convertisseurs | Q1 | Point le plus chaud |
|---|---|---|---|---|---|
| Référence | 40 °C | 57 °C | 83 °C | 94 °C | 106 °C |
| Tube en aluminium | 40 °C | 54 °C | 82 °C | 93 °C | 104 °C |
| Un bouchon à moitié encombré | 42 °C | 57 °C | 84 °C | 95 °C | 107 °C |
| Les deux à moitié encombrés | 42 °C | 58 °C | 85 °C | 96 °C | 108 °C |
| Bouchons de 6 mm au lieu de 10 | 41 °C | 57 °C | 84 °C | 95 °C | 107 °C |
| Eau en mouvement, 1500 W/m²K | 35 °C | 54 °C | 79 °C | 90 °C | 103 °C |
| Échange avec l'eau réduit, 250 W/m²K | 46 °C | 60 °C | 89 °C | 99 °C | 110 °C |
| Serrage des bouchons, 0,3 K/W | 40 °C | 61 °C | 92 °C | 102 °C | 113 °C |
| Moins d'échange avec l'air, 5 W/m²K | 40 °C | 59 °C | 86 °C | 98 °C | 117 °C |
| Plus d'échange avec l'air, 12 W/m²K | 40 °C | 55 °C | 81 °C | 90 °C | 99 °C |
| Sans pad sous Q1, Q2 et F1 | 40 °C | 58 °C | 83 °C | 130 °C | 133 °C |
| ESC et TRACO dans l'air | 37 °C | 109 °C | 71 °C | 91 °C | 123 °C |
| Un seul bouchon relié | 45 et 31 °C | 84 °C | 154 °C | 128 °C | 160 °C |

Le serrage de la plaque sur les bouchons compte plus que l'eau elle-même.

## Méthode

1. La carte et la plaque viennent de l'étape 11, avec les pertes de l'étape 08.
2. Chaque bouchon est un disque d'aluminium de 10 mm calculé en 3D avec Elmer. La plaque s'appuie dessus sur 80 × 20 mm. Résistance obtenue : 0,22 K/W pour un échange de 400 W/m²K avec l'eau.
3. L'air du caisson a une seule température. Il échange avec la carte, la plaque, les bouchons et le tube (8 W/m²K, rayonnement compris).
4. Le tube est en acrylique de 6,35 mm (0,19 W/m·K).
5. L'échange avec une eau immobile est calculé par la corrélation de Churchill et Chu : environ 500 W/m²K sur les bouchons et 240 sur le tube au maximum.
6. Toutes les températures sont calculées ensemble, à l'équilibre.

## Contrôles

- **Énergie :** 118,9 W entrent, 118,9 W sortent. En usage normal, 59,9 W et 59,9 W.
- **Deux résolutions différentes** du même modèle donnent les mêmes températures à 0,01 °C près.
- **Bouchon :** le calcul 3D ajoute environ 0,07 K/W à la formule simple, parce que la chaleur doit s'étaler depuis l'appui.

## Hypothèses

- Contenu du caisson donné par Eden, à confirmer par la méca. Les 71 W des autres équipements sont répartis uniformément sur la plaque.
- Pertes des ESC : 4 % (hypothèse).
- Eau immobile, sans courant : c'est le cas défavorable.
- Bouchons lisses, sans les trous ni les passe-câbles. Le cas « à moitié encombré » en donne une idée.

## Limites

- Une seule température d'air : la vraie est plus haute en haut du caisson et près des composants.
- L'échange avec l'eau est calculé pour une eau vers 30 °C. À 20 °C, il est un peu plus faible ; le cas à 250 W/m²K couvre cet écart.
- Pertes supposées fixes. Q1, Q2 et le cuivre chauffent un peu plus quand ils sont chauds.
- Les cas au-dessus de 150 °C sont indicatifs : ils disent que le montage ne convient pas, pas la vraie température.
- L'étape 13 dira combien de temps il faut pour atteindre ces températures, et ce qui se passe hors de l'eau.

## Sources

- [Datasheet du Raspberry Pi 4](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-datasheet.pdf) : 0 à 50 °C ambiants recommandés
- Datasheet TRACO TEP 150WI : fonctionnement de −40 à +75 °C, boîtier à 100 °C au plus

## Fichiers

- `entrees/caisson.py` : modèle complet, à lancer sur le fichier `.kicad_pcb`
- `entrees/bouchon_elmer.py` : bouchon en 3D (Elmer 9.0) et échange avec l'eau
- `entrees/refroidissement.py`, `entrees/carte_thermique.py` : modèles des étapes 11 et 09
- `donnees/cas_echauffements_au_dessus_de_leau.csv` : les 18 cas ; ajouter la température de l'eau
- `donnees/resistance_bouchon.csv` : résistance du bouchon selon l'échange avec l'eau
- `donnees/cartes_2mm.npz` : cartes de température (format numpy)
