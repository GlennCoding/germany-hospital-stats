"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { X } from "lucide-react";
import { Skeleton } from "@/components/ui/skeleton";
import { QueryError } from "@/components/ui/query-error";
import { useProcedureSearch } from "@/hooks/useProcedureSearch";
import { useBundeslaenderStats } from "@/hooks/useBundeslaenderStats";
import { useFilterStore } from "@/store/useFilterStore";

const DEBOUNCE_MS = 250;

export function OPSSearchPanel() {
  const selectedOPS = useFilterStore((state) => state.selectedOPS);
  const setSelectedOPS = useFilterStore((state) => state.setSelectedOPS);
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [showDropdown, setShowDropdown] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const t = window.setTimeout(() => setDebouncedQuery(query.trim()), DEBOUNCE_MS);
    return () => window.clearTimeout(t);
  }, [query]);

  const search = useProcedureSearch(debouncedQuery);
  const bundeslaender = useBundeslaenderStats();

  const suggestions = useMemo(() => search.data ?? [], [search.data]);

  const selectedEntry = useMemo(() => {
    if (!selectedOPS) return null;
    return suggestions.find((p) => p.ops_code === selectedOPS) ?? null;
  }, [selectedOPS, suggestions]);

  const fallzahlen = useMemo(() => {
    if (!selectedOPS || !bundeslaender.data) return null;
    return bundeslaender.data
      .map((b) => ({
        bundesland: b.bundesland,
        cases: b.top_procedures[0]?.total_cases ?? 0,
      }))
      .sort((a, b) => b.cases - a.cases);
  }, [selectedOPS, bundeslaender.data]);

  useEffect(() => {
    function handleClickOutside(e: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setShowDropdown(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  function handleSelect(opsCode: string) {
    setSelectedOPS(opsCode);
    setQuery("");
    setDebouncedQuery("");
    setShowDropdown(false);
  }

  function handleClear() {
    setSelectedOPS(null);
    setQuery("");
    setDebouncedQuery("");
  }

  const trimmed = query.trim();
  const isDebouncing = trimmed.length >= 2 && trimmed !== debouncedQuery;
  const showLoading = showDropdown && (search.isFetching || isDebouncing);
  const showSuggestions =
    showDropdown && !showLoading && suggestions.length > 0;
  const showNoResults =
    showDropdown &&
    !showLoading &&
    debouncedQuery.length >= 2 &&
    !search.isError &&
    suggestions.length === 0;

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-lg font-semibold text-foreground">OPS Search</h2>
        <p className="mt-1 text-sm text-muted-foreground">
          Search by procedure code to color the map by case share.
        </p>
      </div>

      <div ref={containerRef} className="relative">
        <input
          type="text"
          value={query}
          placeholder="Search OPS code or term…"
          onChange={(e) => {
            setQuery(e.target.value);
            setShowDropdown(true);
          }}
          onFocus={() => trimmed.length >= 2 && setShowDropdown(true)}
          className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
        />

        {showLoading && (
          <ul className="absolute z-10 mt-1 w-full space-y-1 rounded-md border bg-popover p-2 shadow-md">
            {Array.from({ length: 3 }).map((_, i) => (
              <li key={i}>
                <Skeleton className="h-7 w-full" />
              </li>
            ))}
          </ul>
        )}

        {showSuggestions && (
          <ul className="absolute z-10 mt-1 max-h-60 w-full overflow-y-auto rounded-md border bg-popover shadow-md">
            {suggestions.map((p) => (
              <li key={p.ops_code}>
                <button
                  type="button"
                  onMouseDown={() => handleSelect(p.ops_code)}
                  className="flex w-full items-baseline gap-2 px-3 py-2 text-left text-sm hover:bg-accent"
                >
                  <span className="shrink-0 font-mono text-xs font-semibold text-primary">
                    {p.ops_code}
                  </span>
                  <span className="truncate text-foreground">{p.term}</span>
                </button>
              </li>
            ))}
          </ul>
        )}

        {showNoResults && (
          <div className="absolute z-10 mt-1 w-full rounded-md border bg-popover px-3 py-2 text-sm text-muted-foreground shadow-md">
            Keine Treffer.
          </div>
        )}
      </div>

      {search.isError && showDropdown && (
        <QueryError
          message={search.error.message}
          onRetry={() => search.refetch()}
        />
      )}

      {selectedOPS && (
        <div className="flex items-center justify-between rounded-md border border-primary/30 bg-primary/5 px-3 py-2">
          <span className="text-sm">
            <span className="font-mono font-semibold text-primary">
              {selectedOPS}
            </span>
            {selectedEntry && (
              <span className="ml-2 text-foreground">{selectedEntry.term}</span>
            )}
          </span>
          <button
            type="button"
            onClick={handleClear}
            className="ml-2 shrink-0 rounded p-0.5 text-muted-foreground hover:bg-accent hover:text-foreground"
            aria-label="Clear selection"
          >
            <X className="size-4" />
          </button>
        </div>
      )}

      {selectedOPS && (
        <div className="space-y-1">
          <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
            Fallzahlen nach Bundesland
          </p>
          {bundeslaender.isPending ? (
            <ul className="space-y-1">
              {Array.from({ length: 8 }).map((_, i) => (
                <li key={i}>
                  <Skeleton className="h-7 w-full" />
                </li>
              ))}
            </ul>
          ) : bundeslaender.isError ? (
            <QueryError
              message={bundeslaender.error.message}
              onRetry={() => bundeslaender.refetch()}
            />
          ) : (
            <ul className="space-y-0.5">
              {fallzahlen?.map(({ bundesland, cases }) => (
                <li
                  key={bundesland}
                  className="flex items-center justify-between rounded px-2 py-1 text-sm hover:bg-accent"
                >
                  <span className="text-foreground">{bundesland}</span>
                  <span className="font-mono text-xs text-muted-foreground">
                    {cases.toLocaleString("de-DE")}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
