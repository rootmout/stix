# stix: design notes

A 1.5 m LED bar (aluminium profile 20 × 19.02 mm), lit on both sides, controlled over Wi-Fi (WLED / Art-Net), powered by a 48 V bus chained from bar to bar.

Current version: **v0.1.0** (2026-12-08), first JLCPCB order. The full history of earlier versions (V1, V2, and the two-board V3.2, plus the options that were dropped) is in git: commit "Nettoyage du dépôt et passage au projet stix", file `DESIGN.md`.

## System
- **Strips:** BTF-Lighting **WS2814 12 V RGBW**, 84 LED/m (28 px/m, 8 bits per channel, cold white ~6300 K, CRI 93). About 21–22 W/m with all channels on (vendor figure, probably for 1 m). One front strip and one rear strip.
- **48 V bus:** XT30 + a pair of 1 mm² wires running through the bar. About 5 bars per chain at most (about 7.5 A).
- **Two identical boards per bar**, one at each end. Each one powers half of each strip: the strips' +12 V is cut in the middle, GND and DATA are continuous.
  - **B1, full board:** ESP32-C3-MINI-1, USB-C, 5 V buck, LDO, level shifters.
  - **B2, power only:** same PCB, blocks 3xx and 5xx not populated. DATA comes through the strip: do not solder the DATA wire.
- Load per board: about 2.9 A at 12 V (two half-strips) + < 0.2 A on the 5 V side → about 0.8 A at 48 V.
- **Lengths** (to be confirmed by measuring a cut strip): the strip is cut every 35.714 mm. Aluminium = n × 35.714 − 34.8 mm. Chosen: 41 segments at the front (aluminium ≈ 1429.5 mm, bar ≈ 1469.5 mm, diffuser ≈ 1466.3 mm); 34 segments at the rear. +12 V cut: front 20 | 21, rear 17 | 17.

## stix board (`hardware/stix/`)
KiCad 10, 2 layers, 154.6 × 15.6 mm, 1.6 mm, 1 oz copper. Components on one side only (top). The bottom side lies against the aluminium wall, with an **insulating thermal pad** under the 12 V buck area and **insulation along the whole length**: the through-hole pins of the XT30 and the pads are on `BUS_48V`, before the fuse. Corners on the XT30 end are chamfered to 1 mm.

Order along the board (bar end → inside of the bar): MINI-1 (PCB antenna overhanging), USB-C, BOOT/RST, level shifters, hole H1, LDO, 5 V buck, 12 V buck (under the thermal pad), hole H2, input stage, C401, XT30 male, BUS pads, REAR, FRONT, hole H3.

### 48 V input (sheet 01, refs 4xx)
- **J401** XT30UPB-M (pad 1 = GND, 2 = BUS_48V), hand-soldered. **J402:** pads for the pass-through bus (2.5 mm of copper on both sides, about 7.5 A).
- **F401** 2 A 63 V DC fuse (1206), on the branch to the board only. **D401** TVS **SMBJ51A** (C1973217, 82.4 V clamping) after the fuse: reverse polarity blows the fuse. Supply up to 50 V.
- Soft-start: **Q401** P-MOS NCE01P18K (−100 V, TO-252; G pad 1, D tab → `+48V`, S pad 3 → fuse side), R401 100k G–S, R402 220k G–GND, **D402** BZT52C12 (Vgs ≈ −12 V), C402 470 nF G–S (τ ≈ 32 ms). It delays power-up but limits dV/dt only a little (peak of about 6 A for 1.4 ms according to the review; fuse and SOA OK).
- **C401** 47 µF 100 V aluminium electrolytic (its ESR damps hot-plugging).

### 12 V buck (sheet 02, refs 1xx)
- **U1 LM5013DDAR** (COT, non-synchronous, 3.7–5 A peak current limit, 100 V). fsw ≈ 300 kHz (R103 RON = 100k).
- FB R104 453k / R105 49.9k → 12.09 V. Type 3 ramp injection: R106 453k (SW → RAMP), C107 3.3 nF (RAMP → +12V), C108 56 pF C0G (RAMP → FB). Ripple on FB 17.8–20.3 mV (12 mV minimum).
- CBST C103 2.2 nF (range 1.5–2.5 nF). EN/UVLO R101 232k / R102 10k → on at 36.3 V, off at 33.9 V.
- **L101 47 µH FANGCHENG FCH1050-470M** (C20415550, 5.2 A saturation, 4 A rated, 105 mΩ, molded 11.5 × 10.5 × 5 mm). Footprint `led-bar-v2:L_FANGCHENG_FCH1050` drawn from the datasheet. With 33 µH the peak reached 3.55–3.67 A against a 3.7 A minimum limit; about 3.4 A with 47 µH.
- **D101 PDS5100** (Schottky 100 V 5 A, PowerDI-5, tab = cathode = SW), about 1.3 W. 9 thermal vias in the tab + island `SW_D101_bas` (22 mm²) on the bottom, under the thermal pad.
- CIN: **C109** 4.7 µF 100 V 1210 right at U1 pins 1–2, C101 4.7 µF, C102 100 nF. COUT: 3 × 22 µF 25 V 1210 + 100 nF. PGOOD not connected.
- +12 V output to the strips: zone on the top, then the `12V_tronc_bas` strip on the bottom along the edge (1.84 mm; 1.3 mm over about 8 mm), joined by 6 vias of 0.8/0.4 mm.

### 5 V buck (sheet 04, refs 3xx, B1 only)
**U3 TPS560200** (500 mA), R301 105k / R302 20k → 5.00 V, L301 10 µH SRN6045TA, CIN 10 µF + 100 nF, COUT 2 × 10 µF (C15850 = 10 µF 25 V X5R 0805). C303 (feed-forward) not populated. EN floating ("float to enable").

### ESP32 (sheet 05, refs 5xx, B1 only)
- **U501 ESP32-C3-MINI-1**, PCB antenna overhanging the board end: no copper under it, aluminium and screws at ≥ 15 mm.
- Native USB (GPIO18/19) on **J501** USB-C, CC 5.1k, ESD **U505** USBLC6-2SC6.
- 3.3 V: `+5V` and `VBUS` → B5819W diode OR (D501/D502) → **U504** AP2112K-3.3.
- EN 10k + 1 µF + RST (SW502); BOOT (SW501) on GPIO9; 10k pull-ups on GPIO2 and GPIO8.
- DATA: GPIO4 (front) and GPIO5 (rear) → **U502/U503 SN74AHCT1G125** at 5 V (C7484) → 33 Ω → pads. 10k pull-down on the input.

### Strip outputs (sheet 06, refs 6xx)
J601 (FRONT) and J602 (REAR): 1 = +12V, 2 = DATA, 3 = GND. 0.75 mm² wire.

### Rules and silkscreen
- Net classes: Alim_48V 0.5 mm, Alim_12V 0.6 mm, Alim_basse 0.3 mm, USB 0.2 mm, clearance 0.2 mm, minimum track 0.15 mm.
- `stix.kicad_dru`: 2 mm copper-free around the M2.5 holes (H1–H3), 0.25 mm to the edge for the MINI-1, internal clearance of U1, pads and vias connected solid to zones.
- Silkscreen in English: connector labels (48V, BUS +/−, REAR/FRONT, GND/DATA/12V), BOOT/RST, `stix` on the top above screw H2, and a small sheep (`light-sheep.svg`, group "mouton") near H1. On the bottom: logo `stix-logo.svg` (28 × 5.6 mm) with `github.com/rootmout/stix` below it; a second logo rotated by 90° (2.9 × 14.6 mm) against the ESP32 end, with `v0.1.0  2026-12-08` and `rootmout/stix` next to it (visible where the board sticks out of the profile); THERMAL PAD. Everything reads correctly from below (board flipped left to right). Scripts: `claude/scripts/logo_flip.py`, `silk_back_rot.py`, `silk_end.py`, `silk_r5.py`, `silk_r6.py`.
- Libraries: `led-bar-v2.pretty` / `.3dshapes` / `.kicad_sym` (internal name kept) and `libs/espressif`, all with relative paths.

## Panel and manufacturing
- **Panel** `hardware/panel/stix-panel.kicad_pcb`: 2 boards = 1 bar (B1 on top, on the rail-text side), 154.7 × 41.3 mm, V-cut, 5 mm rails with tooling holes and fiducials. MINI-1 antennas overhang on the left, no rail there. Rebuild: `hardware/panel/make_panel.sh` (KiKit 1.8.1, then zone refill with the project rules).
- **3-bar panel** `hardware/panel-3x/` (6 boards, 154.7 × 103.7 mm) and files in `hardware/fab/v0.1.0-r6-3barres-jlcpcb/`: for batches (5 panels = 15 bars). `make_panel.sh` takes `ROWS`, `TEXT`, `NAME`.
- **JLC files:** `hardware/fab/v0.1.0-r6-jlcpcb/` (ordered on 2026-12-08). `v0.1.0-jlcpcb` and `-r2` to `-r5` are obsolete: do not order them. Gerbers, BOM (37 lines / 88 parts) and placement file, generated by `hardware/fab/tools/`. **Standard** assembly, because the MINI-1 is not accepted in Economic. The XT30 is hand-soldered.
- **JLC rotations** found in the preview: SOT-23-5 +180°, SOT-23-6 and SOIC-8 −90°, USB-C at 180°. Everything else matches.
- ENIG finish recommended, 1 oz copper (2 oz would need tracks and clearances ≥ 0.2 mm).
- Ordering guide and JLC traps: [`hardware/fab/README.md`](hardware/fab/README.md).

## Electrical review (2026-12-08)
External review in `review/v0.1.0-electrique/`: no schematic or footprint errors. Fixed: L101 to 47 µH, rework of the input loop and of RON around U1, D101 thermals, +12 V vias, SMBJ51A, C15850 labels. Not fixed: the 0.2 mm neck on `Net-(D401-K)`, 0.62 mm from the D402 gate via.

## Prototype test plan
1. Current of 0.75 m of strip in white at 100 % at 12.0 V. Above about 2.9 A per board, cap the brightness in WLED.
2. Temperature of the D101 tab (thermocouple), white at 100 %, 30 min, enclosure closed.
3. Switch node at first power-up: the undershoot must not go below −3 V for more than 20 ns (LM5013 §7.1).
4. XT30 hot-plug: F401 survives; look at the inrush current.
5. WS2814 colour order in WLED (type SK6812/WS2814 RGBW).

## For V5
- A soft-start that really limits dV/dt; widen the neck on `Net-(D401-K)`.
- Bus ground return separate from the strips' ground.
- Remove the V3.2 project instances left in sheets 04 and 05 (Konnect refuses to modify them).
- Rename the `led-bar-v2` libraries to `stix`.

## Mechanics (`mechanical/`)
- Profile JC-2518-2 (sketch `mechanical/profile-JC-2518-2-croquis.pdf`): domed diffuser at the front, aluminium wall, rear channel **18.28 mm** wide (manufacturer dimension), 2 mm slot under the wall. The bottom hooks are removed along the board length.
- Tall parts (C401 10.2 mm, XT30) sit in the printed end cap, which sticks out at the rear. USB-C: notch of about 11 mm in the aluminium leg.
- Mounting: threaded inserts in the end caps (eye-bolt suspension, alignment tabs, foot). Inserts and metal screws ≥ 15 mm from the antenna.
- Scripts: `mechanical/plans/fiche_technique.py`, `carte_unique_1to1.py`, `mechanical/3d/fusion_rebuild.py` (Fusion model of the profile, length still at 1500 mm).
