import { useState } from "react";
import { GameBoard } from "./GameBoard";
import { lastGuessMessage } from "./useGuessMessages";
import { useGameBoard } from "./useGameBoard";
import { PuzzleLoadError, useTodayPuzzle } from "./useTodayPuzzle";
import { useGuessSubmit } from "./useGuessSubmit";
import { StatsScreen } from "../stats/StatsScreen";
import { ShareResult } from "./ShareResult";

type Feedback = "idle" | "submitting" | "shake" | "correct";

export function TodayGame() {
  const todayQuery = useTodayPuzzle();
  const puzzle = todayQuery.data;
  const [submissionMessage, setSubmissionMessage] = useState<string | null>(
    null,
  );
  const [feedback, setFeedback] = useState<Feedback>("idle");

  const allCardIds = puzzle ? puzzle.cards.map((card) => card.id) : [];
  const board = useGameBoard(allCardIds);
  const submitGuess = useGuessSubmit();

  if (todayQuery.isLoading) {
    return (
      <main
        style={{
          maxWidth: "40rem",
          margin: "0 auto",
          padding: "1rem",
          fontFamily: "system-ui, sans-serif",
        }}
      >
        <h1>Connections</h1>
        <p role="status">Loading puzzle...</p>
      </main>
    );
  }
  if (todayQuery.error || puzzle === undefined) {
    const message =
      todayQuery.error instanceof PuzzleLoadError &&
      todayQuery.error.status === 404
        ? todayQuery.error.message
        : "Failed to load today's puzzle.";
    return (
      <main
        style={{
          maxWidth: "40rem",
          margin: "0 auto",
          padding: "1rem",
          fontFamily: "system-ui, sans-serif",
        }}
      >
        <h1>Connections</h1>
        <p role="alert">{message}</p>
      </main>
    );
  }

  const message = submissionMessage ?? lastGuessMessage(puzzle.game.guesses);

  const handleSubmit = async () => {
    setFeedback("submitting");
    await new Promise((resolve) => window.setTimeout(resolve, 180));
    try {
      const result = await submitGuess(puzzle, board.selected);
      setSubmissionMessage(null);
      if (result.result === "correct") {
        setFeedback("correct");
        board.actions.clearSelection();
      } else {
        setFeedback("shake");
      }
      window.setTimeout(() => setFeedback("idle"), 450);
    } catch (cause) {
      setFeedback("idle");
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
        feedback={feedback}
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
