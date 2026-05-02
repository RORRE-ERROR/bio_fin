"use client";

import React from "react";

type RiskLevel = "Low" | "Medium" | "High";

export default function RiskIndex({ level }: { level: RiskLevel | null }) {
  const getColor = () => {
    switch (level) {
      case "Low":
        return "bg-green-500 shadow-green-500/50";
      case "Medium":
        return "bg-orange-500 shadow-orange-500/50";
      case "High":
        return "bg-red-600 shadow-red-600/50 animate-pulse";
      default:
        return "bg-gray-700 shadow-gray-700/50";
    }
  };

  const getLabel = () => {
    if (!level) return "Awaiting Analysis...";
    return `Risk Level: ${level}`;
  };

  return (
    <div className="flex flex-col items-center justify-center p-6 bg-gray-800/40 backdrop-blur-md rounded-2xl border border-gray-700 shadow-lg">
      <h3 className="text-gray-400 font-semibold mb-4 tracking-wider uppercase text-sm">
        System Status
      </h3>
      <div
        className={`w-32 h-32 rounded-full flex items-center justify-center shadow-[0_0_30px_rgba(0,0,0,0.5)] transition-all duration-500 ${getColor()}`}
      >
        <span className="text-white font-bold text-xl">{level || "---"}</span>
      </div>
      <p className="mt-6 text-gray-200 font-medium text-lg">{getLabel()}</p>
    </div>
  );
}
