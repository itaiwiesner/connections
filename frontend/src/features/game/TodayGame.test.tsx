import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("../../api/client", () => ({
  apiClient: {
    GET: vi.fn(),
    POST: vi.fn(),
  },
}));

import type { components } from "../../api/schema";

import { TodayGame } from "./TodayGame";
import { apiClient } from "../../api/client";

const mockedGet = vi.mocked(apiClient.GET);
const mockedPost = vi.mocked(apiClient.POST);

type ApiPuzzleState = components["schemas"]["PuzzleStateResponse"];

const playingPuzzle: ApiPuzzleState = {
  id: 1,
  date: "2026-12-26",
  difficulty: "easy",
  cards: Array.from({ length: 16 }, (_, index) => ({
    id: index + 1,
    text: `Word ${index + 1}`,
  })),
  game: {
    status: "playing",
    mistakes: 0,
    solved_groups: [],
    guesses: [],
    solution: null,
  },
};

const oneAwayPuzzle: ApiPuzzleState = {
  ...playingPuzzle,
  game: {
    status: "playing",
    mistakes: 1,
    solved_groups: [],
    guesses: [{ card_ids: [1, 2, 3, 4], result: "one_away" }],
    solution: null,
  },
};

const lostPuzzle: ApiPuzzleState = {
  ...playingPuzzle,
  game: {
    status: "lost",
    mistakes: 4,
    solved_groups: [],
    guesses: [],
    solution: [
      { color_level: 1, title: "Group 1", card_ids: [1, 2, 3, 4] },
      { color_level: 2, title: "Group 2", card_ids: [5, 6, 7, 8] },
      { color_level: 3, title: "Group 3", card_ids: [9, 10, 11, 12] },
      { color_level: 4, title: "Group 4", card_ids: [13, 14, 15, 16] },
    ],
  },
};

function renderTodayGame() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <TodayGame />
    </QueryClientProvider>,
  );
}

function mockGetWith(puzzle: unknown) {
  mockedGet.mockResolvedValue({
    data: puzzle,
    error: undefined,
    response: new Response(),
  } as Awaited<ReturnType<typeof apiClient.GET>>);
}

describe("TodayGame", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("shows a no-puzzle message when today has no puzzle", async () => {
    mockedGet.mockResolvedValue({
      data: undefined,
      error: { detail: "There is no puzzle for today." },
      response: new Response(null, { status: 404 }),
    } as Awaited<ReturnType<typeof apiClient.GET>>);

    renderTodayGame();

    expect(
      await screen.findByText("There is no puzzle for today."),
    ).toBeInTheDocument();
  });

  it("renders the puzzle's word cards without any group data", async () => {
    mockGetWith(playingPuzzle);

    renderTodayGame();

    expect(await screen.findByText("Word 1")).toBeInTheDocument();
    expect(screen.getByText(/Difficulty:/)).toBeInTheDocument();
    expect(screen.getByText("easy")).toBeInTheDocument();
    expect(screen.queryByText("Group 1")).not.toBeInTheDocument();
  });

  it("toggles selection with the card button and allows deselecting", async () => {
    mockGetWith(playingPuzzle);

    renderTodayGame();
    await screen.findByText("Word 1");

    const first = screen.getByRole("button", { name: "Word 1" });
    expect(first).toHaveAttribute("aria-pressed", "false");
    fireEvent.click(first);
    expect(first).toHaveAttribute("aria-pressed", "true");
    fireEvent.click(first);
    expect(first).toHaveAttribute("aria-pressed", "false");
  });

  it("keeps the selection at four cards and disables submit until then", async () => {
    mockGetWith(playingPuzzle);

    renderTodayGame();
    await screen.findByText("Word 1");

    const submit = screen.getByRole("button", { name: "Submit" });
    expect(submit).toBeDisabled();

    for (const id of [1, 2, 3, 4]) {
      fireEvent.click(screen.getByRole("button", { name: `Word ${id}` }));
    }
    expect(submit).toBeEnabled();
    fireEvent.click(screen.getByRole("button", { name: "Word 5" }));
    expect(
      screen
        .getAllByRole("button", { name: /Word/ })
        .filter((element) => element.getAttribute("aria-pressed") === "true"),
    ).toHaveLength(4);
  });

  it("submits the selected cards and shows the one_away message", async () => {
    let currentPuzzle = playingPuzzle;
    mockedGet.mockImplementation(
      async () =>
        ({
          data: currentPuzzle,
          error: undefined,
          response: new Response(),
        }) as Awaited<ReturnType<typeof apiClient.GET>>,
    );
    mockedPost.mockImplementation(async () => {
      currentPuzzle = oneAwayPuzzle;
      return {
        data: { result: "one_away", puzzle: oneAwayPuzzle },
        error: undefined,
        response: new Response(),
      } as Awaited<ReturnType<typeof apiClient.POST>>;
    });

    renderTodayGame();
    await screen.findByText("Word 1");

    for (const id of [1, 2, 3, 4]) {
      fireEvent.click(screen.getByRole("button", { name: `Word ${id}` }));
    }
    fireEvent.click(screen.getByRole("button", { name: "Submit" }));

    expect(await screen.findByText("One away...")).toBeInTheDocument();
    expect(mockedPost).toHaveBeenCalledWith(
      "/api/puzzles/{puzzle_id}/guesses/",
      {
        params: { path: { puzzle_id: 1 } },
        body: { card_ids: [1, 2, 3, 4] },
      },
    );
  });

  it("shows the API detail when a duplicate guess is rejected", async () => {
    mockGetWith(playingPuzzle);
    mockedPost.mockResolvedValue({
      data: undefined,
      error: { detail: "You already guessed those cards." },
      response: new Response(null, { status: 409 }),
    } as Awaited<ReturnType<typeof apiClient.POST>>);

    renderTodayGame();
    await screen.findByText("Word 1");

    for (const id of [1, 2, 3, 4]) {
      fireEvent.click(screen.getByRole("button", { name: `Word ${id}` }));
    }
    fireEvent.click(screen.getByRole("button", { name: "Submit" }));

    expect(
      await screen.findByText("You already guessed those cards."),
    ).toBeInTheDocument();
  });

  it("reveals all groups when the game is lost", async () => {
    mockGetWith(lostPuzzle);

    renderTodayGame();

    expect(await screen.findByText("Group 1")).toBeInTheDocument();
    expect(screen.getByText("Group 4")).toBeInTheDocument();
    expect(screen.queryByText("Word 1")).not.toBeInTheDocument();
  });
});
