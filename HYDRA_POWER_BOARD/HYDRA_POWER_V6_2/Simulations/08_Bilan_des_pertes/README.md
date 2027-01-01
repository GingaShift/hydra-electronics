# 08. Bilan des pertes : d'où vient la chaleur ?

**Résultat : environ 60 W restent dans le caisson en usage normal, et environ 119 W au maximum.** L'ancienne fourchette de 65 à 80 W ne comptait pas tous les équipements. Ces chiffres seront la base de toutes les simulations thermiques.

C'est un calcul à partir des datasheets, pas une mesure.

![Pertes](figures/08_pertes.png)

## Les quatre régimes

| Régime | Courant d'entrée | Power Board | Autres équipements | Total dans le caisson |
|---|---|---|---|---|
| Désarmé (ARM bas) | 0,4 A | 5 W | 12 W | 17 W |
| Armé, moteurs arrêtés | 0,7 A | 23 W | 12 W | 35 W |
| Usage normal (5 A par moteur) | 9,7 A | 28 W | 32 W | 60 W |
| Maximum (22 A, 9,8 A par moteur) | 21,8 A | 48 W | 71 W | 119 W |

Selon les pertes des ESC (2 à 8 %), le total va de 53 à 74 W en usage normal, et de 105 à 147 W au maximum.

## Les plus gros postes, au maximum

| Source | Chaleur | Origine |
|---|---|---|
| Trois convertisseurs OmniOn | 36 W, soit 12 W chacun | Courbe de la datasheet, à 48 V |
| Six ESC | 28 W | **Hypothèse** : 4 % de leur puissance |
| Raspberry Pi, Main Board, Navigator, caméras | 20 W | Bilan de puissance de l'équipe, arrondi |
| TRACO 12 V | 20 W | Rendement de 88 % à pleine charge |
| Fusibles, shunts, cuivre, connecteurs | 10 W environ | Résistances des datasheets, étape résistive du cuivre |
| TRACO 5 V | 2 W | Rendement de 90 %, à demi-charge |
| Q1 et Q2 | 1,1 W chacun (1,9 W au pire) | Étape 03 |

## Ce qu'on en retient

1. **Désarmer les moteurs économise 18 W.** Les convertisseurs chauffent même sans courant (7,4 W chacun). La Main Board devrait mettre ARM bas dès que les moteurs ne servent pas, surtout hors de l'eau.
2. **La Power Board n'est pas la première source.** Au maximum, 60 % de la chaleur vient des autres équipements. Les ESC et le TRACO 12 V ont aussi besoin d'un chemin de refroidissement.
3. **Sortir les ESC ou les TRACO du caisson** réduirait beaucoup le problème. À discuter avec la méca.

## Hypothèses à confirmer

- **ESC :** Blue Robotics indique ne pas avoir de données de pertes. Les 4 % sont notre hypothèse, à mesurer.
- **Usage normal :** 5 A par moteur, 40 W d'auxiliaires 12 V et 10 W sur le 5 V. À remplacer par un vrai profil de mission.
- **Maximum :** 150 W sur le 12 V auxiliaire et 20 W sur le 5 V. C'est volontairement sévère.
- Contenu du caisson : tous les équipements, à confirmer par la méca. Moteurs, servos et éclairage sont dehors.
- Fusibles : résistance à froid augmentée de 30 % pour tenir compte de l'échauffement (hypothèse).
- Connecteurs : 0,3 mΩ par contact pour le XT90 et 0,5 mΩ pour les XT60 (hypothèses).
- MOSFET : 2,35 mΩ, valeur typique à 60 °C.
- Cuivre : l'étape 07 donne 2,1 à 3,2 W au maximum, contre 2,5 W ici. L'effet sur le total est inférieur à 1 W, donc le bilan n'est pas refait.

## Fichiers

- `entrees/bilan_pertes.py` : le calcul complet, modifiable
- `donnees/pertes_par_composant_W.csv` : chaque source, pour les quatre régimes
- `donnees/bilan_par_regime.csv` : totaux et effet de l'hypothèse sur les ESC
- `donnees/pertes_convertisseur_datasheet_48V.csv` : points lus sur la figure 2 de la datasheet OmniOn (à 0,3 W près environ)

## Sources

- Datasheets OmniOn QSDW050A0B, TRACO TEP 150WI et TEQ 40WIR, Eaton 1025HC, Littelfuse 451/453
- [Blue Robotics, chaleur du Basic ESC](https://discuss.bluerobotics.com/t/heat-dissipation-by-basic-esc-at-12v-16a/12438)
