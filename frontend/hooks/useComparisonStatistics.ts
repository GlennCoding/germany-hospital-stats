"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchStatistics, type StatisticsParams } from "@/lib/api";
import { useFilterStore } from "@/store/useFilterStore";

const STALE = 5 * 60 * 1000;

export function useComparisonStatistics() {
  const year = useFilterStore((s) => s.year);
  const compareRegion = useFilterStore((s) => s.compareRegion);

  const params: StatisticsParams | null = compareRegion
    ? compareRegion.type === "customRegion"
      ? { year, lat: compareRegion.lat, lon: compareRegion.lon, radius_km: compareRegion.radius_km }
      : { year, bundesland: compareRegion.name }
    : null;

  return useQuery({
    queryKey: ["comparison-statistics", params],
    queryFn: () => fetchStatistics(params!),
    enabled: params !== null,
    staleTime: STALE,
  });
}
