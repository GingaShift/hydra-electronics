# 04. Surintensité et court-circuit : la carte coupe-t-elle avant de casser ?

**Résultat : oui avec le câble de 50 m, mais avec une correction à faire.** En court-circuit, la tension de grille de Q1 dépasse la limite de la puce LM74930. Une diode Zener de 12 V la ramène dans la zone permise.

![Court-circuit](figures/04_court_circuit.png)

## Résultats

| Situation | Ce que fait la carte | Verdict |
|---|---|---|
| Surintensité lente (35 à 45 A) | Elle coupe en 4,9 ms (3,5 à 8,1 ms selon les tolérances). Q1 ne chauffe presque pas | bon |
| Court-circuit franc, câble de 50 m | Elle coupe en 6 µs environ. Le courant ne dépasse pas 36 A, car le câble le freine | bon pour le courant |
| Même court-circuit, tension de grille de Q1 | 24 V, ou 28 V au pire, pour 15 V permis par la puce et 20 V par le MOSFET | **à corriger** |
| Accélération des moteurs jusqu'à 1070 W | L'entrée reste au-dessus de 38,8 V, donc pas de coupure. La grille monte à 15,4 V, ou 18,8 V au pire | **même correction** |
| Mise sous tension avec un court-circuit franc déjà présent | Q1 utilise 25 à 50 % de sa limite, puis la carte coupe | bon |
| Mise sous tension avec un défaut partiel (0,1 à 1 Ω) | Q1 dépasse sa limite, jusqu'à 4 fois | **risque de casse** |
| Creux du 48 V pendant que les moteurs tirent | Q1 utilise jusqu'à 105 % de sa limite dans le pire réglage testé (creux de 0,1 ms) | limite, événement rare |
| Court-circuit au banc avec un câble très court (1 µH) et une alimentation puissante | 257 à 319 A, Q1 dépasse sa limite | **à éviter** |

## Correction 1 : une Zener sur la grille de Q1

C6 ralentit le démarrage, mais il est relié à la masse. Quand la tension de la carte chute, C6 garde sa charge et pousse la grille trop haut.

- **Ajout proposé :** D4, Zener 12 V, par exemple MMSZ5242BT1G (onsemi, SOD-123, même famille que D2). Cathode sur HG, anode sur COMMON.
- **Effet simulé :** 13,2 V au lieu de 24 V en court-circuit, 13,8 V dans le pire cas, 11,9 V pendant une accélération. Le démarrage normal ne change pas (45 ms, 0,53 A).
- **Sur un premier prototype V6.1,** elle peut être soudée directement entre la grille et la source de Q1.

**Incertitude :** la datasheet ne dit pas si la puce limite déjà cette tension en interne. TI utilise le même montage, sans Zener, dans son exemple. La diode reste une protection simple et peu coûteuse. TI la recommande pour les MOSFET dont la grille supporte moins de 15 V.

## Correction 2 : la relance automatique

**Décision d'Eden (31/12/2026) : la carte reste coupée.** La résistance de 100 kΩ sera ajoutée.

Après une coupure, la carte réessaie toutes les 7,5 s environ. Si le défaut est partiel, chaque essai fatigue Q1.
Une résistance de 100 kΩ en parallèle avec C5 bloque la carte jusqu'à ce qu'on coupe le 48 V en surface (datasheet, section 7.3.5).

- Avec blocage : Q1 est protégé des essais répétés, mais une coupure par erreur arrête le ROV jusqu'à une action en surface.
- Sans blocage : le ROV repart seul, mais Q1 peut casser sur un défaut partiel.

Le blocage ne protège pas le tout premier essai.

## Règles au banc

1. Première mise sous tension avec une alimentation limitée à 0,2 A, comme dans le protocole de LIRE_AVANT_TOUT.md.
2. Ne pas tester de court-circuit franc avec des câbles courts et une alimentation puissante. Utiliser le vrai câble, ou au moins 5 µH en série.

## Quelles pièces voient le pic de tension ?

Pendant le pic (75 V ici, 83 V avec une seule TVS à l'étape 03), Q1 est ouvert. Tout ce qui est après lui reste à la tension de la carte.

| Élément | Tension vue | Maximum absolu | Verdict |
|---|---|---|---|
| LM74930, broches A et OUT (nœud COMMON) | 43 V à 48 V | 70 V | protégées par Q1 |
| LM74930, broches C, CS+, CS−, ISCP | 43 V à 48 V | 70 V | protégées par Q1 |
| LM74930, broche VS, derrière R2 (1 kΩ), C3 et D2 | 45 V à 48 V ; D2 bloque vers 62 V | 70 V | bon |
| LM74930, broches UVLO et OV, derrière les ponts diviseurs | environ 1 V | 70 V | bon |
| U10 (INA228) | 43 V à 48 V | 85 V | bon |
| TRACO TEP 150 et TEQ 40 | 43 V à 48 V | 100 V pendant 1 s | bon |
| OmniOn QSDW050 | 43 V à 48 V | 75 V en continu, 100 V pendant 100 ms | bon |
| Q1, C1 | 75 à 83 V | 100 V | bon |

**La puce n'est donc pas la limite pour ce pic.** Cette conclusion suppose Q1 en bon état et déjà ouvert. Une surtension qui arrive pendant que Q1 conduit est traitée à l'étape 05.

## Et les fusibles ?

La coupure électronique agit avant tous les fusibles 48 V. Un court-circuit dans une seule branche arrête donc **tous** les moteurs, pas seulement la branche en défaut.
F1 (30 A) reste le secours si Q1 casse en court-circuit : avec 228 A au plus dans le câble, il fond en 2 ms environ (I²t typique de 112 A²s). Son pouvoir de coupure de 500 A en 72 V DC suffit. C'est un calcul à la main.

## Méthode et hypothèses

1. Circuit complet dans ngspice 42 : câble (0,21 Ω, 50 µH), TVS, Q1, Q2, 454 µF, charges à puissance constante.
2. LM74930 représenté par son comportement : seuils et délais de la datasheet (SNOSDF6), pas par le modèle de TI.
3. Q2 simplifié en diode idéale de 2,3 mΩ.
4. Au démarrage, la puce coupe à 20 mV (20 A). La datasheet ne dit pas clairement si R9 décale aussi ce seuil. Avec 42 A, même un court-circuit franc dépasserait la limite de Q1 (179 %). À vérifier auprès de TI ou au banc, avec un courant limité.
5. Limite de Q1 : SOA de TI, boîtier à 60 °C, pour une impulsion rectangulaire de même puissance maximale et de même énergie. Sous 100 µs, la courbe 100 µs est utilisée.
6. Arrêt des convertisseurs moteurs pris à 31 V, le minimum de la datasheet.

## Limites

- Les inductances des pistes ne sont pas modélisées. Un pic de quelques dizaines de nanosecondes est possible.
- L'équivalence avec la SOA est une approximation d'ingénieur. Un essai réel reste nécessaire.
- L'amortissement du câble (100 Ω en parallèle de son inductance) est une hypothèse.

## Fichiers

- `entrees/*.cir` : circuits ngspice
- `donnees/resume_court_circuit.csv`, `resume_surintensite.csv`, `demarrage_sur_defaut.csv`, `creux_48V.csv`, `echelon_de_charge.csv` : tableaux
- Autres CSV : courbes complètes. « V61 » = carte actuelle, « zener » = avec la correction, « grille_max » = pilote à 14,5 V
