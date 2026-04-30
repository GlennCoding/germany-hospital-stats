"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchMapHospitals } from "@/lib/api";
import { useFilterStore } from "@/store/useFilterStore";

const STALE = 5 * 60 * 1000;

export function useMapHospitals() {
  const year = useFilterStore((s) => s.year);
  return useQuery({
    queryKey: ["mapHospitals", { year }],
    queryFn: () => fetchMapHospitals({ year }),
    staleTime: STALE,
  });
}
