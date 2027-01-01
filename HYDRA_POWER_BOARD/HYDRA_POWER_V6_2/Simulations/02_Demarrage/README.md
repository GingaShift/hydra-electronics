# 02. Démarrage : Q1 supporte-t-il la charge des condensateurs ?

**Résultat : oui.** En temps normal, la carte arrive à 48 V en 43 ms avec 0,53 A, et Q1 utilise 25 % de sa limite continue. Avec les tolérances les plus défavorables et 56 V en entrée, il en utilise 57 %.

**Condition :** rien ne doit tirer beaucoup de courant sur le 48 V pendant la montée. À 1 A de plus, Q1 tient (68 %). À 2 A, il dépasse sa limite continue (112 %). Les moteurs s'arment donc après la montée, et le délai réel des deux TRACO est à mesurer au banc.

![Démarrage](figures/02_demarrage.png)

## Ce qui se passe

Au branchement, 454 µF de condensateurs sont vides. S'ils étaient reliés d'un coup, l'appel de courant serait énorme. La puce LM74930 envoie donc un très petit courant (55 µA) vers la grille de Q1, ralentie par C6 (47 nF). La tension monte d'environ 1,2 V par milliseconde. Pendant ce temps, Q1 est à moitié ouvert et chauffe.

## Résultats

| Cas | Montée | Courant max | Chaleur max dans Q1 | Limite continue utilisée | Puce de Q1 |
|---|---|---|---|---|---|
| A. Normal, 48 V | 43 ms | 0,53 A | 25 W | 25 % | 63 °C |
| B. Montée la plus rapide, 56 V | 33 ms | 0,97 A | 53 W | 57 % | 65 °C |
| C. Montée la plus lente, 56 V | 78 ms | 0,41 A | 23 W | 25 % | 63 °C |
| D. Cas C, les deux TRACO à pleine charge, délais typiques (35 et 100 ms) | 77 ms | 4,4 A | 56 W | 26 % | 67 °C |
| E. Cas C, les deux TRACO deux fois plus rapides (17,5 et 50 ms) | 77 ms | 6,2 A | 159 W | 112 % | 77 °C |
| F1. Charge anormale de 1 A | 43 ms | 1,5 A | 70 W | 68 % | 68 °C |
| F2. Charge anormale de 2 A | 43 ms | 2,5 A | 115 W | 112 % | 73 °C |
| F3. Charge anormale de 3 A | 43 ms | 3,5 A | 159 W | 155 % | 78 °C |

La puce reste loin de 175 °C, mais ce n'est pas le bon critère : la zone de sécurité mesurée par TI est plus stricte que le calcul de température. C'est elle qui décide.
La comparaison se fait avec la limite **continue**, alors que la montée dure moins de 0,1 s. C'est donc un choix prudent : dépasser 100 % ne veut pas dire que Q1 casse, mais que la marge n'est plus garantie.

## Les deux TRACO démarrent-ils pendant la montée ?

La broche ARM ne les coupe pas : ils démarrent seuls quand la tension est suffisante. Les cas A, B et C ne comptent **pas** leur consommation.

- Seuil de démarrage pris au plus bas : 15,6 V, atteint après 16 ms (cas normal) ou 25 ms (rampe lente).
- Délais typiques de TRACO : 35 ms pour le 12 V auxiliaire (TEP 150-4812WI), 100 ms pour le 5 V (TEQ 40-4811WIR). Le premier module démarre donc vers 51 ms, après la fin de la montée normale (43 ms).
- Dans la rampe la plus lente, le 12 V auxiliaire démarre avant la fin. Même à pleine charge, Q1 reste à 26 % (cas D).

TRACO ne donne pas de délai minimal. Délai commun à partir duquel Q1 reste sous sa limite continue :

| Charge des deux TRACO | Rampe normale | Rampe la plus lente |
|---|---|---|
| Pleine charge, 215 W absorbés | 8,9 ms | 21,9 ms |
| Moitié, 107 W absorbés | 4,1 ms | 13,1 ms |

**À mesurer au banc :** le temps entre 15,6 V et le démarrage de chaque TRACO. Au-dessus de 22 ms, tout est couvert. Détails dans `donnees/delai_TRACO.csv`.

## Et si les moteurs sont déjà armés ?

La Main Board garde les moteurs coupés au démarrage. Mais avec le cavalier JP1, au banc, les convertisseurs moteurs pourraient partir dès 35 V, avant la fin de la montée. Q1 tolère alors jusqu'à environ 300 W au total dans le pire cas (99 % de sa limite continue, montée la plus lente). **Consigne : au banc, brancher la carte sans charge moteur, puis armer après la montée.**

## Branchement à chaud du câble

Quand on branche 48 V d'un coup, le câble et C1 créent un pic. Il atteint 69 à 70 V avec les TVS typiques, et 73 V avec des TVS au seuil le plus haut. Q1 et C1 supportent 100 V. La puce de protection ne voit pas ce pic directement : ses broches de puissance sont après Q1, et son alimentation passe par 1 kΩ et une zener de 62 V. L'étape 05 traite les pics plus énergiques.

## Méthode et hypothèses

1. Câble : 0,21 Ω et 50 µH (données d'Eden, section à confirmer). Variantes de 20 et 100 µH pour le branchement à chaud.
2. Q1 et Q2 : modèle de l'étape 01. LM74930 : modèle de comportement, 39, 55 ou 75 µA selon sa datasheet, tension de grille limitée à 11,1 V.
3. Tolérances : C6 ± 10 %, condensateurs + 20 %.
4. Boîtier de Q1 supposé à 60 °C. Limite de TI réduite en proportion (115/150).
5. TRACO : 170 W (12 V, 12,5 A, rendement 88 %) et 44 W (5 V, 8 A, rendement 90 %) absorbés d'un coup, donc plus sévère que la réalité.
6. Contrôle : résultats identiques à 0,02 % près avec un pas de calcul quatre fois plus fin. Le calcul à la main donne 41 ms, 0,53 A et 0,52 J, la simulation 43 ms, 0,53 A et 0,52 J.

## Limites

- Valeurs simulées, à confirmer au banc avec un oscilloscope (tension de sortie et courant d'entrée).
- Le démarrage sur un court-circuit est traité à l'étape 04.

## Fichiers

- `entrees/*.cir` : un circuit ngspice par cas
- `donnees/*.csv` : courbes complètes, `resume.csv` pour le tableau, `branchement_a_chaud.csv` pour les pics
