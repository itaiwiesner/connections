import { describe, expect, it } from "vitest";
import { buildEmojiGrid } from "./share";
import type { ApiPuzzleState } from "./types";

const finishedPuzzle: ApiPuzzleState = {
  id: 1,
  date: "2026-12-26",
  difficulty: "easy",
  cards: Array.from({ length: 16 }, (_, index) => ({
    id: index + 1,
    text: `W${index + 1}`,
  })),
  game: {
    status: "won",
    mistakes: 1,
    solved_groups: [
      { color_level: 1, title: "A", card_ids: [1, 2, 3, 4] },
      { color_level: 2, title: "B", card_ids: [5, 6, 7, 8] },
      { color_level: 3, title: "C", card_ids: [9, 10, 11, 12] },
      { color_level: 4, title: "D", card_ids: [13, 14, 15, 16] },
    ],
    guesses: [
      { card_ids: [1, 2, 3, 5], result: "one_away" },
      { card_ids: [1, 2, 3, 4], result: "correct" },
      { card_ids: [5, 6, 7, 8], result: "correct" },
      { card_ids: [9, 10, 11, 12], result: "correct" },
      { card_ids: [13, 14, 15, 16], result: "correct" },
    ],
    solution: [
      { color_level: 1, title: "A", card_ids: [1, 2, 3, 4] },
      { color_level: 2, title: "B", card_ids: [5, 6, 7, 8] },
      { color_level: 3, title: "C", card_ids: [9, 10, 11, 12] },
      { color_level: 4, title: "D", card_ids: [13, 14, 15, 16] },
    ],
  },
};

describe("buildEmojiGrid", () => {
  it("builds a grid from guesses using solution colors", () => {
    expect(buildEmojiGrid(finishedPuzzle)).toBe(
      [
        "Connections 2026-12-26",
        "🟨🟨🟨🟩",
        "🟨🟨🟨🟨",
        "🟩🟩🟩🟩",
        "🟦🟦🟦🟦",
        "🟪🟪🟪🟪",
      ].join("\n"),
    );
  });
});
