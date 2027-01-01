# 10. Zoom sur les composants : lequel approche de sa limite ?

**Q1, Q2 et les shunts sont très à l'aise : au moins 70 °C de marge à 22 A.** Les vias thermiques sous Q1 et Q2 font leur travail.

**En usage normal, tout est loin de sa limite** : la carte reste à 64 °C au plus sous les composants, avec une eau à 30 °C.

**À 22 A en continu, trois petits composants n'ont plus de marge :** les LED témoins, le régulateur 3,3 V et les condensateurs de sortie 12 V. Aucun n'est dangereux, mais les LED vieilliraient plus vite.

C'est une simulation, pas une mesure. Montage de l'étape 11 (plaque sur les deux bouchons, pad sous Q1, Q2 et F1), eau à 30 °C, équilibre atteint.

![Températures et limites](figures/10_zoom_composants.png)

## Températures et marges

| Composant | Usage normal | Maximum, 22 A | Limite | Marge au maximum |
|---|---|---|---|---|
| Q1, coupure (cœur) | 57 °C | 93 °C | 175 °C | 82 °C |
| Q2, diode idéale (cœur) | 57 °C | 94 °C | 175 °C | 81 °C |
| R1, shunt d'entrée (cœur) | 59 °C | 99 °C | 170 °C | 71 °C |
| Shunts moteurs (cœur, le plus chaud : R115) | 64 °C | 100 °C | 170 °C | 70 °C |
| LM74930 (carte dessous) | 55 °C | 83 °C | 150 °C puce | 67 °C |
| F1, fusible d'entrée (carte dessous) | 57 °C | 93 °C | 125 °C | 32 °C |
| INA228 (carte dessous, le plus chaud : U14) | 63 °C | 98 °C | 125 °C | 27 °C |
| Fusibles moteurs (carte dessous, le plus chaud : F15) | 64 °C | 105 °C | 125 °C | 20 °C |
| Connecteurs XT60 des ESC (carte dessous, le plus chaud : J16) | 62 °C | 102 °C | 120 °C | 18 °C |
| Convertisseurs 12 V (semelle) | 59 °C | 83 °C | 100 °C | 17 °C |
| Condensateurs 48 V (carte dessous) | 61 °C | 90 °C | 105 °C | 15 °C |
| Condensateurs 12 V (carte dessous, le plus chaud : C301) | 64 °C | 102 °C | 105 °C | **3 °C** |
| U3, régulateur 3,3 V (carte dessous) | 55 °C | 85 °C | 85 °C ambiants | **0 °C** |
| LED témoins (carte dessous, la plus chaude : D53) | 58 °C | 90 °C | 85 °C | **−5 °C** |

« Carte dessous » veut dire que le composant est comparé à la température de la carte sous ses pattes. C'est prudent : l'air du caisson n'est qu'à 57 °C.

## Ce que montre le zoom

1. **Q1 et Q2 :** le cœur est presque à la température de la carte. Sans les vias sous leur semelle (11 pour Q1, 9 pour Q2), ils chaufferaient de 6 °C de plus.
2. **Shunts :** les bornes en cuivre évacuent bien la chaleur. À 99 °C, R1 a encore le droit de dissiper 0,71 W ; il en dissipe 0,48 W à 22 A et 0,63 W à 25 A.
3. **Fusibles :** l'intérieur est bien plus chaud que la carte, environ 135 °C dans F1 et 119 °C dans les fusibles moteurs. C'est normal, un fusible fonctionne en chauffant. La valeur exacte dépend du tube, dont la matière n'est pas connue : entre 100 et 176 °C pour F1.
4. **Un fusible chaud supporte moins de courant.** Vers 105 °C, le fusible moteur de 20 A n'en vaut plus que 18 environ. Il faut donc garder la règle de 13 A par moteur. F1 (30 A) vaut encore environ 27 A, au-dessus des 22 A proposés, mais il reste peu de marge pour des pointes longues.

## Ce qu'on propose

- **LED :** choisir, à la prochaine version, une LED verte 0805 prévue pour 100 °C ou plus. Facultatif : elles ne servent que de témoins.
- **Rien à changer** pour Q1, Q2, les shunts et leurs vias.
- **Limiter la durée à 22 A** quand l'eau est chaude. L'étape 16 donnera les limites exactes.

## Méthode

1. Les températures de la carte viennent du modèle complet de l'étape 12.
2. Autour de chaque MOSFET, shunt et gros fusible, un morceau de carte de 28 × 28 mm est recalculé en 3D : 12 couches dans la carte, cuivre et vias réels du fichier KiCad, et le corps du composant dessus. Maille de 0,25 mm.
3. Les bords du morceau prennent la température du modèle complet.
4. Pour les autres composants, qui chauffent peu, on donne la température de la carte sous leurs pattes.

## Contrôles

- **Elmer :** même morceau de carte et même composant. Échauffement du cœur sur l'eau de 61,3 °C au lieu de 61,9 pour Q1, et de 77,5 °C au lieu de 79,5 pour F16.
- **Maille :** de 0,5 à 0,2 mm, le résultat bouge de moins de 1 °C sur Q1 et de 1,3 °C sur F16.
- **Taille du morceau :** 20 mm au lieu de 28 change moins de 1 °C.

## Ce qui pourrait changer le résultat (à 22 A)

| Hypothèse modifiée | Q1 | F1 (cœur) | F16 (cœur) |
|---|---|---|---|
| Référence | 93 °C | 135 °C | 119 °C |
| Sans vias sous la semelle | 98 °C | | |
| Tube du fusible très isolant (1,5 W/mK) | | 176 °C | 134 °C |
| Tube du fusible conducteur (20 W/mK) | | 100 °C | 106 °C |
| 13 A dans ce moteur | | | 134 °C |
| 25 A à l'entrée | | 151 °C | |

## Correction d'une erreur trouvée ici

En préparant cette étape, j'ai vu que le courant du fusible F8 était compté trop haut dans les étapes 09, 11, 12 et 13 : 6,3 A au lieu de 3,6 A, soit 0,3 W de trop. F8 paraissait à 105 °C au lieu de 93 °C.

J'ai refait les calculs des étapes 09, 11 et 12 avec la bonne valeur, à 22 A :

- **Étape 09 :** le point chaud de la carte sur plaque froide baisse de 2 °C (102 °C annoncés, environ 100 °C en réalité). Sans plaque, la baisse est de moins de 1 °C.
- **Étape 11 :** le point chaud de la carte baisse de 2 °C. Les convertisseurs ne changent pas.
- **Étape 12 :** Q1 baisse de 0,4 °C et les convertisseurs de 0,1 °C.

En usage normal, l'écart est de 0,1 °C au plus. L'étape 13, qui suit les convertisseurs, n'a pas été relancée. Toutes les conclusions restent valables, et les anciennes valeurs étaient légèrement pessimistes. Les fichiers des étapes 09 à 13 sont restés tels quels ; seul le script de ce dossier est corrigé.

## Hypothèses

- Intérieur des composants simplifié : puce de 5 × 5 mm dans Q1 et Q2, tube de fusible en céramique à 3 W/mK, shunt avec une bande résistive à 20 W/mK.
- Pertes de l'étape 08, supposées fixes. En réalité, Q1 et Q2 chauffent un peu plus quand ils sont chauds.
- Les petits fusibles (F2 à F9) ne sont pas zoomés : seule la carte sous eux est donnée, 102 °C au plus (F5) pour 125 °C permis.

## Limites

- La limite de 125 °C des fusibles est celle de leur environnement, pas de leur cœur.
- Les limites de la LED (−55 à +85 °C) et du XT60 (−20 à +120 °C) viennent de distributeurs, pas de la fiche du fabricant : à confirmer.
- Le contact entre les broches du XT60 et le câble n'est pas simulé. Un connecteur mal enfoncé chauffe beaucoup plus.
- Au banc : thermocouple sur Q1, F1, F16, C301 et D53.

## Sources

- Datasheets : [CSD19536KTT](https://www.ti.com/product/CSD19536KTT), [LM74930-Q1](https://www.ti.com/product/LM74930-Q1), Vishay WSK2512, Eaton 1025HC, Littelfuse 451/453, TI INA228, OmniOn QSDW050A0B
- [AP2112K](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/diodesincorporated/E0/2C/AP2112K-3.3TRG1.pdf) : −40 à +85 °C ambiants
- [LED LTST-C170KGKT, page LCSC](https://www.lcsc.com/product-detail/Light-Emitting-Diodes-LED_LTST-C170KGKT-green_C98221.html)
- [XT60PW-F, page TME](https://www.tme.eu/en/details/xt60pw-f/dc-power-connectors/amass/)
- [EEU-FR1E102, page DigiKey](https://www.digikey.com/en/products/detail/panasonic-industry/EEU-FR1E102/2433558) : 10 000 h à 105 °C
- [100ZLJ150M12.5X20, page DigiKey](https://www.digikey.de/en/products/detail/rubycon/100ZLJ150M12-5X20/3564072) : 10 000 h à 105 °C

## Fichiers

- `entrees/composants.py` : relance les calculs et les sensibilités (environ 1 minute)
- `entrees/zoom.py` : modèle 3D local
- `entrees/controle_elmer.py` : même calcul avec Elmer 9.0
- `entrees/caisson.py`, `bouchon_elmer.py`, `refroidissement.py`, `carte_thermique.py` : modèles des étapes précédentes, courant de F8 corrigé
- `donnees/temperatures_et_limites.csv` : le tableau des marges
- `donnees/carte_sous_chaque_composant.csv` : tous les composants de la carte
- `donnees/zoom_et_sensibilites.csv`, `controle_elmer.csv` : zoom, variantes et contrôle
- `donnees/coupe_*.csv` : températures des coupes de Q1, R1, F1 et F16
