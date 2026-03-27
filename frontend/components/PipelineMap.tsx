"use client";
import { useEffect, useRef } from "react";
import "leaflet/dist/leaflet.css";

const RISK_COLORS: Record<string, string> = {
  low: "#10b981",
  medium: "#eab308",
  high: "#f97316",
  critical: "#ef4444",
};

interface Segment {
  code: string;
  name: string;
  lat_start: number;
  lon_start: number;
  lat_end: number;
  lon_end: number;
  risk_level: string;
  risk_score: number;
}

export default function PipelineMap({ segments }: { segments: Segment[] }) {
  const mapRef = useRef<any>(null);
  const mapInstanceRef = useRef<any>(null);

  useEffect(() => {
    if (typeof window === "undefined") return;

    const L = require("leaflet");

    if (mapInstanceRef.current) {
      mapInstanceRef.current.remove();
      mapInstanceRef.current = null;
    }

    const map = L.map(mapRef.current, {
      center: [4.8, 6.5],
      zoom: 8,
      zoomControl: true,
    });

    mapInstanceRef.current = map;

    L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
      attribution: '&copy; <a href="https://carto.com/">CARTO</a>',
    }).addTo(map);

    if (segments.length > 0) {
      segments.forEach((seg) => {
        const color = RISK_COLORS[seg.risk_level] || "#6366f1";
        const weight = seg.risk_level === "critical" ? 5 : seg.risk_level === "high" ? 4 : 3;

        const polyline = L.polyline(
          [[seg.lat_start, seg.lon_start], [seg.lat_end, seg.lon_end]],
          { color, weight, opacity: 0.9, className: seg.risk_level === "critical" ? "animate-pulse" : "" }
        ).addTo(map);

        const midLat = (seg.lat_start + seg.lat_end) / 2;
        const midLon = (seg.lon_start + seg.lon_end) / 2;

        const markerHtml = `<div style="background:${color};width:12px;height:12px;border-radius:50%;border:2px solid white;box-shadow:0 0 8px ${color}"></div>`;
        L.marker([midLat, midLon], {
          icon: L.divIcon({ html: markerHtml, className: "", iconSize: [12, 12], iconAnchor: [6, 6] }),
        })
          .addTo(map)
          .bindPopup(
            `<div style="font-family:sans-serif;min-width:200px;">
              <strong style="color:#1e293b">${seg.name}</strong><br/>
              <span style="color:#64748b">Code: ${seg.code}</span><br/>
              <span style="font-weight:bold;color:${color}">Risk: ${seg.risk_level.toUpperCase()} (${(seg.risk_score * 100).toFixed(0)}%)</span>
            </div>`
          );
      });
    }

    return () => {
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, [segments]);

  return <div ref={mapRef} style={{ width: "100%", height: "100%", background: "#0a0f1e" }} />;
}
