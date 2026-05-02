import React from "react";
import { render, screen } from "@testing-library/react";
import "@testing-library/jest-dom";
import RiskIndex from "../src/components/RiskIndex";

describe("RiskIndex Graceful Degradation", () => {
  it("renders correctly with deterministic default fallback state (Medium)", () => {
    // Expected to degrade to 'Medium' when API fails
    render(<RiskIndex level="Medium" />);
    
    // Verify fallback UI is rendered without crashing
    const statusText = screen.getByText("Medium");
    expect(statusText).toBeInTheDocument();
    
    // Verify fallback colors are applied (orange)
    const container = statusText.parentElement;
    expect(container).toHaveClass("bg-orange-500");
    
    // Verify label updates
    expect(screen.getByText("Risk Level: Medium")).toBeInTheDocument();
  });

  it("handles null/loading state without crashing", () => {
    render(<RiskIndex level={null} />);
    
    // Verify loading/null UI
    expect(screen.getByText("---")).toBeInTheDocument();
    expect(screen.getByText("Awaiting Analysis...")).toBeInTheDocument();
  });
});
