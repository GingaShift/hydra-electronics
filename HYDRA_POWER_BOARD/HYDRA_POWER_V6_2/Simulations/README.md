# Simulations de la Power Board

État au 1er janvier 2027 : **les 17 étapes sont terminées, et les corrections trouvées sont appliquées dans la V6.2.** Liste : [CORRECTIONS_A_FAIRE.md](CORRECTIONS_A_FAIRE.md).

**Ces simulations ont été faites sur la version précédente, la V6.1.** Le schéma corrigé a été simulé à l'étape 17, et le cuivre de la V6.2 recalculé (`../Verifications/`). La thermique n'a pas été relancée sur la V6.2. Pour relancer les scripts qui demandent `HYDRA_POWER_V6_1.kicad_pcb`, prendre ce fichier dans [l'historique du dépôt](https://github.com/GingaShift/hydra-electronics/tree/0f3f12323899938f0436decf9a373b547bf4f5aa/HYDRA_POWER_BOARD/HYDRA_POWER_V6_1/HYDRA_POWER_V6_1).

Pour voir les résultats animés, ouvrir `index.html` dans un navigateur (aucune connexion nécessaire).
Une simulation ne remplace pas un essai au banc. Chaque résultat indiquera ses hypothèses et ses limites.

## Résultats

| N° | Résultat | Détails |
|---|---|---|
| 01 | Notre modèle du MOSFET suit la datasheet. Il est retenu à la place de celui de TI, qui ne convient pas à notre montage. | `01_Modeles/` |
| 02 | Le démarrage est bon : Q1 utilise 25 % de sa limite continue en temps normal, 57 % au pire. Les TRACO démarrent normalement après la montée ; leur délai est à mesurer au banc. Les moteurs s'arment après. | `02_Demarrage/` |
| 03 | La commande est bonne : Q1 coupe 25 A en 0,8 µs, et le pic reste à 74 V (83 V au pire) pour une limite de 100 V. | `03_Commande_MOSFET/` |
| 04 | La carte coupe assez vite avec le câble de 50 m. La grille de Q1 monte trop haut : une Zener de 12 V est à ajouter. Démarrer sur un défaut partiel peut casser Q1. | `04_Surintensite_court_circuit/` |
| 05 | La carte reste à 0 V à l’envers et supporte une surtension de 75 V. La puce dépasse sa limite à cause des oscillations du câble, et R2 brûlerait à l’envers : un amortisseur et une diode sont à ajouter. | `05_Inversion_surtensions/` |
| 06 | Le 48 V et le 12 V restent stables si le logiciel limite les moteurs : 22 A au total (proposition, à relever après mesure du seuil réel), départ progressif. Un arrêt brusque hors de l'eau peut faire monter le 12 V : à mesurer. Résultat indicatif. | `06_Moteurs/` |
| 07 | Le cuivre est bien dimensionné : 49 mV perdus sur le 48 V à 25 A, 1,9 A dans le via le plus chargé. Trois calculs indépendants le confirment. | `07_Courant_cuivre/` |
| 08 | La chaleur dans le caisson est d'environ 60 W en usage normal et 119 W au maximum (ESC : hypothèse). Désarmer les moteurs économise 18 W. | `08_Bilan_des_pertes/` |
| 09 | Une plaque froide est obligatoire : sans elle, la carte dépasse 210 °C au maximum. Avec elle, l'entrée 48 V reste à environ 100 °C, et un pad sous Q1 et Q2 semble nécessaire. Air et plaque supposés à 40 °C. | `09_Carte_equilibre/` |
| 10 | Q1, Q2 et les shunts gardent au moins 70 °C de marge à 22 A. En usage normal, tout est loin de sa limite. À 22 A en continu dans une eau à 30 °C, les LED témoins dépassent la leur de 5 °C au plus, et le régulateur 3,3 V et les condensateurs 12 V n'ont presque plus de marge. | `10_Zoom_composants/` |
| 11 | Une plaque d'aluminium de 8 mm, serrée sur les deux bouchons, garde les convertisseurs à 83 °C au maximum. Un pad sous Q1, Q2 et F1 fait gagner 28 °C sur Q1. Un seul bouchon ne suffit pas si les ESC et les TRACO sont aussi sur la plaque. Bouchons et air supposés à 40 °C. | `11_Refroidissement/` |
| 12 | Dans une eau à 30 °C, les convertisseurs restent à 83 °C au maximum. La chaleur sort par les deux bouchons, presque pas par le tube. Les ESC et les TRACO doivent être fixés sur la plaque : laissés dans l'air, ils le portent à 109 °C. | `12_Caisson_dans_eau/` |
| 13 | Une mission de 15 min ne pose pas de problème : 79 °C au plus sur les convertisseurs. Hors de l'eau, il faut désarmer : la limite est atteinte en 13 min à 22 A et 37 min en usage normal. Désarmé et à l'ombre, le ROV peut rester allumé. | `13_Mission_hors_eau/` |
| 14 | La puce de Q1 chauffe de 3 °C pendant un démarrage. Allumer la carte avec un défaut partiel peut la porter à 186 °C (206 °C au pire) : réduire C6 à 22 nF est proposé, sans supprimer le risque. | `14_Chocs_thermiques/` |
| 15 | Deux pannes comptent vraiment : une plaque mal fixée sur un bouchon (154 °C sur les convertisseurs) et un moteur bloqué (125 °C dépassés en 12 s sous son fusible si la carte est chaude). Le logiciel doit couper un moteur bloqué. | `15_Pannes_thermiques/` |
| 16 | 22 A en continu jusqu'à une eau à 24 °C, puis 0,25 A de moins par degré (20,5 A à 30 °C, 18 A à 40 °C). Les INA228 surveillent la chaleur : alerte à 100 °C, arrêt à 110 °C. Un moteur bloqué doit être coupé par son courant. | `16_Limites_utilisation/` |
| 17 | Toutes les corrections marchent ensemble. En usage normal, la chaleur tient même si tout est défavorable. Avant les mesures au banc, rester à 18 A au maximum. Ne pas commander la V6.1 : préparer la version corrigée, puis un prototype. | `17_Bilan_general/` |

## Les étapes

| N° | Simulation | Question | Outil | Réussi si |
|---|---|---|---|---|
| 01 | Validation des modèles | Le modèle du MOSFET se comporte-t-il comme le vrai ? | ngspice | Résistance à l'état passant, seuil et charge de grille proches de la datasheet |
| 02 | Démarrage | Q1 supporte-t-il la charge des condensateurs au branchement ? | ngspice | Le point de fonctionnement de Q1 reste dans sa zone sûre (SOA), avec marge |
| 03 | Commande des MOSFET | Q1 et Q2 s'ouvrent-ils et se ferment-ils franchement ? | ngspice | Tension de grille suffisante et sans dépassement, pertes faibles en régime établi |
| 04 | Surintensité et court-circuit | La carte coupe-t-elle avant de casser ? | ngspice | Coupure vers 30 A (environ 5 ms) et vers 42 A (rapide), Q1 dans sa SOA, ordre correct avec les fusibles. Inclut la reprise après un creux du 48 V avec la carte en charge |
| 05 | Inversion et surtension | Que se passe-t-il si on inverse le 48 V, ou si le câble crée un pic ? | ngspice | Q2 bloque l'inversion, aucun composant au-dessus de sa tension maximale |
| 06 | Moteurs et stabilité | Le 48 V et le 12 V restent-ils stables quand les moteurs accélèrent ? | ngspice | Pas d'oscillation entre le câble et les convertisseurs, creux de tension acceptable |
| 07 | Courant dans le cuivre | Où le courant se concentre-t-il ? | KiPI et padne | Les deux outils et le premier calcul résistif concordent, aucune zone ni aucun via surchargé |
| 08 à 16 | **Programme thermique** | Voir le tableau suivant | | |
| 17 | Bilan général | La carte tient-elle avec les tolérances et les pires cas ? | Tous | Conclusions inchangées, ou correction proposée |

## Le programme thermique (étapes 08 à 16)

| N° | Simulation | Question | Outil | Résultat livré |
|---|---|---|---|---|
| 08 | Bilan des pertes | Combien de watts chaque composant dégage-t-il à vide, en usage normal et au maximum ? | Calcul depuis les datasheets, ngspice et l'étape 07 | Tableau des sources de chaleur, commun à toutes les étapes suivantes |
| 09 | Carte à l'équilibre | Où sont les points chauds, dessus et dessous ? | Solveur maison (KiPI et SPIKE en recoupement plus tard) | Cartes de température pour les trois régimes |
| 10 | Zoom sur les composants critiques | Quelle température atteint le coeur de Q1, Q2, des shunts, des fusibles et des convertisseurs ? | Solveur maison en 3D, contrôle par Elmer | Température interne, marge, efficacité des vias thermiques |
| 11 | Choix du refroidissement | Quelle plaque et quel pad thermique faut-il ? | Solveur maison, contrôle par Elmer | Comparaison : sans plaque, plaque aluminium, plusieurs pads et épaisseurs |
| 12 | Caisson complet dans l'eau | La chaleur sort-elle vers l'eau ? | Solveur maison, bouchon en 3D par Elmer | Température de l'air, de la carte et des parois ; comparaison aluminium et acrylique |
| 13 | Mission et ROV hors de l'eau | En combien de temps ça chauffe, et combien de temps peut-on rester allumé à l'air libre ? | Solveur maison, calcul dans le temps | Courbes de montée en température, durée maximale hors de l'eau |
| 14 | Chocs thermiques de Q1 | Quelle température atteint Q1 pendant un démarrage ou un court-circuit ? | ngspice avec réseau thermique | Pic de température de la puce, à comparer aux étapes 02 et 04 |
| 15 | Pannes thermiques | Que se passe-t-il avec un pad mal serré, un moteur bloqué, une branche plus chargée ou une eau chaude ? | Solveur maison | Classement des pannes les plus dangereuses |
| 16 | Limites d'utilisation | Quel courant maximal selon la température de l'eau ? | Synthèse des étapes 09 à 15 | Courbe des limites pour le logiciel, consignes pour la méca |

Critères : plaque des convertisseurs sous 100 °C, chaque composant sous sa limite de datasheet avec marge.
Pour chaque modèle Elmer : contrôle du maillage, bilan d'énergie (watts entrants = watts sortants) et comparaison avec un calcul à la main.
Première approche : l'air et l'eau sont représentés par des coefficients d'échange, pas par un calcul complet d'écoulement. Ces coefficients seront variés pour voir s'ils changent la conclusion.
Ensuite, au banc : mesures par thermocouples aux points chauds trouvés, pour recaler le modèle.

## Limites connues avant de commencer

- LM74930 : TI fournit un modèle PSpice (SNOM787). Sa logique utilise des composants numériques propres à PSpice, donc il n'est pas utilisé. Remplacé par un modèle de comportement construit depuis la datasheet, clairement étiqueté.
- CSD19536KTT : le modèle de TI (SLPM159) a été comparé au nôtre à l'étape 01. Il ne représente pas bien un MOSFET dont la source monte.
- Convertisseurs OmniOn : aucun modèle SPICE trouvé à ce stade. Modèle simplifié depuis la datasheet, donc étape 06 indicative.
- KiPI, padne et SPIKE sont des outils récents : jamais un seul outil pour conclure.
- Le calcul résistif du cuivre déjà fait sur la V6.1 annonçait 2,4 A dans un via. L'étape 07 montre que c'était un effet du maillage : le maximum est de 1,9 A.

## Hypothèses d'entrée

Données d'Eden du 31/12/2026, contrôles et contradictions : voir `00_Hypotheses/README.md`.

## Rangement prévu

Un dossier par étape, créé quand l'étape commence (`01_Modeles/`, `02_Demarrage/`, etc.), chacun avec :

- `README.md` : question, méthode, hypothèses, résultat, limites
- `entrees/` : circuits, paramètres, scripts
- `donnees/` : résultats bruts en CSV
- `figures/` : courbes et cartes

`index.html` rassemble les résultats animés. `outils/` contient le script et le gabarit qui la fabriquent.

Les modèles de TI ne seront pas copiés dans le dépôt public tant que leur licence de redistribution n'est pas vérifiée : lien officiel et empreinte du fichier à la place.

## Sources

- MOSFET : https://www.ti.com/product/CSD19536KTT
- Protection d'entrée : https://www.ti.com/product/LM74930-Q1
- KiPI : https://github.com/drewsum/KiPI
- padne : https://github.com/atx/padne
- SPIKE : https://github.com/wayri/SPIKE
- Elmer : https://github.com/ElmerCSC/elmerfem
- ngspice : https://ngspice.sourceforge.io/
