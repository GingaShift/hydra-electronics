# HYDRA • Power Board V6.1

Évolution de la V6 : deux LED témoins et quinze points de test en plus. La V4, la V5 et la V6 n'ont pas été modifiées. Ouvrir `HYDRA_POWER_V6_1/HYDRA_POWER_V6_1.kicad_pro` dans KiCad 10.

**Statut (1er janvier 2027) : REMPLACÉE PAR LA V6.2, ne pas commander ce PCB.** Les simulations ont trouvé des corrections, appliquées dans `../HYDRA_POWER_V6_2/` : voir `Simulations/CORRECTIONS_A_FAIRE.md` et `Simulations/17_Bilan_general/README.md`. Pas de montage dans le ROV avant les essais au banc. Ne pas commander les PCB V5 et V6.

## Ce qui change par rapport à la V6

Aucun composant ni aucune connexion de la V6 n'a changé de place. Un seul via du réseau 48V_F a été retiré pour loger TP14.

**LED témoins : une par tension**

| Tension | LED | Résistance | Courant | Nom sur la carte |
|---|---|---|---|---|
| 48 V protégé (ajout) | D53 | R53 = 27 kΩ | 1,7 mA, 0,13 W max pour 0,25 W | 48V |
| 3,3 V (ajout) | D54 | R54 = 470 Ω | 2,8 mA | 3V3 |
| 12 V A, B, C | D103, D203, D303 | 4,7 kΩ | 2,1 mA | 12V A, 12V B, 12V C |
| 12 V auxiliaire | D52 | 4,7 kΩ | 2,1 mA | 12V AUX |
| 5 V | D51 | 1 kΩ | 3 mA | 5V |

Référence choisie pour les sept LED : Lite-On LTST-C170KGKT, verte, 0805, 2,0 V typique. Une LED verte à 3 V s'allumerait à peine sur le 3,3 V. Tant que D53 brille, le 48 V est présent ou les condensateurs sont encore chargés. Une LED éteinte ne prouve pas l'absence de tension : mesurer avant de toucher.

**Points de test : pastilles de 1,5 mm sur le dessus, toutes nommées sur la carte**

| Signal | Point | Signal | Point |
|---|---|---|---|
| 48 V après le fusible F1 (ajout) | TP14 | ARM (ajout) | TP10 |
| 48 V protégé | TP2 | FAULT | TP1 |
| 12 V A, B, C (ajouts) | TP5, TP6, TP7 | SDA, SCL (ajouts) | TP11, TP12 |
| 12 V auxiliaire (ajout) | TP8 | INA_ALERT (ajout) | TP13 |
| 5 V (ajout) | TP9 | GND | TP3 |
| 3,3 V | TP4 | GND répartis (ajouts) | TP15 à TP19 |

**Liaison Main Board, sans modifier la Main Board** (demande d'Eden)

| J17 Power Board | J4 Main Board |
|---|---|
| 1, ARM | 5, EXT_GPIO1 (PC6), à mettre à l'état bas au démarrage |
| 2, FAULT | 6, EXT_GPIO2 (PC7), entrée active à zéro |
| 3, GND | 9, GND |

J7 va sur J2 de la Main Board, câble droit. **Étiqueter les câbles : J17 a la même embase que J3 (UART) de la Main Board.** Branché là par erreur, il peut autoriser les moteurs.

**Logos sur la sérigraphie** (demande d'Eden) : Proteus, HYDRA et HydroVinci sont alignés en bas à gauche, HYDRA au centre. Ils reprennent les empreintes de la Main Board, qui n'a pas été modifiée. HYDRA garde sa taille de 22 mm. Proteus et HydroVinci passent de 8 à 7 mm pour tenir dans la place libre. Seul le fichier de sérigraphie du dessus change : cuivre, perçages et composants sont identiques. À vérifier dans l'aperçu du fabricant : l'espace entre le R et le A fait 0,09 mm, comme sur la Main Board, et peut se boucher. La tête de vis de H2 peut couvrir la pointe gauche de l'étoile.

## Rappel : ce que la V6 a changé par rapport à la V5

| Sujet | V5 | V6 |
|---|---|---|
| Capteurs | 4 INA228 : entrée et 3 branches | 7 INA228 : entrée et 6 moteurs |
| Shunts 12 V | R100, R200, R300 = 0,5 mΩ | R111 à R116 = 1 mΩ (WSK25121L000FEA, même référence que R1) |
| Chaîne d'un moteur | branche, shunt, deux fusibles | branche, shunt, fusible, connecteur, pour chaque moteur |
| Lecture de tension | sur la branche | après le fusible : 0 V sur un seul moteur = fusible fondu |
| Adresses I²C | 0x40, 0x41, 0x44, 0x45 | 0x40 à 0x46 |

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

La mécanique ne bouge pas : même contour, mêmes trous, mêmes connecteurs que la V5 et la V6.

## Rappel des corrections héritées de la V5

| Point de la revue V4 | Correction |
|---|---|
| Shunts | Empreinte Vishay WSK2512 pour faibles valeurs. R1 = 1 mΩ. R111 à R116 = 1 mΩ, soit 0,29 W à 17 A pour 1 W admissible |
| Commande des MOSFET | R2 = 1 kΩ, clamp D2 = MMSZ5265B 62 V |
| MOSFET d'entrée | Q1, Q2 = TI CSD19536KTT, CMS D2PAK, 100 V, 2,4 mΩ max à 10 V. Entrée 48 V replacée et reroutée |
| Surtension | D1 et D3 = 5.0SMDJ58CA en parallèle |
| Servos | 12 V sur J4 et J5. La méca doit choisir des servos 12 V |
| Surintensité | R7 = 20 kΩ : 29,9 A nominal (24,6 à 35 A), temporisé 4,8 ms. Court-circuit vers 42 A |
| Démarrage | C6 = 47 nF : appel de courant calculé vers 0,5 A |
| Cuivre | 2 oz externe, 1 oz interne, 1,6 mm. Isolement minimal 0,20 mm |
| Arrêt moteurs (ajout) | J17 : ARM haut (3,3 V) autorise les trois branches 12 V. ARM bas ou débranché = moteurs coupés. FAULT remonte vers la Main Board |
| Condensateurs | 150 µF 100 V en entrée et 1000 µF 25 V en sortie de chaque OmniOn |
| Pince | Piste de 69 mm remplacée par un plan court |
| Sous les OmniOn | Plus de cuivre externe ni de vias entre les broches, comme demandé par la datasheet |

## Ce qui a été contrôlé

- ERC : 0 violation. Les symboles ont des broches passives, donc l'ERC vérifie les connexions, pas les types de broches.
- DRC : 0 erreur, 0 avertissement, 0 connexion manquante, 0 écart schéma-PCB.
- Comparaison pastille par pastille avec la V6 : toutes les connexions existantes sont identiques. Le brochage des INA228 et les liaisons Kelvin, relus sur la V6, restent donc valables.
- Simulation résistive du cuivre à 60 °C, 25 A en entrée et 17 A par moteur sur le 12 V : pire via 2,4 A (GND), 1,9 A sur le 48 V. Voir `Verifications/`.

**Non fait :** aucun essai physique. Les simulations thermiques et transitoires ont été faites ensuite : voir `Simulations/`.

## À confirmer par l'équipe

1. Main Board : programmer PC6 en sortie ARM (basse au démarrage) et PC7 en entrée FAULT. JP1 force l'autorisation pour les essais seulement.
2. Logiciel : limiter chaque moteur à environ 13 A et le total à 18 A côté 48 V avant les mesures thermiques, 22 A au maximum ensuite (étapes 06, 16 et 17). Couper la propulsion (ARM) si un moteur dépasse 20 A : à 40 A, le fusible de 20 A peut mettre jusqu'à 60 s à fondre, et le shunt de ce moteur dissipe alors 1,6 W pour 1 W admissible en continu.
3. Méca : servos 12 V, place des deux modules TRACO (98 × 65 × 21 mm et 103 × 57 × 26 mm), plaque froide sous 100 °C.
4. Bus I²C : sept capteurs sur les mêmes fils, résistances de tirage côté Main Board. Vérifier les fronts à l'oscilloscope avec le câble réel.
5. Achats : le stock distributeur du QSDW050A0B41-HZ est faible. Le commander en premier.

## Fabrication

4 couches, 1,6 mm, cuivre externe 2 oz, interne 1 oz, ENIG. Piste mini 0,16 mm, isolement mini 0,20 mm, perçage mini 0,30 mm. Gerber et perçages dans `Fabrication/gerbers/`. Les vias dans les languettes de Q1 et Q2 sont à boucher si le fabricant le propose.

## Protocole de mise sous tension

Arrêter à la première valeur hors plage.

| Étape | Montage | Attendu |
|---|---|---|
| 1 | Hors tension, inspection, ohmmètre | Pas de court-circuit entre GND (TP3) et TP2, TP5 à TP9, TP4 |
| 2 | F100, F200, F300, F8, F9 non montés. Alimentation 48 V limitée à 0,2 A | TP14 suit l'entrée, TP2 monte progressivement vers 48 V et D53 s'allume. Tension grille-source de Q1 et Q2 supérieure à 8 V |
| 3 | Même montage, faire varier l'entrée | Coupure sous environ 37,2 V (plage 36,1 à 38,8), remise en route au-dessus d'environ 40,6 V (plage 39,6 à 42,6), coupure au-dessus d'environ 59,4 V |
| 4 | Entrée inversée, 0,1 A max | TP2 reste à 0 V |
| 5 | Ajouter F9 puis F8 et les modules TRACO | 5 V sur TP9, 12 V AUX sur TP8, puis 3,3 V sur TP4. D51, D52 et D54 allumées. Les sept INA228 répondent de 0x40 à 0x46 |
| 6 | Ajouter F100, un cavalier sur J10, ARM bas puis haut | 12 V A absent puis présent sur TP5, D103 allumée. Débrancher J17 coupe la branche. Répéter pour B (TP6) et C (TP7) |
| 7 | Charge électronique, 5 A puis 10, 13 et 17 A par sortie moteur, puis deux sorties d'une même branche ensemble. Comparer chaque INA228 à un ampèremètre | Température des shunts, Q1, Q2, fusibles et OmniOn stabilisée. Rester sous les limites des datasheets |
| 8 | Charge globale côté 48 V, montée lente | Coupure entre 24,6 et 35 A. Noter la valeur réelle |
| 9 | Oscilloscope sur l'entrée, câble ombilical réel | Pic sous 100 V à la coupure |
| 10 | Caisson fermé, puissance réelle | Températures stabilisées avant toute mise à l'eau |
