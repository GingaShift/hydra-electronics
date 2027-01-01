# 13. Mission et ROV hors de l'eau : en combien de temps ça chauffe ?

**Une mission MATE ne pose pas de problème.** Après 15 minutes à 22 A dans une eau à 30 °C, les convertisseurs sont à 79 °C pour 100 °C permis. En usage normal, ils ne dépassent pas 57 °C.

**Hors de l'eau, il faut désarmer les moteurs.** Désarmé et à l'ombre, le ROV peut rester allumé : 61 °C au bout de 4 heures. Moteurs en marche, la limite est atteinte en 13 minutes à 22 A et en 37 minutes en usage normal.

C'est une simulation, pas une mesure. Départ à 30 °C partout, eau et air extérieur à 30 °C.

![Montée en température](figures/13_montee_en_temperature.png)

## Hors de l'eau, à l'ombre, air à 30 °C

| Situation | Chaleur | Convertisseurs à la fin | Air du caisson à la fin | Temps avant 100 °C |
|---|---|---|---|---|
| Désarmé, 4 h | 17 W | 61 °C | 50 °C | jamais |
| Armé, moteurs arrêtés, 4 h | 35 W | 91 °C | 68 °C | jamais, mais marge faible |
| Usage normal, 2 h 30 | 60 W | 126 °C | 90 °C | **37 min** |
| Maximum, 22 A | 119 W | arrêt du calcul à 140 °C | | **13 min** |

## Hors de l'eau, en plein soleil

Le tube est transparent : le soleil chauffe l'intérieur. Avec 23 W de plus :

| Situation | Convertisseurs après 4 h | Temps avant 100 °C |
|---|---|---|
| Désarmé | 96 °C | jamais, mais presque plus de marge |
| Armé, moteurs arrêtés | 123 °C | **40 min** |

## Mission : 5 min de préparation, 15 min dans l'eau, puis sortie

| Mission | Convertisseurs au plus haut | Air au plus haut | Après 20 min hors de l'eau |
|---|---|---|---|
| Usage normal, sorti désarmé | 57 °C | 44 °C | 53 °C |
| 22 A pendant 15 min, sorti désarmé | 79 °C | 54 °C | 61 °C |
| 22 A pendant 15 min, sorti **armé** | 79 °C | 58 °C | 77 °C, et ça remonte |

En 15 minutes, la carte atteint presque son équilibre : 79 °C sur 83 °C. Une mission plus longue ne changerait donc que de 4 °C.

## Ce qu'on en retient

1. **Règle logicielle proposée :** ARM bas dès que le ROV sort de l'eau. Le capteur de profondeur BAR30 peut servir à le détecter.
2. **Essais hors de l'eau :** quelques minutes seulement avec les moteurs, puis désarmer et laisser refroidir.
3. **Garder le ROV à l'ombre** quand il est allumé hors de l'eau.
4. **Ne pas toucher les bouchons sans vérifier.** Hors de l'eau, ils dépassent 60 °C après 33 min armé, 17 min en usage normal et 9 min à 22 A : risque de brûlure.
5. **Surveiller la température avec les INA228.** Chaque INA228 a un capteur de température intégré (±2 °C). La Main Board peut donc lire sept températures de la carte sans composant de plus. Les seuils viendront de l'étape 16.

## Ce qui pourrait changer le résultat

Temps avant d'atteindre 100 °C sur les convertisseurs, hors de l'eau :

| Hypothèse modifiée | Usage normal | Maximum, 22 A |
|---|---|---|
| Référence | 37 min | 13 min |
| Air extérieur à 35 °C, départ à 35 °C | 32 min | 12 min |
| Air extérieur à 20 °C, départ à 20 °C | 50 min | 16 min |
| Échange avec l'air extérieur réduit de 30 % | 34 min | 13 min |
| Masse des deux TRACO comptée | 49 min | 18 min |

Le calcul de référence est prudent : il ne compte pas la masse des TRACO, des ESC, des autres cartes ni des flasques, qui ralentissent la montée.

## Méthode

1. Le modèle est celui de l'étape 12, avec la masse de chaque pièce : carte 64 J/K, convertisseurs 211, plaque 464, bouchons 496 et tube 1 130 J/K.
2. Hors de l'eau, l'échange avec l'air vient de la convection naturelle (Churchill et Chu) et du rayonnement.
3. Le calcul avance par pas de 20 s.
4. Les durées de la mission viennent du règlement MATE : 5 min de préparation, 15 min d'épreuve.

## Contrôles

- **Équilibre :** laissé 2 heures dans l'eau à 22 A, le modèle retrouve les températures de l'étape 12 à 0,1 °C près.
- **Énergie :** à chaque pas, chaleur produite = chaleur stockée + chaleur sortie.
- **Pas de calcul :** 10 s au lieu de 20 s donne 12,8 min au lieu de 13,0.

## Hypothèses

- Montage de l'étape 11, avec les ESC et les TRACO sur la plaque.
- Pas de vent. Un peu de vent refroidit mieux.
- Soleil : 1 000 W/m² sur la surface vue du tube, dont 80 % absorbés à l'intérieur, soit 23 W. Valeur simple, à prendre comme un ordre de grandeur.
- Hors de l'eau, les hélices tournent presque à vide, donc le courant réel devrait être bien plus faible que 22 A. Les cas moteurs en marche sont sévères.
- Chaleur par kg de l'aluminium, du cuivre, du FR4 et de l'acrylique : valeurs usuelles. Masse des convertisseurs : 78 g (datasheet).

## Limites

- Une seule température d'air dans le caisson.
- La vraie mission n'est pas à puissance constante. Le profil réel est à confirmer.
- Les bouchons sont donnés sur leur face externe.

## Fichiers

- `entrees/temps.py` : modèle dans le temps
- `entrees/scenarios.py` : relance les scénarios principaux (environ 2 minutes)
- `entrees/caisson.py`, `bouchon_elmer.py`, `refroidissement.py`, `carte_thermique.py` : modèles des étapes précédentes
- `donnees/mission_*.csv`, `oubli_*.csv`, `hors_eau_*.csv`, `maximum_dans_leau.csv` : températures en °C toutes les 20 s
- `donnees/sensibilites_minutes_avant_100C.csv`
