# Commande du matériel — stix v0.1.0

Liste du 2026-12-09, pour assembler **1 barre** de test, puis la série de **15 barres**. Les profilés alu et les cartes sont déjà en route. Les tailles viennent du modèle 3D (`mechanical/3d/fusion_stix.py`) et de `DESIGN.md`.

## Matériel

Les quantités « 15 barres » visent la série (3 chaînes de 5 barres). Les cartes de cette série demandent une nouvelle commande JLC (panneau 3 barres, `hardware/fab/v0.1.0-r6-3barres-jlcpcb/`), à faire après correction des cercles Cmts.User (voir `HANDOFF.md`).

| ✓ | Article | Spécification | Par barre | Pour 1 barre | Pour 15 barres | Remarque |
| --- | --- | --- | --- | --- | --- | --- |
| ☐ | Alim 48 V | Mean Well **LRS-100-48** (1 barre), **LRS-200-48** (2 barres) ou **HLG-480H-48** (5 barres) | \~70 W max | 1 × LRS-100-48 | **3 × HLG-480H-48** (une par chaîne, \~1 050 W au total) | **Ne jamais dépasser 50 V** (TVS SMBJ51A) ; les cartes démarrent à partir de 36,3 V. Le potentiomètre des LRS monte à 52,8 V : le laisser sur 48 V. |
| x | XT30 mâle, pour carte | **XT30UPB-M** (Amass) | 2 | 2 (+2 de rechange) | 30 (+5 de rechange) | Soudé à la main (J401) |
| x | XT30 femelle, pour câble | **XT30U-F** | — | 2 | 30 | 2 par câble ; une chaîne de 5 barres = 5 câbles (alim → barre 1, puis entre barres) |
| A | Bouchon XT30 | **XT30U-F** femelle sans fil (ou capuchon XT30 en silicone) | 1 | 1 | 15 | Sur le connecteur libre en bout de chaîne : ses broches mâles sont **sous 48 V**. Un par barre, pour que n'importe laquelle puisse finir une chaîne ou servir seule |
| ☐ | Câble entre barres / alim | Silicone **16 AWG**, rouge + noir | — | 1 câble (alim → barre) | 15 câbles | Longueur selon l'installation. Plus grosse section qui rentre dans les cosses du XT30 |
| x | Bus 48 V dans la barre | Silicone **18 AWG** (ou **16 AWG** s'il passe dans le profilé), rouge + noir | 2 × 1,5 m | 1,5 m de chaque couleur | 22,5 m de chaque couleur (rouleaux de 25 m) | Les deux fils font la longueur de la barre. Le passage dans le profilé reste à définir : le 18 AWG silicone (Ø \~2 mm) se loge mieux |
| ☐ | Fils carte → rubans | Silicone **20 AWG**, rouge + noir | \~1 m de chaque couleur | \~1 m de chaque couleur | \~15 m de chaque couleur | Pastilles FRONT / REAR (+12 V et masse, jusqu'à \~3 A par ruban) |
| ☐ | Fil DATA | Silicone **24 AWG** | \~0,5 m | \~0,5 m | \~10 m | Pas soudé sur B2 |
| ☐ | Fils de liaison entre morceaux de ruban | Silicone **20 AWG** (+12 V, masse) et **24 AWG** (DATA) | 4 liaisons × 3 fils (\~0,3 m par fil) | \~0,5 m par couleur | \~5 m par couleur | De chaque côté du XT30, et du capot vers l'alu. Peut se prendre dans les mêmes rouleaux que les fils carte → rubans et DATA |
| ☐ | Inserts à chaud M2.5 | **M2.5 × 4 mm**, Ø ext. \~3,5 mm | 6 | 6 (plus petit lot) | 90 (lot de 100) | Vis de carte H1–H3 |
| ☐ | Inserts à chaud M3 | **M3 × 5,7 mm**, Ø ext. 4,6 mm (trou de 4,0) | 8 | 8 (plus petit lot) | 120 (lot de 150, ou 2 × 100) | Fixation latérale, à H1 et H2 |
| ☐ | Vis de carte | **M2.5 × 6, tête fraisée** (ISO 10642 / DIN 7991) | 6 | 6 | 90 (lot de 100) | Par l'avant, à travers la cloison alu ; la tête dépasse d'environ 0,5 mm sous le ruban avant |
| ☐ | Vis de fixation | **M3 × 8 à 10** | 8 | 8 | 120 (lot de 150) | Longueur selon les pattes de fixation |
| C | Ruban LED | **WS2814 12 V RGBW**, 84 LED/m (28 px/m), 12 mm, blanc froid | 80 px = 2,86 m | **1 rouleau de 5 m** (BTF : 2 rouleaux minimum) | **10 rouleaux de 5 m** (9 au strict minimum) | 41 px devant, 31 dans l'alu, 2 × (3 + 1) sur les capots. 15 barres = 1 200 px = 42,9 m ; le 10e rouleau couvre les chutes de découpe |
| x | Pad thermique | Silicone isolant **0,5 mm** | 2 × (15 × 50 mm) | 1 feuille de 100 × 100 mm | 3 feuilles de 100 × 100 mm | Sous le buck 12 V ; 12 morceaux par feuille |
| x | Kapton | Ruban polyimide **15 mm** de large, \~0,06 mm d'épaisseur | \~0,3 m | 1 rouleau | 1 rouleau (33 m) | Tout le dessous de la carte sauf sous le pad thermique (broches XT30 et bus en 48 V contre l'alu) |
| ☐ | Fusible du bus | **10 A** + porte-fusible | — | 1 | 3 (un par chaîne) | À la sortie de l'alim |
| ☐ | Filament | **ABS ou ASA noir** | 2 capots + 2 embouts (\~30 g, estimation) | 1 bobine | 1 bobine de 1 kg (\~0,5 kg utilisés) | Si les pièces sont imprimées soi-même |
| ☐ | Câble USB-C | Câble de **données** | — | 1 | 1 | Pour flasher WLED sur B1 |
| ☐ | Consommables | Gaine thermo (assortiment), étain, flux | — | 1 de chaque | 1 de chaque, plus gros conditionnement |  |
| ☐ | Fixation | Pattes ou anneaux de suspension | — | selon l'accroche | selon l'accroche | Se vissent dans les inserts M3 |

## Outillage

| ✓ | Outil | Pour quoi faire |
| --- | --- | --- |
| ☐ | Pince à dénuder | Tous les fils, du 16 au 24 AWG |
| ☐ | Fer à souder **≥ 60 W**, panne large | XT30 + 16 AWG (ça pompe beaucoup de chaleur) |
| ☐ | Pannes pour inserts M2.5 / M3 | Pose des inserts dans l'ABS |
| ☐ | Scie (à métaux ou à onglet) | Couper le profilé à 1 429,5 mm |
| ☐ | Lime ou Dremel | Retirer les pattes arrière (181 mm à chaque bout), encoche USB-C |
| ☐ | Foret de 2,7 mm + fraise conique à 90° | Trous des vis de carte dans la cloison alu |
| ☐ | Ébavureur | Avant le Kapton : une bavure peut le percer au serrage |

## Chaînage

- **5 barres au maximum** sur une même chaîne, rubans à 100 % en blanc complet : environ 1,46 A par barre sous 48 V, soit **7,3 A** à l'entrée.
- La limite vient du cuivre de passage du bus sur la carte (pastilles J402, \~7,5 A). Le XT30 (15 A) et le câble 16 AWG ont de la marge ; la chute de tension (\~1 à 1,5 V sur 5 barres) n'est pas un problème.
- Au-delà : une deuxième injection depuis l'alim (en étoile, ou par les deux extrémités).

## Points encore ouverts

- Cotes exactes des inserts : mettre les trous du modèle aux cotes de la marque achetée (Ruthex, CNC Kitchen…).
- Passage des 2 fils du bus 48 V dans le profilé.
- Fixation de l'embout ABS de 24 mm (sans doute imprimé d'une seule pièce avec le capot).
- Côté source du 48 V sur un XT30 mâle : les broches sous tension sont protégées par le boîtier, mais la convention veut une femelle côté source.
