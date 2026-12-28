import { motion } from "framer-motion";
import styles from "../GameBoard.module.css";
import type { ApiGroup, ApiPuzzleState, Feedback } from "../types";
import { SolvedGroupRow } from "./SolvedGroupRow";
import { WordCard } from "./WordCard";

type CardGridProps = {
  puzzle: ApiPuzzleState;
  order: number[];
  selected: number[];
  feedback: Feedback;
  isPlaying: boolean;
  onToggleCard: (cardId: number) => void;
};

export function CardGrid({
  puzzle,
  order,
  selected,
  feedback,
  isPlaying,
  onToggleCard,
}: CardGridProps) {
  const cardsById = new Map(puzzle.cards.map((card) => [card.id, card]));
  const groups: ApiGroup[] = puzzle.game.solution ?? puzzle.game.solved_groups;
  const revealedCardIds = new Set(groups.flatMap((group) => group.card_ids));
  const wordCardIds = order.filter((cardId) => !revealedCardIds.has(cardId));

  return (
    <div className={styles.board}>
      {groups.map((group) => (
        <SolvedGroupRow
          key={group.color_level}
          group={group}
          cardsById={cardsById}
        />
      ))}

      <motion.div className={styles.cards} layout>
        {wordCardIds.map((cardId) => {
          const card = cardsById.get(cardId);
          return (
            <WordCard
              key={cardId}
              cardId={cardId}
              text={card?.text ?? ""}
              selected={selected.includes(cardId)}
              selectedIndex={selected.indexOf(cardId)}
              disabled={!isPlaying || feedback === "submitting"}
              feedback={feedback}
              onToggle={onToggleCard}
            />
          );
        })}
      </motion.div>
    </div>
  );
}
