import React, { useEffect, useState } from "react";
import Sidebar from "../components/Sidebar";
import Topbar from "../components/Topbar";
import ReportService from "../services/reports";
import { TrendingUp, BarChart3, Calendar, Loader } from "lucide-react";

export default function Analytics() {
  const user = localStorage.getItem("username") || "Supervisor";
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    setLoading(true);
    try {
      const params = {};
      if (dateFrom) params.date_from = dateFrom;
      if (dateTo) params.date_to = dateTo;

      const data = await ReportService.getAnalytics(params);
      setAnalytics(data);
    } catch (err) {
      console.error("Failed to load analytics", err);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = () => {
    fetchAnalytics();
  };

  if (loading) {
    return (
      <div className="flex bg-[#F9FAFB] h-screen">
        <Sidebar />
        <div className="flex-1 flex items-center justify-center font-black uppercase tracking-widest animate-pulse text-gray-400">
          <Loader className="animate-spin mr-2" size={24} /> Loading Analytics...
        </div>
      </div>
    );
  }

  return (
    <div className="flex bg-[#F9FAFB] h-screen w-full font-sans text-black overflow-hidden">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 h-full relative">
        <Topbar title="Analytics Dashboard" user={user} />
        <main className="flex-1 overflow-y-auto p-4 md:p-10 pb-32">
          <div className="max-w-7xl mx-auto">
            {/* HEADER */}
            <section className="bg-black p-8 rounded-[2.5rem] shadow-2xl text-white mb-8 border-b-4 border-[#FFCC00]">
              <h1 className="text-3xl font-black italic tracking-tighter uppercase text-[#FFCC00]">
                Analytics Dashboard
              </h1>
              <p className="text-gray-400 font-mono text-xs mt-1 uppercase tracking-[0.2em]">
                Team performance metrics and insights
              </p>
            </section>

            {/* DATE FILTERS */}
            <div className="bg-white rounded-[2.5rem] p-6 mb-8 border border-gray-100 flex gap-4 flex-wrap">
              <div className="flex-1 min-w-[200px]">
                <label className="text-xs font-black uppercase tracking-widest text-gray-500 block mb-2">
                  From Date
                </label>
                <input
                  type="date"
                  value={dateFrom}
                  onChange={(e) => setDateFrom(e.target.value)}
                  className="w-full p-3 border border-gray-200 rounded-2xl font-bold"
                />
              </div>
              <div className="flex-1 min-w-[200px]">
                <label className="text-xs font-black uppercase tracking-widest text-gray-500 block mb-2">
                  To Date
                </label>
                <input
                  type="date"
                  value={dateTo}
                  onChange={(e) => setDateTo(e.target.value)}
                  className="w-full p-3 border border-gray-200 rounded-2xl font-bold"
                />
              </div>
              <button
                onClick={handleFilterChange}
                className="self-end bg-[#FFCC00] text-black px-8 py-3 rounded-2xl font-black uppercase hover:bg-white transition-all"
              >
                Apply Filter
              </button>
            </div>

            {/* KEY METRICS */}
            {analytics && (
              <>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
                  {/* Total Reports */}
                  <div className="bg-white rounded-[2.5rem] p-8 border border-gray-100 shadow-sm">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-xs font-black uppercase tracking-widest text-gray-500">
                        Total Reports
                      </h3>
                      <TrendingUp size={20} className="text-[#FFCC00]" />
                    </div>
                    <p className="text-4xl font-black text-black">
                      {analytics.total_reports}
                    </p>
                  </div>

                  {/* Tickets Resolved */}
                  <div className="bg-white rounded-[2.5rem] p-8 border border-gray-100 shadow-sm">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-xs font-black uppercase tracking-widest text-gray-500">
                        Tickets Resolved
                      </h3>
                      <BarChart3 size={20} className="text-emerald-500" />
                    </div>
                    <p className="text-4xl font-black text-emerald-600">
                      {analytics.total_tickets_resolved}
                    </p>
                  </div>

                  {/* Calls Made */}
                  <div className="bg-white rounded-[2.5rem] p-8 border border-gray-100 shadow-sm">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-xs font-black uppercase tracking-widest text-gray-500">
                        Calls Made
                      </h3>
                      <BarChart3 size={20} className="text-blue-500" />
                    </div>
                    <p className="text-4xl font-black text-blue-600">
                      {analytics.total_calls_made}
                    </p>
                  </div>

                  {/* Issues Escalated */}
                  <div className="bg-white rounded-[2.5rem] p-8 border border-gray-100 shadow-sm">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-xs font-black uppercase tracking-widest text-gray-500">
                        Issues Escalated
                      </h3>
                      <BarChart3 size={20} className="text-orange-500" />
                    </div>
                    <p className="text-4xl font-black text-orange-600">
                      {analytics.total_issues_escalated}
                    </p>
                  </div>
                </div>

                {/* BREAKDOWN */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* By Report Type */}
                  <div className="bg-white rounded-[2.5rem] p-8 border border-gray-100 shadow-sm">
                    <h3 className="text-lg font-black uppercase tracking-tighter mb-6">
                      Reports by Type
                    </h3>
                    <div className="space-y-3">
                      {Object.entries(analytics.reports_by_type || {}).map(([type, count]) => (
                        <div key={type} className="flex justify-between items-center">
                          <span className="font-bold capitalize">{type}</span>
                          <div className="flex items-center gap-3">
                            <div className="bg-gray-200 rounded-full h-2 w-24"></div>
                            <span className="font-black text-sm bg-gray-100 px-3 py-1 rounded-full">
                              {count}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* By Shift Type */}
                  <div className="bg-white rounded-[2.5rem] p-8 border border-gray-100 shadow-sm">
                    <h3 className="text-lg font-black uppercase tracking-tighter mb-6">
                      Reports by Shift
                    </h3>
                    <div className="space-y-3">
                      {Object.entries(analytics.reports_by_shift || {}).map(([shift, count]) => (
                        <div key={shift} className="flex justify-between items-center">
                          <span className="font-bold">{shift.replace(/_/g, " ")}</span>
                          <div className="flex items-center gap-3">
                            <div className="bg-gray-200 rounded-full h-2 w-24"></div>
                            <span className="font-black text-sm bg-gray-100 px-3 py-1 rounded-full">
                              {count}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}