export type RegionMode = "national" | "bundesland" | "customRegion";
export type SidebarPanel =
  | "bundesland"
  | "customRegion"
  | "icdSearch"
  | "opsSearch";

export interface RadiusPin {
  lat: number;
  lon: number;
  radius_km: number;
}

export type CompareRegion =
  | { mode: "bundesland"; value: string }
  | { mode: "customRegion"; value: RadiusPin };

export interface FilterState {
  year: number;
  regionMode: RegionMode;
  activeSidebarPanel: SidebarPanel;
  selectedBundesland: string | null;
  radiusPin: RadiusPin | null;
  selectedHospitalId: string | null;
  selectedICD: string | null;
  selectedOPS: string | null;
  comparisonEnabled: boolean;
  compareRegion: CompareRegion | null;
  setYear: (y: number) => void;
  selectBundesland: (name: string | null) => void;
  pinRadius: (lat: number, lon: number, radius_km: number) => void;
  setRegionMode: (mode: RegionMode) => void;
  setActiveSidebarPanel: (panel: SidebarPanel) => void;
  setSelectedHospitalId: (id: string | null) => void;
  setSelectedICD: (code: string | null) => void;
  setSelectedOPS: (code: string | null) => void;
  enableComparison: (region: CompareRegion) => void;
  disableComparison: () => void;
  resetFilters: () => void;
}
