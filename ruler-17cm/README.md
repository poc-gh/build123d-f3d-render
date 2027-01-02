# 17-cm-Lineal

![17-cm-Lineal mit Millimeterskala und durchgeschnittenem Namen](ruler.png)

Parametrisches build123d-Modell mit einer tatsächlich 170 mm langen Skala. Alle Maße sind in Millimetern angegeben.

## Geometrie

- Außenmaße: 170 × 30 × 4 mm
- Skala: 0 bis 170 mm im 1-mm-Raster
- Strichlängen: 3 mm, an halben Zentimetern 5 mm, an ganzen Zentimetern 8 mm
- Beschriftung: 0 bis 17 in ganzen Zentimeterschritten
- Gravurtiefe der Striche und Zahlen: 2 mm
- Name: standardmäßig `Name`, vollständig durch die 4-mm-Platte geschnitten
- Stencil-Stege: 0,8 mm breit; sie halten Innenflächen beispielsweise von `a` und `e` mit dem Grundkörper verbunden

Die Skala liegt an der unteren langen Kante der Oberseite. Der Name steht darüber auf der großen Fläche. Die Endbeschriftungen `0` und `17` werden nach innen verschoben, damit sie nicht über den Rohling hinausragen; ihre zugehörigen Striche bleiben exakt an den Enden.

## Name ändern

Die letzte Zuweisung in `ruler.py` anpassen:

```python
to_export = build_ruler(RulerConfig(name_text="Max Mustermann"))
```

Weitere Parameter wie Materialdicke, Gravurtiefe, Strichbreiten und Schriftgröße stehen in `RulerConfig`. Die Standardschrift ist DejaVu Sans unter `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`; der Pfad kann über `RulerConfig(font_path=...)` geändert werden.

## Rendering und Exporte

Der GitHub-Workflow führt `ruler.py` aus, exportiert `to_export` vorübergehend als STEP und erzeugt automatisch `ruler.png`.

Für lokale STEP- und STL-Dateien im selben Ordner:

```bash
python ruler.py
```
