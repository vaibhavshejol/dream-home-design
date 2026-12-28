# dream-home-design

Concept design for a G+3 mixed-use building on a 25 ft x 40 ft plot in Wagholi, Pune, Maharashtra. It includes dimensioned drawings, an interactive 3D model and a design report, all generated from one dimension file.

> **Concept only - not for construction.** The 1 ft open spaces in this design do not meet the UDCPR setback rules, so it is unlikely to be sanctioned as drawn. See [Limits](#limits) before using it.

## The building

| Floor | Contents |
|---|---|
| Ground | Grocery shop with store, 1 car, 6 two-wheelers, separate stair entry, underground water tank, pump and meter space |
| First | One 2BHK (564 sq ft carpet) with a common toilet and a separate common bathroom |
| Second and third | One 1BHK (312 sq ft) and one 1RK (255 sq ft) on each floor, each with attached toilet and bath |
| Terrace | Two 1,500 L water tanks, 500 L per day solar water heater, 2.9 kWp solar PV |

- **Footprint:** 23 ft x 38 ft = 874 sq ft
- **Height to terrace:** 39'-4"
- **Assumed, not confirmed:** road on the east side, 9 m wide

## What is in each folder

| Path | Contents |
|---|---|
| [`drawings/`](drawings/) | 7 sheets, each as SVG, PDF and DXF. [`00-all-sheets.pdf`](drawings/00-all-sheets.pdf) has them all in one file |
| [`3d/building-3d.html`](3d/building-3d.html) | Interactive 3D model |
| [`3d/views/`](3d/views/) | PNG images: four sides, corner view, and each floor |
| [`report/design-report.pdf`](report/design-report.pdf) | Areas, water and solar calculations, UDCPR check, compliant options, Vastu |
| `report/checks-*.txt` | Results of the layout, car-entry and shading checks |
| [`source/`](source/) | The dimension file and the scripts that generate everything |

## How to view it

You do not need to install anything to view the files.

- **Drawings:** open the PDF. It prints to scale on A3 at "Actual size" (1:50; the car-entry sheet is 1:100).
- **CAD:** open the DXF files in AutoCAD or another CAD program. Units are inches at full size.
- **3D model:** download `3d/building-3d.html` and open it in Chrome or Edge. It works offline.

### Using the 3D model

| To do this | Use |
|---|---|
| Turn, zoom, move | Drag, scroll, right-drag |
| Look inside a floor | The **Floor** buttons. Floors above are hidden |
| Hide the floors below as well | **Only this floor** |
| Show or hide labels and furniture | **Room names**, **Furniture and vehicles** |
| Jump to a side | The **View** buttons |

## How to change the design

All dimensions are in [`source/building.json`](source/building.json), in feet. Do not edit the files in `drawings/`, `3d/` or `report/` by hand, because a rebuild overwrites them.

**You need:** Windows, Python 3 and Google Chrome in its default location. The scripts use the Windows Arial font, and Chrome creates the PNG views.

1. Install the Python packages (first time only):

   ```
   pip install ezdxf reportlab matplotlib
   ```

2. Edit `source/building.json`.

   - `x` runs left to right as seen from the road.
   - `y` runs from the front of the building to the rear.
   - A rectangle is written `[x1, y1, x2, y2]`.

3. Rebuild everything from the project folder:

   ```
   python source/build_all.py
   ```

4. Look for `ALL OK` at the end. If a line starts with `FAIL`, fix that point in `building.json` and rebuild.

### Things to know when editing

- **Rooms do not resize themselves.** If you change the plot or building size, also update the walls, rooms, openings and columns.
- **Moving a wall** means updating the rooms and doors beside it. The checks report overlaps and gaps.
- **Changing `road_side`** updates the north arrow and direction labels only. The solar panels must be moved to face south, and the Vastu table in `source/report.py` must be revised.
- **Changing `road_width_m`** updates the car-entry check. Read the FSI and setback rules in the report again for the new width.
- **Some report text is fixed**, including most of the UDCPR table. Review it after any change to the design.

## Limits

- **UDCPR:** the front, side and rear margins, balconies, light to the rear rooms and the two-wheeler drive width do not comply. FSI depends on the road width. The report lists each point with a way to comply.
- **Rule version:** the check used the UDCPR text updated to 30 January 2023. Confirm against the current official text.
- **Not included:** structural design, soil report, drainage, electrical design, fire review and cost. Column sizes are placeholders.
- **Before going further:** confirm the road side and width, ask PMC about building permission in Wagholi, and appoint a licensed architect and a structural engineer.

## Credits

The 3D model uses [three.js](https://threejs.org/), included in `source/vendor/` under its MIT [license](source/vendor/LICENSE).
