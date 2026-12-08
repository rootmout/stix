# Panneau 3 barres : stix v0.1.0 r6 (2026-12-08)

Même carte que `v0.1.0-r6-jlcpcb` (commandée), mais 6 cartes par panneau = **3 barres** (B1/B3/B5 complètes, B2/B4/B6 puissance seule). **5 panneaux = 15 barres.** Préparé pour une estimation de prix.

- Panneau : `hardware/panel-3x/stix-panel-3x.kicad_pcb`, **154,7 × 103,7 mm** (6 rangées × 1 colonne, rails 5 mm haut/bas, texte « STIX v0.1.0 - 3 x (ESP + POWER) »). Plus de 70 mm de chaque côté : pas besoin des rails JLC pour le PCBA Standard.
- Pourquoi pas 3 colonnes : l'antenne du MINI-1 dépasse de 5,4 mm à gauche et entrerait dans la carte voisine (pas de V-cut vertical possible), et le panneau ne ferait que 41 mm de large.
- DRC panneau : 0 erreur, 0 connexion manquante (avertissements connus × 3 : 24 bibliothèque, 12 sérigraphie/bord, 6 empreintes modifiées).
- BOM : 37 lignes, **264 composants par panneau** (3 × 88). CPL : 264 placements. Mêmes rotations corrigées que r6.

## Paramètres de commande
Comme `v0.1.0-r6-jlcpcb/LISEZMOI.md`, sauf :
- Dimensions 154,7 × 103,7 mm, Panel by Customer, **Column 1 / Row 6**.
- Edge Rails/Fiducials : **Added by Customer** (les rails sont dans le fichier).
- Remarque PCB : « V-cut lines on User_Comments layer: 7 horizontal lines, no vertical ».
- PCBA Qty : 5 pour 15 barres.
- ⚠️ Devis du 2026-12-08 : avec Column 1 / Row 6, JLC a multiplié tout le BOM par 6 (90 MINI-1 au lieu de 15, composants 846 $ au lieu d'environ 142 $). Solution : à l'étape Bill of Materials, « File provided as » = **« Complete File, just proceed with my own files »**. Contrôler les quantités : MINI-1 = 3 par panneau (15 pour 5 panneaux), 264 placements par panneau.
- XT30 (J401) : 6 par panneau à souder à la main.

## Régénérer
```
cd hardware/panel && KIKIT_PATH=<kikit> ROWS=6 TEXT='STIX v0.1.0 - 3 x (ESP + POWER)' NAME=stix-panel-3x ./make_panel.sh ../stix/stix.kicad_pcb ../panel-3x
```
puis les mêmes commandes BOM / CPL / Gerber / perçage que dans `v0.1.0-r6-jlcpcb/LISEZMOI.md`, avec `../panel-3x/stix-panel-3x.kicad_pcb`. `panel_bom_cpl.py` accepte n'importe quel nombre pair de cartes (rangées paires = cartes complètes).
