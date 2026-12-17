# Commande JLCPCB : stix v0.1.7 (ex-« v0.1.0 r7 », 2026-12-11)

**À envoyer par « Replace File »** sur la commande r6 (SMT026120864744_Y5), que JLC a laissée en revue des fichiers après sa question sur L101 (« The selected component is larger than the PCB footprint »). JLC annule et rembourse la commande r6, garde les composants réservés, puis il faut repayer (nouveau numéro de commande). Mêmes paramètres de commande que r6, en particulier **« Complete File, just proceed with my own files »** à l'étape BOM (voir plus bas et `v0.1.0-r6-jlcpcb/LISEZMOI.md`).

**v0.1.7** (ex-r7) remplace r6 (= v0.1.6). Changements (script `claude/scripts/r7_l101_alu.py` et `hardware/panel/make_panel.sh`) :
- **L101 (FCH1050)** : pastilles 3,0 × 3,6 mm, de 3,15 à 6,15 mm du centre (12,3 mm hors tout) au lieu de 2,5 × 4,0 mm à 9,5 mm hors tout. La recommandation de la datasheet ne couvrait qu'environ 1,3 mm des électrodes de 2,3 mm, qui sont au bord du boîtier de 11,5 mm ; les nouvelles pastilles les couvrent en entier avec 0,4 mm de ménisque à l'extérieur. Empreinte `led-bar-v2:L_FANGCHENG_FCH1050` mise à jour (bibliothèque et carte). Traits de bout de la sérigraphie retirés, contour d'encombrement élargi.
- Piste +12V de mesure (0,15 mm) le long du bord haut remontée à y = 100,9 pour dégager la pastille 1 de L101.
- **Repère du bout de l'alu** : ligne pointillée de sérigraphie (dessus) à X = 116 mm, 16 mm du bord côté ESP, entre les composants.
- Panneau : les cercles de tête de vis des trous H1–H3 (Ø5,4) passent de Cmts.User à Dwgs.User (non exporté). JLC les prenait pour des découpes (question « ko layer » sur r6). Les lignes de V-cut restent sur `User_Comments`.

Comparé à r6 : BOM, CPL, perçages et contour identiques. Seuls changent les pastilles de L101 (cuivre, masque, pâte), la piste +12V, la sérigraphie du dessus et `User_Comments` (plus de cercles). DRC carte : 0 erreur, 0 connexion manquante ; DRC panneau : 0 erreur, 0 connexion manquante.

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
- **Remarque d'assemblage (Assembly remark : Yes)**, sinon JLC s'alarme des composants « manquants » sur B2 :
  `Intentional partial population. The panel holds identical PCBs. B1 (next to the rail text) is fully populated; B2 is power-only: all 3xx and 5xx parts and U3 are intentionally NOT placed, so empty pads on B2 are normal. The BOM and CPL already reflect this. Never populated on any board: J401, J402, J601, J602, C303, H1-H3.`
- U502/U503 : **C7484** (TI SN74AHCT1G125DBVR, SOT-23-5, même brochage) à la place de C12494 (Nexperia, 0 en stock le 2026-12-08). Le schéma est à jour.

## Montage par carte (B1 = carte du haut, côté texte du rail)
- **B1 (carte complète)** : 61 composants (ESP32-C3-MINI-1, USB-C, buck 5 V, LDO, adaptateurs de niveau, buck 12 V, entrée 48 V).
- **B2 (puissance seule)** : 27 composants (buck 12 V et entrée 48 V). Pas de 3xx, 5xx ni U3.
- **L101 : FANGCHENG FCH1050-470M (C20415550), 47 µH**, sur les 2 cartes. Moulée 11,5 × 10,5 × 5,0 mm, 4 A nominal, saturation 5,2 A, 105 mΩ. Le passage de 33 à 47 µH redonne de la marge sur la limite de courant de U1 (revue).
- **D401 : SMBJ51A (Littelfuse C1973217)** à la place de la SMBJ48A, pour une alim jusqu'à 50 V.
- **C15850** = Samsung CL21A106KAYNNNE, **10 µF 25 V X5R** 0805 (C301, C304, C305, C504, C505, C507) : libellé corrigé dans le schéma. Empreinte projet `led-bar-v2:L_FANGCHENG_FCH1050` : pastilles sur toute l'électrode (r7), plus larges que la recommandation de la datasheet `datasheets/L101_FCH1050_FANGCHENG_C20415550.pdf`.
- Non assemblé par JLC, à souder à la main : **J401** (XT30UPB-M).
- Jamais montés : C303 (DNP), J402/J601/J602 (pastilles à fils), H1–H3.

## À vérifier dans l'aperçu JLC avant de payer
- Rotations et positions de **chaque** composant dans *Component Placements*. Corrections déjà appliquées d'après l'aperçu JLC du 2026-12-08 : SOT-23-5 (U3, U502, U503, U504) +180°, U505 (SOT-23-6) et U1 (SOIC-8) −90°, J501 laissé à 180° (la correction automatique 180° → 0° était fausse). Vérifiés corrects tels quels : MINI-1, D101, D401, D402 (dans l’aperçu JLC, la barre rose de C19077410 apparaît côté anode : c’est normal), D501, D502, Q401, C401.
- L'antenne du MINI-1 dépasse de 5,4 mm à gauche de chaque carte, hors du contour du panneau. Pas de rail de ce côté : à confirmer avec JLC.
