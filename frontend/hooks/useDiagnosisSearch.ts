"use client";

import { useQuery } from "@tanstack/react-query";
import { searchDiagnoses } from "@/lib/api";

const STALE = 5 * 60 * 1000;

export function useDiagnosisSearch(q: string) {
  const trimmed = q.trim();
  return useQuery({
    queryKey: ["diagnosisSearch", trimmed],
    queryFn: () => searchDiagnoses(trimmed),
    enabled: trimmed.length >= 2,
    staleTime: STALE,
  });
}
