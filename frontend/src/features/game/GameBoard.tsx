import { motion } from "framer-motion";
import styles from "./GameBoard.module.css";
import type { ApiPuzzleState } from "./types";

const MAX_MISTAKES = 4;
const GROUP_COLORS = ["#f4d03f", "#2ecc71", "#3498db", "#9b59b6"];

type GameBoardProps = {
  puzzle: ApiPuzzleState;
  order: number[];
  selected: number[];
  message: string | null;
  shakeKey: number;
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
  shakeKey,
  onToggleCard,
  onClearSelection,
  onShuffle,
  onSubmit,
}: GameBoardProps) {
  const cardById = new Map(puzzle.cards.map((card) => [card.id, card]));
  const groups = puzzle.game.solution ?? puzzle.game.solved_groups;
  const revealedCardIds = new Set(groups.flatMap((group) => group.card_ids));
  const wordCardIds = order.filter((cardId) => !revealedCardIds.has(cardId));
  const isPlaying = puzzle.game.status === "playing";

  return (
    <main className={styles.page}>
      <header className={styles.header}>
        <h1 className={styles.title}>Connections</h1>
        <p className={styles.subtitle}>Create four groups of four.</p>
        <p className={styles.difficulty}>
          Difficulty: <strong>{puzzle.difficulty}</strong>
        </p>
      </header>

      <p
        className={styles.mistakes}
        aria-label={`Mistakes: ${puzzle.game.mistakes} of ${MAX_MISTAKES}`}
      >
        Mistakes remaining:{" "}
        <span className={styles.dots}>
          {Array.from({ length: MAX_MISTAKES }, (_, index) => (
            <span
              key={index}
              aria-hidden="true"
              className={
                index < MAX_MISTAKES - puzzle.game.mistakes
                  ? styles.dot
                  : `${styles.dot} ${styles.dotUsed}`
              }
            />
          ))}
        </span>
      </p>

      <p role="status" aria-live="polite" className={styles.message}>
        {message}
      </p>

      <div className={styles.board}>
        {groups.map((group) => (
          <motion.div
            key={group.color_level}
            className={styles.bar}
            style={{ backgroundColor: GROUP_COLORS[group.color_level - 1] }}
            initial={{ opacity: 0, scale: 0.9, y: -8 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
          >
            <p className={styles.barTitle}>{group.title}</p>
            <p className={styles.barWords}>
              {group.card_ids
                .map((cardId) => cardById.get(cardId)?.text ?? "")
                .join(", ")}
            </p>
          </motion.div>
        ))}

        <motion.div
          key={shakeKey}
          className={styles.cards}
          animate={shakeKey > 0 ? { x: [0, -8, 8, -6, 6, -3, 3, 0] } : { x: 0 }}
          transition={{ duration: 0.35 }}
        >
          {wordCardIds.map((cardId) => {
            const text = cardById.get(cardId)?.text ?? "";
            return (
              <motion.button
                key={cardId}
                type="button"
                className={styles.card}
                aria-pressed={selected.includes(cardId)}
                disabled={!isPlaying}
                onClick={() => onToggleCard(cardId)}
                whileTap={isPlaying ? { scale: 0.96 } : undefined}
                layout
              >
                <span
                  className={styles.cardText}
                  style={{ fontSize: text.length > 10 ? "0.8rem" : "0.95rem" }}
                >
                  {text}
                </span>
              </motion.button>
            );
          })}
        </motion.div>
      </div>

      <div className={styles.controls}>
        <button
          type="button"
          className={styles.controlButton}
          onClick={onShuffle}
          disabled={!isPlaying}
        >
          Shuffle
        </button>
        <button
          type="button"
          className={styles.controlButton}
          onClick={onClearSelection}
          disabled={!isPlaying || selected.length === 0}
        >
          Deselect all
        </button>
        <button
          type="button"
          className={`${styles.controlButton} ${styles.submitButton}`}
          onClick={onSubmit}
          disabled={!isPlaying || selected.length !== 4}
        >
          Submit
        </button>
      </div>
    </main>
  );
}
