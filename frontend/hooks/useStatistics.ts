"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchStatistics, type StatisticsParams } from "@/lib/api";
import { useFilterStore } from "@/store/useFilterStore";

const STALE = 5 * 60 * 1000;

export function useStatistics() {
  const year = useFilterStore((s) => s.year);
  const regionMode = useFilterStore((s) => s.regionMode);
  const selectedBundesland = useFilterStore((s) => s.selectedBundesland);
  const radiusPin = useFilterStore((s) => s.radiusPin);
  const selectedICD = useFilterStore((s) => s.selectedICD);
  const selectedOPS = useFilterStore((s) => s.selectedOPS);

  const params: StatisticsParams | null = (() => {
    const base: StatisticsParams = { year };
    if (selectedICD) base.icd_codes = [selectedICD];
    if (selectedOPS) base.ops_codes = [selectedOPS];

    if (regionMode === "bundesland") {
      if (!selectedBundesland) return null;
      return { ...base, bundesland: selectedBundesland };
    }
    if (regionMode === "customRegion") {
      if (!radiusPin) return null;
      return {
        ...base,
        lat: radiusPin.lat,
        lon: radiusPin.lon,
        radius_km: radiusPin.radius_km,
      };
    }
    return base;
  })();

  return useQuery({
    queryKey: ["statistics", params],
    queryFn: () => fetchStatistics(params!),
    enabled: params !== null,
    staleTime: STALE,
  });
}
