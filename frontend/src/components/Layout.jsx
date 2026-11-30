import { useEffect, useState } from "react";
import { NavLink } from "react-router-dom";
import {
  Activity,
  Download,
  FilePlus2,
  FolderKanban,
  LayoutDashboard,
  ShieldAlert,
} from "lucide-react";
import { api } from "../api";

const NAV_ITEMS = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/new", label: "New Curation", icon: FilePlus2 },
  { to: "/records", label: "Records Queue", icon: FolderKanban },
  { to: "/export", label: "Export CSV", icon: Download },
];

export default function Layout({ children }) {
  const [health, setHealth] = useState(null);

  useEffect(() => {
    api.getHealth().then(setHealth).catch(() => setHealth(null));
  }, []);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      {/* Synthetic-only compliance banner */}
      <div className="bg-amber-50 border-b border-amber-200 px-4 py-2 text-xs text-amber-900">
        <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 font-medium">
            <ShieldAlert className="h-4 w-4 text-amber-700 shrink-0" />
            <span>
              <strong>Synthetic Demo Data Only:</strong> Do not dictate, paste, or submit real
              patient data, PHI, or real identifiers.
            </span>
          </div>
          {health && (
            <span className="inline-flex items-center gap-1.5 rounded-md bg-white/80 px-2 py-0.5 border border-amber-200 text-[11px] font-medium text-slate-700">
              Extractor:{" "}
              <strong className="text-clinical-700">
                {health.extraction_mode === "gemini"
                  ? "Gemini API + Rules Fallback"
                  : "Offline Rule-Based"}
              </strong>
            </span>
          )}
        </div>
      </div>

      {/* Primary Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <NavLink to="/" className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-lg bg-clinical-600 text-white flex items-center justify-center shadow-sm">
              <Activity className="h-5 w-5" />
            </div>
            <div>
              <div className="text-sm sm:text-base font-bold text-slate-900 leading-tight">
                Oncology Data Curation Copilot
              </div>
              <div className="text-[11px] text-slate-500">
                Wispr Flow Dictation &rarr; AI-Ready Registry Schema
              </div>
            </div>
          </NavLink>

          <nav className="flex items-center gap-1 sm:gap-2 overflow-x-auto">
            {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end={to === "/"}
                className={({ isActive }) =>
                  `inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors whitespace-nowrap ${
                    isActive
                      ? "bg-clinical-50 text-clinical-700 border border-clinical-100"
                      : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                  }`
                }
              >
                <Icon className="h-4 w-4" />
                <span>{label}</span>
              </NavLink>
            ))}
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {children}
      </main>
    </div>
  );
}
