"use client";

import { circle } from "@turf/turf";
import { Layer, Marker, Source } from "react-map-gl/mapbox";
import type { RadiusPin } from "@/types";

interface RadiusCircleProps {
  pin: RadiusPin;
  onDragEnd: (lat: number, lon: number) => void;
  color?: string;
}

export function RadiusCircle({ pin, onDragEnd, color = "#ef4444" }: RadiusCircleProps) {
  const geojson = circle([pin.lon, pin.lat], pin.radius_km, {
    units: "kilometers",
  });

  const sourceId = color === "#ef4444" ? "radius-circle" : "comparison-radius-circle";
  const fillId = color === "#ef4444" ? "radius-fill" : "comparison-radius-fill";
  const borderId = color === "#ef4444" ? "radius-border" : "comparison-radius-border";

  return (
    <>
      <Source id={sourceId} type="geojson" data={geojson}>
        <Layer
          id={fillId}
          type="fill"
          paint={{ "fill-color": color, "fill-opacity": 0.12 }}
        />
        <Layer
          id={borderId}
          type="line"
          paint={{ "line-color": color, "line-width": 2 }}
        />
      </Source>
      <Marker
        longitude={pin.lon}
        latitude={pin.lat}
        draggable
        onDragEnd={(e) => onDragEnd(e.lngLat.lat, e.lngLat.lng)}
        color={color}
      />
    </>
  );
}
