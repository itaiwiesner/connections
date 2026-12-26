import { useState } from "react";
import { GameBoard } from "./GameBoard";
import { lastGuessMessage } from "./useGuessMessages";
import { useGameBoard } from "./useGameBoard";
import { PuzzleLoadError, useTodayPuzzle } from "./useTodayPuzzle";
import { useGuessSubmit } from "./useGuessSubmit";
import { StatsScreen } from "../stats/StatsScreen";
import { ShareResult } from "./ShareResult";

export function TodayGame() {
  const todayQuery = useTodayPuzzle();
  const puzzle = todayQuery.data;
  const [submissionMessage, setSubmissionMessage] = useState<string | null>(
    null,
  );
  const [shakeKey, setShakeKey] = useState(0);

  const allCardIds = puzzle ? puzzle.cards.map((card) => card.id) : [];
  const board = useGameBoard(allCardIds);
  const submitGuess = useGuessSubmit();

  if (todayQuery.isLoading) {
    return <p role="status">Loading puzzle...</p>;
  }
  if (todayQuery.error || puzzle === undefined) {
    const message =
      todayQuery.error instanceof PuzzleLoadError &&
      todayQuery.error.status === 404
        ? todayQuery.error.message
        : "Failed to load today's puzzle.";
    return <p role="alert">{message}</p>;
  }

  const message = submissionMessage ?? lastGuessMessage(puzzle.game.guesses);

  const handleSubmit = async () => {
    try {
      const result = await submitGuess(puzzle, board.selected);
      setSubmissionMessage(null);
      if (result.result !== "correct") {
        setShakeKey((key) => key + 1);
      }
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
        shakeKey={shakeKey}
        onToggleCard={board.actions.toggleCard}
        onClearSelection={board.actions.clearSelection}
        onShuffle={board.actions.shuffle}
        onSubmit={handleSubmit}
      />
      {puzzle.game.status !== "playing" ? (
        <>
          <ShareResult puzzle={puzzle} />
          <StatsScreen puzzleId={puzzle.id} />
        </>
      ) : null}
    </>
  );
}
