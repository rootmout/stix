# stix: design notes

A 1.5 m LED bar (aluminium profile 20 × 19.02 mm), lit on both sides, controlled over Wi-Fi (WLED / Art-Net), powered by a 48 V bus chained from bar to bar.

Current version: **v0.2.0** (2026-12-17, not ordered yet). v0.1.0 was the first JLCPCB order (2026-12-08); its last revision, v0.1.7, was cancelled before production. The full history of earlier versions (V1, V2, and the two-board V3.2, plus the options that were dropped) is in git: commit "Nettoyage du dépôt et passage au projet stix", file `DESIGN.md`.

## System
- **Strips:** BTF-Lighting **WS2814 12 V RGBW**, 84 LED/m (28 px/m, 8 bits per channel, cold white ~6300 K, CRI 93). About 21–22 W/m with all channels on (vendor figure, probably for 1 m). One front strip and one rear strip.
- **48 V bus:** XT30 + a pair of 1 mm² wires running through the bar. About 5 bars per chain at most (about 7.5 A).
- **Two identical boards per bar**, one at each end. Each one powers half of each strip: the strips' +12 V is cut in the middle, GND and DATA are continuous.
  - **B1, full board:** ESP32-C3-MINI-1, USB-C, 5 V buck, LDO, level shifters.
  - **B2, power only:** same PCB, blocks 3xx and 5xx not populated. DATA comes through the strip: do not solder the DATA wire.
- Load per board: about 2.9 A at 12 V (two half-strips) + < 0.2 A on the 5 V side → about 0.8 A at 48 V.
- **Lengths** (to be confirmed by measuring a cut strip): the strip is cut every 35.714 mm. Aluminium = n × 35.714 − 34.8 mm. Chosen: 41 segments at the front (aluminium ≈ 1429.5 mm, bar ≈ 1469.5 mm, diffuser ≈ 1466.3 mm); 34 segments at the rear. +12 V cut: front 20 | 21, rear 17 | 17.

## stix board (`hardware/stix/`)
KiCad 10, 2 layers, 157.6 × 15.6 mm, 1.6 mm, 1 oz copper. Components on one side only (top). The bottom side lies against the aluminium wall, with an **insulating thermal pad** under the 12 V buck area and **insulation along the whole length**: the through-hole pins of the XT30 and the pads are on `BUS_48V`, before the fuse. Corners on the XT30 end are chamfered to 1 mm.

Order along the board (bar end → inside of the bar): MINI-1 (PCB antenna overhanging), DATA FRONT pad (bottom), USB-C, BOOT/RST, level shifters and DATA REAR pad, notch (bottom, x 129.8), LDO, 5 V buck, notch (top, x 161.5), 12 V buck (under the thermal pad), notch (bottom, x 199.6), input stage, C401, XT30 male, notch (top, x 239.5), BUS pads, then +12 V / GND pads for REAR, COVER and FRONT.

**Mounting (v0.2.0):** 4 staggered U notches for M2 standoffs instead of the M2.5 holes H1–H3. 4.0 mm wide (2 mm radius), 3.3 mm deep, axis 1.3 mm from the edge (the 3 mm flat of the standoff bears on the aluminium leg, so it cannot turn), 0.5 mm chamfer at the mouth, no copper within 0.5 mm. Gaps 31.7 / 38.1 / 39.9 mm: equal spacing is impossible because the 12 V buck and C401/XT30 take both edges. No notch at the board end (too fragile). The aluminium drilling jig is mirrored at both ends of the bar.

### 48 V input (sheet 01, refs 4xx)
- **J401** XT30UPB-M (pad 1 = GND, 2 = BUS_48V), hand-soldered. **J402:** pads for the pass-through bus (2.5 mm of copper on both sides, about 7.5 A).
- **F401** 2 A 63 V DC fuse (1206), on the branch to the board only. **D401** TVS **SMBJ54A** (Littelfuse C151266: 54 V stand-off, ~60 V breakdown, 87.1 V clamping) after the fuse: reverse polarity blows the fuse. Supply up to 50 V.
- Soft-start: **Q401** P-MOS NCE01P18K (−100 V, TO-252; G pad 1, D tab → `+48V`, S pad 3 → fuse side), R401 100k G–S, R402 220k G–GND, **D402** BZT52C12 (Vgs ≈ −12 V), C402 470 nF G–S (τ ≈ 32 ms). **v0.2.0: C403 22 nF 100 V (C313105) gate–drain with R403 1k in series**: the output ramps at about 9 V/ms (48 V in ~5 ms), inrush about 0.5 A instead of the ~6 A peak of v0.1. The `Net-(D401-K)` neck is widened to 0.6 mm.
- **C401** 47 µF 100 V aluminium electrolytic (its ESR damps hot-plugging).

### 12 V buck (sheet 02, refs 1xx)
- **U1 LM5013DDAR** (COT, non-synchronous, 3.7–5 A peak current limit, 100 V). fsw ≈ 300 kHz (R103 RON = 100k).
- FB R104 453k / R105 49.9k → 12.09 V. Type 3 ramp injection: R106 453k (SW → RAMP), C107 3.3 nF (RAMP → +12V), C108 56 pF C0G (RAMP → FB). Ripple on FB 17.8–20.3 mV (12 mV minimum).
- CBST C103 2.2 nF (range 1.5–2.5 nF). EN/UVLO R101 232k / R102 10k → on at 36.3 V, off at 33.9 V.
- **L101 47 µH FANGCHENG FCH1050-470M** (C20415550, 5.2 A saturation, 4 A rated, 105 mΩ, molded 11.5 × 10.5 × 5 mm). Footprint `led-bar-v2:L_FANGCHENG_FCH1050`: 3.0 × 3.6 mm pads, 12.3 mm outer extent (r7). The datasheet's recommended land pattern (9.5 mm outer) only covers about 1.3 mm of the 2.3 mm electrodes, which sit at the body edge. With 33 µH the peak reached 3.55–3.67 A against a 3.7 A minimum limit; about 3.4 A with 47 µH.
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
- DATA: GPIO5 (rear) → **U502** → R501 33 Ω → **J604** (2 × 2 mm pad on the top, x 140); GPIO4 (front) → **U503** → R502 33 Ω → **J605** (pad on the bottom against the edge, at 106.3, 101.6, so a strip can be glued on the middle of the board). U502/U503 are SN74AHCT1G125 at 5 V (C7484), 10k pull-down on the input. In v0.2.0 the two buffers swapped channels so that the 3V3 lines do not cross next to the module; GPIO4 = front and GPIO5 = rear did not change. Both pads sit in the part of the board that sticks out of the aluminium.
- **NTC TH501** (TDK NTCG163JF103FT1S, 10 kΩ B3380, C406719) next to D101/L101, R510 10k to 3.3 V, C508 100 nF, read on **GPIO1** (ADC1_CH1). The divider gives about 1.65 V at 25 °C, and the voltage falls as the board heats up.

### Strip outputs (sheet 06, refs 6xx)
Power only at the XT30 end (v0.2.0): J602 (x 247.9), J603 (251.7), J601 (255.5), pad 1 = +12V (top row, square pad), pad 2 = GND (bottom row); the strip order does not matter. **Same polarity everywhere at this end: + on top, ground below, square pad = +** (XT30, bus pads J402, strip pads). This matters because the strips' GND is continuous between the two boards: a reversed pair shorts one board's +12V (or, for the bus, +48V with no fuse) to the other board's ground through the strip copper. The +12V reaches the top row through the `12V_tronc_bas` zone on the bottom, extended up between the GND pads; the GND pads connect through the top ground plane. Silkscreen: `BUS` over the bus pads J402 and `LEDs` over the three pairs, each with a bracket; vertical row labels `+48V` / `GND` (bus) and `+12V` / `GND` (LEDs). 0.75 mm² wire. DATA leaves from J604/J605 next to the ESP32; DATA from the cover strip to the rear strip is a direct wire between strips. WLED: output 1 = front (41 px), output 2 = cover A + aluminium + cover B (~39 px).

### Rules and silkscreen
- Net classes: Alim_48V 0.5 mm, Alim_12V 0.6 mm, Alim_basse 0.3 mm, USB 0.2 mm, clearance 0.2 mm, minimum track 0.15 mm.
- `stix.kicad_dru`: 0.25 mm to the edge for the MINI-1, internal clearance of U1, pads and vias connected solid to zones.
- Silkscreen in English: connector labels (48V, BUS +48V/GND, LEDs +12V/GND, DATA REAR on the top, DATA FRONT on the bottom), BOOT/RST, on the top the `stix-logo.svg` logo (13.4 × 2.7 mm) under the power pads and `v0.2.0` vertical between the XT30 and the BUS pads, and a small sheep (`light-sheep.svg`, group "mouton"). On the bottom: logo `stix-logo.svg` (28 × 5.6 mm) with `github.com/rootmout/stix` below it; a second logo rotated by 90° (2.9 × 14.6 mm) against the ESP32 end, with `v0.2.0  2026-12-17` next to it (v0.2.0: `rootmout/stix` removed to make room for J605) (visible where the board sticks out of the profile); THERMAL PAD frame (follows the notch at x 161.5). Everything reads correctly from below (board flipped left to right). Scripts: `claude/scripts/logo_flip.py`, `silk_back_rot.py`, `silk_end.py`, `silk_r5.py`, `silk_r6.py`.
- Libraries: `led-bar-v2.pretty` / `.3dshapes` / `.kicad_sym` (internal name kept) and `libs/espressif`, all with relative paths.

## Panel and manufacturing
- **Panel** `hardware/panel/stix-panel.kicad_pcb`: 2 boards = 1 bar (B1 on top, on the rail-text side), 157.7 × 41.3 mm, V-cut, 5 mm rails with tooling holes and fiducials. MINI-1 antennas overhang on the left, no rail there. Rebuild: `hardware/panel/make_panel.sh` (KiKit 1.8.1, then zone refill with the project rules). KiKit's `full` tabs fill the edge notches; the script cuts them again as closed outlines that end on the V-cut lines.
- **3-bar panel** `hardware/panel-3x/` (6 boards) and files in `hardware/fab/v0.1.0-r6-3barres-jlcpcb/`: for batches (5 panels = 15 bars). Still v0.1.6: regenerate with ROWS=6 before ordering. `make_panel.sh` takes `ROWS`, `TEXT`, `NAME`.
- **JLC files:** `hardware/fab/v0.2.0-jlcpcb/` (2026-12-17). `v0.1.7-jlcpcb` (cancelled order), `v0.1.0-jlcpcb` and `-r2` to `-r6` are obsolete: do not order them. Gerbers, BOM (40 lines / 95 parts) and placement file, generated by `hardware/fab/tools/`. **Standard** assembly, because the MINI-1 is not accepted in Economic. The XT30 is hand-soldered.
- **JLC rotations** found in the preview: SOT-23-5 +180°, SOT-23-6 and SOIC-8 −90°, USB-C at 180°. Everything else matches.
- ENIG finish recommended, 1 oz copper (2 oz would need tracks and clearances ≥ 0.2 mm).
- Ordering guide and JLC traps: [`hardware/fab/README.md`](hardware/fab/README.md).

## Electrical review (2026-12-08)
External review in `review/v0.1.0-electrique/`: no schematic or footprint errors. Fixed: L101 to 47 µH, rework of the input loop and of RON around U1, D101 thermals, +12 V vias, SMBJ51A, C15850 labels. Not fixed in v0.1: the 0.2 mm neck on `Net-(D401-K)` (widened to 0.6 mm in v0.2.0).

## Prototype test plan
1. Current of 0.75 m of strip in white at 100 % at 12.0 V. Above about 2.9 A per board, cap the brightness in WLED.
2. Temperature of the D101 tab (thermocouple), white at 100 %, 30 min, enclosure closed.
3. Switch node at first power-up: the undershoot must not go below −3 V for more than 20 ns (LM5013 §7.1).
4. XT30 hot-plug: F401 survives; inrush current with the C403/R403 soft-start (expected about 0.5 A, 48 V ramp of about 5 ms).
5. WS2814 colour order in WLED (type SK6812/WS2814 RGBW).
6. NTC: compare the GPIO1 reading with a thermocouple on D101 and set a brightness derating in the firmware.

## For V5
- Bus ground return separate from the strips' ground.
- Remove the V3.2 project instances left in sheets 04 and 05 (Konnect refuses to modify them).
- Rename the `led-bar-v2` libraries to `stix`.

## Mechanics (`mechanical/`)
- Profile JC-2518-2 (sketch `mechanical/profile-JC-2518-2-croquis.pdf`): domed diffuser at the front, aluminium wall, rear channel **18.28 mm** wide (manufacturer dimension), 2 mm slot under the wall. The bottom hooks are removed along the board length.
- Tall parts (C401 10.2 mm, XT30) sit in the printed end cap, which sticks out at the rear. USB-C: notch of about 11 mm in the aluminium leg.
- Mounting: threaded inserts in the end caps (eye-bolt suspension, alignment tabs, foot). Inserts and metal screws ≥ 15 mm from the antenna.
- Scripts: `mechanical/plans/fiche_technique.py`, `carte_unique_1to1.py`, `mechanical/3d/fusion_rebuild.py` (Fusion model of the profile, length still at 1500 mm).
