import React, { useContext, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { AuthContext } from "../context/AuthContext";
import Sidebar from "../components/Sidebar"; // Adjust paths to match your folder structure
import Topbar from "../components/Topbar";
import CreateReport from "../components/CreateReportForm";
import CreateReportForm from "../components/CreateReportForm"; // Your existing form component

export default function ReportPage() {
  const navigate = useNavigate();
  const { userType, loading } = useContext(AuthContext);

  // Security Check: Block Supervisors from accessing this page manually
  useEffect(() => {
    if (!loading && userType === "supervisor") {
      console.warn("🔒 ACCESS DENIED: Supervisors cannot create reports.");
      navigate("/dashboard");
    }
  }, [userType, loading, navigate]);

  // Show a blank layout or spinner while authentication state initializes
  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="h-8 w-8 border-4 border-black border-t-[#FFCC00] rounded-full animate-spin"></div>
      </div>
    );
  }

  // Double-check prevention rule before rendering the visual DOM tree
  if (userType === "supervisor") return null;

  return (
    <div className="flex bg-gray-50 min-h-screen font-sans">
      {/* 1. Global Navigation Sidebar */}
      <Sidebar />

      {/* 2. Main Content Window Wrapper */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Operational Status Header */}
        <Topbar title="Operations / New Report" />

        {/* 3. Main Scrollable Container Box */}
        <main className="flex-1 p-8 overflow-y-auto max-w-5xl w-full mx-auto">
          {/* Section Description Card banner */}
          <div className="mb-8 bg-black text-white p-8 rounded-[2rem] shadow-xl border border-gray-900 relative overflow-hidden">
            <div className="absolute top-[-20%] right-[-5%] w-48 h-48 bg-[#FFCC00] opacity-10 rounded-full blur-3xl"></div>
            <p className="text-[9px] font-black text-[#FFCC00] tracking-[0.4em] uppercase mb-1">
              Personnel Submission Node
            </p>
            <h2 className="text-2xl font-black italic uppercase tracking-tighter">
              Create Operations <span className="text-[#FFCC00]">Report</span>
            </h2>
            <p className="text-xs font-medium text-gray-400 mt-2 max-w-xl">
              Fill out the support metrics payload interface details accurately below. Submissions are cryptographically signed and logged onto the Onafriq CS core ledger.
            </p>
          </div>

          {/* 4. Embedded Component Core Form */}
          <div className="bg-white rounded-[2.5rem] shadow-sm border border-gray-100 p-8 md:p-10">
            <CreateReport />
          </div>
        </main>
      </div>
    </div>
  );
}
