import React, { useState, useEffect } from 'react';
import { Search, ChevronLeft, ChevronRight, Download, Filter, RefreshCw } from 'lucide-react';
import { getDataTable } from '../services/api';

export default function DataTable({ datasetId }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);
  const [search, setSearch] = useState('');
  const [filterCol, setFilterCol] = useState('');
  const [filterVal, setFilterVal] = useState('');

  const fetchTable = async () => {
    setLoading(true);
    try {
      const result = await getDataTable(datasetId, page, pageSize, search, filterCol, filterVal);
      setData(result);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (datasetId) {
      fetchTable();
    }
  }, [datasetId, page, pageSize, filterCol, filterVal]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchTable();
  };

  const exportCSV = () => {
    if (!data || !data.rows || data.rows.length === 0) return;
    const headers = Object.keys(data.rows[0]);
    const csvRows = [headers.join(',')];
    data.rows.forEach(row => {
      const values = headers.map(h => `"${String(row[h] || '').replace(/"/g, '""')}"`);
      csvRows.push(values.join(','));
    });
    const blob = new Blob([csvRows.join('\n')], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `cleaned_filtered_export_${datasetId}.csv`;
    a.click();
  };

  return (
    <div className="glass-card rounded-2xl p-6 border border-slate-800">
      {/* Controls Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
        <form onSubmit={handleSearchSubmit} className="relative flex-1 min-w-[260px]">
          <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search across columns (e.g. Punjab, MBA, Website)..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-slate-900/80 border border-slate-700/80 rounded-xl pl-10 pr-4 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition"
          />
        </form>

        <div className="flex items-center gap-3">
          {/* Column Filter Selector */}
          {data && data.columns && (
            <div className="flex items-center gap-2">
              <select
                value={filterCol}
                onChange={(e) => { setFilterCol(e.target.value); setPage(1); }}
                className="bg-slate-900/80 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-300 focus:outline-none focus:border-indigo-500"
              >
                <option value="">Filter Column...</option>
                {data.columns.map(col => (
                  <option key={col} value={col}>{col}</option>
                ))}
              </select>
              {filterCol && (
                <input
                  type="text"
                  placeholder="Value..."
                  value={filterVal}
                  onChange={(e) => setFilterVal(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && fetchTable()}
                  className="bg-slate-900/80 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-white placeholder-slate-500 focus:outline-none"
                />
              )}
            </div>
          )}

          <button
            onClick={exportCSV}
            className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 border border-slate-700 transition"
          >
            <Download className="h-3.5 w-3.5 text-indigo-400" />
            Export CSV
          </button>
        </div>
      </div>

      {/* Grid Table */}
      <div className="overflow-x-auto rounded-xl border border-slate-800/80">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-slate-900/90 border-b border-slate-800 text-[11px] font-bold text-slate-400 uppercase tracking-wider">
              {data && data.columns ? (
                data.columns.map((col) => (
                  <th key={col} className="px-4 py-3 whitespace-nowrap">{col}</th>
                ))
              ) : (
                <th className="px-4 py-3">Loading Columns...</th>
              )}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-xs text-slate-300 font-mono">
            {loading ? (
              <tr>
                <td colSpan={data?.columns?.length || 1} className="py-12 text-center text-slate-500">
                  <RefreshCw className="h-6 w-6 animate-spin mx-auto mb-2 text-indigo-400" />
                  Loading clean data records...
                </td>
              </tr>
            ) : data && data.rows && data.rows.length > 0 ? (
              data.rows.map((row, idx) => (
                <tr key={idx} className="hover:bg-slate-800/40 transition">
                  {data.columns.map((col) => (
                    <td key={col} className="px-4 py-2.5 whitespace-nowrap max-w-[200px] truncate">
                      {row[col] !== null && row[col] !== undefined ? String(row[col]) : <span className="text-slate-600 italic">null</span>}
                    </td>
                  ))}
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={data?.columns?.length || 1} className="py-8 text-center text-slate-500">
                  No matching records found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Footer */}
      {data && (
        <div className="flex items-center justify-between mt-4 text-xs text-slate-400">
          <div>
            Showing <span className="font-semibold text-white">{((page - 1) * pageSize) + 1}</span> to{' '}
            <span className="font-semibold text-white">{Math.min(page * pageSize, data.total_count)}</span> of{' '}
            <span className="font-semibold text-indigo-400">{data.total_count?.toLocaleString()}</span> records
          </div>

          <div className="flex items-center gap-2">
            <button
              disabled={page <= 1}
              onClick={() => setPage(p => p - 1)}
              className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-40 disabled:cursor-not-allowed border border-slate-700"
            >
              <ChevronLeft className="h-4 w-4" />
            </button>
            <span className="px-3 py-1 font-semibold text-slate-200 bg-slate-900 rounded-lg border border-slate-800">
              Page {page} of {data.total_pages || 1}
            </span>
            <button
              disabled={page >= data.total_pages}
              onClick={() => setPage(p => p + 1)}
              className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-40 disabled:cursor-not-allowed border border-slate-700"
            >
              <ChevronRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
