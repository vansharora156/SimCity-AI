# “Open GPD path” — two compatible interpretations

You requested an **Open GPD path**. The phrase can refer to more than one tool or notation.

## A. Get Physics Done (GPD): document-and-phase workflow
The public open-source *Get Physics Done* workflow is for **physics research**. Its documentation describes `GPD/PROJECT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, `STATE.md` and iterative plan/execute/verify phases. We use this as a **planning convention only** for software development. This archive does not install GPD, and no compatibility with GPD execution commands is guaranteed.

Illustrative **human workflow** for this project:

```text
Review PROJECT + REQUIREMENTS
→ choose Phase 01 from ROADMAP
→ work through phase PLAN checklist
→ write verification evidence
→ update STATE
→ repeat for next Phase
```

If you specifically want to use the actual GPD runtime for physics-related model validation, consult its own installation and runtime documentation first and understand its physics focus. We do not claim this software project can automatically execute through it.

## B. GeoPandas `gpd`: open spatial data path

```python
from pathlib import Path
import geopandas as gpd

source = Path("data/processed/zones.geojson")
zones = gpd.read_file(source)
assert zones.crs is not None
zones = zones.to_crs(zones.estimate_utm_crs())
zones["area_m2"] = zones.geometry.area
zones.to_crs("EPSG:4326").to_file("data/processed/zones_api.geojson", driver="GeoJSON")
```

`gpd` is the conventional Python import alias for the **GeoPandas** library. This code illustrates how the *eventual* data-processing implementation should work; the paths do not exist yet in this documentation-only pack.

## Default path chosen
Use **GPD-style planning + GeoPandas open-data engineering** with MapLibre/Terra Draw as a vendor-independent mapping UI. It covers both meanings without overstating compatibility.

## Sources
- Get Physics Done: https://github.com/psi-oss/get-physics-done
- GeoPandas: https://geopandas.org/en/stable/
- MapLibre: https://maplibre.org/maplibre-gl-js/docs/
