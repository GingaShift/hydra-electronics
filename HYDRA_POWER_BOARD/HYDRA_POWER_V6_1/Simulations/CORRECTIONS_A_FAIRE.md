# Corrections trouvées par les simulations

**Mise à jour du 1er janvier 2027 : les corrections 1, 2, 3, 4, 5 et 7 sont appliquées dans la Power Board V6.2** (`../../HYDRA_POWER_V6_2/`). Les corrections 6 et 8, optionnelles, ne le sont pas. **Ne pas commander le PCB V6.1.**

| N° | Étape | Correction | Statut |
|---|---|---|---|
| 1 | 04 | Ajouter D4, Zener 12 V (MMSZ5242BT1G), entre la grille (HG, cathode) et la source (COMMON, anode) de Q1 | appliquée dans la V6.2, simulée |
| 2 | 04 | Ajouter 100 kΩ en parallèle avec C5 : après une surintensité ou un court-circuit, la carte reste coupée jusqu'à la remise du 48 V | **décidée par Eden le 31/12/2026**, appliquée dans la V6.2 |
| 3 | 05 | Ajouter un amortisseur entre 48V_F et GND : 3 × 2,2 µF 100 V X7R 1210 en parallèle, en série avec 10 Ω (résistance prévue pour les impulsions) | appliquée dans la V6.2, simulée |
| 4 | 05 | Ajouter une diode BAV21W-7-F en série avec R2, anode du côté 48V_F | appliquée dans la V6.2, simulée |
| 5 | 05 | Ajouter une diode Schottky entre 48V_PROT (cathode) et GND, recommandée par TI | appliquée dans la V6.2 : VS-30BQ100-M3/9AT. Câbles de J8 et J9 courts et torsadés en plus |
| 6 | 06 | Prévoir un emplacement de TVS par branche 12 V, à monter seulement si la mesure au banc dépasse 16 V | non appliquée : pas de place sur la branche A. Si la mesure dépasse 16 V, la mettre côté ESC |
| 7 | 14 | Passer C6 de 47 à 22 nF, 100 V (KEMET C1206C223K1RACTU, même empreinte) : démarrage deux fois plus court, moins d'énergie dans Q1 en cas de défaut | appliquée dans la V6.2, simulée |
| 8 | 10 | Remplacer les LED témoins par une LED verte 0805 prévue pour 100 °C ou plus : à 22 A en continu, six LED sur sept dépassent 85 °C | non appliquée : aucune LED verte 0805 trouvée avec une datasheet officielle à 100 °C |

À prévoir avec la méca :

- Plaque froide sur les trois convertisseurs, obligatoire (étape 09). Proposition : aluminium 6061-T6, 300 × 80 × 8 mm, serrée sur les deux bouchons (étape 11).
- Pad thermique isolant de 43 × 22 × 2 mm sous Q1, Q2 et F1, relié à la plaque par une équerre (étape 11). Place à vérifier en CAO.
- ESC, TRACO et Raspberry Pi fixés sur la plaque avec un pad isolant, pas laissés dans l'air (étape 12). Fixation sur le bouchon à 18 trous à vérifier en CAO.
- Contrôler le serrage de la plaque sur les deux bouchons et le contact de chaque pad à chaque remontage : 0,3 mm de vide suffit à dépasser la limite (étape 15).
- Avant une épreuve, en usage normal et température stabilisée : l'INA228 le plus chaud doit rester à moins de 45 °C au-dessus de l'eau. Sinon, revoir le serrage (étape 16).
- Optionnel : un petit ventilateur dans le caisson pour brasser l'air autour des fusibles moteurs. Il ferait gagner environ 20 °C à 20,5 A (étape 17, efficacité supposée).

À mesurer au banc :

L'ordre complet et les valeurs attendues sont dans `17_Bilan_general/README.md`.


- Seuil réel de surintensité, entre 24,6 et 35 A (étape 06).
- Délai de démarrage des deux TRACO : au moins 22 ms (étape 02).
- Tension grille-source de Q1 pendant une accélération : moins de 15 V (étape 04).
- Entrée à l'envers à courant limité : TP2 reste à 0 V et R2 reste froide (étape 05).
- Tension du 12 V pendant l'arrêt d'un moteur, par paliers de vitesse (étape 06).
- Seuil de court-circuit au démarrage, avec un courant limité (étape 04).
- Avant chaque premier branchement, carte hors tension : résistance entre 48V_PROT et GND à l'ohmmètre, pour repérer un défaut partiel (étape 14).

Règles pour le logiciel de la Main Board (étape 06) :

- Courant total mesuré par U10 limité à 22 A jusqu'à une eau à 24 °C, puis 0,25 A de moins par degré (étape 16, proposition). **Avant les mesures thermiques au banc : 18 A au maximum, eau à 30 °C ou moins (étape 17).**
- 13 A par moteur au maximum, 10 A environ quand les six poussent ensemble avec les auxiliaires à fond.
- Rampe d'au moins 100 ms, passage par zéro avant une inversion.
- ARM bas tant que le 48 V n'est pas établi (étape 02), et dès que les moteurs ne servent pas : 18 W de chaleur en moins (étape 08).
- ARM bas dès que le ROV sort de l'eau (profondeur du BAR30), et lecture de la température interne des sept INA228 (étape 13). Seuils proposés : alerte à 100 °C, ARM bas à 110 °C sur un des sept (étape 16).
- Couper un moteur qui dépasse 15 A pendant plus de 2 s, et tout de suite au-dessus de 20 A. Éviter de garder à 13 A les deux moteurs d'une même branche (étape 15, proposition).
