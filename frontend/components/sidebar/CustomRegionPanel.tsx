"use client";

import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { StatsPanel } from "@/components/panels/StatsPanel";
import { mockRadiusResult, mockRadiusStats } from "@/lib/mockData";
import { useFilterStore } from "@/store/useFilterStore";

export function CustomRegionPanel() {
  const radiusPin = useFilterStore((state) => state.radiusPin);
  const pinRadius = useFilterStore((state) => state.pinRadius);
  const clearPin = useFilterStore((state) => state.clearPin);

  const [latStr, setLatStr] = useState("");
  const [lonStr, setLonStr] = useState("");

  // Sync input strings when pin changes externally (map click or marker drag)
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (radiusPin) {
      setLatStr(radiusPin.lat.toFixed(4));
      setLonStr(radiusPin.lon.toFixed(4));
    }
  }, [radiusPin?.lat, radiusPin?.lon]);

  function handleLatChange(value: string) {
    setLatStr(value);
    const lat = parseFloat(value);
    const lon = radiusPin ? radiusPin.lon : parseFloat(lonStr);
    if (isFinite(lat) && isFinite(lon)) {
      pinRadius(lat, lon, radiusPin?.radius_km ?? 50);
    }
  }

  function handleLonChange(value: string) {
    setLonStr(value);
    const lat = radiusPin ? radiusPin.lat : parseFloat(latStr);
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
    clearPin();
    setLatStr("");
    setLonStr("");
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
                value={latStr}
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
                value={lonStr}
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
        </div>
      </div>

      <div className="mt-6 flex-1 overflow-y-auto pr-1">
        {radiusPin ? (
          <div className="space-y-4">
            <div className="flex items-center justify-between rounded-lg border bg-background px-3 py-3">
              <span className="text-sm text-muted-foreground">
                Hospitals in radius
              </span>
              <span className="text-sm font-semibold text-foreground">
                {mockRadiusResult.total}
              </span>
            </div>
            <StatsPanel title="Custom Region" stats={mockRadiusStats} />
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
