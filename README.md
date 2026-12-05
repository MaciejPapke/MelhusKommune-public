# MelhusKommune — GIS & Cartography Automation

Code-only extract of automation work done at **Melhus kommune** (Norway) —
Python, QGIS, and Blender scripting for municipal cartography, 3D modelling,
and a public-facing historical photo archive.

> This is a sanitised, code-only copy. Data files, images, credentials, and
> internal network paths have been removed or redacted. The code is shared here
> as a portfolio piece.

**Read it as source, not as a runnable app.** The data every script operates on - shapefiles,
SOSI exports, drone photos, BIM models - is municipal and stays out of the repo, so nothing
here runs end to end. What survives is the approach: how each task was framed, which library
was chosen, and where the sharp edges were.

Worth reading first, if you have five minutes:

| Start here | Why |
|---|---|
| `Viltkartlegging/skape_produktark.py` | The biggest one: turns SOSI/shapefile data into per-property product sheets (PIL + Word), with map frames, legends and a fixed layout. |
| `BlenderPython/` | Mesh cleanup for terrain/BIM: separation by meaning, decimation, texture selection - no ML, just rules. |
| `ModelReader/` | A three.js viewer scaffold (loads `models/eye/eye.gltf`, not included) with the state handling around it. |
| `CRS-sosi-shape/` | Norwegian SOSI &#8596; Shapefile, the format most of this work starts from. |


## What's in here

| Folder | What it does |
|--------|--------------|
| `BlenderPython/` | Scripts for processing BIM/3D meshes in Blender — terrain walls, decimation, mesh separation, texture selection. |
| `CRS-sosi-shape/` | Convert between Norwegian SOSI and Shapefile formats. |
| `DroneTeknologi/` | Read EXIF metadata from drone photos. |
| `Grunneier_BiologiskMangfold/` | Combine landowner property shapefiles with Excel data (geopandas). |
| `ModelReader/` | Web viewer for 3D models (HTML/CSS/JS). |
| `NyeEiendomer/` | Convert CSV of new property areas to shapefile. |
| `QGIS_python/` | Shortest-path analysis, point-to-line in QGIS. |
| `Seminar_QGIS_LineCombiner/` | 3D line combining and polygon building. |
| `Viltkartlegging/` | Generate wildlife-mapping product sheets (PIL + Word) from SOSI/shapefile data. |
| `WideroeArkivet_Mockup/` | Public historical photo archive — JS data files, a Google Photos API integration for uploading drone/Archive photos, and shapefile export tools. |

## Tech

- **Python**: geopandas, PIL/Pillow, python-docx, dbfread, QGIS/PyQGIS, Google Photos API
- **GIS**: QGIS, shapefile/SOSI, GeoJSON
- **3D**: Blender (bpy), Three.js (ModelReader viewer)

## Notes

- Paths like `<WORKDIR>` and `<NETWORK_DRIVE>` are placeholders for the
  original local/kommune working directories.
- `client_secret.json` and `token_*.json` are intentionally absent — they hold
  Google OAuth credentials and are gitignored.
