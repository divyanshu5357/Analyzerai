import React, { useState, useEffect } from 'react';
import { getAnalytics, getDimensionData } from '../services/api';
import Chart from '../components/Chart';
import { MapPin, Target, BookOpen, Clock, Users } from 'lucide-react';

export default function Analytics({ datasetId }) {
  const [analytics, setAnalytics] = useState(null);
  const [activeTab, setActiveTab] = useState('state');
  const [tabData, setTabData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (datasetId) {
      setLoading(true);
      getAnalytics(datasetId)
        .then(res => {
          setAnalytics(res);
          setTabData(res.state_breakdown || []);
        })
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [datasetId]);

  const loadTab = async (tabName, dimCol) => {
    setActiveTab(tabName);
    setLoading(true);
    try {
      const data = await getDimensionData(datasetId, dimCol, 15);
      setTabData(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: 'state', label: 'Geographic Analysis', icon: MapPin, dim: 'State' },
    { id: 'source', label: 'Source Analysis', icon: Target, dim: 'MainSource' },
    { id: 'program', label: 'Program Analysis', icon: BookOpen, dim: 'ProgramName' },
    { id: 'batch', label: 'Calling Batch', icon: Users, dim: 'Calling Batch' },
    { id: 'campus', label: 'Campus Performance', icon: MapPin, dim: 'Campus Name' },
  ];

  return (
    <div className="space-y-6 pb-12">
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">College Domain Analytics</h2>
        <p className="text-xs text-slate-400">Deep-dive analytical breakdowns across state geographies, acquisition sources, academic programs, and batches.</p>
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-3">
        {tabs.map((t) => {
          const Icon = t.icon;
          const isActive = activeTab === t.id;
          return (
            <button
              key={t.id}
              onClick={() => loadTab(t.id, t.dim)}
              className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold transition ${
                isActive
                  ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30'
                  : 'bg-slate-900 text-slate-400 hover:text-white border border-slate-800'
              }`}
            >
              <Icon className="h-4 w-4" />
              {t.label}
            </button>
          );
        })}
      </div>

      {/* Content Chart + Table Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Chart
          title={`${activeTab.toUpperCase()} Performance Distribution`}
          data={tabData}
          dataKey={tabData?.[0]?.cy_leads ? 'cy_leads' : 'leads'}
          xAxisKey="dimension_value"
          type="bar"
          height={320}
        />

        {/* Table View */}
        <div className="glass-card rounded-2xl p-6 border border-slate-800">
          <h3 className="text-sm font-bold text-slate-200 mb-4">{activeTab.toUpperCase()} Data Breakdown</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 font-bold uppercase text-[10px]">
                  <th className="pb-3">Category</th>
                  <th className="pb-3">Leads / Volume</th>
                  <th className="pb-3">Admissions</th>
                  <th className="pb-3">Conversion %</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono">
                {tabData.map((row, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40">
                    <td className="py-2.5 font-semibold text-slate-200">{row.dimension_value}</td>
                    <td className="py-2.5 text-indigo-400">{(row.leads || row.cy_leads || 0).toLocaleString()}</td>
                    <td className="py-2.5 text-emerald-400">{(row.admissions || row.cy_admission || 0).toLocaleString()}</td>
                    <td className="py-2.5 font-bold text-amber-400">{row.conversion_rate_pct || 0}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
