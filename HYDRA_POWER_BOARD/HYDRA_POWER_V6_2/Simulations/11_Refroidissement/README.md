# 11. Refroidissement : quelle plaque et quel pad ?

**Montage proposé :** une plaque d'aluminium 6061-T6 de 300 × 80 × 8 mm, posée sur les trois convertisseurs et **serrée sur les deux bouchons**, avec un pad thermique isolant sous Q1, Q2 et F1.

Au maximum (22 A), avec tous les équipements sur la plaque et des bouchons à 40 °C, les convertisseurs restent à 83 °C pour 100 °C permis. Q1 est à 92 °C, contre 120 °C sans pad. En usage normal, la carte ne dépasse pas 69 °C.

**Un seul bouchon ne suffit pas** si les ESC et les TRACO chauffent aussi la plaque : 156 °C sur les convertisseurs.

C'est une simulation, pas une mesure. **Les bouchons et l'air sont supposés à 40 °C.** L'étape 12 le confirme pour les bouchons, dans une eau à 30 °C. L'air monte à 57 °C : Q1 est alors à 94 °C et la carte à 106 °C au plus.

![Refroidissement](figures/11_refroidissement.png)

## Ce que la méca doit retenir

| Pièce | Proposition | Pourquoi |
|---|---|---|
| Plaque | Aluminium 6061-T6, 8 mm d'épaisseur, 80 mm de large, d'un bouchon à l'autre | C'est la section qui compte : 60 mm × 8 mm donne le même résultat que 80 mm × 6 mm |
| Liaison aux bouchons | Vissée des deux côtés, graisse thermique, au plus 0,1 K/W par côté | Un côté mal serré (1 K/W) fait monter les convertisseurs de 83 à 103 °C |
| Pad des convertisseurs | 1 mm, 3 W/m·K, sur toute la semelle | 2 mm ne coûte que 1,4 °C |
| Pad sous Q1, Q2 et F1 | 43 × 22 mm, 2 mm, 3 W/m·K, **isolant** | Le cuivre au-dessus est au 48 V |
| Équerre en aluminium | Relie ce pad à la plaque, au plus 3 K/W, par exemple 40 × 5 mm de section sur 60 mm | Fait gagner 28 °C sur Q1 |

La plaque pèse environ 520 g.

**À vérifier en CAO :** la carte fait 86 mm de large dans un tube de 101,6 mm. Le passage de l'équerre au bord de la carte est serré. L'alternative est une deuxième plaque, de 3 mm, sous la carte : Q1 descend à 64 °C.

**À vérifier au montage :** un bouchon doit rester démontable. La liaison du deuxième côté doit donc se serrer après la fermeture, ou se faire par un pad comprimé.

## Résultats au maximum (22 A), tous les équipements sur la plaque

| Montage | Convertisseurs (100 °C permis) | Q1 | Point le plus chaud de la carte |
|---|---|---|---|
| 8 mm, un seul bouchon, avec pad | 156 °C | 120 °C | 159 °C |
| 4 mm, deux bouchons, avec pad | 112 °C | 113 °C | 118 °C |
| 6 mm, deux bouchons, avec pad | 93 °C | 99 °C | 106 °C |
| 8 mm, deux bouchons, **sans pad** | 83 °C | 120 °C | 123 °C |
| **8 mm, deux bouchons, avec pad** | **83 °C** | **92 °C** | **100 °C** |
| 10 mm, deux bouchons, avec pad | 77 °C | 87 °C | 96 °C |

Si la plaque ne porte que la Power Board, un seul bouchon peut suffire : 88 °C sur les convertisseurs avec 8 mm. Il faut alors un autre chemin pour la chaleur des ESC et des TRACO.

## Ce qui pourrait changer le résultat (montage proposé, maximum)

| Hypothèse modifiée | Convertisseurs | Q1 | Point le plus chaud |
|---|---|---|---|
| Référence | 83 °C | 92 °C | 100 °C |
| Deuxième bouchon mal serré, 1 K/W | 103 °C | 99 °C | 109 °C |
| Contact des deux bouchons, 0,3 K/W | 92 °C | 99 °C | 106 °C |
| Air 20 °C plus chaud que les bouchons | 86 °C | 96 °C | 109 °C |
| Moins d'échange avec l'air, 5 W/m²K | 85 °C | 95 °C | 110 °C |
| Pad de 3 mm au lieu de 2 | 83 °C | 93 °C | 101 °C |
| Pad de 1,5 W/m·K au lieu de 3 | 83 °C | 93 °C | 101 °C |
| Équerre à 3 K/W au lieu de 1,8 | 83 °C | 94 °C | 101 °C |

Le serrage sur les bouchons compte beaucoup plus que la qualité du pad.

## Choix du pad

Exemple : Bergquist (Henkel) GAP PAD TGP 3000, 3,0 W/m·K, de 0,25 à 3,2 mm, isolement supérieur à 3 000 V alternatifs, UL 94 V-0 ([datasheet](https://static.chipdip.ru/lib/186/DOC050186151.pdf)). C'est une piste, pas une commande : disponibilité et prix à vérifier.

Aucune broche ne traverse la carte dans la zone du pad (x de 20 à 63 mm, y de 41 à 63 mm depuis le coin de la carte). Ailleurs, des broches dépassent sous la carte : garder l'équerre à distance.

## Méthode

1. La carte vient du modèle de l'étape 09, avec les pertes de l'étape 08.
2. Une plaque d'aluminium (167 W/m·K), calculée en deux dimensions, reçoit la chaleur des trois convertisseurs et la mène aux bouchons.
3. Les 71 W des autres équipements (ESC, TRACO, calculateurs) sont répartis uniformément sur la plaque.
4. Nous avons fait varier l'épaisseur, le nombre de bouchons, les pads et les contacts.

## Contrôles

- **Elmer, 3D, plaque seule :** 49,2 °C d'échauffement contre 48,0 dans notre modèle avec un bouchon, 20,6 contre 20,2 avec deux. L'écart vient de l'épaisseur de la plaque, que le modèle en deux dimensions ignore.
- **Énergie :** 118,9 W entrent, 118,9 W sortent, dont 103 par les bouchons.
- **Pas de calcul :** entre 1 mm et 0,5 mm, 1 °C d'écart au plus.

## Hypothèses

- Bouchons et air à 40 °C. Ajouter l'écart partout si la vraie valeur est différente.
- Cœur du convertisseur vers sa semelle : 0,85 K/W (non donné par OmniOn).
- Contact plaque-bouchon : 0,1 K/W par côté. Équerre : 1,8 K/W. Bloc sous le pad à température uniforme.
- Les ESC et les TRACO sont bien fixés sur la plaque. Leur position réelle n'est pas connue.

## Limites

- Les valeurs sont celles des pastilles. Le cœur des composants est traité à l'étape 10.
- Les pertes de Q1, Q2 et du cuivre augmentent avec la température. Ce bouclage n'est pas compté.
- Les pads sont supposés parfaitement appliqués. Un pad mal serré est traité à l'étape 15.
- Le résultat dépend des pertes des ESC (4 % supposés).

## Fichiers

- `entrees/refroidissement.py` : modèle complet, à lancer sur le fichier `.kicad_pcb`
- `entrees/carte_thermique.py` : modèle de la carte (copie de l'étape 09)
- `entrees/controle_elmer.py` : contrôle 3D avec Elmer 9.0
- `donnees/epaisseur_et_bouchons.csv`, `sensibilites_montage_retenu.csv`, `comparaison_pads_1_bouchon.csv`
- `donnees/controle_elmer.csv`, `controle_du_pas.csv`
- `donnees/cartes_2mm.npz` : cartes de température de la page animée (format numpy)

Dans les fichiers, les valeurs sont des échauffements : ajouter la température des bouchons.
