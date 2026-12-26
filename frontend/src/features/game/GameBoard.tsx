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
  onToggleCard,
  onClearSelection,
  onShuffle,
  onSubmit,
}: GameBoardProps) {
  const cardById = new Map(puzzle.cards.map((card) => [card.id, card]));
  const groups = puzzle.game.solution ?? puzzle.game.solved_groups;
  const revealedCardIds = new Set(groups.flatMap((group) => group.card_ids));
  const wordCardIds = order.filter((cardId) => !revealedCardIds.has(cardId));

  return (
    <section>
      <p>{puzzle.difficulty} puzzle</p>
      <div>
        {Array.from({ length: MAX_MISTAKES }, (_, index) => (
          <span
            key={index}
            aria-hidden="true"
            style={{
              width: "0.75rem",
              height: "0.75rem",
              borderRadius: "50%",
              background: index < puzzle.game.mistakes ? "#d54939" : "#ddd",
            }}
          />
        ))}
      </div>
      <p role="status" aria-live="polite">
        {message}
      </p>
      <div>
        <button type="button" onClick={onShuffle}>
          Shuffle
        </button>
        <button
          type="button"
          onClick={onClearSelection}
          disabled={selected.length === 0}
        >
          Deselect all
        </button>
        <button
          type="button"
          onClick={onSubmit}
          disabled={selected.length !== 4}
        >
          Submit
        </button>
      </div>
      <div className={styles.board}>
        {groups.map((group) => (
          <motion.div
            key={group.color_level}
            className={styles.bar}
            style={{ backgroundColor: GROUP_COLORS[group.color_level - 1] }}
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
          >
            <span>{group.title}</span>
          </motion.div>
        ))}
        {wordCardIds.map((cardId) => (
          <button
            key={cardId}
            type="button"
            className={styles.card}
            aria-pressed={selected.includes(cardId)}
            onClick={() => onToggleCard(cardId)}
          >
            {cardById.get(cardId)?.text}
          </button>
        ))}
      </div>
    </section>
  );
}
