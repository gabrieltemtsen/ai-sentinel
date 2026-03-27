"use client";
import { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { AlertTriangle, Shield, Activity, TrendingDown, Zap, FileText, RefreshCw } from "lucide-react";
import axios from "axios";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

const PipelineMap = dynamic(() => import("@/components/PipelineMap"), { ssr: false });

function StatCard({ label, value, icon: Icon, color }: any) {
  return (
    <div className="bg-slate-800/70 border border-slate-700 rounded-2xl p-4 flex items-center gap-4">
      <div className={`w-11 h-11 rounded-xl flex items-center justify-center ${color}`}>
        <Icon className="w-5 h-5 text-white" />
      </div>
      <div>
        <p className="text-2xl font-extrabold text-white">{value}</p>
        <p className="text-slate-400 text-xs">{label}</p>
      </div>
    </div>
  );
}

const RISK_COLOR: Record<string, string> = {
  low: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
  medium: "bg-yellow-500/20 text-yellow-400 border-yellow-500/30",
  high: "bg-orange-500/20 text-orange-400 border-orange-500/30",
  critical: "bg-red-500/20 text-red-400 border-red-500/30",
};

const TYPE_ICON: Record<string, string> = {
  theft: "🪛",
  leak: "💧",
  sabotage: "💥",
  pressure_drop: "📉",
  sensor_fault: "⚠️",
};

export default function SentinelDashboard() {
  const [stats, setStats] = useState<any>(null);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [segments, setSegments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [lastRefresh, setLastRefresh] = useState(new Date());

  const fetchData = async () => {
    try {
      const [s, a, seg] = await Promise.all([
        axios.get(`${API}/dashboard/stats`),
        axios.get(`${API}/alerts?limit=10`),
        axios.get(`${API}/segments`),
      ]);
      setStats(s.data);
      setAlerts(a.data);
      setSegments(seg.data);
      setLastRefresh(new Date());
    } catch (e) {
      console.error("API error", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000); // refresh every 30s
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-[#0a0f1e] text-white">
      {/* Header */}
      <header className="border-b border-slate-800 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-red-600 flex items-center justify-center">
            <Shield className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-white font-extrabold text-lg leading-none">AI Sentinel</h1>
            <p className="text-slate-500 text-xs">Intelligent Pipeline Defense & Integrity Network</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <span className="text-slate-500 text-xs">Last updated: {lastRefresh.toLocaleTimeString()}</span>
          <button
            onClick={fetchData}
            className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition-colors"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-semibold">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
            LIVE MONITORING
          </div>
        </div>
      </header>

      <div className="p-6 space-y-6">
        {/* Stats */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard label="Pipeline Segments" value={stats?.total_segments ?? "—"} icon={Activity} color="bg-indigo-600" />
          <StatCard label="Active Alerts" value={stats?.active_alerts ?? "—"} icon={AlertTriangle} color="bg-red-600" />
          <StatCard label="Est. Loss (BPD)" value={stats?.estimated_loss_bpd?.toLocaleString() ?? "—"} icon={TrendingDown} color="bg-orange-600" />
          <StatCard label="ML Detections Today" value={stats?.ml_detections_today ?? "—"} icon={Zap} color="bg-violet-600" />
        </div>

        {/* Map + Alerts side by side */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Pipeline Map */}
          <div className="lg:col-span-2 bg-slate-800/50 border border-slate-700 rounded-2xl overflow-hidden" style={{ height: 480 }}>
            <div className="px-4 py-3 border-b border-slate-700 flex items-center gap-2">
              <span className="text-white font-bold text-sm">Pipeline Risk Map — Niger Delta</span>
              <span className="text-slate-500 text-xs ml-auto">🟢 Low &nbsp; 🟡 Medium &nbsp; 🔴 High &nbsp; 🚨 Critical</span>
            </div>
            <PipelineMap segments={segments} />
          </div>

          {/* Alert Feed */}
          <div className="bg-slate-800/50 border border-slate-700 rounded-2xl flex flex-col" style={{ height: 480 }}>
            <div className="px-4 py-3 border-b border-slate-700">
              <span className="text-white font-bold text-sm">🚨 Active Alerts</span>
            </div>
            <div className="flex-1 overflow-y-auto divide-y divide-slate-700/50">
              {loading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <div key={i} className="p-3 space-y-2 animate-pulse">
                    <div className="h-3 bg-slate-700 rounded w-3/4" />
                    <div className="h-2 bg-slate-700 rounded w-1/2" />
                  </div>
                ))
              ) : alerts.length === 0 ? (
                <div className="p-6 text-center text-slate-500 text-sm">No active alerts</div>
              ) : (
                alerts.map((alert) => (
                  <div key={alert.id} className="p-3 hover:bg-slate-700/30 transition-colors cursor-pointer">
                    <div className="flex items-start gap-2 mb-1">
                      <span className="text-base">{TYPE_ICON[alert.anomaly_type] || "⚡"}</span>
                      <div className="flex-1 min-w-0">
                        <p className="text-white text-xs font-semibold truncate">{alert.segment_name}</p>
                        <p className="text-slate-400 text-xs truncate">{alert.description}</p>
                      </div>
                      <span className={`shrink-0 text-xs px-2 py-0.5 rounded-full border font-semibold ${RISK_COLOR[alert.risk_level] || ""}`}>
                        {alert.risk_level.toUpperCase()}
                      </span>
                    </div>
                    <div className="flex items-center justify-between mt-1">
                      <span className="text-slate-500 text-xs">{alert.id}</span>
                      <span className="text-slate-500 text-xs">{new Date(alert.created_at).toLocaleTimeString()}</span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Segment Analysis Table */}
        <div className="bg-slate-800/50 border border-slate-700 rounded-2xl">
          <div className="px-5 py-4 border-b border-slate-700 flex items-center justify-between">
            <span className="text-white font-bold text-sm">Pipeline Segments — Risk Overview</span>
            <span className="text-slate-500 text-xs">Click a segment to run live analysis</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-700">
                  {["Code", "Name", "Length (km)", "Risk Level", "Risk Score", "Action"].map((h) => (
                    <th key={h} className="px-4 py-3 text-left text-slate-400 text-xs font-semibold">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700/50">
                {loading
                  ? Array.from({ length: 5 }).map((_, i) => (
                    <tr key={i}>
                      {Array.from({ length: 6 }).map((__, j) => (
                        <td key={j} className="px-4 py-3">
                          <div className="h-3 bg-slate-700 rounded animate-pulse w-20" />
                        </td>
                      ))}
                    </tr>
                  ))
                  : segments.map((seg) => (
                    <tr key={seg.id} className="hover:bg-slate-700/30 transition-colors">
                      <td className="px-4 py-3 font-mono text-indigo-400 text-xs">{seg.code}</td>
                      <td className="px-4 py-3 text-white text-xs font-medium">{seg.name}</td>
                      <td className="px-4 py-3 text-slate-300 text-xs">{seg.length_km}</td>
                      <td className="px-4 py-3">
                        <span className={`text-xs px-2 py-0.5 rounded-full border font-semibold ${RISK_COLOR[seg.risk_level] || ""}`}>
                          {seg.risk_level.toUpperCase()}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <div className="flex-1 bg-slate-700 rounded-full h-1.5 w-24">
                            <div
                              className={`h-1.5 rounded-full ${seg.risk_level === "critical" ? "bg-red-500" : seg.risk_level === "high" ? "bg-orange-500" : seg.risk_level === "medium" ? "bg-yellow-500" : "bg-emerald-500"}`}
                              style={{ width: `${(seg.risk_score * 100).toFixed(0)}%` }}
                            />
                          </div>
                          <span className="text-slate-400 text-xs">{(seg.risk_score * 100).toFixed(0)}%</span>
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        <button
                          onClick={async () => {
                            const res = await axios.get(`${API}/analyze/${seg.code}/live`);
                            alert(`${seg.code} Analysis:\n${res.data.description}\n\nAction: ${res.data.recommended_action}`);
                          }}
                          className="text-xs px-3 py-1 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white transition-colors"
                        >
                          Analyze
                        </button>
                      </td>
                    </tr>
                  ))
                }
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
