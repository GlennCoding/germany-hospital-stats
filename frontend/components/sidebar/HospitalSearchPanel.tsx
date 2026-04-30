"use client";

import { useEffect, useState, type KeyboardEvent } from "react";
import { Building2, Search, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { QueryError } from "@/components/ui/query-error";
import { cn } from "@/lib/utils";
import { useHospitalSearch } from "@/hooks/useHospitalSearch";
import { useHospitalYear } from "@/hooks/useHospitalYear";
import { useFilterStore } from "@/store/useFilterStore";
import type { HospitalMapDTO } from "@/types";

const DEBOUNCE_MS = 250;

function hospitalLocation(hospital: HospitalMapDTO) {
  return [hospital.town, hospital.state].filter(Boolean).join(", ");
}

export function HospitalSearchPanel() {
  const selectedHospitalId = useFilterStore((state) => state.selectedHospitalId);
  const setSelectedHospitalId = useFilterStore(
    (state) => state.setSelectedHospitalId,
  );
  const requestMapFlyToHospital = useFilterStore(
    (state) => state.requestMapFlyToHospital,
  );
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [activeIndex, setActiveIndex] = useState(0);

  useEffect(() => {
    const trimmedQuery = query.trim();
    const timeout = window.setTimeout(
      () => {
        setDebouncedQuery(trimmedQuery);
        setActiveIndex(0);
      },
      trimmedQuery.length >= 2 ? DEBOUNCE_MS : 0,
    );

    return () => window.clearTimeout(timeout);
  }, [query]);

  const trimmedQuery = query.trim();
  const isDebouncing =
    trimmedQuery.length >= 2 && trimmedQuery !== debouncedQuery;

  const search = useHospitalSearch(debouncedQuery);
  const results = search.data ?? [];
  const isLoading = isDebouncing || search.isFetching;

  const selectedHospitalQuery = useHospitalYear(selectedHospitalId);
  const selectedHospital = selectedHospitalQuery.data
    ? ({
        hospital_year_id: selectedHospitalQuery.data.id,
        hospital_id: selectedHospitalQuery.data.hospital_id,
        ik_number: selectedHospitalQuery.data.ik_number,
        name: selectedHospitalQuery.data.name,
        year: selectedHospitalQuery.data.year,
        latitude: selectedHospitalQuery.data.latitude,
        longitude: selectedHospitalQuery.data.longitude,
        town: selectedHospitalQuery.data.town,
        state: selectedHospitalQuery.data.state,
      } satisfies HospitalMapDTO)
    : null;

  function handleSelect(hospital: HospitalMapDTO) {
    setSelectedHospitalId(hospital.hospital_id);
    requestMapFlyToHospital(hospital);
  }

  function handleClearInput() {
    setQuery("");
    setDebouncedQuery("");
    setActiveIndex(0);
  }

  function handleKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key === "Escape") {
      event.preventDefault();
      handleClearInput();
      return;
    }

    if (results.length === 0 || isLoading) {
      return;
    }

    if (event.key === "ArrowDown") {
      event.preventDefault();
      setActiveIndex((index) => (index + 1) % results.length);
      return;
    }

    if (event.key === "ArrowUp") {
      event.preventDefault();
      setActiveIndex((index) => (index - 1 + results.length) % results.length);
      return;
    }

    if (event.key === "Enter") {
      event.preventDefault();
      handleSelect(results[activeIndex]);
    }
  }

  const showInitialPrompt = trimmedQuery.length < 2;
  const showNoResults =
    !isLoading &&
    !search.isError &&
    debouncedQuery.length >= 2 &&
    results.length === 0;

  return (
    <div className="flex h-full flex-col space-y-4">
      <div>
        <h2 className="text-lg font-semibold text-foreground">
          Hospital Search
        </h2>
        <p className="mt-1 text-sm leading-6 text-muted-foreground">
          Search by hospital name or town and open the existing detail view.
        </p>
      </div>

      {selectedHospital && (
        <div className="rounded-lg border bg-primary/5 px-3 py-3">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-muted-foreground">
                Selected
              </p>
              <p className="mt-1 truncate text-sm font-semibold text-foreground">
                {selectedHospital.name}
              </p>
              <p className="mt-0.5 text-xs text-muted-foreground">
                {hospitalLocation(selectedHospital)}
              </p>
            </div>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              className="h-8 shrink-0 px-2"
              onClick={() => setSelectedHospitalId(null)}
            >
              <X className="size-3.5" />
              Clear
            </Button>
          </div>
        </div>
      )}

      <div className="relative">
        <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          type="search"
          value={query}
          placeholder="Search hospitals or towns..."
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={handleKeyDown}
          className="pl-9"
          aria-label="Search hospitals"
        />
      </div>

      <div className="min-h-0 flex-1">
        {showInitialPrompt && (
          <div className="rounded-lg border border-dashed bg-background px-4 py-5">
            <div className="flex items-start gap-3">
              <Building2 className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
              <p className="text-sm leading-6 text-muted-foreground">
                Type at least 2 characters to search hospitals.
              </p>
            </div>
          </div>
        )}

        {!showInitialPrompt && isLoading && (
          <div className="space-y-2">
            {Array.from({ length: 4 }).map((_, index) => (
              <div key={index} className="rounded-lg border bg-background p-3">
                <Skeleton className="h-4 w-4/5" />
                <Skeleton className="mt-2 h-3 w-1/2" />
              </div>
            ))}
          </div>
        )}

        {!showInitialPrompt && !isLoading && search.isError && (
          <QueryError
            message={search.error.message}
            onRetry={() => search.refetch()}
          />
        )}

        {showNoResults && (
          <div className="rounded-lg border border-dashed bg-background px-4 py-5">
            <p className="text-sm leading-6 text-muted-foreground">
              No hospitals match this search. Try a hospital name or city.
            </p>
          </div>
        )}

        {!showInitialPrompt && !isLoading && results.length > 0 && (
          <ul className="max-h-[calc(100dvh-28rem)] space-y-2 overflow-y-auto pr-1">
            {results.map((hospital, index) => {
              const isActive = index === activeIndex;
              const isSelected = hospital.hospital_id === selectedHospitalId;

              return (
                <li key={hospital.hospital_id}>
                  <button
                    type="button"
                    onClick={() => handleSelect(hospital)}
                    onMouseEnter={() => setActiveIndex(index)}
                    className={cn(
                      "flex w-full items-start justify-between gap-3 rounded-lg border bg-background px-3 py-3 text-left transition-colors",
                      isActive && "border-primary/30 bg-primary/5",
                      isSelected && "border-primary text-primary",
                    )}
                  >
                    <span className="min-w-0">
                      <span className="block truncate text-sm font-semibold">
                        {hospital.name}
                      </span>
                      <span className="mt-1 block text-xs text-muted-foreground">
                        {hospitalLocation(hospital)}
                      </span>
                    </span>
                    <span className="mt-0.5 shrink-0 rounded-md border px-2 py-1 text-xs font-medium text-muted-foreground">
                      View
                    </span>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </div>
  );
}
