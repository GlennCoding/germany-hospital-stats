"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchBundeslaenderStats } from "@/lib/api";
import { useFilterStore } from "@/store/useFilterStore";

const STALE = 5 * 60 * 1000;

export function useBundeslaenderStats(limit = 3) {
  const year = useFilterStore((s) => s.year);
  const selectedICD = useFilterStore((s) => s.selectedICD);
  const selectedOPS = useFilterStore((s) => s.selectedOPS);

  const params = {
    year,
    limit,
    ...(selectedICD ? { icd_codes: [selectedICD] } : {}),
    ...(selectedOPS ? { ops_codes: [selectedOPS] } : {}),
  };

  return useQuery({
    queryKey: ["bundeslaenderStats", params],
    queryFn: () => fetchBundeslaenderStats(params),
    staleTime: STALE,
  });
}
