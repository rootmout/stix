# Passation — session du 2026-12-07 / 2026-12-08

Session longue qui a mené la carte unique V4 jusqu'à la release **stix v0.1.0** (tag git, poussé sur `github.com/rootmout/stix`). Le dossier du dépôt s'appelait `~/Projects/led-bar-v2` ; il est maintenant `~/Projects/stix`.

## État au 2026-12-08
- Carte `hardware/stix/stix.kicad_pcb` : ERC 0, DRC 0 erreur / 0 connexion manquante. Avertissements connus et acceptés : contour du MINI-1 hors carte (antenne en débord), U1 et J501 différents de leur copie en bibliothèque (empreintes modifiées volontairement), MPN absent sur l'empreinte de D401, H1–H3 « extra footprint ».
- Panneau `hardware/panel/stix-panel.kicad_pcb` (2 cartes : B1 complète, B2 puissance seule), V-cut.
- Commande JLC : `hardware/fab/v0.1.0-r6-jlcpcb/` **commandée le 2026-12-08** (5 panneaux, 2 assemblés, Standard ; la 1re commande a été annulée à cause des quantités du BOM, voir les pièges). `v0.1.0-jlcpcb` et `-r2` à `-r5` sont obsolètes. Le XT30 est soudé à la main.
- Panneau 3 barres (6 cartes) : `hardware/panel-3x/` et `hardware/fab/v0.1.0-r6-3barres-jlcpcb/`, pour une série de 15 barres (pas commandé).
- Documentation du dépôt **en anglais** : `README.md` (logo, rendus dans `docs/images/`), `DESIGN.md`, guide de commande `hardware/fab/README.md`. Les notes Claude (`CLAUDE.md`, `claude/`) et les LISEZMOI des dossiers de fabrication restent en français.
- Revue électrique externe faite et intégrée (`review/v0.1.0-electrique/`, résumé dans `DESIGN.md`).

## À faire ensuite
- Retour de la commande : vérifier l'aperçu JLC (rotations), puis les **tests prototype** listés dans `DESIGN.md` (courant du ruban, température de D101, nœud de commutation, branchement à chaud, ordre des couleurs).
- V5 : voir la section « For V5 » de `DESIGN.md`.

## Pièges connus
- **Feuilles 04 et 05** (`04_buck_5v`, `05_esp32`) : elles contiennent encore des instances de symboles du projet `led-bar-controle-v3.2`. `edit_schematic_component` de Konnect refuse alors (`ambiguous_target`). Contournement : l'utilisateur modifie le champ dans KiCad (Ctrl+F sur la référence, double-clic, Symbol Properties, puis File → Save). Attention : KiCad garde parfois la modification dans `.history` (autosave) sans l'enregistrer, il faut vraiment sauvegarder.
- **Konnect ne supprime ni via ni zone**, et refuse un remplacement d'empreinte quand des pastilles « routées » bougent (`routed_pad_moved`, même si seules des zones les touchent). Contournements : faire faire « Update PCB from Schematic » avec « Replace footprints » à l'utilisateur, ou passer par un script `pcbnew` (KiCad fermé).
- **pcbnew Python (SWIG)** : `Remove()` sur un élément de footprint ou de carte corrompt ensuite les types SWIG (`SwigPyObject is not iterable`). Faire toutes les suppressions **à la fin** avec `b.Delete(item)`, juste avant `ZONE_FILLER` et `SaveBoard`. `FOOTPRINT.GetFieldByName` et `AddField` n'existent pas : passer par `GetFields()`.
- Bibliothèques : le nom interne reste `led-bar-v2` (`led-bar-v2.pretty`, `.3dshapes`, `.kicad_sym`), chemins `${KIPRJMOD}/../../…`. Le projet et le panneau doivent donc rester à deux niveaux sous la racine (`hardware/stix`, `hardware/panel`).
- Sérigraphie importée d'un SVG : un `gr_poly` (PCB_SHAPE polygone) n'enregistre que son **premier contour**. Après `Fracture()`, créer un PCB_SHAPE par contour (voir `claude/scripts/silk_r6.py`, `svgpath.py`) et relire la carte pour vérifier.
- KiKit : il faut `--source 'tolerance: 6mm'` pour garder le MINI-1 dont l'antenne dépasse. Son remplissage de zones ignore les règles `.kicad_dru` : `make_panel.sh` relance le remplissage avec `pcbnew`.
- Sérigraphie au dos : textes en miroir, angle 0° (depuis r3) ; ils se lisent dans le rendu `kicad-cli --side bottom` (carte retournée de gauche à droite). Le logo est un polygone : le garder dans le même sens que les textes.
- Fichier de placement JLC : `hardware/fab/tools/single_cpl.py` reproduit l'export Konnect (milieu des pastilles, Y négatif) sans KiCad ouvert. `panel_bom_cpl.py` applique les rotations relevées dans l'aperçu JLC (SOT-23-5 +180°, SOT-23-6 et SOIC-8 −90°, J501 à 180°), retire les blocs 3xx/5xx de la carte B2 et fusionne le BOM par numéro LCSC (JLC refuse les doublons).
- LCSC bloque le téléchargement des datasheets (pages HTML vides) ; demander le PDF à l'utilisateur. Les sites Espressif, TI et Bourns fonctionnent avec `curl`.
- **Commande JLC, étape BOM : choisir « Complete File, just proceed with my own files ».** Par défaut (« Single Piece… »), JLC multiplie le BOM par le nombre de cartes du panneau (×2 sur la 1re commande, ×6 sur le devis 15 barres : 846 $ au lieu de ~142 $). Le PCBA Standard exige aussi ≥ 70 mm de chaque côté (rails JLC pour le panneau de 2 cartes). Détails : `hardware/fab/README.md`.
- Stock JLC : la base locale Konnect n'est pas à jour (C12494 affichait 2 738 pièces alors que JLC était à 0). Le stock réel se vérifie sur la page BOM de JLC.

## Scripts (`claude/scripts/`, références de la session)
Ils fonctionnaient sur la carte telle qu'elle était à ce moment-là : les UUID et les coordonnées sont figés, à relire avant de les réutiliser. Lancement avec le Python de KiCad, KiCad fermé, sortie vers une copie.
- `silk_v2.py` : fonctions de placement de texte sans collision (obstacles, `collides`, `place`), réutilisées par `silk_v3.py`.
- `silk_v3.py` : logo SVG (bandeau à lettres évidées, soustraction booléenne), URL et version au dos, `stix` au dessus.
- `silk_fix.py` : première passe de nettoyage de la sérigraphie (références 0,8 mm, libellés des connecteurs). Les chemins de sortie pointent vers l'ancien dossier temporaire.
- `rework_u1.py` : refonte autour de U1 (après la revue) ; exemple de suppression de pistes et vias, de déplacement de pièces, d'ajout de pistes, de vias et d'une zone.
- `chamfer.py` : chanfrein des coins côté XT30.
- `board.py`, `geom.py`, `pads.py` : vérificateur de dégagement (`via_ok`) utilisé pour router à la main.
- `prep_dsn.py`, `import_check.sh` : boucle Freerouting (export DSN par pcbnew, retouches, import SES, DRC). Chemins de l'ancien projet `led-bar-v4`.
- `fch1050_step.py` : modèle STEP de l'inductance FCH1050 (build123d).
