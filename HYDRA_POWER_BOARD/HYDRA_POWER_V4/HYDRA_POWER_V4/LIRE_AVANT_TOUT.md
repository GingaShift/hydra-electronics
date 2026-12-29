# HYDRA • Power Board V4 | Revue de conception

**Ne pas envoyer en fabrication ni mettre sous tension en l’état.** Le routage est complet pour le schéma proposé. Les protections ont des valeurs d’étude et la tenue thermique reste à démontrer. Pas de Gerber fourni.

## Ouvrir et inspecter

1. Décompresser le dossier entier et ouvrir HYDRA_POWER_V4.kicad_pro dans KiCad 10. Vérifications effectuées sous 10.0.8. Bibliothèques HYDRA4 incluses. Les modèles STEP locaux sont des volumes d’étude et certains composants dépendent des bibliothèques 3D KiCad installées.
2. Dans l’éditeur PCB, appuyer sur **B** pour recalculer les zones puis lancer le DRC avec contrôle de correspondance du schéma. Les zones sont déjà remplies. Sélectionner In1.Cu puis mettre GND en surbrillance. Les retours passent par les zones et par les trous métallisés.
3. HYDRA_V4_Cuivre.pdf donne une vue colorée par fonction et trois agrandissements par couche. Cuivre.pdf est le tracé KiCad, avec sérigraphie en dernière page. Les dessins du premier PDF simplifient les formes de pastilles. Le PCB est la référence géométrique.
4. Schema.pdf reprend les neuf blocs et les labels globaux. Composants.csv liste les valeurs proposées et les connexions par broche, avec positions relatives au coin supérieur gauche du contour avant chanfrein. Vias.csv donne les positions KiCad absolues. Netlist.xml, ERC.rpt et DRC.rpt documentent les contrôles.

## Distribution et interfaces à confirmer avec l'équipe

| Repères | Affectation retenue |
| --- | --- |
| J1 | XT90PW-M, 1 = GND, 2 = entrée +48 V. Vérifier la polarité sur les pièces et les câbles. |
| F1, D1, Q1, Q2, U1 | Fusible, TVS bidirectionnelle et MOSFET à sources communes pilotés par LM74930-Q1. Détection d’inversion, de surintensité et de tension hors plage prévue. |
| R1, U10 | Mesure du bus après protection, I²C 0x40. Le courant consommé en amont du shunt échappe à cette mesure. |
| F100, U100, R100, U11 | Branche A, adresse 0x41. F11 et F12 vers J11 et J12 pour les ESC 1 et 2. |
| F200, U200, R200, U12 | Branche B, adresse 0x44. F13 et F14 vers J13 et J14 pour les ESC 3 et 4. |
| F300, U300, R300, U13 | Branche C, adresse 0x45. F15 et F16 vers J15 et J16 pour les ESC 5 et 6. |
| J11 à J16 | XT60PW-F, broche 1 GND et 2 positive. Ces sorties alimentent les ESC. Les moteurs sont câblés sur les ESC. |
| J10 | Paires 1–2, 3–4, 5–6 pour les commandes actives à zéro des trois OmniOn. Vérifier le comportement sans cavalier. Aucune fonction d'arrêt d'urgence certifiée. |
| F8 et J8 | Convertisseur externe 48 → 12 V auxiliaire, modèle à choisir. La fonction autrefois appelée U4 est externalisée. |
| F9 et J9 | Convertisseur externe 48 → 5 V logique, modèle à choisir. |
| J8 et J9 | Pastilles à câbler. 1 = sortie 48 V après fusible vers convertisseur, 2 = retour primaire, 3 = retour secondaire, 4 = entrée positive régulée sur la carte. Ne jamais relier 1 et 4. Prévoir détrompage et reprise d'effort. |
| J2, J3 | 5 V vers Main Board J1 et ensemble Navigator / Pi. Broche 1 positive, 2 GND. Confirmer tensions et courants au bout des faisceaux. |
| J4, J5, J6 | 12 V pince, rotation, puis paire de Lumen. 1 positive et 2 GND. Commandes PWM hors de la Power Board. |
| J7 | Vers Main Board J2, broches 1 à 4 dans l’ordre SDA, SCL, INA_ALERT, GND. Vérifier tirages et séquence des deux cartes. U3 fournit 3,3 V aux INA228 à partir du 5 V externe. |

Le projet suppose six départs ESC, trois sorties 12 V positives indépendantes, une masse commune primaire et secondaire. Cette liaison supprime l’isolation galvanique du système. Les sorties A, B et C ne doivent pas être mises en parallèle. Confirmer la compatibilité avec les règles de la compétition et les masses du reste du ROV.

## Cuivre et évacuation de la chaleur

Carte 224 × 86 mm, quatre couches. F.Cu et B.Cu portent des zones de puissance et de masse. In1.Cu est réservé au GND. In2.Cu distribue le 48 V protégé au centre et reçoit aussi des signaux. Les 66 zones ont des raccordements directs. Aucun segment de piste GND. Prévoir une revue du procédé de soudage des pastilles massives.

850 vias traversants au total, diamètre 0,65 mm, perçage 0,30 mm. Parmi eux, 282 raccordent GND et 64 le bus 48V_PROT. Les autres incluent les interconnexions de signal. Les matrices se concentrent sur les départs, les fusibles, les MOSFET et les shunts. Contrôle géométrique complémentaire effectué sur les rectangles englobants des pastilles cuivre. Pas de via dans une pastille. U1, plage exposée 25, reste flottante électriquement conformément à TI. La souder sur sa plage isolée.

Les vias répartissent les pertes dans le cuivre. Dans le caisson fermé il faut également prévoir un chemin vers l’extérieur. Réserver les trois faces métalliques des QSDW050A0B41-HZ à une interface thermique compatible avec une pièce aluminium reliée au bouchon. Cette pièce reste à concevoir et à vérifier mécaniquement. Contrôler isolation électrique, planéité, tolérances, couple de serrage et efforts sur les soudures. Les drains de Q1 et Q2 sont sur deux réseaux distincts. Aucune liaison conductrice entre les languettes métalliques via un radiateur commun.

Pour estimer les pertes, une branche à 12 V et 30 A délivre 360 W. Avec une hypothèse de rendement de 96 %, pertes = 360 × (1/0,96 − 1) = 15 W par module, soit 45 W sur trois, hors autres composants. À 94 %, environ 69 W au total. Un shunt de 1 mΩ à 30 A dissipe encore 0,9 W. Les pertes réelles dépendent du point de fonctionnement. Vérifier la puissance admissible et le déclassement de chaque shunt.

## Points bloquants avant tout lancement

1. **Budget et protections.** La consigne projet de 25 A s'applique à l’ensemble, auxiliaires inclus. À 48 V cela représente 1 200 W à l'entrée avant pertes. Recalculer avec la tension minimale au bout du câble. F1 à 30 A est une hypothèse de fusible de défaut. Il ne garantit pas la limite de 25 A. Le réglage provisoire R7 = 27,4 kΩ, R8 = 49,9 Ω, R1 = 1 mΩ donne environ 21,9 A typiques selon l’équation TI. Ce seuil est temporisé. Ni le pic ni la marge avec les tolérances ne sont garantis. Dimensionner la limitation globale, le bridage des ESC et les défauts de télémétrie.
2. **Protection amont.** Choisir Q1/Q2 sur leur aire de fonctionnement sûre, commande, tenue en tension et résistance à chaud. Choisir D1 et D2 selon les transitoires, l'énergie du câble et les limites de U1. Vérifier en particulier la tension écrêtée aux broches sensibles et l'inversion sur toutes les entrées. Reprendre le calcul UV, OV, ISCP, temporisation, charge de grille et démarrage sur charge capacitive. Revoir la proximité VS / CAP, C3 et C4, ainsi que les boucles Kelvin de R1. TP1 nécessite un tirage adapté.
3. **Références.** F2 à F6 et F8/F9 portent des valeurs d'étude. Confirmer tension DC, pouvoir de coupure et coordination de tous les fusibles, en particulier F8 et F9 au primaire. Confirmer le courant de blocage des servos, les appels transitoires et la puissance des deux convertisseurs externes. À titre d'exemple, un budget de 120 W d'actionneurs et 30 W d'éclairage demanderait 12,5 A à 12 V avant marge. Les calibres individuels ne sont pas validés par cet exemple. Dimensionner aussi les condensateurs d'entrée et sortie sur ESR, ondulation, capacité réelle et stabilité.
4. **Routage et fabrication.** Le contrôle KiCad utilise 0,15 mm d’espacement nominal, 0,16 mm de largeur minimale et 0,25 mm d'espacement aux trous. Ces paramètres de travail ne qualifient ni l'isolement 48 V ni la compatibilité avec le cuivre épais. Confirmer empilage, épaisseurs de cuivre et métallisation des trous avec le fabricant. Reprendre les dégagements par classe de tension, les largeurs utiles et étranglements aux shunts, MOSFET, fusibles et connecteurs. Vérifier le partage du courant entre couches et les pertes dans les vias. Consulter les recommandations Eaton. Contrôler les empreintes et le brochage sur plans fabricant, les repères de polarité, le rayon des câbles et le passage dans le cylindre. Les détrompeurs et les marquages définitifs restent à figer.
5. **Qualification.** Après revue de conception et mise à jour des références, préparer un protocole sur banc protégé avec limitation de courant et charges contrôlées. Vérifier démarrage, coupures, surtensions au freinage des ESC, défauts et chute de tension. Mesurer en régime stabilisé les points Tref des trois modules selon OmniOn, les shunts, MOSFET, fusibles, vias et prises. Vérifier aussi en configuration de caisson représentative avec relevé de température ambiante. Comparer aux courbes de déclassement. Aucune simulation électrothermique ni mesure physique réalisée.

Les symboles locaux ont des broches passives. L’ERC structurel et la correspondance schéma–PCB vérifient les connexions représentées. Ils ne détectent pas un mauvais brochage commun au symbole et à l’empreinte, une surcharge, un mauvais choix de composant ou une protection inopérante.

## Documents de référence

- [OmniOn QSD(V)W050A0B, thermique, plans et options](https://www.omnionpower.com/assets/pdfs/windchill/data-sheet/qsd%28v%29w050a0b_ds.pdf)
- [TI LM74930-Q1, fonctions des broches et dimensionnement](https://www.ti.com/lit/ds/symlink/lm74930-q1.pdf)
- [TI INA228, brochage et adressage](https://www.ti.com/lit/ds/symlink/ina228.pdf)
- [Eaton 1025HC, recommandations de cuivre à vérifier](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-1025hc-surface-mount-ceramic-tube-fuses-data-sheet.pdf)
