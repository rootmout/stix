# stix

Barre LED RGBW de 1,5 m pilotée en Wi-Fi (ESP32-C3, WLED / Art-Net), alimentée par un bus 48 V chaîné de barre en barre. Deux rubans WS2814 12 V (avant et arrière) ; chaque barre porte deux cartes stix, une complète (ESP32) et une en puissance seule.

**Version : v0.1.0** (2026-12-08), première série de prototypes.

| Dossier | Contenu |
|---|---|
| `hardware/stix/` | Projet KiCad 10 de la carte (`stix.kicad_pro`) |
| `hardware/panel/` | Panneau de fabrication (2 cartes) et script KiKit |
| `hardware/fab/` | Fichiers JLCPCB par version et générateurs BOM / placement |
| `review/` | Dossier de revue électrique de la v0.1.0 |
| `mechanical/` | Profilé, plans, modèles 3D |
| `datasheets/` | Datasheets des composants principaux |
| `led-bar-v2.*`, `libs/` | Bibliothèques KiCad du projet |

Notes de conception, calculs et tests à faire : [`DESIGN.md`](DESIGN.md).
