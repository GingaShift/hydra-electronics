# 06. Les moteurs : le 48 V et le 12 V restent-ils stables ?

**Résultat : oui, si le logiciel limite les moteurs.** L'alimentation est stable avec le câble de 50 m. Mais la carte ne supporte pas six moteurs à fond, et un arrêt brusque des moteurs hors de l'eau peut faire monter le 12 V.

**Cette étape est indicative.** OmniOn ne fournit pas de modèle de son convertisseur. Le nôtre est un modèle moyen, réglé sur sa datasheet.

![Moteurs](figures/06_moteurs.png)

## Résultats

| Situation | Résultat | Verdict |
|---|---|---|
| Stabilité du 48 V à 1070 W, câble de 50 m | Il faut au moins 139 µF, la carte en a 454 | bon, marge de 3 |
| Même calcul avec une inductance de câble doublée | 279 µF nécessaires | bon, marge de 1,6 |
| Six moteurs de 0 à 11 A, départ instantané | L'entrée descend à 39,2 V (coupure à 37,2 V), le 12 V à 11,2 V | passe de justesse |
| Même départ, inductance du câble doublée | L'entrée descend à 35,1 V | **coupure** |
| Même départ en 10 ms | L'entrée reste à 42,8 V, le 12 V à 12,0 V | bon |
| Deux moteurs d'une branche de 0 à 13 A, départ instantané | Le 12 V descend à 11,1 V | bon |
| Six moteurs à 13 A, auxiliaires à fond, seuil de coupure au plus bas | La carte coupe | **à éviter** |
| Six moteurs à 17 A (maximum des T200 en 12 V) | La carte coupe | **à interdire dans le logiciel** |

## Pourquoi vérifier la stabilité

Un convertisseur consomme une puissance constante. Quand sa tension d'entrée baisse, il tire plus de courant, ce qui la fait encore baisser. Avec un long câble, cela peut créer une oscillation. Les condensateurs de la carte l'empêchent.

Une alimentation de surface avec un câble très peu résistant (0,05 Ω) mais long (50 µH) réduirait cette marge : il faudrait jusqu'à 486 µF. Ce cas ne correspond pas au câble prévu.

## Courant maximal par moteur, six moteurs ensemble

| Auxiliaires | Coupure au seuil typique (29,9 A) | Coupure au seuil le plus bas (24,6 A) |
|---|---|---|
| 60 W | 15,8 A | 13,2 A |
| 120 W | 15,0 A | 12,4 A |
| 214 W (tout à fond) | 13,7 A | 11,1 A |

Le seuil exact dépend des tolérances de la carte. La surintensité doit durer 3,5 à 8 ms pour déclencher la coupure.

## Règles pour le logiciel de la Main Board

1. **Limiter le courant total mesuré par U10 à 22 A**, et réduire les moteurs avant d'y arriver. C'est une proposition, avec environ 10 % de marge sous le seuil le plus bas. Le budget de 25 A fixé par l'équipe est au-dessus de ce seuil (24,6 A) : une carte tombée au bas des tolérances couperait avant 25 A. Le seuil réel se mesure au banc, et la limite pourra alors être relevée.
2. Limiter chaque moteur à 13 A, et à 10 A environ quand les six poussent ensemble avec les auxiliaires à fond (9,8 A calculés pour 22 A au total).
3. Faire varier la commande progressivement : 100 ms au minimum entre l'arrêt et la pleine puissance, dans les deux sens. Le calcul passe déjà avec 10 ms.
4. Passer par zéro avant d'inverser le sens d'un moteur.

Ces règles comptent davantage depuis la décision du 31/12/2026 : après une surintensité, la carte reste coupée jusqu'à la remise du 48 V. **Un dépassement logiciel arrêterait donc tout le ROV.**

## Quand un moteur s'arrête brusquement

L'ESC peut freiner le moteur et renvoyer de l'énergie vers la carte. Dans l'eau, Blue Robotics indique que l'effet est presque indétectable. Hors de l'eau, ses essais ont montré des pics d'environ 30 V sur une batterie 4S.

Si toute cette énergie va dans le condensateur de 1000 µF de la branche :

- 33 mJ suffisent pour atteindre 14,5 V. Le convertisseur peut alors se couper, puis redémarrer seul.
- 240 mJ suffisent pour atteindre 25 V, la limite de ce condensateur.

L'énergie réelle n'est pas connue : elle dépend du moteur, de l'hélice et de l'ESC. La datasheet du convertisseur ne dit pas combien il peut absorber.

- **Règle :** ne jamais arrêter ou inverser brusquement un moteur hors de l'eau, et le faire tourner lentement.
- **Mesure au banc :** 12 V à l'oscilloscope pendant un arrêt, en montant la vitesse par paliers.
- **Correction 6, optionnelle :** prévoir un emplacement de TVS unidirectionnelle par branche 12 V (piste : 5.0SMDJ16A de Littelfuse, référence à vérifier), à monter si la mesure dépasse 16 V.

## Méthode et limites

- `entrees/modele_moteurs.py` : câble (0,21 Ω, 50 µH), 454 µF et 0,05 Ω à l'entrée, 1000 µF et 0,02 Ω (hypothèse) par branche, rendement de 95,5 %, 214 W d'auxiliaires.
- Réglage du convertisseur : creux de 0,52 V pour 0,5 V dans la datasheet (échelon de 12,5 A, 470 µF), retour en 0,6 ms pour 0,7 ms.
- Les condensateurs des ESC ne sont pas comptés, car leur valeur est inconnue. Ils aideraient.
- Le départ instantané est volontairement plus dur que la réalité.
- La coupure basse à 37,2 V n'est pas simulée dans ce modèle. Un creux sous cette valeur est compté comme une coupure.
- Section du câble et courant réel des moteurs à confirmer.

## Sources

- [OmniOn QSDW050A0B](https://www.omnionpower.com/), datasheet Rev. 3.8
- [Blue Robotics, énergie renvoyée par le Basic ESC](https://discuss.bluerobotics.com/t/basicesc-and-reverse-current/4070)
- [Blue Robotics, Basic ESC sur une alimentation](https://discuss.bluerobotics.com/t/new-basic-esc-r3-on-power-supply-no-batteries/2066)
