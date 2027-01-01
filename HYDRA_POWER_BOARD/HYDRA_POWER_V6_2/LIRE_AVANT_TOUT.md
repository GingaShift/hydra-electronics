# HYDRA • Power Board V6.2

V6.1 corrigée après les 17 simulations. Ouvrir `HYDRA_POWER_V6_2/HYDRA_POWER_V6_2.kicad_pro` dans KiCad 10. La V6.1 n'est plus dans ce dossier : elle reste dans [l'historique du dépôt](https://github.com/GingaShift/hydra-electronics/tree/0f3f12323899938f0436decf9a373b547bf4f5aa/HYDRA_POWER_BOARD/HYDRA_POWER_V6_1).

**Statut (1er janvier 2027) : proposée pour un premier prototype, après relecture par une deuxième personne. Pas de montage dans le ROV avant les essais au banc.** Ne pas commander les PCB V5, V6 et V6.1.

## Ce qui change par rapport à la V6.1

Voir `Ajouts_V6_2.png` : les numéros sont les mêmes.

| N° | Changement | Pourquoi | Référence |
|---|---|---|---|
| 1 | Amortisseur sur l'entrée 48 V : R15 (10 Ω) en série avec C7, C8, C9 (2,2 µF chacun) | À l'envers, le câble faisait monter la puce à −68,6 V pour −65 permis. Calculé : −52 V | Vishay CRCW251210R0FKEGHP, TDK C3225X7R2A225K230AB |
| 2 | D4, Zener 12 V entre la grille et la source de Q1 | En court-circuit, la grille montait à 24 V (27,6 au pire) pour 15 permis sur la puce. Calculé : 13,8 V au pire | onsemi MMSZ5242BT1G |
| 3 | D5, diode en série avec R2 | À l'envers, R2 recevait 2,2 W pour 0,25 W. Calculé : 0 W | Diodes Inc. BAV21W-7-F |
| 4 | D6, diode Schottky entre 48V_PROT et GND | Recommandée par TI contre les pointes négatives | Vishay VS-30BQ100-M3/9AT |
| 5 | R14, 100 kΩ en parallèle avec C5 | Après un défaut, la carte reste coupée jusqu'à la remise du 48 V (**décision d'Eden**) | Yageo RC0603FR-07100KL |
| 6 | C6 passe de 47 à 22 nF | Démarrage en 20 ms au lieu de 42, et Q1 à 172 °C au lieu de 206 en cas de défaut partiel (175 permis) | KEMET C1206C223K1RACTU |

Pour faire la place, D2, C2 et TP2 ont bougé de 1 à 4 mm. **Tout le reste est identique** : contour, trous, connecteurs, autres composants et autres connexions (voir `Verifications/comparaison_avec_V6_1.txt`).

**Deux corrections optionnelles ne sont pas appliquées :**

- **TVS sur les branches 12 V :** il n'y a pas la place sur la branche A. Si l'essai 9 mesure plus de 16 V, la mettre côté ESC, sur le faisceau du moteur.
- **LED pour 100 °C :** je n'ai pas trouvé de LED verte 0805 dont la datasheet officielle le permette. Les LED actuelles sont données pour 85 °C. À 22 A en continu, six sur sept dépasseraient cette limite.

## Repères sur la carte

**LED témoins : une par tension**

| Tension | LED | Résistance | Courant | Nom sur la carte |
|---|---|---|---|---|
| 48 V protégé | D53 | R53 = 27 kΩ | 1,7 mA, 0,13 W max pour 0,25 W | 48V |
| 3,3 V | D54 | R54 = 470 Ω | 2,8 mA | 3V3 |
| 12 V A, B, C | D103, D203, D303 | 4,7 kΩ | 2,1 mA | 12V A, 12V B, 12V C |
| 12 V auxiliaire | D52 | 4,7 kΩ | 2,1 mA | 12V AUX |
| 5 V | D51 | 1 kΩ | 3 mA | 5V |

Référence choisie pour les sept LED : Lite-On LTST-C170KGKT, verte, 0805, 2,0 V typique. Une LED verte à 3 V s'allumerait à peine sur le 3,3 V. Tant que D53 brille, le 48 V est présent ou les condensateurs sont encore chargés. Une LED éteinte ne prouve pas l'absence de tension : mesurer avant de toucher.

**Points de test : pastilles de 1,5 mm sur le dessus, toutes nommées sur la carte**

| Signal | Point | Signal | Point |
|---|---|---|---|
| 48 V après le fusible F1 | TP14 | ARM | TP10 |
| 48 V protégé | TP2 | FAULT | TP1 |
| 12 V A, B, C | TP5, TP6, TP7 | SDA, SCL | TP11, TP12 |
| 12 V auxiliaire | TP8 | INA_ALERT | TP13 |
| 5 V | TP9 | GND | TP3 |
| 3,3 V | TP4 | GND répartis | TP15 à TP19 |

**Liaison Main Board, sans modifier la Main Board** (demande d'Eden)

| J17 Power Board | J4 Main Board |
|---|---|
| 1, ARM | 5, EXT_GPIO1 (PC6), à mettre à l'état bas au démarrage |
| 2, FAULT | 6, EXT_GPIO2 (PC7), entrée active à zéro |
| 3, GND | 9, GND |

J7 va sur J2 de la Main Board, câble droit. **Étiqueter les câbles : J17 a la même embase que J3 (UART) de la Main Board.** Branché là par erreur, il peut autoriser les moteurs.

**Câbles de J8 et J9 (modules TRACO) : 30 cm au maximum, torsadés.** Avec des fils longs, un court-circuit à leur bout peut encore faire passer la carte à −3 à −8 V, même avec D6. La puce accepte −1 V.

## Capteurs de courant

| Capteur | Mesure | Adresse | A1 / A0 | Shunt | Fusible | Sortie |
|---|---|---|---|---|---|---|
| U10 | Entrée 48 V | 0x40 | GND / GND | R1 | F1 | |
| U11 | Moteur 1 | 0x41 | GND / VS | R111 | F11 | J11 |
| U12 | Moteur 2 | 0x42 | GND / SDA | R112 | F12 | J12 |
| U13 | Moteur 3 | 0x43 | GND / SCL | R113 | F13 | J13 |
| U14 | Moteur 4 | 0x44 | VS / GND | R114 | F14 | J14 |
| U15 | Moteur 5 | 0x45 | VS / VS | R115 | F15 | J15 |
| U16 | Moteur 6 | 0x46 | VS / SDA | R116 | F16 | J16 |

Réglage logiciel proposé : ADCRANGE = 1 (±40,96 mV, donc ±40,96 A), CURRENT_LSB = 122,07 µA, SHUNT_CAL = 6400, le même pour les sept capteurs. Le programme de la Main Board reste à écrire.

La mécanique ne bouge pas : même contour, mêmes trous, mêmes connecteurs que les V5, V6 et V6.1.

## Ce qui a été contrôlé

| Contrôle | Résultat |
|---|---|
| ERC | 0 erreur, 0 avertissement. Broches passives : il vérifie les connexions, pas les types de broches |
| DRC et correspondance schéma-PCB | 0 erreur, 0 connexion manquante, 0 écart |
| Comparaison avec la V6.1 | Seules les différences listées plus haut |
| Cuivre à 25 A en entrée, 17 A par moteur | Via le plus chargé : 2,2 A sur le 48 V (1,9 A sur la V6.1). Perte du 48 V protégé : 0,70 W (0,68 W) |
| Simulation électrique avec toutes les corrections | 11 situations refaites avec un modèle ajusté sur la datasheet de D6 : mêmes résultats que l'étape 17 |
| R15 | Pire cas 676 W pendant 7 µs et 225 W pendant 31 µs. La courbe Vishay permet plus de 2000 W à 7 µs et environ 1300 W à 31 µs |
| D6 | Pire cas calculé 236 A, 3,7 A²s, avec 3 µH de fils. Datasheet : 800 A pendant 5 µs, 70 A pendant 10 ms |

**Hypothèses :** les condensateurs de l'amortisseur gardent entre 2,2 et 4,4 µF sur 6,6 sous 48 V (à vérifier sur la courbe TDK). La puce LM74930 est simulée à partir de sa datasheet.

**Non fait :** aucun essai physique. La simulation thermique n'a pas été relancée, car les ajouts ne chauffent pas en fonctionnement normal et le cuivre de puissance bouge peu.

## Ce qui reste risqué

- **Allumer la carte avec un défaut partiel :** Q1 peut encore casser. Ohmmètre avant chaque premier branchement.
- **Rebrancher à l'envers juste après une coupure :** attendre que toutes les LED soient éteintes.
- **Court-circuit du câble à moins de 2 m du caisson :** inspecter la carte avant de la réutiliser.

## À confirmer par l'équipe

1. **Main Board :** PC6 en sortie ARM (basse au démarrage), PC7 en entrée FAULT. JP1 sert aux essais seulement.
2. **Logiciel :** 18 A au total avant les mesures thermiques, 22 A au maximum ensuite. 13 A par moteur. Couper un moteur au-dessus de 15 A pendant 2 s, tout de suite au-dessus de 20 A. ARM bas hors de l'eau.
3. **Méca :** servos 12 V, place des modules TRACO (98 × 65 × 21 mm et 103 × 57 × 26 mm), plaque froide serrée sur les deux bouchons, pad isolant sous Q1, Q2 et F1.
4. **Câble :** 50 m en 8 AWG (hypothèse des calculs) ou 20 m en 10 AWG.
5. **Achats :** commander le QSDW050A0B41-HZ en premier, son stock est faible.

Règles complètes : `Simulations/CORRECTIONS_A_FAIRE.md`.

## Fabrication

4 couches, 1,6 mm, cuivre externe 2 oz, interne 1 oz, ENIG. Piste mini 0,16 mm, isolement mini 0,20 mm, perçage mini 0,30 mm. Gerber et perçages dans `Fabrication/gerbers/`. Les vias dans les languettes de Q1 et Q2 sont à boucher si le fabricant le propose. Sens des diodes : le trait clair est la cathode.

## Protocole de mise sous tension

Arrêter à la première valeur hors plage.

| Essai | Montage | Attendu |
|---|---|---|
| 1 | Hors tension, inspection, ohmmètre | Pas de court-circuit entre GND (TP3) et TP2, TP14, TP4 à TP9 |
| 2 | F100, F200, F300, F8, F9 non montés. 48 V limité à 0,2 A | TP14 suit l'entrée, TP2 monte vers 48 V, D53 s'allume. Grille-source de Q1 et Q2 entre 8 et 15 V |
| 3 | Même montage, oscilloscope sur TP2 | Montée en 20 ms environ |
| 4 | Faire varier l'entrée | Coupure sous environ 37,2 V (36,1 à 38,8), remise en route vers 40,6 V (39,6 à 42,6), coupure au-dessus d'environ 59,4 V |
| 5 | Entrée inversée, 0,1 A max, montée lente | TP2 à 0 V, R2 froide |
| 6 | Ajouter F9 puis F8 et les modules TRACO | 5 V sur TP9, 12 V sur TP8, 3,3 V sur TP4. D51, D52, D54 allumées. Les sept INA228 répondent de 0x40 à 0x46. Les TRACO démarrent après la montée du 48 V |
| 7 | Ajouter F100, un cavalier sur J10, ARM bas puis haut | 12 V A absent puis présent sur TP5. Débrancher J17 coupe la branche. Répéter pour B (TP6) et C (TP7) |
| 8 | Charge globale côté 48 V, montée lente | Coupure entre 24,6 et 35 A. **La carte reste coupée** jusqu'à la remise du 48 V. Noter le seuil réel |
| 9 | Un moteur, arrêt par paliers de vitesse | 12 V sous 16 V. Grille-source de Q1 sous 15 V pendant une accélération |
| 10 | Thermocouples sur U300, F16, C301 et Q1 : 5 A par moteur, puis 9,8 A | Écart avec le modèle inférieur à 10 °C environ |
| 11 | Oscilloscope sur l'entrée, câble ombilical réel, coupure sous charge | Pic sous 100 V |
| 12 | Caisson fermé dans une bassine d'eau | 18 A tenus en continu avant de monter vers 22 A |
