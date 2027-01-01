# 00. Hypothèses d'entrée et premiers contrôles

Calculs à la main et mesure sur le modèle 3D, avant les simulations. Rien n'est mesuré au banc.

## Données fournies par Eden (31/12/2026)

| Donnée | Valeur | Statut |
|---|---|---|
| Câble 48 V | 50 m (100 m aller-retour), cuivre 8 AWG, 8,37 mm² | Section à confirmer |
| Résistance de boucle | 0,21 Ω | Recalculée : 0,206 Ω, cohérent |
| Inductance de boucle | 50 µH | Supposée |
| Tube | Acrylique (PMMA), 300 mm, diamètre intérieur 101,6 mm, extérieur 114,3 mm | Caisson envisagé |
| Bouchons | Aluminium 6061-T6, 10 mm | Hypothèse, conforme à la liste d'achat méca |
| Fluides | Air à l'intérieur, eau douce à 20 °C, cas défavorable à 30 °C | Hypothèse |
| Sources de chaleur internes | Power Board, 2 TRACO, Main Board, Raspberry Pi, ESC | Provisoire, à confirmer par la méca |

L'ancienne fourchette de 65 à 80 W dans le caisson ne compte pas tout cela : elle sera recalculée à l'étape 08.

## Contradiction à trancher : le câble

| Source | Câble |
|---|---|
| Eden, 31/12/2026 | 50 m, 8 AWG |
| Récapitulatif technique méca | 20 m, 10 AWG (Ancor 10/2, touret de 30,5 m) |
| Schéma SID | 2 x 12 AWG |

## Tension à l'entrée de la carte (source à 48,0 V, connecteurs non comptés)

Coupure basse du LM74930 avec R3 = 100 k et R4 = 1,5 k : 37,2 V typique, 38,8 V au pire (tolérance de la puce seule).
Le seuil de 40,6 V, cité auparavant comme coupure, est en réalité celui de la **remise en route**.

| Câble de 50 m | Courant | Tension carte | Marge typique | Marge au pire | Pertes câble |
|---|---|---|---|---|---|
| 8 AWG (0,21 Ω) | 25 A | 42,8 V | 5,5 V | 4,0 V | 131 W |
| 8 AWG (0,21 Ω) | 30 A | 41,7 V | 4,5 V | 2,9 V | 189 W |
| 10 AWG (0,33 Ω) | 25 A | 39,8 V | 2,6 V | 1,0 V | 205 W |
| 10 AWG (0,33 Ω) | 30 A | 38,2 V | 1,0 V | -0,6 V | 295 W |

Conclusion : 8 AWG convient en régime établi sur 50 m, 10 AWG est trop juste. Les transitoires restent à simuler (étape 06).

## Encombrement

Section de la carte V6.1 avec ses composants, sur le modèle 3D : plus petit cercle englobant de 86,0 mm, contre 101,6 mm. Longueur avec les connecteurs : 239 mm sur 300 mm, sans les câbles.
Non inclus : plaque froide, rails, flasques, câbles, TRACO, ESC et autres cartes. L'ensemble reste à vérifier en CAO.

## Ordre de grandeur thermique

Sans pont métallique, la chaleur doit traverser l'air du caisson puis la paroi. Échange intérieur supposé : 6 à 12 W/m²K, rayonnement compris. Conductivité de l'acrylique supposée : 0,19 W/mK.
Résistance totale air vers eau : environ 1,0 à 1,8 K/W. Avec 65 à 80 W et une eau à 20 °C, l'air monterait entre 84 et 161 °C.
Conclusion : refroidir par l'air seul n'est pas viable. Il faut un chemin métallique vers les bouchons, à dimensionner aux étapes 11 et 12.
