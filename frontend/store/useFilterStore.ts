"use client";

import { create } from "zustand";
import type {
  CompareRegion,
  FilterState,
  RegionMode,
  SidebarPanel,
} from "@/types";

const initialState = {
  year: 2023,
  regionMode: "national" as RegionMode,
  activeSidebarPanel: "bundesland" as SidebarPanel,
  selectedBundesland: null,
  radiusPin: null,
  selectedHospitalId: null,
  selectedICD: null,
  selectedOPS: null,
  comparisonEnabled: false,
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
  enableComparison: () => set({ comparisonEnabled: true, compareRegion: null }),
  setCompareRegion: (compareRegion) => set({ compareRegion }),
  disableComparison: () =>
    set({ comparisonEnabled: false, compareRegion: null }),
  clearPin: () => set({ radiusPin: null }),
  resetFilters: () => set({ ...initialState }),
}));
