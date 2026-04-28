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
├── useCasesByICD.ts
└── useProcedures.ts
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
  selectedHospitalId: string | null;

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
  setSelectedHospitalId: (id: string | null) => void;
  setSelectedICD: (code: string | null) => void;
  setSelectedOPS: (code: string | null) => void;
  enableComparison: (region: FilterState["compareRegion"]) => void;
  disableComparison: () => void;
  resetFilters: () => void;
}
```

---

## API Endpoints (for later integration)

For all phases until Phase 7, use **mock data**. The API shape is documented here so your mock data matches the real contract.

```
GET /statistics
    ?year=2023
    ?icd_code=A09                       # optional
    ?bundesland=Bayern                  # option A
    ?lat=...&lon=...&radius_km=...      # option B
    # no region params = national       # option C

GET /statistics/cases-by-icd
    ?year=2023
    ?bundesland=Bayern                  # optional
    ?lat=...&lon=...&radius_km=...      # optional
    ?limit=50

GET /statistics/procedures
    ?year=2023
    ?bundesland=Bayern                  # optional
    ?lat=...&lon=...&radius_km=...      # optional
    ?limit=50
```

**Expected response shapes (for mocking):**

```typescript
// GET /statistics
interface StatisticsResponse {
  total_beds: number;
  total_cases: number;
  total_hospitals: number;
  top_diagnoses: { icd_code: string; name: string; count: number }[];
  top_procedures: { ops_code: string; name: string; count: number }[];
}

// GET /statistics/cases-by-icd
interface CasesByICDResponse {
  total_cases: number;
  items: { icd_code: string; name: string; count: number }[];
}

// GET /statistics/procedures
interface ProceduresResponse {
  total_procedures: number;
  items: { ops_code: string; name: string; count: number }[];
}
```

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

### Phase 3 — Bundesland View

**Goal:** Click a Bundesland on the map or select from dropdown. See mock stats.

**Steps:**

1. When `regionMode="bundesland"`, make the Bundesland polygons interactive: hoverable (highlight on hover) and clickable
2. On click, set `store.selectedBundesland` to the clicked polygon's name property
3. In `BundeslandPanel.tsx`: add a dropdown/select input listing all 16 Bundesländer. Selecting one updates `store.selectedBundesland` and the map highlights that polygon
4. Keep map and dropdown in sync — clicking the map updates the dropdown and vice versa
5. Create `StatsPanel.tsx` as a right-side panel (or bottom section of sidebar) that appears when a Bundesland is selected
6. Create mock data in `lib/mockData.ts` matching the `StatisticsResponse` shape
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
7. When a pin is placed, show `StatsPanel` with mock stats for that region
8. Add a "Clear pin" button to remove the radius overlay

**Verify:** Double-click or click the map in custom region mode, see a red circle appear. Drag the pin, the circle follows. Adjust the slider, the circle grows/shrinks. Mock stats appear.

---

### Phase 5 — Individual Hospital View

**Goal:** Hospital markers on the map. Click one to see its details.

**Steps:**

1. Create mock hospital data: array of 20–30 hospitals with `{ id, name, lat, lon, bundesland, beds, topDiagnoses, topProcedures }`
2. Create `HospitalMarkers.tsx`: render each hospital as a small circle marker on the map
3. On click, set `store.selectedHospitalId`
4. Create `HospitalDetailPanel.tsx`: a right-side overlay panel showing the selected hospital's details (name, location, beds, top diagnoses/procedures)
5. This panel works **independently of regionMode** — you can be in Bundesland view and still click a hospital
6. Add a close button to dismiss the detail panel
7. Highlight the selected hospital marker (larger size or different color)

**Verify:** You see hospital dots on the map. Click one, a detail panel slides in from the right showing its info. Close it, panel disappears. Switch to Bundesland mode — hospitals are still visible and clickable.

---

### Phase 6 — ICD and OPS Search with Choropleth

**Goal:** Search for an ICD code. The map colors each Bundesland by its share of national cases.

**Steps:**

1. In `ICDSearchPanel.tsx`: add a search input with autocomplete. Use a mock list of ~20 ICD codes with names
2. Selecting an ICD code sets `store.selectedICD`
3. When an ICD is selected, compute choropleth data: for each Bundesland, calculate a mock percentage of national cases
4. Pass this data to `BundeslandLayer.tsx` which applies a color scale:

```
fill-color: interpolate(linear, percentage)
  0%  → #f7fbff (lightest)
  5%  → #c6dbef
  10% → #6baed6
  20% → #2171b5
  40% → #08306b (darkest)
```

5. Below the search, show a **Fallzahlen list** — sorted list of Bundesländer with their case counts for the selected ICD
6. Add a "Clear" button to reset ICD selection and return map to normal
7. Replicate the same pattern for `OPSSearchPanel.tsx` with OPS codes and procedure counts

**Verify:** Search for "A09", select it. Map turns into a heatmap. Bayern might be dark blue (high share), Bremen light blue (low share). A sorted list below shows case numbers per Bundesland.

---

### Phase 7 — Replace Mocks with Real API

**Goal:** All mock data replaced with real API calls via React Query.

**Steps:**

1. Create `lib/api.ts` with fetch functions for each endpoint: `fetchStatistics`, `fetchCasesByICD`, `fetchProcedures`
2. Each function accepts a params object, builds a query string, and calls the backend
3. Create React Query hooks in `hooks/`:
   - `useStatistics()` — reads regionMode, selectedBundesland, radiusPin, selectedICD from store, builds params, calls `fetchStatistics`
   - `useCasesByICD()` — reads filters from store, calls `fetchCasesByICD`
   - `useProcedures()` — reads filters from store, calls `fetchProcedures`
4. Replace all mock data references in StatsPanel, HospitalDetailPanel, ICDSearchPanel, OPSSearchPanel with these hooks
5. Add loading states: use skeleton loaders from shadcn/ui in every panel
6. Add error states: show a red error banner with retry button
7. For choropleth, fetch all 16 Bundesländer in parallel using `Promise.all`, then compute percentages against the national total
8. Set `staleTime: 5 * 60 * 1000` on queries to avoid excessive refetching

**Verify:** Open the app, select Bayern — real data loads with a loading skeleton. Network tab shows correct API calls. Error handling works when backend is down.

---

### Phase 8 — Comparison Mode

**Goal:** Compare two regions side by side.

**Steps:**

1. Add a "Compare" button in the StatsPanel that appears when a primary region is selected
2. Clicking it sets `store.comparisonEnabled = true` and prompts the user to select a second region
3. The second region can be a Bundesland (dropdown) or a custom radius (click map for second pin)
4. Store the comparison region in `store.compareRegion`
5. Create `ComparisonPanel.tsx`: fetches stats for both regions in parallel using two separate React Query calls
6. Renders two stat cards side by side with identical layout for easy visual comparison
7. Highlight differences: if one region has significantly more beds or cases, subtly color the higher value green
8. Add a "Cancel comparison" button to exit comparison mode
9. On the map, visually distinguish the two regions (e.g., primary = blue highlight, comparison = orange highlight)

**Verify:** Select Bayern, click "Compare", select Berlin. Two stat cards appear side by side showing beds, cases, top diagnoses for each. Map shows both regions highlighted in different colors.

---

## Key Principles

- **Store drives everything.** Components never hold local state for filters or selections. All filter state lives in Zustand. React Query keys are derived from the store.
- **Sidebar panel selection is independent.** `activeSidebarPanel` is separate from `regionMode` so ICD/OPS panels can open without changing map interaction mode.
- **Mock first, integrate later.** Phases 1–6 use mock data. Phase 7 swaps in real API calls. This means frontend progress is never blocked by backend.
- **regionMode gates map behavior.** In "bundesland" mode, polygons are clickable. In "customRegion" mode, map clicks place pins. The map component checks regionMode before handling any click.
- **Hospital detail is independent.** `selectedHospitalId` is separate from `regionMode`. A user can view hospital details while in any mode.
- **Each phase is demoable.** After completing any phase, the app should work end to end with no broken states or blank screens.
