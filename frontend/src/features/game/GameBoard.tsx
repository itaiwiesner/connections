import styles from "./GameBoard.module.css";
import type { ApiPuzzleState, Feedback } from "./types";
import { CardGrid } from "./components/CardGrid";
import { GameControls } from "./components/GameControls";
import { MistakesRemaining } from "./components/MistakesRemaining";
import { StatusMessage } from "./components/StatusMessage";

type GameBoardProps = {
  puzzle: ApiPuzzleState;
  order: number[];
  selected: number[];
  message: string | null;
  feedback: Feedback;
  onToggleCard: (cardId: number) => void;
  onClearSelection: () => void;
  onShuffle: () => void;
  onSubmit: () => void;
};

export function GameBoard({
  puzzle,
  order,
  selected,
  message,
  feedback,
  onToggleCard,
  onClearSelection,
  onShuffle,
  onSubmit,
}: GameBoardProps) {
  const isPlaying = puzzle.game.status === "playing";

  return (
    <main className={styles.page}>
      <header className={styles.header}>
        <h1 className={styles.title}>Connections</h1>
        <p className={styles.subtitle}>Create four groups of four!</p>
        <p className={styles.difficulty}>
          Difficulty: <strong>{puzzle.difficulty}</strong>
        </p>
      </header>

      <StatusMessage message={message} />

      <CardGrid
        puzzle={puzzle}
        order={order}
        selected={selected}
        feedback={feedback}
        isPlaying={isPlaying}
        onToggleCard={onToggleCard}
      />

      <MistakesRemaining mistakes={puzzle.game.mistakes} />

      <GameControls
        isPlaying={isPlaying}
        selectedCount={selected.length}
        isSubmitting={feedback === "submitting"}
        onShuffle={onShuffle}
        onClearSelection={onClearSelection}
        onSubmit={onSubmit}
      />
    </main>
  );
}
