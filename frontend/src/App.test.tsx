import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("./api/client", () => ({
  apiClient: {
    GET: vi.fn().mockResolvedValue({
      data: { status: "ok", database: "ok" },
      error: undefined,
      response: new Response(),
    }),
  },
}));

import { App } from "./App";

describe("App", () => {
  it("shows health data from the API", async () => {
    render(<App />);

    expect(await screen.findByText("Database")).toBeInTheDocument();
    expect(screen.getAllByText("ok")).toHaveLength(2);
  });
});
