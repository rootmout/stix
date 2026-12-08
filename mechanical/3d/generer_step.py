"""Génère les STEP des deux cartes pour la CAO mécanique.

Carte puissance : export KiCad direct (vrais modèles 3D, dont XT30/L101 issus de
LCSC/EasyEDA dans ../../led-bar-v2.3dshapes).
Carte contrôle : export KiCad (ESP32, USB-C) + barrettes femelles HAUTES modélisées
ici (le modèle KiCad PinSocket ne fait que 8,5 mm).

Usage : ~/.venvs/cad/bin/python -I generer_step.py
"""
import subprocess, pathlib
from build123d import *

HERE = pathlib.Path(__file__).resolve().parent
V2 = HERE.parent
KC = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
T = 1.6          # épaisseur PCB
H_SOCK = 11.0    # hauteur des barrettes femelles hautes (à confirmer)

def kicad_step(board, comps, out):
    subprocess.run([KC, "pcb", "export", "step", "-f", "--user-origin", "100x100mm",
                    "--include-pads", "--component-filter", comps, "-o", str(out), str(board)],
                   check=True, capture_output=True)

def k2s(x, y):
    return x - 100.0, -(y - 100.0)

def box(x0, x1, y0, y1, z0, z1, label):
    sx0, sy0 = k2s(x0, y0); sx1, sy1 = k2s(x1, y1)
    b = Box(abs(sx1 - sx0), abs(sy1 - sy0), z1 - z0).moved(
        Location(((sx0 + sx1) / 2, (sy0 + sy1) / 2, (z0 + z1) / 2)))
    b.label = label
    return b

def sqpin(x, y, s, z0, z1, label):
    sx, sy = k2s(x, y)
    b = Box(s, s, z1 - z0).moved(Location((sx, sy, (z0 + z1) / 2)))
    b.label = label
    return b

# Carte puissance : tout vient de KiCad
kicad_step(V2 / "puissance/led-bar-puissance.kicad_pcb", "J401,J701,J702,C401,L101",
           HERE / "carte-puissance.step")

# Carte contrôle : KiCad + barrettes femelles hautes
tmp = HERE / "_kicad-controle.step"
kicad_step(V2 / "controle/led-bar-controle.kicad_pcb", "U501,J501", tmp)
base = import_step(tmp)
parts = [
    box(176.83, 179.37, 107.23, 114.85, T, T + H_SOCK, "J701_femelle_haute"),
    box(120.73, 128.35, 106.78, 109.32, T, T + H_SOCK, "J702_femelle_haute"),
]
for i, y in enumerate((108.5, 111.04, 113.58)):
    parts.append(sqpin(178.1, y, 0.64, -3.0, T, f"J701_broche{i+1}"))
for i, x in enumerate((122.0, 124.54, 127.08)):
    parts.append(sqpin(x, 108.05, 0.64, -3.0, T, f"J702_broche{i+1}"))
export_step(Compound(label="carte-controle", children=[base] + parts), HERE / "carte-controle.step")
tmp.unlink()
print("OK")
