# Commande JLCPCB : stix v0.2.0 (2026-12-17)

Nouvelle commande, qui remplace la v0.1.7 annulée le 2026-12-16 (BOM doublé au ré-upload). **À l'étape BOM : « Complete File, just proceed with my own files »**, à revérifier après chaque ré-upload.

## Changements par rapport à v0.1.7
- **Fixation** : les trous M2.5 H1–H3 sont remplacés par **4 encoches en U pour colonnettes M2**, en quinconce : bas x = 129,8, haut x = 161,5, bas x = 199,6, haut x = 239,5 (coordonnées KiCad). Largeur 4 mm (rayon 2), profondeur 3,3 mm, chanfrein de 0,5 mm à l'entrée, cuivre interdit à 0,5 mm autour. **Carte rallongée de 3 mm : 157,6 × 15,6 mm.**
- **DATA près de l'ESP32** (dans la partie qui dépasse de l'alu) :
  - **J604 DATA arrière** : pastille 2 × 2 mm face composants (x = 140,0), sérigraphie « DATA REAR ». Pilotée par **U502 → R501** (GPIO5).
  - **J605 DATA avant** : pastille face dessous, contre le bord (106,3 ; 101,6), sérigraphie « DATA FRONT » : le milieu reste libre si le ruban est collé sur la carte. DATA_AVANT y arrive par un nouveau trajet (3 vias). Pilotée par **U503 → R502** (GPIO4).
  - Les rôles de U502 et U503 sont échangés par rapport à v0.1 (schéma modifié) pour que les deux lignes 3V3 ne se croisent plus à la sortie du module. Côté firmware rien ne change : GPIO4 = avant, GPIO5 = arrière.
  - Les longues pistes DATA vers le bout XT30 ont disparu.
- **Bout XT30 : alimentation seulement**. J402 (bus 48 V) puis trois paires +12 V / GND : J602 (x = 247,9), J603 (251,7), J601 (255,5), **+12V en haut (pastille carrée) et GND en bas, même convention que le bus J402 et le XT30** ; l'ordre des rubans est indifférent. Le +12V arrive par la zone du dos `12V_tronc_bas`, prolongée jusqu'à la rangée du haut ; les GND par le plan de masse du dessus. Sérigraphie : en-têtes « BUS » et « LEDs » avec accolades ; libellés verticaux « +48V » / « GND » à côté du bus et « +12V » / « GND » à côté des LED.
- **CTN TH501** (TDK NTCG163JF103FT1S, 10 kΩ B3380, **C406719**) au pied de D101/L101, avec R510 10k vers 3,3 V et C508 100 nF ; lue par **GPIO1** (ADC1_CH1). Carte complète seulement.
- **Soft-start** : C403 **22 nF 100 V X7R (C313105)** grille-drain sur Q401, avec R403 1 kΩ en série (C21190). Montée d'environ 9 V/ms (48 V en ~5 ms), courant d'appel ~0,5 A au lieu de ~6 A. Sur les deux cartes.
- **TVS D401 : SMBJ54A** (Littelfuse **C151266**) à la place de la SMBJ51A (conduction ~60 V, écrêtage 87,1 V).
- Rétrécissement de `Net-(D401-K)` élargi de 0,2 à 0,6 mm.
- Sérigraphie du dessus : vrai logo (`stix-logo.svg`, 13,4 × 2,7 mm) sous les pastilles de puissance, « v0.2.0 » vertical entre le XT30 et les pastilles du bus ; le texte « stix » simple est retiré.
- Cadre « THERMAL PAD » (dos) : le coin qui tombait dans l'encoche x = 161,5 la contourne (empreinte `led-bar-v2:Marquage_Pad_Thermique_33x14` modifiée aussi dans la bibliothèque).
- Plans de cuivre arrondis autour des encoches (zones interdites = encoche + 0,5 mm, au lieu de rectangles).
- Sérigraphie du dos : « v0.2.0  2026-12-17 » ; le texte « rootmout/stix » est retiré (« github.com/rootmout/stix » reste).
- Panneau : les languettes « full » de KiKit rebouchaient les encoches. `make_panel.sh` les recoupe maintenant en contours fermés, qui s'arrêtent sur la ligne de V-cut.

Contrôles : ERC 0 ; DRC carte 0 erreur, 0 connexion manquante, parité schéma/PCB 0 ; DRC panneau 0 erreur, 0 connexion manquante.

## Contenu
| Fichier | Rôle |
|---|---|
| `GERBER-stix-panel.zip` | Gerber + perçages (PTH/NPTH séparés, mm) |
| `BOM-stix-panel.csv` | 40 lignes, 95 composants par panneau, une ligne par numéro LCSC |
| `CPL-stix-panel.csv` | 95 placements, face top, mm, rotations JLC déjà corrigées |
| `gerbers/` | Fichiers à plat et plans de perçage (PDF) |

Panneau de **2 cartes = 1 barre**, 157,7 × 41,3 mm : B1 complète (côté texte du rail « STIX v0.2.0 - ESP + POWER »), B2 puissance seule. 3 lignes de V-cut horizontales sur `User_Comments`.

## Montage
- **B1** : 66 composants (61 de v0.1.7 + C403, R403, TH501, R510, C508).
- **B2** : 29 composants (27 + C403, R403). Pas de 3xx, 5xx, TH501 ni U3.
- Soudé à la main : J401 (XT30UPB-M).
- Jamais montés : C303 (DNP), pastilles J402, J601–J605.
- Pièces Extended nouvelles : C151266 (SMBJ54A), C313105 (22 nF 100 V), C406719 (CTN). C21190 (1k) est Basic.

## Paramètres de commande
Comme v0.1.7 (détails dans `../README.md`) : 2 couches, FR-4, 1,6 mm, 1 oz, ENIG conseillé ; *Panel by Customer* ; Standard PCBA ; Edge rails *Added by JLCPCB* (panneau de 41,3 mm < 70 mm).
- **PCB Remark** : `V-cut lines on User_Comments layer: 3 horizontal lines, no vertical. The U-shaped notches on the board edges are routed cutouts that end on the V-cut lines.`
- **Assembly remark** :
  ```
  Intentional partial population. The panel holds identical PCBs. B1 (next to the rail text) is fully populated; B2 is power-only: all 3xx and 5xx parts, TH501 and U3 are intentionally NOT placed, so empty pads on B2 are normal. The BOM and CPL already reflect this. Never populated on any board: J401, J402, J601-J605, C303.
  ```

## À vérifier dans l'aperçu JLC
- Rotations : mêmes corrections qu'en v0.1.7 (SOT-23-5 +180°, SOT-23-6 et SOIC-8 −90°, J501 à 180°). Nouveaux composants (C403, R403, TH501, R510, C508) : passifs 0603, aucune correction.
- Les 8 encoches apparaissent dans l'aperçu du contour (4 contre les rails, 4 de part et d'autre du V-cut central).
- Quantités après « Process BOM & CPL » : 1 ESP32-C3-MINI-1, 2 LM5013, 2 NCE01P18K, 2 SMBJ54A, 1 CTN ; 95 placements.
