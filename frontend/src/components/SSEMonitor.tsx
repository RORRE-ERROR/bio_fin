"use client";

import React, { useEffect, useState } from "react";

interface SSEEvent {
  stage: string;
  status: string;
  detail?: string;
  risk_level?: "Low" | "Medium" | "High";
  critical_action?: string;
}

export default function SSEMonitor({ onComplete }: { onComplete: (data: SSEEvent) => void }) {
  const [logs, setLogs] = useState<SSEEvent[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);

  const startStream = () => {
    setIsStreaming(true);
    setLogs([]);
    const eventSource = new EventSource("http://127.0.0.1:8000/telemetry/stream-analysis");

    eventSource.onmessage = (event) => {
      const data: SSEEvent = JSON.parse(event.data);
      setLogs((prev) => [...prev, data]);
      
      if (data.stage === "Final") {
        eventSource.close();
        setIsStreaming(false);
        onComplete(data);
      }
    };

    eventSource.onerror = (error) => {
      console.error("SSE Error:", error);
      eventSource.close();
      setIsStreaming(false);
    };
  };

  return (
    <div className="flex flex-col p-6 bg-gray-800/40 backdrop-blur-md rounded-2xl border border-gray-700 shadow-lg h-full">
      <div className="flex justify-between items-center mb-6">
        <h3 className="text-gray-400 font-semibold tracking-wider uppercase text-sm">
          Live Analysis Stream
        </h3>
        <button
          onClick={startStream}
          disabled={isStreaming}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-500 disabled:bg-gray-600 transition-colors rounded-lg text-white font-medium text-sm"
        >
          {isStreaming ? "Streaming..." : "Trigger Analysis"}
        </button>
      </div>

      <div className="flex-1 overflow-y-auto space-y-3 pr-2 custom-scrollbar">
        {logs.length === 0 && (
          <p className="text-gray-500 italic text-center mt-10">Waiting for stream...</p>
        )}
        {logs.map((log, idx) => (
          <div key={idx} className="flex items-start gap-3 p-3 bg-gray-900/50 rounded-lg border border-gray-700/50 transition-all duration-300">
            <div className="mt-1">
              {log.status === "In Progress" ? (
                <div className="w-2 h-2 rounded-full bg-yellow-400 animate-pulse" />
              ) : (
                <div className="w-2 h-2 rounded-full bg-green-400" />
              )}
            </div>
            <div>
              <p className="text-sm font-semibold text-gray-200">
                {log.stage} <span className="text-xs text-gray-500 font-normal ml-2">[{log.status}]</span>
              </p>
              <p className="text-xs text-gray-400 mt-1">{log.detail}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
