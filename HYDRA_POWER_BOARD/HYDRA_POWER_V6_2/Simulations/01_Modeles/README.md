# 01. Validation du modèle du MOSFET (Q1 et Q2)

**Résultat : le modèle reproduit la datasheet assez bien pour les étapes 02 à 06.**
C'est un modèle construit par nous depuis la datasheet, **pas** le modèle officiel de TI. Les deux ont été comparés (voir plus bas) et c'est le nôtre qui est retenu.

![Modèle et datasheet](figures/01_modele_vs_datasheet.png)

Traits : modèle dans ngspice 42. Points : courbes de la datasheet TI SLPS540C.

| Grandeur (25 °C sauf mention) | Datasheet, typique | Modèle |
|---|---|---|
| Résistance passante à 10 V, 100 A | 2,0 mΩ | 1,95 mΩ |
| Résistance passante à 6 V, 100 A | 2,2 mΩ | 2,22 mΩ |
| Résistance passante à 10 V, 125 °C | 3,5 mΩ (lue sur courbe) | 3,38 mΩ |
| Tension de grille de 2 à 190 A | courbe | écart de 3 mV au plus |
| Charge de grille à 10 V | 118 nC | 118 nC |
| Tension de seuil à 250 µA | 2,5 V | 2,2 V |

## Méthode

1. Lecture des courbes vectorielles de la datasheet (transfert, résistance, charge de grille, capacités, diode).
2. Ajustement des paramètres d'un modèle VDMOS par moindres carrés, avec ngspice.
3. Nouvelle simulation avec les paramètres arrondis, puis comparaison.

## Comparaison avec les modèles officiels de TI

Modèle TI du CSD19536KTT (SLPM159, téléchargé le 31/12/2026 avec l'accord d'Eden), lancé dans ngspice en mode compatible PSpice.

| Grandeur (25 °C) | Datasheet | Notre modèle | Modèle de TI |
|---|---|---|---|
| Résistance passante à 10 V | 2,0 mΩ | 1,95 mΩ | 2,05 mΩ |
| Résistance passante à 6 V | 2,2 mΩ | 2,22 mΩ | 2,18 mΩ |
| Charge de grille à 10 V | 118 nC | 118 nC | 102 nC |
| Écart de tension de grille, de 2 à 180 A | référence | 3 mV au plus | 23 à 228 mV |

Le modèle de TI calcule ses capacités à partir de la tension du drain par rapport à la masse. Or, sur notre carte, le drain de Q1 reste à 48 V et c'est sa source qui monte. Essai de contrôle, 40 V de variation : 2,96 nC échangés sur la grille quand le drain bouge, 0 nC quand c'est la source. Il ne convient donc pas pour simuler le démarrage de Q1.

Adaptations faites pour ngspice, sans changer les valeurs : paramètres remplacés par leurs nombres, tables de capacités réduites à un point sur six.

Modèle TI du LM74930-Q1 (SNOM787) : **non utilisé**. Sa logique interne est écrite avec des composants numériques propres à PSpice, que ngspice ne lit pas tels quels. La puce est donc représentée par un modèle de comportement construit depuis sa datasheet.

Les fichiers de TI ne sont pas copiés ici (droits réservés). Liens officiels et empreintes SHA-256 des archives :

- https://www.ti.com/lit/zip/SLPM159 : `f69721b50c6f76d3040729ee1a6af845bf62a40cb812a07c255ea3267597f03b`
- https://www.ti.com/lit/zip/SNOM787 : `0ca346480e9cbe99f6a546bfb78a87f8ec79b502e2f8fe577de9bb3684b2cb0a`

## Zone de sécurité (SOA) : point important

La SOA de la datasheet est environ 3 à 4 fois plus stricte, en continu et à 10 ms, que ce que donnerait un simple calcul thermique jusqu'à 175 °C. À 48 V et boîtier à 25 °C, elle autorise environ 2,7 A en continu, 5,3 A pendant 10 ms et 17 A pendant 1 ms.
Les étapes 02 et 04 comparent donc Q1 à la SOA mesurée par TI, et pas seulement à sa température calculée.

## Limites

- Valeurs typiques : la dispersion entre composants sera testée à l'étape 17.
- Sous 2 A, le modèle s'ouvre un peu trop tôt (seuil à 2,2 V au lieu de 2,5 V).
- La capacité grille-drain est simplifiée sous 10 V. La charge de grille totale reste juste à 2 nC près.
- Le réseau thermique est lu à l'oeil sur la figure 4-1.

## Fichiers

- `entrees/CSD19536KTT_HYDRA.lib` : modèle et réseau thermique
- `entrees/*.cir` : circuits d'essai, utilisables avec ngspice
- `donnees/*.csv` : courbes de la datasheet, de notre modèle et de celui de TI
