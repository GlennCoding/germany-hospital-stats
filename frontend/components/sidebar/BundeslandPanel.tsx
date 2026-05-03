"use client";

import { useEffect, useState } from "react";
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

  const [latFocused, setLatFocused] = useState(false);
  const [lonFocused, setLonFocused] = useState(false);
  const [latDraft, setLatDraft] = useState("");
  const [lonDraft, setLonDraft] = useState("");

  const compareCustomRegion =
    compareRegion?.type === "customRegion" ? compareRegion : null;

  const displayLat = latFocused
    ? latDraft
    : (compareCustomRegion?.lat.toFixed(4) ?? "");
  const displayLon = lonFocused
    ? lonDraft
    : (compareCustomRegion?.lon.toFixed(4) ?? "");

  function handleLatChange(value: string) {
    setLatDraft(value);
    const lat = parseFloat(value);
    const lon = compareCustomRegion?.lon ?? parseFloat(displayLon);
    if (compareCustomRegion && isFinite(lat) && isFinite(lon)) {
      setCompareRegion({ ...compareCustomRegion, lat, lon });
    }
  }

  function handleLonChange(value: string) {
    setLonDraft(value);
    const lat = compareCustomRegion?.lat ?? parseFloat(displayLat);
    const lon = parseFloat(value);
    if (compareCustomRegion && isFinite(lat) && isFinite(lon)) {
      setCompareRegion({ ...compareCustomRegion, lat, lon });
    }
  }

  function handleRadiusChange(value: number) {
    if (compareCustomRegion) {
      setCompareRegion({ ...compareCustomRegion, radius_km: value });
    }
  }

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

  function handleCompareRegionClick() {
    enableComparison("bundesland");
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
            <div className="space-y-2">
              <p className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                Compare with...
              </p>
              <div className="grid grid-cols-2 gap-2">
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
                  🗺 State
                </Button>
                <Button
                  type="button"
                  variant={
                    comparisonEnabled && comparisonType === "bundesland"
                      ? "default"
                      : "outline"
                  }
                  className="w-full"
                  onClick={handleCompareRegionClick}
                >
                  📍 Region
                </Button>
              </div>
            </div>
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

          {comparisonEnabled &&
            comparisonType === "bundesland" &&
            !compareCustomRegion && (
              <div className="rounded-lg border border-blue-200 bg-blue-50 px-3 py-3 text-sm text-blue-900">
                Click the map to place a custom region
              </div>
            )}

          {compareCustomRegion && (
            <div className="space-y-3 border-t pt-5">
              <div className="grid grid-cols-2 gap-2">
                <div className="space-y-1">
                  <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                    Latitude
                  </label>
                  <input
                    type="number"
                    step="0.0001"
                    placeholder="e.g. 48.1351"
                    value={displayLat}
                    onFocus={() => {
                      setLatFocused(true);
                      setLatDraft(displayLat);
                    }}
                    onBlur={() => setLatFocused(false)}
                    onChange={(e) => handleLatChange(e.target.value)}
                    className="w-full rounded-md border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/40"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                    Longitude
                  </label>
                  <input
                    type="number"
                    step="0.0001"
                    placeholder="e.g. 11.5820"
                    value={displayLon}
                    onFocus={() => {
                      setLonFocused(true);
                      setLonDraft(displayLon);
                    }}
                    onBlur={() => setLonFocused(false)}
                    onChange={(e) => handleLonChange(e.target.value)}
                    className="w-full rounded-md border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/40"
                  />
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                    Radius
                  </label>
                  <span className="text-sm font-semibold text-foreground">
                    {compareCustomRegion.radius_km} km
                  </span>
                </div>
                <input
                  type="range"
                  min={10}
                  max={200}
                  step={5}
                  value={compareCustomRegion.radius_km}
                  onChange={(e) => handleRadiusChange(Number(e.target.value))}
                  className="w-full accent-primary"
                />
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>10 km</span>
                  <span>200 km</span>
                </div>
              </div>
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
