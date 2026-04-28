"use client";

import { useEffect, useState } from "react";
import type { LayerProps, SourceProps } from "react-map-gl/mapbox";
import Map, { Layer, Source } from "react-map-gl/mapbox";

const GERMANY_VIEW_STATE = {
  latitude: 51.1657,
  longitude: 10.4515,
  zoom: 5.5,
};

const bundeslandFillLayer: LayerProps = {
  id: "bundesland-fill",
  type: "fill",
  paint: {
    "fill-color": "#2563eb",
    "fill-opacity": 0.02,
  },
};

const bundeslandBorderLayer: LayerProps = {
  id: "bundesland-borders",
  type: "line",
  paint: {
    "line-color": "#4b5563",
    "line-width": 1.4,
  },
};

type GeoJsonData = Extract<SourceProps, { type: "geojson" }>["data"];

export function HospitalMap() {
  const mapboxToken = process.env.NEXT_PUBLIC_MAPBOX_TOKEN;
  const [statesData, setStatesData] = useState<GeoJsonData | null>(null);
  const [hasGeoJsonError, setHasGeoJsonError] = useState(false);

  useEffect(() => {
    let isMounted = true;

    async function loadStates() {
      try {
        const response = await fetch("/api/geo/germany-states");

        if (!response.ok) {
          throw new Error("Failed to load Germany state borders.");
        }

        const data = (await response.json()) as GeoJsonData;

        if (isMounted) {
          setStatesData(data);
        }
      } catch {
        if (isMounted) {
          setHasGeoJsonError(true);
        }
      }
    }

    void loadStates();

    return () => {
      isMounted = false;
    };
  }, []);

  if (!mapboxToken) {
    return (
      <div className="flex h-full w-full items-center justify-center bg-muted/40 px-6">
        <div className="max-w-md rounded-lg border bg-card px-5 py-4 text-sm text-card-foreground shadow-sm">
          Missing `NEXT_PUBLIC_MAPBOX_TOKEN`. Add it to `.env.local` and restart the
          Next.js server.
        </div>
      </div>
    );
  }

  if (hasGeoJsonError) {
    return (
      <div className="flex h-full w-full items-center justify-center bg-muted/40 px-6">
        <div className="max-w-md rounded-lg border bg-card px-5 py-4 text-sm text-card-foreground shadow-sm">
          Unable to load `geo/germany-states.geojson`. Check the file and retry.
        </div>
      </div>
    );
  }

  if (!statesData) {
    return <div className="h-full w-full bg-slate-100" />;
  }

  return (
    <div className="h-full w-full bg-slate-100">
      <Map
        initialViewState={GERMANY_VIEW_STATE}
        mapStyle="mapbox://styles/mapbox/light-v11"
        mapboxAccessToken={mapboxToken}
        style={{ width: "100%", height: "100%" }}
      >
        <Source id="germany-states" type="geojson" data={statesData}>
          <Layer {...bundeslandFillLayer} />
          <Layer {...bundeslandBorderLayer} />
        </Source>
      </Map>
    </div>
  );
}
