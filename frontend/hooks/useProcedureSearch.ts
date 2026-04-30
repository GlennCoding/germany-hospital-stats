"use client";

import { useQuery } from "@tanstack/react-query";
import { searchProcedures } from "@/lib/api";

const STALE = 5 * 60 * 1000;

export function useProcedureSearch(q: string) {
  const trimmed = q.trim();
  return useQuery({
    queryKey: ["procedureSearch", trimmed],
    queryFn: () => searchProcedures(trimmed),
    enabled: trimmed.length >= 2,
    staleTime: STALE,
  });
}
