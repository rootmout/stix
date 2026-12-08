# Commande JLCPCB : stix v0.1.0, révision r6 (2026-12-08)

**Commandée le 2026-12-08** (2e commande, la 1re a été annulée). Première commande annulée : JLC multipliait les quantités du BOM par le nombre de cartes du panneau (« Panel Format » Row 2), alors que le BOM couvre déjà tout le panneau (`_B1`/`_B2`). **Solution : à l'étape Bill of Materials, « File provided as » = « Complete File, just proceed with my own files »** (par défaut « Single Piece, pls help me repeat the data » recopie le BOM/CPL sur chaque carte du panneau). Garder Different Design 1, Panel Format 1 × 2. (« Different Design : 2 » donnait aussi des quantités justes, mais avec 4,06 $ de frais de panneau.) Vérifier à l'étape BOM : 2 MINI-1, 4 LM5013 pour 2 panneaux ; 88 placements par panneau.

**r6** remplace `v0.1.0-jlcpcb` et les révisions r2 à r5. Changements de sérigraphie seulement (la carte reste en v0.1.0) :
- r2 : le logo était en miroir par rapport aux textes du dos (`claude/scripts/logo_flip.py`).
- r3 : logo, URL, version et THERMAL PAD tournés de 180° pour se lire en vue de dessous ; URL centrée sous le logo ; version recentrée sur l'axe de la carte (`claude/scripts/silk_back_rot.py`).
- r4 : second logo au dos, tourné de 90° (2,9 × 14,6 mm), contre le bout côté ESP32 (visible quand la carte dépasse du profilé) ; version déplacée à côté de lui ; « stix » du dessus près de la vis H1 (`claude/scripts/silk_end.py`).
- r5 : « rootmout/stix » au dos au-dessus de la version ; « stix » du dessus plus dégagé (vertical, sous H1 à droite) ; mouton minuscule (`light-sheep.svg`, 4,5 × 3,5 mm, traits ≈ 0,23 mm) sur le dessus entre U1 et la vis H2 (`claude/scripts/silk_r5.py`). Dans r5, le mouton avait perdu sa tête et ses yeux (un `gr_poly` KiCad ne garde que son premier contour).
- r6 : « stix » du dessus au-dessus de la vis H2 (horizontal) ; mouton complet (4 formes, groupe « mouton ») à la place de « stix » près de H1, sur des vias bouchés (`claude/scripts/silk_r6.py`).

Gerber comparés à r5 : seules les sérigraphies changent (les zones de cuivre diffèrent de 0,01 mm² par l'arrondi du remplissage) ; BOM, CPL et perçages identiques.

Panneau de **2 cartes = 1 barre** : B1 complète (ESP) et B2 puissance seule. 5 panneaux (minimum JLC) donnent 5 barres.
Fichiers générés depuis `hardware/panel/stix-panel.kicad_pcb` (produit par `hardware/panel/make_panel.sh` à partir de `hardware/stix/stix.kicad_pcb`).

Pour les régénérer :
```
cd hardware/panel && KIKIT_PATH=<kikit> ./make_panel.sh ../stix/stix.kicad_pcb .
kicad-cli sch export bom --fields 'Reference,Value,Footprint,LCSC,\${DNP},\${EXCLUDE_FROM_BOM},\${EXCLUDE_FROM_BOARD}' --labels 'Ref,Value,Footprint,LCSC,DNP,NoBOM,NoBoard' --group-by '' --ref-range-delimiter '' -o /tmp/bom.csv ../stix/stix.kicad_sch
<python KiCad> ../fab/tools/single_cpl.py ../stix/stix.kicad_pcb /tmp/cpl.csv
<python KiCad> ../fab/tools/panel_bom_cpl.py /tmp/bom.csv /tmp/cpl.csv ../stix/stix.kicad_pcb stix-panel.kicad_pcb ../fab/<dossier>
kicad-cli pcb export gerbers --subtract-soldermask --layers F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts,Cmts.User -o ../fab/<dossier>/gerbers/ stix-panel.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-map --map-format pdf -o ../fab/<dossier>/gerbers/ stix-panel.kicad_pcb
cd ../fab/<dossier>/gerbers && zip ../GERBER-stix-panel.zip *.g* *.drl
```
(`<python KiCad>` = `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`)

| Fichier | Rôle |
|---|---|
| `GERBER-stix-panel.zip` | Gerber + perçages (PTH/NPTH séparés, mm) |
| `BOM-stix-panel.csv` | 37 lignes, 88 composants par panneau, une ligne par numéro LCSC |
| `CPL-stix-panel.csv` | 88 placements, face top, mm |
| `gerbers/` | Fichiers à plat et plans de perçage (PDF) |

## Paramètres de commande
- 2 couches, FR-4, 1,6 mm. Taille : 154,7 × 41,3 mm. Quantité : 5.
- Panneau : *Panel by customer* (rail : « STIX v0.1.0 - ESP + POWER »). Rails déjà inclus (5 mm haut/bas), avec 4 trous d'outillage Ø1,152 mm et 3 repères par face.
- **V-cut : oui.** Les lignes sont sur la couche `User_Comments` (texte « V-CUT ») : 3 lignes horizontales (rail/carte/carte/rail), aucune verticale. À mettre en remarque.
- Finition : ENIG conseillée (pastilles LGA du MINI-1), sinon HASL sans plomb.
- Cuivre 1 oz (2 oz possible pour plus de marge sur la bande +12 V).
- Assemblage : face top seulement, en **Standard** (JLC refuse l'ESP32-C3-MINI-1, C2838502, en Economic : « Standard Only »).
- Le PCBA Standard exige plus de 70 mm de chaque côté, et le panneau ne fait que 41,2 mm de large : accepter « JLCPCB helps to add edge rails » (Edge Rails : *Added by JLCPCB*, 154,6 × 71,2 mm, PCB 8,30 → 10,70 $). Remarque PCB : « V-cut lines on User_Comments layer: 3 horizontal lines, no vertical ».
- U502/U503 : **C7484** (TI SN74AHCT1G125DBVR, SOT-23-5, même brochage) à la place de C12494 (Nexperia, 0 en stock le 2026-12-08). Le schéma est à jour.

## Montage par carte (B1 = carte du haut, côté texte du rail)
- **B1 (carte complète)** : 61 composants (ESP32-C3-MINI-1, USB-C, buck 5 V, LDO, adaptateurs de niveau, buck 12 V, entrée 48 V).
- **B2 (puissance seule)** : 27 composants (buck 12 V et entrée 48 V). Pas de 3xx, 5xx ni U3.
- **L101 : FANGCHENG FCH1050-470M (C20415550), 47 µH**, sur les 2 cartes. Moulée 11,5 × 10,5 × 5,0 mm, 4 A nominal, saturation 5,2 A, 105 mΩ. Le passage de 33 à 47 µH redonne de la marge sur la limite de courant de U1 (revue).
- **D401 : SMBJ51A (Littelfuse C1973217)** à la place de la SMBJ48A, pour une alim jusqu'à 50 V.
- **C15850** = Samsung CL21A106KAYNNNE, **10 µF 25 V X5R** 0805 (C301, C304, C305, C504, C505, C507) : libellé corrigé dans le schéma. Empreinte projet `led-bar-v2:L_FANGCHENG_FCH1050`, dessinée d'après la datasheet `datasheets/L101_FCH1050_FANGCHENG_C20415550.pdf` (série FCH1050).
- Non assemblé par JLC, à souder à la main : **J401** (XT30UPB-M).
- Jamais montés : C303 (DNP), J402/J601/J602 (pastilles à fils), H1–H3.

## À vérifier dans l'aperçu JLC avant de payer
- Rotations et positions de **chaque** composant dans *Component Placements*. Corrections déjà appliquées d'après l'aperçu JLC du 2026-12-08 : SOT-23-5 (U3, U502, U503, U504) +180°, U505 (SOT-23-6) et U1 (SOIC-8) −90°, J501 laissé à 180° (la correction automatique 180° → 0° était fausse). Vérifiés corrects tels quels : MINI-1, D101, D401, D402 (dans l’aperçu JLC, la barre rose de C19077410 apparaît côté anode : c’est normal), D501, D502, Q401, C401.
- L'antenne du MINI-1 dépasse de 5,4 mm à gauche de chaque carte, hors du contour du panneau. Pas de rail de ce côté : à confirmer avec JLC.
