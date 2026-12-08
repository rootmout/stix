# Revue électrique : carte LED BAR V4 (avant première commande)

Tu es relecteur en électronique de puissance et en conception de cartes. Cette carte part en fabrication et en assemblage chez JLCPCB (5 panneaux). **Vérifie qu'elle est électriquement correcte** : schéma, choix et calibres des composants, et implantation (layout) pour les points qui touchent à l'électrique (courants, boucles de commutation, isolements, thermique). L'esthétique et l'optimisation des coûts sont hors sujet.

Rends une liste de constats classés par gravité :
- **Bloquant** : la carte ne marchera pas, ou un composant sera détruit.
- **Important** : risque réel en usage (surchauffe, marge trop faible, instabilité).
- **Mineur** : amélioration pour une prochaine version.

Pour chaque constat, cite la référence (ex. `U1.7`, `R104`, net `+12V`), la source (page de datasheet, fichier) et le calcul quand il y en a un. Si une information manque pour conclure, dis-le plutôt que de supposer.

## Ce que fait la carte
Barre LED de 1,5 m (profilé alu 20 × 19 mm). Deux rubans **WS2814 12 V RGBW** (84 LED/m, environ 21–22 W/m), un à l'avant et un à l'arrière. Contrôle Wi-Fi (WLED / Art-Net) par un **ESP32-C3-MINI-1**.
- Alimentation par un **bus 48 V** chaîné de barre en barre (XT30 + paire de fils de 1 mm², jusqu'à environ 5 barres soit environ 7,5 A sur le bus).
- **Deux cartes identiques par barre**, une à chaque bout. Chacune alimente **la moitié** de chaque ruban. Le +12 V des rubans est coupé au milieu ; la masse et la ligne DATA sont continues.
- **Carte B1 « complète »** : tout est monté. **Carte B2 « puissance seule »** : même PCB, mais les blocs 3xx (buck 5 V) et 5xx (ESP, USB, LDO, adaptateurs de niveau) ne sont pas montés. Sur B2 la DATA vient du ruban (pastille DATA non câblée).
- Charge par carte : +12 V environ 2,9 A max (deux demi-rubans) + buck 5 V (< 0,5 A sur B1) → entrée 48 V environ 0,8 A.

## Blocs (références)
| Feuille | Bloc | Points clés |
|---|---|---|
| `01_entree_48v` (4xx) | Entrée 48 V | J401 XT30UPB-M (**pad 1 = GND, pad 2 = BUS_48V**), J402 pastilles du bus traversant. F401 fusible 2 A 63 V CC 1206 en dérivation vers la carte. D401 TVS **SMBJ48A** (unidirectionnelle, VC 77,4 V) après le fusible → une inversion de polarité grille le fusible. Démarrage progressif / protection : Q401 P-MOS **NCE01P18K** (−100 V, TO-252 ; G = pad 1, D = languette pad 2 → `+48V`, S = pad 3 → côté fusible), R401 100k G–S, R402 220k G–GND, D402 BZT52C12 (clamp Vgs ≈ −12 V), C402 470 nF G–S (τ ≈ 32 ms). C401 47 µF 100 V électrolytique alu. PSU réglée ≤ 50 V. |
| `02_buck_12v` (1xx) | 48 → 12 V | U1 **LM5013DDAR** (COT, non synchrone, limite crête 3,7–5 A). RON R103 100k → fsw ≈ 300 kHz. FB R104 453k / R105 49,9k → 12,09 V. Injection de ripple type 3 : R106 453k (SW → RAMP), C107 3,3 nF (RAMP → +12V), C108 56 pF C0G (RAMP → FB). CBST C103 2,2 nF (datasheet : 1,5–2,5 nF). EN/UVLO R101 232k / R102 10k → ON ≈ 36,3 V, OFF ≈ 33,9 V. L101 **33 µH FANGCHENG FCH1050-330M** (Isat 6 A à −30 %, Irms 5 A, 72 mΩ). D101 **PDS5100** (100 V 5 A Schottky, PowerDI-5, languette = cathode = SW). CIN 2 × 4,7 µF 100 V X7R 1210 + 100 nF 100 V. COUT 3 × 22 µF 25 V X7R 1210 + 100 nF. PGOOD non connecté. |
| `04_buck_5v` (3xx) | 12 → 5 V (B1 seulement) | U3 **TPS560200** (SOT-23-5, 500 mA). R301 105k / R302 20k → 5,00 V. L301 10 µH Bourns SRN6045TA. CIN 10 µF 25 V + 100 nF, COUT 2 × 10 µF 16 V. C303 (feed-forward) non monté. EN flottant (« float to enable », abs max 7 V). |
| `05_esp32` (5xx) | ESP32-C3-MINI-1 (B1 seulement) | Antenne PCB du module en débord au bout de la carte (aucun cuivre ni métal dessous ; alu à ≥ 15 mm). USB natif (GPIO18/19) sur J501 USB-C 16P, CC1/CC2 5,1k à GND, ESD U505 USBLC6-2SC6. 3,3 V : `+5V` → D501 B5819W et `VBUS` → D502 B5819W (OU de diodes) → U504 **AP2112K-3.3** (600 mA). EN : R507 10k + C503 1 µF + SW502 RESET. Strapping : R508 10k pull-up IO8, R509 10k pull-up IO2, SW501 BOOT sur IO9. DATA : IO4 (avant) / IO5 (arrière) → U502/U503 **SN74AHCT1G125** (alimentés en 5 V, OE à GND, 100 nF) → R501/R502 33 Ω → `DATA_AVANT` / `DATA_ARRIERE`. R503/R504 10k pull-down sur les entrées des buffers. |
| `06_sorties_rubans` (6xx) | Rubans | J601 (avant) et J602 (arrière) : 1 = +12V, 2 = DATA, 3 = GND. Fil 0,75 mm². |

## Implantation (2 couches, 154,6 × 15,6 mm, 1,6 mm, cuivre 1 oz)
- Composants sur une seule face (dessus). Le dessous est plaqué sur la cloison alu par un **pad thermique isolant** sous la zone du buck 12 V (U1, D101, L101).
- Plans de masse sur les deux couches, environ 105 vias de couture.
- Nœud de commutation SW_12V et sortie 12 V en zones de cuivre (dessus). Le **+12 V vers les rubans** passe par une bande de cuivre le long du bord, sur la face inférieure (`12V_tronc_bas`, 1,84 mm de large ; 1,3 mm sur environ 8 mm où DATA_ARRIERE la longe).
- Classes de pistes : Alim_48V 0,5 mm, Alim_12V 0,6 mm, Alim_basse 0,3 mm, isolement 0,2 mm, piste mini 0,15 mm (quelques signaux et quelques segments courts sont à 0,15–0,2 mm, détail dans `pcb/pistes-par-net.txt`). L'arrivée +48 V de U1 est en 0,6 mm.
- Trous de fixation M2,5 (H1–H3), avec 2 mm sans cuivre autour.
- DRC KiCad : **0 erreur, 0 connexion manquante** (`pcb/drc-rapport.txt`, seulement 4 avertissements de bibliothèque ou de sérigraphie).

## Questions précises
1. **LM5013** : valeurs RON, FB, rampe type 3 (R106/C107/C108), CBST, UVLO. Stabilité et ripple à 36–50 V en entrée et 0,1–2,9 A en sortie. Choix L101 33 µH (Isat 6 A, alors que TI conseille Isat > limite max de 5 A, idéalement > 7 A). Pertes et thermique de D101 (~1,4 W).
2. **Entrée** : le montage Q401 / R401 / R402 / D402 / C402 limite-t-il correctement l'appel de courant sur C401 + céramiques au branchement à chaud du XT30 ? Vgs max, SOA, TVS SMBJ48A face aux surtensions de câble (le LM5013 est à 100 V max), dimensionnement du fusible.
3. **TPS560200** : valeurs, EN flottant, stabilité avec 2 × 10 µF en sortie.
4. **ESP32-C3-MINI-1** : strapping (IO2, IO8, IO9), EN, découplage, OU de diodes avant le LDO (chute B5819W + LDO depuis 5 V et depuis VBUS), USB natif et protection ESD.
5. **Adaptateurs de niveau** : SN74AHCT1G125 en 5 V piloté en 3,3 V, 33 Ω série, longueur de ligne vers le ruban WS2814, et état de la ligne DATA quand l'ESP démarre.
6. **Courants dans le cuivre** : bande +12 V de 1,84 mm (1,3 mm sur 8 mm) à environ 2,9 A, pistes +48 V et bus 48 V (jusqu'à 7,5 A sur BUS_48V entre J401 et J402), boucle chaude du buck (CIN → U1 → D101).
7. Tout autre problème bloquant que tu verrais.

## Contenu du dossier
| Chemin | Contenu |
|---|---|
| `schema/schema-led-bar-v4.pdf` | Schéma complet (feuille racine + 5 feuilles) |
| `schema/netlist-led-bar-v4.net` | Netliste KiCad (s-expressions) |
| `schema/connexions-par-broche.csv` | Chaque broche de chaque composant → net (extrait du PCB) |
| `schema/connexions-par-net.txt` | Chaque net → liste des broches |
| `bom/bom-schema.csv` | Nomenclature (valeur, empreinte, LCSC, MPN). **U502/U503 sont commandés en C7484 (TI SN74AHCT1G125DBVR)** même si le schéma indique encore C12494. |
| `pcb/pcb-F_Cu.pdf`, `pcb/pcb-B_Cu.pdf` | Cuivre dessus et dessous, avec contour |
| `pcb/pcb-cuivre-superpose.pdf`, `pcb/pcb-placement-dessus.pdf` | Vue superposée ; placement (sérigraphie + couche Fab avec toutes les références) |
| `pcb/rendu-3d-dessus.png`, `pcb/rendu-3d-dessous.png` | Rendus 3D |
| `pcb/pistes-par-net.txt` | Par net : largeur mini/maxi, longueur, vias, zones de cuivre |
| `pcb/drc-rapport.txt` | Rapport DRC KiCad |
| `kicad/` | Sources KiCad 10 (schéma, PCB, règles `.kicad_dru`) |
| `datasheets/` | Datasheets des composants actifs, des inductances et des connecteurs principaux |
| `annexe-DESIGN.md` | Notes de conception du projet. **Historique** : les premières sections décrivent d'anciennes versions (XIAO, WROOM-02U, deux cartes séparées, PCBWay…). Ce README fait foi pour la V4 ; dans `annexe-DESIGN.md`, la section « V4 — carte unique » et la suite sont à jour. |

Datasheets non fournies (composants génériques) : B5819W, BZT52C12, passifs, boutons PTS810.
