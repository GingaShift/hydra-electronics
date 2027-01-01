# 07. Courant dans le cuivre : où se concentre-t-il ?

**Résultat : le cuivre de la V6.1 est bien dimensionné.** Trois calculs indépendants le confirment. Aucun via ni aucune zone n'est surchargé.

- À 25 A, le 48 V perd environ 49 mV entre le connecteur et l'entrée des branches, soit 0,1 % (83 mV avec le calcul le plus sévère).
- Le via le plus chargé porte 1,9 A.
- Le cuivre dissipe 4,4 W au total si chaque réseau est à son maximum (6,7 W avec le calcul le plus sévère).

C'est une simulation, pas une mesure.

![Courant dans le cuivre](figures/07_courant_cuivre.png)

## Ce qu'il faut comprendre

1. **Le courant prend le chemin le plus court.** Il se serre aux angles et à la sortie des pastilles. Les trois endroits les plus chargés sont la sortie de R1 (128 A/mm²), la sortie du convertisseur A (120 A/mm²) et le plan de masse près du convertisseur C (116 A/mm²).
2. **Ces points sont minuscules.** Seulement 5 mm² de cuivre dépassent 100 A/mm². Le carré de 3 × 3 mm le plus chargé dégage 0,12 W, donc un échauffement local d'environ 2 °C (calcul à la main).
3. **Le réseau 48V_PROT perd le plus de tension** (29 mV). Les trois quarts de ses pertes sont dans la couche interne 2, qui n'a que 35 µm de cuivre. C'est acceptable, mais c'est là qu'il faudrait ajouter du cuivre si le courant augmentait.
4. **La masse est bonne** : 20 mV au maximum entre deux points.

## Les trois calculs

| Réseau | KiPI | Premier calcul | padne |
|---|---|---|---|
| 48V_PROT (25 A) | 29,2 mV | 31,4 mV | 33,9 mV |
| GND | 19,6 mV | 23,7 mV | 20,2 mV |
| COMMON (25 A) | 12,0 mV | 13,2 mV | 18,5 mV |
| 12V_A (34 A) | 8,2 mV | 10,5 mV | 13,5 mV |
| 48V_POST (25 A) | 2,6 mV | 3,0 mV | 13,4 mV |
| **Pertes, 33 réseaux** | **4,4 W** | **5,4 W** | **6,7 W** |

**Pourquoi un écart ?** KiPI fait entrer le courant par toute la pastille soudée, ce qui est proche de la réalité. padne le fait entrer en un seul point au centre de la pastille, ce qui est trop sévère. Loin des pastilles, les deux donnent presque la même puissance : 2,62 W et 2,71 W. L'écart relatif reste grand sur 48V_RAW, 48V_F et 48V_POST, car ces réseaux courts ne sont presque que des pastilles.

**Une correction :** le premier calcul annonçait 2,4 A dans un via de masse. C'était dû à un maillage trop grossier. Avec KiPI, ce maximum est de 1,6 A pour la masse et 1,9 A pour toute la carte.

## Effet sur les étapes 08 et 09

Avec les régimes de l'étape 08, le cuivre dégage 2,1 W (KiPI) à 3,2 W (padne) au maximum, contre 2,5 W utilisés. Le total du caisson passe de 119,0 W à 118,5 ou 119,6 W. **Les conclusions des étapes 08 et 09 ne changent pas**, donc elles ne sont pas recalculées.

## Méthode

1. Géométrie réelle du fichier `.kicad_pcb` : quatre couches (70, 35, 35 et 70 µm), zones, pistes, pastilles et vias.
2. Chaque réseau reçoit seul son courant maximal, défini dans `entrees/cas_de_courant.py` : 25 A à l'entrée, 17 A par moteur, 10 A par branche 48 V. Ces maximums n'arrivent pas tous ensemble.
3. Le même tableau de courants est donné à KiPI, à padne et au premier calcul maison.
4. La densité est une moyenne efficace sur des carrés de 0,5 mm. Sur des triangles plus petits, le maximum brut n'a pas de sens physique.

## Contrôles

- Maillage de KiPI, 0,5 puis 0,25 mm, sur 27 réseaux (sans la masse ni les 5 réseaux ajoutés) : écart de 1 % au plus.
- Énergie : la puissance calculée dans le cuivre et celle vue aux bornes sont égales dans KiPI.
- Masse, premier calcul : 27,3 mV au pas de 0,4 mm, 23,7 à 0,25 mm et 21,6 à 0,15 mm. Il se rapproche des deux autres quand on l'affine.
- Cinq réseaux oubliés dans le premier calcul ont été ajoutés (48V_C, 48V_AUX, 48V_LOG, LED_12V, PB_5V).

## Hypothèses

- Cuivre à 60 °C partout. Un cuivre plus chaud de 40 °C résisterait environ 14 % de plus.
- Métallisation des vias : 20 µm. À vérifier chez le fabricant.
- Courant continu : les ondulations des convertisseurs et des ESC ne sont pas comptées.
- Le TRACO 12 V est compté à 1,8 A sur le 48 V. À 150 W, il prendrait environ 4 A, à courant total inchangé : effet négligeable ici.

## Limites

- Les soudures, les contacts des connecteurs, les fusibles et les shunts ne sont pas dans ce calcul. Leurs pertes sont à l'étape 08.
- Les échauffements locaux sont estimés à la main. L'étape 10 les traitera en 3D.
- padne refuse une pastille dont le centre tombe dans un via. Un via a donc été retiré au centre de Q1 et de Q2 dans la copie qu'il utilise, pas dans la carte.
- À mesurer au banc : la chute entre J1 et R1 à 5 puis 10 A.

## Fichiers

- `entrees/cas_de_courant.py` : courants imposés, communs aux trois calculs
- `entrees/courant_kipi.py` : calcul avec KiPI
- `entrees/directives_padne.txt`, `fabriquer_directives_padne.py`, `lire_padne.py` : calcul avec padne
- `entrees/ir61.py`, `sx.py` : premier calcul maison et lecture du fichier KiCad (`CARTE` = chemin de la carte, `H` = maille en mm)
- `donnees/resultats_par_reseau.csv` : chute, pertes, densité et via le plus chargé, pour les 33 réseaux
- `donnees/courant_par_via.csv` : courant dans chaque via utilisé
- `donnees/densite_courant_0.5mm.npz` : densité sur les quatre couches (format numpy, A/mm²)
- `donnees/puissance_loin_des_pastilles.csv`, `controle_du_maillage_kipi.csv` : contrôles
- `donnees/carte_page_1mm.npz` : carte et sens du courant utilisés par la page animée

Les champs bruts complets (environ 280 Mo) ne sont pas rangés ici. Les scripts les recréent.

## Outils

- [KiPI](https://github.com/drewsum/KiPI) 1.0.2, commit 673743097c83
- [padne](https://github.com/atx/padne) 0.1.dev1+gacab836b1, SHA-256 `6831f466a67c55097c376503d190204610f9ac8498c2d8bce63106a29920d00d`
