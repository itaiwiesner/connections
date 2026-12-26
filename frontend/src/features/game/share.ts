import type { ApiPuzzleState } from "./types";

const GROUP_EMOJI = ["🟨", "🟩", "🟦", "🟪"];

export function buildEmojiGrid(puzzle: ApiPuzzleState): string {
  const solution = puzzle.game.solution ?? [];
  const colorByCardId = new Map<number, number>();
  for (const group of solution) {
    for (const cardId of group.card_ids) {
      colorByCardId.set(cardId, group.color_level);
    }
  }

  const rows = puzzle.game.guesses.map((guess) =>
    guess.card_ids
      .map((cardId) => {
        const level = colorByCardId.get(cardId);
        return level ? GROUP_EMOJI[level - 1] : "⬜";
      })
      .join(""),
  );

  return [`Connections ${puzzle.date}`, ...rows].join("\n");
}
