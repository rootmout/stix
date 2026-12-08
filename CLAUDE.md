# stix — consignes pour Claude

Réponds en **français**. Projet : carte stix (barre LED 48 V, ESP32-C3), KiCad 10, piloté via le serveur MCP **Konnect** (`.mcp.json`). Commence par lire `DESIGN.md` (état de la carte) et `claude/HANDOFF.md` (passation de la session précédente, outils et pièges).

## Règles de travail
- **Ne jamais modifier à la main** (Edit, sed, scripts texte) les `.kicad_sch`, `.kicad_pcb`, `.kicad_pro`, `.kicad_sym`, `.kicad_mod`, `fp-lib-table`, `sym-lib-table`. Toutes les modifications passent par les outils Konnect, ou par l'API Python `pcbnew` de KiCad (chargement / `SaveBoard`) quand Konnect ne sait pas faire.
- `.kicad_dru`, `DESIGN.md`, scripts, CSV et notes : modification directe autorisée.
- **Scripts `pcbnew` = KiCad fermé.** Demander à l'utilisateur de quitter KiCad (Cmd+Q, gestionnaire de projet compris), vérifier avec `pgrep -fl "KiCad.app/Contents/MacOS/kicad$"` et l'absence de `~*.lck`. Toujours travailler sur une copie, passer le DRC, faire une sauvegarde, puis installer.
- Charger la carte **depuis le chemin du projet** (`hardware/stix/stix.kicad_pcb`). Sinon `SaveBoard` réécrit un `.kicad_pro` avec les réglages par défaut et les règles ne sont plus appliquées (fausses erreurs de largeur de piste, remplissages de zones faux).
- Les outils Konnect « live » (déplacement, pistes, `update_pcb_from_schematic`, `export_manufacturing_package` JLC…) demandent au contraire **la carte ouverte dans KiCad** ; `update_pcb_from_schematic` demande aussi le schéma fermé dans l'éditeur.
- **Pas de commit ni de push sans demande explicite.** Le push passe par une clé SSH matérielle : c'est l'utilisateur qui lance `! git push`.
- Avant une modification de layout importante : montrer le placement (rendu) avant de router.
- Après toute modification de la carte : DRC (0 erreur, 0 connexion manquante), puis régénérer le panneau et les fichiers JLC dans un **nouveau** dossier de `hardware/fab/`.
- Ne rien supprimer sans montrer la liste et obtenir l'accord.

## Outils
- KiCad 10 : `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` ; Python avec `pcbnew` : `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`.
- KiKit (panneau) : non installé de façon permanente. `<python KiCad> -m pip install --target <dossier> kikit`, puis `KIKIT_PATH=<dossier>` (voir `hardware/panel/make_panel.sh`).
- CAD : `~/.venvs/cad/bin/python` (build123d) pour les modèles STEP.
- Rendus : `kicad-cli pcb render --side top|bottom --zoom … --pan …` puis `sips` pour recadrer.
