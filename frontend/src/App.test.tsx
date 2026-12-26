import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("./api/client", () => ({
  apiClient: {
    GET: vi.fn(),
  },
}));

import { App } from "./App";
import { apiClient } from "./api/client";

const mockedGet = vi.mocked(apiClient.GET);

describe("App", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("shows health data from the API", async () => {
    mockedGet.mockResolvedValue({
      data: { status: "ok", database: "ok" },
      error: undefined,
      response: new Response(),
    } as Awaited<ReturnType<typeof apiClient.GET>>);

    render(<App />);

    expect(await screen.findByText("Database")).toBeInTheDocument();
    expect(screen.getAllByText("ok")).toHaveLength(2);
  });

  it("shows unhealthy status returned by the API", async () => {
    mockedGet.mockResolvedValue({
      data: undefined,
      error: { status: "error", database: "error" },
      response: new Response(null, { status: 503 }),
    } as Awaited<ReturnType<typeof apiClient.GET>>);

    render(<App />);

    expect(await screen.findByText("Database")).toBeInTheDocument();
    expect(screen.getAllByText("error")).toHaveLength(2);
  });

  it("shows an error when the request fails", async () => {
    mockedGet.mockRejectedValue(new Error("network down"));

    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent("network down");
  });
});
