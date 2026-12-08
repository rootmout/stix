<p align="center">
  <img src="stix-logo.svg" alt="stix" width="360">
</p>

<p align="center">
  <b>A 1.5 m Wi-Fi RGBW LED bar, powered by a daisy-chained 48 V bus.</b><br>
  ESP32-C3 · WLED / Art-Net · WS2814 12 V RGBW · KiCad 10
</p>

<p align="center">
  <img src="docs/images/board-3d.png" alt="stix board, 3D render" width="760">
</p>

---

## What it is

**stix** is a long LED bar: an aluminium profile (20 × 19 mm) that holds two RGBW LED strips, one shining forward through a diffuser and one on the back. It is controlled over Wi-Fi by [WLED](https://kno.wled.ge/) (Art-Net, sACN, the WLED app…).

Bars are powered by a **48 V bus** that runs through each bar and is chained from one bar to the next with XT30 connectors. About 5 bars can share one supply. Each bar converts 48 V down to 12 V locally, so the high LED current never travels far.

Each bar has **two identical stix boards**, one at each end. Each board powers half of each strip:

| | Full board (B1) | Power-only board (B2) |
|---|---|---|
| 48 V input, soft-start, fuse, TVS | ✓ | ✓ |
| 48 V → 12 V buck (LM5013, ~3.4 A) | ✓ | ✓ |
| ESP32-C3-MINI-1, USB-C, 5 V buck, 3.3 V LDO, 5 V level shifters | ✓ | — |

It is the same PCB. On B2, the ESP32 and 5 V sections are simply not populated, and the LED data comes through the strip itself.

## The board

<p align="center">
  <img src="docs/images/board-top.png" alt="stix board, top" width="100%"><br>
  <img src="docs/images/board-bottom.png" alt="stix board, bottom" width="100%">
</p>

- **154.6 × 15.6 mm**, 2 layers, 1.6 mm, 1 oz copper. Components on one side only.
- The bottom side lies flat against the aluminium wall, with an insulating thermal pad under the 12 V buck.
- **48 V input:** XT30 connector plus pass-through bus pads (~7.5 A), a 2 A fuse, an SMBJ51A TVS, and a P-MOSFET soft-start. Accepts up to 50 V.
- **12 V output:** LM5013 COT buck (100 V), 47 µH, PDS5100 Schottky, ~2.9 A per board for two half-strips.
- **Controller (B1):** ESP32-C3-MINI-1 with its PCB antenna sticking out of the board end, native USB on USB-C, BOOT/RESET buttons, two data outputs (front / rear) through SN74AHCT1G125 5 V buffers.
- Assembled by JLCPCB, except the XT30, which is hand-soldered.

Full design notes, calculations and the list of prototype tests: **[DESIGN.md](DESIGN.md)**.

## Status

**v0.1.0**: first prototype batch, ordered on 2026-12-08. Nothing has been tested on real hardware yet; see the test plan in [DESIGN.md](DESIGN.md#prototype-test-plan).

## Manufacturing

Boards are ordered as a panel of 2 (one full board + one power-only board = one bar), with V-cuts and 5 mm rails:

<p align="center">
  <img src="docs/images/panel.png" alt="stix production panel" width="760">
</p>

A 6-board panel (3 bars) is also available for larger batches. Gerbers, BOM and pick-and-place files, plus the exact JLCPCB options to select (and the traps to avoid), are described in **[hardware/fab/README.md](hardware/fab/README.md)**.

## Repository layout

| Path | Contents |
|---|---|
| `hardware/stix/` | KiCad 10 project of the board (`stix.kicad_pro`) |
| `hardware/panel/` | Production panel (2 boards) and the KiKit script that builds it |
| `hardware/panel-3x/` | 6-board panel (3 bars) |
| `hardware/fab/` | JLCPCB files per revision, BOM / CPL generators, [ordering guide](hardware/fab/README.md) |
| `review/` | Electrical design review of v0.1.0 (in French) |
| `mechanical/` | Profile drawing, plans, 3D models |
| `datasheets/` | Datasheets of the main components |
| `led-bar-v2.*`, `libs/` | Project KiCad libraries (symbols, footprints, 3D models) |
| `claude/` | Notes and scripts used by Claude Code sessions (in French) |
