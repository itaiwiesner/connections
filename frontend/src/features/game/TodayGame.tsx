import { useState } from "react";
import { GameBoard } from "./GameBoard";
import { lastGuessMessage } from "./useGuessMessages";
import { useGameBoard } from "./useGameBoard";
import { useTodayPuzzle } from "./useTodayPuzzle";
import { useGuessSubmit } from "./useGuessSubmit";
import { StatsScreen } from "../stats/StatsScreen";

export function TodayGame() {
  const todayQuery = useTodayPuzzle();
  const puzzle = todayQuery.data;
  const [submissionMessage, setSubmissionMessage] = useState<string | null>(
    null,
  );

  const allCardIds = puzzle ? puzzle.cards.map((card) => card.id) : [];
  const board = useGameBoard(allCardIds);
  const submitGuess = useGuessSubmit();

  if (todayQuery.isLoading) {
    return <p>Loading...</p>;
  }
  if (todayQuery.error || puzzle === undefined) {
    return <p role="alert">Failed to load the today's puzzle.</p>;
  }

  const message = submissionMessage ?? lastGuessMessage(puzzle.game.guesses);

  const handleSubmit = async () => {
    try {
      await submitGuess(puzzle, board.selected);
      setSubmissionMessage(null);
    } catch (cause) {
      setSubmissionMessage(
        cause instanceof Error ? cause.message : "Guess failed",
      );
    }
  };

  return (
    <>
      <GameBoard
        puzzle={puzzle}
        order={board.order}
        selected={board.selected}
        message={message}
        onToggleCard={board.actions.toggleCard}
        onClearSelection={board.actions.clearSelection}
        onShuffle={board.actions.shuffle}
        onSubmit={handleSubmit}
      />
      {puzzle.game.status !== "playing" ? (
        <StatsScreen puzzleId={puzzle.id} />
      ) : null}
    </>
  );
}
