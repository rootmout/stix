# Revue indépendante — carte LED bar v2 (48 V → 12 V / 5 V / ESP32-C3)

## Ta mission

Tu es relecteur hardware **indépendant et contradictoire**. Une autre instance a conçu cette carte ; ton travail est de trouver ce qui ne marchera pas, ce qui est fragile et ce qui coûte trop cher — pas de confirmer que c'est bien.

Règles :
- **Les exigences (§1) font foi.** Le fichier `../DESIGN.md` contient les *décisions et calculs du concepteur* : traite-les comme des **affirmations à vérifier**, pas comme des faits. Refais les calculs toi-même.
- **Fais ta propre passe d'abord**, sur le schéma / la netlist / la BOM. Ne lis la liste « points déjà connus » (§5) qu'après, pour la confirmer ou la contredire.
- **Chaque constat doit être prouvé** : référence datasheet (document + section/figure/page), calcul chiffré, ou net/broche précise de la netlist. Si tu n'as pas la datasheet, cherche-la (site fabricant, LCSC) ; si tu ne peux pas vérifier, dis-le explicitement au lieu de supposer.
- **Ne modifie aucun fichier du projet.** Écris ton rapport dans `review/RAPPORT.md`.
- Ne propose pas de refonte complète : des corrections ciblées, chiffrées.

## 1. Exigences

**Usage**
- Barre néon 1,5 m, section 2 × 2 cm, profilé alu ; une carte à **chaque extrémité**.
- Deux rubans **UCS8904 RGBW 12 V, 96 LED/m (~32 px/m), ~20 W/m** : un à l'avant, un à l'arrière. Chaque carte alimente **la moitié de chaque ruban** (+V coupé au milieu ; GND et DATA continus) → ~30 W en 12 V par carte (~2,5 A) + ~0,25 A pour le 5 V.
- Usage **stroboscopique / spectacle**, pas d'éclairage continu à pleine puissance. Température ambiante : intérieur, salle de spectacle.
- Contrôle **Wi-Fi uniquement** (WLED / Art-Net), pas de fil data entre barres.

**Alimentation**
- Bus **48 V** (alim réglée ≤ 50 V), barres chaînées par câbles XT30 mâle-mâle, **max 5 barres par chaîne** → le bus traverse la carte (XT30 femelle + pastilles fil 1 mm²) avec **~7,5 A** traversants.
- Branchement **à chaud** possible. Inversion de polarité : acceptable que le fusible grille, pas que la carte brûle.
- Démarrage seulement au-dessus de ~36 V (UVLO).

**Carte A / carte B**
- Carte A (une par barre) : tout monté, dont ESP32-C3, USB-C (programmation + alimentation seule par USB), buck 5 V, sorties data 5 V vers les deux rubans.
- Carte B : seulement l'entrée 48 V + le buck 12 V (blocs 3xx/5xx non montés). Le data arrive par le ruban depuis la carte A.

**Mécanique**
- PCB **16 mm de large max**, longueur libre (actuellement 171 mm), 2 couches, composants **sur une seule face**.
- Face sans composants plaquée sur la cloison alu via pad thermique (dissipation du buck). Hauteur dispo côté composants ~30 mm.

**Fabrication / coût**
- Série : 15 barres (15 cartes A + 15 cartes B), devis basé sur 30 cartes A.
- Assemblage **JLCPCB Economic**, face du dessus ; XT30, pastilles fil et L101 soudés à la main.
- Devis JLC actuel (30 cartes A, Economic) : PCB 13,50 $ + PCBA 318,35 $ dont composants 235,46 $ et frais pièces extended 61,80 $ (~3 $ par ligne extended) → **~11 $ par carte** hors port/TVA.

## 2. Fichiers fournis (dans `review/` sauf mention)

| Fichier | Contenu |
|---|---|
| `schema-led-bar-v2.pdf` | Schéma complet, 6 feuilles (01 entrée 48 V, 02 buck 12 V, 04 buck 5 V, 05 ESP32, 06 sorties rubans ; 03 est une feuille orpheline) |
| `netlist-led-bar-v2.xml` | Netlist KiCad (composants, valeurs, empreintes, champ LCSC, nets) — **source de vérité pour la connectivité** |
| `bom-prix-jlc-carteA.csv` | BOM carte A telle que matchée par JLC : fabricant, MPN réel, description, Basic/Extended, prix réel pour 30 cartes et par carte |
| `BOM-JLC-carteB.csv` | Sous-ensemble monté sur la carte B |
| `pcb-led-bar-v2.pdf` | Layout (F.Cu, B.Cu, Fab, contour) |
| `../DESIGN.md` | Décisions et calculs du concepteur (à challenger) |
| `../datasheets/` | LM5013, TPS560200, SRP1038CC (L101), SRN6045TA (L301), NCE01P18K (`DOC013159850-2.pdf`), XT30PW-F. `DS_smbj58ca.pdf` est obsolète (pièce non retenue). |
| `../fab/jlcpcb-2026-11-28/` | Gerbers, BOM et CPL envoyés à JLC |

Datasheets ajoutées dans `../datasheets/` (PDF LCSC de la **pièce réellement achetée**, préfixe = repère) : F401 JFC1206-1200FS, U504 AP2112K MSKSEMI, U505 USBLC6 UMW, D401 SMBJ48A ST (couvre toute la série SMBJ, dont SMBJ51A), U502/U503 74AHCT1G125 Nexperia, U501 ESP32-C3-WROOM-02U, J501 HRO TYPE-C-31-M-12, D101 PDS5100. Ruban : `Ruban_UCS8904B_ledyilighting.pdf` (UCS8904**B**, copie revendeur, pas de datasheet officielle UCS trouvée ; la variante exacte du ruban acheté n'est pas confirmée).

Si tu as accès aux outils KiCad (MCP Konnect) dans ce dépôt, tu peux aussi lancer ERC/DRC et interroger le projet `led-bar-v2.kicad_pro` — **en lecture seule**.

## 3. Axes de revue

**A. Électrique, bloc par bloc**
1. Entrée 48 V : fusible (calibre, tension, temporisé ?), TVS (tension de claquage vs alim 50 V, tension d'écrêtage vs tenue en tension de tout ce qui est derrière), soft-start P-MOS (Vgs, temps, SOA au branchement à chaud avec C401 + céramiques), comportement en inversion de polarité, courant d'appel.
2. Buck 12 V LM5013 (COT non synchrone) : fréquence, rétroaction, injection de ripple type 3, condensateur de bootstrap, UVLO, choix L101 (saturation à chaud, courant crête vs limite de courant du CI), diode D101 (tension, courant, pertes), condensateurs d'entrée/sortie (tension, perte de capacité DC-bias), stabilité, comportement au démarrage avec la charge des rubans.
3. Buck 5 V TPS560200 : valeurs vs datasheet, EN flottant, dimensionnement L301 / condos (X5R vs X7R, tension, DC-bias), marge de courant pour pics Wi-Fi.
4. ESP32-C3 : brochage module, straps de démarrage (GPIO2/8/9), EN (RC), alimentation (OU de diodes VBUS / +5 V → LDO, chute de tension, courant pointe Wi-Fi), USB (D+/D−, CC 5,1 k, ESD), choix des GPIO data.
5. Sorties data : 74AHCT1G125 (niveaux d'entrée 3,3 V → sortie 5 V), résistances série, pull-down, comportement au boot, longueur de câble vers le ruban, protection.
6. Sorties 12 V : courant par pastille, fil 0,75 mm², ce qui se passe si un ruban est en court-circuit.
7. Thermique : pertes du LM5013 + diode + self, est-ce viable sur 16 mm de large en 1 oz (et en 2 oz) avec le pad thermique sur l'alu ?

**B. Brochages et empreintes**
- Pour chaque CI, transistor, diode et connecteur : le numéro de broche de l'empreinte correspond-il à la fonction attendue selon la datasheet de la **pièce réellement achetée** (MPN de `bom-prix-jlc-carteA.csv`, attention aux équivalents JLC : AP2112K MSKSEMI, USBLC6 UMW…) ?
- Polarités : diodes, TVS, condensateur électrolytique, XT30.

**C. PCB**
- Largeur des pistes du bus 48 V (~7,5 A) et du 12 V (~2,75 A), vias de transition.
- Boucles de commutation du LM5013 (CIN–VIN–GND–diode), nœud SW, routage FB/RON loin du SW (datasheet LM5013 §9.4).
- Vias thermiques sous le LM5013, plans de masse.
- Isolation entre nets 48 V et le reste.

**D. Coût BOM**
- Pour chaque ligne chère ou « extended » : existe-t-il une pièce **Basic** JLC équivalente (mêmes caractéristiques électriques, même empreinte ou empreinte compatible) ? Chiffre l'économie (prix + ~3 $ de frais par ligne extended, sur 30 cartes).
- Les choix sont-ils surdimensionnés (ex. 100 V là où moins suffit) ou sous-dimensionnés ?
- Pièces à risque d'approvisionnement (stock faible, marque obscure).

**E. Fabricabilité JLC Economic**
- Pas minimal, tailles de boîtiers, composants proches du bord, rotations du CPL suspectes.

## 4. Format du rapport attendu (`review/RAPPORT.md`)

1. **Verdict global** en 3 lignes : la carte fonctionnera-t-elle ? Qu'est-ce qui bloque une commande ?
2. **Tableau des constats**, trié par gravité :

| ID | Bloc | Gravité | Constat | Preuve (datasheet §/page, calcul, net) | Correction proposée | Confiance |
|---|---|---|---|---|---|---|

   Gravité : **BLOQUANT** (ne marchera pas / casse / dangereux), **IMPORTANT** (marge insuffisante, fiabilité), **MINEUR** (amélioration), **COÛT** (économie possible).
   Confiance : élevée (vérifié sur datasheet), moyenne, faible (à confirmer).
3. **Optimisations coût** : tableau ligne BOM → alternative (LCSC, Basic/Extended) → économie sur 30 cartes, avec les vérifications électriques à faire.
4. **Ce que tu as vérifié et trouvé correct** (liste courte, avec la référence).
5. **Ce que tu n'as pas pu vérifier** et pourquoi.

## 5. Points déjà identifiés comme incertains par le concepteur

À lire **après ta propre passe**. Confirme ou contredis chacun, avec preuve.

- Brochage PowerDI-5 de D101 (languette = cathode = pad 1 ?).
- Brochage du module ESP32-C3-WROOM-02U vs empreinte KiCad.
- Polarité du XT30 (pad 1 = −, pad 2 = + d'après la sérigraphie de l'empreinte).
- Fusible C136345 (JFC1206-1200FS) : est-il temporisé ? Tient-il le courant d'appel ?
- L101 Isat 6 A alors que TI recommande Isat > 7 A (limite de courant max du LM5013 : 5 A).
- SMBJ48A avec une alim à 50 V max.
- C15850 (10 µF 25 V **X5R** 0805) utilisé en entrée 12 V du buck 5 V (C301) : capacité restante sous 12 V.
- AP2112K de marque MSKSEMI (équivalent JLC) : brochage et performances identiques à l'original Diodes Inc. ?
- Piste DATA_ARRIERE de 0,2 mm longeant le bus 48 V.
