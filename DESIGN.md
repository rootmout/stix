# stix — notes de conception

Barre LED de 1,5 m (profilé alu 20 × 19,02 mm), éclairée des deux côtés, pilotée en Wi-Fi (WLED / Art-Net), alimentée par un bus 48 V chaîné de barre en barre.

Version courante : **v0.1.0** (2026-12-08), première commande JLCPCB. L'historique complet des versions précédentes (V1, V2 et V3.2 à deux cartes, choix abandonnés) est dans l'historique git : commit « Nettoyage du dépôt et passage au projet stix », fichier `DESIGN.md`.

## Système
- **Rubans** : BTF-Lighting **WS2814 12 V RGBW**, 84 LED/m (28 px/m, 8 bits par canal, blanc froid ~6300 K, IRC 93). Environ 21–22 W/m tous canaux (mesure vendeur sur une longueur probablement de 1 m). Ruban avant + ruban arrière.
- **Bus 48 V** : XT30 + paire de 1 mm² qui traverse la barre. Environ 5 barres maximum par chaîne (environ 7,5 A).
- **Deux cartes identiques par barre**, une à chaque bout. Chacune alimente la moitié de chaque ruban : le +12 V des rubans est coupé au milieu, la masse et DATA sont continues.
  - **B1, carte complète** : ESP32-C3-MINI-1, USB-C, buck 5 V, LDO, adaptateurs de niveau.
  - **B2, puissance seule** : même PCB, blocs 3xx et 5xx non montés. La DATA vient du ruban, ne pas souder le fil DATA.
- Charge par carte : environ 2,9 A en 12 V (deux demi-rubans) + < 0,2 A côté 5 V → environ 0,8 A en 48 V.
- **Longueurs** (à valider en mesurant un ruban coupé) : ruban coupé tous les 35,714 mm. Alu = n × 35,714 − 34,8 mm. Retenu : 41 segments à l'avant (alu ≈ 1 429,5 mm, barre ≈ 1 469,5 mm, diffuseur ≈ 1 466,3 mm) ; 34 segments à l'arrière. Coupure du +12 V : avant 20 | 21, arrière 17 | 17.

## Carte stix (`hardware/stix/`)
KiCad 10, 2 couches, 154,6 × 15,6 mm, 1,6 mm, cuivre 1 oz. Composants sur une seule face (dessus). Le dessous est plaqué contre la cloison alu, avec un **pad thermique isolant** sous la zone du buck 12 V et **un isolant sur toute la longueur** : les broches traversantes du XT30 et des pastilles sont sur `BUS_48V`, avant le fusible. Coins côté XT30 chanfreinés à 1 mm.

Ordre le long de la carte (bout → intérieur de la barre) : MINI-1 (antenne PCB en débord), USB-C, BOOT/RST, adaptateurs de niveau, trou H1, LDO, buck 5 V, buck 12 V (sous le pad thermique), trou H2, étage d'entrée, C401, XT30 mâle, pastilles BUS, REAR, FRONT, trou H3.

### Entrée 48 V (feuille 01, réf. 4xx)
- **J401** XT30UPB-M (pastille 1 = GND, 2 = BUS_48V), soudé à la main. **J402** : pastilles du bus traversant (2,5 mm de cuivre sur les deux faces, environ 7,5 A).
- **F401** fusible 2 A 63 V CC (1206), sur la dérivation vers la carte seulement. **D401** TVS **SMBJ51A** (C1973217, écrêtage 82,4 V) après le fusible : une inversion de polarité grille le fusible. Alim jusqu'à 50 V.
- Démarrage progressif : **Q401** P-MOS NCE01P18K (−100 V, TO-252 ; G pastille 1, D languette → `+48V`, S pastille 3 → côté fusible), R401 100k G–S, R402 220k G–GND, **D402** BZT52C12 (Vgs ≈ −12 V), C402 470 nF G–S (τ ≈ 32 ms). Il retarde la mise sous tension mais limite peu le dV/dt (crête d'environ 6 A pendant 1,4 ms selon la revue ; fusible et SOA OK).
- **C401** 47 µF 100 V électrolytique alu (son ESR amortit le branchement à chaud).

### Buck 12 V (feuille 02, réf. 1xx)
- **U1 LM5013DDAR** (COT, non synchrone, limite de crête 3,7–5 A, 100 V). fsw ≈ 300 kHz (R103 RON = 100k).
- FB R104 453k / R105 49,9k → 12,09 V. Injection de rampe type 3 : R106 453k (SW → RAMP), C107 3,3 nF (RAMP → +12V), C108 56 pF C0G (RAMP → FB). Ondulation sur FB 17,8–20,3 mV (minimum 12 mV).
- CBST C103 2,2 nF (plage 1,5–2,5 nF). EN/UVLO R101 232k / R102 10k → marche à 36,3 V, arrêt à 33,9 V.
- **L101 47 µH FANGCHENG FCH1050-470M** (C20415550, saturation 5,2 A, 4 A nominal, 105 mΩ, moulée 11,5 × 10,5 × 5 mm). Empreinte `led-bar-v2:L_FANGCHENG_FCH1050` d'après la datasheet. Avec 33 µH, la crête atteignait 3,55–3,67 A pour une limite minimale de 3,7 A ; environ 3,4 A en 47 µH.
- **D101 PDS5100** (Schottky 100 V 5 A, PowerDI-5, languette = cathode = SW), environ 1,3 W. 9 vias thermiques dans la languette + îlot `SW_D101_bas` (22 mm²) au dos, sous le pad thermique.
- CIN : **C109** 4,7 µF 100 V 1210 collé aux broches 1–2 de U1, C101 4,7 µF, C102 100 nF. COUT : 3 × 22 µF 25 V 1210 + 100 nF. PGOOD non connecté.
- Sortie +12 V vers les rubans : zone sur le dessus, puis bande `12V_tronc_bas` au dos le long du bord (1,84 mm ; 1,3 mm sur environ 8 mm), reliée par 6 vias de 0,8/0,4 mm.

### Buck 5 V (feuille 04, réf. 3xx, B1 seulement)
**U3 TPS560200** (500 mA), R301 105k / R302 20k → 5,00 V, L301 10 µH SRN6045TA, CIN 10 µF + 100 nF, COUT 2 × 10 µF (C15850 = 10 µF 25 V X5R 0805). C303 (feed-forward) non monté. EN flottant (« float to enable »).

### ESP32 (feuille 05, réf. 5xx, B1 seulement)
- **U501 ESP32-C3-MINI-1**, antenne PCB en débord du bout de carte : pas de cuivre dessous, alu et vis à ≥ 15 mm.
- USB natif (GPIO18/19) sur **J501** USB-C, CC 5,1k, ESD **U505** USBLC6-2SC6.
- 3,3 V : `+5V` et `VBUS` → OU de diodes B5819W (D501/D502) → **U504** AP2112K-3.3.
- EN 10k + 1 µF + RST (SW502) ; BOOT (SW501) sur GPIO9 ; pull-up 10k sur GPIO2 et GPIO8.
- DATA : GPIO4 (avant) et GPIO5 (arrière) → **U502/U503 SN74AHCT1G125** en 5 V (C7484) → 33 Ω → pastilles. Pull-down 10k en entrée.

### Sorties rubans (feuille 06, réf. 6xx)
J601 (FRONT) et J602 (REAR) : 1 = +12V, 2 = DATA, 3 = GND. Fil 0,75 mm².

### Règles et sérigraphie
- Classes : Alim_48V 0,5 mm, Alim_12V 0,6 mm, Alim_basse 0,3 mm, USB 0,2 mm, isolement 0,2 mm, piste mini 0,15 mm.
- `stix.kicad_dru` : 2 mm sans cuivre autour des trous M2,5 (H1–H3), 0,25 mm au bord pour le MINI-1, isolement interne de U1, pastilles et vias reliés en plein aux zones.
- Sérigraphie en anglais : libellés de connecteurs (48V, BUS +/−, REAR/FRONT, GND/DATA/12V), BOOT/RST, `stix` sur le dessus. Au dos : logo `stix-logo.svg`, `github.com/rootmout/stix` et `v0.1.0  2026-12-08`, THERMAL PAD.
- Bibliothèques : `led-bar-v2.pretty` / `.3dshapes` / `.kicad_sym` (nom interne conservé) et `libs/espressif`, toutes en chemins relatifs.

## Panneau et fabrication
- **Panneau** `hardware/panel/stix-panel.kicad_pcb` : 2 cartes = 1 barre (B1 en haut, côté texte du rail), 154,7 × 41,3 mm, V-cut, rails de 5 mm avec trous d'outillage et repères. Antennes MINI-1 en débord à gauche, sans rail. Regénération : `hardware/panel/make_panel.sh` (KiKit 1.8.1, puis remplissage des zones avec les règles du projet).
- **Fichiers JLC** : `hardware/fab/v0.1.0-jlcpcb/` (Gerber, BOM 37 lignes / 88 pièces, fichier de placement), générés par `hardware/fab/tools/`. Assemblage **Standard**, car le MINI-1 n'est pas accepté en Economic. Le XT30 est soudé à la main.
- **Rotations JLC** relevées dans l'aperçu : SOT-23-5 +180°, SOT-23-6 et SOIC-8 −90°, USB-C à 180°. Le reste est conforme.
- Finition ENIG conseillée, cuivre 1 oz (le 2 oz demanderait des pistes et écarts ≥ 0,2 mm).

## Revue électrique (2026-12-08)
Revue externe sur le dossier `review/v0.1.0-electrique/` : aucune erreur de schéma ni d'empreinte. Corrigé : L101 en 47 µH, refonte de la boucle d'entrée et de RON autour de U1, thermique de D101, vias +12 V, SMBJ51A, libellés de C15850. Non corrigé : l'étranglement de 0,2 mm sur `Net-(D401-K)`, à 0,62 mm de la via de grille de D402.

## Tests à faire sur le prototype
1. Courant de 0,75 m de ruban en blanc à 100 % sous 12,0 V. Au-delà d'environ 2,9 A par carte, plafonner la luminosité dans WLED.
2. Température de la languette de D101 (thermocouple), blanc à 100 %, 30 min, boîtier fermé.
3. Nœud de commutation à la première mise sous tension : le creux ne doit pas descendre sous −3 V au-delà de 20 ns (§7.1 LM5013).
4. Branchement à chaud du XT30 : F401 tient, observer l'appel de courant.
5. Ordre des couleurs du WS2814 dans WLED (type SK6812/WS2814 RGBW).

## Pour la V5
- Démarrage progressif qui limite vraiment le dV/dt ; élargir l'étranglement de `Net-(D401-K)`.
- Retour de masse du bus séparé de la masse des rubans.
- Supprimer les instances du projet V3.2 restées dans les feuilles 04 et 05 (Konnect refuse de les modifier).
- Renommer les bibliothèques `led-bar-v2` en `stix`.

## Mécanique (`mechanical/`)
- Profilé JC-2518-2 (croquis `mechanical/profile-JC-2518-2-croquis.pdf`) : diffuseur bombé à l'avant, cloison alu, gouttière arrière de **18,28 mm** de large (cote fabricant), glissière de 2 mm sous la cloison. Les crochets du bas sont retirés sur la longueur de la carte.
- Composants hauts (C401 10,2 mm, XT30) dans le boîtier imprimé, qui dépasse côté arrière. USB-C : encoche d'environ 11 mm dans la jambe alu.
- Fixation : inserts filetés sur les boîtiers (suspension par vis à œil, languettes d'alignement, pied). Inserts et vis métalliques à ≥ 15 mm de l'antenne.
- Scripts : `mechanical/plans/fiche_technique.py`, `carte_unique_1to1.py`, `mechanical/3d/fusion_rebuild.py` (modèle Fusion du profilé, longueur encore à 1500 mm).
