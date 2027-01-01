# 09. Carte à l'équilibre : où sont les points chauds ?

**Résultat : une plaque froide est obligatoire.** Au maximum (22 A), sans plaque, la carte atteindrait environ 214 °C. Avec les trois convertisseurs fixés sur une plaque froide, elle descend à 102 °C.

**Il reste un point chaud : l'entrée 48 V** (F1, Q1, Q2, R1), vers 100 °C au maximum. La plaque ne touche que les convertisseurs, donc elle refroidit mal cette zone. Un premier essai avec un pad thermique sous Q1 et Q2, relié à la plaque, ramène Q1 et Q2 vers 56 °C. Il sera étudié à l'étape 11.

C'est une simulation, pas une mesure. **L'air du caisson et la plaque sont supposés à 40 °C.** Leur vraie température viendra de l'étape 12 : si elle vaut 50 °C, il suffit d'ajouter 10 °C partout.

![Températures](figures/09_carte_equilibre.png)

## Résultats, avec 40 °C autour

| Régime | Sans plaque, point le plus chaud | Avec plaque, point le plus chaud | Q1 avec plaque |
|---|---|---|---|
| Désarmé | 59 °C | 43 °C | 42 °C |
| Armé, moteurs arrêtés | 134 °C | 47 °C | 45 °C |
| Usage normal | 151 °C | 56 °C | 56 °C |
| Maximum (22 A) | 214 °C | 102 °C | 100 °C |

Avec la plaque, les convertisseurs restent à 54 °C dans ce modèle. OmniOn demande moins de 100 °C au point de référence.

## Ce qu'il faut comprendre

1. **La chaleur sort surtout par les convertisseurs.** Avec la plaque, 40 W sur 48 W passent par elle, dont une partie vient de la carte en remontant par les broches.
2. **Sans plaque, même les moteurs arrêtés posent problème** (134 °C), car les convertisseurs chauffent à vide.
3. **L'entrée 48 V est petite et loin de la plaque.** F1, Q1, Q2 et R1 dégagent seulement 4 W à eux quatre, mais sur une petite zone.
4. **Le cuivre épais est utile.** Avec du cuivre deux fois plus fin, le point chaud gagne 19 °C. Garder 70 µm à l'extérieur et 35 µm à l'intérieur.
5. **Les vias jouent peu ici** (2 °C), car rien ne refroidit la face du dessous plus que l'autre. Ils deviendront importants avec un pad sous la carte.

## Ce qui pourrait changer le résultat (maximum, avec plaque)

| Hypothèse modifiée | Q1 | Point le plus chaud |
|---|---|---|
| Référence (calcul au pas de 1 mm) | 103 °C | 105 °C |
| Moins d'échange avec l'air, 5 W/m²K | 114 °C | 116 °C |
| Plus d'échange avec l'air, 12 W/m²K | 93 °C | 96 °C |
| Meilleur contact du convertisseur, 0,5 K/W | 100 °C | 102 °C |
| Moins bon contact, 2 K/W | 108 °C | 111 °C |
| Cuivre deux fois plus fin | 118 °C | 124 °C |

Sans plaque, le maximum va de 184 à 260 °C selon l'échange avec l'air. La conclusion ne change pas.

## Premier essai du pad sous Q1 et Q2

Zone de 36 × 18 mm sous la carte, pad de 3 W/m·K, reliée à une plaque à 40 °C, au maximum :

| | Q1 | F1 | Point le plus chaud |
|---|---|---|---|
| Sans pad | 103 °C | 103 °C | 105 °C |
| Pad de 2 mm | 56 °C | 67 °C | 76 °C |
| Pad de 4 mm | 60 °C | 70 °C | 76 °C |

Le pad doit isoler électriquement : le cuivre sous Q1 et Q2 est au 48 V. Il faut aussi de la place sous la carte. Voir l'étape 11.

## Méthode

1. Géométrie réelle du PCB V6.1 : les quatre couches de cuivre avec leurs découpes, les vias, les broches et le FR4. Deux cuivres de réseaux différents ne sont jamais reliés, sauf par le FR4.
2. Pertes de l'étape 08 posées sur les pastilles. Pertes du cuivre réparties d'après le calcul résistif existant.
3. Différences finies en trois dimensions, au pas de 0,5 mm (308 000 points).

**KiPI et padne ne sont pas utilisés ici.** Le plan prévoyait KiPI avec un recoupement par SPIKE. Ce calcul est fait avec un solveur maison, car les outils n'étaient pas encore installés. L'étape 07 a ensuite confirmé les pertes du cuivre avec KiPI et padne.

## Contrôles

- Énergie : 48,2 W entrent, 48,2 W sortent.
- Maillage : entre 1 mm et 0,5 mm, les composants changent de 5 °C au plus.
- Cas à solution connue (carte entièrement cuivrée, chauffée sur un bord) : écart de 0,7 à 2,1 % avec la formule.
- Calcul à la main sans plaque : environ 140 °C d'échauffement moyen, contre 132 °C pour la carte et 174 °C pour les convertisseurs.

Ces contrôles valident le calcul. Ils ne remplacent pas une mesure.

## Hypothèses

- Air et plaque à 40 °C. Échange de 8 W/m²K sur les deux faces, rayonnement compris.
- Convertisseur vers plaque : 1 K/W, pad compris. Convertisseur vers air : 35 K/W. Broches en cuivre de 4 mm de long.
- FR4 : 0,3 W/m·K en épaisseur, 0,8 dans le plan. Cuivre : 385 W/m·K.
- Les câbles, qui évacuent un peu de chaleur, sont ignorés. C'est prudent.

## Limites

- Les valeurs sont celles des pastilles, pas du cœur des composants. Le cœur est traité à l'étape 10.
- Les pertes de Q1, de Q2 et du cuivre augmentent quand ils chauffent. Ce bouclage n'est pas compté, donc le point chaud réel peut être un peu plus haut.
- Au-dessus de 150 °C environ, les chiffres n'ont qu'un sens : la carte ne survivrait pas.
- L'étape 14 suppose le boîtier de Q1 à 60 °C. Sans pad, il serait vers 100 °C après un fonctionnement au maximum : c'est la colonne « 100 °C » de son tableau qui compte alors.

## Fichiers

- `entrees/carte_thermique.py` : calcul complet, à lancer sur le fichier `.kicad_pcb`
- `donnees/cartes_completes_0.5mm.npz` : températures des quatre couches, pour les huit cas (format numpy)
- `donnees/carte_*.csv` : dessus et dessous au pas de 1 mm, usage normal et maximum
- `donnees/echauffement_par_composant.csv`, `sensibilites_regime_maximum.csv`, `controle_du_maillage.csv`
- `donnees/cartes_page_2mm.csv` : cartes utilisées par la page animée

Dans les fichiers, sauf `cartes_page_2mm.csv`, les valeurs sont des échauffements : ajouter la température ambiante.
