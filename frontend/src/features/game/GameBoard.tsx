import { motion } from "framer-motion";
import styles from "./GameBoard.module.css";
import type { ApiPuzzleState } from "./types";

const MAX_MISTAKES = 4;
const GROUP_COLORS = ["#f4d03f", "#2ecc71", "#3498db", "#9b59b6"];

type Feedback = "idle" | "submitting" | "shake" | "correct";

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
  const cardById = new Map(puzzle.cards.map((card) => [card.id, card]));
  const groups = puzzle.game.solution ?? puzzle.game.solved_groups;
  const revealedCardIds = new Set(groups.flatMap((group) => group.card_ids));
  const wordCardIds = order.filter((cardId) => !revealedCardIds.has(cardId));
  const isPlaying = puzzle.game.status === "playing";
  const canSubmit =
    isPlaying && selected.length === 4 && feedback !== "submitting";

  return (
    <main className={styles.page}>
      <header className={styles.header}>
        <h1 className={styles.title}>Connections</h1>
        <p className={styles.subtitle}>Create four groups of four!</p>
        <p className={styles.difficulty}>
          Difficulty: <strong>{puzzle.difficulty}</strong>
        </p>
      </header>

      <p
        className={styles.mistakes}
        aria-label={`Mistakes remaining: ${MAX_MISTAKES - puzzle.game.mistakes} of ${MAX_MISTAKES}`}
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
            initial={{ opacity: 0, scale: 0.9, y: -12 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ duration: 0.35 }}
          >
            <p className={styles.barTitle}>{group.title}</p>
            <p className={styles.barWords}>
              {group.card_ids
                .map((cardId) => cardById.get(cardId)?.text ?? "")
                .join(", ")}
            </p>
          </motion.div>
        ))}

        <motion.div className={styles.cards} layout>
          {wordCardIds.map((cardId) => {
            const text = cardById.get(cardId)?.text ?? "";
            const isSelected = selected.includes(cardId);
            const selectedIndex = selected.indexOf(cardId);
            const shouldShake = feedback === "shake" && isSelected;
            const shouldBounce = feedback === "submitting" && isSelected;

            return (
              <motion.button
                key={cardId}
                layout
                type="button"
                className={styles.card}
                aria-pressed={isSelected}
                disabled={!isPlaying || feedback === "submitting"}
                onClick={() => onToggleCard(cardId)}
                whileHover={
                  isPlaying && feedback === "idle" ? { scale: 1.02 } : undefined
                }
                whileTap={isPlaying ? { scale: 0.97 } : undefined}
                animate={
                  shouldBounce
                    ? {
                        y: [0, -10, 0],
                        transition: {
                          duration: 0.35,
                          delay: selectedIndex * 0.03,
                        },
                      }
                    : shouldShake
                      ? {
                          x: [0, -8, 8, -6, 6, -3, 3, 0],
                          transition: { duration: 0.4 },
                        }
                      : { x: 0, y: 0 }
                }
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
          disabled={!isPlaying || feedback === "submitting"}
        >
          Shuffle
        </button>
        <button
          type="button"
          className={styles.controlButton}
          onClick={onClearSelection}
          disabled={
            !isPlaying || selected.length === 0 || feedback === "submitting"
          }
        >
          Deselect all
        </button>
        <button
          type="button"
          className={`${styles.controlButton} ${styles.submitButton}`}
          onClick={onSubmit}
          disabled={!canSubmit}
        >
          Submit
        </button>
      </div>
    </main>
  );
}
