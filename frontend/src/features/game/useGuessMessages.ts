import type { ApiGuess } from "./types";

export function lastGuessMessage(guesses: ApiGuess[]): string | null {
  const last = guesses[guesses.length - 1];
  if (last === undefined) {
    return null;
  }
  switch (last.result) {
    case "correct":
      return null;
    case "one_away":
      return "One away...";
    case "incorrect":
      return "Incorrect";
  }
}
