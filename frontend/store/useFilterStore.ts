"use client";

import { create } from "zustand";
import type {
  CompareRegion,
  ComparisonType,
  FilterState,
  RegionMode,
  SidebarPanel,
} from "@/types";

const initialState = {
  year: 2023,
  regionMode: "national" as RegionMode,
  activeSidebarPanel: "hospitalSearch" as SidebarPanel,
  selectedBundesland: null,
  radiusPin: null,
  selectedHospitalId: null,
  selectedICD: null,
  selectedOPS: null,
  comparisonEnabled: false,
  comparisonType: null as ComparisonType,
  compareRegion: null as CompareRegion | null,
  mapFlyToTarget: null,
};

export const useFilterStore = create<FilterState>((set) => ({
  ...initialState,
  setYear: (year) => set({ year }),
  selectBundesland: (selectedBundesland) => set({ selectedBundesland }),
  pinRadius: (lat, lon, radius_km) =>
    set({ radiusPin: { lat, lon, radius_km } }),
  setRegionMode: (regionMode) => set({ regionMode }),
  setActiveSidebarPanel: (activeSidebarPanel) => set({ activeSidebarPanel }),
  setSelectedHospitalId: (selectedHospitalId) => set({ selectedHospitalId }),
  setSelectedICD: (selectedICD) => set({ selectedICD }),
  setSelectedOPS: (selectedOPS) => set({ selectedOPS }),
  requestMapFlyToHospital: (hospital) =>
    set((state) => ({
      mapFlyToTarget: {
        hospitalId: hospital.hospital_id,
        latitude: hospital.latitude,
        longitude: hospital.longitude,
        nonce: (state.mapFlyToTarget?.nonce ?? 0) + 1,
      },
    })),
  enableComparison: (type) => set({ comparisonEnabled: true, comparisonType: type, compareRegion: null }),
  setComparisonType: (comparisonType) => set({ comparisonType }),
  setCompareRegion: (compareRegion) => set({ compareRegion }),
  disableComparison: () =>
    set({ comparisonEnabled: false, comparisonType: null, compareRegion: null }),
  clearPin: () => set({ radiusPin: null }),
  resetFilters: () => set({ ...initialState }),
}));
