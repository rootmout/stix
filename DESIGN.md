# LED bar v2 — carte d'alimentation / contrôle

## Contexte
- Barre néon 1,5 m, section 2 × 2 cm, éclairée des deux côtés.
- Avant : ruban UCS8904 RGBW 12 V, 96 LED/m (~32 px/m), ~20 W/m.
- Arrière : **même ruban que l'avant, UCS8904 RGBW 12 V** (décision 2026-11-28 : une seule référence de ruban ; même nombre de LED, 2× plus d'IC → surcoût négligeable, 32 px/m). Ancien choix 24 V abandonné.
- Barres chaînables sur un bus **48 V**, sans fil data (contrôle Wi-Fi, WLED / Art-Net). **Max ~5 barres par chaîne** (bus ~7,5 A : XT30 15 A, fil 1 mm², pistes du bus traversant) — jamais les 15 sur une même chaîne.
- Série prévue : **15 barres → 15 cartes A (avec ESP) + 15 cartes B (sans)**, assemblage PCBWay. Estimation ~650–950 € livré (≈ 45–60 € par barre), à confirmer par devis.
- Barre sans sens : **XT30 femelle aux deux bouts**, câbles de liaison mâle-mâle.

## Architecture
- **Deux cartes identiques**, une à chaque extrémité (PCB étroit ~16 mm, à plat sur la cloison alu ; composants sur une seule face, l'autre face plate = face thermique).
- Le bus 48 V (1 mm²) traverse la barre d'un XT30 à l'autre ; chaque carte s'y pique.
- Chaque carte alimente **la moitié** de chaque ruban : **+V des rubans coupé au milieu**, GND et DATA continus.
- ESP32-C3 + USB-C + level shifter **montés seulement sur la carte A** (footprints présents sur B, non peuplés).
- Charge par carte : +12V ~2,5 A (2 demi-rubans) + ~0,25 A (buck 5 V) ≈ 2,75 A max → entrée 48 V ~0,75–0,8 A. Pertes ~3–3,5 W par carte (LM5013 + diode concentrés).

## Blocs

### 1. Entrée 48 V (feuille 01, réfs 4xx)
- J401 : XT30PW-F horizontal (footprint `Connector_AMASS:AMASS_XT30PW-F_1x02_P2.50mm_Horizontal`). Polarité d'après la sérigraphie du footprint KiCad : **pad 1 = −, pad 2 = +** (schéma câblé ainsi). Datasheet AMASS non consultée (site bloqué) → recouper avec un vrai connecteur avant commande.
- J402 : pastilles fils du bus 1 mm² (`Connector_Wire:SolderWire-1sqmm_1x02_P5.4mm…`). Net `BUS_48V` = J401.1 + J402.1 (bus traversant, ~7,5 A → pistes larges).
- F401 : fusible 2 A temporisé, **≥ 63 V DC** (1206), sur la dérivation carte seulement.
- D401 : **SMBJ48A** (choisi, unidirectionnelle, VC 77,4 V, OK pour le LM5013 (100 V)) après le fusible → inversion de polarité = fusible grillé. PSU réglée ≤ 50 V (sinon SMBJ51A). SMBJ58CA écartée (VC 93,6 V).
- Soft-start **P-MOSFET + RC** (choisi, eFuse écartée : TPS2662 trop juste ~0,8 A, TPS2663 cher/gros) :
  - Q401 P-MOS : Vds ≥ 100 V, Vgs ±20 V, Rds(on) ≲ 0,2 Ω @ −10 V, SOT-223/DPAK. **Référence à choisir → footprint vide** ; symbole `Q_PMOS_GDS` (1 G, 2 D, 3 S) à recaler sur le brochage réel.
  - R401 100k (G–S), R402 220k (G–GND) → Vgs ≈ −15 V, clampé à −12 V par D402 BZT52C12 (K côté S).
  - C402 470 nF (G–S) : garde Q401 bloqué au branchement à chaud, puis τ ≈ 69k × 470n ≈ 32 ms.
- C401 bulk 47 µF **100 V** alu électrolytique CMS 10×10 (`CP_Elec_10x10`) après Q401. 100 V car pendant une surtension le rail +48V monte jusqu'au clamp TVS (77 V) → un 63 V serait hors spec. L'ESR de l'électrolytique amortit aussi les oscillations câble/céramiques.
- Hauteur dispo dans le boîtier : **jusqu'à ~30 mm** (confirmé) → plus de contrainte de hauteur sur C401 ni sur les selfs.
- PWR_FLAG sur +48V (sortie Q401) et GND.

### 2. U1 LM5013DDAR — 48 V → 12 V, ~2,75 A (les deux rubans) — décision 2026-11-28
- **Un seul buck** remplace les 2 × LMR38020 (moins cher : 1,30 $ JLC C5383001 vs 2 × 2,67 $, une self/un jeu de condos en moins, ~25 mm de carte en moins). Redondance non requise, thermique OK (pont thermique sur l'alu ; usage strobe, pas d'éclairage continu).
- Datasheet : `datasheets/lm5013.pdf` (SNVSCB3). 6–100 V, 3,5 A, **non synchrone** (diode de roue libre externe), COT, limite courant crête 3,7/4,2/5 A, soft-start interne 3,5 ms, VREF 1,2 V.
- Brochage DDA (Fig. 6-1) : 1 GND, 2 VIN, 3 EN/UVLO, 4 RON, 5 FB, 6 PGOOD, 7 BST, 8 SW, EP (pas de connexion interne → GND). Symbole projet `led-bar-v2:LM5013_DDA` (positions de pins identiques à l'ancien LMR38020_DDA → câblage conservé). Footprint = même DDA0008B que le LMR38020.
- Valeurs (base = application typique §9.2, 48 V → 12 V) :
  - R103 RON = 100 kΩ → fsw = 12 × 2500 / 100 = **300 kHz** ; tON @48 V ≈ 0,83 µs.
  - R104 RFB1 = 453 kΩ, R105 RFB2 = 49,9 kΩ → 12,09 V.
  - **Ripple injection Type 3** (obligatoire en COT avec céramiques) : R106 RA = 453 kΩ (SW → RAMP), C107 CA = 3,3 nF (RAMP → +12V), C108 CB = 56 pF **C0G** (RAMP → FB). RA·CA = 1,49 ms ≤ (48−12)·tON/20 mV ✓ ; à 36 V (UVLO) ≈ 18 mV ≥ 12 mV ✓.
  - **C103 CBST = 2,2 nF 50 V X7R** (abs max 1,5–2,5 nF ! pas 100 nF).
  - L101 = 33 µH SRP1038CC-330M (Isat 6 A). ΔIL ≈ 0,91 A → Ipk ≈ 3,2 A à 2,75 A (marge vs limite min 3,7 A). ≥ 22 µH requis car transitoires > 72 V possibles. TI conseille Isat > 7 A (limite max 5 A) → 6 A accepté, à surveiller (Isat baisse à chaud).
  - D101 **PDS5100** (Diodes, PowerDI-5, 100 V 5 A, Vf 0,79 V, C124201) : cathode = SW. ⚠ Brochage PowerDI-5 (languette = cathode = pad 1 du footprint `Diode_SMD:D_PowerDI-5`) à confirmer sur datasheet. Pertes diode ~1,4 W à pleine charge → cuivre + vias.
  - CIN = C101 + C109 4,7 µF 100 V X7R 1210 + C102 100 nF 100 V (≥ 4,4 µF recommandé).
  - COUT = C104 + C105 + C110 22 µF 25 V X7R 1210 + C106 100 nF.
  - PGOOD non connecté.
- EN/UVLO (seuils 1,5 V montant / 1,4 V descendant) : R101 232 kΩ / R102 10 kΩ → ON ≈ 36,3 V, OFF ≈ 33,9 V.
- Les deux rubans (J601, J602) sur le même `+12V`. La feuille `03_buck_24v.kicad_sch` est retirée de la hiérarchie (fichier orphelin encore sur disque, à supprimer).

### 4. U3 TPS560200 — 12 V → 5 V (XIAO + level shifters)
- Remplace l'ancien 12 V → 3,3 V : la carte ESP enfichée a son propre régulateur 3,3 V.
- Valeurs = datasheet `datasheets/tps560200.pdf` Table 2, ligne 5,0 V :
- R1 = 105 kΩ, R2 = 20 kΩ (1 %) → 5,00 V ; C5 feed-forward optionnel (footprint prévu)
- L = 10 µH (ripple ≈ 0,49 A, Ipk ≈ 0,6 A), Isat ≥ 1 A, blindée
- COUT = 10 µF + 10 µF 16 V X7R
- CIN = 10 µF 25 V X7R + 100 nF (au plus près VIN/GND)
- **EN flottant** (« Float to enable ») — EN abs max 7 V, NE PAS le relier au 12 V. Plus d'OR avec VBUS USB.
- Duty max 65 % → VIN min = 5/0,65 ≈ 7,7 V, OK avec 12 V.
- Charge : ESP32-C3 ~350 mA pointe Wi-Fi (via LDO) + shifters → < 500 mA (limite du TPS560200).
- Bloc utile seulement sur la carte A (non peuplé sur B).

### 5. ESP32-C3 intégré (carte A seulement)
- **Décision 2026-11-27 : XIAO abandonnée** (imposait ~22 mm de large) → ESP32 intégré au PCB pour garder une carte étroite (~16–17 mm) **à plat sur l'alu, sans cornière**, tout assemblé par PCBWay.
- Module **ESP32-C3-WROOM-02U** (18 × 14,3 × 3,2 mm, u.FL pour antenne externe ; symbole + footprint officiels KiCad `RF_Module:ESP32-C3-WROOM-02U`). Orienter les rangées de pastilles dans le sens de la longueur → 14,3 mm en largeur. (MINI-1U absent des libs KiCad.) ⚠ Brochage à recouper avec la datasheet Espressif WROOM-02U.
- **USB natif du C3** (GPIO18 = D−, GPIO19 = D+), pas de puce USB-série. J501 USB-C 16P `HRO TYPE-C-31-M-12`, CC1/CC2 → R505/R506 5,1 kΩ à GND, SBU NC, blindage à GND. U505 **USBLC6-2SC6** (ESD sur D+/D− et VBUS).
- Alim 3,3 V : `+5V` (buck 5 V) → D501 B5819W ┐ et `VBUS` → D502 B5819W ┘ → OU de diodes → U504 **AP2112K-3.3** (600 mA, EN lié à VIN) → `+3V3`. C504/C505 10 µF, C506 100 nF + C507 10 µF au module. Sur l'USB seul (sans 48 V), l'ESP est alimenté et programmable ; rien ne remonte vers le PC.
- EN : R507 10k vers 3V3 + C503 1 µF + SW502 RESET. Strapping : R508 10k pull-up GPIO8, R509 10k pull-up GPIO2, SW501 BOOT sur GPIO9 (pull-up interne). Boutons PTS810 (DNP possible : esptool passe en download via l'USB natif).
- Data : **GPIO4** avant, **GPIO5** arrière (hors strapping) → U502/U503 **74AHCT1G125** (SOT-23-5, VCC +5V, OE# à GND, C501/C502 100 nF) → R501/R502 33 Ω → globals `DATA_AVANT` / `DATA_ARRIERE`. R503/R504 10k pull-down sur les entrées (pas de flash parasite au boot).
- Broches non utilisées en no-connect (IO0, IO1, IO3, IO6, IO7, IO10, IO20, IO21).
- Carte B : module, USB, LDO, ESD, buffers… non montés.
- Symbole `led-bar-v2:XIAO_ESP32C3` de la lib projet désormais inutilisé.

### 6. Sorties rubans
- Connecteur/pastilles : +12 V / GND / DATA (avant), +12V_AR / GND / DATA (arrière).
- Fil carte → ruban : 0,75 mm² pour les deux.
- **Schéma (feuille 06, réfs 6xx)** : J601 « Ruban AV 12V », J602 « Ruban AR 12V », tous deux `SolderWire-0.75sqmm_1x03_P4.8mm…`. Brochage des deux : **1 = +V, 2 = DATA, 3 = GND**. DATA via labels globaux `DATA_AVANT` / `DATA_ARRIERE` (feuille 05).
- Carte B : la pastille DATA n'est reliée qu'à un buffer non monté → ne pas souder le fil DATA côté B (le data arrive par le ruban depuis la carte A).

## Choix composants (base JLCPCB, 2026-11-27) — à valider sur datasheet
Ipk pleine charge calculé : L101 ≈ 1,6 A (ΔI 0,68 A), L201 ≈ 0,9 A (ΔI 0,51 A), L301 ≈ 0,6 A.
- Q401 P-MOS : **NCE01P18K** (C115990, TO-252, −100 V, 120 mΩ @ −10 V, stock 13k) ; alternatives WSF15P10 (C148442), LWS1H90A4 (C20630420), DMP10H400SK3-13 (C177034, Diodes Inc). → vérifier brochage + SOA.
- **Assemblage : PCBWay** (sourcing Mouser/DigiKey) → on privilégie les marques bien documentées, le stock JLCPCB n'est qu'indicatif.
Vérifié sur datasheets (`datasheets/SRP1038CC.pdf`, `srn6045ta.pdf`, `DOC013159850-2.pdf` = NCE01P18K) :
- L101 33 µH : **Bourns SRP1038CC-330M** — Isat 6 A (−30 % L), Irms 4 A, DCR 94/112 mΩ, 10×10×3,8 mm, 75 V. ✓ Isat ≥ 3,8 A.
- L201 33 µH (passage tout-12 V) : **Bourns SRP1038CC-330M**, comme L101. ⚠ Pas en stock chez JLCPCB (si fab JLC : pré-commande ou équivalent en stock à trouver).
  - Footprint `Inductor_SMD:L_Bourns_SRP1038C_10.0x10.0mm` : écart entre pads 5,4 mm = datasheet ✓ ; mais pads 3,55 × 3,5 (étendue 12,5 mm) vs recommandé 4,1 × 3,5 (étendue 13,6 mm). Soudable tel quel ; option : footprint projet conforme au layout SRP1038CC lors du PCB.
  - Rated voltage 75 V : le nœud SW ne dépasse 75 V que pendant une surtension clampée (77 V max) → accepté.
- L301 10 µH : **Bourns SRN6045TA-100M** — Isat 4,6 A, Irms 3,2 A, DCR 52 mΩ, 6×6×4,2, semi-blindée. Footprint `L_Bourns_SRN6045TA` = layout datasheet (pads 2,35 × 5,1, écart 1,8, total 6,5) ✓.
- Q401 : **NCE01P18K** — −100 V, Vgs ±20 V, Rds(on) 85 typ / 100 max mΩ @ −10 V, Vth −1…−3 V, grille protégée ESD. Brochage TO-252 (vue de dessus, pattes en bas) G gauche / D languette / S droite = footprint `Package_TO_SOT_SMD:TO-252-2` pads 1/2/3 = symbole `Q_PMOS_GDS` ✓. SOA : ligne 10 ms ≫ appel de courant estimé (~1–2 A sous 48 V pendant ~1–2 ms) ✓.
- Écartées : MetalLions MNR1050T / YJYCOIN YNR1050 (marques obscures, datasheets introuvables), Sunlord SWRB1207S (12,5 mm, trop large).

## Mécanique / assemblage (profilé alu définitif, 20 × 19,02 mm)
- Profilé : diffuseur PVC bombé en haut (avant), cloison alu au milieu, diffuseur plat en bas (arrière).
- Alu **raboté de 2–3 cm à chaque bout**, le PVC dépasse ; la partie rabotée est remplacée par un **embout imprimé 3D** (2 pièces).
- Montage :
  1. Coller ruban avant et ruban arrière (arrière plus court).
  2. Passer 2 fils (bus 48 V) côté avant, d'un bout à l'autre.
  3. Fermer avec le PVC.
  4. À chaque bout : pièce 3D n°1 insérée dans la fente arrière du profilé, couvre le bout du PVC, laisse sortir fils rubans + bus, porte les fixations du PCB.
  5. Visser le PCB, souder rubans + bus ; côté A : ajouter l'ESP32-C3 « sur ses pins ».
  6. Antenne Wi-Fi glissée sur le côté de l'embout (côté A seulement), reliée à l'ESP.
  7. Pièce 3D n°2 ferme le boîtier.
- Croquis de référence : `Notes_261127_204933.pdf` (profilé JC-2518-2, vue de coupe + vue d'installation).
- Installation : barres **suspendues bout à bout**, dôme (ruban avant) **vers le bas**, ruban arrière vers le plafond. Boîtier (Imp2) dépasse côté arrière (= dessus une fois suspendu) ; tige de fixation vissée dans un insert du boîtier ; câble 48 V en boucle par-dessus, d'un boîtier à celui de la barre suivante.
- Position PCB : côté arrière, **parallèle à la cloison alu et plaqué dessous via pad thermique** (le PCB chevauche l'alu sur une partie de sa longueur, l'autre partie est sous la languette d'Imp1).
  - Face côté alu : zone plate (cuivre + vias thermiques sous les bucks, pad thermique) → composants bas uniquement.
  - Face opposée (dans le boîtier) : ESP32 (gauche), XT30 (droite), composants hauts (selfs).
  - Largeur PCB ≤ largeur intérieure du profilé/boîtier (~16–17 mm, à confirmer).
- Orientation connecteurs : **USB-C vers l'extérieur** (bout de barre), **XT30 vers l'intérieur = pointe le long de l'axe vers le milieu de la barre**, la fiche arrive par le dessus du boîtier, **dessus sans connecteur** (reproduit le creux du profilé pour aligner deux barres), **trou taraudé / insert** pour tige filetée ou crochet.
- Boîtier **long plutôt que large** : ne doit pas dépasser la section du profilé → largeur PCB contrainte (~16–17 mm max, à confirmer), longueur libre.
- Le bus 48 V **traverse le PCB** (XT30 sur PCB, fils du bus soudés au PCB) → pistes dimensionnées pour le courant de toute la chaîne (≈5 barres × 2 cartes × 0,75 A ≈ 7,5 A).

## Layout / thermique
- Pertes ~1,7 W (12 V AV) + ~1,7 W (12 V AR) + ~0,3 W divers par carte → vias thermiques sous PowerPAD, plan de cuivre, PCB plaqué sous la cloison alu (pad thermique) → placer les bucks sur la partie du PCB qui chevauche l'alu.
- Suivre §9.4 Layout de la datasheet LM5013 : boucle CIN–VIN–GND–diode minimale, anode D101 près du retour de CIN, SW court, FB/RON/réseau RC près des pins et loin de SW. Pour ~1,5 W dans le CI : TI estime ~40 cm² de cuivre 2 couches pour RθJA ≈ 30 °C/W → pont thermique alu indispensable.

## Fab
- PCBWay (export via kicad-cli ou plugin PCBWay), 2 couches.
- Cuivre 2 oz recommandé (datasheets LM5013/LMR38020) (top/bottom) et ≥ 4×3 vias thermiques sous le PowerPAD → viser 2 oz (aussi utile pour les ~7,5 A du bus traversant).

## Schéma KiCad (état)
- Feuille racine + 6 sous-feuilles : 01 Entrée 48V, 02 Buck 12V AV, 03 Buck 12V AR (ex-24V), 04 Buck 5V, 05 ESP32, 06 Sorties rubans.
- Numérotation par feuille : 1xx = 12 V AV (U1), 2xx = 12 V AR (U2), 3xx = 5 V (U3)…
- Symbole projet `led-bar-v2:LM5013_DDA` (U1 ; `LMR38020_DDA` et `XIAO_ESP32C3` désormais inutilisés dans la lib), footprint `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm_ThermalVias` (= land pattern TI DDA0008B). Brochage vérifié datasheet Fig. 6-1. L'ancien symbole `LMR38020SDDAR` de la lib est obsolète (bug Konnect empêche de le supprimer → à supprimer à la main dans l'éditeur de symboles).
- EN de U1/U2 : diviseur UVLO (R101/R102) sur la feuille 12 V, partagé via le label global `EN_BUCK`.
- Feuille 04 Buck 5V faite : U3 symbole KiCad `Regulator_Switching:TPS560200` (SOT-23-5, brochage = datasheet), C301 10 µF 25 V 0805 + C302 100 nF, L301 10 µH (footprint vide), R301 105k / R302 20k 1 %, C303 feed-forward DNP, C304/C305 10 µF 16 V 0805, EN = no-connect (flottant), PWR_FLAG sur +5V.
- **Les 6 feuilles sont dessinées** (2026-11-27). ERC projet complet : 0 erreur, 0 warning.
- Reste avant PCB : footprint XIAO (plan Seeed à vérifier), éventuel footprint projet SRP1038CC conforme au layout datasheet, marquage DNP carte B (XIAO, U3, buffers…).
- Numérotation : 1xx 12 V AV, 2xx 12 V AR, 3xx 5 V, 4xx entrée 48 V, 5xx ESP32, 6xx sorties rubans.
- La datasheet `datasheets/DS_smbj58ca.pdf` ne correspond plus au choix (SMBJ48A).
- **PCB essai n°2 (2026-11-28)** : 185 × 16 mm, une face, de gauche à droite : USB-C → ESD → WROOM-02U (u.FL côté bout de barre) → support ESP + buffers → buck 5V → buck 12V AR → buck 12V AV → entrée 48V → pastilles rubans/bus → XT30. Placement seul, pas de routage. Compressible (voir pistes d'optimisation).
- **PCB essai n°3 (2026-11-28)** : 169 × 16 mm. USB-C sur le **grand côté** (ouverture latérale) → la carte n'a plus besoin d'aller au bout du tube (place pour l'antenne). De gauche à droite : USB-C + ESD → WROOM-02U (u.FL côté bout) → support ESP + buffers → buck 5V → buck 12V unique (LM5013 + PDS5100 + L101 + 3 × 22 µF) → entrée 48V → pastilles → XT30. Placement seul.
- **PCB v1 routé (2026-11-28)** : 171 × 16 mm, 2 couches, **DRC 0 erreur, 0 connexion manquante**, plans de masse GND sur les deux faces.
  - J601 (ruban AV) décalé à x = 53 mm (bord gauche) et J501 (USB-C) de 3,2 mm vers la gauche pour libérer un couloir USB vers l'ESP. U505 (USBLC6) dans ce couloir, en passage direct (broches 1↔6 et 3↔4 reliées sous le boîtier).
  - Zone ESP replacée : BOOT (SW501), IO8 pull-up et alim (D501/D502 → AP2112K) en haut ; EN (R507/C503/SW502), condos 3,3 V et pull-up IO2 (R509, IO2 passe sous le module) en bas ; buffers U503 (AR) / U502 (AV) à droite.
  - Liaisons longues au dos : +12V (bord haut), DATA_AVANT (y 52,6 puis 54,25 vers J601), VBUS (y 55), +5V (y 56,2), 3,3 V (y 57,6), DATA_ARRIERE (y 63,55, piste 0,2 mm entre les vias GND et le bus 48 V) jusqu'à J602.
  - **Vias thermiques 0,3 mm** (JLC 2 couches : perçage min 0,3 mm) : empreintes projet `led-bar-v2:SOIC-8-1EP…ThermalVias0.3` (U1) et `led-bar-v2:ESP32-C3-WROOM-02U_Via0.3` (U501), bibliothèque `led-bar-v2.pretty`.
  - Règles `led-bar-v2.kicad_dru` : pastilles CMS, vias et J501 en connexion pleine aux plans ; pastilles traversantes soudées à la main (XT30, fils) en branches thermiques.
  - Reste cosmétique : ~160 avertissements de sérigraphie (références qui se chevauchent).
- **Champs LCSC** renseignés dans le schéma (base JLC locale, 2026-11-28). Carte A : 36 lignes après fusion par référence LCSC (JLC refuse deux lignes avec la même pièce : il décoche les doublons), carte B : 21 lignes. L101 (Bourns SRP1038CC, 5 en stock chez JLC) laissée sans LCSC → à souder à la main ou à faire sourcer.
- **Fichiers JLC** : `fab/jlcpcb-2026-11-28/` → `GERBER-led-bar-v2.zip`, `BOM-JLC-carteA.csv` / `CPL-JLC-carteA.csv` (complète), `BOM-JLC-carteB.csv` / `CPL-JLC-carteB.csv` (sans blocs 3xx/5xx). Exclus de l'assemblage : J401 (XT30), J402/J601/J602 (pastilles fils), L101, C303 (DNP). Rotations du CPL à vérifier dans l'aperçu JLC.

## Version à deux étages (décision 2026-11-28, à concevoir)
- But : **raccourcir le boîtier d'embout** (esthétique : la zone du rétro-éclairage masquée par le boîtier doit rester courte). Aucune contrainte dure de longueur.
- **Carte puissance** (une à chaque bout de barre), plaquée sous la cloison alu via **pad thermique isolant** : pastilles rubans J601/J602, entrée 48 V (4xx), buck 12 V (1xx), pastilles bus J402, XT30 J401.
- **Carte contrôle** (une seule par barre, côté A) au-dessus, reliée par connecteurs 2,54 mm type Dupont (l'écart entre cartes vient des connecteurs) : USB-C + ESD, ESP32-C3-WROOM-02U (u.FL côté zone antenne), 3,3 V, buffers data, **buck 5 V** (3xx, inutile sans ESP).
- Liaison entre cartes : +12V, GND, DATA_AVANT, DATA_ARRIERE (GND doublé conseillé).
- Carte contrôle **centrée** sur la carte puissance, **un insert de chaque côté** (plots du boîtier imprimé).
- Composants hauts (C401 10,2 mm, XT30) hors de l'ombre de la carte contrôle ; pas d'ESP au-dessus de U1/D101/L101.
- Boîtier : plastique autre que PLA (PETG/ASA), **trous d'aération sur les côtés**, antenne 2,4 GHz souple (sans plan de masse) dans l'embout imprimé, loin de l'alu et du ruban.
- Dénomination : « carte puissance » / « carte contrôle » (éviter PCB_A/PCB_B, confusion avec cartes A/B).
- **Mise à jour 2026-11-28** : carte puissance **vissée sur le profilé** (rebords du U arrière rabotés ou simplement percés), contact thermique par pad (épaisseur selon le montage). **Carte contrôle au-dessus sur entretoises** (+ barrettes 2,54 pour la liaison électrique). Profilé JC-2518-2, cotes estimées sur l'image vendeur (à confirmer au pied à coulisse) : parois ~0,8 mm, cloison ~1,1 mm, U arrière ~18,4 mm de large intérieur × ~4,5–5 mm de haut, rebords ~3 mm vers l'intérieur (ouverture ~12–13 mm).
- Outils 3D : build123d (Python 3.12, venv `~/.venvs/cad`) → STEP/STL ; FreeCAD pour visualiser.
- **Décisions v2 (2026-11-28, suite)** :
  - Vis et entretoises **M2**.
  - Carte puissance, de gauche (embout) à droite (intérieur) : pastilles **ruban avant** côté embout → entrée 48 V / buck 12 V → **XT30 vertical** (AMASS **XT30UPB-F**, C108769, fiche vers le haut du boîtier) + pastilles **bus 48 V** côte à côte (trajet 7,5 A court) → pastilles **ruban arrière** tout à droite.
  - **Largeur carte puissance inchangée : 16 mm.**
  - Boutons BOOT/RESET **conservés** pour l'instant. USB-C pas forcément accessible de l'extérieur (flash sur l'établi puis mises à jour Wi-Fi) → côté indifférent.
  - Cuivre 2 oz = +50 $ sur 30 cartes.
  - On fait la v2 avant de commander quoi que ce soit.
  - **Panneau maison** : 2 cartes puissance + 1 carte contrôle par panneau (= 1 barre), languettes (mouse bites, autorisées en Economic), 15 panneaux. Deux projets KiCad (puissance, contrôle) + panneau généré (KiKit) avec repères renommés par carte pour la BOM/CPL JLC.
  - **Fixation (correction)** : la carte puissance est vissée (M2) sur une **pièce en T** (plastique ou alu) glissée dans le U arrière du profilé (semelle sous les rebords, âme qui sort par l'ouverture ~12–13 mm). → trous M2 **sur l'axe central** de la carte (pas sur les bords), non métallisés, zone libre ~Ø5,5 mm, placés de part et d'autre de la zone chaude (U1/D101/L101) pour bien comprimer le pad. Dessous de carte plat sur la largeur de l'âme du T (pas de picots traversants dans cette bande). Un T en alu en contact avec la cloison (hors ruban arrière) sert aussi de pont thermique.
  - Plusieurs pièces en T (une par groupe de vis) ; **entre les T, pad thermique** (épaisseur = hauteur du T + ~10–20 % de compression) sous la zone chaude → les trous M2 encadrent la zone chaude, aucun trou dans celle-ci.
  - **Pas d'entretoises** : la carte contrôle tient uniquement par ses connecteurs vers la carte puissance (barrettes 2,54 mâle/femelle, une à chaque bout), maintenue par le couvercle du boîtier. USB-C non accessible de l'extérieur.

## Ruban retenu (2026-11-30)
- **BTF-Lighting WS2814 12 V RGBW, 84 LED/m** (3 LED par IC → 28 px/m, 8 bits/canal, blanc froid ~6300 K, IRC 93). Remplace l'UCS8904 envisagé (le 16 bits n'apporte presque rien en Art-Net 8 bits ; le blanc 6300 K est accepté). ~4 $/m.
- Mesure photométrique vendeur (EVERFINE, 13/10/2025, sous 12,0 V, **longueur d'échantillon non indiquée, probablement 1 m**) : R/V/B/W ≈ 0,49 A (5,9 W) chacun, RVB = 1,33 A (16 W, 497 lm), blanc seul 405 lm (69 lm/W). Tous canaux estimés ~21–22 W/m.
- Par carte puissance (2 × 0,75 m) : ~33 W → ~2,9 A en 12 V + carte contrôle → crête self ~3,3 A < IPEAK min LM5013 (3,7 A, datasheet §7.5). **Pas de plafond de luminosité nécessaire** si la mesure est bien par mètre. Un ruban annoncé 29–30 W/m imposerait un plafond WLED ~80 % (luminosité max, pas l'ABL qui raisonne sur le ruban entier alors qu'une carte n'en alimente que la moitié).
- WLED : type SK6812/WS2814 RGBW, ordre des couleurs à vérifier sur un bout de ruban.
- À faire : élargir les pistes +12V vers J601/J602 (~1,4 A par pastille) ; vérifier si le WS2814 a une ligne data de secours.

## Longueurs alu / ruban / diffuseur (à valider plus tard — 2026-12-02)
- Hypothèses : ruban WS2814 coupé tous les 35,714 mm (1000/28) ; bouchons (extensions ABS) de 20 mm à chaque bout avec plaque de bout de 1,6 mm ; ~1 mm de marge par bout entre ruban et plaque.
- Formule : **alu = n × 35,714 − 34,8 mm** ; barre totale = alu + 40 ; diffuseur (entre plaques) = alu + 36,8.
- **Retenu provisoirement : 41 segments avant (1 464,3 mm) → alu ≈ 1 429,5 mm** (≈ 70 mm à retirer des profilés de 1,5 m), barre ≈ 1 469,5 mm, diffuseur ≈ 1 466,3 mm. 42 segments impossibles (diffuseur de 1,5 m trop court).
- Ruban arrière : exclu sur les 99 mm de support en H à chaque bout → ~1 232 mm dispo → 34 segments (1 214 mm).
- Coupure +12 V au milieu : avant 20 | 21 segments, arrière 17 | 17.
- **Procédure** : couper d'abord un ruban de 41 segments et le **mesurer** (les bobines sont des tronçons de 0,5 m soudés, le pas réel varie de quelques mm), puis couper l'alu à L_ruban − 34,8 mm (ou ≈ L_ruban − 31,8 mm pour 2–3 mm de marge par bout), puis le diffuseur à alu + 36,8 mm.
- Le modèle Fusion utilise encore L_barre = 1500 mm (alu 1460 mm) : à mettre à jour une fois la longueur validée.

## Refonte V3.1 — exigences (2026-12-02, à réaliser)
Contexte : modèle Fusion V3.1 (extension ABS de 20 mm à chaque bout, carte contrôle qui dépasse dans l'extension côté A, côté B = carte puissance seule, alu ≈ 1430 mm cf. section longueurs).
- **Carte contrôle** :
  - Remplacer ESP32-C3-WROOM-02U par **ESP32-C3-MINI-1** (antenne PCB, ~13,2 × 16,6 × 2,4 mm) monté **en bout de carte côté embout**, antenne **en débord** du bord de carte (pas de cuivre dessous), plan de masse + vias denses derrière le module (guide Espressif). Plan B même empreinte : MINI-1U (u.FL).
  - Carte **prolongée côté embout** pour que l'antenne soit dans l'extension ABS : ≥ 15 mm de tout métal (alu, carte puissance, inserts/vis) et **≥ 15 mm du ruban avant**.
  - **Baisser la carte** au maximum : face composants vers Y ≈ 9,5 mm au-dessus du dessous de la carte puissance (antenne à ~15 mm du ruban avant) → écart inter-cartes ~7,5–8 mm avec **barrettes femelles basses (~5 mm)**.
  - Décaler **L301** (SRN6045, ~4,5 mm) hors de l'aplomb de **L101** (3,8 mm) ; vérifier toutes les superpositions de hauteur.
  - Envisager 4 couches pour raccourcir la carte (vérifier support PCBA Economic 4 couches).
- **Carte puissance** :
  - **C401 (47 µF 100 V, 10 mm de haut) hors de l'ombre de la carte contrôle**, côté XT30 (zone sans couvercle) ; garder 100 V électrolytique (ESR = amortissement branchement à chaud).
  - Regrouper l'**étage d'entrée côté XT30** : XT30/J402 → F401 → Q401 (+ R401/C402/D402/R402) → C401 → buck ; supprime la longue piste BUS 0,5 mm le long du bord.
  - Carte allongée de ~10–15 mm (≈ 105–110 mm) si nécessaire.
  - **Vis M2 recentrées vers l'axe de la carte** (plus loin des bords longs ; tient mieux dans la languette du support, supprime le débord de l'avant-trou de H2), en restant hors de la zone pad thermique et du buck ; carte un peu plus longue acceptée.
  - **Éloigner le XT30 des barrettes Dupont** (aujourd'hui ~5,5 mm entre broches J701 et corps XT30) : viser ≥ 10–15 mm pour enficher la fiche sans gêner la carte contrôle.
  - Carte puissance qui s'arrête au début de l'alu côté embout (pas de cuivre sous l'antenne).
- **Ensuite** : STEP des deux cartes → Fusion (support en H, couvercle, plot de vis, rainures, aérations recalés à la nouvelle hauteur/longueur).
- **À vérifier avant** : MINI-1 chez JLC (stock, LGA en Economic), barrettes femelles basses 2,54 mm (hauteur, LCSC).

## Fixation de la barre (2026-12-03)
- 2 inserts filetés sur chaque boîtier arrière, juste derrière la carte de contrôle (taille à définir, M3 envisagé).
- Suspension plafond : une vis à œil dans un insert de chaque boîtier ; barres chaînées par câble XT30 mâle-mâle entre boîtiers voisins.
- Alignement bout à bout : languette plastique vissée sur les 2 inserts de chaque boîtier de deux barres voisines (suspension possible depuis la languette).
- Pied au sol : languette verticale du pied vissée sur les 2 inserts du boîtier du bas ; embout avec la carte de contrôle (antenne) en haut.
- Contraintes : inserts/vis métalliques à ≥ 15 mm de l'antenne MINI-1 ; boîtiers vers le haut, diffuseur vers le bas/public.
- Fiche technique : v2/plans/fiche-technique-barre-led-V3.2.pdf (générée par v2/plans/fiche_technique.py).

## V4 — carte unique (2026-12-07)
- Projet : `v4/carte-unique/led-bar-v4.kicad_pro` (fusion puissance V3.2 + contrôle V3.2, sans barrettes de liaison). 2 couches, composants sur une face, carte 154,6 × 15,6 mm plaquée sous la cloison (16,0 mm entre les jambes alu estimé ; **largeur intérieure de la gouttière arrière confirmée par le fabricant : 18,28 mm** le 2026-12-08, soit ~1,3 mm de jeu par côté ; pattes arrière retirées), MINI-1 à antenne PCB en débord au bout côté embout (alu à ≥ 15 mm de l'antenne).
- Ordre (embout → intérieur) : MINI-1, ESP/USB-C (encoche ~11 mm dans la jambe alu au droit de la bouche), convertisseurs de niveau, trou H1 (M2,5, 39 mm ≈ 25 %), LDO, buck 5 V, buck 12 V (zone pad thermique), trou H2 (98,3 mm), étage d'entrée, C401, XT30 **mâle** (XT30UPB-M, C428721), J402 bus, J602 ruban AR, J601 ruban AV, trou H3 en bout.
- Routage : Freerouting 2.6.0 (Java Temurin) sur DSN exporté par pcbnew, + zones de cuivre pour le nœud de commutation 12 V, la sortie 12 V, le 12 V vers les rubans (bande en face inférieure le long du bord) et le bus 48 V ; retouches manuelles (largeurs puissance, IO2, C402, vias de couture). DRC : 0 erreur, 0 connexion manquante (restent des avertissements de sérigraphie et la synchro des champs LCSC empreinte ↔ schéma).
- Règles : classes Alim_48V (0,5 mm / isolement 0,2 mm), Alim_12V (0,6 / 0,2), Alim_basse (0,3 / 0,2), USB (0,2), piste mini 0,15 mm ; règles .kicad_dru : zone libre 2 mm autour des trous M2,5, bord de carte 0,25 mm pour le MINI-1, isolement interne de l'empreinte U1.
- Points faibles connus : DATA_ARRIERE ne mord plus sur la bande +12 V inférieure que sur ~8 mm au total (sous la via +48 V x≈195 et sous l'étage d'entrée x 207,6–213,5, où la bande garde 1,3 mm ; 1,84 mm ailleurs) ; via dans la pastille de C402 évitée par rotation/décalage de C402. (Arrivée +48 V de U1 élargie à 0,6 mm après suppression manuelle d'une via GND en (188,93 ; 111,78).)
- Sérigraphie (2026-12-07) : textes en anglais, références 0,8 mm sans chevauchement. Libellés en bout de carte : `48V` (XT30), `BUS` +/− (J402), `REAR` / `FRONT` (rubans) et `GND` / `DATA` / `12V` par rangée. Références masquées pour H1–H3, les pastilles à fils, et 21 composants trop serrés ou cachés sous leur boîtier (L101, L301, C401, U1, J501, SW501, U505, colonne de passifs de l'ESP, milieu des rangées du buck 12 V) ; elles restent sur la couche Fab. Boutons : `BOOT` sous SW501 et `RST` au-dessus de SW502 (leurs références et celle de C507 sont masquées). Version au dos : `LED BAR V4  2026-12` (B.SilkS, x ≈ 225, dans le même sens que THERMAL PAD). Marquage `THERMAL PAD` unique (B.SilkS), cadre décalé à x = 179,6 pour dégager H2. Script : `$CLAUDE_JOB_DIR/tmp/scripts/silk_fix.py` ; sauvegarde avant changement : `v4/carte-unique/freerouting/led-bar-v4-avant-serigraphie.kicad_pcb`.

### V4 — chanfrein et panneau (2026-12-07)
- Chanfrein 1 mm à 45° sur les deux coins côté XT30 (x = 254,6). Sauvegarde : `v4/carte-unique/freerouting/led-bar-v4-avant-chanfrein.kicad_pcb`.
- Panneau `v4/panel/led-bar-v4-panel.kicad_pcb` : **2 cartes = 1 barre** (B1 complète, B2 puissance seule), ≈ 154,7 × 41,3 mm (ramené de 4 à 2 cartes : minimum JLC de 5 panneaux, donc 5 barres pour un premier essai), séparation V-cut (3 lignes sur Cmts.User, 0,3 mm de dégagement), rails haut/bas de 5 mm, 4 trous d'outillage Ø1,152 mm, 3 repères par face. Les attaches classiques ont été écartées : le seul endroit libre sur les deux bords longs est x 193–237, ce qui laisserait la partie ESP sans maintien.
- L'antenne du MINI-1 dépasse de 5,4 mm à gauche de chaque carte, hors du contour du panneau, et aucun rail n'est prévu de ce côté. À faire confirmer par JLC.
- Montage mixte : 1 carte complète et 1 carte « puissance seule », sans les 3xx (buck 5 V) ni les 5xx (ESP, USB, BOOT/RST, LDO, adaptateurs de niveau). Ça se gère dans le BOM et le fichier de placement, pas dans le PCB.
- Regénération : `v4/panel/make_panel.sh` (KiKit 1.8.1 avec le Python de KiCad, puis remplissage des zones avec les règles du projet, KiKit ne les respectant pas).
- Fichiers JLC du panneau : `v4/fab/jlcpcb-panel-2026-12-08/` (Gerber zip, BOM 37 lignes / 88 pièces, CPL 88 lignes, LISEZMOI). B1 complète (61 pièces), B2 puissance seule (27 pièces). Soudé à la main : J401 (XT30). L101 ajoutée au BOM : SRP1038C-330M (C7320527) en rupture chez JLC (5 en stock pour 8–10 nécessaires), remplacée par la **SRP1038A-330M (C2041318, 22 en stock)**. Même boîtier 11 × 10 × 3,8 mm et même plan de pastilles (13,6 / 5,4 / 3,5 mm), donc même empreinte. 3,5 A nominal, saturation 5 A (−20 % L), 92/112 mΩ, AEC-Q200. Saturation 5 A au lieu de 6 A : toujours au-dessus du pic de ~3,3 A et de la limite de 3,8 A fixée plus haut. Champs LCSC/MPN mis à jour dans le schéma. Fichier de placement dérivé de l'export Konnect de la carte seule (correction J501 180° → 0°), translaté par carte ; les coordonnées des U1 recoupent le panneau. À vérifier dans l'aperçu JLC.
- **L101 définitive (2026-12-08) : FANGCHENG FCH1050-330M (C20415549, ~1000 en stock, 0,29 $)**, choisie pour sa marge : 33 µH, 5 A nominal, saturation 6 A (−30 % L), 72/90 mΩ, moulée 11,5 × 10,5 × 5,0 mm max. Nouvelle empreinte `led-bar-v2:L_FANGCHENG_FCH1050` (pastilles 2,5 × 4,0 mm, centres à 7,0 mm, 9,5 mm hors tout, d'après la datasheet `datasheets/L101_FCH1050-330M_FANGCHENG_C20415549.pdf`), zone de dégagement à 0,15 mm pour éviter D101. Modèle 3D `led-bar-v2.3dshapes/L_FANGCHENG_FCH1050.step` généré avec build123d d'après les cotes. Remplacement fait dans KiCad (« Mettre à jour le PCB depuis le schéma »), car Konnect refusait (`routed_pad_moved`) alors que seules des zones touchaient les pastilles. DRC : 0 erreur, 0 connexion manquante. Fichiers de commande : `v4/fab/jlcpcb-panel-2026-12-08-fch1050/`, qui remplace `jlcpcb-panel-2026-12-08/` (resté avec la SRP1038A).
- Rotations JLC (fichier de placement, relevées dans l'aperçu JLC le 2026-12-08) : SOT-23-5 +180°, SOT-23-6 (U505) −90°, SOIC-8-EP (U1) −90°, J501 à 180° (la règle Konnect `kicad-hro-type-c-31-m-12` 180° → 0° donne un connecteur retourné ici). Le reste est correct tel quel. Corrections intégrées au générateur `panel_bom_cpl.py`.
- **Revue électrique externe (2026-12-08)**, dossier `review/v4-electrique/`. Aucune erreur de schéma ni d'empreinte. Corrections faites :
  - L101 en **FCH1050-470M 47 µH (C20415550)** : la crête atteignait 3,55–3,67 A pour une limite minimale de 3,7 A (2,9 A de rubans + 0,2 A côté 5 V, L −20 %). Avec 47 µH, environ 3,4 A.
  - **Refonte autour de U1** : C109 (4,7 µF 100 V) collé sous les broches 1–2, retour de masse par une via ; R103 (RON) sous la broche 4, l'ancien tracé de 23 mm le long du nœud de commutation est supprimé ; R101/R102/C102 regroupés à droite, EN le long du bord. Script `$CLAUDE_JOB_DIR/tmp/scripts/rework_u1.py`, sauvegarde `v4/carte-unique/freerouting/led-bar-v4-avant-refonte-U1.kicad_pcb`.
  - **D101 (thermique)** : 9 vias de 0,3 mm dans la languette et un îlot de cuivre de 22 mm² au dos, même réseau (nœud de commutation), zone `SW_D101_bas` de priorité 3, sous le pad thermique isolant.
  - **+12 V** : 4 vias de 0,8/0,4 mm de plus vers la bande `12V_tronc_bas`, soit 6 au total.
  - **D401 → SMBJ51A (C1973217)** : écrêtage à 82,4 V, toujours sous les 100 V, et une alim à 50 V reste en dessous du claquage.
  - Libellés de C15850 corrigés en 10 µF 25 V X5R (C301/C304/C305/C504/C505/C507) et LCSC de U502/U503 passé à C7484 : corrigés à la main dans KiCad le 2026-12-08, car les feuilles 04 et 05 contiennent des instances du projet V3.2 que Konnect refuse de modifier. Le schéma est à jour ; le générateur de BOM ne force plus rien.
  - Non fait : l'étranglement de 0,2 mm sur `Net-(D401-K)` (208,5 ; 110,2 → 111,5), à 0,62 mm de la via de grille de D402. Pour la V5.
  - Montage : le dessous de la carte sera isolé de l'alu sur toute la longueur. Les broches traversantes du XT30 et des pastilles sont sur `BUS_48V`, avant le fusible.
  - Pour la V5 : démarrage progressif qui limite vraiment le dV/dt (crête d'environ 6 A pendant 1,4 ms aujourd'hui) ; retour de masse du bus partagé avec la masse des rubans.
- **Tests à faire sur le prototype** :
  1. Courant de 0,75 m de ruban en blanc à 100 % sous 12,0 V. Si on dépasse ~2,9 A par carte, plafonner la luminosité dans WLED.
  2. Température de la languette de D101 (thermocouple), blanc à 100 %, 30 min, boîtier fermé. La jonction doit rester bien sous 150 °C.
  3. Nœud de commutation à la première mise sous tension : le creux ne doit pas descendre sous −3 V au-delà de 20 ns (§7.1 LM5013).
  4. Branchement à chaud du XT30 : vérifier que F401 tient et observer l'appel de courant.
- Fichiers de commande à jour : `v4/fab/jlcpcb-panel-2026-12-08-revue/` (BOM 37 lignes / 88 pièces, fichier de placement 88 lignes). Les dossiers `jlcpcb-panel-2026-12-08/` et `-fch1050/` sont périmés.
- Retour de la page BOM JLC (2026-12-08) : MINI-1 (C2838502) en « Standard Only » → assemblage Standard obligatoire. U502/U503 : C12494 à 0 en stock → C7484 (TI SN74AHCT1G125DBVR, SOT-23-5, même brochage), pour l'instant substitué dans le BOM seulement ; Konnect refuse de modifier ces symboles dans `05_esp32.kicad_sch` (enregistrements d'instance du projet V3.2 restés dans la feuille).
