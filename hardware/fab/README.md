# Manufacturing: ordering stix at JLCPCB

Boards are made and assembled by JLCPCB as **customer panels**, with V-cuts and 5 mm rails. Each folder here holds a complete set of files for one revision:

Version numbering: the revisions of v0.1.0 are now numbered as patch versions (r6 = v0.1.6, r7 = v0.1.7). Older folders keep their original names.

| Folder | Panel | Use |
|---|---|---|
| [`v0.2.0-jlcpcb/`](v0.2.0-jlcpcb/) | 2 boards = 1 bar, 157.7 × 41.3 mm | 2026-12-17, **current**: M2 standoff notches instead of H1–H3 (board 3 mm longer), DATA pads next to the ESP32, power-only pads at the XT30 end, NTC on GPIO1, gate-drain soft-start, SMBJ54A. Not ordered yet. |
| [`v0.1.7-jlcpcb/`](v0.1.7-jlcpcb/) | 2 boards = 1 bar, 154.7 × 41.3 mm | 2026-12-11: replaced r6 on the same order (order cancelled on 2026-12-16, BOM doubled on re-upload; superseded by v0.2.0) ("Replace File"): larger L101 pads, aluminium-end mark, no screw-head circles on `User_Comments`. |
| [`v0.1.0-r6-jlcpcb/`](v0.1.0-r6-jlcpcb/) | 2 boards = 1 bar | Ordered on 2026-12-08, replaced by v0.1.7. |
| [`v0.1.0-r6-3barres-jlcpcb/`](v0.1.0-r6-3barres-jlcpcb/) | 6 boards = 3 bars, 154.7 × 103.7 mm | Batches: 5 panels = 15 bars. Not ordered yet. Still r6: regenerate with `make_panel.sh` (ROWS=6) before ordering. |
| `v0.1.0-jlcpcb/`, `v0.1.0-r2…r5-jlcpcb/` | — | Obsolete silkscreen revisions. **Do not order.** |

Each folder contains:

| File | Contents |
|---|---|
| `GERBER-stix-panel*.zip` | Gerbers + drill files (PTH/NPTH separate, mm) |
| `BOM-stix-panel.csv` | 40 lines in v0.2.0 (37 before), one per LCSC part, for the **whole panel** |
| `CPL-stix-panel.csv` | Pick-and-place for the whole panel, top side, mm, JLC rotations already corrected |
| `gerbers/` | Unzipped Gerbers and drill maps (PDF) |
| `LISEZMOI.md` | Detailed revision notes (in French) |

## Board population

Panel rows alternate full and power-only boards, starting from the rail with the text (B1):

- **B1, B3, B5: full board**, 66 parts (v0.2.0): ESP32-C3-MINI-1, USB-C, 5 V buck, LDO, level shifters, NTC, 12 V buck, 48 V input.
- **B2, B4, B6: power only**, 29 parts (v0.2.0): 12 V buck and 48 V input. No 3xx or 5xx parts, no TH501, no U3.
- **Hand-soldered**, not assembled by JLC: J401 (XT30UPB-M), one per board.
- **Never populated:** C303 (DNP), wire pads J402 and J601–J605 (v0.2.0; up to v0.1.7: J402/J601/J602 and mounting holes H1–H3).

## JLCPCB options

### PCB
- 2 layers, FR-4 TG135, **1.6 mm**, 1 oz copper, green, white silkscreen.
- Surface finish: **ENIG recommended** (MINI-1 bottom pads). Lead-free HASL also works.
- **Different Design: 1. Delivery format: Panel by Customer.** Panel format: Column 1 × Row 2 (or Row 6 for the 3-bar panel).
- Vias tented, minimum via 0.3 mm. Remove Mark is fine.
- **PCB Remark** (V-cuts are not detected automatically):
  ```
  V-cut lines on User_Comments layer: 3 horizontal lines, no vertical. The U-shaped notches on the board edges are routed cutouts that end on the V-cut lines.
  ```
  (The second sentence from v0.2.0 on.)
  For the 3-bar panel: `7 horizontal lines, no vertical`.

### Assembly
- **PCBA type: Standard.** The ESP32-C3-MINI-1 (C2838502) is "Standard only".
- Top side only. Parts Selection: By Customer. Solder paste: high temp (lead-free).
- **Edge Rails/Fiducials:**
  - 2-board panel: **Added by JLCPCB**. Standard PCBA needs at least 70 mm on each side, and this panel is only 41.2 mm wide. JLC adds rails up to 154.6 × 71.2 mm (about +$2.40 on the PCB).
  - 6-board panel: **Added by Customer** (103.7 mm, rails already included).
- **Assembly remark: Yes**, with the text below. Without it, JLC flags the power-only boards for "missing" parts: half of the pads stay empty on purpose.
  ```
  Intentional partial population. The panel holds identical PCBs. B1 (next to the rail text) is fully populated; B2 is power-only: all 3xx and 5xx parts, TH501 and U3 are intentionally NOT placed, so empty pads on B2 are normal. The BOM and CPL already reflect this. Never populated on any board: J401, J402, J601-J605, C303.
  ```
  For the 6-board panel, replace the second sentence with: `B1, B3, B5 (B1 next to the rail text) are fully populated; B2, B4, B6 are power-only:` and keep the rest.

### Bill of Materials step: the important one
- **File provided as: "Complete File, just proceed with my own files".**
  The default, "Single Piece, pls help me repeat the data", treats the BOM as a single board and multiplies every quantity by the number of boards in the panel. That doubled the part cost on the first 2-board order (cancelled), and quoted $846 of parts instead of about $142 for 15 bars on the 6-board panel.
- **Re-uploading files ("Replace File") resets this option to "Single Piece".** Select "Complete File" again after every upload. This doubled the parts on the v0.1.7 re-upload and the order was cancelled.
- Check the quantities after "Process BOM & CPL". Per panel:

  | Part | 2-board panel | 6-board panel |
  |---|---|---|
  | ESP32-C3-MINI-1 (C2838502) | 1 | 3 |
  | LM5013DDAR (C5383001) | 2 | 6 |
  | NCE01P18K (C115990) | 2 | 6 |
  | Placements | 95 (v0.1.7: 88) | 285 (v0.1.7: 264) |

  Cheap passives show higher quantities (JLC minimum order of 5–20): that is normal.

### Component Placements step
Rotations are already corrected in the CPL, as checked in the JLC preview on 2026-12-08:
- SOT-23-5 (U3, U502, U503, U504): +180°.
- U505 (SOT-23-6) and U1 (SOIC-8-EP): −90°.
- J501 (USB-C): kept at 180°.

Checked correct as-is: MINI-1, D101, D401, D402, D501, D502, Q401, C401.

For D402 (BZT52C12, C19077410), the pink bar in the JLC preview appears on the **anode** side: this is expected.

The MINI-1 antenna overhangs the panel outline by 5.4 mm on the left, where there is no rail. JLC may ask about it.

## Regenerating the files

Requirements: KiCad 10 and KiKit 1.8.1. KiKit is installed in a separate folder:
```
<python KiCad> -m pip install --target <kikit> kikit
```
`<python KiCad>` is `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`.

```sh
cd hardware/panel
# 2-board panel; for 6 boards: ROWS=6 TEXT='STIX v0.2.0 - 3 x (ESP + POWER)' NAME=stix-panel-3x ... ../panel-3x
KIKIT_PATH=<kikit> ./make_panel.sh ../stix/stix.kicad_pcb .

kicad-cli sch export bom --fields 'Reference,Value,Footprint,LCSC,${DNP},${EXCLUDE_FROM_BOM},${EXCLUDE_FROM_BOARD}' \
  --labels 'Ref,Value,Footprint,LCSC,DNP,NoBOM,NoBoard' --group-by '' --ref-range-delimiter '' \
  -o /tmp/bom.csv ../stix/stix.kicad_sch
<python KiCad> ../fab/tools/single_cpl.py ../stix/stix.kicad_pcb /tmp/cpl.csv
<python KiCad> ../fab/tools/panel_bom_cpl.py /tmp/bom.csv /tmp/cpl.csv ../stix/stix.kicad_pcb stix-panel.kicad_pcb ../fab/<folder>

kicad-cli pcb export gerbers --subtract-soldermask \
  --layers F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts,Cmts.User \
  -o ../fab/<folder>/gerbers/ stix-panel.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th \
  --generate-map --map-format pdf -o ../fab/<folder>/gerbers/ stix-panel.kicad_pcb
cd ../fab/<folder>/gerbers && zip ../GERBER-stix-panel.zip *.g* *.drl
```

- `make_panel.sh` builds the panel with KiKit, refills the zones with the project rules, and runs a DRC.
- `panel_bom_cpl.py` builds the panel BOM and CPL:
  - it suffixes designators with `_B1`, `_B2`…;
  - it keeps the 3xx/5xx/U3 parts on even rows only (B1, B3…);
  - it skips J401 and parts without an LCSC number;
  - it applies the JLC rotation corrections.

Always generate into a **new** folder, and compare it with the previous one before ordering.
