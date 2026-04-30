"use client";

import { useQuery } from "@tanstack/react-query";
import { searchHospitals } from "@/lib/api";
import { useFilterStore } from "@/store/useFilterStore";

const STALE = 5 * 60 * 1000;

export function useHospitalSearch(q: string) {
  const year = useFilterStore((s) => s.year);
  const trimmed = q.trim();
  return useQuery({
    queryKey: ["hospitalSearch", { q: trimmed, year }],
    queryFn: () => searchHospitals(trimmed, year),
    enabled: trimmed.length >= 2,
    staleTime: STALE,
  });
}
