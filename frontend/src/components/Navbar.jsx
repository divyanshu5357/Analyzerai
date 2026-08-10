import React from 'react';
import { LayoutDashboard, FileSpreadsheet, Sparkles, Database, BarChart3, GitCompare, Brain, Upload } from 'lucide-react';

export default function Navbar({ activePage, setActivePage, datasetMeta, onNewUpload }) {
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'profile', label: 'Data Profile', icon: FileSpreadsheet },
    { id: 'cleandata', label: 'Clean Data', icon: Database },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
    { id: 'comparisons', label: 'Comparisons', icon: GitCompare },
    { id: 'ml', label: 'ML Intelligence', icon: Brain },
  ];

  return (
    <nav className="glass-panel sticky top-0 z-40 border-b border-slate-800/80 px-6 py-3.5">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        {/* Brand Title */}
        <div className="flex items-center gap-3 cursor-pointer" onClick={() => setActivePage('dashboard')}>
          <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-indigo-600 via-indigo-500 to-purple-500 p-0.5 shadow-lg shadow-indigo-500/30 flex items-center justify-center">
            <div className="h-full w-full bg-[#0b0f19] rounded-[10px] flex items-center justify-center">
              <Sparkles className="h-5 w-5 text-indigo-400 animate-pulse" />
            </div>
          </div>
          <div>
            <h1 className="text-lg font-bold gradient-text leading-tight">College Data Intelligence</h1>
            <p className="text-xs text-slate-400 font-medium">Automated Analytics & ML Platform</p>
          </div>
        </div>

        {/* Navigation Tabs */}
        {datasetMeta && (
          <div className="flex items-center gap-1 bg-slate-900/80 p-1 rounded-xl border border-slate-800">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activePage === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActivePage(item.id)}
                  className={`flex items-center gap-2 px-3.5 py-2 rounded-lg text-xs font-semibold transition-all duration-200 ${
                    isActive
                      ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  {item.label}
                </button>
              );
            })}
          </div>
        )}

        {/* Dataset Meta Pill & Upload New */}
        <div className="flex items-center gap-3">
          {datasetMeta ? (
            <div className="flex items-center gap-2 text-xs bg-slate-800/60 border border-slate-700/60 px-3 py-1.5 rounded-lg text-slate-300">
              <span className="h-2 w-2 rounded-full bg-emerald-400 animate-ping" />
              <span className="font-semibold text-slate-200 truncate max-w-[140px]">{datasetMeta.filename}</span>
              <span className="text-slate-500">•</span>
              <span className="text-indigo-400 font-mono">{datasetMeta.row_count?.toLocaleString()} rows</span>
            </div>
          ) : null}

          <button
            onClick={onNewUpload}
            className="flex items-center gap-2 px-3.5 py-2 rounded-lg text-xs font-semibold bg-gradient-to-r from-indigo-500 to-purple-600 text-white hover:opacity-95 transition shadow-lg shadow-indigo-500/20"
          >
            <Upload className="h-3.5 w-3.5" />
            {datasetMeta ? 'Change Dataset' : 'Upload Data'}
          </button>
        </div>
      </div>
    </nav>
  );
}
