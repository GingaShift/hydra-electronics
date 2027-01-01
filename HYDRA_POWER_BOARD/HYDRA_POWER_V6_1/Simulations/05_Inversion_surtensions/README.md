# 05. Inversion de polarité et surtensions : la carte survit-elle ?

**Résultat : la carte reste à 0 V quand le 48 V arrive à l'envers, et elle se protège bien d'une surtension. Mais la puce LM74930 dépasse ses limites dans deux situations, et R2 brûlerait.** Deux ajouts à l'entrée corrigent les cas réalistes.

![Inversion et surtensions](figures/05_inversion_surtensions.png)

## Résultats

| Situation | V6.1 | Avec les corrections 3 et 4 | Limite |
|---|---|---|---|
| 48 V à l'envers, câble de 50 m : broche A de la puce | **−68,6 V** | −52,0 V | −65 V |
| 56 V à l'envers : broche A | **−68,7 V** | −60,7 V | −65 V |
| 48 V à l'envers : tension de la carte après Q2 | 0 V | 0 V | |
| 48 V à l'envers : puissance dans R2 (boîtier 1206) | **2,2 W en continu** | 0 W | 0,25 W |
| Court-circuit en surface (50 µH), carte en marche : tension entre C et A | **101 V** | 53 V | 85 V |
| Court-circuit à 5 µH de la carte : tension entre C et A | **101 V** | 84 V | 85 V |
| Court-circuit à 2 µH ou moins de la carte | **101 V** | **101 V** | 85 V |
| L'alimentation monte à 60, 65 ou 75 V : tension de la carte | 58 V au maximum | non resimulé | 70 V (puce) |
| Branchement normal à chaud : pic à l'entrée | 69 V | 52 V | 100 V (Q1, C1) |

## Pourquoi

- **À l'envers :** le câble et C1 (100 nF) forment un circuit qui oscille. La tension dépasse 48 V et n'est arrêtée que par les TVS, vers −69 V. C'est trop tard pour la puce.
- **R2 :** D2 conduit dans ce sens. R2 reçoit alors presque tout le 48 V : 48² / 1000 = 2,3 W, pour un composant prévu pour 0,25 W.
- **Câble en court-circuit :** Q2 bloque bien le retour du courant. Mais au moment où il coupe, l'entrée part en négatif alors que la carte est encore à 48 V. L'écart entre les deux atteint 101 V.

## Corrections proposées

- **Correction 3, amortisseur :** entre 48V_F et GND, trois condensateurs de 2,2 µF 100 V X7R 1210 en parallèle (TDK C3225X7R2A225K230AB), en série avec une résistance de 10 Ω.
  - La simulation utilise 3,3 µF, car un condensateur céramique perd une partie de sa valeur sous 48 V. La perte exacte est à lire sur la courbe TDK. Le résultat reste bon entre 2,2 et 4,4 µF.
  - La résistance reçoit plus de 200 W pendant quelques dizaines de microsecondes au pire. Il faut un modèle prévu pour les impulsions, référence à choisir en vérifiant sa courbe.
- **Correction 4, diode :** une BAV21W-7-F (Diodes Incorporated, 200 V, SOD-123) en série avec R2, anode du côté 48V_F. Elle empêche le courant inverse dans R2 et D2.

L'amortisseur ne change pas la réaction au court-circuit de l'étape 04 : pic d'entrée de 74 V, courant maximal de 39 A au lieu de 36 A.

## Ce qui reste hors limite

1. **Court-circuit franc du câble tout près du caisson** (2 µH ou moins, soit environ 2 m de câble avec l'hypothèse de 1 µH par mètre). La puce et Q2 peuvent être endommagés, même avec l'amortisseur. Dans ce cas, inspecter la carte avant de la réutiliser.
2. **Inversion juste après une coupure**, avec les condensateurs encore chargés : 100 V entre C et A. Règle : attendre que les LED de la carte soient éteintes avant de rebrancher.
3. **Inversion au banc avec un câble très court** (1 µH) : −66 V même avec la correction. Règle : limiter le courant à 0,1 A et monter la tension progressivement, sans branchement brusque.

## Sortie auxiliaire 48 V (fils vers les TRACO)

Un court-circuit au bout de ces fils peut faire passer la carte en négatif pendant quelques microsecondes. La puce accepte −1 V. Avec 1 µH de fil, le calcul donne −1 à −14 V sans diode et −0,7 à −5 V avec une diode Schottky.
Le fusible F8 (5 A) n'est pas simulé. L'énergie calculée (6 à 14 A²s) dépasse son seuil de fusion (5,6 A²s), donc il fondrait à peu près au même moment et changerait ce résultat. **Ce point est indicatif.** TI recommande cette Schottky dans la datasheet (section 8.4.1). Elle est donc proposée comme correction 5, à dimensionner. Garder ces fils courts et torsadés.

## Méthode et limites

- ngspice, câble de 50 m (0,21 Ω, 50 µH), modèle du MOSFET de l'étape 01, TVS D1 et D3, C1, R2, C3, D2, condensateurs de la carte.
- La puce est remplacée par un modèle de comportement tiré de sa datasheet. Ses protections internes ne sont pas représentées.
- Coupure de Q2 : 0,95 µs après l'inversion du courant (maximum de la datasheet). Coupure en surtension : 59,4 V, délai de 5,5 µs.
- Les TVS sont au milieu de leur tolérance (67,8 V). Leur tolérance va de 64,4 à 71,2 V.
- Le retour d'énergie des moteurs passe par les ESC et le 12 V : il est traité à l'étape 06.
- **Rien n'a été mesuré.** Au banc : vérifier l'inversion à courant limité, puis la tension d'entrée à l'oscilloscope pendant un branchement.

## Fichiers

- `entrees/*.cir` : circuits ngspice, V6.1 et version corrigée
- `donnees/resume_*.csv` : tableaux des résultats
- `donnees/court_circuit_du_cable.csv`, `donnees/court_circuit_sortie_auxiliaire.csv` : balayages
- `donnees/inversion_*.csv`, `donnees/branchement_*.csv`, `donnees/surtension_65V.csv` : courbes
