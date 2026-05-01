"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { QueryError } from "@/components/ui/query-error";
import { StatsPanel, StatsPanelSkeleton } from "@/components/panels/StatsPanel";
import { ComparisonPanel } from "@/components/panels/ComparisonPanel";
import { useStatistics } from "@/hooks/useStatistics";
import { useFilterStore } from "@/store/useFilterStore";

export function CustomRegionPanel() {
  const radiusPin = useFilterStore((state) => state.radiusPin);
  const pinRadius = useFilterStore((state) => state.pinRadius);
  const clearPin = useFilterStore((state) => state.clearPin);
  const regionMode = useFilterStore((state) => state.regionMode);
  const comparisonEnabled = useFilterStore((state) => state.comparisonEnabled);
  const compareRegion = useFilterStore((state) => state.compareRegion);
  const enableComparison = useFilterStore((state) => state.enableComparison);
  const setCompareRegion = useFilterStore((state) => state.setCompareRegion);
  const disableComparison = useFilterStore((state) => state.disableComparison);
  const stats = useStatistics();

  // Hold the in-progress string only while the field is focused.
  // When not focused, fall back to the store value so map clicks / drags
  // are reflected immediately without an effect.
  const [latFocused, setLatFocused] = useState(false);
  const [lonFocused, setLonFocused] = useState(false);
  const [latDraft, setLatDraft] = useState("");
  const [lonDraft, setLonDraft] = useState("");
  const [compareLatFocused, setCompareLatFocused] = useState(false);
  const [compareLonFocused, setCompareLonFocused] = useState(false);
  const [compareLatDraft, setCompareLatDraft] = useState("");
  const [compareLonDraft, setCompareLonDraft] = useState("");

  // Disable comparison if primary pin is cleared
  useEffect(() => {
    if (!radiusPin && comparisonEnabled) {
      disableComparison();
    }
  }, [radiusPin, comparisonEnabled, disableComparison]);

  // Disable comparison if regionMode changes away from customRegion
  useEffect(() => {
    if (regionMode !== "customRegion" && comparisonEnabled) {
      disableComparison();
    }
  }, [regionMode, comparisonEnabled, disableComparison]);

  const displayLat = latFocused ? latDraft : (radiusPin?.lat.toFixed(4) ?? "");
  const displayLon = lonFocused ? lonDraft : (radiusPin?.lon.toFixed(4) ?? "");
  const displayCompareLat = compareLatFocused
    ? compareLatDraft
    : (compareRegion?.lat.toFixed(4) ?? "");
  const displayCompareLon = compareLonFocused
    ? compareLonDraft
    : (compareRegion?.lon.toFixed(4) ?? "");

  function handleLatChange(value: string) {
    setLatDraft(value);
    const lat = parseFloat(value);
    const lon = radiusPin?.lon ?? parseFloat(displayLon);
    if (isFinite(lat) && isFinite(lon)) {
      pinRadius(lat, lon, radiusPin?.radius_km ?? 50);
    }
  }

  function handleLonChange(value: string) {
    setLonDraft(value);
    const lat = radiusPin?.lat ?? parseFloat(displayLat);
    const lon = parseFloat(value);
    if (isFinite(lat) && isFinite(lon)) {
      pinRadius(lat, lon, radiusPin?.radius_km ?? 50);
    }
  }

  function handleRadiusChange(value: number) {
    if (radiusPin) {
      pinRadius(radiusPin.lat, radiusPin.lon, value);
    }
  }

  function handleClear() {
    if (compareRegion) {
      pinRadius(compareRegion.lat, compareRegion.lon, compareRegion.radius_km);
      setCompareLatDraft("");
      setCompareLonDraft("");
      disableComparison();
    } else {
      clearPin();
      setLatDraft("");
      setLonDraft("");
      disableComparison();
    }
  }

  function handleComparisonLatChange(value: string) {
    setCompareLatDraft(value);
    const lat = parseFloat(value);
    const lon = compareRegion?.lon ?? parseFloat(displayCompareLon);
    if (compareRegion && isFinite(lat) && isFinite(lon)) {
      setCompareRegion({ ...compareRegion, lat, lon });
    }
  }

  function handleComparisonLonChange(value: string) {
    setCompareLonDraft(value);
    const lat = compareRegion?.lat ?? parseFloat(displayCompareLat);
    const lon = parseFloat(value);
    if (compareRegion && isFinite(lat) && isFinite(lon)) {
      setCompareRegion({ ...compareRegion, lat, lon });
    }
  }

  function handleComparisonRadiusChange(value: number) {
    if (compareRegion) {
      setCompareRegion({ ...compareRegion, radius_km: value });
    }
  }

  return (
    <div className="flex h-full flex-col">
      <div className="space-y-4">
        <div className="space-y-2">
          <h2 className="text-lg font-semibold text-foreground">Custom Region</h2>
          <p className="text-sm leading-6 text-muted-foreground">
            Click the map to place a pin, then adjust the radius.
          </p>
        </div>

        <div className="space-y-3">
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
                {radiusPin?.radius_km ?? 50} km
              </span>
            </div>
            <input
              type="range"
              min={10}
              max={200}
              step={5}
              value={radiusPin?.radius_km ?? 50}
              disabled={!radiusPin}
              onChange={(e) => handleRadiusChange(Number(e.target.value))}
              className="w-full accent-primary disabled:opacity-40"
            />
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>10 km</span>
              <span>200 km</span>
            </div>
          </div>

          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={handleClear}
            disabled={!radiusPin}
          >
            Clear pin
          </Button>

          {radiusPin && !compareRegion && (
            <Button
              type="button"
              variant="outline"
              className="w-full"
              onClick={() => enableComparison()}
              disabled={comparisonEnabled && !compareRegion}
            >
              Compare region
            </Button>
          )}

          {comparisonEnabled && !compareRegion && (
            <div className="rounded-lg border border-blue-200 bg-blue-50 px-3 py-3 text-sm text-blue-900">
              Click the map to place a comparison region
            </div>
          )}

          {compareRegion && (
            <div className="grid grid-cols-2 gap-2 border-t pt-5 mt-5">
              <div className="space-y-1">
                <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                  Latitude
                </label>
                <input
                  type="number"
                  step="0.0001"
                  placeholder="e.g. 48.1351"
                  value={displayCompareLat}
                  onFocus={() => {
                    setCompareLatFocused(true);
                    setCompareLatDraft(displayCompareLat);
                  }}
                  onBlur={() => setCompareLatFocused(false)}
                  onChange={(e) => handleComparisonLatChange(e.target.value)}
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
                  value={displayCompareLon}
                  onFocus={() => {
                    setCompareLonFocused(true);
                    setCompareLonDraft(displayCompareLon);
                  }}
                  onBlur={() => setCompareLonFocused(false)}
                  onChange={(e) => handleComparisonLonChange(e.target.value)}
                  className="w-full rounded-md border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/40"
                />
              </div>
            </div>
          )}

          {compareRegion && (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                  Comparison Radius
                </label>
                <span className="text-sm font-semibold text-foreground">
                  {compareRegion.radius_km} km
                </span>
              </div>
              <input
                type="range"
                min={10}
                max={200}
                step={5}
                value={compareRegion.radius_km}
                onChange={(e) =>
                  handleComparisonRadiusChange(Number(e.target.value))
                }
                className="w-full accent-primary"
              />
              <div className="flex justify-between text-xs text-muted-foreground">
                <span>10 km</span>
                <span>200 km</span>
              </div>
            </div>
          )}
        </div>

        {compareRegion && (
          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={disableComparison}
            disabled={!radiusPin}
          >
            Clear Pin
          </Button>
        )}
      </div>

      <div className="mt-6 flex-1 pr-1">
        {radiusPin ? (
          <div className="space-y-4">
            {comparisonEnabled ? (
              <ComparisonPanel />
            ) : stats.isPending ? (
              <StatsPanelSkeleton />
            ) : stats.isError ? (
              <QueryError
                message={stats.error.message}
                onRetry={() => stats.refetch()}
              />
            ) : stats.data ? (
              <StatsPanel title="Custom Region" stats={stats.data} />
            ) : null}
          </div>
        ) : (
          <div className="rounded-lg border border-dashed bg-background px-4 py-5">
            <p className="text-sm leading-6 text-muted-foreground">
              Click anywhere on the map to place a pin.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
