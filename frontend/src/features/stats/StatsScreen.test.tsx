import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("../../api/client", () => ({
  apiClient: {
    GET: vi.fn(),
  },
}));

import { StatsScreen } from "./StatsScreen";
import { apiClient } from "../../api/client";

const mockedGet = vi.mocked(apiClient.GET);

const puzzleStats = {
  puzzle: { id: 1, date: "2026-12-26", difficulty: "easy" },
  players: 4,
  wins: 2,
  losses: 2,
  win_rate: 0.5,
  guess_counts: { "4": 1, "5": 1 },
  wins_per_guess_count: { "4": 1, "5": 1 },
};

const myStats = {
  played: 3,
  won: 2,
  win_rate: 0.6666666666666666,
  current_streak: 2,
  best_streak: 2,
  wins_per_guess_count: { "4": 1, "5": 1 },
};

describe("StatsScreen", () => {
  it("shows the puzzle and player statistics", async () => {
    mockedGet.mockImplementation(async (url: string) => {
      if (url === "/api/me/stats/") {
        return {
          data: myStats,
          error: undefined,
          response: new Response(),
        } as Awaited<ReturnType<typeof apiClient.GET>>;
      }
      return {
        data: puzzleStats,
        error: undefined,
        response: new Response(),
      } as Awaited<ReturnType<typeof apiClient.GET>>;
    });

    const queryClient = new QueryClient();
    render(
      <QueryClientProvider client={queryClient}>
        <StatsScreen puzzleId={1} />
      </QueryClientProvider>,
    );

    expect(await screen.findByText("Players: 4")).toBeInTheDocument();
    expect(screen.getByText("Win rate: 0.5")).toBeInTheDocument();
    expect(screen.getByText("4 guesses: 1 solved")).toBeInTheDocument();
    expect(screen.getByText("Played: 3")).toBeInTheDocument();
    expect(screen.getByText("Current streak: 2")).toBeInTheDocument();
  });
});
