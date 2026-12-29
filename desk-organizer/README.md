# Desk Organizer — Unterbau für zwei Monitore

<img src="desk-organizer/desk_organizer.png" alt="desk organizer" width="600"/>

3D-gedruckter Organizer (Build123d, Builder-Mode) als Unterbau auf einer
Schreibtischplatte **1800 × 900 × 25 mm** mit drei Löchern ⌀90 mm
(X = 450 / 900 / 1350 mm, Y = 20 mm ab der Rückseite).

## Layout

- **Organizer gesamt:** 1800 × 600 × **120 mm** (Screen-Unterkante 12 cm über Platte)
- **Links:** 4 stapelbare DIN-A4-Papierfächer (à 2 druckbare Hälften)
- **Mitte:** 38" Curved Dell U3818DW — Arm durch das mittlere Plattenloch
  (Durchlass ⌀96 mm bei X=900, Y=20); seitliche Löcher = Kabeldurchlass ⌀40 mm
- **27" Fujitsu P27-9TQ:** Fuß ⌀275 mm steht im Nest (X=560, Y=120)
- **Rechts:** 14" Laptop im vertikalen Ständer (X≈1560)
- **Darunter:** eine Reihe Schubladen (24 Zellen) mit grid-finity-Inlay

## Integrierte Ablagen (Deckplatte Rückreihe)

| Teil | Position | Maß |
|---|---|---|
| Monitorarm-Durchlass | X=900, Y=20 | ⌀96 mm durch 120 mm |
| Kabeldurchlässe | X=450 / 1350, Y=20 | ⌀40 mm |
| Schreibtischlampe | X=720, Y=60 | ⌀70 mm, 10 mm tief |
| Anker PowerConf S330 | X=1140, Y=60 | 100×100 mm (r12), 8 mm tief + USB-C ⌀8 hinten |
| ThinkPad USB-C Dock Gen 2 | X=1500, Y=60 | 160×96 mm, 10 mm tief + Kabelschlitz |
| 27"-Monitorfuß-Nest | X=560, Y=120 | ⌀285 mm, 5 mm tief |

## Druckteile (max. 238 × 256 mm je Element)

Zellenraster 8 × 3 à **225 × 200 × 120 mm** mit ⌀6-mm-Steckverbindern;
dazu Schublade + Inlay, 2×4 Papierfach-Hälften (224 × 155 mm), Laptop-Ständer.

## Dateien

- `desk_organizer.py` — self-contained Build123d-Skript; `to_export` = Gesamt-Ansicht
  (wird von der F3D-Workflow automatisch gerendert)
- lokal `python3 desk_organizer.py` → exportiert alle STL-Einzelteile + `assembly.step` nach `stl/`
