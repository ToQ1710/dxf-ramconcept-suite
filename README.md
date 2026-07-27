# DXF → RAM Concept Suite

A single Windows application that bundles **three tools** for moving structural
data from DXF drawings into **RAM Concept 2023**.

| Tool | Purpose |
|------|---------|
| **Mesh Model Builder** | Read a DXF plan, map layers to structural elements (slab / column / wall / opening), auto-detect **thickness + TOC + drop panels**, and generate a meshed RAM Concept model (`.cpt`). |
| **Area Load Importer** | Read a DXF load plan (hatched regions), snap it onto an existing RAM Concept slab, assign **SDL** and **LL** loads and import them. |
| **Point / Line Load Importer** | Read **point loads**, **line loads** and **transfer loads** straight from DXF annotations and import them. |

Opening the app shows a **launcher** — click a card to start a tool. Each tool
runs in its own process, so several can be open at once.

---

## 1. Requirements

- **Windows 10/11 (64-bit).**
- **RAM Concept 2023** installed at the default location
  `C:\Program Files\Bentley\Engineering\RAM Concept\RAM Concept 2023\python`.
  The app talks to RAM Concept through its Python API — this is required to
  actually create or import into a model.
- No Python installation needed — `ezdxf` and `shapely` are bundled in the `.exe`.

> Without RAM Concept you can still open DXF files and lay out the work, but the
> final Run / Import step that writes the `.cpt` will fail.

---

## 2. Getting started

1. Double-click **`DXF_RAMConcept_Suite.exe`**.
2. On the launcher, choose one of the three tools.

### Shared file paths

The **DXF file** and **output CPT file** picked in one tool are remembered and
pre-filled in the others (stored in
`%LOCALAPPDATA%\PTX_DXF_RAMConcept\shared_paths.json`). The DXF→model transform
(scale + offset) is shared the same way. A typical workflow:

1. Build the mesh model first — this defines the DXF and the `.cpt`.
2. Open the load tools — the same paths are already filled in.

---

## 3. Mesh Model Builder

1. **DXF Drawing File** — browse to your plan `.dxf`.
2. **RAM Template (.cpt)** *(optional)* — start from an existing template; leave
   empty to create a brand-new model.
3. **Output File (.cpt)** — where the generated model is saved.
4. Click **Open DXF Layer List…** and assign each DXF layer to an element type:
   - 🟩 Slab · 🟨 Column · 🟦 Wall · 🟥 Opening
   - For slabs you can also set thickness, TOC and priority.
5. Click **Confirm Layer Assignment**.
6. Press **▶ Run Conversion**. The **Processing Log** shows each step
   (read DXF → connect API → create elements → mesh → save).
7. On **✓ Done!** the `.cpt` is written to the output path.

### Auto-detect slab depth / TOC / drop panels

Enable **Auto-detect slab depth & TOC** to subdivide the slab into regions from
the drawing annotations (PTX annotation convention):

- **Thickness** — callouts on the **`SLAB_DEPTH`** layer. The leader target (a
  circle) is preferred when present, because the hexagon holding the value may
  sit elsewhere while its leader points at the real region.
- **TOC elevation** — if absolute **S.F.L** values (e.g. `+119.350`) exist on the
  **`STRUCTURAL FINISH FLOOR`** layer, the highest becomes datum 0. Otherwise the
  **step jumps** between **`STEP`** / **`SOFFIT STEP`** lines are used. If both
  exist they are cross-checked and a warning is raised on mismatch.
- **Drop panels** — closed polylines on **`SLAB_PANEL`** are authoritative. In
  addition the app auto-closes pocket bands around a leader circle between
  parallel STEP and SOFFIT lines. Panel thickness comes from the callout inside
  it; TOC is inherited from the region below.
- **Setdown** — the default value is read from a `SETDOWN <n>mm U.N.O` legend;
  individual regions can override it by hatch pattern.

These layer names are the PTX defaults — change them in the layer configuration
if your drawing differs. **Curved slab edge seg (m)** controls how finely curved
slab edges are flattened.

**Tips**

- Columns drawn as circles/rectangles are detected automatically; wall thickness
  is measured from parallel lines in the DXF.
- If meshing fails the geometry is still saved — open the `.cpt` in RAM Concept
  and mesh manually.

---

## 4. Area Load Importer

1. **DXF file** — the load plan (areas drawn as closed polylines/hatches).
2. **CPT file** — the existing RAM Concept model containing the slab.
3. Load the regions one of two ways:
   - **Read DXF** — every closed polyline/hatch becomes a region (assign values
     manually afterwards).
   - **Hatch loads (legend)** — read the **LOADING LEGEND** and auto-assign
     name + SDL/LL to each hatched region **by color**. Fastest path when the
     drawing carries a legend.
4. Click **Read slab + Auto-align** to pull the slab outline (red) from the CPT
   and fit the plan onto it.
5. *(Optional, for best accuracy)* click **Align 2 points** and follow the 4
   steps — pick 2 matching points on the DXF and on the red slab outline. The
   tool solves scale + offset for you.
6. **Assign loads:**
   - Click a region, or **Ctrl+click** / **Shift+drag** to select several.
   - Enter **Load name**, **SDL (kN/m²)**, **LL (kN/m²)**.
   - **Apply to SELECTED region** or **Apply to ALL regions**.
   - Colors: **gray** = unassigned, **green** = assigned, **orange** = selected.
7. Click **IMPORT AREA LOAD INTO RAM CONCEPT**. Loads go to the
   `SI Dead Loading` (SDL) and `Live (Reducible) Loading` (LL) layers, then the
   `.cpt` is saved.

### Region-geometry options

| Option | Default | Meaning |
|---|---|---|
| **Arc segment ≤ (mm)** | 800 | General subdivision step for Read DXF and the conform node grid. |
| **Curve seg ≤ (mm)** | 300 | Step for tessellating **curved arcs** — hatch load regions *and* the SLAB EDGE outline. Never smaller than 300 mm. |
| **Subtract base** | on | Subtract the legend base value when assigning hatch loads, so each region carries only the delta over the base. |
| **Conform to slab** | off | Snap curved region edges onto the slab-edge node grid. |

**On curved edges.** Arcs in the DXF (polyline *bulge* segments, arc hatch edges,
`ARC`/`CIRCLE` entities) are split into short straight segments at the **Curve
seg** step, so an imported region keeps the drawing shape. Two regions sharing a
curved edge land on matching nodes, because identical arcs tessellated at the
same step produce identical points.

**Conform to slab** exists for drawings where load hatches were traced slightly
off the real slab edge. It snaps region vertices to a shared grid built from the
slab outline (snap tolerance = half the Arc segment step). Leave it **off**
unless you need it — off means the imported region matches the hatch exactly.

**Canvas controls:** scroll = zoom, right-drag = pan, **Fit view** to reset.

---

## 5. Point / Line Load Importer

Reads **point loads** and **line loads** directly from DXF annotations — no
manual entry of values.

**DXF convention** (PTX run-length annotation style):

- Loads live on the **`RUNLENGTH`** layer.
- **Point load** = a `LEADER` (one arrow); location = the arrow tip.
- **Line load** = a `DIMENSION` (two arrows); span = the two measured points.
- The two values beside each load are `TEXT` on the **`TEXT_35`** layer, stacked
  vertically: **top = SDL, bottom = LL**.
- Point loads in **kN**, line loads in **kN/m**; `Fz` is applied **positive**.

**Steps**

1. **DXF file** / **CPT file** — pre-filled from the other tools if already used.
2. *(Optional)* change **Geometry layer** / **Value text layer** if your drawing
   uses different names.
3. **Detect loads** — parses the DXF; results are listed in the log and drawn on
   the canvas (green dots = point, orange lines = line).
4. **Read slab** — pulls the slab outline (red) from the CPT and does an
   approximate bbox auto-align.
5. For precise placement use **Align 2 points**, or type **Unit scale** and
   **Offset X/Y** directly. The transform is shared with the Area Load Importer.
6. **IMPORT POINT/LINE LOADS INTO RAM CONCEPT** — point loads use
   `add_point_load`, line loads use `add_line_load`.

### Transfer loads from columns / walls above

The tool also detects **transfer loads** written as `DL=950(kN)` / `LL=160(kN)`
on the text layer, with a leader pointing at an element above:

- Arrow on a **WALL OVER** → **line load** along the wall centerline; value =
  DL/length and LL/length (kN/m), **rounded up to the nearest multiple of 5**
  (9 → 10, 11 → 15).
- Arrow on a **CO OVER** (column) → **point load** at the column center; value =
  DL and LL (kN).
- Moments `MyEQX` / `MyEQY` are **ignored** (vertical Fz only).
- Any leader whose tip is not on a WALL OVER / CO OVER element is reported as
  **unmatched** in the log for manual handling.

> Always check the canvas overlay — loads sitting on the red slab outline — before
> importing. That is your verification that the alignment is right.

---

## 6. Sign and unit conventions

- Enter the **correct Fz sign** for your model convention (a downward load of
  0.5 → `-0.5`).
- Area loads **kN/m²** · point loads **kN** · line loads **kN/m**.
- Each region with a non-zero value creates one SDL and/or one LL area load.

---

## 7. Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| "Could not load / start RAM Concept" | RAM Concept 2023 not installed, or in a non-default folder. |
| "No CLOSED polyline/hatch found" | The load areas in the DXF are not closed shapes. |
| Red slab outline doesn't match the plan | Use **Align 2 points**, or adjust **Offset X/Y** manually. |
| Imported region is distorted | Turn **off Conform to slab** — the region then keeps the exact hatch shape. |
| Curved edges import too coarse | Lower **Curve seg** (minimum 300 mm). |
| One region fails to import | Usually a self-intersecting polygon after conform → turn off Conform to slab. |
| Mesh failed but file saved | Open the `.cpt` in RAM Concept and run mesh manually. |
| Slab depth / TOC not detected | Check that the `SLAB_DEPTH` / `STRUCTURAL FINISH FLOOR` / `STEP` / `SOFFIT STEP` / `SLAB_PANEL` / `SETDOWN` layer names match your drawing. |

---

## 8. Building from source

Requires Python 3.12 on Windows.

```bash
pip install ezdxf shapely pyinstaller
```

```bash
python -m PyInstaller --noconfirm --clean DXF_RAMConcept_Suite.spec
```

The result is `dist/DXF_RAMConcept_Suite.exe` (~31 MB, single file, windowed).
To run a tool directly from source without building:

```bash
python launcher.py
```

### Project layout

| File | Role |
|---|---|
| `launcher.py` | Launcher window; re-runs itself with `--mesh` / `--load` / `--ploads` so each tool gets its own Tk root. |
| `dxf_ramconcept_gui_v13.py` | Mesh Model Builder. |
| `dxf_to_ramconcept.py` | Area Load Importer. |
| `dxf_pointline_load.py` | Point / Line Load Importer. |
| `shared_paths.py` | Shares DXF/CPT paths and the DXF→model transform between tools. |
| `translate_to_en.py` | One-shot translator for UI strings (Vietnamese → English). Idempotent — safe to re-run. |
| `DXF_RAMConcept_Suite.spec` | PyInstaller build spec. |

The UI is English. Code comments and docstrings are in Vietnamese by design —
`translate_to_en.py` deliberately leaves them alone.

Built and tested with Python 3.12.0, ezdxf 1.4.4, shapely 2.1.2,
PyInstaller 6.21.0.

---

*Uses the RAM Concept 2023 Python API at runtime.*
