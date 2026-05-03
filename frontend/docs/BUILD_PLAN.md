# Hospital Map App - Coding Agent Prompt

## Overview

You are building a **Next.js hospital data visualization app** that displays hospitals across Germany on an interactive map. Users can explore hospital statistics by Bundesland, custom radius region, or individual hospital. The app supports ICD/OPS search with choropleth heatmaps and region-to-region comparison.

**Tech Stack:**

- **Framework:** Next.js 14+ / current repo on Next.js 16 (App Router, TypeScript)
- **Map:** react-map-gl + mapbox-gl
- **Geo utilities:** @turf/turf
- **State:** Zustand
- **Data fetching:** @tanstack/react-query
- **UI:** Tailwind CSS + shadcn/ui
- **Charts:** Recharts

---

## Project Structure

```
app/
├── api/
│   └── geo/
│       └── germany-states/
│           └── route.ts
├── layout.tsx
└── page.tsx
components/
├── map/
│   ├── HospitalMap.tsx
│   ├── BundeslandLayer.tsx
│   ├── HospitalMarkers.tsx
│   └── RadiusCircle.tsx
├── providers/
│   └── QueryProvider.tsx
├── sidebar/
│   ├── Sidebar.tsx
│   ├── BundeslandPanel.tsx
│   ├── CustomRegionPanel.tsx
│   ├── ICDSearchPanel.tsx
│   └── OPSSearchPanel.tsx
├── panels/
│   ├── StatsPanel.tsx
│   ├── HospitalDetailPanel.tsx
│   └── ComparisonPanel.tsx
└── charts/
    ├── TopProceduresChart.tsx
    └── CasesByICDChart.tsx
hooks/
├── useStatistics.ts
├── useBundeslaenderStats.ts
├── useMapHospitals.ts
├── useHospitalYear.ts
├── useHospitalsInRadius.ts
├── useDiagnosisSearch.ts
└── useProcedureSearch.ts
store/
└── useFilterStore.ts
lib/
├── api.ts
└── mockData.ts
geo/
└── germany-states.geojson
types/
└── index.ts
```

---

## Zustand Store Schema

The store is the single source of truth. Every component reads from here, every user action writes to here. React Query derives its query keys from this store so that API calls automatically refetch when state changes.

```typescript
interface FilterState {
  // Filters
  year: number;                          // default: 2023
  regionMode: "national" | "bundesland" | "customRegion";
  activeSidebarPanel: "bundesland" | "customRegion" | "icdSearch" | "opsSearch";

  // Bundesland
  selectedBundesland: string | null;

  // Custom region
  radiusPin: { lat: number; lon: number; radius_km: number } | null;

  // Hospital detail (independent of regionMode)
  selectedHospitalId: number | null;   // matches HospitalMapDTO.hospital_id (number)

  // ICD/OPS
  selectedICD: string | null;
  selectedOPS: string | null;

  // Comparison
  comparisonEnabled: boolean;
  compareRegion: { mode: "bundesland"; value: string }
    | { mode: "customRegion"; value: { lat: number; lon: number; radius_km: number } }
    | null;

  // Actions
  setYear: (y: number) => void;
  selectBundesland: (name: string | null) => void;
  pinRadius: (lat: number, lon: number, radius_km: number) => void;
  setRegionMode: (mode: FilterState["regionMode"]) => void;
  setActiveSidebarPanel: (panel: FilterState["activeSidebarPanel"]) => void;
  setSelectedHospitalId: (id: number | null) => void;
  setSelectedICD: (code: string | null) => void;
  setSelectedOPS: (code: string | null) => void;
  enableComparison: (region: FilterState["compareRegion"]) => void;
  disableComparison: () => void;
  resetFilters: () => void;
}
```

---

## API Endpoints (for later integration)

For all phases until Phase 8, use **mock data**. The API shape is documented here so your mock data matches the real contract.

The backend runs on `http://localhost:8000`. Routes are registered under these prefixes:
- `/hospitals` — hospital data and geo queries
- `/statistics` — aggregate stats by scope
- `/departments` — department-level data (registered but not used until Phase 9)
- `/diagnoses` — ICD code search (**must be registered in `backend/routes.py` before Phase 8**)
- `/procedures` — OPS code search (**must be registered in `backend/routes.py` before Phase 8**)

```
# --- Statistics ---

GET /statistics/
    ?year=2023                          # required
    ?bundesland=Bayern                  # scope option A
    ?lat=...&lon=...&radius_km=...      # scope option B
    ?hospital_id=42                     # scope option C
    ?town=Berlin                        # scope option D
    # no scope params → national        # scope option E
    ?icd_codes[]=A09&icd_codes[]=B12   # optional: filter top_diagnoses/procedures to these codes
    ?ops_codes[]=5-470                  # optional: same for procedures

GET /statistics/bundeslaender
    ?year=2023                          # required
    ?icd_codes[]=A09                    # optional: filter
    ?ops_codes[]=5-470                  # optional: filter
    ?limit=3                            # default 3 — top N diagnoses/procedures per Bundesland

# --- Hospitals ---

GET /hospitals/
    ?year=2023                          # required
    ?state=Bayern                       # optional filters
    ?town=München
    ?postal_code=80331

GET /hospitals/search
    ?q=Charité                          # min 2 chars
    ?year=2023
    ?limit=20

GET /hospitals/years                    # returns list of available years (ints)

GET /hospitals/geo/nearest
    ?lat=...&lon=...                    # required
    ?year=2023
    ?limit=5

GET /hospitals/geo/radius
    ?lat=...&lon=...&radius_km=...      # required
    ?year=2023

GET /hospitals/{hospital_id}
GET /hospitals/{hospital_id}/years
GET /hospitals/{hospital_id}/years/latest
GET /hospitals/{hospital_id}/years/{year}
GET /hospitals/{hospital_id}/trend

# --- Diagnoses (ICD autocomplete) ---

GET /diagnoses/search
    ?q=Appendizitis                     # min 2 chars
    ?limit=20

GET /diagnoses/{icd_code}

# --- Procedures (OPS autocomplete) ---

GET /procedures/search
    ?q=Appendektomie                    # min 2 chars
    ?limit=20

GET /procedures/{ops_code}

# --- Departments ---

GET /departments/{hospital_id}/years/{year}/departments
    ?limit=3

GET /departments/departments/{department_id}/trend
```

**Response shapes (for mocking):**

```typescript
// GET /statistics/
interface StatsScopeDTO {
  year: number;
  scope: "national" | "bundesland" | "town" | "radius" | "hospital";
  // scope identifiers — only the relevant one is set
  bundesland?: string;
  town?: string;
  hospital_id?: number;
  lat?: number;
  lon?: number;
  radius_km?: number;
  // aggregates
  hospital_count: number;
  total_beds?: number;
  avg_beds: number;
  total_inpatient_cases?: number;
  avg_inpatient_cases: number;
  total_partial_inpatient_cases?: number;
  total_outpatient_cases?: number;
  avg_outpatient_cases: number;
  top_diagnoses: TopDiagnosisDTO[];
  top_procedures: TopProcedureDTO[];
}

interface TopDiagnosisDTO {
  icd_code: string;
  term?: string;          // NOTE: field is "term", not "name"
  total_cases: number;    // NOTE: field is "total_cases", not "count"
}

interface TopProcedureDTO {
  ops_code: string;
  term?: string;          // NOTE: field is "term", not "name"
  total_cases: number;
}

// GET /statistics/bundeslaender
interface BundeslandStatsDTO {
  bundesland: string;
  year: number;
  hospital_count: number;
  total_beds?: number;
  total_inpatient_cases?: number;
  total_outpatient_cases?: number;
  top_diagnoses: TopDiagnosisDTO[];
  top_procedures: TopProcedureDTO[];
}

// GET /hospitals/ (map rendering, minimal data)
interface HospitalMapDTO {
  hospital_year_id: number;
  hospital_id: number;
  ik_number: number;
  name: string;
  year: number;
  latitude: number;
  longitude: number;
  town: string;
  state?: string;
}

// GET /hospitals/{id}/years/{year} (full snapshot)
interface HospitalYearDTO {
  id: number;
  hospital_id: number;
  ik_number: number;
  name: string;
  year: number;
  street: string;
  house_number: string;
  postal_code: string;
  town: string;
  state?: string;
  phone_number: string;
  website_url?: string;
  email: string;
  bed_count: number;
  inpatient_cases: number;
  partial_inpatient_cases: number;
  outpatient_cases: number;
  latitude: number;
  longitude: number;
}

// GET /hospitals/{id}/trend
interface TrendPointDTO {
  year: number;
  bed_count: number;
  inpatient_cases: number;
  partial_inpatient_cases: number;
  outpatient_cases: number;
}

// GET /hospitals/geo/radius
interface RadiusResultDTO {
  total: number;
  lat: number;
  lon: number;
  radius_km: number;
  results: NearestHospitalDTO[];
}

interface NearestHospitalDTO extends HospitalMapDTO {
  distance_m: number;
}

// GET /diagnoses/search
interface DiagnosisSearchResultDTO {
  icd_code: string;
  term: string;
}

// GET /procedures/search
interface ProcedureSearchResultDTO {
  ops_code: string;
  term: string;
}

// GET /departments/{hospital_id}/years/{year}/departments
interface DepartmentYearDTO {
  department_year_id: number;
  department_id: number;
  classification_number: number;
  name: string;
  year: number;
  inpatient_cases: number;
  top_diagnoses: TopDiagnosisDTO[];
  top_procedures: TopProcedureDTO[];
}
```

---

IMPORTANT: ops_codes and icd_codes are NOT unique

---

## Build Phases

**Important: Complete each phase fully before moving to the next. Each phase must end with something visually working and testable.**

---

### Phase 1 — Project Skeleton (Implemented ✅)

**Goal:** Empty map centered on Germany with Bundesland borders visible.

**Steps:**

1. Initialize a Next.js app with TypeScript and App Router
2. Install all dependencies:

```bash
pnpm add react-map-gl mapbox-gl @turf/turf zustand @tanstack/react-query recharts
pnpm add -D @types/mapbox-gl tailwindcss
```

1. Set up shadcn/ui
2. Add `NEXT_PUBLIC_MAPBOX_TOKEN` to `.env.local` 
3. Download Germany Bundesländer GeoJSON and place in `geo/germany-states.geojson` 
4. Create `app/page.tsx` with a full-screen map component using react-map-gl
5. Center the map on Germany: `lat: 51.1657, lon: 10.4515, zoom: 5.5`
6. Load the GeoJSON into the map as a `Source` with two `Layer` elements: a transparent fill layer and a border line layer
7. Create the Zustand store with the full schema above, initialized to defaults
8.  Wrap the app in a `QueryClientProvider` in `layout.tsx`

**Implementation note:** In the current repo, `germany-states.geojson` is served through `app/api/geo/germany-states/route.ts` and fetched by the map component instead of being imported directly. This avoids Turbopack `.geojson` loader issues on Next.js 16.

**Verify:** You see a full-screen map of Germany with all 16 Bundesland borders drawn.

---

### Phase 2 — Left Sidebar and Navigation (Implemented ✅)

**Goal:** A sidebar with menu items that switch regionMode in the store.

**Steps:**

1. Create `Sidebar.tsx` as a fixed left panel (width ~380px) with a header and navigation menu
2. Menu items: **Bundesland**, **Custom Region**, **ICD Search**, **OPS Search**
3. Clicking a menu item sets `regionMode` in the store (for ICD/OPS, keep regionMode as-is and track the open sidebar panel separately)
4. Below the menu, render the corresponding sub-panel component based on active selection
5. Sub-panels are empty placeholders for now — just show the panel title
6. Style the active menu item to indicate current selection
7. Update `page.tsx` layout: sidebar on the left, map fills remaining space

```
┌──────────────┬───────────────────────────┐
│   Sidebar    │                           │
│              │                           │
│ [Bundesland] │         MAP               │
│ [Custom Reg] │                           │
│ [ICD Search] │                           │
│ [OPS Search] │                           │
│              │                           │
│  Sub-panel   │                           │
│  (empty)     │                           │
└──────────────┴───────────────────────────┘
```

**Verify:** Clicking menu items switches the sub-panel placeholder text and updates the store.

---

### Phase 3 — Bundesland View (Implemented ✅)

**Goal:** Click a Bundesland on the map or select from dropdown. See mock stats.

**Steps:**

1. When `regionMode="bundesland"`, make the Bundesland polygons interactive: hoverable (highlight on hover) and clickable
2. On click, set `store.selectedBundesland` to the clicked polygon's name property
3. In `BundeslandPanel.tsx`: add a dropdown/select input listing all 16 Bundesländer. Selecting one updates `store.selectedBundesland` and the map highlights that polygon
4. Keep map and dropdown in sync — clicking the map updates the dropdown and vice versa
5. Create `StatsPanel.tsx` as a right-side panel (or bottom section of sidebar) that appears when a Bundesland is selected
6. Create mock data in `lib/mockData.ts` matching the `StatsScopeDTO` shape (with `scope: "bundesland"`)
7. Display in StatsPanel: total beds, total cases, total hospitals, top 3 diagnoses, top 3 procedures
8. Add a "deselect" button or click-away behavior to clear the selection
9. When no Bundesland is selected, show a prompt: "Click a Bundesland or select from dropdown"

**Hover behavior:**

```
- Default: transparent fill, gray border
- Hover: light blue fill
- Selected: blue fill with thicker border
```

**Verify:** You can click Bayern on the map, the dropdown shows "Bayern", and mock stats appear in the right panel. Selecting "Berlin" from dropdown highlights Berlin on the map.

---

### Phase 4 — Custom Region View

**Goal:** Click the map to drop a pin with a radius circle. Adjust radius. See mock stats.

**Steps:**

1. When `regionMode="customRegion"`, clicking the map sets `store.radiusPin` with the clicked coordinates and a default `radius_km: 50`
2. Create `RadiusCircle.tsx`: use `@turf/circle` to generate a GeoJSON circle from the pin coordinates and radius. Render as a filled polygon layer (semi-transparent red)
3. Add a draggable `Marker` at the pin center. On drag end, update `store.radiusPin` coordinates
4. In `CustomRegionPanel.tsx`: show lat/lon input fields (synced with pin position) and a radius slider (range: 10–200 km)
5. Changing the slider updates `store.radiusPin.radius_km` and the circle redraws
6. Typing coordinates into the inputs moves the pin and circle
7. When a pin is placed, show `StatsPanel` with mock stats (shape: `StatsScopeDTO` with `scope: "radius"`)
8. Also show a hospital count badge derived from mock `RadiusResultDTO` (total hospitals in radius)
9. Add a "Clear pin" button to remove the radius overlay

**Mock data for this phase:**
- `StatsScopeDTO` with `scope: "radius"`, `lat`, `lon`, `radius_km` set, and realistic aggregates
- `RadiusResultDTO` with a `total` count and a short `results` array of `NearestHospitalDTO`

**Verify:** Double-click or click the map in custom region mode, see a red circle appear. Drag the pin, the circle follows. Adjust the slider, the circle grows/shrinks. Mock stats appear.

---

### Phase 5 — Individual Hospital View (Implemented ✅)

**Goal:** Hospital markers on the map. Click one to see its details.

**Steps:**

1. Create mock hospital data matching `HospitalMapDTO` shape: array of 20–30 hospitals with `{ hospital_year_id, hospital_id, ik_number, name, year, latitude, longitude, town, state }`. Note: beds are NOT in the map DTO — they come from the year snapshot.
2. Create a second mock matching `HospitalYearDTO` for the detail view, keyed by `hospital_id`. This includes `bed_count`, `inpatient_cases`, `outpatient_cases`, `street`, `house_number`, `postal_code`, `phone_number`, `website_url`, `email`.
3. Create `HospitalMarkers.tsx`: render each hospital using a Mapbox `<Marker>` component, positioned by `latitude`/`longitude` from `HospitalMapDTO`
4. On click, set `store.selectedHospitalId` to `hospital_id` (the stable ID, not `hospital_year_id`)
5. Create `HospitalDetailPanel.tsx`: a right-side overlay panel. Look up the selected hospital's `HospitalYearDTO` mock by `hospital_id`. Display: name, town/state, address, bed count, inpatient/outpatient cases, website.
6. This panel works **independently of regionMode** — you can be in Bundesland view and still click a hospital
7. Add a close button to dismiss the detail panel (sets `selectedHospitalId` to null)
8. Highlight the selected hospital marker with a different color (default: blue, selected: red)

**Verify:** You see hospital markers on the map. Click one, a detail panel appears on the right showing its info. Close it, panel disappears. Switch to Bundesland mode — hospitals are still visible and clickable.

---

### Phase 6 — ICD and OPS Search with Choropleth (Implemented ✅)

**Goal:** Search for an ICD code. The map colors each Bundesland by its share of national cases.

**Steps:**

1. In `ICDSearchPanel.tsx`: add a search input with autocomplete. Use a mock list of ~20 entries matching `DiagnosisSearchResultDTO` shape: `{ icd_code: string; term: string }`.
2. Selecting an ICD code sets `store.selectedICD`
3. When `selectedICD` changes, `HospitalMap` reads `mockBundeslaenderStats` and computes a `choroplethColorMap: Record<bundesland, hexColor>`. For each Bundesland, divide its `top_diagnoses[0].total_cases` by the sum across all 16 to get a share. **Do not use `total_inpatient_cases` — that is the Bundesland's total load and does not change with ICD filter.**
4. Pass `choroplethColorMap` to `BundeslandLayer.tsx` (a component extracted from `HospitalMap` that owns all Bundesland Source/Layer rendering). When a color map is present, `BundeslandLayer` builds a Mapbox `match` expression from it and applies discrete color breakpoints:

```
share ≥ 40% → #08306b (darkest)
share ≥ 20% → #2171b5
share ≥ 10% → #6baed6
share ≥  5% → #c6dbef
default      → #f7fbff (lightest)
```

In choropleth mode, hover increases fill opacity (0.7 → 0.9); the selected-Bundesland highlight is suppressed.

5. Below the search, show a **Fallzahlen list** — sorted list of Bundesländer with their `top_diagnoses[0].total_cases` for the selected ICD, derived from the same `BundeslandStatsDTO` list. Handle Bundesländer where `top_diagnoses` is empty (zero cases) by showing 0.
6. Add a "Clear" button to reset ICD selection and return map to normal
7. Replicate the same pattern for `OPSSearchPanel.tsx` using mock entries matching `ProcedureSearchResultDTO` shape: `{ ops_code: string; term: string }`. For choropleth, use `item.top_procedures[0].total_cases` (not any top-level total field) — same logic as ICD. If both `selectedICD` and `selectedOPS` are set simultaneously, ICD takes precedence.

**Mock data for this phase:**
- `DiagnosisSearchResultDTO[]` — 20 entries with realistic ICD codes and German terms
- `ProcedureSearchResultDTO[]` — 20 entries with realistic OPS codes and German terms
- `BundeslandStatsDTO[]` — all 16 Bundesländer with varying `total_inpatient_cases` (used for both ICD and OPS choropleth)

**Verify:** Search for "A09", select it. Map turns into a heatmap. Bayern might be dark blue (high share), Bremen light blue (low share). A sorted list below shows case numbers per Bundesland.

---

### Phase 7 — Individual Hospital Search Sidebar Section (Implemented ✅)

**Goal:** A new sidebar section that lets users search for and select an individual hospital by name (independent of the map). Selecting a result drives the existing hospital detail flow.

**Steps:**

1. Extend the Zustand store: add `"hospitalSearch"` to `activeSidebarPanel`'s union type (`"bundesland" | "customRegion" | "icdSearch" | "opsSearch" | "hospitalSearch"`). No change to `regionMode` — hospital search, like ICD/OPS, leaves map interaction mode untouched.
2. In `Sidebar.tsx`, add a new menu item **"Hospital Search"** below the existing entries. Clicking it sets `activeSidebarPanel = "hospitalSearch"` and renders the new panel below the menu. Keep the active-state styling consistent with the other items.
3. Create `components/sidebar/HospitalSearchPanel.tsx`:
   - Search input with debounced autocomplete (min 2 chars), matching the `HospitalMapDTO` shape: `{ hospital_id, name, town, state, latitude, longitude, ... }`.
   - For mock data in this phase, reuse the 20–30 hospital fixtures from Phase 5 and filter client-side by `name`/`town` (case-insensitive substring match). The shape mirrors the future `GET /hospitals/search` endpoint so the swap in Phase 8 is trivial.
   - Render results as a scrollable list. Each row shows: hospital name (bold), town + state (muted), and a small "View" affordance.
   - Empty / no-results / loading states styled with shadcn/ui skeletons and a friendly empty-state message.
4. Selecting a result:
   - Sets `store.selectedHospitalId = result.hospital_id` (reuses the existing field — do NOT introduce a parallel piece of state).
   - Opens the existing `HospitalDetailPanel` exactly as if the user had clicked the marker on the map.
   - Calls the map's `flyTo({ center: [longitude, latitude], zoom: 12 })` so the selected hospital is centered. Expose a `flyTo` ref or a small Zustand action (`setMapFlyTo`) the map subscribes to — pick whichever matches the existing pattern in the repo.
   - Highlights the selected marker on the map (same red highlight as Phase 5).
5. Add a small "Clear selection" button at the top of the panel when a hospital is selected — clears `selectedHospitalId` and closes the detail panel, but keeps the search query so the user can pick another hit.
6. Keyboard: ↑/↓ navigate results, Enter selects, Esc clears the input. Make sure focus management does not steal focus from the map.
7. The panel works **independently of regionMode** — the user can be in Bundesland, Custom Region, ICD, or OPS mode and still search/select a hospital. The existing map click-to-select behavior continues to work in parallel.

**Mock data for this phase:**
- Reuse `mockHospitals: HospitalMapDTO[]` and `mockHospitalYears: Record<number, HospitalYearDTO>` from Phase 5 — no new fixtures required.

**Verify:** Click the new "Hospital Search" sidebar item. Type "char" — Charité shows up in the result list. Click it — the map flies to its location, the marker turns red, and the existing HospitalDetailPanel opens on the right. Switch to Bundesland mode — the search panel and selection still work. Click "Clear selection" — the detail panel closes, the search query stays.

---

### Phase 8 — Replace Mocks with Real API (Implemented ✅)

**Goal:** All mock data replaced with real API calls via React Query.

**Repo layout note:** the frontend uses flat top-level dirs (`app/`, `components/`,
`lib/`, `store/`, `types/`, `hooks/`) — not `src/`. New files in this phase
follow that layout.

**Env:** add `NEXT_PUBLIC_API_URL=http://localhost:8000` to `.env.local`. The
client falls back to that value when the var is unset.

**Steps:**

1. **Backend pre-req — done in `backend/routes.py`:** register the diagnosis and
   procedure routers (otherwise `/diagnoses/search` and `/procedures/search` 404):
   ```python
   from backend.modules.diagnosis.router import router as diagnosis_router
   from backend.modules.procedure.router import router as procedure_router

   router.include_router(diagnosis_router, prefix="/diagnoses", tags=["diagnoses"])
   router.include_router(procedure_router, prefix="/procedures", tags=["procedures"])
   ```

2. Create `lib/api.ts` with a single `apiFetch<T>(path, params?)` helper that
   reads `NEXT_PUBLIC_API_URL`, builds query strings with `URLSearchParams`,
   and throws an `ApiError` (with `status` + `message`) on non-2xx. List
   params (`icd_codes`, `ops_codes`) use repeated keys via `.append()` —
   never `[]` or comma-joined. Typed wrappers:
   - `fetchStatistics(params)` → `StatsScopeDTO` — `GET /statistics/`
   - `fetchBundeslaenderStats(params)` → `BundeslandStatsDTO[]` — `GET /statistics/bundeslaender`
   - `fetchMapHospitals(params)` → `HospitalMapDTO[]` — `GET /hospitals/`
   - `searchHospitals(q, year?, limit?)` → `HospitalMapDTO[]` — `GET /hospitals/search`
   - `fetchAvailableYears()` → `number[]` — `GET /hospitals/years`
   - `fetchHospitalsInRadius(params)` → `RadiusResultDTO` — `GET /hospitals/geo/radius`
   - `fetchHospitalYear(hospital_id, year)` → `HospitalYearDTO` — `GET /hospitals/{id}/years/{year}`
   - `fetchHospitalTrend(hospital_id)` → `TrendPointDTO[]` — `GET /hospitals/{id}/trend`
   - `searchDiagnoses(q, limit?)` → `DiagnosisSearchResultDTO[]` — `GET /diagnoses/search`
   - `searchProcedures(q, limit?)` → `ProcedureSearchResultDTO[]` — `GET /procedures/search`

   Note: there is no `fetchHospital(id)` helper. The backend's
   `GET /hospitals/{id}` returns a thin DTO (just `id` + `ik_number`); the
   detail view always uses `/hospitals/{id}/years/{year}`.

3. React Query hooks in `hooks/` — each with `staleTime: 5 * 60 * 1000`:
   - `useStatistics()` — reads `regionMode`, `selectedBundesland`, `radiusPin`,
     `selectedICD`, `selectedOPS`, `year`. Bundesland mode without a selected
     state, or custom-region mode without a pin, returns `undefined` data
     (`enabled: false`) instead of falling back to national.
   - `useBundeslaenderStats(limit=3)` — reads `selectedICD`, `selectedOPS`, `year`.
   - `useMapHospitals()` — reads `year`.
   - `useHospitalYear(hospital_id)` — also reads `year`; disabled when id is `null`.
   - `useHospitalsInRadius()` — reads `radiusPin` + `year`; disabled when no pin.
   - `useDiagnosisSearch(q)` / `useProcedureSearch(q)` — caller passes
     already-debounced string; enabled when `q.length >= 2`.
   - `useHospitalSearch(q)` — server-side hospital search powering
     `HospitalSearchPanel` (replaces the Phase 7 client-side mock filter).

4. Wire each panel/component to its hook with skeleton + error UI:
   `StatsPanel` (gains an exported `StatsPanelSkeleton`),
   `BundeslandPanel`, `CustomRegionPanel`, `HospitalDetailPanel`,
   `ICDSearchPanel`, `OPSSearchPanel`, `HospitalSearchPanel`,
   `HospitalMarkers`, `HospitalMap` (choropleth via `useBundeslaenderStats`).
   A shared `components/ui/query-error.tsx` renders the red error banner
   with a retry button that calls `query.refetch()`.

5. For choropleth, derive shares from `item.top_diagnoses[0].total_cases`
   (ICD) or `item.top_procedures[0].total_cases` (OPS), divided by the sum
   across all 16 items. Do not use `total_inpatient_cases` — that is the
   Bundesland's total load, not the filtered count. If the sum is 0
   (server returned no matches) the choropleth falls back to neutral.

6. Delete `lib/mockData.ts` once all references are gone. The static list of
   16 Bundesland names lives in `lib/bundeslaender.ts`.

**Verify:** Open the app with the backend running.
- Bundesland mode → click Bayern. Network shows `GET /statistics/?year=2023&bundesland=Bayern`. Skeleton flashes, then real numbers render.
- Custom Region → drop pin, move slider. `GET /statistics/?...&radius_km=…` and `GET /hospitals/geo/radius` both fire; hospital count badge updates.
- ICD panel → `GET /diagnoses/search?q=…` autocompletes; selecting recolors the choropleth via `GET /statistics/bundeslaender?...&icd_codes=…`.
- OPS panel → mirror against `/procedures/search`.
- Marker click → `/hospitals/{id}/years/2023` populates the detail panel.
- Hospital Search → server-side hits `/hospitals/search`, list renders, click flies map and opens detail.
- Stop the backend → every panel shows a red error banner with retry.

---

### Phase 9 — Comparison Mode (Custom Region Only) (Implemented ✅)

**Goal:** Compare two custom radius regions side by side in a unified table within the sidebar.

**Scope:** This feature only works in `regionMode: "customRegion"`. ICD/OPS choropleth does not apply. Hospital clicking remains functional throughout.

**Implementation Summary:**
- Store supports comparison with `compareRegion: { lat, lon, radius_km } | null` and `comparisonEnabled: boolean`
- `CustomRegionPanel.tsx` has a "Compare region" button that enters pick-on-map mode
- Two radius circles on the map: red (primary) and purple (comparison), both draggable
- Both have independent radius sliders
- `ComparisonPanel.tsx` displays a 3-column table (Metric | Region A | Region B) with loading/error states
- Highlights higher values in green
- Separate top diagnoses/procedures sections for each region
- "Cancel comparison" button resets state and clears comparison overlay from map
- Auto-cancels if primary pin is cleared or regionMode changes

---

### Phase 10 — Compare Custom Region vs Bundesland (Implemented ✅)

**Goal:** Allow the user to compare their custom radius region against a federal state (Bundesland) directly from the Custom Region panel.

**Scope:** This extends the existing comparison feature in `regionMode: "customRegion"`. Instead of only comparing two custom radius regions, the user can now choose to compare against a Bundesland. The primary region is always the custom radius pin. The comparison target is either a second custom radius (Phase 9) or a Bundesland (this phase).

---

#### Step 10a — Store Changes

1. **Expand `compareRegion` to a discriminated union** that supports both comparison types:
   ```typescript
   compareRegion:
     | { type: "customRegion"; lat: number; lon: number; radius_km: number }
     | { type: "bundesland"; name: string }
     | null;
   ```

2. **Add a new store field** to track which comparison method the user chose:
   ```typescript
   comparisonType: "customRegion" | "bundesland" | null;
   ```

3. **Add a store action:**
   ```typescript
   setComparisonType: (type: "customRegion" | "bundesland" | null) => void;
   ```

4. `enableComparison()` and `disableComparison()` should reset `comparisonType` to `null` on cancel.

---

#### Step 10b — UI Entry Point in CustomRegionPanel

1. **Replace the single "Compare region" button** with a split UI that lets the user choose the comparison type. When a primary `radiusPin` is set, show:

   ```
   ┌─────────────────────────────────┐
   │ Compare with...                 │
   │ ┌──────────────┐ ┌────────────┐ │
   │ │ 📍 Region    │ │ 🗺 State   │ │
   │ └──────────────┘ └────────────┘ │
   └─────────────────────────────────┘
   ```

   Two buttons side by side:
   - **"Region"** — enters the existing Phase 9 pick-on-map flow (`comparisonType: "customRegion"`)
   - **"State"** — shows a Bundesland dropdown inline below the buttons (`comparisonType: "bundesland"`)

2. **When "Region" is clicked:** Same behavior as Phase 9 — sets `comparisonEnabled = true`, `comparisonType = "customRegion"`, `compareRegion = null`, shows "Pick on map" text, next map click places the purple comparison pin.

3. **When "State" is clicked:** Sets `comparisonEnabled = true`, `comparisonType = "bundesland"`, `compareRegion = null`. A Bundesland dropdown appears below the buttons. Selecting a Bundesland sets:
   ```typescript
   store.compareRegion = { type: "bundesland", name: "Bayern" }
   ```
   No map click needed — the comparison activates immediately on dropdown selection.

---

#### Step 10c — Map Behavior for Bundesland Comparison

1. **When `compareRegion.type === "bundesland"`:** Highlight the selected Bundesland polygon on the map with a **purple** fill (e.g., `rgba(128, 0, 128, 0.15)`) and a purple border. This matches the purple color used for the custom region comparison circle, keeping the visual language consistent (primary = red, comparison = purple).

2. **No second pin or circle** is rendered for Bundesland comparison — only the polygon highlight.

3. `BundeslandLayer.tsx` needs to accept an optional `highlightedBundesland` prop (or read from the store) to render this purple highlight independently of the normal Bundesland selection logic (which only applies in `regionMode: "bundesland"`).

---

#### Step 10d — Comparison Table Adjustments

1. **`ComparisonPanel.tsx` already handles the 3-column table layout.** Update it to work with both comparison types:

   - If `compareRegion.type === "customRegion"`: fetch stats via `GET /statistics/?year=...&lat=...&lon=...&radius_km=...` (existing Phase 9 behavior).
   - If `compareRegion.type === "bundesland"`: fetch stats via `GET /statistics/?year=...&bundesland=Bayern`.

2. **Column headers should reflect the comparison type:**
   - Custom region vs custom region: `🔴 Region A` / `🟣 Region B`
   - Custom region vs Bundesland: `🔴 Region` / `🟣 Bayern` (show the actual Bundesland name)

3. **Top diagnoses / procedures** use the same grouped-per-region layout from the Phase 9 fix (separate sections per region, no cross-referencing zeros).

4. All existing green-highlight logic for numeric rows remains unchanged.

---

#### Step 10e — Cancel & Cleanup

1. **Existing cancel behavior applies.** "Cancel comparison" resets `comparisonEnabled`, `comparisonType`, and `compareRegion` to `null`/`false`.

2. **When cancelled from a Bundesland comparison:** remove the purple polygon highlight from the map, hide the Bundesland dropdown, restore `StatsPanel`.

3. **Switching comparison type** (clicking "Region" while a Bundesland comparison is active, or vice versa) should cancel the current comparison first, then start the new flow.

4. **Clearing the primary pin** or **switching `regionMode`** still cancels comparison automatically (same as Phase 9).

---

#### Step 10f — Loading & Error States

1. Same pattern as Phase 9: skeleton loader in Region B column while fetching, inline error with retry on failure.

2. **For Bundesland comparison**, the loading state triggers immediately on dropdown selection (no "Pick on map" waiting state needed).

---

#### Interaction Rules

- **Hospital clicking:** Still works regardless of comparison state.
- **ICD/OPS:** Not applicable — comparison only works in `customRegion` mode.
- **Changing primary region:** Dragging the primary pin or adjusting its radius updates Region A stats. Comparison stays active.
- **Changing comparison Bundesland:** If the user selects a different Bundesland from the dropdown while comparison is active, `compareRegion` updates and Region B stats re-fetch.
- **Year change:** Both regions re-fetch with the new year.

---

**Verify:** Place a pin near Munich (radius 50km). Click "State" under "Compare with...". Select "Berlin" from the dropdown. The sidebar shows a comparison table: Region A (custom radius near Munich) vs Berlin. Berlin's polygon is highlighted purple on the map. The higher value in each row is green. Change the dropdown to "Hamburg" — stats update. Click "Cancel comparison" — purple highlight disappears, normal StatsPanel returns. Then click "Region" — the Phase 9 pick-on-map flow works as before.


---

## Key Principles

- **Store drives everything.** Components never hold local state for filters or selections. All filter state lives in Zustand. React Query keys are derived from the store.
- **Sidebar panel selection is independent.** `activeSidebarPanel` is separate from `regionMode` so ICD/OPS panels can open without changing map interaction mode.
- **Mock first, integrate later.** Phases 1–7 use mock data. Phase 8 swaps in real API calls. This means frontend progress is never blocked by backend.
- **regionMode gates map behavior.** In "bundesland" mode, polygons are clickable. In "customRegion" mode, map clicks place pins. The map component checks regionMode before handling any click.
- **Hospital detail is independent.** `selectedHospitalId` is separate from `regionMode`. A user can view hospital details while in any mode.
- **Each phase is demoable.** After completing any phase, the app should work end to end with no broken states or blank screens.
