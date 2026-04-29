"use client";

import { circle } from "@turf/turf";
import { Layer, Marker, Source } from "react-map-gl/mapbox";
import type { RadiusPin } from "@/types";

interface RadiusCircleProps {
  pin: RadiusPin;
  onDragEnd: (lat: number, lon: number) => void;
}

export function RadiusCircle({ pin, onDragEnd }: RadiusCircleProps) {
  const geojson = circle([pin.lon, pin.lat], pin.radius_km, {
    units: "kilometers",
  });

  return (
    <>
      <Source id="radius-circle" type="geojson" data={geojson}>
        <Layer
          id="radius-fill"
          type="fill"
          paint={{ "fill-color": "#ef4444", "fill-opacity": 0.12 }}
        />
        <Layer
          id="radius-border"
          type="line"
          paint={{ "line-color": "#ef4444", "line-width": 2 }}
        />
      </Source>
      <Marker
        longitude={pin.lon}
        latitude={pin.lat}
        draggable
        onDragEnd={(e) => onDragEnd(e.lngLat.lat, e.lngLat.lng)}
        color="#ef4444"
      />
    </>
  );
}
