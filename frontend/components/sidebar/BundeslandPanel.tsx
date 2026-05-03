"use client";

import { useEffect } from "react";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { QueryError } from "@/components/ui/query-error";
import { StatsPanel, StatsPanelSkeleton } from "@/components/panels/StatsPanel";
import { ComparisonPanel } from "@/components/panels/ComparisonPanel";
import { bundeslandNames } from "@/lib/bundeslaender";
import { useStatistics } from "@/hooks/useStatistics";
import { useFilterStore } from "@/store/useFilterStore";

export function BundeslandPanel() {
  const selectedBundesland = useFilterStore((state) => state.selectedBundesland);
  const selectBundesland = useFilterStore((state) => state.selectBundesland);
  const comparisonEnabled = useFilterStore((state) => state.comparisonEnabled);
  const comparisonType = useFilterStore((state) => state.comparisonType);
  const compareRegion = useFilterStore((state) => state.compareRegion);
  const enableComparison = useFilterStore((state) => state.enableComparison);
  const setCompareRegion = useFilterStore((state) => state.setCompareRegion);
  const disableComparison = useFilterStore((state) => state.disableComparison);
  const regionMode = useFilterStore((state) => state.regionMode);
  const stats = useStatistics();

  // Auto-disable comparison if switching away from bundesland mode
  useEffect(() => {
    if (regionMode !== "bundesland" && comparisonEnabled) {
      disableComparison();
    }
  }, [regionMode, comparisonEnabled, disableComparison]);

  // Auto-disable comparison if primary selection is cleared
  useEffect(() => {
    if (!selectedBundesland && comparisonEnabled) {
      disableComparison();
    }
  }, [selectedBundesland, comparisonEnabled, disableComparison]);

  function handleCompareBundeslandClick() {
    enableComparison("bundeslandVsBundesland");
  }

  return (
    <div className="flex h-full flex-col">
      <div className="space-y-4">
        <div className="space-y-2">
          <h2 className="text-lg font-semibold text-foreground">Bundesland</h2>
          <p className="text-sm leading-6 text-muted-foreground">
            Select a Bundesland from the map or choose one from the dropdown.
          </p>
        </div>

        <div className="space-y-3">
          <Select
            value={selectedBundesland ?? undefined}
            onValueChange={(value) => selectBundesland(value)}
          >
            <SelectTrigger className="bg-background">
              <SelectValue placeholder="Select a Bundesland" />
            </SelectTrigger>
            <SelectContent>
              {bundeslandNames.map((name) => (
                <SelectItem key={name} value={name}>
                  {name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={() => selectBundesland(null)}
            disabled={!selectedBundesland}
          >
            Clear selection
          </Button>

          {selectedBundesland && (
            <Button
              type="button"
              variant={
                comparisonEnabled && comparisonType === "bundeslandVsBundesland"
                  ? "default"
                  : "outline"
              }
              className="w-full"
              onClick={handleCompareBundeslandClick}
            >
              Compare with another state
            </Button>
          )}

          {comparisonEnabled && comparisonType === "bundeslandVsBundesland" && (
            <div className="space-y-2">
              <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                Select State to Compare
              </label>
              <Select
                value={
                  compareRegion?.type === "bundeslandVsBundesland"
                    ? compareRegion.name
                    : ""
                }
                onValueChange={(value) => {
                  if (value) {
                    setCompareRegion({
                      type: "bundeslandVsBundesland",
                      name: value,
                    });
                  }
                }}
              >
                <SelectTrigger className="bg-background">
                  <SelectValue placeholder="— Choose a state —" />
                </SelectTrigger>
                <SelectContent>
                  {bundeslandNames
                    .filter((name) => name !== selectedBundesland)
                    .map((name) => (
                      <SelectItem key={name} value={name}>
                        {name}
                      </SelectItem>
                    ))}
                </SelectContent>
              </Select>
            </div>
          )}
        </div>

        {comparisonEnabled && (
          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={disableComparison}
          >
            Cancel comparison
          </Button>
        )}
      </div>

      <div className="mt-6 flex-1 pr-1">
        {!selectedBundesland ? (
          <div className="rounded-lg border border-dashed bg-background px-4 py-5">
            <p className="text-sm leading-6 text-muted-foreground">
              Click a Bundesland or select from dropdown.
            </p>
          </div>
        ) : comparisonEnabled ? (
          <ComparisonPanel />
        ) : stats.isPending ? (
          <StatsPanelSkeleton />
        ) : stats.isError ? (
          <QueryError
            message={stats.error.message}
            onRetry={() => stats.refetch()}
          />
        ) : stats.data ? (
          <StatsPanel title={selectedBundesland} stats={stats.data} />
        ) : null}
      </div>
    </div>
  );
}
