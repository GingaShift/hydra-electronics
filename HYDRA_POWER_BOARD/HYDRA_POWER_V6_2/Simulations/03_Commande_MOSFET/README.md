# 03. Commande : Q1 et Q2 s'ouvrent-ils et se ferment-ils franchement ?

**Résultat : oui.** Q1 reste bien fermé au branchement, s'ouvre à fond, et coupe 25 A en moins d'une microseconde. Aucun composant ne dépasse sa limite.

![Commande](figures/03_commande.png)

## Résultats

| Contrôle | Simulé | Limite | Verdict |
|---|---|---|---|
| Tension de grille de Q1 quand on branche le câble, sans aucun maintien de la puce | 0,35 V | 2,1 V (seuil minimal) | bon |
| Tension de grille à l'état passant (donnée du LM74930) | Q1 : 10 à 14,5 V ; Q2 : 9,2 à 14 V | 6 V pour bien conduire, 20 V maximum | bon |
| Temps pour couper 25 A, puce la plus faible | 0,8 µs (1,2 µs avec une grille à 14,5 V) | aussi court que possible | bon |
| Énergie dans Q1 pendant la coupure | 0,02 mJ | négligeable | bon |
| Pic de tension à l'entrée, deux TVS | 74 V | 100 V | bon |
| Pic avec une seule TVS au seuil le plus haut | 83 V | 100 V | bon |
| Chaleur par MOSFET à 25 A | 1,2 W à 25 °C, 2,1 W à 125 °C (2,5 W au maximum) | traité en thermique | à suivre |

## Ce qu'il faut comprendre

- **R10 est utile.** C6 ralentit l'ouverture au démarrage, mais il ralentirait aussi la fermeture. R10 (1 kΩ) l'isole : sans elle, la coupure prendrait 4,3 µs au lieu de 0,8 µs, avec environ six fois plus d'énergie dans Q1.
- **Le câble réagit à la coupure.** Son inductance (50 µH) pousse le courant quelques dizaines de microsecondes de plus. Les TVS l'absorbent : environ 41 mJ ici.
- **Q1 et Q2 chauffent un peu, tout le temps.** Au total, 2,4 à 5 W à 25 A. Cette valeur sert d'entrée à l'étape 08.

## Méthode et hypothèses

1. Modèles de l'étape 01, puce à 60 °C pour la coupure, ngspice 42.
2. LM74930 : 55 µA pour ouvrir, 128 mA (minimum garanti) ou 180 mA (typique) pour fermer.
3. Câble 0,21 Ω et 50 µH, courant de 25 A établi avant la coupure.
4. TVS : seuil de 67,8 V (milieu de la plage) et 0,21 Ω pour deux ; 71,2 V et 0,42 Ω pour une seule, valeurs tirées de sa datasheet (93,6 V à 53,4 A).
5. Branchement à chaud testé avec 1 et 50 µH, en 48 et 56 V.
6. Résistance maximale : valeur du modèle multipliée par 1,2, comme le rapport maximum/typique de la datasheet à 10 V.

## Limites

- Le délai de décision de la puce (4 à 7 µs selon le défaut) s'ajoute au temps de coupure. Il est compté à l'étape 04.
- Les petites inductances des pistes de la carte ne sont pas modélisées. Elles peuvent ajouter un pic très court à mesurer au banc.
- Après la coupure, l'entrée oscille entre 38 et 58 V : la simulation ne contient pas l'amortissement réel du câble, donc c'est pessimiste. L'étape 05 vérifie que la protection ne réagit pas mal à ces oscillations.

## Fichiers

- `entrees/*.cir` : circuits ngspice
- `donnees/resume_coupure.csv`, `branchement_grille.csv`, `pertes_regime_etabli_25A.csv` : tableaux ; les autres CSV sont les courbes complètes
