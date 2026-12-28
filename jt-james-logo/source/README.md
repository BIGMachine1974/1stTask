# JT James logo source
- `logo.py`: the logo geometry (all shapes). `flat.py`: writes the SVG, PDF and flat PNG files.
- `views.json`: camera, lights and metal for each 3D view. `prev.py <scale> [view]` renders with `render.py` (Blender via `pip install bpy`). `comp.py` adds backgrounds.
- `bcam.json`: camera recovered from the original orange artwork, used for the original-angle views.
- The scripts use a scratch folder path (`/tmp/claude-0/...`) and a virtualenv `v/`; change these before running elsewhere.
