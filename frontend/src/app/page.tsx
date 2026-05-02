"use client";

import React, { useState } from "react";
import RiskIndex from "@/components/RiskIndex";
import SSEMonitor from "@/components/SSEMonitor";

type Tab = "Command Center" | "Simulation Sandbox" | "Global Operations" | "SME Compliance & ROI";

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState<Tab>("Command Center");
  const [finalRisk, setFinalRisk] = useState<"Low" | "Medium" | "High" | null>(null);
  const [criticalAction, setCriticalAction] = useState<string | null>(null);

  const tabs: Tab[] = [
    "Command Center",
    "Simulation Sandbox",
    "Global Operations",
    "SME Compliance & ROI",
  ];

  const handleStreamComplete = (data: any) => {
    setFinalRisk(data.risk_level);
    setCriticalAction(data.critical_action);
  };

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 font-sans selection:bg-blue-500/30">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-900/50 backdrop-blur-lg sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-green-400 to-emerald-600 flex items-center justify-center shadow-lg shadow-green-500/20">
              <span className="font-bold text-gray-900">B</span>
            </div>
            <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-gray-100 to-gray-400 bg-clip-text text-transparent">
              Biofin Decision Engine
            </h1>
          </div>
          <div className="flex gap-1 bg-gray-800/50 p-1 rounded-xl">
            {tabs.map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                  activeTab === tab
                    ? "bg-gray-700 text-white shadow-sm"
                    : "text-gray-400 hover:text-gray-200 hover:bg-gray-800"
                }`}
              >
                {tab}
              </button>
            ))}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {activeTab === "Command Center" && (
          <div className="transition-opacity duration-500">
            <div className="mb-8">
              <h2 className="text-3xl font-bold text-gray-100">Command Center</h2>
              <p className="text-gray-400 mt-2">Real-time agricultural intelligence and critical actions.</p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Left Column: Risk Index */}
              <div className="lg:col-span-1 space-y-6">
                <RiskIndex level={finalRisk} />
                
                {/* Critical Action Banner */}
                {criticalAction && (
                  <div className={`p-6 rounded-2xl border shadow-lg backdrop-blur-md transition-all duration-500 ${
                    finalRisk === "High" ? "bg-red-950/40 border-red-800/50" : 
                    finalRisk === "Medium" ? "bg-orange-950/40 border-orange-800/50" : 
                    "bg-green-950/40 border-green-800/50"
                  }`}>
                    <h3 className="text-sm font-semibold tracking-wider uppercase mb-2 opacity-80">
                      Recommended Action
                    </h3>
                    <p className="text-lg font-medium text-white">
                      {criticalAction}
                    </p>
                  </div>
                )}
              </div>

              {/* Right Column: SSE Stream */}
              <div className="lg:col-span-2 h-[500px]">
                <SSEMonitor onComplete={handleStreamComplete} />
              </div>
            </div>
          </div>
        )}

        {/* Placeholder for other tabs */}
        {activeTab !== "Command Center" && (
          <div className="flex flex-col items-center justify-center h-96 border border-dashed border-gray-800 rounded-2xl transition-opacity duration-500">
            <h2 className="text-2xl font-semibold text-gray-500">{activeTab}</h2>
            <p className="text-gray-600 mt-2">Under Construction</p>
          </div>
        )}
      </main>
    </div>
  );
}
