"use client";

import { useEffect, useRef, useState } from "react";
import { X } from "lucide-react";
import { mockBundeslaenderStats, mockDiagnosisSearch } from "@/lib/mockData";
import { useFilterStore } from "@/store/useFilterStore";

export function ICDSearchPanel() {
  const selectedICD = useFilterStore((state) => state.selectedICD);
  const setSelectedICD = useFilterStore((state) => state.setSelectedICD);
  const [query, setQuery] = useState("");
  const [showDropdown, setShowDropdown] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const suggestions =
    query.length >= 2
      ? mockDiagnosisSearch.filter(
          (d) =>
            d.icd_code.toLowerCase().includes(query.toLowerCase()) ||
            d.term.toLowerCase().includes(query.toLowerCase()),
        )
      : [];

  const selectedEntry = selectedICD
    ? mockDiagnosisSearch.find((d) => d.icd_code === selectedICD)
    : null;

  const fallzahlen = selectedICD
    ? mockBundeslaenderStats
        .map((b) => ({
          bundesland: b.bundesland,
          cases: b.top_diagnoses[0]?.total_cases ?? 0,
        }))
        .sort((a, b) => b.cases - a.cases)
    : null;

  useEffect(() => {
    function handleClickOutside(e: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setShowDropdown(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  function handleSelect(icdCode: string) {
    setSelectedICD(icdCode);
    setQuery("");
    setShowDropdown(false);
  }

  function handleClear() {
    setSelectedICD(null);
    setQuery("");
  }

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-lg font-semibold text-foreground">ICD Search</h2>
        <p className="mt-1 text-sm text-muted-foreground">
          Search by diagnosis code to color the map by case share.
        </p>
      </div>

      <div ref={containerRef} className="relative">
        <input
          type="text"
          value={query}
          placeholder="Search ICD code or term…"
          onChange={(e) => {
            setQuery(e.target.value);
            setShowDropdown(true);
          }}
          onFocus={() => query.length >= 2 && setShowDropdown(true)}
          className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
        />

        {showDropdown && suggestions.length > 0 && (
          <ul className="absolute z-10 mt-1 max-h-60 w-full overflow-y-auto rounded-md border bg-popover shadow-md">
            {suggestions.map((d) => (
              <li key={d.icd_code}>
                <button
                  type="button"
                  onMouseDown={() => handleSelect(d.icd_code)}
                  className="flex w-full items-baseline gap-2 px-3 py-2 text-left text-sm hover:bg-accent"
                >
                  <span className="shrink-0 font-mono text-xs font-semibold text-primary">
                    {d.icd_code}
                  </span>
                  <span className="truncate text-foreground">{d.term}</span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      {selectedEntry && (
        <div className="flex items-center justify-between rounded-md border border-primary/30 bg-primary/5 px-3 py-2">
          <span className="text-sm">
            <span className="font-mono font-semibold text-primary">
              {selectedEntry.icd_code}
            </span>
            <span className="ml-2 text-foreground">{selectedEntry.term}</span>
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

      {fallzahlen && (
        <div className="space-y-1">
          <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
            Fallzahlen nach Bundesland
          </p>
          <ul className="space-y-0.5">
            {fallzahlen.map(({ bundesland, cases }) => (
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
        </div>
      )}
    </div>
  );
}
